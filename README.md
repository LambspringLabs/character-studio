# Character Studio

A collection archive and character customizer for Milady Maker, Radbro Webring V2,
and nonon, with selectable traits and appearance themes.

## What works

- Sage, Ocean, Lilac, and Rose themes, each with Light, Dark, and System modes.
  Appearance is saved per browser, synchronized between tabs, and applied before
  first paint. System mode follows device changes. Themes leave artwork untouched.
- All 20,000 token IDs indexed and searchable, with complete metadata and available character images.
- Image archive: 19,979 genuine portraits. Radbro has 4,974 verified full-size images,
  five thumbnail-only fallbacks, and 21 unavailable portraits, labeled per token.
  The audit detected 96 generic CDN replacements, repaired 72, and excluded the rest.
- Milady: all 261 original visual trait values resolve to official Remilia layers.
  The generator's 57 extra options are included, for 318 selectable options.
  All 331 source files (including 13 helpers) were acquired separately.
- Milady composition honors eye masks, hue/saturation/lightness, color darkening,
  layer order, artist exclusions, blend modes, and base-under-shirt substitution.
- Save PNG (1000 × 1250), shuffle with locks, reset to any token, save/load recipes.
- Radbro V2: all 692 values in 23 categories; nonon: all 1,516 values in 12.
  Their custom selections are **recipes**, not rendered composites. Exact existing
  combinations display the corresponding token; otherwise the portrait is labeled
  reference-only. No flattened crop or AI reconstruction is passed off as a layer.

## Known source limits

Original Radbro V2 and nonon artwork layers were not found in the official public
sites, source bundles, repositories, storage listings, or metadata inspected.
nonon has hand-painted compatibility subtraits, so transparent layers alone may
not be sufficient without its render rules. Source access remains necessary to
complete arbitrary authentic composition for these two collections.

No verified canonical per-token 3D model set was found. Public community avatars
were archived for study and recorded separately. Some VRMs contain author-only /
redistribution-prohibited metadata despite a repository-level VPL license; those
files are not republished by this sample.

## Nonon 3D & Pixel-Art RPG Asset Packages (`assets/`)

Custom, production-ready, rigged, animated 3D hero characters and matching 64×64 pixel-art RPG sprite sheets built specifically for game engine integration (Three.js / WebGL, Unreal Engine 5, Unity, Godot, and HTML5 Canvas / PixiJS / Phaser) are checked in under `assets/` (stored outside `public/` so web builds and Cloudflare static deployments stay lean and unaffected):

### 1. Nonon Hero 3D (`assets/nonon-hero-3d/`)
- **Traits:** `BEARISH` + `ALARMED` + `LIGHTER` + `SIMPLE BOY` + `HANDS: NONE` — see [`assets/nonon-hero-3d/README.md`](assets/nonon-hero-3d/README.md).
- **Formats:** `Nonon_Hero.glb` (2K game-ready), `Nonon_Hero_4K.glb` (4K showcase), `Nonon_Hero.fbx` (UE5/Unity), `Nonon_Hero.blend`, 5 modular part `.glb`s, and 4K/2K calibrated PBR maps.
- **Rig & QA:** 51-bone skeleton, 4 NLA clips, zero-Z-fight `Blink_L`/`Blink_R` morphs, **11/11 QA PASS** ([`qa_validation_report.json`](assets/nonon-hero-3d/qa_validation_report.json)).

### 2. Nonon Purity 3D (`assets/nonon-purity-3d/`)
- **Traits:** `COSTUME: PURITY` + `NOGGIN: BLUE POPPER` + `HAIR: POPPER` + `EYES: ICONIC WIZARDRY` + `SHOES: POPPERS CELESTE` + `HANDS: NONE` — see [`assets/nonon-purity-3d/README.md`](assets/nonon-purity-3d/README.md).
- **Formats:** `Nonon_Purity.glb` (`13.42 MiB`), `Nonon_Purity_4K.glb`, `Nonon_Purity.fbx`, `Nonon_Purity.blend`, 5 modular part `.glb`s, and calibrated 4K/2K PBR + 2K purple-star iris textures.
- **Rig & QA:** 48-bone skeleton (incl. 16 articulated 4-digit finger bones, 2-bone spring magenta hood tails, and rigid crown/badge sockets), 4 NLA clips, bangs-immune glass-smooth `Blink_L`/`Blink_R` morphs, **11/11 QA PASS** ([`qa_validation_report.json`](assets/nonon-purity-3d/qa/qa_validation_report.json)) + Astra 6.3 Ultra audit ([`astra_final_qa_audit.md`](assets/nonon-purity-3d/qa/astra_final_qa_audit.md)).

### 3. Pixel-Art RPG Sprite Packs (`assets/rpg-sprites/`)
- **Characters:** Both **`Nonon_Purity`** and **`Nonon_Hero`** — see [`assets/rpg-sprites/README.md`](assets/rpg-sprites/README.md).
- **Spec:** Native `64×64 px` transparent PNG cells with locked `(32, 59)` sole pivot, crisp 1px `#2E2232` outer silhouette outline, 36-color cel quantization, and elliptical tile drop shadow.
- **Sheets:** 4-direction core atlas (`down/left/right/up` × `idle[4 w/ blink]` + `walk[4]` + `wave[4]`), 8-direction walk atlas (`S/SW/W/NW/N/NE/E/SE` × `4`), standalone idle sprites, 4× crisp previews, animated loop GIFs, live-game drop-in comparison preview, and complete 80-frame `spritesheet.json` metadata per character.

Milady's original metadata URL for token #1000 incorrectly serves #1001. The
sample uses the correctly identified official maker record, which matches the
current original #1000 image. The conflicting raw response is retained locally.
Minted footer badges/grade bars are not generator layers and are not reproduced.
Milady assets are published by the official collection under Viral Public License;
attribution and source links are included in the scan report.

## Reproduce

The untouched source archive is `../../research/nft-archive/`, outside this Site's
Git repository. Each collection contains its acquisition scripts, source receipts,
token/trait indices, original images, and coverage findings. The sample creates
lossless WebP derivatives of the downloaded layers; original files remain intact.

```powershell
Copy-Item .openai/hosting.example.json .openai/hosting.json
npm ci
python scripts/prepare-catalog.py
node --test scripts/verify-catalog.mjs
npx tsc --noEmit
npx oxlint app lib scripts/verify-catalog.mjs
npm run dev
npm run build
```

Data export can be regenerated only where the local archive exists; all generated
web data and web layers are checked into this Site so deployment does not need it.
Skip `prepare-catalog.py` when using the checked-in catalog and layers. Hosting
configuration is local and excluded from source control.

## Validation

Catalog checks verify exact ID ranges and uniqueness, all 10,000 Milady render
plans, every Radbro/nonon attribute value, the #1000 correction, all published
layer files, masking-related draw rules, lock behavior, and honest recipe flags.
Independent source-image reconstruction of Milady #0 and #1000 closely matches
their original artwork (mean RGB error over the top 80% below 0.35/255). This
confirms source alignment; it is not a claim of identical minted footer graphics.

TypeScript, scoped application lint, and production build pass. The scaffold's
full lint command reports existing issues in unmodified bundled UI components;
those vendored files are retained as supplied. Browser interaction and physical
device testing were not performed in this pass.
