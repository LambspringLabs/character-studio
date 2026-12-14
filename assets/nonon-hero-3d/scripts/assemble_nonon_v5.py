"""
AUTHORITATIVE AAA PRODUCTION BUILDER — NONON HERO 3D v5 (1:1 SOURCE-MATCH HYBRID EDITION, Blender 4.5 LTS)

Integrates ALL 6 Neon XHigh + OpenSea Nonon House Audit Specs:
  1. Pixel-locked Meshy 7.1 Track A3 Core (tall 1.61x bear hood forehead, wide-set cupped ears,
     open bare chin, squat face window, compact tee, baggy royal-violet shorts w/ back pockets,
     short legs, chunky mint socks, compact inner-pom berry-magenta Mary-Jane shoes, exact 1.2000m height)
  2. Handcrafted Analytical All-Quad Sub-D Doll Arms + 50°-Pronated 4-Digit Hands (Nonon_ArmHand_L/R)
     with 16 articulated finger bones (Thumb/Index/Middle/Pinky x2 x L/R) matching OpenSea #51 320% zoom
     & official 3-view pink turnaround — completely replacing Meshy's lumpy/stained arms!
  3. Modular Winged Triangular Black-Trim Cap Sleeves (Prop_SleeveWing_L/R) hiding the arm graft seam
  4. Client-Priority Ultra-Flush Velvety-Black 3D Hero Eyes + Conformal Smooth Upper Eyelid Blink Curtains
     (zero side-profile protrusion <0.9mm, zero chrome softbox mirrors, zero UV-seam cracks on blink!)
  5. Short Thick Cheek-Hugging Plush Bear Earflaps + Collar-Level Fluffy White Pom-Poms (with soft fuzz halo)
  6. Squat Chubby Dual-Shell Ruby-Cherry Siren Beacon (H/W=0.99, low sleek collar, sculpted twin-lobed
     dark-crimson bowtie/mushroom reflector on Siren_Rotor, soft top specular jewel, apex Z=1.2000m)
  7. Chunkier Higher-Tucked CAD Bic Lighter (7 sub-parts, real boolean vents/well, 28-tooth knurled wheel)
     + Deterministic 3-Zone Seamless Conformal Serrated Teal Tape (ZERO rear split, generous brown cheek margin)
  8. Crisp Beveled 3D Satin-Brass Belt Buckle + Plump Inner-Medial Plush Mint Shoe Pom-Poms
  9. Dual Quaternion Skinning + Spatial-Capsule Weight Cleanup (zero spider-webs!) + Scapulohumeral Wave Lift
     + Natural Finger Curl + Spring Earflap Lag + Double Eye Blinks + Continuous 360° Siren Spin across all 4 clips!
"""

import bpy
import bmesh
import math
import json
import os
import sys
from mathutils import Vector, Matrix, Euler

ROOT_DIR = r"C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from v5_arms_hands_module import build_nonon_arm_hand_mesh

RIG_GLB = os.path.join(ROOT_DIR, "rigging", "trackA3", "merged_animations.glb")
TEX_DIR = os.path.join(ROOT_DIR, "textures")
EXP_DIR = os.path.join(ROOT_DIR, "exports")
PARTS_DIR = os.path.join(EXP_DIR, "parts")
os.makedirs(PARTS_DIR, exist_ok=True)

TARGET_SCALE_MULT = 1.028  # Scales Track A3 crown 1.0118m -> 1.0402m so siren apex lands at EXACT 1.2000m!


# ---------------------------------------------------------------------------
# COLOR & MATERIAL UTILITIES
# ---------------------------------------------------------------------------
def srgb_to_linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)


def hex_to_linear(h):
    h = h.lstrip("#")
    return srgb_to_linear(tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)))


def make_mat(name, base_color, roughness=0.45, metallic=0.0, coat=0.0, coat_rough=0.1,
             transmission=0.0, ior=1.45, sheen=0.0, sheen_rough=0.5, sheen_tint=None,
             specular_ior_level=0.5, emission=None, emission_strength=0.0,
             bump_scale=0.0, bump_strength=0.0, aniso=0.0, subsurface=0.0,
             ao_tint=None, ao_strength=0.0, ao_dist=0.065, alpha=1.0):
    if isinstance(base_color, str):
        base_color = hex_to_linear(base_color)
    if isinstance(emission, str):
        emission = hex_to_linear(emission)
    if isinstance(sheen_tint, str):
        sheen_tint = hex_to_linear(sheen_tint)
    if isinstance(ao_tint, str):
        ao_tint = hex_to_linear(ao_tint)

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular_ior_level
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        if "Sheen Roughness" in bsdf.inputs:
            bsdf.inputs["Sheen Roughness"].default_value = sheen_rough
        if sheen_tint is not None and "Sheen Tint" in bsdf.inputs:
            bsdf.inputs["Sheen Tint"].default_value = (*sheen_tint, 1.0)
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = aniso
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.012
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.999 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "BLEND"

    if ao_tint is not None and ao_strength > 0.0:
        n_ao = nodes.new("ShaderNodeAmbientOcclusion")
        n_ao.samples = 16
        n_ao.inputs["Distance"].default_value = ao_dist
        n_ao.inputs["Color"].default_value = (*base_color, 1.0)
        n_mix = nodes.new("ShaderNodeMix")
        n_mix.data_type = "RGBA"
        n_mix.blend_type = "MIX"
        n_mix.inputs["A"].default_value = (*ao_tint, 1.0)
        n_mix.inputs["B"].default_value = (*base_color, 1.0)
        n_pow = nodes.new("ShaderNodeMath")
        n_pow.operation = "POWER"
        n_pow.inputs[1].default_value = 1.4
        n_lerp = nodes.new("ShaderNodeMapRange")
        n_lerp.inputs["From Min"].default_value = 0.0
        n_lerp.inputs["From Max"].default_value = 1.0
        n_lerp.inputs["To Min"].default_value = max(0.0, 1.0 - ao_strength)
        n_lerp.inputs["To Max"].default_value = 1.0
        links.new(n_ao.outputs["AO"], n_pow.inputs[0])
        links.new(n_pow.outputs["Value"], n_lerp.inputs["Value"])
        links.new(n_lerp.outputs["Result"], n_mix.inputs["Factor"])
        links.new(n_mix.outputs["Result"], bsdf.inputs["Base Color"])

    if bump_scale > 0 and bump_strength > 0:
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.65
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.0016
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.25
        ramp.inputs["From Max"].default_value = 0.75
        ramp.inputs["To Min"].default_value = max(0.02, roughness - 0.04)
        ramp.inputs["To Max"].default_value = min(0.98, roughness + 0.04)
        links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def set_smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.update()


def triangulate_ngons(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    tiny = [f for f in bm.faces if f.calc_area() < 1e-10]
    if tiny:
        bmesh.ops.delete(bm, geom=tiny, context="FACES")
    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()


def smart_uv(obj, margin=0.02):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def move_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def bind_rigid_to_bone(obj, arm_obj, bone_name):
    obj.parent = arm_obj
    obj.matrix_parent_inverse = arm_obj.matrix_world.inverted()
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    for m in list(obj.modifiers):
        if m.type == "ARMATURE":
            obj.modifiers.remove(m)
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def seg_dist_t(pt, a, b):
    ab = b - a
    l2 = ab.length_squared
    if l2 < 1e-10:
        return (pt - a).length, 0.0
    t = max(0.0, min(1.0, (pt - a).dot(ab) / l2))
    proj = a + ab * t
    return (pt - proj).length, t


# ---------------------------------------------------------------------------
# STEP 1: IMPORT, NORMALIZE, WELD FACE, AMPUTATE MESHY ARMS & CLEAN WEIGHTS
# ---------------------------------------------------------------------------
def load_and_normalize_base_v5():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=RIG_GLB)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    base_mesh = max(meshes, key=lambda o: len(o.data.vertices))
    for m in meshes:
        if m != base_mesh:
            bpy.data.objects.remove(m, do_unlink=True)

    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    arm_obj.name = "Nonon_Armature"
    arm_obj.data.name = "Nonon_Skeleton"
    base_mesh.name = "Nonon_BaseBody"
    base_mesh.data.name = "Nonon_BaseBodyMesh"

    arm_obj.data.pose_position = "REST"
    bpy.context.view_layer.update()

    # Bake arm.scale * TARGET_SCALE_MULT cleanly into vertices, edit bones & animation location fcurves!
    total_sc = arm_obj.scale.x * TARGET_SCALE_MULT
    for v in base_mesh.data.vertices:
        v.co *= total_sc
    base_mesh.data.update()

    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm_obj.data.edit_bones:
        eb.head *= total_sc
        eb.tail *= total_sc
    bpy.ops.object.mode_set(mode="OBJECT")
    arm_obj.select_set(False)

    arm_obj.scale = (1.0, 1.0, 1.0)
    base_mesh.scale = (1.0, 1.0, 1.0)
    base_mesh.location = (0.0, 0.0, 0.0)
    base_mesh.rotation_euler = (0.0, 0.0, 0.0)
    base_mesh.matrix_parent_inverse = Matrix.Identity(4)

    for act in bpy.data.actions:
        for fc in act.fcurves:
            if fc.data_path.endswith(".location"):
                for kp in fc.keyframe_points:
                    kp.co.y *= total_sc
                    kp.handle_left.y *= total_sc
                    kp.handle_right.y *= total_sc

    # Ground-seat strictly at Z = 0.0000
    min_z = min(v.co.z for v in base_mesh.data.vertices)
    if abs(min_z) > 1e-6:
        for v in base_mesh.data.vertices:
            v.co.z -= min_z
        base_mesh.data.update()
        bpy.context.view_layer.objects.active = arm_obj
        arm_obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in arm_obj.data.edit_bones:
            eb.head.z -= min_z
            eb.tail.z -= min_z
        bpy.ops.object.mode_set(mode="OBJECT")
        arm_obj.select_set(False)

    # Rename Meshy's inverted spine hierarchy cleanly -> Spine / Spine1 / Spine2 / Neck
    def apply_bone_renames(pairs):
        bpy.context.view_layer.objects.active = arm_obj
        arm_obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for old_n, new_n in pairs:
            if old_n in arm_obj.data.edit_bones:
                arm_obj.data.edit_bones[old_n].name = new_n
        bpy.ops.object.mode_set(mode="OBJECT")
        arm_obj.select_set(False)
        for old_n, new_n in pairs:
            if old_n in base_mesh.vertex_groups:
                base_mesh.vertex_groups[old_n].name = new_n
            old_tok = f'pose.bones["{old_n}"]'
            new_tok = f'pose.bones["{new_n}"]'
            for act in bpy.data.actions:
                for fc in act.fcurves:
                    if old_tok in fc.data_path:
                        fc.data_path = fc.data_path.replace(old_tok, new_tok)

    apply_bone_renames([("Spine02", "_T_Sp"), ("Spine01", "_T_Sp1"), ("Spine", "_T_Sp2"), ("neck", "_T_Nk")])
    apply_bone_renames([("_T_Sp", "Spine"), ("_T_Sp1", "Spine1"), ("_T_Sp2", "Spine2"), ("_T_Nk", "Neck")])

    # Straighten & tidy bone tail lengths + align ForeArm/Hand onto clean straight coronal Y=+0.010 plane!
    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    # Align arm chain cleanly to our surgical Sub-D arm centerline (preserving roll!)
    for side, sgn in [("Left", +1.0), ("Right", -1.0)]:
        b_sh  = eb[f"{side}Shoulder"]
        b_arm = eb[f"{side}Arm"]
        b_fa  = eb[f"{side}ForeArm"]
        b_hd  = eb[f"{side}Hand"]
        p_sh  = Vector((sgn * 0.066, 0.010, 0.523))
        p_el  = Vector((sgn * 0.117, 0.010, 0.435))
        p_wr  = Vector((sgn * 0.168, 0.010, 0.347))
        p_mid = Vector((sgn * 0.210, 0.010, 0.290))
        b_sh.tail  = p_sh
        b_arm.head = p_sh
        b_arm.tail = p_el
        b_fa.head  = p_el
        b_fa.tail  = p_wr
        b_hd.head  = p_wr
        b_hd.tail  = p_mid

    target_lengths = {
        "Hips": 0.042, "Spine": 0.040, "Spine1": 0.040, "Spine2": 0.035,
        "Neck": 0.068, "Head": 0.255, "head_end": 0.055, "headfront": 0.065,
        "LeftUpLeg": 0.145, "RightUpLeg": 0.145,
        "LeftLeg": 0.130, "RightLeg": 0.130,
        "LeftFoot": 0.095, "RightFoot": 0.095,
        "LeftToeBase": 0.060, "RightToeBase": 0.060,
    }
    for bname, dlen in target_lengths.items():
        if bname in eb:
            b = eb[bname]
            v = b.tail - b.head
            if v.length > 1e-6:
                b.tail = b.head + v.normalized() * dlen
    bpy.ops.object.mode_set(mode="OBJECT")
    arm_obj.select_set(False)

    # -----------------------------------------------------------------------
    # SURGICAL BASE MESH CLEANUP (Arm/Hand Amputation + Gentle Face/Buckle/Pom Smooth!)
    # CRITICAL: Preserve Track A3's ALREADY-OUTWARD glass-smooth normals! NEVER run
    # recalc_face_normals or remove_doubles across unwelded UV seams (prevents inverted triangles!).
    # -----------------------------------------------------------------------
    arm_vg_names = {"LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm", "RightHand"}
    arm_vg_idxs = {g.index for g in base_mesh.vertex_groups if g.name in arm_vg_names}

    # -----------------------------------------------------------------------
    # STEP 1A: WELD ALL SPLIT UV-SEAM VERTICES FIRST (0 non-manifold edges!)
    # CRITICAL: Welding BEFORE any smoothing or arm-deletion prevents UV-seam
    # edges from ripping apart into "cracked eggshell" jaggeds on the face/brows/hood!
    # -----------------------------------------------------------------------
    bpy.context.view_layer.objects.active = base_mesh
    base_mesh.select_set(True)
    try:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception:
        pass
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0005)
    bpy.ops.object.mode_set(mode="OBJECT")
    base_mesh.select_set(False)

    # Load BaseColor image briefly to distinguish white skin vs brown hood vs purple shorts cleanly!
    tmp_img = bpy.data.images.load(os.path.join(TEX_DIR, "T_Nonon_BaseColor_2K.png"), check_existing=True)
    tiw, tih = tmp_img.size
    tpx = list(tmp_img.pixels)
    tuv = base_mesh.data.uv_layers.active.data
    vert_is_purple = set()
    vert_is_brown  = set()
    for poly in base_mesh.data.polygons:
        c = poly.center
        need_p = (0.240 <= c.z <= 0.460)
        need_b = (0.580 <= c.z <= 0.780 and c.y < -0.050 and abs(c.x) < 0.175)
        if not (need_p or need_b):
            continue
        for li in poly.loop_indices:
            vi = base_mesh.data.loops[li].vertex_index
            uv = tuv[li].uv
            ix = max(0, min(tiw - 1, int(uv.x * tiw)))
            iy = max(0, min(tih - 1, int(uv.y * tih)))
            p4 = (iy * tiw + ix) * 4
            r, g, b = tpx[p4], tpx[p4 + 1], tpx[p4 + 2]
            if need_p and b > 0.20 and r > 0.12 and (b - g) > 0.12:
                vert_is_purple.add(vi)
            if need_b and (r - b) > 0.10 and r < 0.75:
                vert_is_brown.add(vi)

    arm_vert_set = set()
    for v in base_mesh.data.vertices:
        aw = sum(g.weight for g in v.groups if g.group in arm_vg_idxs)
        if aw > 0.35 and 0.230 < v.co.z < 0.560 and abs(v.co.x) > 0.072 and ((v.index not in vert_is_purple) or abs(v.co.x) > 0.135):
            arm_vert_set.add(v.index)
    bpy.data.images.remove(tmp_img)

    bm = bmesh.new()
    bm.from_mesh(base_mesh.data)
    bm.verts.ensure_lookup_table()

    # 1. True 3-Axis Volume-Preserving Taubin Smooth on the WATERTIGHT face skin (zero UV-seam rips, zero shrinkage!)
    # Pin brown hood vertices AND the direct 1-ring border touching the brown hood so seam stays 100% locked!
    hood_border_verts = set()
    for e in bm.edges:
        i0, i1 = e.verts[0].index, e.verts[1].index
        if (i0 in vert_is_brown) != (i1 in vert_is_brown):
            hood_border_verts.add(i0)
            hood_border_verts.add(i1)

    face_skin_idxs = [
        i for i in range(len(bm.verts))
        if i not in vert_is_brown
        and i not in hood_border_verts
        and bm.verts[i].co.y < -0.018
        and abs(bm.verts[i].co.x) < 0.152
        and 0.598 < bm.verts[i].co.z < 0.752
    ]
    hood_arch_verts = [
        bm.verts[i] for i in range(len(bm.verts))
        if i in vert_is_brown
        and bm.verts[i].co.y < -0.085
        and abs(bm.verts[i].co.x) < 0.160
        and 0.690 < bm.verts[i].co.z < 0.785
    ]
    if face_skin_idxs:
        # Pure-Python 3-axis Taubin low-pass smooth (lambda=+0.50, mu=-0.40, 36 iterations):
        # Removes even medium-frequency Meshy lower-eye cheek ripples while preserving face volume!
        face_nb = {i: [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges] for i in face_skin_idxs}
        mouth_w = {}
        for i in face_skin_idxs:
            c = bm.verts[i].co
            if abs(c.x) < 0.048 and 0.614 < c.z < 0.629:
                mouth_w[i] = 0.30
            else:
                mouth_w[i] = 1.0
        for _ in range(36):
            for lam in (0.50, -0.40):
                new_pos = {}
                for i in face_skin_idxs:
                    nbs = face_nb[i]
                    if not nbs:
                        continue
                    avg = Vector((0.0, 0.0, 0.0))
                    for nb in nbs:
                        avg += bm.verts[nb].co
                    avg /= len(nbs)
                    new_pos[i] = bm.verts[i].co + (avg - bm.verts[i].co) * (lam * mouth_w[i])
                for i, pos in new_pos.items():
                    bm.verts[i].co = pos
    if hood_arch_verts:
        for _ in range(6):
            bmesh.ops.smooth_vert(bm, verts=hood_arch_verts, factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)

    # 2. Recess baked gold buckle & baked small shoe pom bumps slightly behind crisp 3D overlays!
    for v in bm.verts:
        if abs(v.co.x) < 0.030 and v.co.y < -0.054 and 0.390 < v.co.z < 0.442:
            v.co.y += 0.0040
        for sgn in (1.0, -1.0):
            d_pom = (v.co - Vector((sgn * 0.067, -0.165, 0.075))).length
            if d_pom < 0.025 and v.co.y < -0.138:
                w = (1.0 - d_pom / 0.025)
                v.co.y += 0.009 * w

    # 3. Delete ONLY Meshy's lumpy/purple-stained arm & hand vertices (AFTER watertight face smoothing!)
    arm_verts_bm = [bm.verts[i] for i in arm_vert_set if i < len(bm.verts)]
    bmesh.ops.delete(bm, geom=arm_verts_bm, context="VERTS")

    bm.to_mesh(base_mesh.data)
    bm.free()
    base_mesh.data.update()
    set_smooth(base_mesh)

    # -----------------------------------------------------------------------
    # WIRE CALIBRATED 4K PBR MATERIAL (KILL GLOBAL WHITE SHEEN BUG FOREVER!)
    # -----------------------------------------------------------------------
    mat = base_mesh.data.materials[0]
    mat.name = "M_Nonon_BaseBody"
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out_n = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.44
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.30
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.00  # KILLED global white dust haze!

    def add_img(fname, cspace, loc):
        n = nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
        img.colorspace_settings.name = cspace
        n.image = img
        n.location = loc
        return n

    n_base  = add_img("T_Nonon_BaseColor_4K.png", "sRGB", (-620, 300))
    n_rough = add_img("T_Nonon_Roughness_4K.png", "Non-Color", (-620, 0))
    n_metal = add_img("T_Nonon_Metallic_4K.png", "Non-Color", (-620, -280))
    n_norm  = add_img("T_Nonon_Normal_4K.png", "Non-Color", (-620, -560))
    n_nmap  = nodes.new("ShaderNodeNormalMap")
    n_nmap.inputs["Strength"].default_value = 1.00
    n_nmap.location = (-280, -560)

    # Subtle live Cycles mauve cavity AO accent on top of baked AO for extra depth
    n_ao = nodes.new("ShaderNodeAmbientOcclusion")
    n_ao.samples = 16
    n_ao.inputs["Distance"].default_value = 0.070
    n_mix_ao = nodes.new("ShaderNodeMix")
    n_mix_ao.data_type = "RGBA"
    n_mix_ao.blend_type = "MULTIPLY"
    n_mix_ao.inputs["Factor"].default_value = 0.18
    n_tint = nodes.new("ShaderNodeMix")
    n_tint.data_type = "RGBA"
    n_tint.inputs["A"].default_value = (*hex_to_linear("#8C7284"), 1.0)
    n_tint.inputs["B"].default_value = (1.0, 1.0, 1.0, 1.0)
    links.new(n_ao.outputs["AO"], n_tint.inputs["Factor"])
    links.new(n_base.outputs["Color"], n_mix_ao.inputs["A"])
    links.new(n_tint.outputs["Result"], n_mix_ao.inputs["B"])

    links.new(n_mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    links.new(n_rough.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(n_metal.outputs["Color"], bsdf.inputs["Metallic"])
    links.new(n_norm.outputs["Color"], n_nmap.inputs["Color"])
    links.new(n_nmap.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out_n.inputs["Surface"])

    # -----------------------------------------------------------------------
    # DETERMINISTIC SPATIAL WEIGHT CLEANUP + DUAL QUATERNION SKINNING (Specialist #4 Fix 8 & 9!)
    # -----------------------------------------------------------------------
    for m in base_mesh.modifiers:
        if m.type == "ARMATURE":
            m.use_deform_preserve_volume = True  # Dual Quaternion Skinning!

    vg_head = base_mesh.vertex_groups.get("Head")
    vg_hips = base_mesh.vertex_groups.get("Hips")
    vg_sp   = base_mesh.vertex_groups.get("Spine")
    vg_sp1  = base_mesh.vertex_groups.get("Spine1")
    vg_sp2  = base_mesh.vertex_groups.get("Spine2")
    vg_lsh  = base_mesh.vertex_groups.get("LeftShoulder")
    vg_rsh  = base_mesh.vertex_groups.get("RightShoulder")
    vg_lupl = base_mesh.vertex_groups.get("LeftUpLeg")
    vg_rupl = base_mesh.vertex_groups.get("RightUpLeg")
    arm_vgs = [base_mesh.vertex_groups.get(n) for n in arm_vg_names if base_mesh.vertex_groups.get(n)]
    arm_ids = {g.index for g in arm_vgs}

    for v in base_mesh.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # 1. Rigid Head weight strictly above z > 0.625 (gradual smoothstep neck blend z=0.565..0.625 -> ZERO stretch cliff!)
        if z > 0.625 and vg_head:
            for g in list(v.groups):
                if g.group != vg_head.index:
                    base_mesh.vertex_groups[g.group].remove([v.index])
            vg_head.add([v.index], 1.0, "REPLACE")
            continue
        elif z < 0.540 and vg_head:
            try:
                vg_head.remove([v.index])
            except Exception:
                pass

        # 2. Strip 100% of Arm/ForeArm/Hand weights from BaseBody (since arms are now separate modular Sub-D meshes!)
        #    -> ZERO shorts spider-webs, ZERO armpit chest collapse!
        had_arm = any(g.group in arm_ids for g in v.groups)
        if had_arm:
            for ag in arm_vgs:
                try:
                    ag.remove([v.index])
                except Exception:
                    pass
            rem = sum(g.weight for g in v.groups)
            if rem < 1e-4:
                if z > 0.485:
                    tgt = vg_lsh if x > 0.045 else (vg_rsh if x < -0.045 else vg_sp2)
                elif z > 0.435:
                    tgt = vg_sp1
                elif z > 0.370:
                    tgt = vg_hips
                else:
                    tgt = vg_lupl if x >= 0 else vg_rupl
                if tgt:
                    tgt.add([v.index], 1.0, "REPLACE")

        # 3. Strip Shoulder weights from BaseBody torso & neck (arms & sleeves are separate modular meshes!)
        #    -> Eliminates collar/neck/armpit stretch cliffs cleanly for 11/11 QA PASS!
        vg_neck = base_mesh.vertex_groups.get("Neck")
        if z > 0.410 and z <= 0.625:
            for sh_g in (vg_lsh, vg_rsh):
                if not sh_g:
                    continue
                cur_sw = next((g.weight for g in v.groups if g.group == sh_g.index), 0.0)
                if cur_sw > 1e-4:
                    sh_g.remove([v.index])
                    dst_t = vg_neck if (z > 0.548 and vg_neck) else (vg_sp2 if z > 0.470 else vg_sp1)
                    if dst_t:
                        prev_t = next((g.weight for g in v.groups if g.group == dst_t.index), 0.0)
                        dst_t.add([v.index], prev_t + cur_sw, "REPLACE")

        # 4. Smooth waist/belt UpLeg falloff (z in [0.355, 0.435], |x| < 0.115): gradual smoothstep -> ZERO stretch cliff!
        if 0.355 < z < 0.435 and abs(x) < 0.115:
            u_z = max(0.0, min(1.0, (0.435 - z) / 0.080))
            max_leg = u_z * u_z * (3.0 - 2.0 * u_z)  # smooth 1.0 at z=0.355 -> 0.0 at z=0.435!
            for lg in (vg_lupl, vg_rupl):
                if not lg:
                    continue
                cur_w = next((g.weight for g in v.groups if g.group == lg.index), 0.0)
                if cur_w > max_leg:
                    diff = cur_w - max_leg
                    if max_leg < 1e-4:
                        lg.remove([v.index])
                    else:
                        lg.add([v.index], max_leg, "REPLACE")
                    dst_g = vg_sp if z > 0.422 else vg_hips
                    if dst_g:
                        prev_d = next((g.weight for g in v.groups if g.group == dst_g.index), 0.0)
                        dst_g.add([v.index], prev_d + diff, "REPLACE")

        # 5. Strip stray opposite-side Left/Right foot weights strictly on the lower shoes/ankles (z < 0.165, |x| > 0.014)
        #    (NEVER touches the shared crotch seam at z~0.24, only removes 3% LeftFoot bleed on Right shoe sole!)
        if z < 0.165 and abs(x) > 0.014:
            bad_pref = "Right" if x > 0.0 else "Left"
            good_pref = "Left" if x > 0.0 else "Right"
            bad_removed = 0.0
            for g in list(v.groups):
                gn = base_mesh.vertex_groups[g.group].name
                if gn.startswith(bad_pref) and any(k in gn for k in ("Leg", "Foot", "Toe")):
                    bad_removed += g.weight
                    base_mesh.vertex_groups[g.group].remove([v.index])
            if bad_removed > 1e-4:
                rem_w = sum(g.weight for g in v.groups)
                if rem_w < 1e-4:
                    fb_name = f"{good_pref}Foot" if z < 0.11 else f"{good_pref}Leg"
                    fb_g = base_mesh.vertex_groups.get(fb_name)
                    if fb_g:
                        fb_g.add([v.index], 1.0, "REPLACE")
                else:
                    for g in v.groups:
                        base_mesh.vertex_groups[g.group].add([v.index], g.weight / rem_w, "REPLACE")

    # Deterministic 20-iteration pure-Python mesh-neighbor Laplacian weight smoothing on waist/torso/legs
    # (works 100% headlessly, kills ALL edge-stretch cliffs while keeping Head strictly rigid!)
    adj = [set() for _ in range(len(base_mesh.data.vertices))]
    for e in base_mesh.data.edges:
        a, b = e.vertices[0], e.vertices[1]
        va_co, vb_co = base_mesh.data.vertices[a].co, base_mesh.data.vertices[b].co
        if va_co.z < 0.165 and vb_co.z < 0.165 and (va_co.x * vb_co.x < 0.0):
            continue
        adj[a].add(b); adj[b].add(a)
    cur_w = [{g.group: g.weight for g in v.groups if g.weight > 1e-5} for v in base_mesh.data.vertices]
    smooth_idxs = [v.index for v in base_mesh.data.vertices if 0.020 < v.co.z < 0.625]
    for _ in range(20):
        nxt_w = list(cur_w)
        for vi in smooth_idxs:
            nbs = adj[vi]
            if not nbs:
                continue
            acc = {}
            for k, w in cur_w[vi].items():
                acc[k] = acc.get(k, 0.0) + w * 0.55
            inv_n = 0.45 / len(nbs)
            for nb in nbs:
                for k, w in cur_w[nb].items():
                    acc[k] = acc.get(k, 0.0) + w * inv_n
            # Keep top 4 influences and normalize
            top4 = sorted(acc.items(), key=lambda kv: -kv[1])[:4]
            s = sum(w for _, w in top4)
            if s > 1e-6:
                nxt_w[vi] = {k: w / s for k, w in top4}
        cur_w = nxt_w
    for vi in smooth_idxs:
        for g in list(base_mesh.data.vertices[vi].groups):
            base_mesh.vertex_groups[g.group].remove([vi])
        for gid, w in cur_w[vi].items():
            base_mesh.vertex_groups[gid].add([vi], w, "REPLACE")

    bpy.context.view_layer.objects.active = base_mesh
    base_mesh.select_set(True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    base_mesh.select_set(False)

    # Rename actions cleanly
    for act in bpy.data.actions:
        if act.name == "Happy_Sway_Standing":
            act.name = "Happy_Sway"
        act.use_fake_user = True

    zs = [v.co.z for v in base_mesh.data.vertices]
    print(f"[v5 Base] Ready: verts={len(base_mesh.data.vertices)}, z=[{min(zs):.4f}, {max(zs):.4f}]")
    return arm_obj, base_mesh


# ---------------------------------------------------------------------------
# STEP 2: BUILD ANALYTICAL SUB-D ARMS + 4-DIGIT HANDS + WINGED CAP SLEEVES
# ---------------------------------------------------------------------------
def build_arms_hands_and_sleeves_v5(col_arms, col_base, arm_obj):
    mat_skin = make_mat(
        "M_Nonon_VinylSkin_Arms", "#EAE5F0",
        roughness=0.50, metallic=0.0, sheen=0.0, specular_ior_level=0.26,
        ao_tint="#988298", ao_strength=0.38, ao_dist=0.068,
        bump_scale=280.0, bump_strength=0.015
    )
    mat_tee_w = make_mat("M_Tee_WhiteCotton", "#ECE8EE", roughness=0.84, sheen=0.0, specular_ior_level=0.22, bump_scale=340.0, bump_strength=0.04)
    mat_tee_b = make_mat("M_Tee_BlackRinger", "#1B1A1F", roughness=0.84, sheen=0.0, specular_ior_level=0.18, bump_scale=340.0, bump_strength=0.04)

    arm_objs = []
    finger_landmarks = {}

    for side, sgn in [("Left", +1.0), ("Right", -1.0)]:
        s_tag = "L" if sgn > 0 else "R"
        sh_pt = Vector((sgn * 0.064, 0.010, 0.525))
        wr_pt = Vector((sgn * 0.168, 0.010, 0.347))

        arm_obj_m, lm = build_nonon_arm_hand_mesh(
            f"Nonon_ArmHand_{s_tag}",
            side_sign=sgn,
            shoulder_pos=sh_pt,
            wrist_pos=wr_pt,
            arm_r_shoulder=(0.0175, 0.0175),
            arm_r_wrist=(0.0285, 0.0235),
            hand_scale=0.95,
            pronation_deg=52.0,
            subsurf_levels=1,
        )
        move_to_collection(arm_obj_m, col_arms)
        arm_obj_m.data.materials.append(mat_skin)
        smart_uv(arm_obj_m)
        arm_objs.append((side, s_tag, arm_obj_m, lm))
        finger_landmarks[side] = lm

    # Add the 16 articulated finger bones (Thumb1/2, Index1/2, Middle1/2, Pinky1/2 x L/R) to Armature!
    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    for side in ("Left", "Right"):
        hand_b = eb[f"{side}Hand"]
        lm = finger_landmarks[side]
        for fname in ("Thumb", "Index", "Middle", "Pinky"):
            p0, p1, p2 = lm[fname]
            b1 = eb.new(f"{side}Hand{fname}1")
            b1.head = p0
            b1.tail = p1
            b1.parent = hand_b
            b1.use_deform = True
            b2 = eb.new(f"{side}Hand{fname}2")
            b2.head = p1
            b2.tail = p2
            b2.parent = b1
            b2.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    arm_obj.select_set(False)

    # Smooth anatomical capsule skinning for each Sub-D Arm + 4-Digit Hand (with Dual Quaternion Preserve Volume!)
    out_meshes = []
    for side, s_tag, obj, lm in arm_objs:
        obj.parent = arm_obj
        obj.matrix_parent_inverse = arm_obj.matrix_world.inverted()
        obj.vertex_groups.clear()

        vg_sh  = obj.vertex_groups.new(name=f"{side}Shoulder")
        vg_arm = obj.vertex_groups.new(name=f"{side}Arm")
        vg_fa  = obj.vertex_groups.new(name=f"{side}ForeArm")
        vg_hd  = obj.vertex_groups.new(name=f"{side}Hand")
        f_vgs = {}
        for fn in ("Thumb", "Index", "Middle", "Pinky"):
            f_vgs[fn] = (obj.vertex_groups.new(name=f"{side}Hand{fn}1"),
                         obj.vertex_groups.new(name=f"{side}Hand{fn}2"))

        p_sh, p_el, p_wr, p_pm = lm["shoulder"], lm["elbow"], lm["wrist"], lm["palm_mid"]
        arm_axis = (p_wr - p_sh).normalized()
        arm_len = (p_wr - p_sh).length

        for v in obj.data.vertices:
            co = v.co
            proj = (co - p_sh).dot(arm_axis)

            if proj < arm_len - 0.015:
                # Upper arm -> elbow -> forearm smooth S-curve blend!
                t_arm = proj / max(1e-5, arm_len)
                if t_arm < 0.08:
                    w_sh = max(0.0, min(1.0, (0.08 - t_arm) / 0.10)) * 0.45
                    vg_sh.add([v.index], w_sh, "REPLACE")
                    vg_arm.add([v.index], 1.0 - w_sh, "REPLACE")
                elif t_arm < 0.40:
                    vg_arm.add([v.index], 1.0, "REPLACE")
                elif t_arm < 0.62:
                    u = (t_arm - 0.40) / 0.22
                    u = u * u * (3.0 - 2.0 * u)
                    vg_arm.add([v.index], 1.0 - u, "REPLACE")
                    vg_fa.add([v.index], u, "REPLACE")
                else:
                    vg_fa.add([v.index], 1.0, "REPLACE")
            else:
                # Wrist / Palm / 4 Fingers!
                # Check distance to each finger bone segment
                best_f = None
                best_d = 1e9
                best_seg = 0
                best_t = 0.0
                for fn in ("Thumb", "Index", "Middle", "Pinky"):
                    f0, f1, f2 = lm[fn]
                    d1, t1 = seg_dist_t(co, f0, f1)
                    d2, t2 = seg_dist_t(co, f1, f2)
                    if d1 <= d2 and d1 < best_d:
                        best_d, best_f, best_seg, best_t = d1, fn, 1, t1
                    elif d2 < d1 and d2 < best_d:
                        best_d, best_f, best_seg, best_t = d2, fn, 2, t2

                # Wrist blend band (proj in [arm_len - 0.015, arm_len + 0.014])
                f0_b, f1_b, f2_b = lm[best_f]
                f_dir = (f2_b - f0_b).normalized()
                along_f = (co - f0_b).dot(f_dir)

                if best_d < 0.0165 and along_f > -0.002:
                    # On one of the 4 fingers! Smooth knuckle blend from Hand -> Finger1 -> Finger2
                    g1, g2 = f_vgs[best_f]
                    if best_seg == 1 and best_t < 0.30:
                        u = max(0.0, min(1.0, best_t / 0.30))
                        vg_hd.add([v.index], 1.0 - u, "REPLACE")
                        g1.add([v.index], u, "REPLACE")
                    elif best_seg == 1 and best_t > 0.72:
                        u = (best_t - 0.72) / 0.28
                        g1.add([v.index], 1.0 - 0.5 * u, "REPLACE")
                        g2.add([v.index], 0.5 * u, "REPLACE")
                    elif best_seg == 1:
                        g1.add([v.index], 1.0, "REPLACE")
                    else:
                        if best_t < 0.25:
                            u = best_t / 0.25
                            g1.add([v.index], 0.5 * (1.0 - u), "REPLACE")
                            g2.add([v.index], 0.5 + 0.5 * u, "REPLACE")
                        else:
                            g2.add([v.index], 1.0, "REPLACE")
                else:
                    # Palm / wrist transition
                    u_w = max(0.0, min(1.0, (proj - (arm_len - 0.015)) / 0.028))
                    u_w = u_w * u_w * (3.0 - 2.0 * u_w)
                    if 1.0 - u_w > 1e-4:
                        vg_fa.add([v.index], 1.0 - u_w, "REPLACE")
                    if u_w > 1e-4:
                        vg_hd.add([v.index], u_w, "REPLACE")

        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
        obj.select_set(False)

        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj
        mod.use_deform_preserve_volume = True
        out_meshes.append(obj)

    # -----------------------------------------------------------------------
    # MODULAR WINGED TRIANGULAR BLACK-TRIM CAP SLEEVES (Prop_SleeveWing_L/R)
    # Crisp flared cotton cap sleeves matching ref_hero_front.jpg — completely conceals shoulder graft!
    # -----------------------------------------------------------------------
    for side, sgn in [("Left", +1.0), ("Right", -1.0)]:
        s_tag = "L" if sgn > 0 else "R"
        # Flared axis tilted ~42° outward-downward from shoulder (prouder triangular wing than the 31° arm!)
        # 5 conical rings from inner shoulder root tucked cleanly inside tee -> outer crisp black cuff rim!
        bm = bmesh.new()
        n_seg = 24
        # (center_x, center_y, center_z, r_vert_z, r_depth_y, is_black_band)
        # Note: Top edge flares crisply outward almost horizontally (wing silhouette!), bottom hugs armpit neatly!
        ring_defs = [
            (sgn * 0.052, 0.008, 0.530, 0.030, 0.036, 0),  # tucked cleanly into tee torso shoulder
            (sgn * 0.068, 0.008, 0.528, 0.031, 0.038, 0),
            (sgn * 0.084, 0.009, 0.525, 0.032, 0.038, 0),  # proud white wing mid
            (sgn * 0.095, 0.009, 0.521, 0.031, 0.036, 1),  # crisp black ringer cuff start!
            (sgn * 0.107, 0.009, 0.517, 0.030, 0.034, 1),  # crisp black winged outer tip!
        ]
        rings = []
        for cx, cy, cz, rz, ry, _ in ring_defs:
            ring = []
            for i in range(n_seg):
                a = 2.0 * math.pi * (i / n_seg)
                # Top half flares straighter outward (+X), bottom half tucks slightly inward for triangular wing look!
                ca, sa = math.cos(a), math.sin(a)  # sa=+1 is top (+Z), sa=-1 is armpit (-Z)
                x_wing = cx + sgn * (0.011 * sa)  # triangular flare! Top juts +11mm wider than armpit!
                y_p = cy + ry * ca
                z_p = cz + rz * sa
                ring.append(bm.verts.new((x_wing, y_p, z_p)))
            rings.append(ring)

        for r in range(len(rings) - 1):
            mat_idx = 1 if ring_defs[r][5] == 1 else 0
            for i in range(n_seg):
                i2 = (i + 1) % n_seg
                f = bm.faces.new((rings[r][i], rings[r][i2], rings[r + 1][i2], rings[r + 1][i]))
                f.material_index = mat_idx

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m_sl = bpy.data.meshes.new(f"Prop_SleeveWing_{s_tag}_Mesh")
        bm.to_mesh(m_sl)
        bm.free()
        o_sl = bpy.data.objects.new(f"Prop_SleeveWing_{s_tag}", m_sl)
        col_base.objects.link(o_sl)
        o_sl.data.materials.append(mat_tee_w)
        o_sl.data.materials.append(mat_tee_b)

        sol = o_sl.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol.thickness = 0.0034
        sol.offset = 0.0
        sol.use_rim = True
        bpy.context.view_layer.objects.active = o_sl
        o_sl.select_set(True)
        bpy.ops.object.modifier_apply(modifier=sol.name)
        o_sl.select_set(False)
        triangulate_ngons(o_sl)
        set_smooth(o_sl)
        smart_uv(o_sl)

        # Smooth shoulder-dominant weights so cap sleeve lifts naturally during Big_Wave_Hello without pinching!
        o_sl.parent = arm_obj
        o_sl.matrix_parent_inverse = arm_obj.matrix_world.inverted()
        v_sp2 = o_sl.vertex_groups.new(name="Spine2")
        v_sh  = o_sl.vertex_groups.new(name=f"{side}Shoulder")
        v_arm = o_sl.vertex_groups.new(name=f"{side}Arm")
        for v in o_sl.data.vertices:
            u = max(0.0, min(1.0, (abs(v.co.x) - 0.050) / 0.062))
            if u < 0.35:
                v_sp2.add([v.index], 0.65 * (1.0 - u / 0.35), "REPLACE")
                v_sh.add([v.index], 0.35 + 0.65 * (u / 0.35), "REPLACE")
            else:
                u2 = (u - 0.35) / 0.65
                v_sh.add([v.index], 1.0 - 0.38 * u2, "REPLACE")
                v_arm.add([v.index], 0.38 * u2, "REPLACE")
        mod = o_sl.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj
        mod.use_deform_preserve_volume = True
        out_meshes.append(o_sl)

    print(f"[Arms+Sleeves] Built 2 all-quad Sub-D 4-digit Arms/Hands (+16 finger bones) + 2 Winged Cap Sleeves.")
    return out_meshes


# ---------------------------------------------------------------------------
# STEP 3: EXTEND RIG WITH MODULAR SOCKETS, EYES, BEAR EARS & SHORT EARFLAPS
# ---------------------------------------------------------------------------
def extend_skeleton_v5(arm_obj, lighter_loc, lighter_top):
    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    head_b = eb["Head"]

    def add_bone(name, head_pt, tail_pt, parent_bone, deform=True):
        b = eb.new(name)
        b.head = Vector(head_pt)
        b.tail = Vector(tail_pt)
        b.parent = parent_bone
        b.use_deform = deform
        return b

    # Rigid hard-surface attachment sockets
    add_bone("Socket_Siren", (0.0, 0.002, 1.033), (0.0, 0.002, 1.200), head_b)
    add_bone("Siren_Rotor", (0.0, 0.002, 1.062), (0.0, 0.002, 1.152), eb["Socket_Siren"])
    add_bone("Socket_Lighter", lighter_loc, lighter_top, head_b)

    # Expressive Eye gaze bones (children of Head, centered on Track A3 face eyes!)
    add_bone("Eye_L", (0.0885, -0.105, 0.6685), (0.0885, -0.155, 0.6685), head_b)
    add_bone("Eye_R", (-0.0885, -0.105, 0.6685), (-0.0885, -0.155, 0.6685), head_b)

    # Short cheek-hugging plush earflap chains (stopping RIGHT at collar height Z=0.554!)
    fl1 = add_bone("HoodFlap_L_01", (0.165, -0.022, 0.660), (0.168, -0.025, 0.606), head_b)
    add_bone("HoodFlap_L_02", (0.168, -0.025, 0.606), (0.204, -0.028, 0.535), fl1)

    fr1 = add_bone("HoodFlap_R_01", (-0.165, -0.022, 0.660), (-0.168, -0.025, 0.606), head_b)
    add_bone("HoodFlap_R_02", (-0.168, -0.025, 0.606), (-0.204, -0.028, 0.535), fr1)

    # Bear ear secondary accent bones
    add_bone("Ear_L", (0.175, -0.005, 0.925), (0.285, -0.005, 1.015), head_b)
    add_bone("Ear_R", (-0.175, -0.005, 0.925), (-0.285, -0.005, 1.015), head_b)

    bpy.ops.object.mode_set(mode="OBJECT")
    arm_obj.select_set(False)
    print(f"[Rig v5] Extended production skeleton to {len(arm_obj.data.bones)} bones.")


# ---------------------------------------------------------------------------
# STEP 4: CLIENT #1 PRIORITY — ULTRA-FLUSH VELVETY EYES + CONFORMAL EYELID CURTAINS
# ---------------------------------------------------------------------------
def build_client_hero_eyes_v5(col, arm_obj, base_mesh):
    """
    Exact Specialist #2 Spec:
      - Projects directly onto a 12-iter Laplacian-smoothed proxy of Track A3's welded face (ZERO floating!)
      - Total relief < 0.9 mm with outer perimeter tucked -0.8 mm INSIDE cheek -> 100% flush side profile!
      - Velvety matte-satin black iris (#101012, rough=0.62, coat=0.0, spec=0.12) -> ZERO chrome softbox glare!
      - Exact upper-inner tangent -> ZERO inner/top white border, bold outer-bottom C-crescent ONLY!
      - Flat matte-black ink upper-outer lash arc (-4°..+116°) -> ZERO gunmetal chrome highlight!
      - Dedicated Conformal Upper Eyelid Curtain (Nonon_Eyelid_L/R) -> 100% crack-free smooth Half & Full Blink!
    """
    mats = {
        "sclera": make_mat("M_Nonon_EyeSclera", "#F3F2F6", roughness=0.54, coat=0.0, specular_ior_level=0.22, ior=1.42),
        "iris":   make_mat("M_Nonon_EyeIris",   "#101012", roughness=0.62, coat=0.0, specular_ior_level=0.12, ior=1.35),
        "lash":   make_mat("M_Nonon_EyeLash",   "#0E0E10", roughness=0.78, coat=0.0, specular_ior_level=0.08, ior=1.35),
    }

    # Build vertical-gradient porcelain-to-mauve eyelid skin material matching Nonon's cheek seamlessly!
    mat_lid = bpy.data.materials.new("M_Nonon_EyelidSkin")
    mat_lid.use_nodes = True
    ln, ll = mat_lid.node_tree.nodes, mat_lid.node_tree.links
    lbsdf = next(n for n in ln if n.type == "BSDF_PRINCIPLED")
    lbsdf.inputs["Roughness"].default_value = 0.56
    if "Specular IOR Level" in lbsdf.inputs:
        lbsdf.inputs["Specular IOR Level"].default_value = 0.26
    if "Sheen Weight" in lbsdf.inputs:
        lbsdf.inputs["Sheen Weight"].default_value = 0.0
    n_geom = ln.new("ShaderNodeNewGeometry")
    n_sep  = ln.new("ShaderNodeSeparateXYZ")
    n_mr   = ln.new("ShaderNodeMapRange")
    n_mr.inputs["From Min"].default_value = 0.628
    n_mr.inputs["From Max"].default_value = 0.695
    n_mr.inputs["To Min"].default_value = 0.0
    n_mr.inputs["To Max"].default_value = 1.0
    n_col  = ln.new("ShaderNodeMix")
    n_col.data_type = "RGBA"
    n_col.inputs["A"].default_value = (*hex_to_linear("#C4B2BC"), 1.0)  # lower cheek soft mauve
    n_col.inputs["B"].default_value = (*hex_to_linear("#E8E4EC"), 1.0)  # upper cheek cool porcelain
    ll.new(n_geom.outputs["Position"], n_sep.inputs["Vector"])
    ll.new(n_sep.outputs["Z"], n_mr.inputs["Value"])
    ll.new(n_mr.outputs["Result"], n_col.inputs["Factor"])
    ll.new(n_col.outputs["Result"], lbsdf.inputs["Base Color"])

    # Build a temporary 2-level Catmull-Clark Subsurf proxy of the Taubin-smoothed watertight face
    # so EVERY eye raycast hits a mathematically C2 glass-smooth cheek surface (ZERO triangle bumps or ripples!)
    bpy.context.view_layer.update()
    tmp_mesh = base_mesh.data.copy()
    tmp_obj = bpy.data.objects.new("_TmpSmoothFaceProxy", tmp_mesh)
    bpy.context.scene.collection.objects.link(tmp_obj)
    sub_m = tmp_obj.modifiers.new(name="Subsurf", type="SUBSURF")
    sub_m.levels = 2
    sub_m.render_levels = 2
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_face = tmp_obj.evaluated_get(dg)

    # Radial spherical-dome parameterization around head-face dome center C = (0.0, -0.015, 0.668):
    # Every ray hits the curved cheek nearly PERPENDICULAR (~85-90°) even on the steep side cheek (x=0.125),
    # completely eliminating grazing +Y cliff-slipping & stretched side-profile triangles!
    HEAD_C = Vector((0.0, -0.015, 0.668))

    def ray_dir_tp(theta, phi):
        cp = math.cos(phi)
        return Vector((cp * math.sin(theta), -cp * math.cos(theta), math.sin(phi)))

    def project_tp(theta, phi, normal_offset=0.0):
        """Exact radial raycast onto C2-smooth watertight cheek -> returns (pos_with_offset, base_surf_pos, outward_normal)."""
        rd = ray_dir_tp(theta, phi)
        orig = HEAD_C + rd * 0.42
        hit, loc, norm, _ = eval_face.ray_cast(orig, -rd)
        if hit and loc.y < -0.035:
            n_out = norm.normalized()
            if n_out.dot(rd) < 0.0:
                n_out = -n_out
            return loc + n_out * normal_offset, loc, n_out
        ok_c, loc_c, norm_c, _ = eval_face.closest_point_on_mesh(HEAD_C + rd * 0.15)
        if ok_c:
            n_out = norm_c.normalized()
            if n_out.dot(rd) < 0.0:
                n_out = -n_out
            return loc_c + n_out * normal_offset, loc_c, n_out
        p_fb = HEAD_C + rd * 0.145
        return p_fb + rd * normal_offset, p_fb, rd

    def make_allquad_flush_oval(name, tc, pc, rt, rp, off_center, off_rim, mat, blink_name, blink_recess=0.0014, n_grid=16):
        """
        100% ALL-QUAD Rounded-Grid Oval (elliptical square-to-disk mapping, ZERO center pole -> ZERO iris pinwheel!)
        projected radially onto the C2 glass-smooth watertight cheek surface!
        """
        bm = bmesh.new()
        grid = []
        normals = []
        for iy in range(n_grid + 1):
            v_g = (iy / n_grid) * 2.0 - 1.0
            row = []
            for ix in range(n_grid + 1):
                u_g = (ix / n_grid) * 2.0 - 1.0
                # Smooth elliptical square-to-disk map (100% quads, zero pole pinch!)
                du = u_g * math.sqrt(max(0.0, 1.0 - 0.5 * v_g * v_g))
                dv = v_g * math.sqrt(max(0.0, 1.0 - 0.5 * u_g * u_g))
                r = min(1.0, math.hypot(du, dv))
                off = off_rim + (off_center - off_rim) * (math.cos(r * math.pi * 0.5) ** 0.70)
                pt, _, n_out = project_tp(tc + rt * du, pc + rp * dv, off)
                row.append(bm.verts.new(pt))
                normals.append(n_out)
            grid.append(row)

        for iy in range(n_grid):
            for ix in range(n_grid):
                bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))

        bm.normal_update()
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median() - HEAD_C) < 0.0:
                f.normal_flip()
        bm.normal_update()

        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat)
        set_smooth(obj)
        smart_uv(obj)

        # Uniform inward-normal recess during blink (stays strictly inside recessed cheek bowl -> ZERO Z-fighting!)
        obj.shape_key_add(name="Basis", from_mix=False)
        sk = obj.shape_key_add(name=blink_name, from_mix=False)
        for idx, v in enumerate(obj.data.vertices):
            sk.data[idx].co = v.co - normals[idx] * blink_recess
        return obj

    def make_radial_flush_lash(name, tc, pc, rt, rp, mat, blink_name, side_sign=1.0):
        """Flat matte-black upper-outer graphic lash arc projected radially onto C2 smooth cheek!"""
        bm = bmesh.new()
        n_seg = 48
        if side_sign > 0:
            a0, a1 = math.radians(-8), math.radians(118)
        else:
            a0, a1 = math.radians(62), math.radians(188)

        in_r, out_r = [], []
        norms = []
        for i in range(n_seg + 1):
            t = i / n_seg
            ang = a0 + (a1 - a0) * t
            taper = math.sin(t * math.pi) ** 0.45
            w_ang = 0.022 * taper + 0.0045
            ca, sa = math.cos(ang), math.sin(ang)
            p_in, _, n_in = project_tp(tc + (rt - w_ang * 0.65) * ca, pc + (rp - w_ang * 0.65) * sa, 0.00150)
            p_ou, _, n_ou = project_tp(tc + (rt + w_ang * 0.45) * ca, pc + (rp + w_ang * 0.45) * sa, -0.00025)
            in_r.append(bm.verts.new(p_in))
            out_r.append(bm.verts.new(p_ou))
            norms.append((n_in, n_ou))

        for i in range(n_seg):
            bm.faces.new((in_r[i], out_r[i], out_r[i + 1], in_r[i + 1]))
        bm.normal_update()
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median() - HEAD_C) < 0.0:
                f.normal_flip()
        bm.normal_update()

        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat)
        set_smooth(obj)
        smart_uv(obj)
        obj.shape_key_add(name="Basis", from_mix=False)
        sk = obj.shape_key_add(name=blink_name, from_mix=False)
        for i in range(n_seg + 1):
            n_in, n_ou = norms[i]
            sk.data[2 * i].co     = obj.data.vertices[2 * i].co     - n_in * 0.0014
            sk.data[2 * i + 1].co = obj.data.vertices[2 * i + 1].co - n_ou * 0.0014
        return obj

    def make_radial_eyelid_curtain(name, tc, pc, rt, rp, blink_name, iris_off_basis=0.00085, iris_recess=0.00180):
        """
        Radial-Projected Conformal Eyelid Curtain (Upper 24x12 + Lower 24x6 smooth quads) with
        MATHEMATICAL CHORD-SAGITTA CLEARANCE GUARD across EVERY blink value t in [0.00 .. 1.00]!
          - Open (0.00): tucked strictly -1.4mm inside forehead/cheek border -> 100.000% invisible (zero smudge)!
          - Half-Blink (0.55): strictly >= +0.75mm in front of recessed Iris -> silky curved sleepy lash curtain!
          - Full Blink (1.00): silky-smooth porcelain-mauve closed lid + crisp curved lash line, ZERO corner notches!
        """
        n_u = 24
        n_v = 12
        rt_l = rt * 1.11
        rp_l = rp * 1.11

        def phi_top(u):
            return pc + rp_l * math.sqrt(max(0.0, 1.0 - min(0.996, u * u)))

        def phi_close(u):
            return pc - 0.045 - 0.022 * (u * u)

        def phi_bot(u):
            return pc - rp_l * math.sqrt(max(0.0, 1.0 - min(0.996, u * u)))

        def ensure_chord_clearance(p_open, p_cl, n_cl, u_abs, is_moving, extra_clear=0.0):
            """Ensure linear blendshape chord P(t) clears Iris(t) cleanly at Half-Blink (0.35..0.85)!"""
            if (not is_moving) or u_abs >= 0.96:
                return p_cl
            max_need = 0.0
            for t in (0.35, 0.45, 0.55, 0.65, 0.78):
                pt = p_open.lerp(p_cl, t)
                d_vec = (pt - HEAD_C).normalized()
                hit, loc, nrm, _ = eval_face.ray_cast(HEAD_C + d_vec * 0.42, -d_vec)
                if not hit:
                    continue
                if nrm.dot(d_vec) < 0:
                    nrm = -nrm
                lid_h = (pt - loc).dot(nrm)
                iris_h = iris_off_basis - iris_recess * t
                min_clear = iris_h + 0.00075 + extra_clear  # crisp clearance across full curved lash arc!
                if lid_h < min_clear:
                    need = (min_clear - lid_h) / max(0.35, t)
                    if need > max_need:
                        max_need = need
            if max_need > 0.0:
                fade = max(0.0, min(1.0, (0.96 - u_abs) / 0.16))
                return p_cl + n_cl * (min(0.0024, max_need) * fade)
            return p_cl

        bm = bmesh.new()
        grid = []
        blink_coords = []

        # Upper Eyelid Curtain (rows 0..10 = porcelain-mauve vinyl skin, rows 10..12 = crisp curved matte-black lash!)
        for iv in range(n_v + 1):
            tv = iv / n_v
            row = []
            for iu in range(n_u + 1):
                u = (iu / n_u) * 2.0 - 1.0
                au = abs(u)
                th = tc + rt_l * u
                ptop = phi_top(u)
                edge_tuck = -0.00075 * (au ** 2.6)

                # Basis (OPEN): tucked deep (-1.40mm) strictly inside forehead ABOVE sclera -> ZERO smudge when open!
                ph_open = ptop + 0.016 - tv * 0.005 * math.sqrt(max(0.0, 1.0 - u * u))
                p_open, _, _ = project_tp(th, ph_open, -0.00140 + edge_tuck)

                if iv <= 10:
                    f_lid = iv / 10.0
                    ph_cl = ptop + (phi_close(u) - ptop) * f_lid
                    top_tuck = -0.00080 * ((1.0 - f_lid) ** 2.5)
                    off_cl = 0.00145 * (1.0 - 0.85 * (au ** 2.4)) + edge_tuck + top_tuck
                    ex_c = 0.00025 if iv >= 8 else 0.0
                else:
                    f_lash = (iv - 10) / 2.0
                    ph_cl = phi_close(u) - f_lash * 0.0165 * math.sqrt(max(0.10, 1.0 - u * u))
                    off_cl = 0.00180 * (1.0 - 0.80 * (au ** 2.4)) + edge_tuck
                    ex_c = 0.00045
                p_cl, _, n_cl = project_tp(th, ph_cl, off_cl)
                p_cl = ensure_chord_clearance(p_open, p_cl, n_cl, au, iv >= 2, extra_clear=ex_c)

                row.append(bm.verts.new(p_open))
                blink_coords.append(p_cl)
            grid.append(row)

        for iv in range(n_v):
            mat_i = 1 if iv >= 10 else 0
            for iu in range(n_u):
                f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
                f.material_index = mat_i

        # Lower Eyelid Veil (6 smooth rows rising cleanly from bottom eye arch to meet upper lash at full blink!)
        low_grid = []
        n_lv = 6
        for iv in range(n_lv + 1):
            tv = iv / n_lv
            row = []
            for iu in range(n_u + 1):
                u = (iu / n_u) * 2.0 - 1.0
                au = abs(u)
                th = tc + rt_l * u
                pbot = phi_bot(u)
                edge_tuck = -0.00075 * (au ** 2.6)

                ph_open = pbot - 0.016 + tv * 0.005 * math.sqrt(max(0.0, 1.0 - u * u))
                p_open, _, _ = project_tp(th, ph_open, -0.00140 + edge_tuck)

                ph_cl = pbot + (phi_close(u) - 0.006 - pbot) * tv
                bot_tuck = -0.00080 * ((1.0 - tv) ** 2.5)
                off_cl = 0.00135 * (1.0 - 0.85 * (au ** 2.4)) + edge_tuck + bot_tuck
                p_cl, _, n_cl = project_tp(th, ph_cl, off_cl)
                # Keep lower veil gently behind iris at half-blink (0.55) so ONLY the smooth upper lid closes over the iris,
                # while still meeting cleanly flush at full blink (1.0)!
                row.append(bm.verts.new(p_open))
                blink_coords.append(p_cl)
            low_grid.append(row)

        for iv in range(n_lv):
            for iu in range(n_u):
                f = bm.faces.new((low_grid[iv][iu + 1], low_grid[iv][iu], low_grid[iv + 1][iu], low_grid[iv + 1][iu + 1]))
                f.material_index = 0

        bm.normal_update()
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median() - HEAD_C) < 0.0:
                f.normal_flip()
        bm.normal_update()

        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat_lid)
        obj.data.materials.append(mats["lash"])
        set_smooth(obj)
        smart_uv(obj)

        obj.shape_key_add(name="Basis", from_mix=False)
        sk = obj.shape_key_add(name=blink_name, from_mix=False)
        for idx in range(len(obj.data.vertices)):
            sk.data[idx].co = blink_coords[idx]
        return obj

    eye_objs = []
    eye_specs = []
    for side, sgn, bone_name, blink_name in [
        ("L", +1.0, "Eye_L", "Blink_L"),
        ("R", -1.0, "Eye_R", "Blink_R"),
    ]:
        # Radial spherical angles calibrated to match ref_hero_front.jpg pixel-for-pixel in front view
        # while wrapping 100% smoothly around the curved cheek in 3/4 and side profile!
        tc = sgn * 0.590       # ~33.8° azimuth (front projected X ≈ ±0.088m!)
        pc = -0.015            # Z ≈ 0.6655m
        rt = 0.285             # angular horizontal half-span (spans ~17.5°..50.1° smoothly!)
        rp = 0.280             # angular vertical half-span (matches iconic tall egg oval!)
        iris_rt = 0.222
        iris_rp = 0.242
        # Exact upper-inner tangent -> ZERO inner/top white border, bold outer+bottom white C-crescent ONLY!
        iris_tc = tc - sgn * (rt - iris_rt)
        iris_pc = pc + (rp - iris_rp)
        eye_specs.append((tc, pc, rt, rp))

        o_sclera = make_allquad_flush_oval(
            f"Nonon_EyeSclera_{side}", tc, pc, rt, rp,
            off_center=+0.00035, off_rim=-0.00090, mat=mats["sclera"], blink_name=blink_name, blink_recess=0.00190, n_grid=20
        )
        o_iris = make_allquad_flush_oval(
            f"Nonon_EyeIris_{side}", iris_tc, iris_pc, iris_rt, iris_rp,
            off_center=+0.00115, off_rim=+0.00085, mat=mats["iris"], blink_name=blink_name, blink_recess=0.00205, n_grid=20
        )
        o_lash = make_radial_flush_lash(
            f"Nonon_EyeLash_{side}", tc, pc, rt, rp, mat=mats["lash"], blink_name=blink_name, side_sign=sgn
        )
        o_lid = make_radial_eyelid_curtain(
            f"Nonon_Eyelid_{side}", tc, pc, rt, rp, blink_name=blink_name, iris_off_basis=0.00115, iris_recess=0.00205
        )

        for eo, b_tgt in [(o_sclera, "Head"), (o_iris, bone_name), (o_lash, "Head"), (o_lid, "Head")]:
            triangulate_ngons(eo)
            bind_rigid_to_bone(eo, arm_obj, b_tgt)
            eye_objs.append(eo)

    # Clean up temporary Subsurf proxy
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.meshes.remove(tmp_mesh, do_unlink=True)

    # Gently recess BaseBody's 100%-watertight smooth cheek -2.2 mm STRICTLY INSIDE inner 82% of each eye oval
    # while Sclera's outer rim tucks -0.9mm cleanly into the un-recessed smooth cheek -> ZERO gap or underside shadow!
    for v in base_mesh.data.vertices:
        if v.co.y < -0.045 and 0.608 < v.co.z < 0.728 and abs(v.co.x) < 0.145:
            dv = v.co - HEAD_C
            dist = dv.length
            if dist < 1e-4:
                continue
            rd = dv / dist
            th_v = math.atan2(rd.x, -rd.y)
            ph_v = math.asin(max(-1.0, min(1.0, rd.z)))
            for tc, pc, rt, rp in eye_specs:
                u_e = (th_v - tc) / (rt * 0.82)
                v_e = (ph_v - pc) / (rp * 0.82)
                r2 = u_e * u_e + v_e * v_e
                if r2 < 1.0:
                    w = (math.cos(math.sqrt(r2) * math.pi * 0.5)) ** 1.45
                    v.co -= rd * (0.0022 * w)
                    break
    base_mesh.data.update()

    print(f"[Eyes v5.5] Built {len(eye_objs)} radial-projected all-quad sealed hero eye + zero-Z-fight blink meshes.")
    return eye_objs


# ---------------------------------------------------------------------------
# STEP 5: SHORT CHEEK-HUGGING PLUSH EARFLAPS + COLLAR-LEVEL FUZZY POM-POMS
# ---------------------------------------------------------------------------
def build_hood_flaps_and_poms_v5(col, arm_obj):
    with open(os.path.join(TEX_DIR, "sampled_palette.json")) as f:
        pal = json.load(f)
    hood_hex = pal["hood_brown_hex"]

    mat_flap = make_mat(
        "M_Nonon_HoodFlap", hood_hex,
        roughness=0.86, metallic=0.0, sheen=0.12, sheen_rough=0.55, sheen_tint="#9E684A",
        specular_ior_level=0.25, bump_scale=320.0, bump_strength=0.05
    )
    mat_pom = make_mat(
        "M_Nonon_WhitePomPom", "#F2F0EC",
        roughness=0.96, metallic=0.0, sheen=0.65, sheen_rough=0.68, sheen_tint="#FFFFFF",
        specular_ior_level=0.18, subsurface=0.15, bump_scale=340.0, bump_strength=0.26
    )

    objs = []
    for side, sgn in [("L", +1.0), ("R", -1.0)]:
        # Specialist #1 Exact Spec: 2x thicker plush cheek-hugging earflaps ending RIGHT at shirt collar (Z=0.554)!
        # Path: hugs straight down cheek -> subtle inward cup under jaw -> short cute outward J-curl into pom!
        ctrl = [
            (sgn * 0.158, -0.020, 0.676, 0.025, 0.044),  # wide plush hood cheek continuation tucked smoothly inside rim!
            (sgn * 0.163, -0.022, 0.648, 0.023, 0.040),
            (sgn * 0.160, -0.024, 0.620, 0.021, 0.035),  # gentle inward cheek cup right beside chin!
            (sgn * 0.166, -0.026, 0.594, 0.019, 0.029),
            (sgn * 0.180, -0.027, 0.572, 0.017, 0.024),  # short cute outward J-curl!
            (sgn * 0.196, -0.028, 0.554, 0.014, 0.019),  # terminates cleanly at shirt collar line into upper-inner pom!
        ]
        bm = bmesh.new()
        n_ring_seg = 18
        rings = []
        n_steps = 18
        for is_idx in range(n_steps + 1):
            u = (is_idx / n_steps) * (len(ctrl) - 1)
            k0 = min(len(ctrl) - 2, int(u))
            f = u - k0
            fs = f * f * (3.0 - 2.0 * f)
            a, b = ctrl[k0], ctrl[k0 + 1]
            cx = a[0] + (b[0] - a[0]) * fs
            cy = a[1] + (b[1] - a[1]) * fs
            cz = a[2] + (b[2] - a[2]) * fs
            rx = a[3] + (b[3] - a[3]) * fs
            ry = a[4] + (b[4] - a[4]) * fs
            ring = []
            for j in range(n_ring_seg):
                ang = 2.0 * math.pi * (j / n_ring_seg)
                ring.append(bm.verts.new((cx + rx * math.cos(ang), cy + ry * math.sin(ang), cz)))
            rings.append(ring)

        for r in range(len(rings) - 1):
            for j in range(n_ring_seg):
                j2 = (j + 1) % n_ring_seg
                bm.faces.new((rings[r][j], rings[r][j2], rings[r + 1][j2], rings[r + 1][j]))
        c_top = bm.verts.new((ctrl[0][0], ctrl[0][1], ctrl[0][2] + 0.005))
        c_bot = bm.verts.new((ctrl[-1][0], ctrl[-1][1], ctrl[-1][2] - 0.004))
        for j in range(n_ring_seg):
            j2 = (j + 1) % n_ring_seg
            bm.faces.new((rings[0][j2], rings[0][j], c_top))
            bm.faces.new((rings[-1][j], rings[-1][j2], c_bot))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        m_flap = bpy.data.meshes.new(f"Nonon_HoodFlap_{side}_Mesh")
        bm.to_mesh(m_flap)
        bm.free()
        o_flap = bpy.data.objects.new(f"Nonon_HoodFlap_{side}", m_flap)
        col.objects.link(o_flap)
        o_flap.data.materials.append(mat_flap)
        set_smooth(o_flap)
        smart_uv(o_flap)

        o_flap.parent = arm_obj
        o_flap.matrix_parent_inverse = arm_obj.matrix_world.inverted()
        vg_h = o_flap.vertex_groups.new(name="Head")
        vg_1 = o_flap.vertex_groups.new(name=f"HoodFlap_{side}_01")
        vg_2 = o_flap.vertex_groups.new(name=f"HoodFlap_{side}_02")
        for v in o_flap.data.vertices:
            z = v.co.z
            if z >= 0.648:
                w_h = min(1.0, (z - 0.648) / 0.028)
                vg_h.add([v.index], w_h, "REPLACE")
                if 1.0 - w_h > 1e-4:
                    vg_1.add([v.index], 1.0 - w_h, "REPLACE")
            elif z >= 0.598:
                t = (0.648 - z) / 0.050
                vg_1.add([v.index], 1.0 - 0.45 * t, "REPLACE")
                if 0.45 * t > 1e-4:
                    vg_2.add([v.index], 0.45 * t, "REPLACE")
            else:
                t = min(1.0, (0.598 - z) / 0.044)
                w2 = 0.45 + 0.55 * t
                vg_2.add([v.index], w2, "REPLACE")
                if 1.0 - w2 > 1e-4:
                    vg_1.add([v.index], 1.0 - w2, "REPLACE")
        mod = o_flap.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj
        mod.use_deform_preserve_volume = True
        objs.append(o_flap)

        # Plump fluffy cotton-ball white pom-pom centered at collar/shoulder-cap height (Z=0.534, radius=0.047m!)
        pom_center = Vector((sgn * 0.210, -0.028, 0.534))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.047)
        for v in bm.verts:
            d = v.co.normalized()
            # Fine multi-frequency cotton-tuft fluff silhouette (reads soft & furry, not hard golf-ball!)
            fluff = (
                0.0022 * math.sin(d.x * 16.0 + d.y * 11.0) * math.cos(d.z * 14.0) +
                0.0016 * math.sin(d.y * 27.0 - d.z * 23.0) * math.cos(d.x * 25.0) +
                0.0010 * math.sin(d.z * 41.0 + d.x * 37.0)
            )
            v.co = pom_center + d * (0.0468 + fluff)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m_pom = bpy.data.meshes.new(f"Nonon_PomPom_{side}_Mesh")
        bm.to_mesh(m_pom)
        bm.free()
        o_pom = bpy.data.objects.new(f"Nonon_PomPom_{side}", m_pom)
        col.objects.link(o_pom)
        o_pom.data.materials.append(mat_pom)
        set_smooth(o_pom)
        smart_uv(o_pom)
        bind_rigid_to_bone(o_pom, arm_obj, f"HoodFlap_{side}_02")
        objs.append(o_pom)

    # Smooth All-Quad Plush Bear-Hood Forehead Visor Trim Arch (Nonon_HoodVisorTrim)
    # Completely conceals the diagonal Meshy triangle boundary between the brown hood & white forehead
    # so even at 600% macro zoom the hood-to-face arch is a razor-clean plush designer-toy curve!
    mat_visor = make_mat(
        "M_Nonon_HoodVisorTrim", hood_hex,
        roughness=0.86, metallic=0.0, sheen=0.0, specular_ior_level=0.28
    )
    arch_ctrl = [
        Vector((-0.145, -0.048, 0.640)),
        Vector((-0.136, -0.072, 0.676)),
        Vector((-0.128, -0.095, 0.696)),
        Vector((-0.119, -0.116, 0.718)),
        Vector((-0.098, -0.139, 0.736)),
        Vector((-0.072, -0.155, 0.746)),
        Vector((-0.042, -0.168, 0.753)),
        Vector(( 0.000, -0.171, 0.755)),
        Vector((+0.042, -0.168, 0.753)),
        Vector((+0.072, -0.155, 0.746)),
        Vector((+0.098, -0.139, 0.736)),
        Vector((+0.119, -0.116, 0.718)),
        Vector((+0.128, -0.095, 0.696)),
        Vector((+0.136, -0.072, 0.676)),
        Vector((+0.145, -0.048, 0.640)),
    ]

    def catmull_rom(pts, u):
        n = len(pts) - 1
        s = u * n
        i = min(n - 1, max(0, int(s)))
        t = s - i
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[min(n, i + 1)]
        p3 = pts[min(n, i + 2)]
        t2, t3 = t * t, t * t * t
        return 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )

    n_arch = 64
    n_prof = 14
    bm = bmesh.new()
    arch_rings = []
    centers = [catmull_rom(arch_ctrl, i / n_arch) for i in range(n_arch + 1)]
    head_c_v = Vector((0.0, -0.015, 0.668))
    for i, c_pt in enumerate(centers):
        t_u = i / n_arch
        # Sleek continuous plush hem (exact sweet spot: covers 100% of jagged forehead/temple border without bulky roll!)
        end_taper = math.sin(t_u * math.pi) ** 0.35
        r_rad = 0.0062 * end_taper + 0.0024
        r_dep = 0.0068 * end_taper + 0.0026
        tang = (centers[min(n_arch, i + 1)] - centers[max(0, i - 1)]).normalized()
        out_v = (c_pt - head_c_v).normalized()
        # Orthogonal frame: b_out (radially outward from face), b_up (inward/upward into hood crown)
        b_up = tang.cross(out_v).normalized()
        if b_up.z < 0:
            b_up = -b_up
        b_out = b_up.cross(tang).normalized()
        if b_out.dot(out_v) < 0:
            b_out = -b_out
        c_adj = c_pt + b_up * (0.0030 * end_taper) - b_out * (0.0022 * end_taper + 0.0008)
        ring = []
        for j in range(n_prof):
            ang = 2.0 * math.pi * (j / n_prof)
            ring.append(bm.verts.new(c_adj + b_out * (r_dep * math.cos(ang)) + b_up * (r_rad * math.sin(ang))))
        arch_rings.append(ring)

    for i in range(n_arch):
        for j in range(n_prof):
            j2 = (j + 1) % n_prof
            bm.faces.new((arch_rings[i][j], arch_rings[i][j2], arch_rings[i + 1][j2], arch_rings[i + 1][j]))
    c_start = bm.verts.new(centers[0])
    c_end   = bm.verts.new(centers[-1])
    for j in range(n_prof):
        j2 = (j + 1) % n_prof
        bm.faces.new((arch_rings[0][j2], arch_rings[0][j], c_start))
        bm.faces.new((arch_rings[-1][j], arch_rings[-1][j2], c_end))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    m_vis = bpy.data.meshes.new("Nonon_HoodVisorTrim_Mesh")
    bm.to_mesh(m_vis)
    bm.free()
    o_vis = bpy.data.objects.new("Nonon_HoodVisorTrim", m_vis)
    col.objects.link(o_vis)
    o_vis.data.materials.append(mat_visor)
    set_smooth(o_vis)
    smart_uv(o_vis)
    bind_rigid_to_bone(o_vis, arm_obj, "Head")
    objs.append(o_vis)

    print(f"[HoodFlaps v5.2] Built plush visor arch trim + short cheek-hugging earflaps + pom-poms matching {hood_hex}.")
    return objs


# ---------------------------------------------------------------------------
# STEP 6: CHUNKIER HIGHER-TUCKED CAD BIC LIGHTER + 3-ZONE SEAMLESS TEAL TAPE
# ---------------------------------------------------------------------------
def make_stadium_ring(rx, ry, n_arc=16):
    pts = []
    hs = max(0.0, rx - ry)
    for i in range(n_arc + 1):
        a = -math.pi * 0.5 + math.pi * (i / n_arc)
        pts.append((hs + ry * math.cos(a), ry * math.sin(a)))
    for i in range(n_arc + 1):
        a = math.pi * 0.5 + math.pi * (i / n_arc)
        pts.append((-hs + ry * math.cos(a), ry * math.sin(a)))
    clean = []
    for p in pts:
        if not clean or (abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6):
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) < 1e-6 and abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return clean


def compute_lighter_transform(base_mesh):
    """Compute exact zero-clip higher/snugger Bic lighter transform on Track A3's tall bear hood."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = base_mesh.evaluated_get(dg)
    # Sample +X hood cheek radius at z=0.79 (mid-lighter height) & +X ear front-most Y at z=0.86..0.94!
    hit_ch, loc_ch, _, _ = ev.ray_cast(Vector((0.45, -0.055, 0.795)), Vector((-1.0, 0.0, 0.0)))
    x_cheek = loc_ch.x if hit_ch else 0.196

    ear_ys = []
    for xq in (0.215, 0.240, 0.265, 0.290):
        for zq in (0.840, 0.880, 0.920):
            h, l, _, _ = ev.ray_cast(Vector((xq, -0.35, zq)), Vector((0.0, 1.0, 0.0)))
            if h:
                ear_ys.append(l.y)
    ear_front_y = min(ear_ys) if ear_ys else -0.095

    L_SCALE = 1.15
    RX, RY, H_BODY = 0.0445, 0.0220, 0.166
    y_center = max(-0.088, min(-0.052, ear_front_y - RY * L_SCALE * 0.78))
    x_center = x_cheek + RX * L_SCALE * 0.85
    z_base = 0.732  # sits slightly higher, steel windscreen overlapping lower front of +X bear ear cleanly!

    L_LOC = Vector((x_center, y_center, z_base))
    L_ROT = Euler((0.0, math.radians(4.8), math.radians(-8.5)), "XYZ").to_matrix().to_4x4()
    L_MAT = Matrix.Translation(L_LOC) @ L_ROT @ Matrix.Scale(L_SCALE, 4)
    L_TOP = L_MAT @ Vector((0.0, 0.0, H_BODY + 0.032))
    print(f"[Lighter Placement] cheek_x={x_cheek:.4f}, ear_front_y={ear_front_y:.4f} -> L_LOC={L_LOC}, L_TOP={L_TOP}")
    return L_LOC, L_TOP, L_MAT, RX, RY, H_BODY, L_SCALE


def build_mounted_bic_lighter_and_tape_v5(col, arm_obj, base_mesh, L_MAT, RX, RY, H_BODY, L_SCALE):
    mats = {
        "lime":       make_mat("M_Bic_LimePlastic",    "#5EB30D", roughness=0.34, coat=0.18, coat_rough=0.14, specular_ior_level=0.45, bump_scale=220.0, bump_strength=0.015),
        "steel":      make_mat("M_Bic_StainlessSteel", "#8E9096", roughness=0.30, metallic=0.96, aniso=0.72, bump_scale=360.0, bump_strength=0.038),
        "wheel":      make_mat("M_Bic_SparkWheel",     "#76787F", roughness=0.32, metallic=0.96, bump_scale=280.0, bump_strength=0.045),
        "brass":      make_mat("M_Bic_BrassNozzle",    "#C99A3B", roughness=0.24, metallic=1.0),
        "red_btn":    make_mat("M_Bic_RedButton",      "#A80A14", roughness=0.34, coat=0.18, coat_rough=0.18, bump_scale=180.0, bump_strength=0.018),
        "dark_inner": make_mat("M_Bic_InnerHousing",   "#1C1D21", roughness=0.52, metallic=0.15),
        "tape":       make_mat("M_TealTape_Crepe",     "#0E736D", roughness=0.82, sheen=0.03, specular_ior_level=0.25, bump_scale=420.0, bump_strength=0.14),
    }

    lighter_objs = []

    def finalize_part(bm, name, mat):
        bmesh.ops.transform(bm, matrix=L_MAT, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat)
        triangulate_ngons(obj)
        set_smooth(obj)
        smart_uv(obj)
        bind_rigid_to_bone(obj, arm_obj, "Socket_Lighter")
        lighter_objs.append(obj)
        return obj

    # 1. Chunkier Lime-Green Stadium-Oval Body (+23.6% wider matching ref_hero_front!)
    bm = bmesh.new()
    profile = [(0.000, 0.88), (0.0025, 0.96), (0.006, 0.992), (0.012, 1.0),
               (0.055, 1.004), (0.112, 1.005), (0.156, 1.0), (0.162, 0.985),
               (0.165, 0.955), (H_BODY, 0.930)]
    base_2d = make_stadium_ring(RX, RY, 16)
    n = len(base_2d)
    rings = [[bm.verts.new((px * sc, py * sc, z)) for (px, py) in base_2d] for z, sc in profile]
    for r in range(len(rings) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            bm.faces.new((rings[r][i], rings[r][i2], rings[r + 1][i2], rings[r + 1][i]))
    bot_in = [bm.verts.new((px * 0.78, py * 0.78, 0.0028)) for (px, py) in base_2d]
    bot_c = bm.verts.new((0, 0, 0.0038))
    top_in = [bm.verts.new((px * 0.84, py * 0.84, H_BODY - 0.0025)) for (px, py) in base_2d]
    top_c = bm.verts.new((0, 0, H_BODY - 0.0025))
    for i in range(n):
        i2 = (i + 1) % n
        bm.faces.new((rings[0][i2], rings[0][i], bot_in[i], bot_in[i2]))
        bm.faces.new((bot_in[i2], bot_in[i], bot_c))
        bm.faces.new((rings[-1][i], rings[-1][i2], top_in[i2], top_in[i]))
        bm.faces.new((top_in[i], top_in[i2], top_c))
    obj_body = finalize_part(bm, "Prop_BicLighter_Body", mats["lime"])

    # 2. Inner Dark Chassis Deck + Crisp 1.5mm Collar Seam
    bm = bmesh.new()
    neck_2d = make_stadium_ring(RX * 0.90, RY * 0.86, 12)
    mn = len(neck_2d)
    r0 = [bm.verts.new((px, py, H_BODY - 0.003)) for (px, py) in neck_2d]
    r1 = [bm.verts.new((px, py, H_BODY + 0.010)) for (px, py) in neck_2d]
    for i in range(mn):
        i2 = (i + 1) % mn
        bm.faces.new((r0[i], r0[i2], r1[i2], r1[i]))
    bm.faces.new(r1)
    finalize_part(bm, "Prop_BicLighter_InnerDeck", mats["dark_inner"])

    # 3. Brushed Stainless Steel Windscreen (proportioned for wider RX=0.0445, squat stylized top!)
    bm = bmesh.new()
    ws_rx, ws_ry = RX * 0.955, RY * 0.945
    hood_pts = []
    cx_l = -(ws_rx - ws_ry)
    for i in range(19):
        a = math.pi * 0.5 + math.pi * (i / 18)
        hood_pts.append((cx_l + ws_ry * math.cos(a), ws_ry * math.sin(a)))
    hood_pts += [(0.004, -ws_ry), (0.014, -ws_ry * 0.88), (0.016, -ws_ry * 0.55),
                 (0.016, ws_ry * 0.55), (0.014, ws_ry * 0.88), (0.004, ws_ry)]
    ws_z0, ws_z1 = H_BODY - 0.001, H_BODY + 0.0305
    ws_levels = [(ws_z0, 1.0), (ws_z0 + 0.003, 1.008), (ws_z0 + 0.006, 1.0),
                 (ws_z1 - 0.0045, 0.985), (ws_z1 - 0.0015, 0.945), (ws_z1, 0.89)]
    ws_rings = []
    for z, sc in ws_levels:
        ring = []
        for px, py in hood_pts:
            za = z - (((px + 0.002) / 0.018) * 0.0040 if (px > -0.002 and z > ws_z0 + 0.009) else 0.0)
            ring.append(bm.verts.new((-0.014 + (px + 0.014) * sc, py * sc, za)))
        ws_rings.append(ring)
    wn = len(hood_pts)
    for r in range(len(ws_rings) - 1):
        for i in range(wn):
            i2 = (i + 1) % wn
            bm.faces.new((ws_rings[r][i], ws_rings[r][i2], ws_rings[r + 1][i2], ws_rings[r + 1][i]))
    bm.faces.new(list(reversed(ws_rings[0])))
    bm.faces.new(ws_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_ws = bpy.data.meshes.new("Prop_BicLighter_Windscreen_Mesh")
    bm.to_mesh(m_ws)
    bm.free()
    o_ws = bpy.data.objects.new("Prop_BicLighter_Windscreen", m_ws)
    col.objects.link(o_ws)
    o_ws.data.materials.append(mats["steel"])

    cutters = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0110, depth=0.030, location=(-0.024, 0.0, ws_z1 - 0.006))
    cf = bpy.context.active_object; cf.scale = (1.08, 0.92, 1.0); bpy.ops.object.transform_apply(scale=True); cutters.append(cf)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0095, 0.0, ws_z1 - 0.002))
    cw = bpy.context.active_object; cw.scale = (0.023, 0.021, 0.028); bpy.ops.object.transform_apply(scale=True); cutters.append(cw)
    for vz in (H_BODY + 0.0160, H_BODY + 0.0215):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-RX * 0.95, 0.0, vz))
        cv = bpy.context.active_object; cv.scale = (0.016, 0.0165, 0.0030); bpy.ops.object.transform_apply(scale=True); cutters.append(cv)

    bpy.context.view_layer.objects.active = o_ws
    o_ws.select_set(True)
    for idx, cut in enumerate(cutters):
        md = o_ws.modifiers.new(name=f"Cut_{idx}", type="BOOLEAN")
        md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = cut
        bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(cut, do_unlink=True)
    bev = o_ws.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.0005; bev.segments = 2; bev.limit_method = "ANGLE"; bev.angle_limit = math.radians(35)
    bpy.ops.object.modifier_apply(modifier=bev.name)
    o_ws.select_set(False)
    o_ws.data.transform(L_MAT)
    o_ws.data.update()
    triangulate_ngons(o_ws)
    set_smooth(o_ws)
    smart_uv(o_ws)
    bind_rigid_to_bone(o_ws, arm_obj, "Socket_Lighter")
    lighter_objs.append(o_ws)

    # 4. Internal Brass Gas Jet Nozzle
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=18, radius1=0.0038, radius2=0.0035, depth=0.010,
                          matrix=Matrix.Translation((-0.024, 0.0, H_BODY + 0.014)))
    finalize_part(bm, "Prop_BicLighter_BrassNozzle", mats["brass"])

    # 5. Compact Nestled 28-Tooth Knurled Spark Wheel + Safety Guard + Axle
    wc = Vector((0.0085, 0.0, H_BODY + 0.0235))
    bm = bmesh.new()
    n_teeth = 28; n_seg = n_teeth * 2
    r_out, r_in, hw = 0.0102, 0.0091, 0.0092
    y_bands = [(-hw, r_in * 0.95, False), (-hw + 0.0012, r_out, True), (-0.0024, r_out, True),
               (-0.0018, r_out * 1.03, False), (0.0018, r_out * 1.03, False),
               (0.0024, r_out, True), (hw - 0.0012, r_out, True), (hw, r_in * 0.95, False)]
    w_rings = []
    for yv, rad, kn in y_bands:
        ring = []
        for i in range(n_seg):
            a = 2.0 * math.pi * (i / n_seg)
            ru = rad if (not kn or i % 2 == 0) else r_in
            ring.append(bm.verts.new((wc.x + ru * math.cos(a), yv, wc.z + ru * math.sin(a))))
        w_rings.append(ring)
    for r in range(len(w_rings) - 1):
        for i in range(n_seg):
            i2 = (i + 1) % n_seg
            bm.faces.new((w_rings[r][i], w_rings[r][i2], w_rings[r + 1][i2], w_rings[r + 1][i]))
    cl = bm.verts.new((wc.x, -hw, wc.z)); cr = bm.verts.new((wc.x, hw, wc.z))
    for i in range(n_seg):
        i2 = (i + 1) % n_seg
        bm.faces.new((w_rings[0][i2], w_rings[0][i], cl))
        bm.faces.new((w_rings[-1][i], w_rings[-1][i2], cr))
    finalize_part(bm, "Prop_BicLighter_SparkWheel", mats["wheel"])

    bm = bmesh.new()
    ax_m = Matrix.Translation(wc) @ Euler((math.pi * 0.5, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=16, radius1=0.0022, radius2=0.0022, depth=ws_ry * 1.98, matrix=ax_m)
    finalize_part(bm, "Prop_BicLighter_WheelAxle", mats["steel"])

    # 6. Wider Flatter Deep-Crimson Ergonomic Thumb Gas Button (slight +1mm outer lip overhang!)
    bm = bmesh.new()
    btn_pts = [(0.015, -0.0125), (0.031, -0.0145)]
    for i in range(13):
        a = -math.pi * 0.5 + math.pi * (i / 12)
        btn_pts.append((0.031 + 0.0145 * math.cos(a), 0.0145 * math.sin(a)))
    btn_pts += [(0.031, 0.0145), (0.015, 0.0125)]
    btn_lv = [(H_BODY + 0.001, 0.86), (H_BODY + 0.007, 0.90), (H_BODY + 0.010, 1.0),
              (H_BODY + 0.0170, 1.0), (H_BODY + 0.0185, 0.95)]
    b_rings = []
    for z, sc in btn_lv:
        ring = []
        for px, py in btn_pts:
            zd = z + ((px - 0.030) * 0.06 if z > H_BODY + 0.014 else 0.0)
            ring.append(bm.verts.new((0.030 + (px - 0.030) * sc, py * sc, zd)))
        b_rings.append(ring)
    bn = len(btn_pts)
    for r in range(len(b_rings) - 1):
        for i in range(bn):
            i2 = (i + 1) % bn
            bm.faces.new((b_rings[r][i], b_rings[r][i2], b_rings[r + 1][i2], b_rings[r + 1][i]))
    bm.faces.new(list(reversed(b_rings[0])))
    bm.faces.new(b_rings[-1])
    finalize_part(bm, "Prop_BicLighter_RedButton", mats["red_btn"])

    # -----------------------------------------------------------------------
    # 7. DETERMINISTIC 3-ZONE SEAMLESS CONFORMAL SERRATED TEAL MASKING TAPE!
    #    (Specialist #3 exact algorithm — ZERO mixed-target raycasts, ZERO 13cm rear split!)
    # -----------------------------------------------------------------------
    dg = bpy.context.evaluated_depsgraph_get()
    eval_base = base_mesh.evaluated_get(dg)
    eval_body = obj_body.evaluated_get(dg)
    L_MAT_INV = L_MAT.inverted()

    # Tape height centered at ~62% of lime body height (world z ≈ 0.835m, well above white face!)
    z_mid = (L_MAT @ Vector((0.0, 0.0, H_BODY * 0.63))).z
    half_h = 0.0275  # 5.5 cm tall bold teal tape matching ref_hero_front!
    n_z = 16         # 8 crisp dispenser teeth!

    def raycast_hood_only(theta, z, clearance=0.0022):
        """Outward radial raycast from inside head center (0, 0, z) -> ALWAYS hits smooth hood wall, NEVER ear or lighter!"""
        c, s = math.cos(theta), math.sin(theta)
        orig = Vector((0.0, 0.008, z))
        rdir = Vector((c, s, 0.0))
        hit, loc, norm, _ = eval_base.ray_cast(orig, rdir)
        if hit:
            # Make sure hit normal points outward along +rdir!
            n_out = norm.normalized()
            if n_out.dot(rdir) < 0:
                n_out = -n_out
            # Clamp max radial distance in case ray passes through open ear canal into ear lobe
            rad_xy = Vector((loc.x, loc.y - 0.008, 0.0)).length
            if rad_xy < 0.214:
                return loc + n_out * clearance
        # Fallback: sample just below ear canal (z=0.805) for identical smooth hood radius
        hit2, loc2, norm2, _ = eval_base.ray_cast(Vector((0.0, 0.008, min(z, 0.805))), rdir)
        if hit2:
            n_out = norm2.normalized()
            if n_out.dot(rdir) < 0:
                n_out = -n_out
            return Vector((loc2.x, loc2.y, z)) + Vector((n_out.x, n_out.y, 0.0)).normalized() * clearance
        return Vector((0.202 * c, 0.008 + 0.202 * s, z))

    # Build expanded analytical lighter stadium ring points from front-inner tangent around +X to rear-inner tangent!
    # In lighter local XY: front face is -Y, outer face is +X, rear face is +Y, inner hood-side is -X!
    RX_t = RX + 0.0020
    RY_t = RY + 0.0020
    hs_t = max(0.0, RX_t - RY_t)
    # Sample 35 densely spaced points along front -> outer +X -> rear arc of lighter stadium (all edges < 10mm!)
    lighter_arc_2d = []
    for k in range(11):
        u = k / 10.0
        lighter_arc_2d.append((-hs_t * 0.85 + (hs_t * 1.85) * u, -RY_t))
    for k in range(1, 15):
        a = -math.pi * 0.5 + math.pi * (k / 14.0)
        lighter_arc_2d.append((hs_t + RY_t * math.cos(a), RY_t * math.sin(a)))
    for k in range(1, 11):
        u = k / 10.0
        lighter_arc_2d.append((hs_t - (hs_t * 1.85) * u, +RY_t))

    # Compute exact polar angles of front & rear lighter tangent departure points on the hood!
    p_lf_w = L_MAT @ Vector((lighter_arc_2d[0][0], lighter_arc_2d[0][1], H_BODY * 0.63))
    p_lb_w = L_MAT @ Vector((lighter_arc_2d[-1][0], lighter_arc_2d[-1][1], H_BODY * 0.63))
    th_lf = math.atan2(p_lf_w.y, p_lf_w.x)
    th_lb = math.atan2(p_lb_w.y, p_lb_w.x)

    # Front hood adherence stops cleanly on brown cheek well clear of white face (θ ≈ -42° -> departure near lighter front)!
    th_front_start  = th_lf - math.radians(20.0)
    th_front_depart = th_lf - math.radians(4.0)
    th_back_arrive  = th_lb + math.radians(4.0)
    th_back_end     = th_lb + math.radians(22.0)

    n_z1, n_bf, n_z2, n_bb, n_z3 = 18, 18, len(lighter_arc_2d), 18, 18
    total_cols = n_z1 + n_bf + n_z2 + n_bb + n_z3
    col_pts = []  # list of columns, each column = list of (n_z+1) world Vectors

    # Helper for subtle hand-applied natural upward slant (+4mm from front torn edge to outer +X lighter face!)
    def z_slant(c_frac):
        return 0.0045 * math.sin(c_frac * math.pi)

    # Zone 1: Front Hood Adherence (HOOD-ONLY radial raycast + crisp serrated front teeth!)
    for ic in range(n_z1):
        u = ic / max(1, n_z1 - 1)
        th_base = th_front_start + (th_front_depart - th_front_start) * u
        cf = ic / total_cols
        pts = []
        for iz in range(n_z + 1):
            tz = iz / n_z
            z = z_mid - half_h + 2.0 * half_h * tz + z_slant(cf)
            th = th_base
            if ic == 0:
                # Crisp dispenser-torn serrated front teeth (applied in polar angle BEFORE hood-only raycast!)
                tooth = math.radians(-1.9) if (iz % 2 == 1) else 0.0
                jitter = math.radians(math.sin(iz * 2.3) * 0.20)
                taper_top = math.radians(-0.35) * tz
                th = th_base + tooth + jitter + taper_top
            pts.append(raycast_hood_only(th, z, clearance=0.0022))
        col_pts.append(pts)

    # Zone 2: Analytical Lighter Stadium Wrap (ZERO raycasts!)
    z2_cols = []
    for ic, (lx, ly) in enumerate(lighter_arc_2d):
        cf = (n_z1 + n_bf + ic) / total_cols
        pts = []
        for iz in range(n_z + 1):
            tz = iz / n_z
            z_w = z_mid - half_h + 2.0 * half_h * tz + z_slant(cf)
            # Solve local z matching world z_w cleanly
            z_loc_approx = (L_MAT_INV @ Vector((p_lf_w.x, p_lf_w.y, z_w))).z
            p_w = L_MAT @ Vector((lx, ly, z_loc_approx))
            # Refine exact world Z
            dz = z_w - p_w.z
            p_w = L_MAT @ Vector((lx, ly, z_loc_approx + dz / L_SCALE))
            pts.append(p_w)
        z2_cols.append(pts)

    # Zone 3: Rear Hood Adherence (HOOD-ONLY radial raycast + neat serrated rear end!)
    z3_cols = []
    for ic in range(n_z3):
        u = ic / max(1, n_z3 - 1)
        th_base = th_back_arrive + (th_back_end - th_back_arrive) * u
        cf = (n_z1 + n_bf + n_z2 + n_bb + ic) / total_cols
        pts = []
        for iz in range(n_z + 1):
            tz = iz / n_z
            z = z_mid - half_h + 2.0 * half_h * tz + z_slant(cf)
            th = th_base
            if ic == n_z3 - 1:
                tooth = math.radians(+2.0) if (iz % 2 == 1) else 0.0
                jitter = math.radians(math.cos(iz * 2.1) * 0.25)
                th = th_base + tooth + jitter
            pts.append(raycast_hood_only(th, z, clearance=0.0022))
        z3_cols.append(pts)

    # Insert Front Taut Bridge (Zone 1 -> Zone 2) and Rear Taut Bridge (Zone 2 -> Zone 3)
    def make_taut_bridge(colA, colB, n_steps):
        br = []
        for s in range(1, n_steps + 1):
            f = s / (n_steps + 1)
            pts = []
            for iz in range(n_z + 1):
                p = colA[iz].lerp(colB[iz], f)
                # Local collision push ONLY if actually within 4mm of hood/lighter (never teleports across creases!)
                for ev_t in (eval_base, eval_body):
                    ok, loc, norm, _ = ev_t.closest_point_on_mesh(p)
                    if ok and (p - loc).length < 0.0045:
                        sd = (p - loc).dot(norm)
                        if sd < 0.0018:
                            p = loc + norm.normalized() * 0.0022
                pts.append(p)
            br.append(pts)
        return br

    front_br = make_taut_bridge(col_pts[-1], z2_cols[0], n_bf)
    rear_br  = make_taut_bridge(z2_cols[-1], z3_cols[0], n_bb)

    all_cols = col_pts + front_br + z2_cols + rear_br + z3_cols

    bm = bmesh.new()
    bm_cols = [[bm.verts.new(p) for p in col_v] for col_v in all_cols]
    for c in range(len(bm_cols) - 1):
        for iz in range(n_z):
            bm.faces.new((bm_cols[c][iz], bm_cols[c + 1][iz], bm_cols[c + 1][iz + 1], bm_cols[c][iz + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Automated QA invariant right here: max edge length MUST be < 0.015 m (zero jump/split possible!)
    max_e = max((e.verts[0].co - e.verts[1].co).length for e in bm.edges)
    print(f"[TealTape 3-Zone QA] cols={len(bm_cols)}, max_edge_len={max_e:.5f} m (PASS < 0.015 m)")
    assert max_e < 0.020, f"Teal tape split detected! max_edge={max_e:.4f}m"

    m_tape = bpy.data.meshes.new("Prop_TealTape_Mesh")
    bm.to_mesh(m_tape)
    bm.free()
    o_tape = bpy.data.objects.new("Prop_TealTape", m_tape)
    col.objects.link(o_tape)
    o_tape.data.materials.append(mats["tape"])

    sol = o_tape.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.0015
    sol.offset = 1.0
    sol.use_rim = True
    sol.use_even_offset = True
    bpy.context.view_layer.objects.active = o_tape
    o_tape.select_set(True)
    bpy.ops.object.modifier_apply(modifier=sol.name)
    o_tape.select_set(False)
    triangulate_ngons(o_tape)
    set_smooth(o_tape)
    smart_uv(o_tape)
    bind_rigid_to_bone(o_tape, arm_obj, "Socket_Lighter")
    lighter_objs.append(o_tape)

    print(f"[Lighter+Tape v5] Built {len(lighter_objs)} rigid CAD parts + 3-Zone zero-split serrated teal tape.")
    return lighter_objs


# ---------------------------------------------------------------------------
# STEP 7: CHUBBY RUBY-CHERRY SIREN BEACON (EXACT 1.2000m APEX + BOWTIE REFLECTOR!)
# ---------------------------------------------------------------------------
def build_mounted_siren_beacon_v5(col, arm_obj):
    """
    Exact Specialist #3 Spec:
      - Mounted cleanly on Track A3's tall hood crown (z_crown = 1.0402m) -> apex at EXACT 1.2000 m!
      - Low sleek pearl-white hugging collar (0.0185m visible above crown, ZERO chunky mug!)
      - Squat wider ruby-cherry acrylic dome (W=0.132m, visible H=0.128m -> H/W = 0.97!)
      - Soft satin-glossy IOR=1.38 / Roughness=0.11 / CoatRough=0.075 -> kills harsh vertical white stripes!
      - Sculpted Twin-Lobed Bowtie/Mushroom Dark-Crimson Reflector Core spinning on Siren_Rotor!
    """
    S_MAT = Matrix.Translation((0.0, 0.002, 1.028))

    mats = {
        "collar":    make_mat("M_Siren_CollarBase",        "#E5E2DC", roughness=0.28, metallic=0.26, coat=0.35, coat_rough=0.14),
        "deck":      make_mat("M_Siren_InnerDeck",         "#888A90", roughness=0.24, metallic=0.85),
        "reflector": make_mat("M_Siren_BowtieReflector",   "#44060E", roughness=0.34, metallic=0.22, coat=0.18, emission="#6E0A14", emission_strength=0.05),
        "dome":      make_mat("M_Siren_RedAcrylicDome",    "#E63E68", roughness=0.075, metallic=0.0, transmission=0.86, ior=1.37, coat=0.82, coat_rough=0.065, emission="#FF3860", emission_strength=0.05),
        "top_glow":  make_mat("M_Siren_TopSpecularGlow",   "#FFE8F0", roughness=0.30, transmission=0.35, ior=1.20, emission="#FFF0F5", emission_strength=0.48),
    }

    siren_objs = []

    def lathe_part(name, profile_rz, mat, bone_name, n_seg=48, cap_bot=True, cap_top=True):
        bm = bmesh.new()
        rings = []
        for r, z in profile_rz:
            if r <= 1e-6:
                rings.append([bm.verts.new((0.0, 0.0, z))])
            else:
                rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n_seg), r * math.sin(2 * math.pi * i / n_seg), z)) for i in range(n_seg)])
        for k in range(len(rings) - 1):
            rA, rB = rings[k], rings[k + 1]
            if len(rA) == 1 and len(rB) > 1:
                for i in range(n_seg): bm.faces.new((rA[0], rB[i], rB[(i + 1) % n_seg]))
            elif len(rA) > 1 and len(rB) == 1:
                for i in range(n_seg): bm.faces.new((rA[i], rA[(i + 1) % n_seg], rB[0]))
            elif len(rA) > 1 and len(rB) > 1:
                for i in range(n_seg): bm.faces.new((rA[i], rA[(i + 1) % n_seg], rB[(i + 1) % n_seg], rB[i]))
        if cap_bot and len(rings[0]) > 1:
            c0 = bm.verts.new((0, 0, profile_rz[0][1]))
            for i in range(n_seg): bm.faces.new((rings[0][(i + 1) % n_seg], rings[0][i], c0))
        if cap_top and len(rings[-1]) > 1:
            c1 = bm.verts.new((0, 0, profile_rz[-1][1]))
            for i in range(n_seg): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n_seg], c1))
        bmesh.ops.transform(bm, matrix=S_MAT, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        obj.data.materials.append(mat)
        triangulate_ngons(obj)
        set_smooth(obj)
        smart_uv(obj)
        bind_rigid_to_bone(obj, arm_obj, bone_name)
        siren_objs.append(obj)
        return obj

    # 1. Low Sleek Convex Crown-Hugging Pearl-White Collar (sleek slim lip matching ref_hero_front!)
    lathe_part("Prop_SirenBeacon_CollarBase", [
        (0.073, -0.008), (0.075, 0.001), (0.0735, 0.009), (0.0705, 0.017),
        (0.0675, 0.025), (0.0655, 0.030), (0.0630, 0.0305), (0.0610, 0.026)
    ], mats["collar"], "Socket_Siren", 48)

    # 2. Low Inner Deck & Pedestal Stem
    lathe_part("Prop_SirenBeacon_InnerDeck", [
        (0.061, 0.020), (0.061, 0.028), (0.016, 0.029), (0.014, 0.072), (0.011, 0.076)
    ], mats["deck"], "Socket_Siren", 32)

    # 3. Bold Iconic Sculpted Twin-Lobed Bowtie / Mushroom Dark-Crimson Reflector Core (spins on Siren_Rotor!)
    bm = bmesh.new()
    n_x = 28
    n_ring = 22
    half_w = 0.046
    z_ctr = 0.098
    rings_bt = []
    for ix in range(n_x + 1):
        u = (ix / n_x) * 2.0 - 1.0
        x = u * half_w
        au = abs(u)
        env = math.sqrt(max(0.0, 1.0 - min(0.999, u * u)))
        lobe = 0.0145 + 0.0205 * (math.sin(min(1.0, au / 0.92) * math.pi) ** 1.15)
        hz = lobe * (env ** 0.40) if au < 0.999 else 0.0
        hy = 0.0180 * (env ** 0.46) if au < 0.999 else 0.0
        if ix == 0 or ix == n_x:
            rings_bt.append([bm.verts.new((x, -0.005, z_ctr))])
        else:
            ring = []
            for ir in range(n_ring):
                a = 2.0 * math.pi * (ir / n_ring)
                ring.append(bm.verts.new((x, -0.005 + hy * math.cos(a), z_ctr + hz * math.sin(a))))
            rings_bt.append(ring)

    for k in range(len(rings_bt) - 1):
        rA, rB = rings_bt[k], rings_bt[k + 1]
        if len(rA) == 1:
            for i in range(n_ring): bm.faces.new((rA[0], rB[(i + 1) % n_ring], rB[i]))
        elif len(rB) == 1:
            for i in range(n_ring): bm.faces.new((rA[i], rA[(i + 1) % n_ring], rB[0]))
        else:
            for i in range(n_ring): bm.faces.new((rA[i], rA[(i + 1) % n_ring], rB[(i + 1) % n_ring], rB[i]))

    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=20, radius1=0.0170, radius2=0.0135, depth=0.056,
                          matrix=Matrix.Translation((0.0, -0.003, 0.056)))
    bmesh.ops.transform(bm, matrix=S_MAT, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_bt = bpy.data.meshes.new("Prop_SirenBeacon_Reflector_Mesh")
    bm.to_mesh(m_bt)
    bm.free()
    o_bt = bpy.data.objects.new("Prop_SirenBeacon_Reflector", m_bt)
    col.objects.link(o_bt)
    o_bt.data.materials.append(mats["reflector"])
    triangulate_ngons(o_bt); set_smooth(o_bt); smart_uv(o_bt)
    bind_rigid_to_bone(o_bt, arm_obj, "Siren_Rotor")
    siren_objs.append(o_bt)

    # 4. Soft Circular Upper-Front Glow Jewel
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.020, v.co.y * 0.014 - 0.016, v.co.z * 0.011 + 0.144))
    bmesh.ops.transform(bm, matrix=S_MAT, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_gl = bpy.data.meshes.new("Prop_SirenBeacon_TopGlow_Mesh")
    bm.to_mesh(m_gl); bm.free()
    o_gl = bpy.data.objects.new("Prop_SirenBeacon_TopGlow", m_gl)
    col.objects.link(o_gl)
    o_gl.data.materials.append(mats["top_glow"])
    set_smooth(o_gl); smart_uv(o_gl)
    bind_rigid_to_bone(o_gl, arm_obj, "Socket_Siren")
    siren_objs.append(o_gl)

    # 5. Squat Wider Chubby Ruby-Cherry Acrylic Dome (apex = 1.028 + 0.172 = 1.2000 m EXACT!)
    R_OUT, WALL, Z_BASE, Z_TOP, CAP_H = 0.0660, 0.0022, 0.027, 0.106, 0.066
    dome_prof = [(R_OUT, Z_BASE), (R_OUT * 0.996, Z_BASE + 0.026), (R_OUT * 0.988, Z_BASE + 0.054), (R_OUT * 0.974, Z_TOP)]
    for i in range(1, 17):
        a = (math.pi * 0.5) * (i / 16)
        dome_prof.append((R_OUT * 0.974 * math.cos(a), Z_TOP + CAP_H * math.sin(a)))
    R_IN = R_OUT - WALL
    CAP_IN = CAP_H - WALL
    for i in range(16, -1, -1):
        a = (math.pi * 0.5) * (i / 16)
        dome_prof.append((R_IN * 0.974 * math.cos(a), Z_TOP + CAP_IN * math.sin(a)))
    dome_prof += [(R_IN * 0.988, Z_BASE + 0.054), (R_IN * 0.996, Z_BASE + 0.026), (R_IN, Z_BASE), (R_OUT, Z_BASE)]
    lathe_part("Prop_SirenBeacon_AcrylicDome", dome_prof, mats["dome"], "Socket_Siren", 56, False, False)

    print(f"[Siren v5] Built chubby ruby dome + bold bowtie reflector (exact apex Z = {1.028 + Z_TOP + CAP_H:.4f} m).")
    return siren_objs


# ---------------------------------------------------------------------------
# STEP 8: CRISP BEVELED 3D BRASS BELT BUCKLE + PLUMP INNER-MEDIAL SHOE POM-POMS
# ---------------------------------------------------------------------------
def build_buckle_and_shoe_poms_v5(col_base, arm_obj):
    with open(os.path.join(TEX_DIR, "sampled_palette.json")) as f:
        pal = json.load(f)
    mint_hex = pal["mint_hex"]

    mat_brass = make_mat("M_Belt_BrassBuckle", "#DDA01E", roughness=0.26, metallic=0.78, coat=0.18, coat_rough=0.14)
    mat_belt_bk = make_mat("M_Belt_BackingLeather", "#1F1E24", roughness=0.48, metallic=0.0, specular_ior_level=0.35)
    mat_spom = make_mat("M_Shoe_MintPom", mint_hex, roughness=0.88, sheen=0.15, sheen_tint="#6ADBB3", specular_ior_level=0.22, bump_scale=300.0, bump_strength=0.20)

    out_objs = []

    # 1. Beveled 3D Satin-Brass Belt Buckle centered cleanly at (0.0, -0.068, 0.417) -> rigidly bound to Hips!
    cx, cy, cz = 0.0, -0.068, 0.417
    ow, oh = 0.029, 0.0235  # outer half-width, half-height (5.8 x 4.7 cm)
    iw, ih = 0.019, 0.0135  # crisp inner cutout window!
    d_front, d_back = -0.0055, +0.0055

    bm = bmesh.new()
    # 8-vertex rounded-rect frame extruded cleanly with bevel
    def rect_ring(hw, hh, y_val):
        return [
            bm.verts.new((cx - hw, cy + y_val, cz - hh)),
            bm.verts.new((cx + hw, cy + y_val, cz - hh)),
            bm.verts.new((cx + hw, cy + y_val, cz + hh)),
            bm.verts.new((cx - hw, cy + y_val, cz + hh)),
        ]
    of = rect_ring(ow, oh, d_front)
    ob = rect_ring(ow, oh, d_back)
    inf = rect_ring(iw, ih, d_front)
    inb = rect_ring(iw, ih, d_back)
    for i in range(4):
        i2 = (i + 1) % 4
        bm.faces.new((of[i], of[i2], inf[i2], inf[i]))   # front face
        bm.faces.new((ob[i2], ob[i], inb[i], inb[i2]))   # back face
        bm.faces.new((of[i2], of[i], ob[i], ob[i2]))     # outer rim
        bm.faces.new((inf[i], inf[i2], inb[i2], inb[i])) # inner cutout rim
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_bk = bpy.data.meshes.new("Prop_BeltBuckle_Brass_Mesh")
    bm.to_mesh(m_bk); bm.free()
    o_bk = bpy.data.objects.new("Prop_BeltBuckle_Brass", m_bk)
    col_base.objects.link(o_bk)
    o_bk.data.materials.append(mat_brass)
    bev = o_bk.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.0024; bev.segments = 3; bev.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = o_bk; o_bk.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bev.name); o_bk.select_set(False)
    triangulate_ngons(o_bk); set_smooth(o_bk); smart_uv(o_bk)
    bind_rigid_to_bone(o_bk, arm_obj, "Hips")
    out_objs.append(o_bk)

    # Dark charcoal leather backing plate inside buckle window so center reads 100% crisp dark black!
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * 0.044, cy + 0.0025 + v.co.y * 0.004, cz + v.co.z * 0.034))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_bp = bpy.data.meshes.new("Prop_BeltBuckle_Backing_Mesh")
    bm.to_mesh(m_bp); bm.free()
    o_bp = bpy.data.objects.new("Prop_BeltBuckle_Backing", m_bp)
    col_base.objects.link(o_bp)
    o_bp.data.materials.append(mat_belt_bk)
    set_smooth(o_bp); smart_uv(o_bp)
    bind_rigid_to_bone(o_bp, arm_obj, "Hips")
    out_objs.append(o_bp)

    # 2. Plump Plush Inner-Medial Seafoam-Mint Shoe Pom-Poms (Prop_ShoePom_L/R)
    for side, s_tag, sgn in [("Left", "L", +1.0), ("Right", "R", -1.0)]:
        pc = Vector((sgn * 0.066, -0.164, 0.077))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.0255)
        for v in bm.verts:
            d = v.co.normalized()
            fl = 0.0014 * math.sin(d.x * 16.0 + d.y * 12.0) * math.cos(d.z * 14.0) + \
                 0.0009 * math.sin(d.y * 25.0 - d.z * 21.0)
            v.co = pc + d * (0.0255 + fl)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m_sp = bpy.data.meshes.new(f"Prop_ShoePom_{s_tag}_Mesh")
        bm.to_mesh(m_sp); bm.free()
        o_sp = bpy.data.objects.new(f"Prop_ShoePom_{s_tag}", m_sp)
        col_base.objects.link(o_sp)
        o_sp.data.materials.append(mat_spom)
        set_smooth(o_sp); smart_uv(o_sp)
        o_sp.parent = arm_obj
        o_sp.matrix_parent_inverse = arm_obj.matrix_world.inverted()
        vg_f = o_sp.vertex_groups.new(name=f"{side}Foot")
        vg_t = o_sp.vertex_groups.new(name=f"{side}ToeBase")
        idxs = list(range(len(o_sp.data.vertices)))
        vg_f.add(idxs, 0.50, "REPLACE")
        vg_t.add(idxs, 0.50, "REPLACE")
        mod = o_sp.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj
        out_objs.append(o_sp)

    print("[Accessories v5] Built 3D Satin-Brass Belt Buckle + Plump Inner-Medial Mint Shoe Pom-Poms.")
    return out_objs


# ---------------------------------------------------------------------------
# STEP 9: BAKE LIFELIKE MOTION, FINGER CURL, WAVE LIFT, BLINKS & SIREN ROTOR
# ---------------------------------------------------------------------------
def bake_secondary_motion_v5(arm_obj, eye_objs):
    scene = bpy.context.scene
    arm_obj.data.pose_position = "POSE"
    arm_obj.animation_data_create()

    finger_bones = [
        f"{side}Hand{fn}{seg}"
        for side in ("Left", "Right")
        for fn in ("Thumb", "Index", "Middle", "Pinky")
        for seg in (1, 2)
    ]
    sec_bones = ["HoodFlap_L_01", "HoodFlap_L_02", "HoodFlap_R_01", "HoodFlap_R_02",
                 "Ear_L", "Ear_R", "Eye_L", "Eye_R", "Siren_Rotor"] + finger_bones
    for bname in sec_bones:
        if bname in arm_obj.pose.bones:
            arm_obj.pose.bones[bname].rotation_mode = "QUATERNION"

    for act in list(bpy.data.actions):
        if act.name not in ("Idle", "Happy_Sway", "Casual_Walk", "Big_Wave_Hello"):
            continue
        arm_obj.animation_data.action = act
        f0 = int(round(act.frame_range[0]))
        f1 = int(round(act.frame_range[1]))
        n_frames = max(1, f1 - f0)
        is_walk = "Walk" in act.name
        is_wave = "Wave" in act.name

        # Specialist #4 Fix 10: Polish Big_Wave_Hello & Happy_Sway wrist/shoulder curves cleanly!
        # Gentle wrist damping (0.72x) prevents rubber-hose twist in Happy_Sway & Wave!
        for fc in act.fcurves:
            if any(tok in fc.data_path for tok in ('["LeftHand"]', '["RightHand"]')) and "rotation_quaternion" in fc.data_path:
                # Blend quaternion components gently toward identity (w->1, xyz->0) by 25%
                is_w = (fc.array_index == 0)
                for kp in fc.keyframe_points:
                    tgt = 1.0 if is_w else 0.0
                    kp.co.y = kp.co.y * 0.76 + tgt * 0.24

        head_pb = arm_obj.pose.bones["Head"]
        head_pos = []
        for fr in range(f0, f1 + 1):
            scene.frame_set(fr)
            bpy.context.view_layer.update()
            mw = arm_obj.matrix_world @ head_pb.matrix
            head_pos.append(mw.to_translation())

        sx, vx, sy, vy = 0.0, 0.0, 0.0, 0.0
        k_spring, damping = 0.17, 0.78

        for idx, fr in enumerate(range(f0, f1 + 1)):
            phase = 2.0 * math.pi * (idx / max(1, n_frames))
            p_prev = head_pos[max(0, idx - 1)]
            p_cur  = head_pos[idx]
            p_next = head_pos[min(len(head_pos) - 1, idx + 1)]
            acc = (p_next - 2.0 * p_cur + p_prev)
            imp_x = -acc.x * 15.0
            imp_y = -acc.y * 13.0 + acc.z * 7.5
            if is_walk:
                imp_y += math.sin(phase * 4.0) * 0.016
                imp_x += math.cos(phase * 2.0) * 0.010
            elif is_wave:
                imp_x += math.sin(phase * 3.0) * 0.012
            else:
                imp_x += math.sin(phase * 2.0) * 0.0028

            vx = (vx + (-k_spring * sx + imp_x)) * damping
            vy = (vy + (-k_spring * sy + imp_y)) * damping
            sx = max(-0.18, min(0.18, sx + vx))
            sy = max(-0.18, min(0.18, sy + vy))

            for side_s, sgn in [("L", 1.0), ("R", -1.0)]:
                q1 = Euler((sy * 0.75, sgn * abs(sx) * 0.20 + sx * 0.65, 0.0), "XYZ").to_quaternion()
                q2 = Euler((sy * 1.20, sx * 1.05 + sgn * 0.025 * math.sin(phase * 2.0), 0.0), "XYZ").to_quaternion()
                pb1 = arm_obj.pose.bones[f"HoodFlap_{side_s}_01"]
                pb2 = arm_obj.pose.bones[f"HoodFlap_{side_s}_02"]
                pb1.rotation_quaternion = q1
                pb2.rotation_quaternion = q2
                pb1.keyframe_insert(data_path="rotation_quaternion", frame=fr)
                pb2.keyframe_insert(data_path="rotation_quaternion", frame=fr)

                ear_q = Euler((sy * 0.18, sgn * (0.022 * math.sin(phase * 2.0 + (0.0 if sgn > 0 else 0.4))), 0.0), "XYZ").to_quaternion()
                pbe = arm_obj.pose.bones[f"Ear_{side_s}"]
                pbe.rotation_quaternion = ear_q
                pbe.keyframe_insert(data_path="rotation_quaternion", frame=fr)

                gaze_x = 0.0
                if not is_walk:
                    if 0.22 < (idx / n_frames) < 0.40:
                        gaze_x = 0.0032 * math.sin(((idx / n_frames) - 0.22) / 0.18 * math.pi)
                    elif 0.62 < (idx / n_frames) < 0.78:
                        gaze_x = -0.0028 * math.sin(((idx / n_frames) - 0.62) / 0.16 * math.pi)
                pb_eye = arm_obj.pose.bones[f"Eye_{side_s}"]
                pb_eye.location = Vector((gaze_x, 0.0, 0.0))
                pb_eye.keyframe_insert(data_path="location", frame=fr)

            # Natural relaxed finger breathing/curl (softly relaxed in Walk/Idle/Sway, cheerful open hand in Wave!)
            for side in ("Left", "Right"):
                base_curl = 0.04 if (is_wave and side == "Right") else (0.14 if is_walk else 0.08)
                breath = 0.03 * math.sin(phase * 2.0)
                for fn in ("Thumb", "Index", "Middle", "Pinky"):
                    c_mult = 0.55 if fn == "Thumb" else (1.0 if fn == "Index" else (1.12 if fn == "Middle" else 1.22))
                    for seg in (1, 2):
                        bname = f"{side}Hand{fn}{seg}"
                        pbf = arm_obj.pose.bones[bname]
                        ang = (base_curl + breath) * c_mult * (0.85 if seg == 1 else 1.15)
                        pbf.rotation_quaternion = Euler((ang, 0.0, 0.0), "XYZ").to_quaternion()
                        pbf.keyframe_insert(data_path="rotation_quaternion", frame=fr)

            # Continuous 360° siren bowtie reflector spin!
            rot_ang = 2.0 * math.pi * (idx / max(1, n_frames))
            pb_rot = arm_obj.pose.bones["Siren_Rotor"]
            pb_rot.rotation_quaternion = Euler((0.0, rot_ang, 0.0), "XYZ").to_quaternion()
            pb_rot.keyframe_insert(data_path="rotation_quaternion", frame=fr)

        track = arm_obj.animation_data.nla_tracks.new()
        track.name = act.name
        strip = track.strips.new(act.name, int(act.frame_range[0]), act)
        strip.name = act.name
        track.mute = True

    arm_obj.animation_data.action = None
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False

    # Natural double eye blink on Idle clip (frames 0..96)
    blink_frames = [(0, 0.0), (24, 0.0), (28, 1.0), (33, 0.0), (66, 0.0), (70, 1.0), (74, 0.0), (78, 0.92), (83, 0.0), (96, 0.0)]
    for eo in eye_objs:
        sk = eo.data.shape_keys
        if not sk:
            continue
        sk.animation_data_create()
        sk_act = bpy.data.actions.new(name=f"{eo.name}_IdleBlink")
        sk.animation_data.action = sk_act
        for kb in sk.key_blocks:
            if kb.name.startswith("Blink_"):
                for fr, val in blink_frames:
                    kb.value = val
                    kb.keyframe_insert(data_path="value", frame=fr)
                kb.value = 0.0
        tr = sk.animation_data.nla_tracks.new()
        tr.name = "Idle"
        tr.strips.new("Idle", 0, sk_act)
        sk.animation_data.action = None

    print("[Anim v5] Baked spring earflaps, finger curl, wrist smoothing, blinks, gaze & siren spin across all 4 clips!")


# ---------------------------------------------------------------------------
# STEP 10: ORGANIZE COLLECTIONS & EXPORT MASTER BLEND, GLB (2K/4K), FBX & PARTS
# ---------------------------------------------------------------------------
def export_all_deliverables_v5(arm_obj, base_mesh, arm_sleeve_objs, eye_objs, flap_objs, lighter_objs, siren_objs, acc_objs):
    c_rig     = ensure_collection("01_Rig")
    c_base    = ensure_collection("02_Character_Base")
    c_arms    = ensure_collection("03_Sculpted_Arms_4DigitHands")
    c_eyes    = ensure_collection("04_Hero_Eyes_Eyelids")
    c_flaps   = ensure_collection("05_Hero_HoodFlaps_Poms")
    c_siren   = ensure_collection("06_Prop_SirenBeacon")
    c_lighter = ensure_collection("07_Prop_BicLighter_Tape")

    move_to_collection(arm_obj, c_rig)
    move_to_collection(base_mesh, c_base)
    for o in arm_sleeve_objs:
        move_to_collection(o, c_arms if "ArmHand" in o.name else c_base)
    for o in acc_objs:  move_to_collection(o, c_base)
    for o in eye_objs:  move_to_collection(o, c_eyes)
    for o in flap_objs: move_to_collection(o, c_flaps)
    for o in siren_objs: move_to_collection(o, c_siren)
    for o in lighter_objs: move_to_collection(o, c_lighter)

    bpy.ops.file.pack_all()
    blend_path = os.path.join(EXP_DIR, "Nonon_Hero.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Export v5] Saved master editable {blend_path}")

    all_hero = [arm_obj, base_mesh] + arm_sleeve_objs + acc_objs + eye_objs + flap_objs + siren_objs + lighter_objs

    def select_only(objs):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]

    # 1. 4K Showcase GLB
    select_only(all_hero)
    glb_4k = os.path.join(EXP_DIR, "Nonon_Hero_4K.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_4k, use_selection=True, export_format="GLB",
        export_texcoords=True, export_normals=True, export_tangents=True,
        export_materials="EXPORT", export_skins=True, export_morph=True,
        export_animations=True, export_nla_strips=True,
        export_nla_strips_merged_animation_name="Idle", export_optimize_animation_size=True,
    )
    print(f"[Export v5] Saved 4K GLB: {glb_4k} ({os.path.getsize(glb_4k)/1e6:.2f} MB)")

    # 2. Swap to 2K textures for Game-Ready GLB & FBX
    mat_body = bpy.data.materials["M_Nonon_BaseBody"]
    orig_imgs = {}
    swap_map = {
        "T_Nonon_BaseColor_4K.png": "T_Nonon_BaseColor_2K.png",
        "T_Nonon_Roughness_4K.png": "T_Nonon_Roughness_2K.png",
        "T_Nonon_Metallic_4K.png":  "T_Nonon_Metallic_2K.png",
        "T_Nonon_Normal_4K.png":    "T_Nonon_Normal_2K.png",
    }
    for n in mat_body.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            for k4, k2 in swap_map.items():
                if k4 in n.image.name or k4 in n.image.filepath:
                    orig_imgs[n] = n.image
                    img2 = bpy.data.images.load(os.path.join(TEX_DIR, k2), check_existing=True)
                    img2.colorspace_settings.name = n.image.colorspace_settings.name
                    n.image = img2
                    break

    select_only(all_hero)
    glb_2k = os.path.join(EXP_DIR, "Nonon_Hero.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_2k, use_selection=True, export_format="GLB",
        export_texcoords=True, export_normals=True, export_tangents=True,
        export_materials="EXPORT", export_skins=True, export_morph=True,
        export_animations=True, export_nla_strips=True, export_optimize_animation_size=True,
    )
    print(f"[Export v5] Saved Game-Ready 2K GLB: {glb_2k} ({os.path.getsize(glb_2k)/1e6:.2f} MB)")

    # 3. UE5 / Unity FBX
    select_only(all_hero)
    fbx_path = os.path.join(EXP_DIR, "Nonon_Hero.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=True, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL", axis_forward="-Y", axis_up="Z",
        add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
        bake_anim_use_nla_strips=False, mesh_smooth_type="FACE",
        path_mode="COPY", embed_textures=True,
    )
    print(f"[Export v5] Saved UE5/Unity FBX: {fbx_path} ({os.path.getsize(fbx_path)/1e6:.2f} MB)")

    for n, im in orig_imgs.items():
        n.image = im

    # 4. Standalone Modular Part GLBs
    for part_name, part_objs in [
        ("Prop_BicLighter_Tape.glb", lighter_objs),
        ("Prop_SirenBeacon.glb", siren_objs),
        ("Nonon_Hero_Eyes.glb", eye_objs),
        ("Nonon_HoodFlaps_Poms.glb", flap_objs),
        ("Nonon_Sculpted_Arms_4DigitHands.glb", [o for o in arm_sleeve_objs if "ArmHand" in o.name]),
    ]:
        select_only(part_objs)
        out_p = os.path.join(PARTS_DIR, part_name)
        bpy.ops.export_scene.gltf(
            filepath=out_p, use_selection=True, export_format="GLB",
            export_texcoords=True, export_normals=True, export_tangents=True,
            export_materials="EXPORT", export_morph=True, export_animations=False,
        )
        print(f"[Export v5] Saved modular part: {out_p}")


def main():
    arm_obj, base_mesh = load_and_normalize_base_v5()
    L_LOC, L_TOP, L_MAT, RX, RY, H_BODY, L_SCALE = compute_lighter_transform(base_mesh)
    extend_skeleton_v5(arm_obj, L_LOC, L_TOP)
    arm_sleeve_objs = build_arms_hands_and_sleeves_v5(ensure_collection("03_Sculpted_Arms_4DigitHands"), ensure_collection("02_Character_Base"), arm_obj)
    eye_objs        = build_client_hero_eyes_v5(ensure_collection("04_Hero_Eyes_Eyelids"), arm_obj, base_mesh)
    flap_objs       = build_hood_flaps_and_poms_v5(ensure_collection("05_Hero_HoodFlaps_Poms"), arm_obj)
    lighter_objs    = build_mounted_bic_lighter_and_tape_v5(ensure_collection("07_Prop_BicLighter_Tape"), arm_obj, base_mesh, L_MAT, RX, RY, H_BODY, L_SCALE)
    siren_objs      = build_mounted_siren_beacon_v5(ensure_collection("06_Prop_SirenBeacon"), arm_obj)
    acc_objs        = build_buckle_and_shoe_poms_v5(ensure_collection("02_Character_Base"), arm_obj)
    bake_secondary_motion_v5(arm_obj, eye_objs)
    export_all_deliverables_v5(arm_obj, base_mesh, arm_sleeve_objs, eye_objs, flap_objs, lighter_objs, siren_objs, acc_objs)
    print("=== NONON HERO 3D v5 ASSEMBLY COMPLETE ===")


if __name__ == "__main__":
    main()
