# AD&C 常設AIサーバー 標準遠隔管理基盤 設計書

2026-12-21 本人採用（改訂）：遠隔SSHは Tailscale SSH、LAN内復旧は OpenSSH。経路別に独立管理し、VPN・LAN両経路を独立検収する。Orcaはオプション。

## 1. 目的
常設AIサーバーを、PCとスマートフォンの双方から安全に遠隔管理でき、無人稼働・障害復旧できる標準経路を確立する。専門外の利用者と別のAIが、既存Playbookと道具箱で同等環境を再現できる状態を完成とする。

## 2. 全体構成
```
[Windows PC]──┐
              ├─ Tailscale（閉域VPN・ACL/Grantsで到達制限）─ [常設サーバー GMKtec]
[iPhone]──────┘        遠隔SSH: Tailscale SSH（tailnet本人確認）／LAN復旧: OpenSSH鍵認証            ├─ tailscaled（自動起動）
                       Orca: オプション（6768等）           ├─ sshd（LAN IPのみ・鍵のみ・root拒否）
[自宅LAN]────────────── SSH（VPN障害時の復旧経路）        ├─ AI定時実行・JOB
[現地コンソール]──────── 最終復旧経路                       └─ USB HDD等（実測後に接続）
```
- インターネットへの直接ポート開放なし。GUIログインなしで稼働。
- 認証は二重化：Tailscale ACLで「届く端末」を絞り、sshdの鍵で「入れる端末」を絞る。
- 鍵は端末ごと。紛失時はその鍵だけ削除＋tailnet端末削除。

## 3. 設計判断
| 論点 | 採用 | 理由 |
|---|---|---|
| 遠隔SSH | Tailscale SSH | 鍵配布不要、tailnet本人確認＋ポリシーで中央管理、check再認証可 |
| LAN内復旧 | OpenSSH | VPN障害時もLANから鍵で入れる独立性 |
| 認証 | 経路別に独立管理 | 遠隔はtailnet本人確認、LANは端末ごとの鍵。片方の失効が他方に波及しない |
| Orca | オプション | 日常操作の便利化。必須基盤に含めない |
| 待ち受け | Tailscale SSHはtailnet経由22番、sshdは自宅LAN IPのみ | 経路分離。sshdにTailscale IPをlistenさせない（競合回避） |
| 認証 | 公開鍵のみ・パスワード無効・root直接拒否・一般ユーザー＋sudo | 最小権限 |
| 実行分担 | 定型はスクリプト、判断はエージェント | 不要なCodex/エージェント枠消費を避ける。コピペ回数は増やさない |

## 4. 構築手順（最小コピペ3回）
### 手順1 GMKtec現地（観測）
```bash
tailscale status; tailscale ip -4; systemctl is-active ssh tailscaled; ss -tln | grep ':22'; sudo sshd -T | grep -Ei 'passwordauthentication|permitrootlogin|pubkeyauthentication|listenaddress'; ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub; hostname; whoami
```
### 手順2 PC（鍵生成・公開鍵登録・検収）
```powershell
if (-not (Test-Path $env:USERPROFILE\.ssh\id_ed25519)) { ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\id_ed25519 }; Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub; tailscale status
```
公開鍵をサーバー `~/.ssh/authorized_keys` へ1行追加（700/600）。検収 `ssh <user>@<MagicDNS名> hostname`。
### 手順3 スマホ（独立SSH検収）
Tailscale ON＋SSHクライアントで鍵生成→公開鍵追加→Wi-Fiを切り携帯回線で接続し `hostname; whoami`。
### 成立条件
PCとスマホのどちらからでも hostname が返る。以後の構築コマンドはSSH経由で投げる。

## 5. 経路分離の設定
- 遠隔：サーバーで `sudo tailscale set --ssh`。ACL/Grantsで所有者端末だけ tcp:22 到達＋sshルールで一般ユーザーのみ許可、root不可。
- LAN復旧：sshdは自宅LAN IPだけをListenAddressに指定し、鍵認証のみ。
- 検収はVPN経路とLAN経路を別々に実施し、片方の成功を他方の成功扱いにしない。

## 5b. sshd硬化（LAN経路）
```
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
ListenAddress <自宅LAN IP>  # Tailscale IPは指定しない
```
`sudo sshd -t` で構文確認後再起動。既存接続を切る前に別セッションで新規接続確認。変更前ファイルは必ず控える。

## 6. ACL/Grants
サーバーに tag:server、所有者端末だけが tcp:22（と必要ならOrcaポート）へ到達できるgrant。無制限許可を標準にしない。秘密情報はKB・Gitへ書かない。

## 7. 初回接続・ホスト鍵
現地で指紋 `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` を取り、接続時表示と照合してから受け入れる。不一致は止めて心当たり確認。安易に known_hosts を消さない。

## 8. 障害切り分け・復旧
| 症状 | 確認 |
|---|---|
| tailnetで見えない | 現地で tailscale status、回線、電源 |
| ping可・SSH不可 | sshd、ListenAddress、ACL tcp:22、FW |
| 鍵で入れない | authorized_keys権限700/600、ユーザー名、鍵対応 |
| 再起動後入らない | tailscaled/sshd自動起動、Linger |
| VPN障害 | 自宅LANからSSH、または現地操作 |
解除：硬化ファイル退避で従来設定へ。`tailscale down/logout`、端末紛失時は管理コンソール削除＋鍵削除。

## 9. 検収
既済（証拠再利用）：Tailscale接続、Windows SSH、Windows Orca登録・遠隔hostname、再起動後GUI未ログインiPhone Orca、Orca systemd化、Linger、Xvfb。
未検収（成功扱いにしない）：スマホ独立SSH、携帯回線接続、ACL最小権限、root拒否実測、ホスト鍵独立照合、再起動後GUI未ログインSSH、Orca停止時SSH復旧、VPN障害時現地復旧、回線切替後自動復帰、再起動後AI定時実行、USB HDD永続性・健康状態。

## 10. 既存資産との接続
- 環境構築Playbook末尾から本標準へ接続済み（Draft PR #70、共有KB）。
- 個人KB台帳 REV-20261221-REMOTE-ADMIN-SERVER（322件目）。
- 独立再利用検収：別AIが共通入口から本標準を発見し、SSHとOrcaを混同せず手順に到達できるか確認する（未実施）。

## 11. 苦情・混乱・失敗の記録
実行AIが最後に書く。無ければ「なし」。3ホップ以上は失敗として記録。
