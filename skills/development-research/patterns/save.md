# 開発定石カード｜保存・復旧

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 11. 取得済み成果を保全

- 発動条件：複数件取得、途中中断
- 失敗例：全件が揃うまでメモリに保持し全消失
- 推奨実装：独立した成果を安全な単位で保存し進捗を再開可能にする
- 例外・境界：不可分な集合は仮保存と正式確定を区別
- 検収方法：途中中断→既保存分読戻し→残り再開
- 出典・関連根拠：[H](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)、[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 12. 不完全な結果で原本を壊さない

- 発動条件：更新・上書き
- 失敗例：部分取得を正本に全置換
- 推奨実装：隔離先で検査し版・権限・整合性確認後に差分反映
- 例外・境界：明示した置換契約と正規の削除は別
- 検収方法：旧版と競合・失敗後の内容を比較
- 出典・関連根拠：[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

## 13. 保存後の読戻し

- 発動条件：成果物生成・外部更新
- 失敗例：成功応答を実保存と誤認
- 推奨実装：実対象を開き直しID・内容・件数等の期待値と照合
- 例外・境界：読戻し不可なら未検証を明示、別経路で確認
- 検収方法：応答成功だが内容不一致のケースを検出
- 出典・関連根拠：[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)、[H](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)（2026-12-04確認）

## 14. 復旧元を用意する

- 発動条件：既存資産・設定の変更
- 失敗例：バックアップはあるが戻せない
- 推奨実装：変更前の原本・版と適切な復元手順を保全
- 例外・境界：送信・削除等の不可逆操作は復元可能と誤認しない
- 検収方法：隔離コピーで復元し期待状態を比較
- 出典・関連根拠：[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)、[M](https://missing.csail.mit.edu/)（2026-12-04確認）

## 15. 保存先・ファイル名を確定

- 発動条件：成果物の作成・配布
- 失敗例：違うディレクトリや同名原本に保存
- 推奨実装：実パス・形式・版を確定し不要な上書きを拒否
- 例外・境界：明示された既存正本更新はSHA等で競合確認
- 検収方法：空白・日本語パスと既存ファイルで確認
- 出典・関連根拠：[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

- 実地補足（2026-12-05）：生成物の制約違反でPython実務の検収が失敗した。生成指示に許容ファイル名・個数・出力内容を明示し、同じ期待値で再試験して成功。実行器の出力契約を生成前に伝える。検収を緩和しない。別案件の検収失敗は詳細原因が未確認のため同じ原因と断定しない。

[開発調査Playbook](../SKILL.md)へ戻る。
