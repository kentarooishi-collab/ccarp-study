# CCAR-P 学習ポータル

Claude Certified Architect – Professional（CCAR-P）の学習用サイト。GitHub Pages で公開している。

| ページ | 中身 |
| --- | --- |
| `index.html` | ポータル。目的別・領域別・学習目標別に、スライドと問題へ飛べる |
| `slides/` | 学習ガイドのスライド51枚（← → キー、`#slide-14` のように番号で直接開ける） |
| `drill/` | 基礎編：問題演習200問。模擬試験（63問・120分）、領域・学習目標ごとの練習、成績表 |
| `cases/` | 実践編：上級ケース演習54問（網羅版46・超上級8）。記述式で、解答例と採点基準（1問10点）で自己採点する（`cases/#case-3` で直接開ける） |
| `docs/` | 学習ガイド・問題200問・実践編の Markdown と、その閲覧ページ |
| `bank/` | 問題バンク：`bank/inbox/` に置いたMDを GitHub Actions が自動でチェックして取り込む追加問題（書式は `bank/FORMAT.md`、AI用の指示文は `bank/PROMPT.md`） |

問題演習への直接リンク：`drill/#exam`（模擬試験）、`drill/#weak`（苦手の復習）、`drill/#random`、`drill/#d-I`（領域：I E S G C M P）、`drill/#o-3-5`（学習目標）。

## 注意

- 個人の学習用にまとめたもので、Anthropic の公式教材ではない。問題はAIが作成した練習用で、実試験の問題ではない。
- 合否の判断は Exam Guide 第6章の自己診断と公式サンプルで行う。
- 問題演習の成績は閲覧者のブラウザにだけ保存される。

## 問題バンクへの追加

1. `bank/PROMPT.md` の指示文をAIに渡してMDを作る
2. そのMDを `bank/inbox/` に置く（GitHub の画面からアップロード可）
3. push されると Actions が `tools/test_ingest.py`（チェックのテスト）と `tools/ingest.py`（取り込み）を実行し、サイトを公開し直す
4. エラーのある問題は取り込まれず、`/bank/` の「取り込めなかった問題」と Actions のサマリーに理由が出る

公開は GitHub Actions（`.github/workflows/pages.yml`）で行う。`bank/data/` は Actions が毎回作るので、リポジトリには入れない。

## 更新のしかた

元データは作業フォルダ側にあり、`build_site.py` でこのリポジトリの中身を作り直してから push する。
