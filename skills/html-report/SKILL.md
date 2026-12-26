# AD&C｜秘書・PJ・定例の表示レポート制作Playbook v0.1.4

[この手順の一括ZIP](https://github.com/Yosio-DMZ-C/AI-DODAI-Continuity/releases/download/guides-current/ADNC_html-report.zip) ・ [検証と個別取得](https://github.com/Yosio-DMZ-C/AI-DODAI-Continuity/blob/main/docs/OFFLINE_INSTALLER.md#playbook-zips)。採用範囲は本文どおり。展開だけでは実行しません。

<!-- ADNC-HTML-REPORT-20261120 -->
**適用状態**：本人正式採用（単一HTMLの人間向けVIEW/SNAPSHOTと共通オフラインPython生成ツール）。**公開されている手順・ツールの採用**と、組織内での受入・配備・利用承認は別。組織が定めた利用権限と保存先が優先。既存の秘書専用UI／PJの正本／定例の実行結果は変更しない。

> AD&Cは「完成形のない仕組みで、完成する仕事を増やす」。HTMLを新しい正本にせず、読みやすく、戻れる形で渡す。

改訂担当だけの参照（通常利用では追加読込み不要）：

```text
EDIT_REF_PHILOSOPHY=https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/README.md
EDIT_REF_DESIGNER_NOTE=https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/templates/DESIGNER_NOTE.md
EDIT_REF_UPDATE_PLAYBOOK=https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/docs/DEVELOPMENT_WORKFLOW_PRACTICES.md
```

- **カスタム優先**：社内では当該組織の正式情報分類・表示・保存・承認・配布規則、個人秘書では本人の採用済み秘書Playbookを先に適用。取得不能な非公開ルールを推測しない。
- **HTML/PDF共通体裁（2026-11-21本人採用）**：人間向け公開ガイドとの配色・印刷レイアウトは[統一制作Playbook](../visual-docs/SKILL.md)を参照。公開ガイドはGit→レンダリング済み公開HTML／任意PDFだが、秘書/PJ/定例の実データ報告は**一時HTML→一時PDF→その回の1リンク**を優先し、公開GitHub/Pages、外部プレビュー、恒久Driveに自動保存しない。画面内の「PRIVATE」表示だけで秘密保護とはみなさない。
- `AI_NAV_PY_PATH=NONE`（このPythonはナビではなく**レポート生成器**）。`REPORT_RENDER_PY_PATH=./render_report.py`、`REPORT_PDF_PY_PATH=./html_to_pdf.py`（閲覧用PDFの一時出力ツール。AI_NAVではない）。
- **秘書の決定論的前処理（2026-11-22 実装）**：既存の本ディレクトリに `SECRETARY_RUNTIME_PY_PATH=./secretary_runtime.py` を追加。`python secretary_runtime.py --state /private/verified_state.json`（状態未取得なら `--state` 省略）でJSTの当日/7日間のCalendar時刻範囲、半月期H1/H2、月次40日/30日・既回答、未決定UI有無、案件状態数をJSON出力。**接続・保存・PDF生成は行わず**、値が欠ける場合はUNKNOWN。ChatGPT等の連携AIはこの出力を使って実サービスの読取・書込を別途実行する。本人情報を公開リポジトリに置かない。秘書の実行操作と保存先は非公開の統合秘書Playbookを唯一の業務正本とする。
- **発動条件**：「秘書の今日の報告をHTMLで」「このPJをカード化」「定例業務の週報・巡回状況をHTMLで」。専門固定出力やユーザー明示の別媒体がある場合はそちらを優先する。
- **生成対象**：`kind=secretary`（予定・判断待ち・引継ぎ）、`kind=project`（既存PJ_ID/TASK_ID・優先度・実績）、`kind=routine`（既存ROUTINE_ID/EXECUTION_ID・対象期間・例外）。PJと定例はそれぞれの管理正本・分母を保ち、単純に混ぜない。

**統一ヘッダー（2026-11-23 本人採用）**：秘書・PJ・定例のHTML/PDFは共通配色・書体・余白・ヘッダー階層を維持し、管理対象の違いを明示する。上から組織名、PJ名または業務名、報告タイトル、担当責任、管理範囲、情報取得時点（タイムゾーン付き）を表示する。個人業務も組織／業務の実際の範囲を記す。入力JSONの任意追加キーは organization、project_or_work、responsibility、scope とし、既存 title、source_checked_at を再利用する。欠落は未確認と表示し、名称・責任・範囲を推測しない。既存入力との互換性、専門別の分母・正本、単一列PDF、PDFリンク1本の出口を維持する。現行の `render_report.py` は追加4キーと既存2キーを直接描画する。生成後の手作業によるヘッダー追記は不要。旧入力は維持し、追加キー未提供は未確認と表示する。重要な出力契約の変更は[重要設計変更Playbook](../../docs/DEVELOPMENT_WORKFLOW_PRACTICES.md#重要設計変更playbook2026-11-23-本人採用)に従う。

## 1. 観測と入力

1. 今回の権限で閲覧できる**既存の正本**から、対象期間・ID・現行状態・根拠・次の一手だけを取得。秘書は当日の日次記録と採用済み秘書Playbook、PJは採用された1つのWBSと既存タスク管理先、定例は既存の定義正本と**各回の実行記録**を使う。チャット内の未検証要約から最新状態を補完しない。
2. 個人・社内のURL、職員名、進捗などを**公開GitHubや第三者プレビュー、外部AIへ自動転送しない**。社内情報は社内承認済みのツールと保存先だけで処理する。外部公開用サンプルには架空データだけを使う。
3. 入力はUTF-8 JSON。必須：`kind`、`title`、`snapshot_date`、`source_checked_at`、`source_label`。任意：`source_url`（HTTPSのみ）、`visibility`（既定private）、`summary`、`handoff`、`items`（配列）。各itemは`title`必須、`id / priority(P0,P1,P2,OTHER) / period（定例の対象期間） / due（PJの期限） / status / owner / next_action / evidence / source_url`を任意指定。既存の元IDを入れ、新IDを採番しない。欠落は未確認と記す。
4. **分母の区別**：PJ＝対象のTASK_ID、定例＝予定された実行回ID。欠損・遅延・UNKNOWNとDONEを混同しない。進捗率を資料が提供していなければ推測計算しない。

## 2. 作成（Pythonが使える場合）

```shell
python render_report.py example_synthetic.json report.html
```

- `render_report.py`はPython標準ライブラリのみ。**外部CDN／外部フォント／外部画像／通信API不要**で、HTML・CSSとフィルタ・全文コピー用JavaScriptを一つのファイルに生成する。外部の正本の取得、ログイン、権限付与、送信、共有、実行スケジュール、本人や職員への査定、帳票の編集は行わない。
- 入力JSONは会社の許可された作業環境・フォルダに置く。元情報や実URLを**この公開リポジトリに書き戻さない**。HTMLは生成環境の一時作業場所に置いてよい。後述のPDF閲覧導線ではHTMLのDrive等への永続保存は要求しない。HTML自体を明示依頼された場合のみ権限内の保存先を使用。出力先のアクセス権は保存先システム側で保証する（HTML内のPRIVATE表示はアクセス制御ではない）。
- Pythonが禁止／利用不能なら、同じデータ項目と表示条件で権限内のHTML制作を行い、未検証機能をPASSにしない。会社にPython導入やマクロ実行を強制しない。


**秘書の日次生成・部分障害復帰（2026-12-02、共通実装）**：本体mainの[secretary_dashboard.py](https://github.com/Yosio-DMZ-C/AI-DODAI-Continuity/blob/main/skills/html-report/secretary_dashboard.py) と同ディレクトリに本Playbookの [secretary_runtime.py](secretary_runtime.py)、[render_report.py](render_report.py)、[html_to_pdf.py](html_to_pdf.py) の互換4ファイルを配置して使う。Python 3.10以降。認可済み取得機能で本文を実取得し、今回の実行環境に実ファイルとして配置、取得元・版・内容の照合後に起動する。許可された単一取得束を使う場合も同じ内容・CLI契約を維持し、非公開の設定・保存先・認証情報・実データを共有側に置かない。接続不可時は検証済み同版の添付／取得済み束、または互換性を検証済みの旧4ファイル一式へ切替。接続制限は迂回しない。

```shell
python secretary_dashboard.py input.json --out-dir out
````

入力は利用者の既存10欄ワークシート（`sections["1"]`〜`sections["10"]`、各status/evidence/owner/next_action/source_url、必要時items/due、前回取得済みのprevious_sections等）。出力はJSON・HTML・TXT・PDF・実行ログ。ReportLabが利用可能なら日本語単一列PDFを直接生成し、失敗時は既存Chromium変換を試す。HTML/PDF不調でも取得済み情報によるテキスト報告・既存業務の実行・日次保存読戻しを続ける。Pythonは入力の変換だけを担当し、アカウント取得、既存KB更新、送信、定時実行、対話UI押下、意味判断は行わない。UNKNOWN／NOT_RUN／実エラーと0件・完了を区別。利用者の個別業務・定時設定・権限・正本は非公開の既存Playbookを優先する。

## 3. 人間への標準の出口：一時PDFリンク1本（2026-11-21採用）

**利用者向けの方針**：秘書／PJ／定例で「まず見やすいダッシュボード」が目的の場合、既存正本 → Pythonで単一HTMLを**内部生成** → PythonでA4縦PDFへ変換 → **実在するPDFのリンクを冒頭に1本だけ**示す。HTMLリンク、PNGリンクを同時に並べない。チャット本文の短い実績報告、秘書専用の一問一答／4択／月次案内はその後で従来どおり続ける。PDFはVIEW/SNAPSHOTであり、データ正本や操作用の4択ではない。

**実行入口（中間HTMLは利用者に提示しない）**：

```shell
python render_report.py input.json /tmp/adnc_view.html
python html_to_pdf.py /tmp/adnc_view.html --output /tmp/adnc_view.pdf --no-web-logo
```

- `html_to_pdf.py` は**Python＋Playwright＋Chromium**を使う任意の実行ツール。利用可能な同等のHTML→PDFエンジンを使ってもよい。Python標準ライブラリだけでPDFが生成できるとは主張しない。上の例は `--no-web-logo` で公式ロゴのWeb取得を省く。通信可能で公式ロゴを取得してよい環境ではこの指定を外せる。検証済みのローカルPNGは `--logo-file` で指定できる。**Pythonやブラウザーの導入を全AI・全端末へ強制しない**。各AIがその実行環境の一時ファイルリンクを提供できる場合に限り使う。
- 変換後PDFは**単一列・上から下への読み順**。スマホでページ送り／連続スクロールしやすく、A4印刷も可能にする。横段組・左右2列・4列メトリクスをPDFに残さない。長さは自然改ページ、**1ページへ圧縮しない**（6ページでもよい）。詳細折りたたみは印刷時に展開し、PDF上で押せないコピー／アクションボタンは隠す。正本リンクと日本語の文字選択は維持する。
- **公式AD&Cロゴは任意**：実取得できる場合だけ、既存公式PNG `https://campsite7.jp/wp-content/uploads/2026/11/adnc-logo-compass-wordmark-20261016-684f1714.png` または検証済みローカル原本を小さく配置。見た目の近いロゴを生成して代用しない。ネットワーク・権限・画像形式で取得できなければ**ロゴ無しでPDFを完成**させ、失敗扱いにしない。公式配色の既存デザインは維持する。
- **報告の保存・公開は原則しない（2026-11-21本人明示）**：PDF・HTMLはその会話／実行環境内の一時成果物とし、利用者には生成済みPDFの1リンクを渡す。公開GitHub/Pagesへのアップロード、Google DriveへのHTML/PDF重複・恒久保存、外部レンダリングサービスへの秘密情報送信はしない。本人が特定の保存先へ明示依頼した場合だけ、その権限内で例外処理。一般ガイドの公開原本管理とは明確に分ける。新規タスク／台帳は増やさない。公開用汎用コードに個人情報を記録しない。
- **リンク表示の条件**：PDF生成・実ファイル存在／必要最低限の表示検査ができ、実際に受け取れるリンクが得られたら `［今日の秘書ダッシュボード（PDF）］` のように**PDFだけの実リンクを最初の返答に示す**。存在しない `sandbox:` や推測したURL・過去の日付のPDFを当日版として表示しない。チャット実行環境にファイル添付経路がなければ、生成できた事実と配布不能を区別し、代替は**従来のテキスト報告だけ**とする（HTMLリンクへ勝手に切り替えて選択肢を増やさない）。
- **別用途の明示依頼は優先**：開発者がHTMLそのもの、編集用素材、本人が認可したWebレンダリングを明示要求した場合はその目的に応じHTMLを渡してよい。その際はURLの直接描画可否とDriveのファイル保存リンクを区別する。PDF単一リンクの標準が、HTMLの内部生成・保守・AI再利用を禁止するわけではない。

### Human View｜HTMLの表示経路（2026-12-11・Universal Guide v0.2実証）

**対象**：人間がWiki・Work Board・ダッシュボード・Universal Guideなどの**対話できるHTML画面**を求めたとき。既存の秘書/PJ/定例の**一時PDF 1リンク優先**、専門固定UI、本人の明示媒体、情報分類・保存先制限は変更しない。

1. 現行のMarkdown・JSON等の**既存正本**から、閲覧用HTMLを生成する。HTMLは派生VIEWであり、正本更新・自動同期の代替にしない。
2. 利用中のAIが**ネイティブHTMLレンダリング／プレビューを実際に提供できる**なら、まずその機能でHTMLの**描画済み画面**を提示する。生成コードの貼付やファイル名だけで「表示した」としない。能力はAIの名称で推定せず、今回の利用環境で観測する。
3. ネイティブ表示が使えない場合は、権限内で**ブラウザから開ける単体HTML**を添付・提供する。ファイル保存サービスの閲覧URLでソースタグが並ぶ場合は描画成功と判定しない。さらに**共有URLによる閲覧が必要**な場合だけ、既存の**認証付き**HTTPS配信を検討する。非公開KBを公開GitHub/無認証ホスティングへ移さない。
4. 初期データの件数・状態、検索・タブなど主要操作、モバイル幅の表示を**レンダリングした画面**で確認する。HTML作成成功・PDF生成成功・利用者端末での実表示は別判定（PASS／FAIL／NOT_RUN）。未更新日数0日・更新日不明の標準表示など、案件ごとの既存仕様を維持する。

任意のAIナビ表現：`{"view":"universal_guide","render":"auto","preferred":"native_html","fallback":"standalone_html","stale_days":0,"include_unknown_dates":true}`。これは**動作希望の宣言**であり、非対応AIにレンダラを追加したり、表示成功を自動保証するものではない。通常利用に追加ソフト・新規管理業務・毎回の全文読込を要求しない。

## 4. 最小検収と再開

1. 正本のID・件数・優先度・状態・時点・出典が、生成したHTML／PDFの表示と合うことを確認する。欠落／不明を推測で補わない。
2. PDFの生成実体・ページ数・**単一列の縦順表示**・日本語の文字表示・文字選択・元正本へのリンクを可能な範囲で検査。別スマホ実機で未検証ならその部分はNOT_RUN。ロゴの取得可否は**非致命的**。
3. 利用者に示すPDFは実存在する**1リンクだけ**。HTMLは内部中間物のまま残す。元正本・秘書の4択／月次・PJのWBS・定例の実績は不変。PDFが使えない環境でも既存日次実務とテキスト対話を止めない。
4. 結果と問題・次の一手は既存案件／日次記録へ必要な短い事実だけを戻す。新しい台帳、永続HTML、承認ゲートは作らない。未実測の手順を成功済みと記さない。

**初回の範囲限定実測（2026-11-21）**：既存11月20日秘書HTMLをPythonでChromium PDF変換して、A4・縦単一列・6ページ・文字選択可能・正本リンク9件・HTTP外部要求0件を確認。**公式ロゴのWeb取得は環境の名前解決制限で未成功**、ロゴ無しで完成。実端末での閲覧と次回日次Automationでの一気通貫PDF生成・添付はNOT_RUN。既存 `render_report.py` の架空入力での3種HTML生成PASSは保持するが、秘書現物HTMLを同Pythonが作成したとは主張しない。

## 5. 配布・社内移植時の固定境界

- 公開の**汎用Playbookとコード**は、社内の`99_inbox/`等に取り込む**候補**。組織の承認なく`approved`へ昇格させず、社内の4列List／registry／playbooks.tsvを壊さない。法人・個人の実データを付属せず、サンプルは架空データのみ。
- 社内のPJ定例管理は[組織業務計画Playbook](../project-management/SKILL.md)を優先。「正式採用」の対象は**人間用表示・制作道具**であり、組織の会議設計・監督・人事評価を勝手に変更する権限ではない。
- 運用でPython禁止、Content Security Policy（CSP）やSharePointスクリプト制限がある場合は当該枝だけ`NOT_RUN`。**セキュリティ制限を回避しない**。内容静的閲覧は継続可能なら継続する。

**検収の初期実績（2026-11-20）**：架空入力を使ったPython生成・HTMLエスケープ・HTTPS判定・3種のkind出力はローカル試験PASS。実社内環境の受入・SharePointでのHTML直接表示・ブラウザーの本人押下・別AI利用はNOT_RUN。秘書/PJの既存11月20日版HTMLは**デザイン参考の現物**であり、本Pythonで元現物が生成された証拠ではない。

### 構成可視化（Topology VIEW）｜2026-12-18 追加

既存HTMLレポートPlaybookの拡張用途として、**組織・担当・KB・Playbook・道具・定時実行・配送・返却・復旧**を単体HTMLの派生VIEWで表示する。既存の `secretary/project/routine` 生成契約・秘書PDF出口・既存Wiki生成器は変更しない。構成図のためだけに別の管理正本やTaskを設けない。

**実務**：現行GitHub、認可済み個人KB、実際のTask設定と可能なら受領・成果ログを必要な範囲で取得。旧Wikiや図と照合し、入力JSONの `nodes` と `edges` に根拠・観測日時・正本リンク・状態を記録。設計文書の `documented` と実設定の `active/paused/observed`、不一致 `mismatch`、受領未実証 `unverified` を区別。設定上activeでも配送・受領・実行完了は未証明とする。

**表示**：一つの入力JSONからノード図・経路一覧・異常一覧・同じHTML内の `script#topology-data[type="application/json"]` を同時に生成する。AIは埋込JSON、人間はカード・表・リンクを読む。公開可能な汎用形式と、認可済み保存先限定の実データを分離し、秘密・個人KB本文・Taskの非公開指示を公開Gitへ複製しない。既存 `render_report.py` は3 kind専用のためその引数を無理に変更せず、必要最小限の独立オフラインPython生成器を使用してよい。既存Wiki生成器との互換は現物取得まで未確認とする。

**更新タイミング**：既存巡回で関係する正本・担当・実設定に変化が観測されたときだけ比較し、旧担当参照、担当なし、pausedの配送先、受領根拠なし、復旧・再開先なしを抽出。同値なら再生成・追記を省略し、差があれば元の入力JSONを局所更新→再生成→表示と埋込JSONの一致を検収→既存VIEWを権限内で差し替える。停止した巡回の自動更新を想定しない。旧Task再開・配送修復・新規Task作成は別工程であり、このVIEW生成で行わない。

**検収**：JSON ID一意・辺の両端実在／HTMLとJSONのノード・辺件数一致／PC・モバイル表示／別AI読取／正本の観測日時・設定との照合／一項目変更からの差分再生成を個別PASS・FAIL・NOT_RUNで記録。既存HTML自体を編集して正本の代わりにしない。失敗時は元JSON・正本に戻し、生成のみ安全に再実行。結果と次の一手は指定済みREPORT_TOへ保存・読戻し。
