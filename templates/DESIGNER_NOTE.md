# Playbook作成・更新テンプレート｜Designer’s Note

> この文書は2026-11-11 Q7で、対応する実行Playbookから原文のまま局所分離した設計ノートです。本文の採用済み実行規則と未採用の仮説は区別してください。通常利用では読込不要、改訂・障害調査時に取得します。出典となる旧本文はGit版履歴に残ります。 **本文中の旧「同一ファイル末尾HTMLコメントへ置く」等の記述は移設前の履歴として保存したもので、現行の配置仕様は[開発プラクティス v0.1.15](../docs/DEVELOPMENT_WORKFLOW_PRACTICES.md)または各対象の現行標準が優先します。**

【2026-12-18 本人採用】軽量実行モデルは指示文＝変数、Playbook＝定石、KB＝事実、状態＝次の行動と分担する。5項目・6機能・4状態は作者の設計基準であり既存機械状態の一括移行ではない。無応答時の再調査、保存のみの復旧を小仕事にして重複実行と人間の転記負担を減らす。短い指示による独立AI完走の効果は実測まで未確認。

通常の実行ではこの末尾コメントを読む必要はない。障害・改訂・意図の解釈で必要なら参照できる。ここに置く内容は対象Playbookの歴史・設計理由であり、新しい実行命令や承認条件ではない。
このテンプレートの既存のDesigner’s Note本文と着想例を削らず、移動して保持する。実案件へコピーするときは対象固有の設計判断へ差し替え、他案件の仮説を実行条件にしない。

【2026-12-19 本人採用】カスタムPlaybookを人間が書き換える行為には強い設計意図がある。人間が自然言語でルールを育て、AIがPython等の実行部分を軽量スプリントで追随させる共同設計を優先する。人間の変更を旧コードに合わせて消すのではなく、意図と実動をつなぎ、対象Noteに理由と実測を継承する。うまく機能した汎用改善は個人固有情報を除いて共有へのPRに還元するという本人の意思を記録する。実行規則は既存開発プラクティスを正本とし、個別改善の実証・公開許可・PR採用とは区別する。

【2026-12-19 本人採用】Draft PRを減らすことではなく、意味不明なDraftを残さないことを重視する。開始時のDraft PRと途中コミットは開発の可視化・保存・引継ぎに役立つ。GitHubを情報源とし、既存ダッシュボードを派生VIEW、秘書を滞留発見、リーダーを採否・消し込みの担当とする。1週間は見直しの目安で、機械的な終了期限ではない。二重管理や新規定期業務を増やさない。実行正本は開発プラクティス。個別環境の接続と実動は別検収。

## DESIGNER'S NOTE（デザイナーズノート／自由記述・保存ルール正式採用）

**目的**：通常の【背景】2〜3行や変更履歴に圧縮すると消える、設計者の原文・直感・パッション・違和感・意外な失敗・採用しなかった案・変更したくなった理由を、将来の改訂・反証の手がかりとして残す。合理的に説明できない着想も記録してよい。**この保存・参照ルールは正式仕様（2026-11-04 本人指示）**。ノート内の設計思想・未採用の仮説は、確定仕様・実証結果と区別する。記録だけでは命令・採用・実証・変更許可にならない。全Playbookへの一斉追加・Active化を意味しない。

- **記録する時**：創作や設計の転機、失敗から得た着想、判断が割れた時など、後の変更で意味を持つ場合。原文の引用を優先し、可能な範囲で観測事実／仮説／本人の確定判断を区別する。不要な固定フォーム、文字数、全案件への記入義務を設けない。既存Playbook内の短い自由記述で足りるなら新しい別ファイル・台帳を作らない。
- **普段の実行時**：採用済みの目的・背景・素材・禁止事項・完成条件を使う。ノート全文を毎回読み込ませず、制作AIへのプロンプトへ自動注入しない。創作担当の発想を過去の議論で過度に固定しない。
- **参照する時**：**Playbookを作成・改訂するときは、対象に既存のDESIGNER'S NOTEがあれば毎回変更前に必読**。重要な設計変更・デグレ・失敗原因調査・意図の再解釈では、必要な関連ノートも参照する。本文と現行正本・実成果を照合し、採用済み／未採用を区別する。通常の実務実行にはノートの毎回参照を求めない。
- **優先順位と境界**：本人が確定した文字・構図・素材・段階的な承認、現行の専門Playbook・安全条件を上書きしない。確定作品の変更は本人が指定した差分だけ。仮説の採用には隔離試験・実物評価・必要な承認を別に要する。非公開の経緯、人物情報、個人KBのURL・IDは公開テンプレートへ転載せず、利用者の非公開正本側に置く。

### 最初の記録例：創作を助ける「思考断絶」（2026-11-04／仮説・未検証）

着想の原文（要約へ置換せず保持）：

> 「うまく思考を断絶」
>
> 「枠の作成(オブジェクト配置)→タイトル文の『創造(創造力！)』」
>
> 「論理ではなくて、いろんなパターンを作ってみて動くかどうかをエンジニアリング的に『調整』するしかない」

**仮説**：シナリオ・PPT完成で論理の役割を終えたら、創作担当には不要な試行錯誤を引き渡さず、必要な目的・素材・禁止条件は維持する。次にオブジェクト配置の「枠」を試し、未確定のタイトル文を創造し、合成・検収する。**文脈の継承能力と、意図的な文脈の切断による創造性は両立し得る**、という探索対象である。既に確定したタイトルや素材を創造段階で書き直す許可ではない。

**実験の候補**：一度に一条件だけ変更し、(1)新チャット・別担当への引渡し量、(2)枠とタイトルを考える順序、(3)創作指示の言い方、(4)構図と文の往復調整を順次検討。実際の文脈切断と「同一チャットの役割宣言」は分けて記録する。**制作品質（人間の評価）／実行手順遵守／文脈断絶の効果**を混同しない。前回の参考画像は正式な断絶比較実験の成功証拠ではない。

**現在地**：設計仮説のみ。画像生成・Workによる再実験・CASE A改変・本人評価は本節の追加では実施していない。既存MUSE採用CASE Aは凍結し、模倣・強制採用・機械的一括書換えを行わない。

Python領域を設けるPlaybookでは、この人間側コメントをPython領域の直前に置き、Pythonの末尾に次の形式で**コード内コメント**を付す（Pythonなしの場合は不要）。
`# ADNC:DESIGNER_NOTE:PYTHON:BEGIN`
`# 通常実行では読込不要。入出力・AUTO範囲・人間本文保護・復旧の設計理由を書く。`
`# ADNC:DESIGNER_NOTE:PYTHON:END`

【設計原文の局所移設｜2026-11-11】
ADNC:NOTE_MIGRATION:20261111:PLAYBOOK_AUTHOR
出典：[移設前LEADER_WORKSHEET.md](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/5ba3a955b150d5443153dfee06ff94196e1cb54d/docs/templates/LEADER_WORKSHEET.md)。当時の採用済み判断／設計仮説／失敗の経緯を省略せず保持。通常動作時は読込不要で、改訂・障害時のみ必要な節を読む。下記は実行命令としての追加ではない。

### DESIGNER'S NOTE 追補｜「作り込みは濃く、運用は軽く」（2026-11-08）

> 「作りこみ重視、ワークシートなどのツールで品質を担保、過剰品質・検査は避ける」

**ワークシートはAIを規則で縛る審査票ではなく、必要なときに素早く正しい作業・画面・判断へ辿るための小型KB／実行ツール。** ボタンの意味、視覚的な見落とし防止、操作の流れ、分岐、機械化できる作業は、道具側に具体的に作り込む。使わない案件にその検査やフォームを課さない。作り込みの濃さと、利用者・担当AIの運用負担の軽さを**両立**させる。

新しい改善を採用するときの設計軸は、**「次のAIはこれで実務をやりやすくなるか、それとも全員の義務が増えるだけか」**。局所改善にはまず局所適用を選ぶ。本人が一案件について「はい」と答えても、全担当への汎用必須ルールの承認と見なさない。共通化するなら便利な機能・検索入口・失敗回避の知見を先に共有し、一律の事前チェック・重複承認・詳細報告は増やさない。必要な重大安全・機密・権限・不可逆操作と本人が特に指定した条件は守る。

**ハガキの設計意図（2026-12-14本人明示）**：ルールブックが詳しいことは問題ではない。実際のプレイでルールサマリーから全体像と現在地を把握し、必要なカード・ボード・専門ルール・道具を引いて進められることに価値がある。ハガキを作ればその分の総情報量は増えてよい。正本全文の毎回取得を避けられるか、必要部分への到達、実物の完成と品質、利用者／AIの負担を既存プレイテストで確かめる。必要な専門条件・例外・詳細正本は保持し、文字数ノルマ、参照禁止、追加管理を設けない。実行側の評価正本は開発プラクティスの既存「6. プレイテスト」。

補足（本人の知識チェーンの比喩）：Playbookは目的に関係する世界の知識・判断・手順・道具を結びつけるチェーンであり、ハガキはそのチェーンの全体像と入口・分岐・次の一手を示すサマリーである。世界の知識をすべて取り込むのではなく、現在の仕事に必要な文脈を選び、必要な局面から該当する正本・道具へ到達させる。新しい知識グラフや索引の管理を義務化する意図ではない。

この判断の**作成・更新側の正本**は[共有KB開発プラクティスのPlaybook・ワークシート作成更新節](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/docs/DEVELOPMENT_WORKFLOW_PRACTICES.md)。本ノートはUIと道具の「なぜ」を残し、下記の具体的なボタン設計契約は維持する。別の審査Playbookや新しい管理表を作らない。

### DESIGNER'S NOTE 追補｜説明書から使える道具へ（2026-11-10）

**設計意図／理念（開発プラクティス本文から移設）**：品質を担当AIの毎回の高度推論・大量の検査・承認儀式に頼らず、既存Playbook・ワークシート・実行ツールに作り込んで、普通の依頼を簡単に完走できるようにする。**ツールの機能が増えても、全員の遵守義務が増えるとは限らない。** これは新しい事前ゲートではなく、既存手順を作成・更新する際の設計判断である。

**設計判断の原文（開発プラクティス本文から移設）**：「次のAIが仕事をしやすくなるか／新たな管理負担が増えるだけか」で比較し、完成度・実用性・作業時間・重複と混乱・手戻りをまとめて考える。機能が便利でも、全件の開始条件にはしない。例外は重大な安全・機密・権限・不可逆操作または本人の明示的な完成条件に必要な場合。

**今回の発想（本人発言）**：
> 「単なる手順ではなく、便利なワークブックにするのがAD&Cの思想でしょ？」
>
> 「プレイブックワークシートはテキストでよくない？」
>
> 「理念の部分はデザイナーズノートに避難させて、プレイブック自体はツールにしていこう。」

**理由**：AIが説明書を読んで毎回素材・手順を組み立て直すのではなく、目的からテキストで探して候補を見つけ、必要なときだけ画像で比較し、実ファイルを取得して使えるようにする。道具の側を作り込み、現場の利用・制作の自由を軽くする。PPTアイコン集はこの設計の具体例であり、全作品へのアイコン使用命令や新しい審査・OCR義務ではない。

**実行境界**：このノートはWHYと設計の来歴を記録する場所。実際の作成・改訂手順は[開発プラクティスの当該節](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/docs/DEVELOPMENT_WORKFLOW_PRACTICES.md)、素材の発見・選択・取得は[既存アイコン探索ワークシート表D](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/skills/video-production-setup/PRODUCTION_ASSETS_GENERAL_SPEC_v0.1.md)を参照する。ノート自体から普段の制作を開始・停止・再承認させない。

### DESIGNER'S NOTE 追補｜AIと人間の二重インターフェース、進歩の土台（2026-11-10）

**着想・出典**：[2026-11-09公開の本人構想記事「玄人の『当たり前』を、次の人たちの進歩の土台に」](https://campsite7.jp/2026/11/09/adnc-progress-foundation-concept/) および2026-11-10のPlaybook／アイコン素材集の設計対話。記事は**目的と思想を説明する本人の構想**であり、教育効果や制作効率の実証ではない。

**目指す姿**：専門家には当たり前でも初めての人には難しい知識・道具・判断を、既存AIと人間が読めるPlaybookでつなぎ、最初の検索・解釈・AIへの再説明という摩擦を減らす。「便利に使って終わる」人も、「使いながら仕組みを理解して次へ進む」人も同じ入口から参加できる。**理解・改良・共有は可能性として開き、学習・GitHubへの投稿・公開は義務にしない**。AD&Cが独占することより、実現が早まり、誰かの経験が次の人の足場になることを重視する。

**二つの利用者を同時に想定する**：
- **AI向けインターフェース**：自然言語の目的から既存の知識／素材／ツールを発見し、選択、実体取得、実行、必要な確認・復旧へ進める。曖昧な暗黙知を検索語・使いどころ・原本リンク・境界条件として道具側に作り込む。
- **人間向けインターフェース**：日本語で「何をしようとしているか・どう進んでいるか・何を自分で判断できるか」を読み取れる。AI専用の不透明なコードだけを唯一の説明にせず、必要なら根拠・手順・結果・失敗から学び、提案・修正に進める余地を残す。全工程の読解を通常作業の条件にはしない。
- **共有KBとの接続**：実用上の発見・反例・失敗や修復のうち、一般化できる部分を、個人情報や私的Contextから分けて再利用可能な形で育てる。AIが次の利用者へ案内するのに必要な入口を持たせるが、利用者自身への知識提供・投稿要求はしない。

**設計上の緊張**：AIの実行だけを最適化すると、人間には意味が見えないブラックボックスになりやすい。説明を厚くしすぎると、便利に使いたい人や制作AIを妨げる。よって**実行本文は最短の道具、学びたい人には日本語の見通し、設計意図はDesigner’s Note**に分ける。定型操作は機械化し、表現・創造・最終判断の自由を残す。人が「中級者への入口」に進めたかどうかは未測定であり、成果を保証しない。

**実行への橋渡し**：Playbook／ワークシートの作成規則は[共有KB開発プラクティス](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/docs/DEVELOPMENT_WORKFLOW_PRACTICES.md)が正本。実例は[テキスト主体のPPTアイコン探索ワークシート](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/blob/main/skills/video-production-setup/PRODUCTION_ASSETS_GENERAL_SPEC_v0.1.md)を参照。このノートを制作時の全文必読・追加審査・公開義務に変えない。


【Q3逐次分離・原文保全｜Q3-LOCAL-TEMPLATE-20261111】
出典：docs/templates/LEADER_WORKSHEET.md の2026-11-11変更前Git版。以下は移設前本文の原文保全であり、通常実行では既存の専門Playbook実行節と本人最新指示を優先する。歴史的な選択肢・古い制約を新たな承認・自動実行命令にしない。

## Entry-first creation and acceptance
Before creating or substantially revising a playbook or worksheet, check existing shared/personal KB procedures and Skills for equivalent purpose; distinguish Active, Draft, superseded, and withdrawn. Define a natural-language request that should lead to the procedure, its directly fetchable canonical source, version and applicability. Treat `request → discover → fetch → execute in specified order → inspect required output → present useful result` as one deliverable. A README link alone is not automatic discovery. When a task actually calls for independent discovery or behavior verification, reuse existing Q1 (entry and document), Q2 (independent cold-start interpretation), Q3 (actual sequence and relevant safety boundaries), and Q4 (user-facing result). Do not require all four as a routine preflight for every minor change; mark untested stages as untested rather than stopping unrelated safe work. **Design for easy execution first, not more compulsory verification.** Avoid creating another registry or gate. Preserve private identifiers outside public KB.


## Human-first Playbook customization and upstream proposal (2026-11-03; user-approved design, pilot only)

Keep **human-readable natural-language instructions first**, followed by an explicitly labeled **AI execution / Python reference part** within the same Markdown file when applying the single-Playbook structural pilot. The natural-language part is the local authority for purpose, steps, decisions and stop conditions. Do not silently replace a human edit with generated content.

When a human changes the natural-language part: (1) compare it against a verified previous revision and record the changed region/hash; (2) infer the intended behavioral change from the diff and surrounding context, and ask one focused question **only when the intent materially remains ambiguous**; (3) honor the local human edit within existing safety/authorization boundaries, update dependent Python/checks and local Playbook **as an authorized reversible customization**; (4) test consistency, idempotence, recovery and actual readback, marking blocked stages NOT_RUN; (5) distinguish local customization from a proposed general improvement. Do not presume a mere text diff proves the author's intent. If the edit conflicts with a mandatory security, legal, authorization or upstream contract, preserve the human edit and report the conflict instead of silently overriding either rule.

**Upstream opt-in:** After the local change is accepted, explain any reusable generalization briefly and ask whether to submit a proposal to the AD&C main repository. No upstream Issue/PR or publication without the user's explicit opt-in for that proposal; no automatic upstream merge. If clearly local-only, do not pester the user. Do not copy private IDs, data or environment-specific settings to a public proposal. Use the existing central Issue or standard contribution route; do not create duplicate tracking systems.

**Scope:** This is a **single-Playbook design/pilot**, not a mass rewrite of existing Playbooks. The separate runner and SHA gate remain bounded tools; a Python file's existence does not mean the Markdown executes it automatically. Structural migration, local human-edit detection, semantic alignment and independent cold-start behavior must each be separately tested before claiming production PASS.



## 2026-11-23 本人採用：重要設計変更と表示範囲の継承

設計の柔軟性と採用済み判断の継続性を両立するため、重要設計の変更前だけ必要性・利害・現状維持案を人間に示すL1〜L3分類を採用。隔離試作は自由、通常改善は追加承認なし。共通ダッシュボードは書式を揃え、組織・PJ/業務・責任・管理範囲・取得時点を明示する。正本や専門業務の責任を統合する意図ではない。採用判断の実行正本は[開発基準](../docs/DEVELOPMENT_WORKFLOW_PRACTICES.md)と[共通レポート](../skills/html-report/SKILL.md)。生成器・定時環境での実装検証は別途必要。


### DESIGNER’S NOTE追補｜理念を使える行動原理に変える（2026-11-28）

本人の設計意図：理念をPlaybookで使える形に反映する。ただし理念の長文・設計理由を実行本文に混ぜて設計と日常運用を重くしない。理念・WHYを既存正本とノートに保全し、短いクレドを現場の判断補助として配置する。実行手順や道具は個別の専門性を保つ。

発端：定時実務で未実施を正確に報告して終了する現象。誠実な失敗報告自体を否定せず、未実施の発見を次の許可済み行動へつなげる。仮説は、報告作成と実務完了の混同を短い肯定的な行動原理で減らせること。原因の特定・効果の実証はまだない。既存定時実務の実取得・実操作・保存読戻し等の変化を観測する。理念の採用は本人確定、効果は検証中。新たな監査や全Playbookの一斉書換えはしない。実際の4文は標準コミュニケーションと既存テンプレートに置く。


### DESIGNER’S NOTE追補｜モデル非依存と創造性のカプセル（2026-11-28本人判断）
動画由来の改善提案①元指示の修正による再実行、②諦めた仕事の発掘、③人間の判断時間短縮は採用。④高性能モデルの進化を理由にPlaybookを減らす方式は不採用。比較的低性能・低コストなAIでも専門外の仕事に到達できるというミッションを優先する。明白な重複や実測で不要と判明した工程の局所改善は従来どおりで、成功手順・専門知識・機械化された道具をモデル性能だけで廃棄しない。
本人の着想（検証候補・未採用の運用仮説）：既存の創造性カプセルを使い、目的・固定仕様・素材・禁止事項・完成条件を保ったまま、創作部分だけに裁量を与える。初期制作・作風探索・改善で必要なら、同じ入力・固定条件から自由制作（専門手順の創作部分のみ適用しない隔離試作）と現行Playbook制作を実物として比較し、本人に選んでもらう。自由制作でも安全・権限・固定条件・権利・採用済み成果を守る。比較結果は既存Noteへ残し、優れた手法だけ局所採用する。低コストAIの再現性も必要時に別途検証し、高性能AIでの一度の成功を共通手順の削除根拠にしない。全案件2案制作や自動変更はしない。今回A/Bの実制作・人間評価は未実施。


### DESIGNER’S NOTE追補｜プレイヤーはプレイに集中する・最低限のはしご（2026-11-29 本人の設計意図）
本人の実務例：設定画面をバッチで呼び出し、そこから一二画面動かす方法をechoで表示して、必ず手元にあるチェックリスト（ワークシート）の設定値を入れる。次は設定画面を直接開く。次は設定値を入れて人間が確認する。最後は自動設定（reg add等）してコードでチェック（読戻し）する。ここまで作り込むと人間でもミスしにくい。人間でもAIでも「プレイ」に集中できるようにするのがAD&Cで大事。
本人の追加方針：「時間がないとか、とりあえずという時は『最低限』でいい。（それでも無いよりは大分良い）」「ちゃんとできなくても、『最低限のはしご』がかかってたらそれでいい」「次の人は『あ、この時はここまでしかできなかったのね』と分かれば、次の人は『それを進めるか』『そこで止まったのが正しいという結論になるか』になる」。設計者が前もって既存道具・正本・実行経路・確認方法を揃え、実行者の探索、転記、反復的な判断と検査を減らす。時間等が不足しても使える小さな支援と到達点・証拠・止めた理由・次の一手を既存欄に残す。意図的な下位段階の維持と未実施を区別し、後任は先行成功を維持して再評価する。退行を防ぐ狙いであり、無条件に退行しない保証ではない。0〜4段階と役割分担は本人の例をAIが一般化した作成担当用の具体化で、全段階の義務・成熟度評価・新管理制度ではない。自動化率でなく完成結果、手戻り、人間/AIの負担を比較する。
実装：既存開発プラクティスの道具化設計節、作成更新テンプレートの修正と道具の近傍、架空設定の参考実装 settings_tool_example.py。実CLIで手動案内→模擬手入力→checkとapply→独立checkの最終JSON一致、既存値保全、バックアップ、再実行、異常入力/既存作業先/欠落時の非破壊を15/15確認。実Windows GUI・レジストリ、実人間・低コストAIのプレイ、人間時間削減は未検証。既存専門PB・道具・Taskは変更しない。

### DESIGNER’S NOTE追補｜Playbookに内包する共通意味モデル（Ontology-lite・2026-12-02／設計意図）

**本人の構想**：組織の各レイヤーに専門Playbookがあり、全社の共通概念と関係を通して連携する。AD&Cは、Playbook群・組織標準・KB・実行ツールの**組合せの中にオントロジー相当の共有意味モデルを内包する**。別の巨大な「オントロジー正本」を並立させることが目的ではない。「Playbook作成・更新Playbook」が用語の再利用・意味衝突・関係・参照の整合を維持し、現場の通常実行に毎回の全文取得や新たな作業を増やさないことを重視する。

**命名の狙い**：自然言語の「完了」と、機械的に定義された概念「完了_C／DONE_C」を人間にも見分けやすくする。ただし `_C` は概念の識別であり、値が真であること・実務が完了したこと・検収済みであることを意味しない。既存の運用状態 `DONE`、専門Playbook独自の完了条件、権限・正本の優先順は変えない。一括置換や全用語の強制改名をしない。

**作成・改訂時に忘れてはいけない理由**：意味や関係を変えると、単一Playbookの文面が正しくても、関連する組織KB・専門Playbook・機械ツールの解釈が食い違うことがある。共通概念の定義・同義語・意味上の関係・`_C` 識別子を**新設／変更／統合／廃止**する実質改訂では、既存の対象Designer’s Note（なければ既存の案件KB・作成更新記録）へ、①旧意味と新意味、②変更理由と保持する意味、③影響するPlaybook／KB／ツールの参照、④採用済み／実験中／未決、⑤検証結果と未実施を短く継承する。誤字等の軽微修正や、意味変更のない通常利用では追加記録を要求しない。非公開の組織詳細は公開Noteに書かない。

**現在の実装と未採用の境界**：実験[PR #67](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/pull/67)では[ontology_lite.json](./ontology_lite.json)、[playbook_workshop.py](./playbook_workshop.py)、[ontology_lite_tool.py](./ontology_lite_tool.py)を既存[作成・更新ワークシート](./PLAYBOOK_TEMPLATE.md)に接続し、配送・受領・検収・完了の意味の混同を検査する小試作を行った。ローカルのCSV／JSON／Markdown変換と旧状態値保全の試験は報告済みだが、別AIが自然文だけで未誘導で参照する実運用、実組織KBへの同期・自動更新、全社の`_C`命名規約の正式採用は**未実証／未決**。本Noteの追記だけで本番機能や共通語義の正式採用としない。実行仕様は現行Playbookと専門正本を優先する。

### DESIGNER’S NOTE追補｜作成・更新後のNote更新漏れを検出する（2026-12-02／本人提案）

**本人の着想**：「チェックツールかワークシートで『デザイナーズノートの更新内容』という枠とそのチェックをすれば、変更したのにNoteへ何も触らないケースを防げる。例外は単なるバグフィックスだけ」。AD&Cにオントロジー相当の意味モデルを内包する理由に加えて、**実質変更の設計意図が次の改訂者へ継承されること**を優先する。長文の定型報告、毎回の追加審査や別台帳は望まない。

**作成者側での仕掛け**：既存ワークシートに「Designer’s Noteの更新内容」欄を置く。**仕事の完了と同時に設計理由の記録まで終えたつもりになりやすいため、項目をワークシートの冒頭、実務に取り掛かる前へ配置し「新設・実質改訂では必須」と明記する。** 着手前は設計理由の仮記入、終了時は実際のNote更新・保存読戻しと分けて確認する。設計時は予定を整理するだけでよいが、改訂の検収時には既存Noteの旧版と保存した新版を比較して、今回の理由・判断が**本当に追記された**ことを確認する。未記入、追記無し、既存文の再掲だけを成功にしない。元の仕様・意味・挙動を維持した単純なバグ修正だけは、修正理由を明示して免除可能とし、自己申告と実証を混同しない。

**限界・既存優先**：実装[check_designer_note.py](./check_designer_note.py)はローカルの旧新版と追記箇所の文字列・ハッシュを検査する。文章の良否・採否・意味の同等性や実組織KBへの反映は自動証明できない。Noteが見つからない場合は対象近傍／既存案件記録へ残す運用を優先し、普段のPlaybook使用者に実行義務を課さない。試験変更はPR #67の隔離枝のみで、main未反映・全社規則化未決。


### DESIGNER’S NOTE追補｜2026-12-04／限定採用

**2026-12-04 本人限定採用（PR #67）**：Playbook群に共通意味モデルを内包する設計思想と、作者の新設・実質改訂時のDesigner’s Note更新機構を採用。Ontology-liteの自動参照は委任・配送に関する意味の設計時だけ限定採用する。通常利用は追加読込・検査・承認なし。既存DONE/SENT/READY/UNKNOWN等、専門側の完了条件・権限・正本を維持。`_C`全社規約化・本番KB変換は未採用、audit/plan/convertは権限内の隔離試用のみ。Noteの旧理由の削除・変更は理由と既存採否参照があってもREVIEW_REQUIREDとし、自動採用しない。ツールが使えなければ旧新の手動比較で進め、独立した実務を止めない。別AI初見検証は継続し、未実測を成功としない。

判断ID=ONTOLOGY-LITE-PR67-ADOPT-20261204。目的：概念の横方向の整合と設計理由の時間方向の継承。現状維持（試験枝のみ）と比較し、実コード独立検収で改善12件が解消、追加24/24適合したため、全社展開を待たず限定採用する。根拠：[実コード検収](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/pull/67#issuecomment-7362474444)。既存設計原文を保存し、この追補が現在の採否を示す。初見到達・実組織KB・負担削減は未実証。到達不足や通常業務への負荷が観測された場合は導線だけ局所改善し、必要なら当該機能を無効化またはGit履歴から復帰する。
