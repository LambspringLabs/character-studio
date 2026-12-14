# Nonon Hero 3D (`v5.5` Gold Master — 11/11 QA PASS)

Production-ready, modular, rigged, and animated 3D hero character engineered for **Three.js / WebGL, Unreal Engine 5, Unity, and Blender 4.5+**, faithfully matched to the official Nonon House (`BEARISH` + `ALARMED` + `LIGHTER` + `SIMPLE BOY` + `HANDS: NONE`) design — verified watertight and artifact-free down to 600% macro zoom.

---

## Visual Showcase

### Side-by-Side vs. Source Concept Art

![Side-by-Side v5.5 3D Render vs Concept Art](previews/sheet_v5_vs_source.png)

### 360° Turntable & Lifelike Motion Reels

| 360° Turntable (Rotating Siren + Blink) | Lifelike Motion (Sway, Wave, Casual Walk) |
| :---: | :---: |
| ![360 Turntable](previews/Nonon_360_Turntable.gif) | ![Alive Motion](previews/Nonon_Alive_Motion.gif) |

### Macro Eyes, Watertight Face & Blink Verification

![Client Macro Eyes & Blink Sheet](previews/sheet_eyes_client_qa.png)

<details>
<summary>More inspection sheets (600% Before/After Fix, 8-Angle 360°, Macro Props, Poses & Wireframe/Rig)</summary>

#### 600% Macro Seam & Side-Profile Eye Fix (Before vs. After)
![Before vs After Macro Fix](previews/sheet_jagged_fix_before_after.png)

#### 8-Angle 360° Turnaround
![8-Angle Turnaround](previews/sheet_360_8view.png)

#### Macro Props, Handcrafted 4-Digit Hands & Outfit Craft
![Macro Props & Hands](previews/sheet_props_macro_qa.png)

#### Animation Deformation Check
![Animation Poses](previews/sheet_poses_qa.png)

#### Developer Technical QA (Clay, Wireframe & 51-Bone Skeleton)
![Developer Technical QA](previews/sheet_dev_tech_qa.png)

</details>

---

## Package Contents

| Path | Size | Purpose |
|---|---:|---|
| [`Nonon_Hero.glb`](Nonon_Hero.glb) | 12.31 MiB | **Primary Game / WebGL Ready Asset** — 2K PBR embedded, 35 modular meshes, 51 bones (incl. 16 articulated 4-digit finger bones), 4 NLA clips (`Idle`, `Happy_Sway`, `Casual_Walk`, `Big_Wave_Hello`), `Blink_L`/`Blink_R` morph targets, `KHR_materials_transmission` red acrylic siren dome |
| [`Nonon_Hero_4K.glb`](Nonon_Hero_4K.glb) | 22.96 MiB | **4K Showcase / Close-Up Edition** — identical rig & animations with full 4K BaseColor/Roughness/Metallic/Normal textures |
| [`Nonon_Hero.fbx`](Nonon_Hero.fbx) | 9.55 MiB | **Unreal Engine 5 / Unity FBX** — `-Y` forward, `+Z` up, clean unit scale `1.0`, embedded textures, baked animations, leaf bones disabled |
| [`Nonon_Hero.blend`](Nonon_Hero.blend) | 35.28 MiB | **Master Editable Blender 4.5 Source** — packed 4K PBR maps, organized into 7 clean Collections (`01_Rig` through `07_Prop_BicLighter_Tape`) |
| [`parts/`](parts/) | 5 GLBs | **Standalone Modular Parts**: `Nonon_Sculpted_Arms_4DigitHands.glb`, `Nonon_Hero_Eyes.glb`, `Nonon_HoodFlaps_Poms.glb`, `Prop_BicLighter_Tape.glb`, `Prop_SirenBeacon.glb` |
| [`textures/`](textures/) | 4K + 2K | Calibrated PBR maps (`BaseColor`, `Roughness`, `Metallic`, `Normal`) + `sampled_palette.json` |
| [`previews/`](previews/) | 11 files | QA inspection sheets, 600% before/after macro comparison, 360° Turntable & Alive Motion GIF/MP4 reels |
| [`scripts/`](scripts/) | 7 `.py` | Reproducible Blender 4.5 assembly, all-quad arm/hand generator, texture grading, automated 11-gate QA, and Cycles render scripts |
| [`qa_validation_report.json`](qa_validation_report.json) | JSON | Automated **11/11 ALL-GREEN PASS** developer QA report (`0` errors, `0` warnings) |

---

## Technical Specification & Automated QA (`11/11 PASS`)

| Gate | Status | Verified Metric |
|---|---|---|
| Triangle Budget (`<= 115k`) | **PASS** | `97,286 tris` across `35` modular meshes (incl. `4,896`-tri Sub-D arms/hands each) |
| Degenerate Faces | **PASS** | `0` degenerate faces |
| UV Coverage | **PASS** | `100%` (0 missing UVs) |
| Identity Transforms | **PASS** | `scale = (1, 1, 1)`, `rot = (0, 0, 0)` on Armature & all 35 meshes |
| Hero Height | **PASS** | `1.2000 m` exact (target `1.200 ± 0.005 m`) |
| Ground Contact | **PASS** | `0.00000 m` exact sole contact |
| Skinning Weights | **PASS** | `0` unweighted, `0` >4-influence, `0` unnormalized |
| Rigid Prop Invariance | **PASS** | `0.0000002 m` max pairwise drift across all 4 clips |
| Teal Tape Zero-Split | **PASS** | `12.81 mm` max edge (`< 15 mm`) |
| Animation Edge Stretch | **PASS** | `2.307x` max across all 4 clips (`< 2.5x`, zero spider-webs) |
| GLB Round-Trip Integrity | **PASS** | `35` meshes, `51` bones, `12` actions (`4` skeletal + `8` blink morphs) |

### Rig Hierarchy (`51` Bones — `Nonon_Armature`)
- **24 Humanoid Core Bones:** `Hips -> Spine -> Spine1 -> Spine2 -> Neck -> Head`, `Left/Right` `Shoulder -> Arm -> ForeArm -> Hand`, `UpLeg -> Leg -> Foot -> ToeBase`.
- **16 Articulated 4-Digit Hand Bones:** `Left/Right` × `HandThumb1/2`, `HandIndex1/2`, `HandMiddle1/2`, `HandPinky1/2` (50°-pronated cupped palm alignment).
- **11 Modular Socket, Gaze & Secondary Physics Bones:** `Socket_Siren`, `Siren_Rotor` (360° spin), `Socket_Lighter`, `Eye_L`, `Eye_R`, `Ear_L`, `Ear_R`, `HoodFlap_L_01/02`, `HoodFlap_R_01/02`.
