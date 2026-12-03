# AD&C Ontology-lite｜命名・監査・安全な変換（試験版）

**用途**：Playbookを作る／更新するとき、組織ごとのKBで使う概念の意味を揃え、既存の実行状態を壊さずに表記を点検する。通常業務で毎回実行しない。標準Playbook・Designer’s Note・組織の権限が優先。

## 最小ルール

- `完了`：自然言語の普通の言葉。
- `完了_C`：コンピューターに意味を定義した概念の日本語表示名。
- `DONE_C`：その概念の機械向けID。`_C`は「機械的定義あり」の印で、**完了した証拠ではない**。
- `status: DONE`：既存のシステム実行状態。**改名しない**。`DONE_C`を状態値にすると既存処理を壊す可能性がある。

この版は配送・受領・検収・完了の関係だけを扱う**試験モデル**。他の語すべてに `_C` を付ける規則ではない。

## AI用の発見入口

通常のPlaybook利用時は不要。**作成・改訂**時は、既存の[作成更新プラクティス](../docs/DEVELOPMENT_WORKFLOW_PRACTICES.md) → [作成更新ワークシート](./PLAYBOOK_TEMPLATE.md) → `playbook_workshop.py design` を使用。配送・JOB・DONE_C・完了_C・概念IDなどの意味定義が関連する場合だけ、同じディレクトリの `ontology_lite.json` を参照し、`ontology_lite.status=REFERENCED` を返す。別環境からの自動発見は要実証。

**組織内KB側**：SharePoint List等から、権限のある担当者が必要最小限の**CSV・JSON・Markdown・TXT**だけをエクスポートして利用する。非公開データを公開GitHubや外部AIへ送らない。このツールはローカルのファイルだけを操作し、SharePoint・Drive・List等への直接更新、ログイン、ネット送信は行わない。Excel `.xlsx` やListそのものは入力対象外。CSVは列見出しに `concept_id`、`semantic_id` または `概念ID` を使用。

## 使い方（Python 3.10以降・標準ライブラリのみ）

```sh
# 意味定義の形式を確認
python ontology_lite_tool.py check-model --model ontology_lite.json

# エクスポートしたKB（フォルダーまたは1ファイル）を確認
python ontology_lite_tool.py audit ./org_kb_export --model ontology_lite.json

# 置換候補・危険な衝突の一覧を出す（読み取りのみ）
python ontology_lite_tool.py plan ./org_kb_export --model ontology_lite.json > proposal.json

# 変更可能な箇所だけを、新しい作業フォルダーへ出力（元のKBは変更しない）
python ontology_lite_tool.py convert ./org_kb_export --model ontology_lite.json --output ./stage_org_kb

# 自己検査
python ontology_lite_tool.py --self-test
```

**明示的な概念ID欄に限定して変換**：`概念ID: DONE`、`concept_id: DONE`、JSONの`"concept_id":"DONE"`、CSVの`concept_id`列にある`DONE` → `DONE_C`。Markdownのフェンス内は変換しない。通常の`DONE`・文章中の「完了」・`status/state/状態/QUEUE`値は**変換しない**。`status: DONE_C`のような疑わしい行は監査で警告し、**変換の全処理を停止**して部分的な作業ファイルを作らない。JSONは`st\\u0061tus`などUnicodeエスケープを解釈した**意味上のキー・値**で状態の衝突を探し、ネスト内も確認する（重複JSONキーは曖昧なので拒否）。Markdownの4空白インデント／コードフェンス内の例示は変更せず、末尾文字付きの偽閉じフェンスは終端として扱わない。CSVは冒頭空行後のヘッダーを認識し、状態値の前後空白付き`DONE_C`も衝突として扱う。

### 適用の実例

| 場所 | 変換前 | 作業フォルダーでの出力 |
|---|---|---|
| `PLAYBOOK.md` | `概念ID: DONE` | `概念ID: DONE_C` |
| `PLAYBOOK.md` | `status: DONE` | **変更なし** |
| `status.json` | `"status": "DONE"` | **変更なし** |
| `fields.csv`の概念ID列 | `DONE` | `DONE_C` |

CSVは概念IDセル内の`DONE`だけを置換し、他セルの引用符・改行・旧状態値をそのまま保持する。非標準的なCSV構文は推測して変換せずエラーにする。JSONとMarkdownの変換対象は明示ID箇所だけ。UTF-8のテキストを対象にする。対象以外の形式や権限不足は「未処理」として維持し、勝手に正本へ反映しない。


**Designer’s Note改訂の保護**：既存のNoteに新しい理由を追加しただけでは、古い判断が削除されていないことの証明にならない。[check_designer_note.py](./check_designer_note.py) は旧版と新版を照合し、古い理由の削除・書換えがあれば、意図的変更の理由と既存採否の参照を要求する。参照がある場合も `REVIEW_REQUIRED` とし、採用済み判断の変更を自動PASSにしない。通常業務と単純バグ修正例外は従来どおり。

### 正式KBへの反映（別工程）

1. 必要なKBだけエクスポートし、監査を実行する。
2. `proposal.json` と新しい作業フォルダーの差分を**人間が確認**し、既存の専門Playbook・Designer’s Note・採用済み状態定義との不一致を調べる。
3. 組織の管理者が、その組織の正式手順・権限で採用判断。元データへ戻せるようバックアップを保持する。
4. **採用分だけ**正式KBへ戻して、実取得・読戻しと下流ツールのテストで確認する。
5. 実務の結果・次の一手を既存案件に残す。新しい台帳・定期ジョブは不要。

**試験・採用の境界（2026-12-04）**：委任・配送の作成改訂時の概念参照とDesigner’s Note更新機構は本人限定採用。監査・変換ツールは隔離試用のみ、本番変換と全社命名は未採用。[実コード検収報告](https://github.com/Yosio-DMZ-C/AD-C-Shared-Knowledge/pull/67#issuecomment-7362474444)では自己試験32/32、独立24/24。組織内SharePoint/Listsへの実更新、Work60のE2E、別AIの自動発見は `NOT_RUN`。

## 保守・修正

概念の正本例は `ontology_lite.json` 一箇所。必要な概念だけ追加して既存の作成更新ワークシートから参照する。語義が衝突したら名前だけで同義にせず、どの組織・専門領域の定義かを確認する。`DONE_C`を`status`に混入させる自動変換は禁止。