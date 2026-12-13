# モン・サン＝ミシェルを歩く

[デモを開く](https://mshk.github.io/mont-saint-michel/) · [English](README.md) · [再ビルド](#再ビルド)

[![湾から見たモン・サン＝ミシェル](Preview.jpg)](https://mshk.github.io/mont-saint-michel/)

作者　[𝕏 @mshk](https://x.com/mshk)　·　クレジット　Codex Astra 6.3

[GitHub Pages](https://mshk.github.io/mont-saint-michel/) ですぐに散策できます。画面左上の「GitHub」でソースを開き、「Clone」でクローンコマンドをコピーできます。

オフライン用には、下の手順で生成した **Mont-Saint-Michel.html** を Chrome などの WebGL 2 対応ブラウザーで開きます。描画用のデータをすべて含むため、ネット接続やサーバーは不要です。初回の展開には数秒かかります。ハードウェアアクセラレーションを有効にすると滑らかに動作します。

## ドローンで巡る

「ドローン」を押すと、湾から島に近づき、橋をたどり、門の上を越えてグランド・リュの店先を巡ります。大階段の手前から上昇し、修道院と尖塔を巡って湾に戻る2分55秒のループです。商店街の主な区間では徒歩ルートに沿って路面から約7〜8 mの高さで進み、看板と2階の窓を見下ろします。門や渡り廊下の手前で上昇し、屋根の上を越えると通りを斜めに見下ろしながら店先へ戻ります。

| 時間 | 見どころ |
|---|---|
| 0:00 | 湾から橋へ |
| 0:28 | ラ・メール・プラールの赤い日よけ |
| 0:36 | 王の門の屋根を越えて湾を一望 |
| 0:51 | 渡り廊下の屋根を越えてグランド・リュへ |
| 0:59 | 木組みの商店街と吊り看板 |
| 1:24 | ラ・クロッシュと教会前の坂 |
| 1:52 | 店先から城壁の上へ上昇 |
| 2:07 | 修道院の尖塔と黄金の像 |
| 2:18 | 西テラスから湾を一周 |

- 左右の矢印で区間を選び、再生中のドラッグで一時的に周囲を見渡せます。スペースキーで再生・一時停止、スライダーで任意の時刻を指定できます。
- 「元に戻る」または Esc で飛行開始前の位置へ戻ります。散策マップから直接好きな地点に移ることもできます。
- 干潮時は砂と水の境界を同じ面で連続的に描画します。反射には距離に応じたフィルタをかけ、遠い水際の明滅を抑えています。

## 音楽

「湾のひかりのワルツ」 *Lumière sur la baie – Valse* は、この散策用に作ったオリジナルの器楽曲です。ニ長調、4分の3拍子、毎分105拍。弦をはじく低音にピアノの短い和音を重ね、フレーズの合間にハープを添えました。56小節、1分36秒の曲が飛行ルートの周回をまたいで繰り返し流れます。

- 初期画面は無音です。「ドローン」を押すと曲も再生されます。音符ボタンでBGM、スピーカーで波風の音を独立して切り替えられます。音符で明示的に選んだ場合は、以降はその選択が優先されます。
- 音楽だけ聴くには **Lumiere-sur-la-baie.mp3**、連続ループの編集には **Lumiere-sur-la-baie.wav**（44.1 kHz、16ビット、ステレオ）を使用してください。どちらも `tools/music.py` で生成できます。public/baie.mp3 は再生境界の前後に1秒ずつ余白を持たせたアプリ専用音源です。

## 散策

- 左下の「自動ツアー」を押すと橋から王の門、グランド・リュ、サン・ピエール教会横を経て、大階段の上端へ進みます。続いて西テラスと城壁に視点が移ります。スペースキーで一時停止・再開できます。
- 「散策マップ」から全8地点に移動できます。左右の矢印でも順番に切り替えられます。
- 「散策マップ」→「お店」に23店を村の入口から順に掲載しました。店名を選ぶと現地の位置に近い路上に移動します。「窓を見上げる」「店先に戻る」で上下を見比べられます。前進・後退すると散策に戻ります。
- 湾ではドラッグで周回し、ホイールまたはピンチで拡大します。道ではドラッグで視線を動かし、W / S または上下矢印で道に沿って移動します。A / D で道幅の範囲内を左右に移動し、Shift を押しながらで加速します。タッチ画面では右端の上下ボタンを長押しします。
- 波のボタンで干潮・満潮、太陽のボタンで昼・夕暮れ・夜を切り替えます。初期表示は昼の干潮です。スピーカーのボタンで合成した波風の環境音を再生・停止できます。

## 映像との照合

YouTube の次の映像を場面ごとに確認しました。映像は観察用に使用し、画面や音声は作品に収録していません。

- wandering moo の [島の正面と外門（0分33秒以降）](https://www.youtube.com/watch?v=TFJoFn_A-_k&t=33s)、[グランド・リュ（1分33秒以降）](https://www.youtube.com/watch?v=TFJoFn_A-_k&t=93s)、[商店と路面（3分04秒付近）](https://www.youtube.com/watch?v=TFJoFn_A-_k&t=184s)、[城壁（8分12秒以降）](https://www.youtube.com/watch?v=TFJoFn_A-_k&t=492s)、[石段と植栽（12分33秒付近）](https://www.youtube.com/watch?v=TFJoFn_A-_k&t=753s) を参照しました。
- Felipe Dibarrart の [早朝の橋（3分33秒付近）](https://www.youtube.com/watch?v=EQgxwZ7t6dc&t=213s) で車道と歩道の構成、[修道院へ続く階段（5分56秒付近）](https://www.youtube.com/watch?v=EQgxwZ7t6dc&t=356s) で周囲の緑を確認しました。
- [モン・サン＝ミシェル観光局の案内図](https://www.ot-montsaintmichel.com/wp-content/uploads/2023/08/Fran%C3%A7ais_Plan-Mont-Saint-Michel-2023.pdf#page=2) を参考に、前哨門、Porte du Boulevard、王の門の順で通過する構成にしました。

橋の横板や舗装、門、通りをまたぐ建物、木骨壁、商品棚、看板、鐘楼と尖塔を再構成しました。干潟の水路や潮位は景観を再現するための演出で、実際の時刻や潮汐とは連動しません。人や車両は配置していません。

## 通りの窓と看板

[観光局の2026年版ガイド](https://www.calameo.com/read/0016438898f966932d6fa) と [OpenStreetMap の村内地図](https://www.openstreetmap.org/#map=19/48.63535/-1.50996) を手掛かりに、位置が分かる店舗をモデル上の近い間口に割り当てました。識別できなかった店には固有名を表示していません。全店の営業状況や現時点の入口を保証するものではありません。

- [La Mère Poulard の外観](https://monumentum.fr/monument-historique/pa00110472/le-mont-saint-michel-hotel-principal-des-etablissements-poulard) と [赤い日よけ](https://www.afrenchcollection.com/mont-st-michel-and-the-famous-la-mere-poulard/) を参考に、両翼の上階を各3列に分け、下の階には連続窓を設けました。屋根窓や手すりの寸法には推定を含みます。
- [La Sirène の木組み](https://normandielovers.fr/it/migliori-ristoranti-mont-saint-michel-mangiare/) と [Les Lutins の吊り看板](https://www.yorotabi.com/entry/mont-saint-michel-spots) を参考に、格子窓とその上の小窓、丸い人魚の看板と三人の小人を描き起こしました。
- [Auberge Saint-Pierre の正面](https://www.auberge-saint-pierre.fr/fr/seminaire.html) は石造の開口と隣り合う木骨壁の連窓に分け、青地に鍵の看板を配置しました。[Le Mouton Blanc](https://normandielovers.fr/en/hotels-on-mont-saint-michel-inside/) はスレート面と木骨面の窓割りを変えました。
- [La Vieille Auberge の写真](https://www.lavieilleauberge-montsaintmichel.com/fr/galerie-photos.html) から、坂に沿う石壁に赤紫の雨戸と地上階の鉄格子を取り付けました。

写真は参照用です。建築の外形を元に通りから確認できた面の特徴を3D化しました。窓の高さや寸法、隠れた部分、裏側、写真のない建物の窓は推定です。看板は色やモチーフを参考に描き起こしたもので、装飾、書体、ロゴ、陳列、夜の点灯は表現上の近似です。資料の撮影年代にも差があります。

### 上階の窓を推定した方法

「散策マップ」→「お店」から店を選び、「窓を見上げる」を押すと、店名の上に推定の参考にした店が表示されます。写真をもとに個別に作成した5店は「写真を参考に個別に再現」と表示します。

写真を参照した5店のモデルから、石造の縦長窓と雨戸、木骨造の2連・3連窓、スレート張りの細窓など7通りの配置を抽出しました。間口、軒までの高さ、壁の仕上げをもとに近い例を選び、窓の列数、間隔、上階の段数を決定しています。同じ壁の窓台は坂道でも水平にそろえ、屋根の傾斜に合わせて最上段を小さくするか省いています。仕上げの区分と数値はこのモデルの推定値で、現地調査に基づく寸法ではありません。

グランド・リュ周辺の34棟、82面の主窓450か所を再配置しました。連窓は縦枠で区切られた一つ一つを数え、欄間72か所と屋根窓15か所は除いています。7面は上階の有効な高さが足りないため、上階窓を設けていません。対象は商店街の建物です。修道院や住居の裏面には店舗用の配置を適用していません。

Blender のコレクション **08 | Fenêtres estimées** に推定部分をまとめました。tools/window_fit.py に配置の規則、再生成される data/window-layouts.json に各壁の参照店と窓の位置・寸法を記録しています。bays は店舗対応表の id、center は窓の水平座標、sill は窓台の標高です。

| 店名 | 参考にした店 | 窓の特徴 |
|---|---|---|
| La Porte du Roy | Auberge Saint-Pierre | 石枠の縦長窓 |
| La Confiance | Auberge Saint-Pierre | 木骨壁の2連窓 |
| Les Terrasses Poulard | Le Mouton Blanc | 小さな格子の2連窓 |
| La Boutique de La Mère Poulard | La Sirène | 木骨壁の3連窓と欄間 |
| Les Lutins | Le Mouton Blanc | 小さな格子の2連窓 |
| Les Mouettes | La Vieille Auberge | 低層の石壁に合わせた窓 |
| La Fringale | La Sirène | 木骨壁の3連窓と欄間 |
| La Belle Normande | La Mère Poulard | 縦長の窓と上階の手すり |
| La Croix Blanche | La Mère Poulard | 縦長の窓と上階の手すり |
| Le Du Guesclin | La Mère Poulard | 縦長の窓と上階の手すり |
| Le Chapeau Rouge | Auberge Saint-Pierre | 石枠の縦長窓 |
| Le Saint-Michel | Auberge Saint-Pierre | 木骨壁の2連窓 |
| Mont Burger | La Mère Poulard | 縦長の窓と上階の手すり |
| Les Nouvelles Terrasses | — | 軒下の高さが不足 |
| La Cloche | La Sirène | 木骨壁の3連窓と欄間 |
| Les Terrasses de la Baie | Le Mouton Blanc | スレート壁の細窓 |
| La Coquille | La Vieille Auberge | 低層の石壁に合わせた窓 |
| Au Pèlerin | La Vieille Auberge | 低層の石壁に合わせた窓 |

店舗の位置参照は © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。店舗対応表 data/shops.json は [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) で提供します。osm は参照した地物、id は生成モデル内の間口、point は歩行経路上の最近点です。看板の位置は元の地図上の代表点と数m以上異なることがあります。

| 順路 | 店名 | 種別 | 地図の参照先 |
|---|---|---|---|
| 01 | La Mère Poulard | ホテル・レストラン | [n846963951](https://www.openstreetmap.org/node/846963951) |
| 02 | La Porte du Roy | お土産 | [n4152012193](https://www.openstreetmap.org/node/4152012193) |
| 03 | La Confiance | レストラン | [n5292449066](https://www.openstreetmap.org/node/5292449066) |
| 04 | Les Terrasses Poulard | ホテル | [n6758018067](https://www.openstreetmap.org/node/6758018067) |
| 05 | La Boutique de La Mère Poulard | 食料品 | [n4151971691](https://www.openstreetmap.org/node/4151971691) |
| 06 | Les Lutins | 衣料品 | [n846964037](https://www.openstreetmap.org/node/846964037) |
| 07 | La Sirène | クレープ・お土産 | [n846963934](https://www.openstreetmap.org/node/846963934) |
| 08 | Auberge Saint-Pierre | ホテル・レストラン | [n11139319645](https://www.openstreetmap.org/node/11139319645) |
| 09 | Les Mouettes | お土産 | [n846963889](https://www.openstreetmap.org/node/846963889) |
| 10 | La Fringale | 軽食 | [n846964017](https://www.openstreetmap.org/node/846964017) |
| 11 | La Belle Normande | 軽食 | [n846978287](https://www.openstreetmap.org/node/846978287) |
| 12 | La Croix Blanche | ホテル・レストラン | [w948973060](https://www.openstreetmap.org/way/948973060) |
| 13 | Le Du Guesclin | ホテル・レストラン | [n846964059](https://www.openstreetmap.org/node/846964059) |
| 14 | Le Mouton Blanc | ホテル・レストラン | [w41665468](https://www.openstreetmap.org/way/41665468) |
| 15 | Le Chapeau Rouge | クレープ | [w948732582](https://www.openstreetmap.org/way/948732582) |
| 16 | Le Saint-Michel | レストラン | [w948732583](https://www.openstreetmap.org/way/948732583) |
| 17 | Mont Burger | ハンバーガー | [n11155826682](https://www.openstreetmap.org/node/11155826682) |
| 18 | Les Nouvelles Terrasses | レストラン | [w949025767](https://www.openstreetmap.org/way/949025767) |
| 19 | La Cloche | クレープ | [n14078531302](https://www.openstreetmap.org/node/14078531302) |
| 20 | La Vieille Auberge | ホテル・レストラン | [w71128584](https://www.openstreetmap.org/way/71128584) |
| 21 | Les Terrasses de la Baie | レストラン | [n7595592185](https://www.openstreetmap.org/node/7595592185) |
| 22 | La Coquille | 軽食 | [n12198960381](https://www.openstreetmap.org/node/12198960381) |
| 23 | Au Pèlerin | 軽食 | [n11906958969](https://www.openstreetmap.org/node/11906958969) |

## Blender

下の手順で Blender 4.5 LTS 用の **Mont-Saint-Michel.blend** を生成できます。テンキーの 0 でカメラビューに入り、タイムラインを再生すると5台のカメラが切り替わります。全10,972フレーム、24 fps です。ドローン区間は6,773〜10,972フレームです。音源はファイル内に格納し、2回目の再生は飛行終了に合わせて最後の1秒でフェードアウトします。建築・地形の写真テクスチャと看板の絵柄をファイルに格納しました。干潟の切り替え、空、海面反射、樹木の葉、ショーウインドーの陳列、窓の点灯、鳥などはブラウザー用に別途描画しているため、Blender の見え方とは異なります。

## データと再現範囲

IGN の Lambert-93 座標 (367758, 6846812) を水平原点とし、Three.js では東が +X、南が +Z、NGF 標高が Y です。Blender では東が +X、北が +Y、標高が Z です。1単位は1 m です。

- [IGN Géoplateforme](https://data.geopf.fr/) から2026年12月13日に取得した BD TOPO の建物・道路・城壁、LiDAR HD の地盤高 1 m・表面高 0.5 m、BD ORTHO の航空写真 0.2 m を加工しました。[Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)
- 石材、石畳、木材、スレート屋根および空の写真は [Poly Haven](https://polyhaven.com/) の CC0 素材です。個々の素材 URL は public/credits.json にあります。空は雰囲気の演出用です。見出し書体は Cormorant Garamond（SIL OFL 1.1）です。
- 実測の道を平滑化し、急坂を約16 cm単位の階段にしました。舗装やカメラの高さは歩行に合わせて一部調整しています。橋の延長、建物の屋根、修道院、アーチ、塔、窓、装飾、植生、遠景、潮位には推定や演出があります。修道院の聖堂内部・回廊や全路地は含みません。大階段上端と西テラス、城壁は独立した区間です。
- 修道院の構成は[修道院公式の見取り図・見学案内](https://www.abbaye-mont-saint-michel.fr/decouvrir/s-orienter-dans-le-monument)も参照しました。

## 再ビルド

Node.js 22.12 以降を使います。ブラウザーでの散策には Blender や Python は不要です。

```sh
git clone https://github.com/mshk/mont-saint-michel.git
cd mont-saint-michel
npm ci
npm run dev
```

表示されたローカル URL を開きます。`npm run package` で dist と単体 HTML を生成し、Mac の Chrome で `npm test` を実行できます。

モデル再生成には Python 3.11 と requirements.txt のライブラリが必要です。プロジェクト直下で次を実行します。取得済みの IGN データと写真素材は同梱しています。

```sh
mkdir -p .tools/build
python3.11 -m venv .env3
.env3/bin/python -m pip install -r requirements.txt
.env3/bin/python tools/model.py
.env3/bin/python tools/check_windows.py
.env3/bin/python tools/check.py
.env3/bin/python tools/flight.py
.env3/bin/python tools/check_clearance.py
.env3/bin/python tools/music.py
.env3/bin/python tools/blender.py
gzip -6 -c .tools/build/mont.glb > public/mont.glb.gz
npm run package
```

建物や道路の参照番号は同梱のデータに対応します。IGN の将来の配信順や形状が変わった場合、tools/fetch.py で再取得したデータには対応付けの見直しが必要です。tools/materials.py は写真素材の再取得用で、縮小処理に macOS の sips を使います。

看板の画像 data/enseignes.png は同梱済みです。絵柄を変更するときは macOS の Georgia、Arial Bold、Arial Unicode を利用し、tools/model.py の前に `.env3/bin/python tools/paint.py` を実行します。Chrome での動作確認には `node tools/test.mjs storesCheck verify` を利用できます。

音源を再生成する場合は Blender の書き出し前に `.env3/bin/python tools/music.py` を実行します。飛行経路は data/aerial.json と徒歩ルートをもとに tools/flight.py が生成します。data/flight.json のカメラ位置、注視点、垂直画角を Blender と Three.js で共有しています。検査用コマンドは `node tools/check_flight.mjs` と `node tools/check_water.mjs` です。
