# 開発定石カード｜運用・AI実行環境

2026-12-04／CC BY-SA 4.0（AD&C独自部分）／[既存失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)の条件付き参照資料。既存A/B/Cの昇格判断を変更しない。新規事項はC候補、既存の規則を説明するものは元規則の扱いを維持。全件読込・検査の義務なし。以下は原典の逐語訳ではなくAD&Cの具体化。検収欄は試験方法であって実行済みの証拠ではない。

## 26. 既存の道具を先に使う

- 発動条件：新規実装・調査
- 失敗例：既存コマンドで済む処理を自作
- 推奨実装：既存KB・公式機能・利用可能な道具を先に試す
- 例外・境界：要件を満たさない理由があれば最小自作
- 検収方法：同じ成果・保守負担・操作数を比較
- 出典・関連根拠：[M](https://missing.csail.mit.edu/)、[Q2](https://qiita.com/yamamoto_hiroya/items/f6924fff88ca402164ba)、[O](https://openai.com/index/harness-engineering/)（2026-12-04確認）

## 27. 導入・更新・撤去も考える

- 発動条件：継続利用するツール
- 失敗例：初回だけ動き更新で設定消失
- 推奨実装：設定・データを維持する導入更新、正規の停止・撤去を用意
- 例外・境界：単発ツールに巨大インストーラーを作らない
- 検収方法：隔離環境で導入→更新→停止/撤去
- 出典・関連根拠：[M](https://missing.csail.mit.edu/)、[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)（2026-12-04確認）

## 28. 環境固有の設定を分離

- 発動条件：複数OS・環境へ配布
- 失敗例：個人パス・秘密をコードに固定
- 推奨実装：設定値と処理を分け、版・権限・依存を明示
- 例外・境界：安全な固定値や明示の組織標準は保持
- 検収方法：別の架空設定・日本語パスで再実行
- 出典・関連根拠：[Q1](https://qiita.com/yokarikeri/items/a0163bbb5ec0dfa85e07)、[S](https://swcarpentry.github.io/good-enough-practices-in-scientific-computing/)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

- 実地補足（2026-12-04）：非対話のAI実行環境で管理者操作を承認しても、sudoの認証端末がなく導入失敗。正規のローカル対話端末で必要な導入操作のみ実施して復帰した。承認、実権限、セッションの権限反映を分け、秘密取得や権限迂回をしない。

## 29. 人間の操作・転記を減らす

- 発動条件：定型処理・AI向け手順
- 失敗例：資料探索とコピーを毎回人に要求
- 推奨実装：実体への直接入口、入力済みワークシート、機械検査を近くに置く
- 例外・境界：人の価値判断・認可・安全確認は勝手に自動化しない
- 検収方法：旧新で操作数・結果・誤操作を比較
- 出典・関連根拠：[M](https://missing.csail.mit.edu/)、[O](https://openai.com/index/harness-engineering/)（2026-12-04確認）

## 30. 実物を届けて完走する

- 発動条件：成果物受渡し・中断再開
- 失敗例：説明や計画で終わり、現物がない
- 推奨実装：最終成果と肯定証拠を定義し、実行・保存・読戻し・受領・次の一手を分ける
- 例外・境界：調査だけが目的なら検証可能な調査結果が成果
- 検収方法：別環境から現物を取得、未受領を明示
- 出典・関連根拠：[H](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)、[O](https://openai.com/index/harness-engineering/)、[Q2](https://qiita.com/yamamoto_hiroya/items/f6924fff88ca402164ba)、[KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)（2026-12-04確認）

- 実地補足（2026-12-04〜05）：長時間構築の元完成指示が永続保存されておらず、担当AIが全条件を照合できなかった。完成条件・保護対象・次工程を既存記録に保存し、通信断後は既存VM・ログ・スナップショットから再開。後続実験・回帰・納品の成功を確認した。元指示の逐語復元・全ディスク照合・新規ルールの独立効果は未検証。

[開発調査Playbook](../SKILL.md)へ戻る。
