"""Automated Developer & Technical-Art QA Validator for Nonon_Hero (Astra 6.3 Ultra contract)."""
import bpy, bmesh, json, math, os
from mathutils import Vector

ROOT_DIR = r"C:\Users\Dan\.gemini\antigravity\scratch\NononHero3D"
BLEND_PATH = os.path.join(ROOT_DIR, "exports", "Nonon_Hero.blend")
GLB_PATH = os.path.join(ROOT_DIR, "exports", "Nonon_Hero.glb")
OUT_JSON = os.path.join(ROOT_DIR, "exports", "qa_validation_report.json")


def run_validation():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    arm = bpy.data.objects["Nonon_Armature"]
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()

    checks = []
    errors = []
    warnings = []
    metrics = {"parts": []}

    def add_check(name, passed, detail, is_warn=False):
        checks.append({"name": name, "status": "PASS" if passed else ("WARN" if is_warn else "FAIL"), "detail": detail})
        if not passed:
            (warnings if is_warn else errors).append(f"{name}: {detail}")

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    total_tris = 0
    total_verts = 0
    total_degen = 0
    missing_uvs = []
    unapplied_xforms = []
    unweighted = 0
    over4 = 0
    bad_norm = 0

    min_z, max_z = 1e9, -1e9
    for o in meshes:
        o.data.calc_loop_triangles()
        tris = len(o.data.loop_triangles)
        verts = len(o.data.vertices)
        total_tris += tris
        total_verts += verts

        bm = bmesh.new()
        bm.from_mesh(o.data)
        degen = sum(1 for f in bm.faces if f.calc_area() < 1e-11)
        total_degen += degen
        bm.free()

        if len(o.data.uv_layers) == 0:
            missing_uvs.append(o.name)

        # Identity transform check
        rot_err = max(abs(x) for x in o.rotation_euler)
        scl_err = max(abs(x - 1.0) for x in o.scale)
        if rot_err > 1e-5 or scl_err > 1e-5:
            unapplied_xforms.append(o.name)

        # Skinning check
        for v in o.data.vertices:
            wco = o.matrix_world @ v.co
            min_z = min(min_z, wco.z)
            max_z = max(max_z, wco.z)
            gs = [g.weight for g in v.groups if g.weight > 1e-5]
            if len(gs) == 0:
                unweighted += 1
            if len(gs) > 4:
                over4 += 1
            if gs and abs(sum(gs) - 1.0) > 1e-3:
                bad_norm += 1

        metrics["parts"].append({"name": o.name, "verts": verts, "tris": tris, "vgroups": len(o.vertex_groups)})

    height = max_z - min_z
    metrics["total_meshes"] = len(meshes)
    metrics["total_verts"] = total_verts
    metrics["total_tris"] = total_tris
    metrics["bone_count"] = len(arm.data.bones)
    metrics["height_m"] = round(height, 4)
    metrics["min_z_m"] = round(min_z, 5)
    metrics["max_z_m"] = round(max_z, 4)

    add_check("tri_budget", total_tris <= 115000, f"{total_tris} tris across {len(meshes)} modular meshes (base + Sub-D 4-digit hands + CAD props + 3D eyes)")
    add_check("zero_degenerate_faces", total_degen == 0, f"degenerate faces = {total_degen}")
    add_check("uv_coverage", len(missing_uvs) == 0, f"missing UVs = {missing_uvs}")
    add_check("identity_transforms", len(unapplied_xforms) == 0 and max(abs(x - 1.0) for x in arm.scale) < 1e-5, f"unapplied = {unapplied_xforms}, arm_scale={list(arm.scale)}")
    add_check("hero_height_1.20m", abs(height - 1.200) <= 0.005, f"height = {height:.4f} m (target 1.200 ± 0.005 m)")
    add_check("ground_contact_z0", abs(min_z) <= 0.001, f"min_z = {min_z:.5f} m (< 0.001 m)")
    add_check("skinning_weights", unweighted == 0 and over4 == 0 and bad_norm == 0, f"unweighted={unweighted}, >4_inf={over4}, bad_sum={bad_norm}")

    # Rigidness check on Bic Lighter, Teal Tape, and Siren Beacon across ALL animation clips!
    scene = bpy.context.scene
    arm.data.pose_position = "POSE"
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True

    rigid_targets = ["Prop_BicLighter_Body", "Prop_BicLighter_Windscreen", "Prop_TealTape", "Prop_SirenBeacon_AcrylicDome", "Prop_SirenBeacon_Reflector"]
    rest_dists = {}
    for rn in rigid_targets:
        o = bpy.data.objects[rn]
        vs = o.data.vertices
        if len(vs) >= 2:
            # 5 spread vertex pairs
            step = max(1, len(vs) // 6)
            pairs = [(0, min(len(vs) - 1, step * k)) for k in range(1, 6)]
            rest_dists[rn] = [(i, j, (vs[i].co - vs[j].co).length) for i, j in pairs]

    max_rigid_drift = 0.0
    max_anim_ext = 0.0
    non_finite = 0
    clips_tested = []
    for act_name in ("Idle", "Happy_Sway", "Casual_Walk", "Big_Wave_Hello"):
        if act_name not in bpy.data.actions:
            continue
        act = bpy.data.actions[act_name]
        arm.animation_data.action = act
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
        sample_frames = [f0, (f0 + f1) // 3, (f0 + f1) // 2, (2 * f1 + f0) // 3, f1]
        for fr in sample_frames:
            scene.frame_set(fr)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            for rn in rigid_targets:
                o = bpy.data.objects[rn]
                eo = o.evaluated_get(dg)
                em = eo.to_mesh()
                M = eo.matrix_world
                for i, j, d0 in rest_dists[rn]:
                    p1 = M @ em.vertices[i].co
                    p2 = M @ em.vertices[j].co
                    if not all(math.isfinite(x) for x in (*p1, *p2)):
                        non_finite += 1
                    drift = abs((p1 - p2).length - d0)
                    max_rigid_drift = max(max_rigid_drift, drift)
                    max_anim_ext = max(max_anim_ext, p1.length)
                eo.to_mesh_clear()
        clips_tested.append(act_name)

    metrics["max_rigid_prop_drift_m"] = round(max_rigid_drift, 7)
    metrics["clips_tested"] = clips_tested
    add_check("prop_rigidness_invariant", max_rigid_drift < 1e-4 and non_finite == 0, f"max pairwise drift = {max_rigid_drift:.7f} m across {clips_tested}")

    # Teal tape zero-split edge-length invariant (Specialist #3 QA Gate!)
    tape_obj = bpy.data.objects.get("Prop_TealTape")
    tape_max_e = max((tape_obj.data.vertices[e.vertices[0]].co - tape_obj.data.vertices[e.vertices[1]].co).length for e in tape_obj.data.edges) if tape_obj else 9.9
    metrics["tape_max_edge_m"] = round(tape_max_e, 5)
    add_check("tape_zero_split", tape_max_e < 0.015, f"max tape edge length = {tape_max_e:.5f} m (< 0.015 m)")

    # BaseBody & Arms max animation edge-stretch invariant across all 4 clips (Specialist #4 QA Gate!)
    max_stretch = 1.0
    for chk_name in ("Nonon_BaseBody", "Nonon_ArmHand_L", "Nonon_ArmHand_R"):
        co_obj = bpy.data.objects.get(chk_name)
        if not co_obj:
            continue
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        # Sample edges > 2mm in rest pose
        rest_edges = []
        vs = co_obj.data.vertices
        for e in co_obj.data.edges:
            d0 = (vs[e.vertices[0]].co - vs[e.vertices[1]].co).length
            if d0 > 0.002:
                rest_edges.append((e.vertices[0], e.vertices[1], d0))
        arm.data.pose_position = "POSE"
        for act_name in clips_tested:
            act = bpy.data.actions[act_name]
            arm.animation_data.action = act
            f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
            for fr in (f0, (f0 + f1) // 2, f1):
                scene.frame_set(fr)
                bpy.context.view_layer.update()
                dg = bpy.context.evaluated_depsgraph_get()
                eo = co_obj.evaluated_get(dg)
                em = eo.to_mesh()
                M = eo.matrix_world
                for i, j, d0 in rest_edges[::4]:
                    d1 = (M @ em.vertices[i].co - M @ em.vertices[j].co).length
                    ratio = d1 / d0
                    if ratio > max_stretch:
                        max_stretch = ratio
                eo.to_mesh_clear()
    metrics["max_anim_edge_stretch"] = round(max_stretch, 3)
    add_check("anim_zero_spiderweb_stretch", max_stretch < 2.5, f"max edge stretch across all 4 clips = {max_stretch:.3f}x (< 2.5x)")

    # Round-trip GLB import verification (filter out Blender's glTF bone-shape Icosphere helper)!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
    rt_meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
    rt_arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    rt_actions = [a.name for a in bpy.data.actions]
    rt_sk = sum(1 for o in rt_meshes if o.data.shape_keys and len(o.data.shape_keys.key_blocks) >= 2)
    metrics["roundtrip_glb"] = {
        "meshes": len(rt_meshes),
        "bones": len(rt_arm.data.bones) if rt_arm else 0,
        "actions": rt_actions,
        "morph_meshes": rt_sk,
        "file_mb": round(os.path.getsize(GLB_PATH) / 1e6, 2),
    }
    add_check("glb_roundtrip", len(rt_meshes) == len(meshes) and rt_arm is not None and len(rt_actions) >= 4 and rt_sk >= 8,
              f"meshes={len(rt_meshes)}, bones={metrics['roundtrip_glb']['bones']}, actions={len(rt_actions)}, blink_morph_meshes={rt_sk}")

    report = {
        "asset": "Nonon_Hero",
        "status": "PASS" if len(errors) == 0 else "FAIL",
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
        "metrics": metrics,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(report, f, indent=2)
    print(f"QA STATUS: {report['status']} | errors={len(errors)} | tris={total_tris} | height={height:.4f}m | rigid_drift={max_rigid_drift:.7f}m")
    for c in checks:
        print(f"  [{c['status']}] {c['name']}: {c['detail']}")


if __name__ == "__main__":
    run_validation()
