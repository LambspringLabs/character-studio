r"""
v5 Precision 4K/2K PBR Texture Calibration & 3D-Projected UV Painting Pipeline for Track A3:
  Step 1 (Blender pass, run first): Extracts exact 3D-to-UV pixel maps on Track A3's mesh for:
    - Eye sockets (elliptical, 16px-dilated across UV seams!)
    - Face forehead/cheeks/chin/neck 3D coordinates (for tucked periwinkle brows, warm dusty-mauve
      lower-cheek & chin airbrush shading, and curved soft pout mouth!)
    - Shirt/collar/belt/bead-eyes spatial masks (so matte cotton black trim gets rough=0.84,
      NEVER glossy rough=0.22!)
    - Shoe icy-blue sock cutout window
    - Baked Cycles 4K Ambient Occlusion pass for subtle sculptural crevice/fold depth in glTF/UE5/Unity!
  Step 2 (System Python + PIL/NumPy): Applies rich AgX-calibrated semantic color grading,
    clean UV painting, AO tinting, and Fable-5.2 gloss-hierarchy roughness/metallic maps,
    saving 4K & 2K sets to C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D\textures\
"""
import os, sys, json, math

ROOT_DIR = r"C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D"
SRC_TEX_DIR = os.path.join(ROOT_DIR, "candidates", "trackA3_v5_frontback_m71", "model_textures")
RIG_GLB = os.path.join(ROOT_DIR, "rigging", "trackA3", "merged_animations.glb")
OUT_DIR = os.path.join(ROOT_DIR, "textures")
os.makedirs(OUT_DIR, exist_ok=True)
AUX_DIR = os.path.join(ROOT_DIR, "textures", "v5_aux")
os.makedirs(AUX_DIR, exist_ok=True)


def run_blender_extract_and_ao():
    """Run inside Blender 4.5: extract 3D-projected UV masks & bake 2K smooth Cycles AO on Track A3!"""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=RIG_GLB)
    base = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()

    # Apply 1.028x scale & ground at Z=0 in temporary scene so 3D coords match assemble_nonon_v5.py 1:1!
    sc = arm.scale.x * 1.028
    for v in base.data.vertices:
        v.co *= sc
    min_z = min(v.co.z for v in base.data.vertices)
    for v in base.data.vertices:
        v.co.z -= min_z
    base.data.update()
    arm.scale = (1, 1, 1)
    base.scale = (1, 1, 1)
    base.matrix_parent_inverse.identity()
    bpy.context.view_layer.update()

    # Extract 3D polygon centroid + UV coordinates for every region of interest!
    uv_d = base.data.uv_layers.active.data
    face_polys = []     # [cx, cy, cz, [[u,v], ...]]
    eye_uv_polys = []   # elliptical eye-socket polygons
    tee_polys = []      # white tee + black collar/sleeve zone (matte rough=0.84)
    belt_polys = []     # black belt zone (satin rough=0.46)
    bead_polys = []     # bear bead eyes & bear nose (glossy rough=0.18)
    cutout_polys = []   # shoe icy-blue sock instep cutout window

    for poly in base.data.polygons:
        c = poly.center
        uvs = [[round(uv_d[li].uv.x, 5), round(uv_d[li].uv.y, 5)] for li in poly.loop_indices]

        # Face + neck front region (Z 0.53..0.76, Y < -0.04, |X| < 0.165)
        if 0.525 < c.z < 0.765 and c.y < -0.025 and abs(c.x) < 0.168:
            face_polys.append([round(c.x, 5), round(c.y, 5), round(c.z, 5), uvs])

        # Elliptical eye-socket polygons (centered around Track A3 eyes (±0.088, z=0.675))
        if c.y < -0.090:
            for sgn in (1.0, -1.0):
                dx = (c.x - sgn * 0.088) / 0.052
                dz = (c.z - 0.676) / 0.062
                if dx * dx + dz * dz < 1.15:
                    eye_uv_polys.append(uvs)
                    break

        # White tee + black ringer collar & cuffs
        if 0.440 < c.z < 0.578 and abs(c.x) < 0.135:
            tee_polys.append(uvs)

        # Black belt band & hanging diagonal tail
        if 0.365 < c.z < 0.452 and abs(c.x) < 0.115:
            belt_polys.append(uvs)

        # Bear bead eyes & bear nose (upper hood front)
        if c.z > 0.800 and c.y < -0.100 and abs(c.x) < 0.175:
            bead_polys.append(uvs)

        # Shoe icy-blue instep cutout window (on front upper vamp above pom-pom)
        if 0.085 < c.z < 0.128 and c.y < -0.075 and 0.032 < abs(c.x) < 0.125:
            cutout_polys.append(uvs)

    with open(os.path.join(AUX_DIR, "v5_uv_regions.json"), "w") as f:
        json.dump({
            "face_polys": face_polys,
            "eye_uv_polys": eye_uv_polys,
            "tee_polys": tee_polys,
            "belt_polys": belt_polys,
            "bead_polys": bead_polys,
            "cutout_polys": cutout_polys,
        }, f)
    print(f"[v5 UV Extract] face={len(face_polys)}, eyes={len(eye_uv_polys)}, tee={len(tee_polys)}, belt={len(belt_polys)}, bead={len(bead_polys)}, cutout={len(cutout_polys)}")

    # Bake 2K smooth Ambient Occlusion map on RTX 5080 Cycles GPU (~3 seconds!)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == dt)
                scene.cycles.device = "GPU"
                break
        except Exception:
            continue
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    # World AO distance
    w = bpy.data.worlds.new("AOWorld")
    scene.world = w
    w.light_settings.distance = 0.095 if hasattr(w, "light_settings") else 0.095

    ao_img = bpy.data.images.new("Baked_AO_2K", width=2048, height=2048, alpha=False)
    ao_img.colorspace_settings.name = "Non-Color"

    mat = base.data.materials[0]
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    # Use a dedicated AO shader -> Emission bake for exact distance=0.085m control!
    n_ao = nodes.new("ShaderNodeAmbientOcclusion")
    n_ao.samples = 16
    n_ao.inputs["Distance"].default_value = 0.085
    n_emit = nodes.new("ShaderNodeEmission")
    out_n = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    links.new(n_ao.outputs["AO"], n_emit.inputs["Color"])
    links.new(n_emit.outputs["Emission"], out_n.inputs["Surface"])

    n_bake = nodes.new("ShaderNodeTexImage")
    n_bake.image = ao_img
    for n in nodes:
        n.select = False
    n_bake.select = True
    nodes.active = n_bake

    bpy.ops.object.select_all(action="DESELECT")
    base.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.bake(type="EMIT", margin=8, use_clear=True)

    ao_path = os.path.join(AUX_DIR, "baked_ao_2k.png")
    ao_img.filepath_raw = ao_path
    ao_img.file_format = "PNG"
    ao_img.save()
    print("[v5 AO Bake] Saved:", ao_path)


def run_pil_polish():
    """Run inside system Python (PIL + NumPy): color-grade, paint eyes/brows/chin/mouth, build 4K & 2K PBR maps."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

    base_im = Image.open(os.path.join(SRC_TEX_DIR, "base_color.png")).convert("RGB")
    W, H = base_im.size
    rough_im = Image.open(os.path.join(SRC_TEX_DIR, "roughness.png")).convert("L").resize((W, H), Image.BILINEAR)
    norm_im = Image.open(os.path.join(SRC_TEX_DIR, "normal.png")).convert("RGB").resize((W, H), Image.BILINEAR)
    ao_im = Image.open(os.path.join(AUX_DIR, "baked_ao_2k.png")).convert("L").resize((W, H), Image.BILINEAR)

    regions = json.load(open(os.path.join(AUX_DIR, "v5_uv_regions.json")))

    base = np.array(base_im, dtype=np.float32) / 255.0
    rough_orig = np.array(rough_im, dtype=np.float32) / 255.0
    norm = np.array(norm_im, dtype=np.float32)
    ao = np.array(ao_im, dtype=np.float32) / 255.0

    # --- HSV decomposition ---
    def rgb_to_hsv(arr):
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        cmax = np.maximum(np.maximum(r, g), b)
        cmin = np.minimum(np.minimum(r, g), b)
        delta = cmax - cmin
        sat = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
        hue = np.zeros_like(cmax)
        nz = delta > 1e-6
        mr = nz & (cmax == r)
        mg = nz & (cmax == g) & (~mr)
        mb = nz & (~mr) & (~mg)
        hue[mr] = 60.0 * (((g[mr] - b[mr]) / delta[mr]) % 6.0)
        hue[mg] = 60.0 * (((b[mg] - r[mg]) / delta[mg]) + 2.0)
        hue[mb] = 60.0 * (((r[mb] - g[mb]) / delta[mb]) + 4.0)
        return hue, sat, cmax

    def hsv_to_rgb(hue, sat, val):
        h = (hue % 360.0) / 60.0
        c = val * sat
        x = c * (1.0 - np.abs((h % 2.0) - 1.0))
        m = val - c
        hi = np.floor(h).astype(np.int32) % 6
        r = np.choose(hi, [c, x, 0.0, 0.0, x, c]) + m
        g = np.choose(hi, [x, c, c, x, 0.0, 0.0]) + m
        b = np.choose(hi, [0.0, 0.0, x, c, c, x]) + m
        return np.stack([r, g, b], axis=-1)

    hue, sat, val = rgb_to_hsv(base)

    # Helper to rasterize UV polygon list with optional dilation & feather
    def rasterize_polys(poly_list, dilate_px=0, blur_px=2.0):
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        for uvs in poly_list:
            pts = [(int(round(u * W)), int(round((1.0 - v) * H))) for u, v in uvs]
            if len(pts) >= 3:
                dr.polygon(pts, fill=255)
        if dilate_px > 0:
            k = dilate_px * 2 + 1
            m = m.filter(ImageFilter.MaxFilter(size=min(19, k)))
            if dilate_px > 8:
                m = m.filter(ImageFilter.MaxFilter(size=min(19, k)))
        if blur_px > 0:
            m = m.filter(ImageFilter.GaussianBlur(radius=blur_px))
        return np.array(m, dtype=np.float32) / 255.0

    # --- Semantic masks ---
    is_brown_hood    = (hue >= 10) & (hue <= 42) & (sat > 0.24) & (val > 0.16) & (val < 0.78)
    is_cream_pads    = (hue >= 15) & (hue <= 48) & (sat >= 0.07) & (sat <= 0.30) & (val > 0.65)
    is_gold_buckle   = (hue >= 34) & (hue <= 58) & (sat > 0.36) & (val > 0.40)
    is_purple_shorts = (hue >= 245) & (hue <= 298) & (sat > 0.25) & (val > 0.18)
    is_pink_shoes    = ((hue >= 302) | (hue <= 8)) & (sat > 0.25) & (val > 0.36)
    is_mint_socks    = (hue >= 120) & (hue <= 185) & (sat > 0.18) & (val > 0.40)
    is_very_dark     = (val < 0.20)
    is_skin_or_white = (sat < 0.16) & (val > 0.58)

    def soft_mask(bmask, r=2.0):
        im = Image.fromarray((bmask.astype(np.uint8) * 255), mode="L").filter(ImageFilter.GaussianBlur(radius=r))
        return np.array(im, dtype=np.float32) / 255.0

    # 1. RICH AGX-CALIBRATED COLOR GRADING (Specialist #4 exact targets!)
    graded = base.copy()

    # Bear hood chocolate brown -> rich cocoa-chestnut (~#6F442E pre-lighting)
    m_br = soft_mask(is_brown_hood, 2.0)[..., None]
    h_br = (hue - 2.8) % 360.0
    s_br = np.clip(sat * 1.02, 0.0, 1.0)
    v_br = np.clip((val ** 1.12) * 0.90, 0.0, 1.0)
    graded = graded * (1.0 - m_br) + hsv_to_rgb(h_br, s_br, v_br) * m_br

    # Cream ear/muzzle pads -> warm oatmeal (#E0C2B0)
    m_cr = soft_mask(is_cream_pads, 2.0)[..., None]
    v_cr = np.clip((val ** 1.06) * 0.96, 0.0, 1.0)
    s_cr = np.clip(sat * 1.08, 0.0, 1.0)
    graded = graded * (1.0 - m_cr) + hsv_to_rgb(hue, s_cr, v_cr) * m_cr

    # Royal violet-purple shorts -> rich #5B1896 (preserves white stitching!)
    m_pu = soft_mask(is_purple_shorts, 1.5)[..., None]
    h_pu = (hue - 2.0) % 360.0
    s_pu = np.clip(sat * 0.96, 0.0, 0.92)
    v_pu = np.clip((val ** 1.08) * 0.94, 0.0, 1.0)
    graded = graded * (1.0 - m_pu) + hsv_to_rgb(h_pu, s_pu, v_pu) * m_pu

    # Berry-magenta Mary-Jane shoes -> deep #B84282 (kills baby-pink!)
    m_pk = soft_mask(is_pink_shoes, 2.0)[..., None]
    h_pk = (hue - 5.5) % 360.0
    s_pk = np.clip(sat * 1.12, 0.0, 1.0)
    v_pk = np.clip((val ** 1.24) * 0.88, 0.0, 1.0)
    graded = graded * (1.0 - m_pk) + hsv_to_rgb(h_pk, s_pk, v_pk) * m_pk

    # Seafoam-mint cuffed socks -> vibrant #45B68E
    m_mn = soft_mask(is_mint_socks, 2.0)[..., None]
    s_mn = np.clip(sat * 1.16, 0.0, 1.0)
    v_mn = np.clip((val ** 1.16) * 0.91, 0.0, 1.0)
    graded = graded * (1.0 - m_mn) + hsv_to_rgb(hue, s_mn, v_mn) * m_mn

    # Unify vinyl skin to cool porcelain (#E8E3ED) — removes warm-pink cheek clash!
    m_sk = soft_mask(is_skin_or_white, 2.0)[..., None]
    sk_cool = np.stack([
        np.clip(graded[..., 0] * 0.975, 0.0, 1.0),
        np.clip(graded[..., 1] * 0.985, 0.0, 1.0),
        np.clip(graded[..., 2] * 1.015, 0.0, 1.0),
    ], axis=-1)
    graded = graded * (1.0 - m_sk) + sk_cool * m_sk

    # 2. CLEAN 3D-PROJECTED FACE PAINTING (Eyes Socket Clean + Tucked Brows + Mauve Chin/Neck + Soft Pout Mouth!)
    # Protect brown hood pixels strictly so face painting NEVER bleeds onto brown hood!
    is_not_brown = ((base[..., 0] - base[..., 2]) < 0.11)

    # First: 16px-dilated elliptical UV cleanup of old baked eye pixels -> continuous cool porcelain skin!
    eye_mask = rasterize_polys(regions["eye_uv_polys"], dilate_px=12, blur_px=5.0)
    m_eye = (eye_mask * is_not_brown.astype(np.float32))[..., None]
    porcelain = np.array([234.0 / 255.0, 230.0 / 255.0, 238.0 / 255.0], dtype=np.float32)
    graded = graded * (1.0 - m_eye) + porcelain[None, None, :] * m_eye

    # Flatten Normal & Roughness across the ENTIRE white porcelain face (and eye sockets) -> 100% glass-smooth baby vinyl!
    flat_n = np.array([128.0, 128.0, 255.0], dtype=np.float32)
    face_only_polys = [uvs for (cx, cy, cz, uvs) in regions["face_polys"] if cz >= 0.592]
    face_norm_mask = rasterize_polys(face_only_polys, dilate_px=12, blur_px=6.0)
    m_face_n = np.clip(np.maximum(m_eye[..., 0], face_norm_mask * is_not_brown.astype(np.float32)), 0.0, 1.0)[..., None]
    norm = norm * (1.0 - m_face_n) + flat_n[None, None, :] * m_face_n

    # Soften blocky Meshy normal artifacts on the plush brown bear hood & cream pads (silky-smooth close-ups!)
    norm_soft = np.array(
        Image.fromarray(np.clip(norm, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(radius=3.5)),
        dtype=np.float32,
    )
    m_hood_n = soft_mask(is_brown_hood | is_cream_pads, 4.0)[..., None]
    norm = norm * (1.0 - m_hood_n) + (norm_soft * 0.45 + flat_n[None, None, :] * 0.55) * m_hood_n

    # Now paint smooth 3D-projected face shading (mauve chin/neck/cheeks + tucked periwinkle brows + arched pout mouth!)
    # Rasterize 3D face polygon colors cleanly on 2K canvas then upscale cleanly to 4K!
    S = 2048
    face_col_im = Image.new("RGB", (S, S), (234, 230, 238))
    face_w_im = Image.new("L", (S, S), 0)
    dr_fc = ImageDraw.Draw(face_col_im)
    dr_fw = ImageDraw.Draw(face_w_im)

    # Track A3 face landmarks (scaled 1.028x, grounded at Z=0):
    #   FACE_WHITE: X=[-0.134,+0.145], Z=[0.597, 0.749], faceW=0.278, faceH=0.152
    #   NECK: Z=[0.530, 0.605]
    #   Eyes center will sit at |x|=0.088, z=0.668
    #   Brows tucked right under hood arch: |x|=0.049, z=0.740 (rx=0.033, rz=0.021)
    #   Mouth gentle pout arch: z=0.620, |x|<=0.045
    for cx, cy, cz, uvs in regions["face_polys"]:
        pts = [(int(round(u * S)), int(round((1.0 - v) * S))) for u, v in uvs]
        if len(pts) < 3:
            continue
        # Only paint skin pixels (below hood arch z < 0.752; hood mask protects brown anyway!)
        r_c, g_c, b_c = 234.0, 230.0, 238.0
        w_paint = 0.0

        # (a) Warm dusty-mauve lower-cheek, chin & neck airbrush shading!
        if cz < 0.678:
            # Smooth drop from z=0.678 -> chin z=0.597 -> neck z=0.550
            s_chin = max(0.0, min(1.0, (0.678 - cz) / 0.082)) ** 1.35
            s_outer = max(0.0, min(1.0, (abs(cx) - 0.082) / 0.055)) * max(0.0, min(1.0, (0.692 - cz) / 0.055))
            s_tot = min(1.0, s_chin + 0.30 * s_outer)
            if cz < 0.602:
                # Deep mauve-plum neck cast shadow directly under chin (#826673)!
                s_neck = max(0.0, min(1.0, (0.605 - cz) / 0.032))
                r_c = 234.0 * (1.0 - s_tot) + 148.0 * s_tot
                g_c = 230.0 * (1.0 - s_tot) + 120.0 * s_tot
                b_c = 238.0 * (1.0 - s_tot) + 132.0 * s_tot
                r_c = r_c * (1.0 - 0.35 * s_neck) + 122.0 * (0.35 * s_neck)
                g_c = g_c * (1.0 - 0.35 * s_neck) + 96.0 * (0.35 * s_neck)
                b_c = b_c * (1.0 - 0.35 * s_neck) + 110.0 * (0.35 * s_neck)
                w_paint = max(w_paint, 0.88)
            else:
                r_c = 234.0 * (1.0 - s_tot) + 158.0 * s_tot
                g_c = 230.0 * (1.0 - s_tot) + 130.0 * s_tot
                b_c = 238.0 * (1.0 - s_tot) + 141.0 * s_tot
                w_paint = max(w_paint, 0.78 * s_tot)

        # (b) Tucked cool-periwinkle forehead brow ovals (directly under brown hood arch — crisp & clean!)
        if cz > 0.696:
            # First ensure clean porcelain skin above eyes (erases any stray dark brow/lash rim edge!)
            if cz < 0.752:
                w_paint = max(w_paint, 0.90)
            best_b = 0.0
            for sgn in (1.0, -1.0):
                dx = (cx - sgn * 0.049) / 0.035
                dz = (cz - 0.736) / 0.022
                d2 = dx * dx + dz * dz
                if d2 < 1.0:
                    fb = (1.0 - d2) ** 0.50
                    if fb > best_b:
                        best_b = fb
            if best_b > 0.04:
                # Crisp periwinkle-lavender brow pad matching ref_hero_front.jpg (#CFC8E8 -> #A9A0C8 lower shade!)
                low_s = max(0.0, min(1.0, (0.734 - cz) / 0.020))
                br_r = 204.0 * (1.0 - 0.16 * low_s)
                br_g = 197.0 * (1.0 - 0.17 * low_s)
                br_b = 232.0 * (1.0 - 0.13 * low_s)
                r_c = r_c * (1.0 - best_b) + br_r * best_b
                g_c = g_c * (1.0 - best_b) + br_g * best_b
                b_c = b_c * (1.0 - best_b) + br_b * best_b
                w_paint = max(w_paint, 0.96)

        # (c) Crisp soft arched pout mouth (z ≈ 0.621, width ±0.044m, gentle ⌒ droop -2.2mm at corners!)
        if abs(cx) < 0.052 and 0.608 < cz < 0.632:
            z_m = 0.6215 - 0.0024 * ((cx / 0.045) ** 2)
            dist_z = abs(cz - z_m)
            taper_x = max(0.0, 1.0 - (abs(cx) / 0.046) ** 2.6)
            if taper_x > 0.02:
                # Core dark dusty-mauve slit + soft pout halo
                core = math.exp(-((dist_z / 0.0016) ** 2)) * taper_x
                halo = math.exp(-((dist_z / 0.0046) ** 2)) * taper_x * 0.45
                m_w = min(1.0, core * 0.90 + halo)
                if m_w > 0.04:
                    mr, mg, mb = 120.0, 94.0, 104.0
                    r_c = r_c * (1.0 - m_w) + mr * m_w
                    g_c = g_c * (1.0 - m_w) + mg * m_w
                    b_c = b_c * (1.0 - m_w) + mb * m_w
                    w_paint = max(w_paint, m_w * 0.95)

        if w_paint > 0.02:
            dr_fc.polygon(pts, fill=(int(r_c), int(g_c), int(b_c)))
            dr_fw.polygon(pts, fill=int(min(255, w_paint * 255)))

    # Smooth & dilate face paint slightly across UV seams, strictly clipped by is_not_brown!
    face_col_4k = np.array(face_col_im.filter(ImageFilter.GaussianBlur(radius=3.5)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    face_w_4k = np.array(face_w_im.filter(ImageFilter.MaxFilter(size=5)).filter(ImageFilter.GaussianBlur(radius=4.0)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    # Don't paint over dark tee collar at Z < 0.555
    is_not_dark_collar = (val > 0.25)
    m_fp = (face_w_4k * is_not_brown.astype(np.float32) * is_not_dark_collar.astype(np.float32))[..., None]
    graded = graded * (1.0 - m_fp) + face_col_4k * m_fp

    # 3. CLEAN ICY-BLUE SHOE SOCK CUTOUT WINDOW (#C6D8FF)
    # Only brighten the bright white/light-blue instep window pixels (protect magenta strap & mint poms!)
    cutout_m = rasterize_polys(regions["cutout_polys"], dilate_px=2, blur_px=2.0)
    is_cutout_light = (val > 0.62) & (sat < 0.28)
    m_cu = (cutout_m * is_cutout_light.astype(np.float32))[..., None]
    icy_blue = np.array([198.0 / 255.0, 216.0 / 255.0, 255.0 / 255.0], dtype=np.float32)
    graded = graded * (1.0 - m_cu) + icy_blue[None, None, :] * m_cu

    # 4. BAKE SUBTLE SCULPTURAL AO / CAVITY DEPTH INTO BASECOLOR (so GLB / WebGL / UE5 match Cycles!)
    ao_remap = np.clip((ao - 0.16) / 0.84, 0.0, 1.0) ** 1.30
    # Warm-mauve cavity tint on pale skin/tee, rich deep self-hue darkening on hood/shorts/shoes!
    cav_skin = np.array([0.62, 0.51, 0.59], dtype=np.float32)
    ao_fac = (1.0 - ao_remap)[..., None]
    is_pale = (sat < 0.18)[..., None].astype(np.float32)
    # Pale regions darken gently toward mauve; colored regions darken gently toward 0.60x self-hue
    ao_mult = is_pale * (1.0 - ao_fac * 0.42 * (1.0 - cav_skin[None, None, :])) + \
              (1.0 - is_pale) * (1.0 - ao_fac * 0.36)
    # Keep eye sockets smooth & even (no dark AO ring behind eyelids!)
    ao_mult = ao_mult * (1.0 - m_eye) + 1.0 * m_eye
    graded = np.clip(graded * ao_mult, 0.0, 1.0)

    # Sample exact graded Bear Hood chestnut brown & mint so modular flaps/poms match 100.0%!
    hood_rgb = np.median(graded[is_brown_hood], axis=0) if is_brown_hood.any() else np.array([0.43, 0.27, 0.18])
    cream_rgb = np.median(graded[is_cream_pads], axis=0) if is_cream_pads.any() else np.array([0.88, 0.77, 0.69])
    mint_rgb = np.median(graded[is_mint_socks], axis=0) if is_mint_socks.any() else np.array([0.27, 0.71, 0.56])
    skin_rgb = np.array([0.90, 0.88, 0.92])

    palette = {
        "hood_brown_srgb": [round(float(x), 4) for x in hood_rgb],
        "hood_brown_hex": "#{:02x}{:02x}{:02x}".format(*(int(round(x * 255)) for x in hood_rgb)),
        "cream_pad_srgb": [round(float(x), 4) for x in cream_rgb],
        "cream_pad_hex": "#{:02x}{:02x}{:02x}".format(*(int(round(x * 255)) for x in cream_rgb)),
        "mint_srgb": [round(float(x), 4) for x in mint_rgb],
        "mint_hex": "#{:02x}{:02x}{:02x}".format(*(int(round(x * 255)) for x in mint_rgb)),
        "skin_srgb": [round(float(x), 4) for x in skin_rgb],
        "skin_hex": "#{:02x}{:02x}{:02x}".format(*(int(round(x * 255)) for x in skin_rgb)),
    }
    with open(os.path.join(OUT_DIR, "sampled_palette.json"), "w") as f:
        json.dump(palette, f, indent=2)
    print("[v5 Palette]", json.dumps(palette))

    # 5. FIXED FABLE-5.2 GLOSS-HIERARCHY ROUGHNESS & METALLIC MAPS (Specialist #4 Fix 2!)
    tee_m = rasterize_polys(regions["tee_polys"], dilate_px=3, blur_px=2.0) > 0.35
    belt_m = rasterize_polys(regions["belt_polys"], dilate_px=3, blur_px=2.0) > 0.35
    bead_m = rasterize_polys(regions["bead_polys"], dilate_px=3, blur_px=2.0) > 0.35

    micro_var = (rough_orig - np.median(rough_orig)) * 0.30
    rough_new = np.full((H, W), 0.50, dtype=np.float32)  # satin vinyl skin default
    rough_new[is_brown_hood]    = 0.86   # plush matte bear hood
    rough_new[is_cream_pads]    = 0.84   # soft felt ear/muzzle pads
    rough_new[tee_m]            = 0.84   # matte cotton ringer tee AND matte black collar/cuffs! (kills wet-latex bug!)
    rough_new[is_purple_shorts] = 0.78   # matte twill shorts
    rough_new[belt_m & is_very_dark] = 0.46  # satin leather/webbing belt (kills silver tape glare!)
    rough_new[is_mint_socks]    = 0.88   # plush rib-knit mint socks
    rough_new[is_pink_shoes]    = 0.36   # semi-gloss painted vinyl Mary-Jane shoes
    rough_new[bead_m & is_very_dark] = 0.18  # glossy hard plastic bear bead eyes & bear nose!
    rough_new[is_gold_buckle]   = 0.26   # brushed satin brass buckle

    rough_new = np.clip(rough_new + micro_var, 0.08, 0.96)
    # Smooth inside eye sockets
    rough_new = rough_new * (1.0 - m_eye[..., 0]) + 0.56 * m_eye[..., 0]
    rough_pil = Image.fromarray((rough_new * 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(radius=1.5))

    metal_new = np.zeros((H, W), dtype=np.float32)
    metal_new[is_gold_buckle] = 0.85
    metal_pil = Image.fromarray((metal_new * 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(radius=1.5))

    # Save 4K & 2K PBR sets!
    base_4k = Image.fromarray(np.clip(graded * 255.0, 0, 255).astype(np.uint8), "RGB")
    norm_4k = Image.fromarray(np.clip(norm, 0, 255).astype(np.uint8), "RGB")

    base_4k.save(os.path.join(OUT_DIR, "T_Nonon_BaseColor_4K.png"))
    rough_pil.save(os.path.join(OUT_DIR, "T_Nonon_Roughness_4K.png"))
    metal_pil.save(os.path.join(OUT_DIR, "T_Nonon_Metallic_4K.png"))
    norm_4k.save(os.path.join(OUT_DIR, "T_Nonon_Normal_4K.png"))

    for fn, im_s in [
        ("T_Nonon_BaseColor_2K.png", base_4k),
        ("T_Nonon_Roughness_2K.png", rough_pil),
        ("T_Nonon_Metallic_2K.png", metal_pil),
        ("T_Nonon_Normal_2K.png", norm_4k),
    ]:
        im_s.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT_DIR, fn))

    print("[v5 Textures] SAVED calibrated 4K & 2K PBR textures to", OUT_DIR)


if __name__ == "__main__":
    if "--blender" in sys.argv:
        run_blender_extract_and_ao()
    else:
        run_pil_polish()
