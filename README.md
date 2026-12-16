# CCAR-P 学習ポータル（総合ハブ ＋ v1.1 / v1.0）

Claude Certified Architect – Professional（CCAR-P）の学習用サイト。GitHub Pages で公開している。
2026年12月7日適用の Exam Guide v1.1 改訂に合わせて、親ポータル（総合ハブ）から **新版（v1.1）** と **旧版（v1.0）** を呼び分けられる構成に刷新した。

## 公開ポータル URL（直リンク）

| 区分 | ポータル / ページ | 公開 URL |
| --- | --- | --- |
| **親ポータル（総合ハブ）** | バージョン選択・改訂比較表 | https://kentarooishi-collab.github.io/ccarp-study/ |
| **新バージョン（v1.1・現行）** | **v1.1 学習ポータル（2026-12-07〜・70問・39スキル）** | https://kentarooishi-collab.github.io/ccarp-study/v1.1/ |
| ↳ v1.1 教材 | スライド（58枚） | https://kentarooishi-collab.github.io/ccarp-study/v1.1/slides/ |
| ↳ v1.1 演習 | 問題演習（379問・本番シナリオ70問・2画面模試・誤答分析） | https://kentarooishi-collab.github.io/ccarp-study/v1.1/drill/ |
| ↳ v1.1 本番模試 | 本番形式シナリオ模試（24シナリオ70問・120分直通） | https://kentarooishi-collab.github.io/ccarp-study/v1.1/drill/#mock-v11 |
| ↳ v1.1 実践 | 実践編（上級ケース演習 74問） | https://kentarooishi-collab.github.io/ccarp-study/v1.1/cases/ |
| ↳ v1.1 資料 | 資料一覧（39スキル診断・4大クラウド比較表） | https://kentarooishi-collab.github.io/ccarp-study/v1.1/docs/ |
| **旧バージョン（v1.0・アーカイブ）** | **v1.0 学習ポータル（〜2026-12-06・63問・38目標）** | https://kentarooishi-collab.github.io/ccarp-study/v1.0/ |
| ↳ v1.0 教材 | スライド（51枚） | https://kentarooishi-collab.github.io/ccarp-study/v1.0/slides/ |
| ↳ v1.0 演習 | 問題演習（基礎200問・63問模試） | https://kentarooishi-collab.github.io/ccarp-study/v1.0/drill/ |
| ↳ v1.0 実践 | 実践編（上級ケース演習 54問） | https://kentarooishi-collab.github.io/ccarp-study/v1.0/cases/ |
| ↳ v1.0 資料 | 資料一覧 | https://kentarooishi-collab.github.io/ccarp-study/v1.0/docs/ |
| **共通リソース** | 問題バンク（v1.0 / v1.1 両対応・129問） | https://kentarooishi-collab.github.io/ccarp-study/bank/ |

## リポジトリ構成

| パス | 中身 |
| --- | --- |
| `index.html` | **親ポータル（総合ハブ）**：新版 v1.1 / 旧版 v1.0 の呼び分け、改訂差分・配点比較表、共通リソース入口 |
| `v1.1/` | **新版ポータル（Exam Guide v1.1：2026-12-07〜現行）**：39スキル自己診断、58枚スライド、379問（24本番共通シナリオ・成果物読解70問・2画面本番形式シナリオ模試70問/120分・ハーフ模試21問・60問採点想定レンジ/換算推定・初回/復習後分離・誤答閲覧専用・誤答理由記録・AI分析JSON出力・旧版履歴自動引継）、実践74問（ルーブリック観点別分析）、クラウド比較表・39スキルチェックシート |
| `v1.0/` | **旧版アーカイブ（Exam Guide v1.0：〜2026-12-06）**：38目標ポータル、51枚スライド、基礎200問（63問模試・誤答分析・閲覧専用・JSON出力）、実践54問、資料 |
| `bank/` | **共通問題バンク**：`bank/inbox/` に置いたMDを GitHub Actions が自動チェックして取り込む追加問題（v1.0/v1.1両対応。書式は `bank/FORMAT.md`） |
| `slides/`, `drill/`, `cases/`, `docs/` | 旧ブックマーク用の後方互換ブリッジ（クエリとハッシュを保持して `v1.1/` へ転送） |
| `LEARNING_ROADMAP.md` | 学習ポータル発展ロードマップ（Knowledge to Capability） |

## 注意

- 個人の学習用にまとめた非公式教材（Anthropic 非提携）であり、実試験の問題ではない。
- 合否の判断は公式 Exam Guide の自己診断と公式サンプルで行う。
- 問題演習の成績やチェック状態は閲覧者のブラウザ（`localStorage`）にだけ保存される（`v1.0` の既存進捗は `v1.1` 初回アクセス時に自動で引き継がれる）。

## 問題バンクへの追加

1. `bank/FORMAT.md` の書式に沿って問題MDを作成する
2. そのMDを `bank/inbox/` に置く（GitHub の画面からアップロード可）
3. push されると Actions が `tools/test_ingest.py` と `tools/ingest.py` を実行し、サイトを公開し直す
4. エラーのある問題は取り込まれず、`/bank/` の「取り込めなかった問題」と Actions のサマリーに理由が出る

公開は GitHub Actions（`.github/workflows/pages.yml`）で行う。`bank/data/` は Actions が毎回作るので、リポジトリには入れない。

## 更新のしかた

元データは作業フォルダ側にあり、`build_site.py` でこのリポジトリの中身を作り直してから push する。
