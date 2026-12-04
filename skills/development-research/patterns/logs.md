# 開発定石カード｜ログ・観測

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 16. 例外を握りつぶさない

- 発動条件：例外・エラーを捕捉
- 失敗例：catchして何も記録せず成功表示
- 推奨実装：想定した例外だけ処理し、工程・原因区分・結果を記録
- 例外・境界：秘密や過剰な内部情報は外部へ出さない
- 検収方法：例外注入で失敗状態と記録を照合
- 出典・関連根拠：[L](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 17. 正常動作の証拠を残す

- 発動条件：監視・定時実行・バックグラウンド
- 失敗例：異常なしと未起動を区別できない
- 推奨実装：必要な起動・成功・保存・復旧証拠を記録
- 例外・境界：全件詳細ログは不要。監視頻度と保持方針に従う
- 検収方法：正常実行、未起動、記録失敗の識別
- 出典・関連根拠：[L](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[A](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/)（2026-12-04確認）

## 18. 失敗箇所を特定できる

- 発動条件：複数工程・外部依存
- 失敗例：エラーという文だけで対象が不明
- 推奨実装：工程・対象の安全な識別子・エラー区分・時刻を残す
- 例外・境界：機微情報の識別子は適切に匿名化
- 検収方法：各工程に異常を入れ原因箇所を確認
- 出典・関連根拠：[L](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[M](https://missing.csail.mit.edu/)（2026-12-04確認）

## 19. 秘密をログに出さない

- 発動条件：認証・外部データ・診断出力
- 失敗例：トークンやパスワードを全文記録
- 推奨実装：必要な値だけ許可リスト化し、秘密を除外・マスク
- 例外・境界：権限ある監査でも保持とアクセス規則に従う
- 検収方法：架空の秘密を注入し出力に含まれないことを検査
- 出典・関連根拠：[L](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[I](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)（2026-12-04確認）

## 20. ログ量を制御する

- 発動条件：高頻度監視・大量処理
- 失敗例：正常時の全詳細でディスク枯渇
- 推奨実装：必要な粒度・ローテーション・保持期間を設定
- 例外・境界：規制や監査上の必須イベントは削らない
- 検収方法：想定頻度で容量見積り、保持境界の試験
- 出典・関連根拠：[L](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[A](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/)（2026-12-04確認）

[開発調査Playbook](../SKILL.md)へ戻る。
