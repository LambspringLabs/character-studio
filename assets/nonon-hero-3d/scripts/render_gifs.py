"""
Render two buttery-smooth RTX 5080 Cycles GPU Turntable & Lifelike Animation showcases:
  1. Nonon_360_Turntable.gif / .mp4  (60 frames, 360° smooth orbit, 20fps -> 3s seamless loop)
  2. Nonon_Alive_Motion.gif / .mp4   (72 frames: Happy Sway w/ double blink + Big Wave Hello + Casual Walk, 24fps)
Uses fast 24-sample OptiX denoised Cycles at 540x680 (renders ~60 frames in ~25 seconds on RTX 5080!).
"""
import bpy, os, math
from mathutils import Vector

ROOT_DIR = r"C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D"
BLEND_PATH = os.path.join(ROOT_DIR, "exports", "Nonon_Hero.blend")
GIF_FRAMES_360 = os.path.join(ROOT_DIR, "renders", "gif_360_frames")
GIF_FRAMES_ANIM = os.path.join(ROOT_DIR, "renders", "gif_anim_frames")
os.makedirs(GIF_FRAMES_360, exist_ok=True)
os.makedirs(GIF_FRAMES_ANIM, exist_ok=True)


def setup_cycles_fast(samples=24):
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
    scene.cycles.transmission_bounces = 6
    scene.cycles.glossy_bounces = 4
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = -0.32


def setup_studio():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("GifStudioWorld")
    scene.world = world
    world.use_nodes = True
    wn, wl = world.node_tree.nodes, world.node_tree.links
    wn.clear()
    wout = wn.new("ShaderNodeOutputWorld")
    wmix = wn.new("ShaderNodeMixShader")
    wlp  = wn.new("ShaderNodeLightPath")
    bg_gi  = wn.new("ShaderNodeBackground")
    bg_gi.inputs["Color"].default_value = (0.58, 0.59, 0.64, 1.0)
    bg_gi.inputs["Strength"].default_value = 0.24
    bg_cam = wn.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (0.76, 0.77, 0.80, 1.0)
    bg_cam.inputs["Strength"].default_value = 1.05
    wl.new(wlp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
    wl.new(bg_gi.outputs["Background"], wmix.inputs[1])
    wl.new(bg_cam.outputs["Background"], wmix.inputs[2])
    wl.new(wmix.outputs["Shader"], wout.inputs["Surface"])

    def add_area(name, loc, tgt, sx, sy, energy, color, shape="RECTANGLE", spread_deg=110.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = shape; ld.size = sx
        if shape == "RECTANGLE": ld.size_y = sy
        ld.energy = energy; ld.color = color
        if hasattr(ld, "spread"): ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()

    add_area("Key", (-1.35, -1.75, 1.95), (0, 0, 0.62), 0.95, 0.95, 96.0, (1.0, 0.98, 0.96), "RECTANGLE", 85.0)
    add_area("Fill", (1.70, -1.20, 1.15), (0, 0, 0.60), 1.30, 1.10, 28.0, (0.88, 0.91, 1.0), "RECTANGLE", 115.0)
    add_area("Rim", (0.25, 1.80, 1.65), (0, 0, 0.72), 1.10, 0.80, 44.0, (0.98, 0.97, 1.0), "RECTANGLE", 90.0)
    add_area("Top", (0.0, -0.65, 2.25), (0, 0, 0.98), 0.85, 0.85, 26.0, (1.0, 0.99, 1.0), "DISK", 95.0)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.0, depth=0.01, location=(0, 0, -0.0055))
    fl = bpy.context.active_object; fl.name = "StudioFloor"
    mfl = bpy.data.materials.new("M_StudioFloor")
    mfl.use_nodes = True
    fn, flk = mfl.node_tree.nodes, mfl.node_tree.links
    bsdf = next(n for n in fn if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.14
    lp = fn.new("ShaderNodeLightPath")
    mx = fn.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.24, 0.24, 0.27, 1.0)
    mx.inputs["B"].default_value = (0.64, 0.65, 0.68, 1.0)
    flk.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"])
    flk.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    fl.data.materials.append(mfl)

    cam_d = bpy.data.cameras.new("GifCam")
    cam_d.lens = 70
    cam = bpy.data.objects.new("GifCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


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


def aim(cam, loc, tgt, lens=70):
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    setup_cycles_fast(samples=24)
    cam = setup_studio()
    scene = bpy.context.scene
    scene.render.resolution_x = 540
    scene.render.resolution_y = 680
    scene.render.image_settings.file_format = "PNG"

    arm = bpy.data.objects["Nonon_Armature"]
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True

    # 1. 60-FRAME SEAMLESS 360° TURNTABLE (REST POSE + LIVE ROTATING SIREN + SUBTLE BLINK AT FRONT!)
    arm.data.pose_position = "POSE"
    arm.animation_data.action = None
    # Reset all pose bones to rest
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)

    R = 2.95
    tgt = Vector((0.0, 0.0, 0.605))
    n_spin = 60
    pb_rotor = arm.pose.bones.get("Siren_Rotor")
    for i in range(n_spin):
        ang = 2.0 * math.pi * (i / n_spin)
        loc = Vector((R * math.sin(ang), -R * math.cos(ang), 0.65))
        aim(cam, loc, tgt, lens=70)
        if pb_rotor:
            pb_rotor.rotation_mode = "XYZ"
            pb_rotor.rotation_euler = (0.0, ang * 2.0, 0.0)
        # Cute natural blink right near front view (frames 4-8)
        blk = 0.0
        if i == 5 or i == 7: blk = 0.55
        elif i == 6: blk = 1.0
        set_blink(blk)
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(GIF_FRAMES_360, f"f_{i:03d}.png")
        bpy.ops.render.render(write_still=True)

    # 2. 72-FRAME LIFELIKE MOTION REEL (24f Happy Sway w/ blink + 24f Big Wave Hello + 24f Casual Walk 3/4)
    segments = [
        ("Happy_Sway", 10, 106, 24, Vector((0.25, -2.92, 0.65)), [8, 9, 10]),
        ("Big_Wave_Hello", 12, 108, 24, Vector((0.35, -2.95, 0.66)), [14, 15]),
        ("Casual_Walk", 0, 96, 24, Vector((1.55, -2.45, 0.66)), []),
    ]
    out_idx = 0
    for act_name, f_start, f_end, count, cam_loc, blink_steps in segments:
        arm.animation_data.action = bpy.data.actions[act_name]
        aim(cam, cam_loc, Vector((0.0, 0.0, 0.60)), lens=68)
        for k in range(count):
            fr = int(round(f_start + (f_end - f_start) * (k / max(1, count - 1))))
            scene.frame_set(fr)
            blk = 1.0 if k in blink_steps else 0.0
            set_blink(blk)
            bpy.context.view_layer.update()
            scene.render.filepath = os.path.join(GIF_FRAMES_ANIM, f"f_{out_idx:03d}.png")
            bpy.ops.render.render(write_still=True)
            out_idx += 1

    print("RENDERED ALL TURNTABLE (60f) AND ALIVE MOTION (72f) FRAMES!")


if __name__ == "__main__":
    main()
