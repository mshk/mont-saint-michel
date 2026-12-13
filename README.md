# Mont Saint-Michel · モン・サン＝ミシェルを歩く

[**Open the live demo · デモを開く**](https://mshk.github.io/mont-saint-michel/)  ·  [日本語](#日本語)  ·  [日本語の詳細ガイド](README.ja.md)

[![Mont Saint-Michel from the bay, with the abbey above the walled village](Preview.jpg)](https://mshk.github.io/mont-saint-michel/)

Walk from the causeway through the King's Gate, follow the shops along Grande Rue, and climb the Grand Degré. Switch to a **2 min 55 s drone tour** for a flight over the gatehouses, along the street and around the abbey spire.

Built with Blender and Three.js by [@mshk](https://x.com/mshk) · Credit to **Codex Astra 6.3**

## Explore the island

Open the demo in a WebGL 2 browser. The interface is in Japanese. Allow a few seconds for the 3D model to load.

| Control | What it does |
| --- | --- |
| 自動ツアー | Start the walking tour. Press Space to pause or resume. |
| ドローン | Fly over the village. Drag to look around, scrub the timeline, or press Esc to return. |
| 散策マップ → お店 | Visit one of 23 storefronts. Choose 窓を見上げる to inspect the upper floors. |
| Drag, wheel or pinch | Look around and zoom. On foot, use W/S to move, A/D to sidestep and Shift to go faster. |
| Waves and sun | Toggle the tide or cycle through daylight, dusk and night. |
| Music note and speaker | Control the original waltz and the wind and waves independently. |
| GitHub / Clone | Open this repository or copy the HTTPS clone command. |

| Grande Rue from above | The abbey spire |
| --- | --- |
| ![Timber facades and hanging signs](Drone-Grande-Rue.jpg) | ![The spire and the bay](Drone-Abbaye.jpg) |

## Run locally

Use Node.js 22.12 or later. The repository includes the playable model, textures and audio. You only need Python and Blender to regenerate those assets.

```sh
git clone https://github.com/mshk/mont-saint-michel.git
cd mont-saint-michel
npm ci
npm run dev
```

Open the local URL printed by Vite. Run `npm run package` to create **Mont-Saint-Michel.html** for offline use. The [Pages workflow](.github/workflows/pages.yml) runs `npm run build:pages` on pushes to `main` and publishes only `dist/`.

### Inside the project

- [src/](src/) contains the Three.js viewer, camera controls, tides and audio.
- [tools/model.py](tools/model.py) generates the island from the bundled terrain, building footprints and shop data. [tools/flight.py](tools/flight.py) creates the camera path shared by Three.js and Blender.
- [tools/music.py](tools/music.py) synthesizes *Lumière sur la baie – Valse*, a 96-second loop in D major at 105 BPM.
- [tools/blender.py](tools/blender.py) builds the editable Blender scene with five cameras. Follow the [Python 3.11 rebuild commands](README.ja.md#再ビルド) in order to produce the audio, Blender file and compressed GLB.

### Reconstruction and sources

The exterior model uses measured terrain and footprints. Some roofs, shop placements, signs and window patterns are estimated. Five storefronts informed the window layouts of nearby buildings. Tides are simulated. The abbey interior and cloister are outside the walkthrough. See the [visual references and shop directory](README.ja.md#映像との照合).

- Terrain, buildings and aerial imagery from [IGN](https://data.geopf.fr/), BD TOPO, LiDAR HD and BD ORTHO, retrieved 13 December 2026 under [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
- Shop locations © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The [shop mapping](data/shops.json) is distributed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- [Poly Haven textures and skies](public/credits.json) are CC0. See [third-party notices](public/LICENSES.txt) for Three.js and Cormorant Garamond.

## 日本語

[**モン・サン＝ミシェルを歩く**](https://mshk.github.io/mont-saint-michel/) · [店舗一覧・参考資料・Blenderでの再生成手順](README.ja.md)

橋から王の門を抜け、グランド・リュの商店街を歩いて大階段へ。ドローンに切り替えると、門の屋根を越え、店先を見下ろしながら修道院の尖塔と湾を巡ります。1周は **2分55秒** です。

| 操作 | 楽しみ方 |
| --- | --- |
| 自動ツアー | 歩いて島を巡ります。スペースキーで一時停止・再開できます。 |
| ドローン | ドラッグで周囲を見渡し、スライダーで見たい場所へ移動できます。Esc で元の地点に戻ります。 |
| 散策マップ → お店 | 23店から選んで店先に移動し、「窓を見上げる」で上階を観察できます。 |
| 手動操作 | ドラッグで視線移動、ホイールやピンチで拡大縮小。W/S で前後、A/D で左右に移動します。 |
| 波・太陽 | 干潮と満潮、昼・夕暮れ・夜を切り替えます。 |
| 音符・スピーカー | オリジナル曲「湾のひかりのワルツ」と波風の音を別々に切り替えます。 |
| GitHub / Clone | リポジトリを開くか、クローンコマンドをコピーできます。 |

### 手元で動かす

Node.js 22.12 以降で次のコマンドを実行し、表示された URL を開きます。3Dモデル、テクスチャ、音源は同梱しています。

```sh
git clone https://github.com/mshk/mont-saint-michel.git
cd mont-saint-michel
npm ci
npm run dev
```

オフライン版は `npm run package` で生成できます。屋根、店の位置、看板、窓の配置には推定が含まれます。潮位は演出で、修道院の聖堂内部と回廊は散策範囲に含みません。

作者 [@mshk](https://x.com/mshk) · クレジット **Codex Astra 6.3**
