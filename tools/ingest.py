#!/usr/bin/env python3
"""問題バンクの取り込み：bank/inbox/*.md をチェックして bank/data/bank.json を作る。

書式は bank/FORMAT.md。エラーのある問題（またはファイル）は取り込まず、理由を
bank.json の errors と、GitHub Actions のアノテーション・サマリーに出す。

使い方:
  python3 tools/ingest.py            # 取り込み（常に終了コード0。エラーはページとログに出す）
  python3 tools/ingest.py --strict   # エラーが1件でもあれば終了コード1
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INBOX = ROOT / "bank" / "inbox"
OUT = ROOT / "bank" / "data" / "bank.json"

# code: (表示名, 学習目標の章, その章の目標数上限: v1.0/v1.1両対応)
DOMAINS = {
    "S": ("Solution Design", "1", 6),
    "M": ("Models・Prompting", "2", 6),
    "I": ("Integration", "3", 8),
    "E": ("Evaluation", "4", 7),
    "G": ("Governance", "5", 6),
    "C": ("Stakeholder", "6", 5),
    "P": ("Dev Productivity", "7", 3),
}
ALIASES = {
    "s": "S", "solution design": "S", "solution design & architecture": "S", "design": "S", "ソリューション設計": "S",
    "m": "M", "models": "M", "models・prompting": "M", "models/prompting": "M", "models, prompting & context": "M",
    "claude models, prompting & context": "M", "prompting": "M", "モデル": "M",
    "i": "I", "integration": "I", "連携": "I",
    "e": "E", "evaluation": "E", "evaluation, testing & optimization": "E", "評価": "E",
    "g": "G", "governance": "G", "governance, safety & risk": "G", "ガバナンス": "G",
    "c": "C", "stakeholder": "C", "stakeholder communication & lifecycle": "C", "関係者": "C",
    "p": "P", "dev productivity": "P", "developer productivity": "P", "developer productivity & enablement": "P", "開発生産性": "P",
}
CHAPTER_TO_CODE = {v[1]: k for k, v in DOMAINS.items()}
SECTIONS = {"問題", "選択肢", "正解", "解説", "誤答の理由", "出典", "状況", "データ", "要件", "候補", "設問", "解答例", "検証"}
TYPES = {"single", "multi", "case"}
LEVELS = {"standard", "advanced", "expert"}
STATUSES = {"draft", "reviewed"}
SET_RE = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,100}$")
OPT_RE = re.compile(r"^\s*[-*]\s*([A-Fa-f])\s*[:：.．)）]\s*(.*)$")
Q_RE = re.compile(r"^##\s*Q\s*[:：]\s*(.*)$")
SIM_THRESHOLD = 0.6


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, file, line, title, msg):
        self.errors.append({"file": file, "line": line, "title": title, "msg": msg})

    def warn(self, file, line, title, msg):
        self.warnings.append({"file": file, "line": line, "title": title, "msg": msg})


def strip_comment(v):
    # " # コメント" を落とす（URL などの # は残す、ReDoS回避）
    idx = v.find(" # ")
    if idx != -1:
        return v[:idx].strip()
    return re.sub(r"[ \t]+#$", "", v).strip()


def parse_front_matter(lines, rel, rep):
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or lines[i].strip() != "---":
        rep.err(rel, 1, "", "ファイルの先頭に --- で囲んだ設定（set・author）がありません")
        return None, 0
    meta, j = {}, i + 1
    while j < len(lines) and lines[j].strip() != "---":
        m = re.match(r"^\s*([A-Za-z_]+)\s*:\s*(.*)$", lines[j])
        if m:
            meta[m.group(1).lower()] = strip_comment(m.group(2))
        j += 1
    if j >= len(lines):
        rep.err(rel, i + 1, "", "先頭の設定が --- で閉じられていません")
        return None, 0
    return meta, j + 1


def split_blocks(lines, start):
    """## Q: ごとに (行番号, タイトル, 行のリスト) を返す。"""
    blocks, cur = [], None
    for n in range(start, len(lines)):
        m = Q_RE.match(lines[n])
        if m:
            cur = [n + 1, m.group(1).strip(), []]
            blocks.append(cur)
        elif cur is not None:
            cur[2].append((n + 1, lines[n]))
    return blocks


def parse_block(lines):
    meta, sections, order, cur = {}, {}, [], None
    for ln, text in lines:
        h = re.match(r"^###\s*(.+?)\s*$", text)
        if h:
            cur = h.group(1).strip()
            sections.setdefault(cur, {"line": ln, "lines": []})
            order.append(cur)
            continue
        if cur is None:
            m = re.match(r"^\s*[-*]\s*([A-Za-z_]+)\s*[:：]\s*(.*)$", text)
            if m:
                meta[m.group(1).lower()] = (strip_comment(m.group(2)), ln)
            continue
        sections[cur]["lines"].append(text)
    for s in sections.values():
        s["text"] = "\n".join(s["lines"]).strip()
    return meta, sections


def parse_lettered(text):
    out, last = {}, None
    for line in text.splitlines():
        m = OPT_RE.match(line)
        if m:
            last = m.group(1).upper()
            out[last] = m.group(2).strip()
        elif line.strip() and last:
            out[last] = (out[last] + " " + line.strip()).strip()
    return out


def parse_items(text):
    items = []
    for line in text.splitlines():
        m = re.match(r"^\s*(?:[-*]|\d+[.)．])\s+(.*)$", line)
        if m:
            items.append(m.group(1).strip())
        elif line.strip() and items:
            items[-1] += " " + line.strip()
    return items


def check_tables(text):
    """Markdownの表の列数が揃っているか。問題があれば説明を返す。"""
    problems = []
    rows = [l for l in text.splitlines() if l.strip().startswith("|")]
    if not rows:
        return problems
    block = []
    for l in text.splitlines() + [""]:
        if l.strip().startswith("|"):
            block.append(l)
        elif block:
            counts = [len(r.strip().strip("|").split("|")) for r in block]
            if len(set(counts)) > 1:
                problems.append(f"表の列数がそろっていません（{counts}）")
            block = []
    return problems


def norm(s):
    return re.sub(r"[\s\W_]+", "", s or "")


def grams(s):
    s = norm(s)
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def load_existing():
    """既存の問題（基礎編・実践編）の本文を、類似チェック用に読む。"""
    corpus = []
    for rel in ("v1.0/drill/questions.json", "v1.1/drill/questions.json", "drill/questions.json"):
        q = ROOT / rel
        if q.exists():
            data = json.loads(q.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for x in data:
                    corpus.append((f"基礎編 {x['id']}", grams(x["stem"])))
            break
    for rel in ("v1.0/cases/cases.json", "v1.1/cases/cases.json", "cases/cases.json"):
        c = ROOT / rel
        if c.exists():
            data = json.loads(c.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for x in data:
                    lab = f"実践編 超上級 {x['id']}" if x.get("level") == "expert" else f"実践編 第{x.get('no', x['id'])}問"
                    corpus.append((lab, grams(x["situation"])))
            break
    return corpus


def build_question(meta_fm, rel, qline, title, qmeta, sec, rep):
    """1問を検証して dict にする。エラーがあれば None。"""
    bad = False

    def e(msg, line=qline):
        nonlocal bad
        bad = True
        rep.err(rel, line, title, msg)

    if not title:
        e("「## Q:」のあとに問題のタイトルがありません")
    for name, s in sec.items():
        if name not in SECTIONS:
            rep.warn(rel, s["line"], title, f"知らない見出し「### {name}」は無視しました")

    # 領域と学習目標
    dom_raw, dom_line = qmeta.get("domain", ("", qline))
    code = ALIASES.get(dom_raw.strip().lower()) if dom_raw else None
    if not dom_raw:
        e("domain がありません（例：- domain: Integration）")
    elif not code:
        e(f"domain「{dom_raw}」は7領域のどれでもありません", dom_line)
    obj_raw, obj_line = qmeta.get("obj", ("", qline))
    objs = [o for o in re.split(r"[,、\s]+", obj_raw) if o]
    if not objs:
        e("obj（学習目標の番号）がありません（例：- obj: 3.5）")
    for o in objs:
        m = re.match(r"^(\d)\.(\d{1,2})$", o)
        if not m or m.group(1) not in CHAPTER_TO_CODE or not 1 <= int(m.group(2)) <= DOMAINS[CHAPTER_TO_CODE[m.group(1)]][2]:
            e(f"学習目標「{o}」は Exam Guide（v1.1第5章／旧第6章の番号ではありません：1.1〜7.3）", obj_line)
    if code and objs and re.match(r"^\d\.\d+$", objs[0]) and objs[0][0] in CHAPTER_TO_CODE and CHAPTER_TO_CODE[objs[0][0]] != code:
        right = DOMAINS[CHAPTER_TO_CODE[objs[0][0]]][0]
        e(f"学習目標 {objs[0]} は {right} の番号です（domain は {DOMAINS[code][0]}）。最初の番号は domain と合わせてください", obj_line)

    level = qmeta.get("level", ("standard", qline))[0].lower() or "standard"
    if level not in LEVELS:
        e(f"level「{level}」は standard / advanced / expert のどれかにしてください", qmeta["level"][1])

    t = lambda k: sec.get(k, {}).get("text", "")
    typ = qmeta.get("type", ("", qline))[0].lower()
    answer = [a.upper() for a in re.findall(r"[A-Fa-f]", t("正解"))]
    if not typ:
        typ = "case" if "状況" in sec else ("multi" if len(answer) > 1 else "single")
    if typ not in TYPES:
        e(f"type「{typ}」は single / multi / case のどれかにしてください", qmeta["type"][1])

    q = {"title": title, "type": typ, "domain": code, "obj": objs, "level": level, "line": qline,
         "source": t("出典")}
    if typ in ("single", "multi"):
        opts = parse_lettered(t("選択肢"))
        if not t("問題"):
            e("「### 問題」がないか、中身が空です")
        if "選択肢" not in sec:
            e("「### 選択肢」がありません")
        elif not 3 <= len(opts) <= 6:
            e(f"選択肢は「- A: 本文」の形で3〜6個にしてください（今は{len(opts)}個）", sec["選択肢"]["line"])
        if not answer:
            e("「### 正解」に記号（A〜F）がありません", sec.get("正解", {}).get("line", qline))
        for a in answer:
            if opts and a not in opts:
                e(f"正解 {a} が選択肢にありません", sec["正解"]["line"])
        if len(set(answer)) != len(answer):
            e("正解に同じ記号が重なっています", sec["正解"]["line"])
        if typ == "single" and len(answer) > 1:
            e(f"type が single なのに正解が{len(answer)}つあります（2つ以上なら type: multi）", sec["正解"]["line"])
        if typ == "multi" and len(answer) < 2:
            e("type が multi なのに正解が1つです", sec.get("正解", {}).get("line", qline))
        if not t("解説"):
            e("「### 解説」がないか、中身が空です")
        why_not = parse_lettered(t("誤答の理由"))
        for k in why_not:
            if opts and k not in opts:
                rep.warn(rel, sec["誤答の理由"]["line"], title, f"誤答の理由に、選択肢にない記号 {k} があります")
        for p in check_tables(t("問題")):
            rep.warn(rel, sec["問題"]["line"], title, p)
        q.update({"stem": t("問題"), "options": opts, "answer": answer, "explanation": t("解説"), "whyNot": why_not})
        q["_text"] = t("問題")
    elif typ == "case":
        if not t("状況"):
            e("記述式には「### 状況」が必要です")
        tasks = parse_items(t("設問"))
        if not tasks:
            e("記述式には「### 設問」（1. 設問 の箇条書き）が必要です")
        ans = t("解答例")
        if not ans:
            e("記述式には「### 解答例」が必要です")
        paras = re.split(r"\n\s*\n", ans) if ans else []
        conclusion = ""
        for para in paras:
            if not re.match(r"^\s*[-*]\s", para):
                conclusion = para.strip()
                break
        why = parse_items("\n".join(l for l in ans.splitlines() if re.match(r"^\s*[-*]\s", l)) if ans else "")
        if ans and not conclusion:
            e("「### 解答例」の最初に、結論の文（箇条書きでない段落）を書いてください", sec["解答例"]["line"])
        for p in check_tables(t("データ")):
            rep.warn(rel, sec["データ"]["line"], title, p)
        q.update({"situation": t("状況"), "data": t("データ"), "req": parse_items(t("要件")),
                  "cands": parse_lettered(t("候補")), "tasks": tasks, "conclusion": conclusion,
                  "why": why, "verify": t("検証")})
        q["_text"] = t("状況")

    # ID
    id_raw = qmeta.get("id", ("", qline))[0]
    if id_raw and not ID_RE.match(id_raw):
        e(f"id「{id_raw}」に使えない文字があります（英数字・-・_ のみ）", qmeta["id"][1])
    q["id"] = id_raw or f"{meta_fm['set']}-{hashlib.sha1(title.encode('utf-8')).hexdigest()[:6]}"
    return None if bad else q


def ingest(inbox=INBOX, existing=None, rel_base=ROOT):
    rep = Report()
    sets, questions, seen_sets, seen_ids = [], [], {}, {}
    existing = load_existing() if existing is None else existing
    files = sorted(p for p in pathlib.Path(inbox).glob("*.md") if p.is_file() and not p.name.startswith("_"))
    for path in files:
        try:
            rel = path.relative_to(rel_base).as_posix()
        except ValueError:
            rel = path.name
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except UnicodeDecodeError:
            rep.err(rel, 1, "", "UTF-8 で読めません。文字コードを UTF-8 にして保存してください")
            continue
        fm, start = parse_front_matter(lines, rel, rep)
        if fm is None:
            continue
        ok = True
        for k in ("set", "author"):
            if not fm.get(k):
                rep.err(rel, 1, "", f"先頭の設定に {k} がありません")
                ok = False
        if fm.get("set") and not SET_RE.match(fm["set"]):
            rep.err(rel, 1, "", f"set「{fm['set']}」に使えない文字があります（英数字・-・_ のみ）")
            ok = False
        if fm.get("set") in seen_sets:
            rep.err(rel, 1, "", f"set「{fm['set']}」は {seen_sets[fm['set']]} でも使われています。ファイルごとに別の名前にしてください")
            ok = False
        status = (fm.get("status") or "draft").lower()
        if status not in STATUSES:
            rep.err(rel, 1, "", f"status「{status}」は draft / reviewed のどちらかにしてください")
            ok = False
        if not ok:
            continue
        seen_sets[fm["set"]] = rel
        blocks = split_blocks(lines, start)
        if not blocks:
            rep.err(rel, start + 1, "", "問題（「## Q: タイトル」で始まる段落）が1つもありません")
            continue
        n_ok = 0
        for qline, title, blines in blocks:
            qmeta, sec = parse_block(blines)
            q = build_question(fm, rel, qline, title, qmeta, sec, rep)
            if q is None:
                continue
            if q["id"] in seen_ids:
                rep.err(rel, qline, title, f"ID「{q['id']}」が {seen_ids[q['id']]} と重なっています（タイトルを変えるか id を付けてください）")
                continue
            seen_ids[q["id"]] = rel
            q.update({"set": fm["set"], "author": fm["author"], "status": status, "file": rel})
            questions.append(q)
            n_ok += 1
        sets.append({"set": fm["set"], "title": fm.get("title") or fm["set"], "author": fm["author"],
                     "status": status, "date": fm.get("date", ""), "file": rel, "count": n_ok,
                     "rejected": len(blocks) - n_ok})

    # 似すぎている問題（警告のみ）
    pool = list(existing)
    for q in questions:
        g = grams(q["_text"])
        best = max(((lab, jaccard(g, og)) for lab, og in pool), key=lambda x: x[1], default=(None, 0))
        if best[0] and best[1] >= SIM_THRESHOLD:
            rep.warn(q["file"], q["line"], q["title"], f"{best[0]} と文章がよく似ています（類似度 {best[1]:.0%}）")
            q["similar"] = best[0]
        pool.append((f"問題バンク {q['id']}", g))
    for q in questions:
        q.pop("_text", None)

    by_domain = {k: sum(q["domain"] == k for q in questions) for k in DOMAINS}
    by_type = {k: sum(q["type"] == k for q in questions) for k in TYPES}
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "domains": {k: v[0] for k, v in DOMAINS.items()},
        "sets": sets, "questions": questions, "errors": rep.errors, "warnings": rep.warnings,
        "stats": {"total": len(questions), "byDomain": by_domain, "byType": by_type},
    }


def gh_escape(s):
    return s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main():
    data = ingest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    s = data["stats"]
    print(f"取り込み：{s['total']}問（{len(data['sets'])}ファイル）／エラー {len(data['errors'])}件／警告 {len(data['warnings'])}件")
    for x in data["errors"]:
        print(f"  エラー {x['file']}:{x['line']} {x['title']}：{x['msg']}")
    for x in data["warnings"]:
        print(f"  警告   {x['file']}:{x['line']} {x['title']}：{x['msg']}")
    if os.environ.get("GITHUB_ACTIONS"):
        for x in data["errors"]:
            print(f"::error file={x['file']},line={x['line']},title=問題バンク::{gh_escape((x['title'] + '：' if x['title'] else '') + x['msg'])}")
        for x in data["warnings"]:
            print(f"::warning file={x['file']},line={x['line']},title=問題バンク::{gh_escape((x['title'] + '：' if x['title'] else '') + x['msg'])}")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"## 問題バンクの取り込み\n\n取り込んだ問題：**{s['total']}問**（{len(data['sets'])}ファイル）\n\n")
                if data["errors"]:
                    f.write("### 取り込めなかった問題\n\n| ファイル | 行 | 問題 | 理由 |\n| --- | --- | --- | --- |\n")
                    for x in data["errors"]:
                        f.write(f"| {x['file']} | {x['line']} | {x['title']} | {x['msg']} |\n")
                if data["warnings"]:
                    f.write("\n### 警告\n\n| ファイル | 行 | 問題 | 内容 |\n| --- | --- | --- | --- |\n")
                    for x in data["warnings"]:
                        f.write(f"| {x['file']} | {x['line']} | {x['title']} | {x['msg']} |\n")
    if "--strict" in sys.argv and data["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
