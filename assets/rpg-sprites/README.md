# Nonon Pixel-Art RPG Sprite Packs (`64×64` Native Grid)

Game-ready transparent-PNG pixel-art RPG sprite sheets + 80-frame `spritesheet.json` atlas metadata rendered directly from our verified 3D Gold Master rigs for **both `Nonon_Purity` and `Nonon_Hero`**, calibrated to drop straight into a top-down oblique pixel RPG world.

![Live Game Drop-In & Sprite Atlas Overview](previews/sheet_rpg_sprites_in_game_preview.png)

| `Nonon_Purity` Live Loop (`4×` Nearest-Neighbor) | `Nonon_Hero` Live Loop (`4×` Nearest-Neighbor) |
| :---: | :---: |
| ![Purity Sprite Loop](nonon-purity/Nonon_Purity_Sprite_Loop.gif) | ![Hero Sprite Loop](nonon-hero/Nonon_Hero_Sprite_Loop.gif) |

---

## Sprite Spec (Matching Live RPG World)

- **Native Cell Size:** `64 × 64 px` (character spans `~55 px` tall, matching the existing Bearish in-game scale 1:1)
- **Locked Tile Pivot / Sole Anchor:** `(32, 59)` (`bottom_center_soles`) across every single frame — elliptical translucent ground shadow (`rgba(32, 44, 64, 108)`) is locked to `(32, 59)` so characters never jitter vertically on tiles
- **Visual Style:** `9°` oblique orthographic projection, crisp **1-pixel `#2E2232` dark charcoal-plum outer silhouette outline**, selective depth-step internal contours, 36-color median-cut cel palette, strict binary alpha (`0`/`255`) on character silhouette
- **Rendering Hint:** Always render with `imageSmoothingEnabled = false` / `NEAREST` filtering, integer zoom (`2×`, `3×`, `4×`), and disabled mipmaps

---

## Included Assets (Per Character)

Both [`nonon-purity/`](nonon-purity/) and [`nonon-hero/`](nonon-hero/) follow an identical contract:

| File | Dimensions | Contents |
| :--- | :--- | :--- |
| `*_4dir_sheet_64x64.png` | `768 × 256` (`12 × 4` cells) | **Rows:** `down`, `left`, `right`, `up` · **Cols 0–3:** `idle` (blink on col 3, `5 FPS`) · **Cols 4–7:** `walk` (`7 FPS`) · **Cols 8–11:** `wave` (`7 FPS`) |
| `*_8dir_walk_64x64.png` | `256 × 512` (`4 × 8` cells) | **Rows:** `S, SW, W, NW, N, NE, E, SE` × `4` walk frames (`7 FPS`) |
| `*_idle_front_64x64.png` / `*_idle_3q_64x64.png` | `64 × 64` | Standalone front and 3/4 oblique idle sprites (+ `*_4x.png` crisp previews) |
| `*_Sprite_Loop.gif` | `256 × 256` (`4×`) | Animated preview showcasing idle + blink + 4-dir walk + wave |
| `spritesheet.json` | JSON (`80` frames) | Complete engine-ready metadata (`cellSize`, `pivot`, `pixelStyle`, `sheets`, and all `48` `core_4dir` + `32` `walk_8dir` explicit frame rects) |

### Minimal Canvas / WebGL Integration Snippet

```ts
import atlas from "./nonon-purity/spritesheet.json";

function drawSpriteFrame(
  ctx: CanvasRenderingContext2D,
  sheetImg: HTMLImageElement,
  frameKey: keyof typeof atlas.frames, // e.g. "walk_down_1" or "walk8_SE_2"
  tileX: number,
  tileY: number,
  scale = 4
) {
  const f = atlas.frames[frameKey];
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(
    sheetImg,
    f.x, f.y, f.w, f.h,
    Math.round(tileX - atlas.pivot.x * scale),
    Math.round(tileY - atlas.pivot.y * scale),
    f.w * scale,
    f.h * scale
  );
}
```
