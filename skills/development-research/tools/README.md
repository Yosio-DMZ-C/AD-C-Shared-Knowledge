# 部分取得レコードの保全ツール（実行できる参考実装）

2026-12-04／Python 3.8以降を想定（実測3.13.5/Linuxのみ）／標準ライブラリ／ネットワーク接続なし。CC BY-SA 4.0（文書・独自コード）。
既存の[開発失敗予防KB](../../../docs/DEVELOPMENT_FAILURE_PREVENTION_KB.md)と[開発調査Playbook](../SKILL.md)に従う。新しい管理制度・一律必須ツールではない。

## 自然言語の入口
「独立した取得済みレコードを、必須項目と任意項目を分けて安全な新規JSONに保存したい」場合に利用する。
入力が既に手元のJSONで、許可されたローカル出力先があり、行ごとの確定が可能な場合だけ対象。既存の正式CSV・DB・API契約や更新処理にそのまま置換しない。

## 起動
同じディレクトリに [partial_records.py](partial_records.py) と必要時に [test_partial_records.py](test_partial_records.py) を取得する。
入力例（input.json、UTF-8、架空データ）：

```json
{"required":["http"],"optional":["ssid","bssid"],"records":[{"http":200,"ssid":"test"},{"http":200},{"ssid":"test"}]}
```

許可された既存ディレクトリ内の**未使用ファイル名**を指定して起動：

```sh
python partial_records.py input.json result.json
```

必要なフィールド名はAIが対象の契約から決める。必須キーなし・nullは拒否行、任意キーなしは missing_optional、任意null・空・false・0は値として保持する。空文字や型の妥当性などは対象の専門契約で別検査する。本コードは通信成功の意味や認証を判定しない。許可リストにないフィールドは出力しないが、指定されたフィールドの値自体はマスクしない。秘密・個人情報は入力しない。

- 終了0：1件以上を保存・バイト照合、拒否行なし。任意欠落があっても成功。
- 終了2：保存・照合済みの診断結果に拒否行あり、または有効行ゼロ。全件完了ではない。
- 終了1：入力・保存・照合失敗。保存成功とは扱わず、既存出力を上書きしない。公開後の読戻し失敗時は出力が存在し得るので現物確認、新しい出力先で安全に再実行する。

同一ディレクトリ一時ファイルを読戻してからハードリンクで新規公開する。ハードリンク非対応環境では停止し、破壊的上書きにフォールバックしない。競合・耐障害性・電源断・共有FS・信頼できないディレクトリでの利用を保証しない。既存原本の更新機構ではない。

## 実測・再現
同じディレクトリで `python -m unittest -v test_partial_records.py`。
2026-12-04、Python 3.13.5/Linux、11件PASS、7.442秒（unittest報告）。旧全項目必須の単純な模擬条件では任意BSSIDなしの行を保存せず、新CLIは保存・読戻し成功。実際のWindows監視ソフトの再試験とは異なる。
対象：通常、日本語、任意一部/全欠落、必須欠落と独立行、空/ゼロ/false/null、同名原本保全、不正JSON/重複キー/NaN、保存先なし、有効行なし、公開失敗注入、旧条件回帰。
実測したGit blob：partial_records.py 22b8de6aa37c6f32b0aa3a4cd2a0154cdd50a065／test_partial_records.py e0ab8288db927eddc2b967fd83ee699bf545428b。リポジトリへの保存後に一致を確認。
未実施：Windows・他FS・本番接続・別AIの利用効果。権限・環境差を勝手にPASSとしない。

## 再利用部品 v0.1｜必要な関数だけ使う（2026-12-04）

自然言語の入口：「独立データ取得・安全な新規保存・読取APIの再試行・正常/異常ログ・ローカル更新復旧・実ファイル検収をしたい」。既存SDK・専門ツールで契約を満たせるならそちらを使い、本部品を重ねない。Python標準ライブラリのみ、[dev_parts.py](dev_parts.py) と既存 [partial_records.py](partial_records.py) を同じディレクトリへ取得。試験時だけ [test_dev_parts.py](test_dev_parts.py) と [test_partial_records.py](test_partial_records.py) も取得。Pythonが使えない環境では既存の道具または定石の自然文を使用する。

| 必要な操作 | 直接呼ぶ関数 | 対応定石・判定 |
|---|---|---|
| 必須/任意の独立取得 | `acquire(required, optional)` | 01,02,05,06。名前→引数なし取得関数。想定I/O例外を項目単位で記録し、必須欠落/nullは拒否行。プログラム上の未知の例外は伝播 |
| 安全な新規JSON保存 | 既存 `save_new(Path, report)` | 11,12,13,15。同名なら拒否、保存後バイト照合。CLIも維持 |
| 読取API | `get_json(url, timeout=5, max_wait=10, max_bytes=1048576)` | 08,09,10。GETのみ、429/502/503/504・タイムアウトで最大1回。Retry-After優先、待機予算超過/認証拒否は停止 |
| 必要なログ | `event_logger(path)` → `event(log, stage, status, count)` | 16–20。工程・状態・UTC・件数のみ。任意文字列を許さずローテーション、書込失敗は例外 |
| ローカル更新と復旧 | `update(path, expected_sha, payload, backup)` / `restore(path, expected_sha, backup, undo_backup)` | 12–14,27。元バイトのSHA照合・新規バックアップ・置換前後読戻し。変更なしはFalse、成功した変更はTrue |
| 実物の検収 | `verify_bytes(path, expected)` / `digest(data)` | 13,21–25。独立読取の一致だけTrue。不一致False、読取不能は例外。意味・実機・受領は別判定 |

### 最小の使用例（新規の空の作業ディレクトリ・架空データ）

同じディレクトリに2つの実装ファイルを置いてPythonから呼び出す。既存の正式データ契約に合わせ、結果のaccepted/rejectedを確認してから完了を判断する。

```python
from pathlib import Path
from dev_parts import acquire, verify_bytes, update, restore, digest
from partial_records import save_new

report, errors = acquire({"http": lambda: 200}, {"bssid": lambda: None})
save_new(Path("result.json"), report)  # 新規のみ。既存ファイルなら停止
# 本来の期待値を独立に用意し、実物と照合する。
p = Path("demo.txt")
with p.open("xb") as f:
    f.write(b"old")
update(p, digest(b"old"), b"new", Path("before.json"))
assert verify_bytes(p, b"new")
restore(p, digest(b"new"), Path("before.json"), Path("undo.json"))
assert verify_bytes(p, b"old")
```

ログ例：`log = event_logger(Path("events.log")); event(log, "save", "SUCCESS", 1)`。工程名は start/acquire/save/update/restore/verify/api、状態は START/SUCCESS/FAIL/PARTIAL/NOT_RUN。SUCCESSは実証拠の確認後に呼ぶ。終了時は各 handler を close する。ログ自体は完了証明ではない。

### 適用境界・復旧

- GET先は許可済みの読取専用エンドポイントに限定する。HTTPSまたはローカル試験用loopback HTTPのみ、リダイレクト・プロキシ・認証ヘッダを使わない。認証付きAPI、組織プロキシ、書込・削除・送信・課金は既存公式SDK/専門契約を使う。URLに秘密を含めない。GETでも副作用を持つサービスには適用しない。SDKと再試行を重ねない。
- timeoutはソケット操作の制限で、ジョブ全体の厳密な壁時計期限ではない。長時間の処理は既存実行基盤の期限・停止契約を併用。待機は最大1回、max_waitは再試行の待機予算。エラー時は例外を呼出側で扱う（HTTPErrorのリソースは閉じる）。
- acquireは独立した読取関数を対象とし、各関数自身のタイムアウトを保証しない。取得済み結果を利用するか、必須欠落で拒否するかは既存のデータ契約で決める。任意nullは欠落キーと区別する。
- update/restoreは信頼済みローカルパス・単一書込者・小規模の通常ファイル専用。SHAは事前・置換直前の比較であり、並行書込に対する原子的CASではない。共有FS、シンボリックリンク、ACL/所有者/拡張属性の完全保全、電源断耐久は保証しない。必要ならGit/公式APIの版条件付き更新など既存の手段を使う。バックアップは暗号化されず、元データを含むので権限と保持規則を守る。復旧元を取り違えない。置換後に読戻し失敗した場合は現物とバックアップを確認し、自動で再置換しない。
- ログは固定スキーマのevent経由だけを使用し、一般のlogger.infoに秘密を渡さない。単一プロセス向け。容量/保持は用途の監査条件に合わせる。ログ故障は隠さず、その工程の証拠を別経路で保全する。
- 安全性・権限・データの意味、成果物の受領、別AIの自然文発見はこの部品だけでは証明できない。専門の完了条件は変更しない。

### 実測（Linux / Python 3.13.5）

`python -m unittest -v test_dev_parts.py test_partial_records.py` → 24件PASS、8.387秒（2026-12-04、unittest計測）。新規13件＋既存11件。実ローカルファイルで新規保存/同名拒否/更新/復元/破損バックアップ/古い版/置換失敗/ログ回転と書込失敗を確認。ローカルHTTPサーバで503→200、403、429待機上限、連続503、リダイレクト拒否、応答サイズ超過、実ソケットタイムアウトからの再試行を確認。待機秒数は注入した関数への引数で検査し、2秒の実待機を計測したわけではない。障害注入は隔離環境。外部本番API、Windows/共有FS、別AIの完走改善はNOT_RUN。

実測原本Git blob：dev_parts.py `3a144644ca42e1309e2f71836bfebb46cf00ed51`、test_dev_parts.py `f50ebb6ff102e7938dcddd0409042da10c23e059`、既存partial_records.py `22b8de6aa37c6f32b0aa3a4cd2a0154cdd50a065`、test_partial_records.py `e0ab8288db927eddc2b967fd83ee699bf545428b`。実行コードと保存後のGit blob一致を確認。
