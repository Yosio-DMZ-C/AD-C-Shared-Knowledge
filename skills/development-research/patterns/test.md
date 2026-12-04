# 開発定石カード｜実測・検収

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 21. 正常系と異常系

- 発動条件：新機能・変更・障害修正
- 失敗例：正常入力だけで合格
- 推奨実装：期待成功と代表的な故障・復帰を外から観測
- 例外・境界：危険な異常注入は隔離環境のみ
- 検収方法：通常・欠落・異常を独立した期待値と比較
- 出典・関連根拠：[G](https://google.github.io/eng-practices/review/reviewer/looking-for.html)、[P](https://pragprog.com/tips/)（2026-12-04確認）

## 22. 変更前後を比較する

- 発動条件：改修・移行
- 失敗例：直った一方で既存機能が壊れる
- 推奨実装：同条件の旧新結果と差分を比較し保持契約も確認
- 例外・境界：旧版が危険なら安全な再現コピーを使う
- 検収方法：既存正常ケース＋修正対象を同じ入力で実行
- 出典・関連根拠：[G](https://google.github.io/eng-practices/review/reviewer/looking-for.html)、[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)（2026-12-04確認）

## 23. 実装と実機動作を区別

- 発動条件：設定・OS・外部連携
- 失敗例：コード生成やモック成功を実機PASSと呼ぶ
- 推奨実装：構文・単体・統合・実機・受取を別の証拠で判断
- 例外・境界：実機不可ならNOT_RUNと具体的な検査方法
- 検収方法：対象OS/版/権限で実行し成果物を確認
- 出典・関連根拠：[G](https://google.github.io/eng-practices/review/reviewer/looking-for.html)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

- 実地補足（2026-12-04）：仮想化サービスの状態表示がinactiveでも、ソケット経由の実接続に成功した。サービスの表示だけで不合格とせず、権限反映後の対象接続で確認。必要な常駐性・再起動後復帰は別検収。

## 24. 再発防止テスト

- 発動条件：再現可能なバグ修正
- 失敗例：その場でパッチし次回再発
- 推奨実装：失敗を再現するテストを用意して修正前FAIL・修正後PASSを確認
- 例外・境界：実害がある故障は架空データ・隔離で再現
- 検収方法：旧実装と修正版に同じテストを実行
- 出典・関連根拠：[P](https://pragprog.com/tips/)、[G](https://google.github.io/eng-practices/review/reviewer/looking-for.html)（2026-12-04確認）

## 25. 未検証を成功扱いしない

- 発動条件：検収報告・終了
- 失敗例：テスト未実施なのに全PASS
- 推奨実装：観測済みの成果とFAIL/NOT_RUN/N/Aを分離
- 例外・境界：専門完了条件の変更は別の採用判断
- 検収方法：実行ログと対象版・期待値を照合
- 出典・関連根拠：[H](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)、[O](https://openai.com/index/harness-engineering/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

[開発調査Playbook](../SKILL.md)へ戻る。
