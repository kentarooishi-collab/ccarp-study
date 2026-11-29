#!/usr/bin/env python3
"""取り込みチェックのテスト：tools/tests/ のMDが、期待どおりに通る・止まるかを確かめる。

python3 tools/test_ingest.py   （失敗があれば終了コード1）
"""
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ingest import ingest  # noqa: E402

TESTS = pathlib.Path(__file__).resolve().parent / "tests"

# ファイル名: (取り込まれる問題数, エラー文に含まれるべき言葉のリスト)
EXPECT = {
    "valid_choice.md": (2, []),
    "valid_case.md": (1, []),
    "no_front_matter.md": (0, ["--- で囲んだ設定"]),
    "missing_author.md": (0, ["author がありません"]),
    "answer_not_in_options.md": (0, ["正解 E が選択肢にありません"]),
    "single_two_answers.md": (0, ["single なのに正解が2つ"]),
    "multi_one_answer.md": (0, ["multi なのに正解が1つ"]),
    "bad_domain.md": (0, ["7領域のどれでもありません"]),
    "obj_domain_mismatch.md": (0, ["Integration の番号です"]),
    "bad_obj.md": (0, ["第6章の番号ではありません"]),
    "too_few_options.md": (0, ["3〜6個"]),
    "case_missing_answer.md": (0, ["解答例」が必要"]),
    "duplicate_title.md": (1, ["と重なっています"]),
    "bad_set_name.md": (0, ["使えない文字"]),
    "no_questions.md": (0, ["1つもありません"]),
}


def run(files):
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            shutil.copy(f, tmp)
        return ingest(inbox=tmp, existing=[], rel_base=pathlib.Path(tmp))


def main():
    fails = 0
    for name, (n_ok, words) in EXPECT.items():
        data = run([TESTS / name])
        msgs = " / ".join(e["msg"] for e in data["errors"])
        problems = []
        if data["stats"]["total"] != n_ok:
            problems.append(f"取り込み数 {data['stats']['total']}（期待 {n_ok}）")
        for w in words:
            if w not in msgs:
                problems.append(f"エラー「{w}」が出ていない")
        if not words and data["errors"]:
            problems.append(f"エラーが出た：{msgs}")
        print(("NG " if problems else "OK ") + name + ("：" + "、".join(problems) if problems else ""))
        fails += bool(problems)
    data = run(sorted((TESTS / "dup_set").glob("*.md")))
    ok = data["stats"]["total"] == 1 and any("でも使われています" in e["msg"] for e in data["errors"])
    print(("OK " if ok else "NG ") + "dup_set（同じ set 名の2ファイル）")
    fails += not ok
    missing = {p.name for p in TESTS.glob("*.md")} - set(EXPECT)
    if missing:
        print("NG テストの期待値がないファイル：", ", ".join(sorted(missing)))
        fails += 1
    print(f"\n{'全部OK' if not fails else str(fails) + '件 失敗'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
