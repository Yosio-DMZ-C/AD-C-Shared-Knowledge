# AD&C｜FDMパラメトリック部品ライブラリ v1.0.0
2026-12-04｜実装・幾何検証済み／実機・独立AI未検証。主Playbookの既存Draft状態は変更しない。
[主Playbook](../SKILL.md) ／ [設計技術の図書室](../DFAM_REFERENCE.md) ／ [編集原本](parts.scad)

## 1つの実行入口
目的に合う部品を選び、OpenSCADの `use <parts.scad>` で読み込んで名前付き引数で寸法を指定する。STLを拡大縮小して公差を変えるのではなく原本の数値を変更する。単位mm、標準サンプルはZ=0で配置。各モジュールの原点は同じではないため、組込時に基準面と座標を明示する。
例（同じフォルダに新しいSCADを保存）：
```scad
use <parts.scad>
$fn=64;
leaf_spring(L=35,t=1.8,h=5);
translate([0,20,0]) texture_tile(L=40,W=30,pitch=4,pattern="parallel");
```
OpenSCADのF6→STLエクスポート、またはCLI： `openscad -o spring.stl -D 'part="spring"' parts.scad` （シェルによって引用符を調整）。標準パラメータはサンプル用で、用途ごとの強度・耐久・印刷可否を保証しない。

## 部品選択
|用途|モジュール／標準出力ID|変更できる主な値／注意点|技法集|
|---|---|---|---|
|板バネ|leaf_spring / spring|L自由部長、t面内厚、h高さ、anchor固定部長、root根元補強。XY内で曲げる。|C3,C4|
|スナップ|snap_male / snap_male、snap_receiver / snap_receiver|L,t,gap,barb,h,leadを両者で揃える。受側c片側隙間、wall,base。側窓で爪を解除。標準の必要変位目安barb-c=0.95mm/片側（弾性・力は未検証）。|C3,C4,C5|
|別軸ヒンジ|hinge_leaf / hinge_a,hinge_b、hinge_pin / hinge_pin|W全幅,mid中央軸受長,R半径,pin_d,c径方向隙間,ax_gap軸方向隙間。対応するpinはW,dを合わせる。|C6,B2|
|菱形嵌合|fit_pin / fit_pin、fit_socket / fit_socket|d対角線長、cは各斜面への法線方向の隙間。穴の対角線D=d+2√2c。ピンの先端テーパーと接地用平坦面。|C1,C2|
|補強リブ|rib_bracket / rib|L,W,H、底・壁厚、rib厚、n本数。荷重方向と設置面を考慮して組み込む。|A2,A6|
|犠牲支持|support_fin / fin、support_demo / support_demo|L,H,web,pad,pad_h,tine,neck,pitch,embed。fin単独は組込用、demoは本体と爪を結合した切除試験片。|B4,B5|
|周期模様|texture_tile / texture、texture_mask|L,W,base,pitch,width,depth,angle,pattern（diamond/parallel）,recess（凹/凸）。平面2Dマスクは別モデルの面へ流用。曲面転写は未実装。|A3,D1,D3|

### 組立座標と検証の範囲
- スナップ：受を原点、雄をZ=base+0.01mmへ。X負側から差し込む。入口の根元逃げと側面の窓を設計済み。途中の弾性変形・保持力は未試験。
- ヒンジ：A/Bとも標準印刷姿勢を保持して同一原点に置く。軸はX方向、Y=0,Z=0.8R。Bを軸回り負方向へ回す。標準と変更例で0〜-180°を15°刻みで交差体積検査。正方向は途中で干渉するため仕様外。軸は別体（標準例は印刷用、繰返し荷重には適切な金属軸を検討）。抜け止めは片側頭のみで、必要に応じ別設計。
- 菱形ピン：ソケット穴中心Z=(d+2√2c+2wall)/2、ピン原点から軸までd/2-flat。差をZ移動量とする。軸方向X。標準・変更の名目最終位置で体積干渉なし。摩擦・差込み力は未試験。
- 支持：Hは本体下面高さ。爪はembedだけ本体に食い込ませ、unionしてSTL化。切除跡・橋渡しの成立、支持の揺れ、スライス線幅を実機前に確認。支持自動OFFは他の必要支持がないと確認した時だけ。
- 本ライブラリは平面・単純機構の独自形状であり動画のCADを複製したものではない。人命・安全関連・重大荷重へ未試験のまま使わない。

## 再生成・検査
OpenSCAD CLI（今回 Linux 2021.01）をPATHへ。Python 3、numpy、trimesh（必要なら scipy）をインストールして `python verify.py`。標準STL 12点をstl/へ出力し、別寸法11点を一時生成。既知の寸法と単体水密・正体積・連結数・Z=0・180mm立方内を検査。組立のCSG交差検査32点と不明ID拒否も実施。出力はverification.json。異常時は該当モジュール・引数を修正して再実行する。3Dプリンター／スライサーの起動は含まない。
今回の実測：23/23メッシュ、32/32名目組立（体積干渉なし）、不明ID拒否1/1。最初のスナップ根元の干渉→入口の逃げ、ヒンジの外形干渉→円形包絡と接地面の見直し、回転方向の限定で修正。OpenSCAD原本Git blob SHA `b325c6a57035677d29eac74efc895bc33a77e48c`。
検収区分：Q1実装・説明照合、Q3原本からSTL実生成・再読込済み、Q2独立AI・Q4実印刷はNOT_RUN。スライサーによる支持・時間・積層・実嵌合・荷重・疲労は未検証。標準寸法は最大42mm、変更例最大46mm。造形範囲の検査は部品単体でありベッド上の実配置を保証しない。
