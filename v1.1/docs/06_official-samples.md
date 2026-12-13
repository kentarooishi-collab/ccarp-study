# CCAR-P 公式例題・模試・過去問の調査（2026-11-30）

> 調べたこと：CCAR-P（Claude Certified Architect – Professional）について、AIが作った問題以外に「本物の問題」（過去問・公式の模試・例題）があるか。
> 調べ方：公式の試験ガイド（PDF）の本文と、Web検索で見つかった第三者サイト。
> 「確認済み」は一次資料の本文で確かめたもの、「未確認」は検索結果や第三者の記載だけで、本文を確かめていないもの。

---

## 結論

| 種類 | あるか | 状態 |
|---|---|---|
| 過去問（本番の実際の問題） | **正規のものは無い** | 本番の問題は秘密保持契約（NDA）の対象で、公開は規約違反（確認済み） |
| 公式の模擬試験（Professional） | **見つからず** | 試験ガイドの「How to Prepare」に模試の記載は無い（確認済み）。Partner Academy のページは 403 で見られず未確認 |
| 公式の例題 | **ある：3問** | 試験ガイド「8. Sample Questions」に正解・解説つきで3問（確認済み） |
| 第三者の模試・問題集 | **多数ある** | 無料〜有料。すべて作成者の自作で、本番の問題ではない（一部は本文で自作と明記） |

**やること（おすすめ順）**

1. **公式例題3問を必ず解く。** 本番の「出題スタイルと思考レベル」を公式が示している唯一の材料。ガイドの Section 7 も、これを解くよう勧めている。学習ガイドv2の第0章で3問の要点（出題の型）は整理済み。原文を解いて形式に慣れることが残っている。
2. **12/7 以降の試験改定の可能性を確認する。**（未確認・要注意）第三者サイトに「2026年12月7日以降の受験向けの新版（70問）」という記載がある。本当なら試験ガイドが改訂されている可能性がある。受験日が 12/7 以降なら、Partner Academy で最新の Exam Guide を確認すること。
3. **第三者の無料模試を1〜2本、本番形式（63問・120分）で通しで解く。** 時間配分の練習と、AI作問の偏りの補正のため。下の表の Szymon Paluch（63問・無料）と CloudYeti（30問無料）が使いやすい。
4. **「過去問」「dump」をうたうものは使わない。** NDA違反の内容を含む可能性があり、受験者側も結果の無効・資格取り消しのリスクがある（下記）。

---

## 1. 公式の試験ガイド（確認済み）

- 文書：*Claude Certified Architect – Professional Exam Guide*、Version 1.0、Effective July 2026、試験コード CCAR-P
- 入手先：Anthropic Partner Academy の CCAR-P 試験ページ（ガイドの Section 10 では、ここからダウンロードするよう案内している）

### 1-1. 例題（Section 8）

ガイドの記載では、これらの例題は本番の問題バンク（live item bank）から取ったものではなく、出題スタイルと思考レベルを示すための例です。正解と解説は問題の後に載っています。

| # | ドメイン | 問われている論点（要約） | 当サイトの関連 |
|---|---|---|---|
| 1 | Domain 3 — Integration | 権限の広すぎるサポート用エージェントに、最小権限の原則（least privilege）をどう当てはめるか | 基礎編 I（Integration）のツール権限・MCP の問題 |
| 2 | Domain 2 — Models, Prompting & Context | 毎回送る長い固定のシステムプロンプトがあるとき、レイテンシとコストを同時に下げる最適化 | 基礎編 M（prompt caching）の問題 |
| 3 | Domain 4 — Evaluation & Optimization | 文書を更新したあと RAG が自信ありげに誤答するようになった（モデルとレイテンシは変わらない）。最初に疑うべき箇所はどこか（検索・インデックス側の切り分け） | 基礎編 E、実践編 |

※ 問題文は著作物なので転記していません。原文はガイドの Section 8 で確認してください。

### 1-2. 準備方法（Section 7「How to Prepare」）

- 必須のコースは無く、特定の教材で合格を保証しないと明記されています。
- 推奨されているのは次の5つです。
  1. Section 6 の出題範囲（blueprint）で自己評価する
  2. 公式ドキュメント（API、モデル、プロンプト設計、MCP、Skills）を読む
  3. RAG・評価・observability を含むシステムを1つ通して作って運用する
  4. アーキテクチャの判断（モデル選定・連携方式・セキュリティのトレードオフ）を練習する
  5. Section 8 の例題を解く
- **公式の模擬試験には触れていません。**

### 1-3. 秘密保持と不正（Section 12・13）

- 受験前に秘密保持契約（NDA）への同意が必要です。問題・選択肢・シナリオはすべて Anthropic の機密情報で、開示・複製・配布は禁止されています。同意しなければ受験できません。
- 不正（カンニング、禁止された資料へのアクセス、試験内容の開示）には、結果の無効化・資格の取り消し・以後の受験禁止がありえます。
- このため、**正規の「過去問」は存在しません**。「実際の出題」をうたう資料は、規約違反か誇張のどちらかと考えるのが安全です。
- 「漏えいした問題を探したり使ったりすることも受験者側の不正にあたる（Certification Exam Policy、2026-06-25 更新）」という第三者の記載があります。ただし、ポリシー本文は確認できていません（未確認）。

### 1-4. その他（参考）

- 再受験の待機期間：1回目の不合格後14日、2回目の後30日、3回目の後90日。12か月で最大4回（確認済み）。
- 申込み：Partner Academy から行い、Pearson VUE で受験します（オンライン監督または会場）。予約の変更・取消は24時間前まで（確認済み）。
- Foundations（CCA-F）には公式の60問模試があるという第三者の記載がありますが、Professional では見つかっていません（未確認）。

---

## 2. 第三者の模試・問題集（すべて非公式）

本番の問題ではありません。品質はまちまちで、モデル名・機能の記述に誤りがある例も報告されています。

| サイト | 問題数・形式 | 料金 | メモ |
|---|---|---|---|
| [Szymon Paluch（ブログ）](https://szymonpaluch.com/blog/posts/claude-certified-architect-professional-practice-questions) | 63問（単一解答54・複数解答9）、解説・スコア表つき | 無料・登録不要 | **本文で「公開の試験ガイドと公式ドキュメントから自作、本番の問題ではない」と明記**（確認済み）。12/7 以降の受験向けに70問の新版がある、とも記載（確認済み、内容は未確認） |
| [CloudYeti](https://learn.cloudyeti.io/cert/anthropic-architect-professional) | 無料30問＋サインインで160問以上 | 無料（プレビュー中の表記あり） | 「Anthropic とは無関係」と明記。120分・720点・$175 の記載は公式と一致（確認済み） |
| [Udemy（日本語×英語）](https://www.udemy.com/course/claude-architect-professional-jp-ay/) | 63問×日本語3セット＋同じ内容の英語版3セット（計378問） | 有料 | 日本語で解ける唯一の模試（未確認：検索結果の記載のみ） |
| [Timo Labs](https://www.timolabs.dev/mock-exams/ccar-p) | 20問・解説つき | 無料 | 未確認 |
| [StudyTech](https://studytech.ai/blog/claude-certified-architect-professional-practice-questions) | 15問・ドメイン別 | 無料 | 未確認 |
| [PrepClubs](https://prepclubs.com/free-practice-tests/claude-certified-architect-professional) | 例題3問＋25問の診断テスト（時間制限つき） | 無料 | 未確認 |
| [CertSafari](https://www.certsafari.com/anthropic/claude-architect-professional/practice-questions) | 無料35問（全456問以上） | 一部無料 | 未確認 |
| [Examworthy](https://examworthy.com/certs/anthropic/ccar-p/practice-questions) | ドメイン別 | 一部無料 | 未確認 |
| [Preporato](https://preporato.com/free/claude-certified-architect-professional/questions) | 例題 | 無料 | 未確認 |
| [claudepractice.com](https://claudepractice.com/certifications/architect-professional) | 公式風の例題3問ほか | 不明 | アクセス時に 402 が返り、確認できず |
| [GitHub anuragsirish](https://github.com/anuragsirish/claude-certified-architect-prep) | 例題20問＋動画・要約ガイド | 無料 | Foundations 向けの可能性あり（未確認） |

**使うときの注意**

- 出題範囲は公式の7ドメイン（I19 / S17 / E16 / G14 / C14 / M13 / P7）とずれていることがあります。CCA-F（Foundations、5ドメイン）の問題が混ざっているサイトもあります。
- 解説の根拠は、必ず公式ドキュメントで確かめてください。
- 「1500問」「certified exam questions」などをうたう Udemy 講座もありますが、問題数が多いほど自動生成の割合が高いと見るのが妥当です。

---

## 3. 当サイト（ccarp-study）への反映案

- 学習ガイドとポータルに「公式例題3問（Exam Guide Section 8）」への導線を追加する（問題文は転記せず、ガイドの参照先だけ示す）。
- 第三者の無料模試（Paluch 63問、CloudYeti 30問）を「仕上げの通し練習」として資料ページに載せる。
- 12/7 からの改定の有無を確認し、改定されていれば 38 objectives との差分を問題バンクに追加する。

## 出典

- Claude Certified Architect – Professional Exam Guide v1.0（Effective July 2026）：Section 7・8・10・11・12・13
- 上の表の各サイト（2026-11-30 時点の検索結果と、一部のページ本文）
