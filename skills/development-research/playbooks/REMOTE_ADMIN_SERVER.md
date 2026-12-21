# Playbook改訂案 v1.1（提案・未実装）: 常設AIサーバー標準遠隔管理

対象: `Playbook_RemoteAdminServer_Template_v1.0.md`（台帳324件目）、ガイド、コマンド集。
正本への反映は本人の宣言形確認後。

## 見つけた穴

Ubuntu 24.04（GMKtecの実機OS）ではOpenSSHは既定で `ssh.socket` のソケット起動。
待ち受け（Port／ListenAddress）はsystemd側が持ち、24.04ではgeneratorがsshd設定から
待ち受けを組み立てるが、反映には `systemctl daemon-reload` と `ssh.socket` の再起動が要る。

現行コマンド集は `sudo sshd -t && sudo systemctl restart ssh` のみで、
ソケット起動の環境ではListenAddress変更が反映されず、
「LAN IPのみ待ち受けにしたつもりで全インターフェース待ち受けのまま」になりうる。
IPFreeBindのdrop-inも `ssh.service.d` に置いているが、
ソケット起動時は待ち受けを持つのはsocket側で、対応する設定は `[Socket] FreeBind=yes`。

## 改訂内容

### インタビューへ追加（観測項目9）
9. SSHの起動方式：`systemctl is-enabled ssh.socket ssh.service` と
   `ss -tlnp | grep ':22'` で、待ち受けをsystemdが持つかsshdが持つか。
   あわせてFWの実体（ufw／nftables／なし）を観測する。
   推測で決めず、観測結果で手順4の分岐を選ぶ。

### 手順4の分岐（LAN復旧経路）
- 共通の順序（締め出し防止）:
  1. 公開鍵を登録し、パスワードを無効化する前に、別セッションで
     `ssh -o BatchMode=yes <user>@<自宅LAN IP> hostname` が通ることを確認する。
  2. 硬化設定を入れる。作業中の既存セッションは、再検収が通るまで閉じない。
  3. 反映後、もう一度別セッションでLAN経路とVPN経路を分けて検収する。
- ソケット起動の場合:
  ```bash
  sudo sshd -t && sudo systemctl daemon-reload && sudo systemctl restart ssh.socket
  ```
  再起動時bind対策はsocket側へ:
  ```bash
  sudo mkdir -p /etc/systemd/system/ssh.socket.d
  printf '[Socket]\nFreeBind=yes\n' | sudo tee /etc/systemd/system/ssh.socket.d/freebind.conf
  sudo systemctl daemon-reload
  ```
- 非ソケット起動（ssh.service常駐）の場合:
  ```bash
  sudo sshd -t && sudo systemctl restart ssh
  ```
  IPFreeBind=yes は従来どおり `ssh.service.d` のdrop-in。
- 反映の証拠として `ss -tln | grep ':22'` の待ち受けアドレスが
  LAN IPだけになっていることを検収項目に入れる。
  設定ファイルに書いたことと、実際に待ち受けていることは別々に確認する。

### 完了条件へ追加
- `ss -tln` で22番の待ち受けがLAN IPのみであることを実測している。
- 再起動後（GUI未ログイン）にも同じ待ち受けでLAN経路が通る。

## 根拠
- Ubuntu公式Discourse「SSHd now uses socket-based activation (Ubuntu 22.10 and later)」:
  24.04ではPort／ListenAddressはgeneratorがsshd設定から動的に取得する。
  https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189
- GMKtec実機がソケット起動かどうかは未観測。インタビュー項目9で確定させる前提で、
  どちらでも通る分岐として書いた。

## 苦情・混乱・失敗の記録
テンプレートv1.0・コマンド集の反映コマンドが、対象OS（Ubuntu 24.04）の
既定起動方式と合っていなかった。環境調査に起動方式の観測が無かったのが原因。
