# 開発定石カード｜処理・外部連携

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 06. 失敗の局所化

- 発動条件：独立した取得・変換・処理
- 失敗例：1件失敗で全件失う
- 推奨実装：失敗単位を分離し成功済みの結果を保持
- 例外・境界：原子性が必要な取引は部分確定しない
- 検収方法：1件に故障を注入し他件の結果と状態確認
- 出典・関連根拠：[B](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 07. 不要な再取得・処理を避ける

- 発動条件：重複API・検索・計算
- 失敗例：同じ値を毎工程で取得
- 推奨実装：有効範囲内で結果再利用、失敗条件が変わる時だけ再調査
- 例外・境界：鮮度・権限・入力変更時は再取得
- 検収方法：実呼出回数と成果同等性を比較
- 出典・関連根拠：[A](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 08. 再実行しても二重処理しない

- 発動条件：書込み・送信・課金・再開
- 失敗例：応答喪失後に同じレコードを作る
- 推奨実装：結果照会と既存ID・冪等性を使う。安全が確認できない再送は止める
- 例外・境界：非冪等な外部副作用は自動再試行しない
- 検収方法：応答喪失後に状態照会し件数が増えないか
- 出典・関連根拠：[R](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 09. 有限の反復

- 発動条件：ループ・ポーリング・リトライ
- 失敗例：永久に同じエラーを再試行
- 推奨実装：終了条件と回数・時間予算を定義。既存の再試行規則を優先
- 例外・境界：正規の長期監視は停止手段と観測を用意
- 検収方法：永続故障を入れて上限で止まるか
- 出典・関連根拠：[R](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 10. 外部待機を制限

- 発動条件：ネットワーク・外部プロセス
- 失敗例：応答なしで全工程が固まる
- 推奨実装：対象操作に適切なタイムアウトを設け、結果不明と失敗を分ける
- 例外・境界：長期処理は正規の非同期状態照会へ。無断中断・再送禁止
- 検収方法：応答遅延・無応答・遅延後成功を試す
- 出典・関連根拠：[R](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

[開発調査Playbook](../SKILL.md)へ戻る。
