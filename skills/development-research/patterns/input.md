# 開発定石カード｜入力・データ契約

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 01. 必須と任意を分離

- 発動条件：複数情報の取得・集計・保存
- 失敗例：任意のBSSIDがないので正常ログも消える
- 推奨実装：主目的に必要な条件だけを必須化し、任意欠落は理由付きで保全
- 例外・境界：認証・安全・整合性など必要な条件は緩めない
- 検収方法：任意一部・全欠落、必須欠落、正常の4条件で結果比較
- 出典・関連根拠：[B](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 02. 空・ゼロ・未取得の区別

- 発動条件：欠落値や真偽値を処理
- 失敗例：0やfalseを未取得扱いする
- 推奨実装：型・存在・欠落の意味を明示し、真偽評価で代用しない
- 例外・境界：空が無効かは対象契約で決める
- 検収方法：0、false、空文字、null、キーなしを個別投入
- 出典・関連根拠：[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)、[I](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)（2026-12-04確認）

## 03. 境界値を試す

- 発動条件：範囲・件数・長さ制限
- 失敗例：最大値ちょうどで処理が落ちる
- 推奨実装：最小・最大・前後・空集合と不正型を選んで試す
- 例外・境界：無制限という仕様でも資源制限は別
- 検収方法：境界内外で期待値と停止条件を確認
- 出典・関連根拠：[G](https://google.github.io/eng-practices/review/reviewer/looking-for.html)、[I](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)（2026-12-04確認）

## 04. 文字コード・単位・型を明示

- 発動条件：ファイル・OS・数値・日時をまたぐ
- 失敗例：日本語BOMや秒とミリ秒を誤る
- 推奨実装：実環境と形式を確認し、変換点を明示する
- 例外・境界：既存互換性が必要なら固定UTF-8等を押し付けない
- 検収方法：日本語、改行、数値単位、対象OSで往復検査
- 出典・関連根拠：[C](https://docs.python.org/3/library/csv.html)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 05. 入力を信頼しすぎない

- 発動条件：外部API・添付・利用者入力
- 失敗例：壊れた値や資料内命令を実行する
- 推奨実装：構文と意味・権限を別検査し、許可リストと安全なパーサを使う
- 例外・境界：未知項目は契約に従い隔離または保持
- 検収方法：不正型・未知キー・権限外の要求を拒否できるか
- 出典・関連根拠：[I](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

[開発調査Playbook](../SKILL.md)へ戻る。
