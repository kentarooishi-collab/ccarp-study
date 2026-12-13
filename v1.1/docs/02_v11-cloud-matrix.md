# CCAR-P v1.1：4大クラウド配置先・実行基盤・機能パリティ完全比較表

- **位置づけ**: `CCAR-P_Exam_Guide_v1.1_effective_2026-12-07.pdf` で最大の新規・強化論点となった **Domain 1「Deployment Surface and Agent Runtime Selection」** および **Domain 5「Architectural Controls for Compliance Obligations」** の完全リファレンス。
- **確認基準**: 公式ドキュメント（`platform.claude.com` / `anthropic.com`）の検索確認結果および既存検証済み出典に基づく。提供形態・リージョン・契約形態・プレビュー更新により変動しうる項目や本調査で一次仕様の網羅表を直接確定できなかった細部は **`要公式確認`** と明記している。

---

## 1. 最重要の前提原則（試験での判断ルール）

Exam Guide v1.1（Sample 1 含む）では、以下の **制約の優先順位（拘束力＝binding constraint）** と **トレードオフの必然性** が問われる。

1. **クラウド境界内のデータレジデンシー（既存のクラウド認証・データ境界からモデル入力を出せない要件）はハード制約**
   - `ZDR`（Zero Data Retention）は「**データを保持する期間**（0日・非保存）」の取り決めであり、「**どこで推論処理されるか**（データ所在地）」は満たさない。
   - **Anthropic API** には `inference_geo: "us"` があるが、「特定の自社契約クラウド境界（AWS / GCP / Azure インフラ内）」に留める要件には合致しない。
2. **「クラウド配置先を選ぶ＝機能ラグとランタイム自前運用を受け入れる」**
   - クラウドマーケットプレイス／クラウド事業者ホスト（Bedrock / Google-managed Vertex AI / Hosted on Azure の Foundry）を選ぶと、**最新機能の提供ラグ（feature lag）** や **一部のサーバーサイドマネージド機能（Managed Agents, Batch, Skills, Files API 等）の非対応** が生じ、エージェントループやセッション状態は自前（Messages API loop / Agent SDK 等）で持つトレードオフが発生する。
   - したがって **「クラウド境界内レジデンシー要件と Anthropic ホスト型ランタイム・最新機能即時利用をトレードオフなしで同時に満たす」選択肢は誤答** である。
3. **同一クラウド名でも「誰がホスト・データ処理するか（Data Processor）」で挙動が変わる**
   - 特に **Microsoft Foundry** には **`Hosted on Azure`** と **`Hosted on Anthropic`** の2形態があり、機能パリティとデータ処理境界が大きく異なる。AWS / GCP でもクラウド事業者管理エンドポイント（Bedrock / Google-managed Vertex）と、Anthropic 運営のマーケットプレイス経由（Claude Platform on AWS / Anthropic-managed on GCP）で機能差が出る場合がある。

---

## 2. 配置先（Deployment Surface）× コンプライアンス・データ制御 比較表

| 比較項目 | Anthropic API（First-Party） | Amazon Bedrock（AWS Managed） | Google Vertex AI（Google Managed） | Microsoft Foundry（**Hosted on Azure** / **Hosted on Anthropic**） |
| --- | --- | --- | --- | --- |
| **データ処理主体（Data Processor）** | **Anthropic**（Anthropic 商用規約・DPA） | **AWS**（AWS 規約・VPC/IAM 境界内で処理） | **Google Cloud**（GCP 規約・プロジェクト境界内で処理） | **Hosted on Azure**: Azure インフラ上で推論（Anthropic が処理者／Azure 境界・Entra ID・Azure 請求）<br>**Hosted on Anthropic**: Anthropic インフラ上で推論（Foundry 経由課金） |
| **最新モデル・ベータ機能の即時性** | **最速（基準）** | ラグあり（AWS 展開順・リージョン差あり） | ラグあり（Global/Multi-region が先行、Regional は旧世代中心の場合あり） | **Hosted on Anthropic** は比較的高追従／**Hosted on Azure** は機能・モデルラグあり |
| **Data Residency / `inference_geo`** | **`inference_geo`**（`"global"` 既定 / `"us"`）＋ワークスペースの **`allowed_inference_geos` / `default_inference_geo`**（非許可値は 400 拒否）。Claude 4.6以降の `"us"` 固定は **1.1倍料金**。静止データ場所（Workspace geo）は作成時固定で変更不可 | `inference_geo` パラメータは**非適用**。**AWS リージョン・エンドポイント・推論プロファイル**で推論場所を制御 | `inference_geo` パラメータは**非適用**。**GCP リージョン／マルチリージョン／グローバルエンドポイント**で制御（専用リージョン容量はコスト上乗せあり） | `inference_geo` パラメータは**非適用**。**Hosted on Azure** で米国内に留める場合は **US Data Zone** 等の Azure デプロイメント構成で制御 |
| **ZDR（Zero Data Retention）** | **対応（組織単位で有効化・対象機能表あり）**。ただし Legacy ZDR は**対象外機能（Batch・Files API・Managed Agents 等）を 400 で拒否せず**、使うとその機能の保存方針が適用される。安全検知（最長2年等）・法令例外あり | AWS 側データプライバシー規約に基づきプロンプト/応答を非保持・学習不使用（※詳細保持例外は AWS 契約・Bedrock 機能ごとに**要公式確認**） | GCP 側エンタープライズプライバシー規約に基づき非保持・学習不使用（※プロンプトキャッシュ等のメモリ保持や機能別条件は GCP 契約で**要公式確認**） | 構成（Hosted on Azure vs Hosted on Anthropic）と契約により適用形態が異なる（Azure 境界では規定データゾーン内で処理、詳細は**要公式確認**） |
| **HIPAA / BAA** | **HIPAA readiness（組織単位・有効化は恒久で無効化不可）**＋ Anthropic BAA。**対象外機能（Batch・Code Execution・Files API・Managed Agents 等）を含む要求は 400 で拒否** → 一般用途と別組織に分離必須 | **AWS BAA** 対象（AWS の HIPAA 適格サービス構成に準拠して利用） | **Google Cloud BAA** 対象（GCP の HIPAA 適格構成に準拠） | **両形態とも対象可**（ただし **Anthropic との直接 BAA 締結** ＋ アカウントチーム経由での **Azure サブスクリプションへの HIPAA 有効化** が条件） |
| **FedRAMP High** | 直接の一般商用 API とは別枠の政府向け提供経路（例：FedStart 提携等。利用条件は**要公式確認**） | **AWS GovCloud (US) 等で FedRAMP High / Moderate・DoD IL2〜IL5 対応**（ただし **特定モデルから順次認可** であり全モデル即時対象ではない点に注意） | **Google Cloud Assured Workloads 等を通じて FedRAMP High / DoD IL2 認可**（対象リージョン・モデルは公式一覧で**要公式確認**） | Azure Government / Foundry 側の認可範囲は提供形態・時期により変動（試験時点の対象モデルは**要公式確認**） |

---

## 3. 配置先 × 機能パリティ（Feature Parity）比較表

| API / プラットフォーム機能 | Anthropic API（First-Party） | Amazon Bedrock | Google Vertex AI（Google Managed） | Microsoft Foundry（**Hosted on Azure** vs **Hosted on Anthropic**） |
| --- | :---: | :---: | :---: | :---: |
| **Messages API 互換** | **○**（`/v1/messages`） | **○ / △**（`bedrock-mantle` は `/anthropic/v1/messages`、`bedrock-runtime` は `InvokeModel` / `Converse`） | **○**（`AnthropicVertex` 経由 Messages API 形式） | **○**（Azure Foundry エンドポイント＋標準 SDK 接続） |
| **Prompt Caching** | **○**（5分書込1.25倍・1時間書込2倍・読込0.1倍等、最小長512〜4,096トークン。**ZDR/HIPAA 対象**） | **○**（Bedrock Converse キャッシュポイント等で対応。最小トークン長・モデル別条件は Bedrock 仕様準拠） | **○**（`cache_control` 明示キャッシュ対応） | **○**（両形態とも対応） |
| **Extended / Adaptive Thinking** | **○**（ツールループ時は `thinking` ブロックを無修正で返却必須） | **○** | **○** | **○** |
| **Structured Outputs** | **○**（`output_config.format` JSONスキーマ / strict tool use。`refusal`・`max_tokens` は要 `stop_reason` 確認） | **○**（対応モデル・`bedrock-mantle` 等で提供。※一部エンドポイント・最新モデル差は**要公式確認**） | **○** | **△ / 要公式確認**（一部機能はプレビュー・段階提供の可能性あり） |
| **Message Batches API（50%オフ）** | **○**（最大24h・**29日保持**。Prompt Caching 併用可。**ZDR・HIPAA 対象外**） | **○（別API）**（S3 入力＋`CreateModelInvocationJob` による Bedrock Batch Inference。モデル/リージョン制約あり） | **✕**（Google Managed Vertex AI では非対応） | **✕**（Foundry 全体で非対応） |
| **Code Execution（サーバーサイド）** | **○**（サンドボックス内 Python/Bash。**HIPAA 対象外**） | **△ / 代替**（Anthropic API 同等のサーバーツールではなく、Bedrock AgentCore Code Interpreter 等・自前環境を検討。要公式確認） | **✕**（サーバーサイド Code Execution 非対応） | **Hosted on Azure**: **✕**（非対応）<br>**Hosted on Anthropic**: **○ / 要公式確認** |
| **Files API** | **○**（削除または期限までサーバー保存。**ZDR・HIPAA 対象外**） | **△ / 代替**（Messages API のインライン入力や S3 連携を使用。Anthropic Files API 互換性は**要公式確認**） | **✕**（Files API / URL ソース非対応） | **Hosted on Azure**: **✕**（非対応）<br>**Hosted on Anthropic**: **○ / 要公式確認** |
| **Agent Skills（API `container` 経由）** | **○**（最大20スキル読込、段階的開示） | **△ / 代替**（AgentCore / 自前 Agent SDK 側での実装が中心。API ネイティブパリティは**要公式確認**） | **✕**（API 側 Agent Skills 非対応） | **Hosted on Azure**: **✕**（非対応）<br>**Hosted on Anthropic**: **○ / 要公式確認** |
| **Web Search / Web Fetch ツール** | **○**（最新版・動的フィルタ・キャッシュ回避含む） | **△**（モデル・統合形態により制限、要公式確認） | **○**（対応モデルでサポート） | **Hosted on Azure**: **△**（旧版 `web_search_20250305` / `web_fetch_20250910` のみ、動的フィルタ等不可） |
| **Server-side Fallbacks（`fallbacks`）** | **○**（※対象は安全分類器の `refusal` のみ。`429`/`529` は対象外） | **✕**（クライアント側で実装） | **✕**（クライアント側で実装） | **✕**（Foundry 全体で非対応、クライアント側で実装） |
| **Claude Managed Agents** | **○**（パブリックベータ。**ZDR・HIPAA 非対象**） | **✕**（AWS 側ではセルフホスト／AgentCore 等を利用。※AWS マーケットプレイスの Claude Platform on AWS 対応有無は**要公式確認**） | **✕**（Google Managed Vertex AI 非対応。※Anthropic-managed on GCP 経路は要公式確認） | **✕**（Foundry 全体で非対応） |
| **Admin / Compliance / Models API** | **○**（Usage Export・ワークスペース制御等） | 各クラウド固有の管理 API（AWS IAM/CloudWatch 等） | 各クラウド固有の管理 API（GCP IAM/Logging 等） | **✕**（Foundry では Anthropic Admin/Compliance/Models API 非対応、Azure 管理系を使用） |

> **注記（Claude Platform on AWS / Anthropic-managed on GCP）**: 一部の公式ドキュメントでは、AWS / GCP 上でも「クラウド事業者ホスト（Bedrock / Google Managed）」とは別に「Anthropic 運営経路（Claude Platform on AWS / Claude Models on Google Cloud Anthropic-managed）」が案内されており、後者はファーストパーティ API に近い機能・`inference_geo`・Managed Agents 等を利用できる場合がある。試験で「クラウド事業者の既存境界・Billed/Governed 境界（Bedrock / Vertex AI / Foundry Azure-hosted）」が問われた場合は、上表の**クラウド側制約**を基準に判断する。

---

## 4. 実行基盤（Agent Runtime）3パターンの比較表

| 比較軸 | ① Messages API 自前ループ（Custom Loop） | ② Self-hosted Agent SDK / Headless Claude Code（`claude -p`） | ③ Claude Managed Agents（Anthropic Hosted） |
| --- | --- | --- | --- |
| **ホスティングと運用責任** | **完全自社管理**。API 呼出ループ・ツール実行環境・状態保存・リトライ・冪等性をすべて自前実装 | **自社インフラ／CI ランナー上**。エージェントループ・内蔵ツール（Bash/Edit/Read）・フック・権限管理は SDK / CLI が提供、実行環境と状態管理は自社 | **Anthropic フルマネージド**（Agent / Environment / Session / Events）。コンテナ型サンドボックス・状態永続化・組み込みコンパクションまでお任せ |
| **状態（Session State）の所在** | 自社 DB / メモリ（会話履歴・ファイル・チェックポイントを自前管理） | 自社ホストのディスク／セッションストア（外部メモリファイルや独自 DB と連携） | **Anthropic サーバー側にセッション状態を保存**（長時間・非同期セッションに対応） |
| **サンドボックスとツール実行** | 必要な場合のみ自社で隔離実行環境（コンテナ・VM等）を構築 | 自社コンテナ・OS サンドボックス・`permission-mode`（`dontAsk` 等）・hooks・`--allowedTools` で制御 | Anthropic 管理下のコンテナ環境（Bash・ファイル操作・Web 等）が標準付属 |
| **コンプライアンス適合（ZDR / HIPAA / クラウド境界）** | **最も広い**。全4配置先（API / Bedrock / Vertex / Foundry）で ZDR・HIPAA・クラウド境界レジデンシーに適合可能 | **広い**。推論先を API / Bedrock / Vertex / Foundry へ向け替え可能で、データを自社クラウド境界・CI 内に留められる | **制約が厳しい**。ホスト版は **ZDR 非対象・HIPAA 非対象**。また Foundry 非対応など配置先が限定される（※Self-hosted Managed Agents 構成では `inference.provider` で bedrock/vertex/foundry を指定する選択肢もあるが、セッション自前ホストとなる） |
| **適用が向くユースケース** | 厳格な独自オーケストレーション、低遅延ワークフロー、決まったツールだけを使う業務 API バックエンド、全クラウドでの厳密なデータ境界遵守 | コーディング・リポジトリ調査・ドキュメント生成・CI 自動修正（`claude -p`）、自社 VPC 内でエージェントループを持たせたい場合 | 自社でサンドボックスやセッション永続基盤を持ちたくない長時間・非同期の汎用タスク（**ただし ZDR/HIPAA/クラウド境界規制がない場合に限る**） |

---

## 5. シナリオ別の即断フローチャート

試験本番で「配置先」や「実行基盤」を1分43秒以内に迷わず決めるための判定フローである。

```mermaid
flowchart TD
    S["要件を読み取る"] --> Q1{"1. 自社契約の特定クラウド境界内に<br/>入力・推論を留める必要があるか？<br/>（既存認証・クラウド課金・境界レジデンシー）"}
    Q1 -- "Yes" --> C1["配置先は対象クラウド一択<br/>AWS: Bedrock / GCP: Vertex AI / Azure: Foundry (Hosted on Azure)"]
    C1 --> C2["トレードオフを受容：<br/>• 最新機能ラグあり<br/>• Anthropic Managed Agents (ホスト版) は不可<br/>• Batch / Skills / Files / CodeExec の非対応に注意"]
    C2 --> R_SELF["実行基盤は自社運用：<br/>Messages API 自前ループ or Self-hosted Agent SDK / Claude Code"]

    Q1 -- "No (Anthropic API 利用可)" --> Q2{"2. 米国推論限定 (Data Residency) が必要か？"}
    Q2 -- "Yes" --> C3["Anthropic API で<br/>workspace: allowed_inference_geos=['us']<br/>+ inference_geo='us' (1.1倍料金)<br/>※ZDRだけでは所在要件を満たせない！"]
    Q2 -- "No" --> Q3{"3. ZDR または HIPAA (BAA) が必要か？"}

    C3 --> Q3
    Q3 -- "Yes (HIPAA / ZDR)" --> C4["Anthropic Managed Agents (ホスト版) は不可！<br/>• HIPAA組織は非対応機能 (Batch/CodeExec/Files) で 400 エラー → 別組織へ分離<br/>• Legacy ZDR は非対応機能 (Batch 29日/Files) を拒否せず適用外となるので使わない<br/>• Prompt Caching は ZDR/HIPAA 両対応"]
    C4 --> R_SELF

    Q3 -- "No" --> Q4{"4. 自社でセッション状態や<br/>サンドボックス基盤を持ちたくないか？"}
    Q4 -- "Yes (長時間・非同期・運用レス重視)" --> R_MA["Claude Managed Agents (Anthropic API)<br/>※ただし将来 ZDR/HIPAA 要件が付けば移行が必要"]
    Q4 -- "No (細かな制御・CI・定型フロー)" --> R_SDK["定型・軽量API → Messages API ループ<br/>コード/ファイル/長時間自律・CI → Agent SDK / headless Claude Code (dontAsk + allowedTools)"]
```

---

## 6. 本番で狙われる「配置先×機能×コンプライアンス」ひっかけパターン 7選

1. **「ZDR を契約したのでデータレジデンシー（米国内処理・クラウド境界内処理）も満たせる」→ 誤り**
   - ZDR＝保持期間（0日）。処理場所（Data Residency）は `inference_geo`／クラウドリージョン／Azure US Data Zone の問題。
2. **「HIPAA 組織で PHI を抜いた一般社内文書だけ Batch API / Code Execution を呼ぶ」→ 誤り（400エラー）**
   - HIPAA readiness は**組織単位**かつ恒久設定。PHI を含むかどうかに関係なく対象外機能を含む API リクエスト自体が 400 で拒否されるため、**一般用途の別組織を作る**のが正解。
3. **「Legacy ZDR なら対象外機能も API が止めてくれる／すべて保存されない」→ 誤り**
   - HIPAA と違い、Legacy ZDR は Batch（29日保存）や Files API（明示削除/期限まで保存）を **400 で拒否せずに通してしまう**。知らずに使うと ZDR の外にデータが残る。
4. **「Anthropic API のデフォルト推論先は米国内（`us`）である」→ 誤り**
   - デフォルトは `"global"`。米国内限定にするには `inference_geo: "us"` の指定と、設定漏れ防止のためワークスペース単位の `allowed_inference_geos: ["us"]` が必須。
5. **「Microsoft Foundry で Azure ホストを使いつつ、Managed Agents と Agent Skills と Files API をフル活用する」→ 誤り**
   - Foundry 全体で Managed Agents と Batch API が非対応。さらに **Hosted on Azure** では Agent Skills・Files API・Code Execution も非対応となる。
6. **「529（過負荷）や 429（レート制限）対策として Anthropic のサーバー側 `fallbacks` パラメータを有効にする」→ 誤り**
   - サーバー側 `fallbacks` が作動するのは**安全分類器による拒否（`refusal`）のみ**。529/429 対策はクライアント側での `retry-after` 遵守・ジッター付き指数バックオフ＋上限付きクライアント側別モデル切替。
7. **「FedRAMP High のため Bedrock GovCloud に移せばすべての最新 Claude モデルがそのまま使える」→ 誤り**
   - GovCloud（および Vertex AI の FedRAMP High 環境）での認可対象は**特定のモデル・特定リージョンから段階的**に追加されるため、対象モデルと提供経路を公式ドキュメントで確認する必要がある。
