# AD&C 常設AIサーバー標準遠隔管理基盤（OpenSSH over Tailscale）

2026-12-21 本人採用：SSH標準は OpenSSH over Tailscale。Tailscaleは閉域の通り道、SSH認証は端末ごとの鍵で独立させる。

## 必須要件（常設サーバー該当時のみ）
- PCとスマートフォンの双方から安全にSSH接続できること。
- GUIログインなしで稼働すること。インターネットへの直接ポート開放はしない。
- Orca等の操作環境はオプション。未導入でも標準構築が完了すること。
- VPN停止時の復旧経路（現地操作、または自宅LANからのSSH）を残すこと。

## 標準構成
- サーバー: Tailscale参加＋OpenSSH Server。待ち受けはTailscale IPと自宅LANのみ。
- 認証: 公開鍵のみ。パスワード認証無効、root直接ログイン無効、一般ユーザー＋sudo。
- 鍵: 端末ごとに分ける（PC用、スマホ用）。紛失時はその鍵だけ authorized_keys から削除。
- アクセス制御: Tailscale ACL/Grantsで到達可能な端末を絞り、sshd側でも鍵で絞る二重化。

## 導入順序
1. OS・ネットワーク・既存サービス・権限を観測する（変更前に記録）。
2. ローカル管理経路（現地コンソール）を確保する。
3. Tailscaleを導入し、認可済みtailnetへ参加させる。
4. PCとスマホを同じtailnetへ参加させる。
5. 端末間通信を確認する（tailscale ping / status）。
6. 最小権限のACL/Grantsを設計・確認する（無制限許可を標準にしない）。
7. サーバー側OpenSSHを有効化し、下記硬化設定を入れる。
8. PCからSSH検収。9. スマホから独立SSH検収（Orca経由でないこと）。
10. 再起動後、GUI未ログインでSSH自動復帰を検収。
11. 必要に応じてOrca等を追加。12. 設定・復旧・検収結果をKBへ保存。

## sshd硬化（/etc/ssh/sshd_config.d/10-adnc.conf 例）
```
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
# ListenAddress <Tailscale IP>
# ListenAddress <自宅LAN IP>
```
設定後は `sudo sshd -t` で構文確認してから再起動。既存接続を切る前に別セッションで新規接続を確認する。

## Tailscale ACL/Grants 例（最小権限の考え方）
- サーバーに tag:server を付け、所有者端末だけが tcp:22 へ到達できる grant にする。
- Orca等のポート（例 6768）も同じく所有者端末だけに絞る。
- ポリシー変更は管理コンソールで保存前に差分確認。秘密情報はKB・Gitへ書かない。

## スマートフォン
- iOS/AndroidともTailscaleアプリ＋SSHクライアント（鍵生成・鍵保管・生体認証ロック対応を選定基準とする）。
- 鍵はスマホ内で生成し、公開鍵だけをサーバーへ登録。秘密鍵をメールやチャットで送らない。
- 検収はWi-Fi外（携帯回線）でも行う。

## 初回接続・ホスト鍵
- 初回はサーバー現地で `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` の指紋を取り、接続時の表示と照合してから受け入れる。
- 指紋不一致は接続を止め、再インストール等の心当たりを確認する。安易に known_hosts を消さない。

## 障害切り分け
| 症状 | 確認 |
|---|---|
| tailnetで見えない | サーバー現地で tailscale status、回線、電源 |
| ping可・SSH不可 | sshd稼働、ListenAddress、ACLのtcp:22、ファイアウォール |
| 鍵で入れない | authorized_keys権限（700/600）、ユーザー名、鍵の対応 |
| 再起動後入らない | tailscaled/sshdの自動起動、Linger、GUI未ログイン条件 |
| VPN障害 | 自宅LANからSSH、または現地操作で復旧 |

## 設定解除・復旧
- sshd硬化ファイルを退避して再起動すれば従来設定へ戻る。変更前ファイルは必ず控える。
- Tailscaleは `tailscale down` で停止、`tailscale logout` で離脱。端末紛失時は管理コンソールで端末を削除し、該当鍵も消す。

## 検収チェックリスト
- [ ] PCからSSH（鍵、一般ユーザー）
- [ ] スマホから独立SSH（Orca経由でない）
- [ ] 携帯回線（Wi-Fi外）から接続
- [ ] root直接ログイン拒否、パスワード認証拒否
- [ ] ホスト鍵指紋の独立照合
- [ ] 再起動後GUI未ログインでSSH
- [ ] Orca停止時のSSH経由復旧
- [ ] 回線切替後のVPN・SSH自動復帰
- [ ] ACL最小権限の確認
未検収は成功扱いにしない。

## コマンド集（観測用・読み取り専用）
```bash
tailscale status; tailscale ip -4
systemctl is-active ssh tailscaled; ss -tlnp | grep ':22'
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```
Windows PowerShell: `tailscale status; ssh <user>@<server>`。macOS: 同左。
認証情報・秘密鍵・トークン・ペアリングURLをログやKBに保存しない。

## 苦情・混乱・失敗の記録
実行AIが最後に書く。無ければ「なし」。3ホップ以上は失敗として記録。
