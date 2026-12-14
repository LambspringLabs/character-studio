# Nonon Purity 3D — Production Gold Master (`v2.3`)

**Traits:** `COSTUME: PURITY` · `NOGGIN: BLUE POPPER` · `HAIR: POPPER` (lavender side-swept bangs) · `EYES: ICONIC WIZARDRY` (royal-violet 4-point star sparkle) · `SHOES: POPPERS CELESTE` (cyan Mary-Janes + cuffed pink socks + inner-medial rosy-pink pom-poms) · `HANDS: NONE` (4-digit handcrafted vinyl hands)

![Nonon Purity v2.3 Gold Master vs Source](previews/sheet_purity_vs_source.png)

| 360° Studio Turntable | Alive Motion (`Happy_Sway` + `Big_Wave_Hello`) |
| :---: | :---: |
| ![360 Turntable](previews/Nonon_Purity_360_Turntable.gif) | ![Alive Motion](previews/Nonon_Purity_Alive_Motion.gif) |

---

## Developer Spec & Automated QA (`11/11 PASS`)

Independent verification via `qa_validate_purity.py` ([`qa/qa_validation_report.json`](qa/qa_validation_report.json)) and **Astra 6.3 Ultra** (`gpt-6.3-astra`) static QA audit ([`qa/astra_final_qa_audit.md`](qa/astra_final_qa_audit.md)):

| Metric | Verified Value | Status |
| :--- | :--- | :---: |
| **Topology** | `80,420 tris` / `40,576 verts` across `17` modular meshes (`0` degenerate faces) | **PASS** |
| **UV & Normals** | 100% UV coverage, welded face seams (`13,172` dup seam verts merged), `0` inverted eye/eyelid polys | **PASS** |
| **Real-World Scale** | Exact `1.2000 m` height (`120 cm`), sole contact `Z = -0.00000 m`, unit identity transforms | **PASS** |
| **Skeleton** | `48` bones (`24` humanoid + `16` articulated 4-digit finger bones + `4` 2-bone spring magenta hood-tail bones + `2` gaze eye bones + `2` rigid sockets) | **PASS** |
| **Skinning** | `0` unweighted verts, `0` exceeding 4 influences/vert, `0` bad weight sums | **PASS** |
| **Rigid Prop Invariance** | `0.0000002 m` max pairwise drift across all 4 clips (`Socket_HoodTop`, `Socket_ChestBadge`, `LeftFoot`/`RightFoot`) | **PASS** |
| **Animation Deformation** | `2.485x` max edge stretch (`< 2.50x` gate) across `Idle`, `Happy_Sway`, `Casual_Walk`, `Big_Wave_Hello` | **PASS** |
| **GLB Round-Trip** | `14.07 MB` (`Nonon_Purity.glb`), `48` bones, `10` actions (4 skeletal + 6 synchronized blink tracks), `6` blink morph meshes | **PASS** |

---

## Directory Layout

- [`models/Nonon_Purity.glb`](models/Nonon_Purity.glb) — **Recommended web / Three.js / Unity (`glTFast`) / Godot** (2K calibrated PBR, `13.42 MiB`)
- [`models/Nonon_Purity_4K.glb`](models/Nonon_Purity_4K.glb) — 4K hero showcase GLB (`28.20 MiB`)
- [`models/Nonon_Purity.fbx`](models/Nonon_Purity.fbx) — Unreal Engine 5 / Unity FBX (`10.68 MiB`)
- [`models/Nonon_Purity.blend`](models/Nonon_Purity.blend) — Master editable Blender 4.5+ scene with packed 4K/2K textures and 7 clean collections (`38.80 MiB`)
- [`models/parts/`](models/parts/) — 5 standalone modular part `.glb` files (`arms_hands`, `eyes_blink`, `hood_accessories`, `chest_cross_badge`, `shoe_poms`)
- [`textures/`](textures/) — 4K & 2K calibrated BaseColor, Roughness, Metallic, Normal, plus 2K `T_Purity_EyeIris_2K.png`, `T_Purity_EyeStarEmit_2K.png`, and `sampled_palette.json`
- [`previews/`](previews/) — 360° 8-view sheet, macro eye/blink QA sheet, macro prop/skirt/shoe sheet, animation poses sheet, dev clay/wireframe/skeleton sheet, and MP4/GIF turntables

## Visual QA Sheets

![360 8-View Turnaround](previews/sheet_360_8view.png)
![Eyes and Blink Macro QA](previews/sheet_eyes_client_qa.png)
![Props, Hands, Skirt and Shoes Macro QA](previews/sheet_props_macro_qa.png)
![Animation Poses QA](previews/sheet_poses_qa.png)
![Developer Clay, Wireframe and Rig QA](previews/sheet_dev_tech_qa.png)
