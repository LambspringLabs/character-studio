"""
Studio RTX 5080 Cycles GPU Inspection Suite for Nonon_Hero.blend:
  1. 8-angle 360° Turnaround tiles -> renders/sheet_360_8view.png
  2. Client Macro EYES & BLINK Inspection tiles -> renders/sheet_eyes_client_qa.png
  3. Macro PROPS & CRAFT Inspection tiles -> renders/sheet_props_macro_qa.png
  4. Developer TECHNICAL & ANIMATION POSE Sheet -> renders/sheet_dev_tech_qa.png
"""
import bpy, os, math, json
from mathutils import Vector

ROOT_DIR = r"C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D"
BLEND_PATH = os.path.join(ROOT_DIR, "exports", "Nonon_Hero.blend")
REND_DIR = os.path.join(ROOT_DIR, "renders", "final")
os.makedirs(REND_DIR, exist_ok=True)


def setup_cycles(samples=48):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dt]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == dt)
                scene.cycles.device = "GPU"
                break
        except Exception:
            continue
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.glossy_bounces = 6
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = -0.32


def setup_studio():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("HeroStudioWorld")
    scene.world = world
    world.use_nodes = True
    wn, wl = world.node_tree.nodes, world.node_tree.links
    wn.clear()
    wout = wn.new("ShaderNodeOutputWorld")
    wmix = wn.new("ShaderNodeMixShader")
    wlp  = wn.new("ShaderNodeLightPath")
    bg_gi  = wn.new("ShaderNodeBackground")
    bg_gi.inputs["Color"].default_value = (0.58, 0.59, 0.64, 1.0)
    bg_gi.inputs["Strength"].default_value = 0.24   # Low ambient GI -> rich saturated colors & mauve chin shadows!
    bg_cam = wn.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (0.76, 0.77, 0.80, 1.0)
    bg_cam.inputs["Strength"].default_value = 1.05  # Bright clean gallery studio backdrop to camera!
    wl.new(wlp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
    wl.new(bg_gi.outputs["Background"], wmix.inputs[1])
    wl.new(bg_cam.outputs["Background"], wmix.inputs[2])
    wl.new(wmix.outputs["Shader"], wout.inputs["Surface"])

    # Sculpted Designer-Toy Gallery Studio Rig (~3.2:1 key/fill, clean DISK siren jewel, Is-Camera-Ray floor GI!)
    def add_area(name, loc, tgt, sx, sy, energy, color, shape="RECTANGLE", spread_deg=110.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = shape
        ld.size = sx
        if shape == "RECTANGLE":
            ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()

    add_area("Studio_Key",       (-1.35, -1.75, 1.95), (0, 0, 0.62), 0.95, 0.95, 96.0, (1.00, 0.98, 0.96), "RECTANGLE", 85.0)
    add_area("Studio_Fill",      ( 1.70, -1.20, 1.15), (0, 0, 0.60), 1.30, 1.10, 28.0, (0.88, 0.91, 1.00), "RECTANGLE", 115.0)
    add_area("Studio_Rim",       ( 0.25,  1.80, 1.65), (0, 0, 0.72), 1.10, 0.80, 44.0, (0.98, 0.97, 1.00), "RECTANGLE", 90.0)
    add_area("Studio_TopBounce", ( 0.00, -0.65, 2.25), (0, 0, 0.98), 0.85, 0.85, 26.0, (1.00, 0.99, 1.00), "DISK", 95.0)

    # StudioFloor: Is-Camera-Ray GI trick -> clean bright grey to camera, low upward GI bounce so shadows stay rich!
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.0, depth=0.01, location=(0, 0, -0.0055))
    fl = bpy.context.active_object; fl.name = "StudioFloor"
    mfl = bpy.data.materials.new("M_StudioFloor")
    mfl.use_nodes = True
    fn, flk = mfl.node_tree.nodes, mfl.node_tree.links
    bsdf = next(n for n in fn if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    lp = fn.new("ShaderNodeLightPath")
    mx = fn.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.24, 0.24, 0.27, 1.0)  # GI bounce (low!)
    mx.inputs["B"].default_value = (0.64, 0.65, 0.68, 1.0)  # Camera appearance (clean neutral studio!)
    flk.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"])
    flk.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    fl.data.materials.append(mfl)

    cam_d = bpy.data.cameras.new("StudioCam")
    cam_d.lens = 72
    cam = bpy.data.objects.new("StudioCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, loc, tgt, lens=72):
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()


def set_blink(val):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.shape_keys:
            sk = o.data.shape_keys
            if sk.animation_data:
                sk.animation_data.action = None
                for tr in sk.animation_data.nla_tracks:
                    tr.mute = True
            for kb in sk.key_blocks:
                if kb.name.startswith("Blink_"):
                    kb.value = val


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    setup_cycles(samples=48)
    cam = setup_studio()
    scene = bpy.context.scene
    scene.render.image_settings.file_format = "PNG"

    arm = bpy.data.objects["Nonon_Armature"]
    arm.data.pose_position = "REST"
    set_blink(0.0)
    bpy.context.view_layer.update()

    manifests = {}

    # ---------------------------------------------------------------
    # 1. 8-ANGLE 360° TURNAROUND SHEET (4x2 grid)
    # ---------------------------------------------------------------
    scene.render.resolution_x = 680
    scene.render.resolution_y = 900
    R = 2.95
    tgt = Vector((0.0, 0.0, 0.605))
    angles_8 = [
        ("000° FRONT", 0),
        ("045° FRONT-LEFT (LIGHTER)", 45),
        ("090° LEFT PROFILE (LIGHTER)", 90),
        ("135° BACK-LEFT", 135),
        ("180° BACK", 180),
        ("225° BACK-RIGHT", 225),
        ("270° RIGHT PROFILE", 270),
        ("315° FRONT-RIGHT", 315),
    ]
    tiles_360 = []
    for idx, (label, deg) in enumerate(angles_8):
        rad = math.radians(deg)
        loc = Vector((R * math.sin(rad), -R * math.cos(rad), 0.65))
        aim(cam, loc, tgt, lens=70)
        p = os.path.join(REND_DIR, f"360_{idx:02d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles_360.append((label, p))
    manifests["360"] = {"out": os.path.join(REND_DIR, "sheet_360_8view.png"), "cols": 4, "rows": 2, "w": 680, "h": 900, "tiles": tiles_360}

    # ---------------------------------------------------------------
    # 2. CLIENT MACRO EYES & BLINK QA SHEET (3x2 grid — Track A3 Face Z=0.675!)
    # ---------------------------------------------------------------
    scene.render.resolution_x = 760
    scene.render.resolution_y = 640
    face_tgt = Vector((0.0, -0.11, 0.678))
    eye_shots = [
        ("EYES: FRONT MACRO", (0.0, -0.78, 0.678), face_tgt, 0.0, "REST", 0),
        ("EYES: FRONT-RIGHT 3/4", (-0.34, -0.70, 0.688), face_tgt, 0.0, "REST", 0),
        ("EYES: FRONT-LEFT 3/4", (0.34, -0.70, 0.688), face_tgt, 0.0, "REST", 0),
        ("EYES: SIDE PROFILE FLUSH CHECK", (-0.72, -0.22, 0.672), Vector((-0.04, -0.12, 0.672)), 0.0, "REST", 0),
        ("EYES: HALF-BLINK (0.55)", (0.0, -0.78, 0.678), face_tgt, 0.55, "REST", 0),
        ("EYES: FULL BLINK (1.0)", (0.0, -0.78, 0.678), face_tgt, 1.0, "REST", 0),
    ]
    tiles_eyes = []
    for idx, (label, loc, t, blk, mode, fr) in enumerate(eye_shots):
        arm.data.pose_position = mode
        set_blink(blk)
        bpy.context.view_layer.update()
        aim(cam, loc, t, lens=90)
        p = os.path.join(REND_DIR, f"eyes_{idx:02d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles_eyes.append((label, p))
    set_blink(0.0)
    manifests["eyes"] = {"out": os.path.join(REND_DIR, "sheet_eyes_client_qa.png"), "cols": 3, "rows": 2, "w": 760, "h": 640, "tiles": tiles_eyes}

    # ---------------------------------------------------------------
    # 3. MACRO PROPS & CRAFT DETAIL SHEET (3x2 grid — Updated v5 Landmarks!)
    # ---------------------------------------------------------------
    prop_shots = [
        ("BIC LIGHTER + TORN TEAL TAPE (FRONT-3/4)", (0.56, -0.48, 0.85), Vector((0.23, -0.05, 0.835)), 95),
        ("BIC WINDSCREEN, VENTS & KNURLED WHEEL", (0.48, -0.35, 0.99), Vector((0.25, -0.05, 0.915)), 110),
        ("LIGHTER + TAPE (LEFT SIDE & BACK WRAP)", (0.68, 0.18, 0.84), Vector((0.21, 0.00, 0.830)), 95),
        ("RED SIREN BEACON (DUAL-SHELL + BOWTIE)", (0.26, -0.50, 1.18), Vector((0.0, 0.0, 1.118)), 95),
        ("HANDCRAFTED 4-DIGIT HANDS + ARMS + FLAPS", (0.36, -0.82, 0.48), Vector((0.08, -0.01, 0.44)), 78),
        ("3D BRASS BUCKLE, SHORTS & INNER-POM SHOES", (0.20, -1.02, 0.28), Vector((0.0, -0.04, 0.22)), 75),
    ]
    tiles_props = []
    for idx, (label, loc, t, lens) in enumerate(prop_shots):
        aim(cam, loc, t, lens=lens)
        p = os.path.join(REND_DIR, f"props_{idx:02d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles_props.append((label, p))
    manifests["props"] = {"out": os.path.join(REND_DIR, "sheet_props_macro_qa.png"), "cols": 3, "rows": 2, "w": 760, "h": 640, "tiles": tiles_props}

    # ---------------------------------------------------------------
    # 4. ANIMATION POSES CHECK SHEET (Idle, Walk mid-stride, Wave apex, Happy Sway)
    # ---------------------------------------------------------------
    scene.render.resolution_x = 640
    scene.render.resolution_y = 840
    arm.data.pose_position = "POSE"
    # Mute all NLA tracks so active action drives cleanly
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    pose_shots = [
        ("ANIM: HAPPY SWAY (f28 w/ BLINK)", "Happy_Sway", 28, (0.35, -2.90, 0.66), 1.0),
        ("ANIM: HAPPY SWAY (f120 OPEN)", "Happy_Sway", 120, (-0.45, -2.90, 0.66), 0.0),
        ("ANIM: CASUAL WALK (f18 STRIDE)", "Casual_Walk", 18, (1.65, -2.35, 0.66), 0.0),
        ("ANIM: BIG WAVE HELLO (f52 APEX)", "Big_Wave_Hello", 52, (0.40, -2.95, 0.68), 0.0),
    ]
    tiles_poses = []
    for idx, (label, act_name, fr, loc, blk) in enumerate(pose_shots):
        if act_name in bpy.data.actions:
            arm.animation_data.action = bpy.data.actions[act_name]
            scene.frame_set(fr)
            set_blink(blk)
            bpy.context.view_layer.update()
        aim(cam, loc, Vector((0.0, 0.0, 0.60)), lens=68)
        p = os.path.join(REND_DIR, f"pose_{idx:02d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles_poses.append((label, p))
    manifests["poses"] = {"out": os.path.join(REND_DIR, "sheet_poses_qa.png"), "cols": 4, "rows": 1, "w": 640, "h": 840, "tiles": tiles_poses}

    # ---------------------------------------------------------------
    # 5. DEVELOPER TECHNICAL SHEET (Wireframe + Clay Sculpt + Gloss/Roughness + Skeleton Rig!)
    # ---------------------------------------------------------------
    arm.data.pose_position = "REST"
    set_blink(0.0)
    bpy.context.view_layer.update()
    tech_tiles = []
    # (a) Clay / Matcap Sculpt Check (override all non-floor meshes to neutral matte warm clay!)
    orig_mats = {}
    clay_mat = bpy.data.materials.new("M_QA_Clay")
    clay_mat.use_nodes = True
    bsdf_c = next(n for n in clay_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_c.inputs["Base Color"].default_value = (0.45, 0.43, 0.41, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.55

    hero_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "StudioFloor"]
    for o in hero_meshes:
        orig_mats[o] = list(o.data.materials)
        o.data.materials.clear()
        o.data.materials.append(clay_mat)
    aim(cam, (-1.15, -2.65, 0.68), Vector((0.0, 0.0, 0.60)), lens=70)
    p_clay = os.path.join(REND_DIR, "tech_00_clay.png")
    scene.render.filepath = p_clay
    bpy.ops.render.render(write_still=True)
    tech_tiles.append(("DEV QA: CLAY SCULPT & SILHOUETTE", p_clay))

    # (b) Wireframe Topology Overlay (Wireframe shader over clay!)
    wf_mat = bpy.data.materials.new("M_QA_Wireframe")
    wf_mat.use_nodes = True
    wn, wl = wf_mat.node_tree.nodes, wf_mat.node_tree.links
    wn.clear()
    wout = wn.new("ShaderNodeOutputMaterial")
    wmix = wn.new("ShaderNodeMixShader")
    wclay = wn.new("ShaderNodeBsdfPrincipled")
    wclay.inputs["Base Color"].default_value = (0.58, 0.59, 0.62, 1.0)
    wclay.inputs["Roughness"].default_value = 0.65
    wline = wn.new("ShaderNodeBsdfPrincipled")
    wline.inputs["Base Color"].default_value = (0.04, 0.08, 0.16, 1.0)
    wline.inputs["Roughness"].default_value = 0.9
    wwire = wn.new("ShaderNodeWireframe")
    wwire.use_pixel_size = True
    wwire.inputs["Size"].default_value = 0.85
    wl.new(wwire.outputs["Fac"], wmix.inputs["Fac"])
    wl.new(wclay.outputs["BSDF"], wmix.inputs[1])
    wl.new(wline.outputs["BSDF"], wmix.inputs[2])
    wl.new(wmix.outputs["Shader"], wout.inputs["Surface"])
    for o in hero_meshes:
        o.data.materials.clear()
        o.data.materials.append(wf_mat)
    p_wire = os.path.join(REND_DIR, "tech_01_wireframe.png")
    scene.render.filepath = p_wire
    bpy.ops.render.render(write_still=True)
    tech_tiles.append(("DEV QA: TOPOLOGY & WIREFRAME", p_wire))

    # (c) Close-up Wireframe of Head, Eyes, Bic Lighter & Siren!
    aim(cam, (0.48, -1.15, 0.92), Vector((0.08, -0.02, 0.88)), lens=75)
    p_wire_cu = os.path.join(REND_DIR, "tech_02_wireframe_macro.png")
    scene.render.filepath = p_wire_cu
    bpy.ops.render.render(write_still=True)
    tech_tiles.append(("DEV QA: HEAD, EYES & PROPS TOPOLOGY", p_wire_cu))

    # (d) Skeleton & Modular Sockets Visualization (render crisp bone capsules inside translucent shell!)
    glass_shell = bpy.data.materials.new("M_QA_XRay")
    glass_shell.use_nodes = True
    gn, gl = glass_shell.node_tree.nodes, glass_shell.node_tree.links
    gn.clear()
    gout = gn.new("ShaderNodeOutputMaterial")
    gmix = gn.new("ShaderNodeMixShader")
    gmix.inputs["Fac"].default_value = 0.80
    gdiff = gn.new("ShaderNodeBsdfDiffuse")
    gdiff.inputs["Color"].default_value = (0.55, 0.65, 0.85, 1.0)
    gtrans = gn.new("ShaderNodeBsdfTransparent")
    gl.new(gdiff.outputs["BSDF"], gmix.inputs[1])
    gl.new(gtrans.outputs["BSDF"], gmix.inputs[2])
    gl.new(gmix.outputs["Shader"], gout.inputs["Surface"])
    for o in hero_meshes:
        o.data.materials.clear()
        o.data.materials.append(glass_shell)

    # Create clean bone visualization geometry (octahedral bones + glowing socket markers!)
    bone_mat_main = bpy.data.materials.new("M_Bone_Main")
    bone_mat_main.use_nodes = True
    bm_bsdf = next(n for n in bone_mat_main.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bm_bsdf.inputs["Base Color"].default_value = (0.08, 0.65, 0.95, 1.0)
    bm_bsdf.inputs["Emission Color"].default_value = (0.08, 0.65, 0.95, 1.0)
    bm_bsdf.inputs["Emission Strength"].default_value = 1.6

    bone_mat_sock = bpy.data.materials.new("M_Bone_Socket")
    bone_mat_sock.use_nodes = True
    bs_bsdf = next(n for n in bone_mat_sock.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs_bsdf.inputs["Base Color"].default_value = (1.0, 0.35, 0.08, 1.0)
    bs_bsdf.inputs["Emission Color"].default_value = (1.0, 0.35, 0.08, 1.0)
    bs_bsdf.inputs["Emission Strength"].default_value = 2.4

    for b in arm.data.bones:
        h_pt = arm.matrix_world @ b.head_local
        t_pt = arm.matrix_world @ b.tail_local
        vec = t_pt - h_pt
        blen = max(0.015, vec.length)
        mid = (h_pt + t_pt) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.0065, depth=blen, location=mid)
        bo = bpy.context.active_object
        bo.rotation_euler = vec.normalized().to_track_quat("Z", "Y").to_euler()
        is_special = b.name.startswith(("Socket_", "Siren_", "HoodFlap_", "Eye_", "Ear_"))
        bo.data.materials.append(bone_mat_sock if is_special else bone_mat_main)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.011, location=h_pt)
        jo = bpy.context.active_object
        jo.data.materials.append(bone_mat_sock if is_special else bone_mat_main)

    aim(cam, (0.35, -2.90, 0.65), Vector((0.0, 0.0, 0.60)), lens=70)
    p_rig = os.path.join(REND_DIR, "tech_03_skeleton.png")
    scene.render.filepath = p_rig
    bpy.ops.render.render(write_still=True)
    tech_tiles.append(("DEV QA: 51-BONE RIG + 16 FINGERS & SOCKETS", p_rig))
    manifests["tech"] = {"out": os.path.join(REND_DIR, "sheet_dev_tech_qa.png"), "cols": 4, "rows": 1, "w": 640, "h": 840, "tiles": tech_tiles}

    with open(os.path.join(REND_DIR, "manifests.json"), "w") as f:
        json.dump(manifests, f, indent=2)
    print("ALL PASS-1 RENDERS COMPLETE!")


if __name__ == "__main__":
    main()
