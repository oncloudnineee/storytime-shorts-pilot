# Run: blender -b --factory-startup -P inspect_chars.py -- <glb dir>
import bpy, sys, os, json

glb_dir = sys.argv[sys.argv.index("--") + 1]
report = {}
for name in sorted(os.listdir(glb_dir)):
    if not name.endswith(".glb"):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(glb_dir, name))
    objs = bpy.context.scene.objects
    arm = [o for o in objs if o.type == "ARMATURE"]
    meshes = [o for o in objs if o.type == "MESH"]
    report[name] = {
        "armatures": [a.name for a in arm],
        "bones": len(arm[0].data.bones) if arm else 0,
        "meshes": [(m.name, len(m.data.vertices), [s.material.name for s in m.material_slots if s.material]) for m in meshes],
        "height": round(max((m.dimensions.z for m in meshes), default=0), 3),
        "actions": sorted(a.name for a in bpy.data.actions),
    }
print("REPORT_JSON=" + json.dumps(report))
