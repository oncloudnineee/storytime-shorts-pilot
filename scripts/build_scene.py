"""Build the coffee-shop set, cast and shots, then render.

Run headless:
  blender -b --factory-startup -P build_scene.py -- <pilot dir> preview [A,B,...]
  blender -b --factory-startup -P build_scene.py -- <pilot dir> final   [A,B,...]
preview = one low-res still per shot (renders/preview_<shot>.jpg)
final   = full 1080x1920 frame sequence per shot (renders/<shot>/####.jpg)
Also saves renders/coffee_shop.blend so the scene can be opened and tweaked by hand.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PILOT = argv[0]
MODE = argv[1] if len(argv) > 1 else "preview"
ONLY = argv[2].split(",") if len(argv) > 2 and argv[2] else None
CHAR_DIR = os.path.join(PILOT, "downloads", "characters")
OUT = os.path.join(PILOT, "renders")
FPS = 30

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920


# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.55, metal=0.0, emit=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    return m


def checker_mat(name, c1, c2, scale):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1)
    ck.inputs["Color2"].default_value = (*c2, 1)
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    return m


def srgb(h):
    """'#rrggbb' -> linear rgb tuple."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


M = {
    "floor": checker_mat("Floor", srgb("#e8e2d6"), srgb("#3a3532"), 1.6),
    "wall": mat("Wall", srgb("#c9a27e"), 0.8),
    "wainscot": mat("Wainscot", srgb("#4a2f22"), 0.6),
    "wood": mat("Wood", srgb("#6b4430"), 0.45),
    "woodtop": mat("WoodTop", srgb("#2c1c14"), 0.3),
    "counterfront": mat("CounterFront", srgb("#1f3b33"), 0.55),
    "steel": mat("Steel", srgb("#b8bcc2"), 0.25, 0.9),
    "black": mat("Black", srgb("#141414"), 0.4),
    "screen": mat("Screen", srgb("#0b1b2b"), 0.2, emit=srgb("#3d8bd9"), strength=1.5),
    "board": mat("MenuBoard", srgb("#1b1b1b"), 0.7),
    "chalk": mat("Chalk", srgb("#f4efe6"), 0.6, emit=srgb("#f4efe6"), strength=0.6),
    "chalk_accent": mat("ChalkAccent", srgb("#f3b54a"), 0.6, emit=srgb("#f3b54a"), strength=0.8),
    "cup": mat("Cup", srgb("#f2efe9"), 0.35),
    "cup_red": mat("CupRed", srgb("#b3362f"), 0.4),
    "jar": mat("Jar", srgb("#7a4a2a"), 0.3),
    "glass": mat("Glass", srgb("#dfeef2"), 0.05, alpha=0.25),
    "daylight": mat("Daylight", srgb("#dceaf5"), 0.5, emit=srgb("#f3eee4"), strength=2.2),
    "lampshade": mat("Lampshade", srgb("#1d1d1d"), 0.35, 0.6),
    "bulb": mat("Bulb", srgb("#ffd59a"), 0.3, emit=srgb("#ffc97a"), strength=10),
    "sconce": mat("Sconce", srgb("#ffffff"), 0.3, emit=srgb("#b07cff"), strength=8),
    "plant": mat("Plant", srgb("#3f7a3a"), 0.6),
    "pot": mat("Pot", srgb("#c06a3f"), 0.6),
    "bill": mat("Bill", srgb("#a9bd98"), 0.6, emit=srgb("#a9bd98"), strength=0.15),
    "nametag": mat("NameTag", srgb("#d8b04a"), 0.3, 0.8),
    "doormat": mat("DoorMat", srgb("#6b3b2a"), 0.9),
}
if hasattr(M["glass"], "surface_render_method"):
    M["glass"].surface_render_method = "BLENDED"


# ---------------------------------------------------------------- set building
def box(name, size, loc, material, bevel=0.0, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, math.radians(rot_z)))
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 2
    return o


def cyl(name, r, h, loc, material, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def text(body, loc, size, material, rot=(90, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(body[:12], "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.extrude = 0.002
    o = bpy.data.objects.new(body[:12], cu)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    cu.materials.append(material)
    return o


def point(name, loc, power, color=(1, 0.85, 0.65), radius=0.15):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, color, radius
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    scene.collection.objects.link(o)
    return o


def area(name, loc, power, size, color, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = power, color, size
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(o)
    return o


ROOM_X = (-4.5, 5.0)
ROOM_Y = (-4.5, 2.6)
H = 3.6
cx = sum(ROOM_X) / 2
cy = sum(ROOM_Y) / 2
wx = ROOM_X[1] - ROOM_X[0]
wy = ROOM_Y[1] - ROOM_Y[0]

box("Floor", (wx, wy, 0.1), (cx, cy, -0.05), M["floor"])
box("Ceiling", (wx, wy, 0.1), (cx, cy, H + 0.05), M["wall"])
box("WallBack", (wx, 0.1, H), (cx, ROOM_Y[1] + 0.05, H / 2), M["wall"])
box("WallFront", (wx, 0.1, H), (cx, ROOM_Y[0] - 0.05, H / 2), M["wall"])
box("WallLeft", (0.1, wy, H), (ROOM_X[0] - 0.05, cy, H / 2), M["wall"])
box("WallRight", (0.1, wy, H), (ROOM_X[1] + 0.05, cy, H / 2), M["wall"])
# wainscoting on every wall
box("WainBack", (wx, 0.04, 1.1), (cx, ROOM_Y[1] - 0.02, 0.55), M["wainscot"])
box("WainFront", (wx, 0.04, 1.1), (cx, ROOM_Y[0] + 0.02, 0.55), M["wainscot"])
box("WainLeft", (0.04, wy, 1.1), (ROOM_X[0] + 0.02, cy, 0.55), M["wainscot"])
box("WainRight", (0.04, wy, 1.1), (ROOM_X[1] - 0.02, cy, 0.55), M["wainscot"])

# front counter (customers stand at y < -0.4, staff at y > 0.4)
box("CounterBody", (4.0, 0.7, 1.08), (0.4, 0.0, 0.54), M["counterfront"], bevel=0.01)
box("CounterTop", (4.2, 0.85, 0.07), (0.4, 0.0, 1.115), M["woodtop"], bevel=0.015)
# register
box("RegisterBase", (0.42, 0.36, 0.14), (0.45, 0.08, 1.22), M["black"], bevel=0.01)
box("RegisterScreen", (0.38, 0.03, 0.26), (0.45, 0.02, 1.43), M["screen"], rot_z=0)
bpy.context.object.rotation_euler.x = math.radians(-15)
box("CardReader", (0.1, 0.14, 0.04), (0.05, -0.25, 1.17), M["black"], bevel=0.005)
# tip jar + cups on counter
cyl("TipJar", 0.07, 0.18, (-0.75, -0.05, 1.24), M["glass"])
for i, x in enumerate((1.1, 1.22, 1.34)):
    cyl(f"CupStack{i}", 0.05, 0.12 + 0.04 * i, (x, 0.15, 1.21 + 0.02 * i), M["cup"])
# pastry case
box("PastryCase", (0.9, 0.6, 0.45), (-1.25, 0.0, 1.38), M["glass"])
for i in range(4):
    cyl(f"Pastry{i}", 0.07, 0.05, (-1.58 + 0.22 * i, 0.0, 1.2), M["jar"], verts=12)

# back counter with espresso machine, shelves, menu board
box("BackCounter", (4.6, 0.6, 1.0), (0.4, 2.25, 0.5), M["wood"], bevel=0.01)
box("BackCounterTop", (4.7, 0.65, 0.05), (0.4, 2.25, 1.025), M["woodtop"])
box("Espresso", (0.8, 0.45, 0.5), (-0.6, 2.25, 1.3), M["steel"], bevel=0.03)
box("EspressoTop", (0.8, 0.45, 0.06), (-0.6, 2.25, 1.58), M["black"])
for i, x in enumerate((-0.85, -0.35)):
    cyl(f"Portafilter{i}", 0.04, 0.12, (x, 1.98, 1.15), M["black"])
cyl("Grinder", 0.12, 0.45, (0.2, 2.3, 1.28), M["black"])
cyl("GrinderHopper", 0.1, 0.2, (0.2, 2.3, 1.6), M["glass"])
for row, z in enumerate((1.75, 2.15)):
    box(f"Shelf{row}", (2.0, 0.28, 0.04), (1.6, 2.45, z), M["wood"])
    for i in range(6):
        material = (M["cup"], M["cup_red"], M["jar"])[(i + row) % 3]
        cyl(f"ShelfItem{row}_{i}", 0.07, 0.18, (0.85 + 0.3 * i, 2.45, z + 0.11), material)
box("MenuBoard", (2.6, 0.05, 1.0), (-0.2, 2.52, 2.65), M["board"], bevel=0.02)
text("MENU", (-0.2, 2.49, 2.95), 0.22, M["chalk_accent"])
text("ESPRESSO    2.50\nLATTE         3.75\nCOLD BREW  4.25", (-0.2, 2.49, 2.68), 0.11, M["chalk"])
# purple wall sconces (accent colour like the reference)
for x in (-2.4, 3.2):
    box(f"Sconce{x}", (0.12, 0.08, 0.45), (x, 2.55, 2.3), M["sconce"])
    point(f"SconceLight{x}", (x, 2.35, 2.3), 60, color=(0.72, 0.5, 1.0), radius=0.1)

# pendant lamps over the counter
for i, x in enumerate((-0.9, 0.4, 1.7)):
    cyl(f"Cord{i}", 0.006, 1.0, (x, 0.0, H - 0.5), M["black"], verts=6)
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.06, depth=0.22, location=(x, 0.0, H - 1.1))
    shade = bpy.context.object
    shade.data.materials.append(M["lampshade"])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(x, 0.0, H - 1.2))
    bpy.context.object.data.materials.append(M["bulb"])
    point(f"PendantLight{i}", (x, 0.0, H - 1.28), 120, radius=0.08)

# door on the left wall, glowing with daylight
DOOR_Y = -2.6
box("DoorFrameL", (0.12, 0.1, 2.6), (ROOM_X[0] + 0.06, DOOR_Y - 0.75, 1.3), M["black"])
box("DoorFrameR", (0.12, 0.1, 2.6), (ROOM_X[0] + 0.06, DOOR_Y + 0.75, 1.3), M["black"])
box("DoorFrameTop", (0.12, 1.6, 0.12), (ROOM_X[0] + 0.06, DOOR_Y, 2.6), M["black"])
box("DoorGlass", (0.02, 1.4, 2.5), (ROOM_X[0] + 0.03, DOOR_Y, 1.25), M["daylight"])
box("DoorBar", (0.05, 0.6, 0.05), (ROOM_X[0] + 0.12, DOOR_Y, 1.1), M["steel"])
box("DoorMat", (1.0, 1.4, 0.02), (ROOM_X[0] + 0.6, DOOR_Y, 0.01), M["doormat"])
area("DoorSpill", (ROOM_X[0] + 0.6, DOOR_Y, 2.4), 250, 1.4, (0.85, 0.92, 1.0), rot=(0, -60, 0))
# windows on the front wall
for x in (-2.3, 0.6, 3.4):
    box(f"Window{x}", (1.7, 0.02, 1.5), (x, ROOM_Y[0] + 0.03, 2.0), M["daylight"])
    box(f"WindowSill{x}", (1.85, 0.16, 0.06), (x, ROOM_Y[0] + 0.08, 1.22), M["wood"])
    for dx in (-0.85, 0.85):
        box(f"WinFrame{x}{dx}", (0.06, 0.06, 1.5), (x + dx, ROOM_Y[0] + 0.05, 2.0), M["black"])
# a couple of tables and a plant on the customer side
for i, (x, y) in enumerate(((-2.6, -3.4), (2.9, -3.3), (3.6, -1.6))):
    cyl(f"TableTop{i}", 0.45, 0.04, (x, y, 0.76), M["woodtop"])
    cyl(f"TableLeg{i}", 0.04, 0.74, (x, y, 0.37), M["black"], verts=8)
    for a in (0, 180):
        bx = x + 0.75 * math.cos(math.radians(a))
        box(f"Chair{i}_{a}", (0.42, 0.42, 0.05), (bx, y, 0.47), M["wood"])
        box(f"ChairBack{i}_{a}", (0.05, 0.42, 0.5), (bx + 0.2 * (1 if a == 0 else -1), y, 0.72), M["wood"])
cyl("Pot", 0.2, 0.4, (4.5, 2.0, 0.2), M["pot"])
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.42, subdivisions=1, location=(4.5, 2.0, 0.75))
bpy.context.object.data.materials.append(M["plant"])

# general lighting
area("CeilingFill", (0.3, -0.6, H - 0.1), 300, 5.0, (1.0, 0.82, 0.64))
area("WindowFill", (0.6, ROOM_Y[0] + 0.4, 2.0), 70, 4.0, (1.0, 0.9, 0.8), rot=(-90, 0, 0))
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#2a2420"), 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6


# ---------------------------------------------------------------- characters
def import_char(fname, tag):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CHAR_DIR, fname))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    arm.name = tag
    root = arm
    while root.parent:
        root = root.parent
    junk = [o for o in new if o.type == "MESH" and o.name.startswith("Icosphere")]
    meshes = [o for o in new if o.type == "MESH" and o not in junk]
    for o in junk:
        bpy.data.objects.remove(o, do_unlink=True)
    for m_ in meshes:
        for slot in m_.material_slots:
            if slot.material and slot.material.node_tree:
                p = slot.material.node_tree.nodes.get("Principled BSDF")
                if p:
                    p.inputs["Roughness"].default_value = 0.65
    return {"arm": arm, "root": root, "meshes": meshes}


def recolor(char, base_name, hexcol):
    for m_ in char["meshes"]:
        for slot in m_.material_slots:
            if slot.material and slot.material.name.split(".")[0] == base_name:
                slot.material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(hexcol), 1)


def strip_material_faces(obj, base_name):
    """Delete faces that use a given material (used to remove the King's crown)."""
    idx = [i for i, s in enumerate(obj.material_slots) if s.material and s.material.name.split(".")[0] == base_name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx], context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


def swap_head(body_char, head_obj):
    """Move the head mesh onto another body's armature (all share the same skeleton)."""
    for m_ in list(body_char["meshes"]):
        if "Head" in m_.name or "Formad_Head" in m_.name:
            bpy.data.objects.remove(m_, do_unlink=True)
            body_char["meshes"].remove(m_)
    head = head_obj.copy()
    head.data = head_obj.data.copy()
    scene.collection.objects.link(head)
    head.parent = body_char["arm"]
    head.matrix_parent_inverse.identity()
    for mod in head.modifiers:
        if mod.type == "ARMATURE":
            mod.object = body_char["arm"]
    body_char["meshes"].append(head)


king = import_char("M_King.glb", "KingSource")
king_head = next(m_ for m_ in king["meshes"] if "Head" in m_.name)
strip_material_faces(king_head, "Gold")

CAST = {
    "narrator": import_char("W_Casual1.glb", "Narrator"),
    "manager": import_char("W_Suit.glb", "Manager"),
    "old_casual": import_char("M_Casual.glb", "OldManCasual"),
    "old_suit": import_char("M_BusinessMan.glb", "OldManSuit"),
}
swap_head(CAST["old_casual"], king_head)
swap_head(CAST["old_suit"], king_head)
for o in [king["arm"]] + king["meshes"]:
    if o.name in bpy.data.objects:
        bpy.data.objects.remove(o, do_unlink=True)

# wardrobe: coffee-shop uniform for the narrator, darker jeans for the old man
recolor(CAST["narrator"], "LimeGreen", "#2f5d4a")
recolor(CAST["old_casual"], "LightBrown", "#4f6d8a")

ACTIONS = {}
for a in bpy.data.actions:
    base = a.name.split("|")[-1].split(".")[0]
    ACTIONS.setdefault(base, a)
print("ACTIONS:", sorted(ACTIONS))
BONES = [b.name for b in CAST["narrator"]["arm"].data.bones]
print("BONES:", BONES)
HAND_R = "Wrist.R" if "Wrist.R" in BONES else next(b for b in BONES if "hand" in b.lower() and b.endswith("R"))
print("HAND_R:", HAND_R)


def make_prop(name, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


PROPS = {
    "bill": make_prop("Bill", (0.075, 0.17, 0.01), M["bill"]),
    "nametag": make_prop("NameTag", (0.04, 0.12, 0.02), M["nametag"]),
}


def attach(prop, char, bone="Wrist.R", along=0.07):
    prop.parent = char["arm"]
    prop.parent_type = "BONE"
    prop.parent_bone = bone
    prop.matrix_parent_inverse.identity()
    k = 1.0 / char["arm"].matrix_world.to_scale()[0]  # the rigs are scaled; undo it for the prop
    print("PROP SCALE FIX", prop.name, round(k, 4))
    prop.scale = (k, k, k)
    prop.location = (0.0, along * k, 0.0)
    prop.rotation_euler = (0, 0, 0)


def set_visible(char, visible):
    for o in [char["arm"]] + char["meshes"]:
        o.hide_render = not visible


def set_anim(char, clips, frames):
    """clips: list of (action_name, start_frame, mode, speed). mode: loop | hold."""
    arm = char["arm"]
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    # One track per clip; later tracks sit on top and take over from their start frame.
    for i, clip in enumerate(clips):
        name, start, mode, speed = clip[:4]
        act = ACTIONS[name]
        track = ad.nla_tracks.new()
        s = track.strips.new(f"{name}{i}", int(start), act)
        if hasattr(s, "action_slot") and s.action_slot is None and len(act.slots):
            s.action_slot = act.slots[0]
        if len(clip) > 4:
            s.action_frame_end = clip[4]
        s.scale = 1.0 / speed
        if mode == "loop":
            length = (act.frame_range[1] - act.frame_range[0]) / speed
            s.repeat = max(1.0, (frames - start + 10) / max(1.0, length))
        s.extrapolation = "HOLD" if i == 0 else "HOLD_FORWARD"
        if i > 0:
            s.blend_in = 5


def place(char, path, frames, face=None):
    """path: list of (frame, (x, y)). Faces the walking direction, or `face` degrees if given."""
    root = char["root"]
    root.animation_data_clear()
    root.rotation_mode = "XYZ"
    pts = sorted(path)
    for f, (x, y) in pts:
        root.location = (x, y, 0)
        root.keyframe_insert("location", frame=f)
    if face is not None:
        root.rotation_euler = (0, 0, math.radians(face))
    elif len(pts) > 1:
        d = Vector(pts[-1][1]) - Vector(pts[0][1])
        root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    if root.animation_data and root.animation_data.action:
        for fc in getattr(root.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ---------------------------------------------------------------- cameras
def camera(name, frames, loc0, loc1, target, lens, dof=None, fstop=2.2):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24
    o = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(o)
    tgt = Vector(target)
    for f, loc in ((1, loc0), (frames, loc1)):
        o.location = loc
        o.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(dof) - Vector(loc0)).length
        cd.dof.aperture_fstop = fstop
    return o


# ---------------------------------------------------------------- shots
# Characters face -Y by default: rot 0 = facing the customers, 180 = facing the staff.
OLD_AT_COUNTER = (-0.25, -0.78)
NARRATOR_AT = (-0.25, 0.62)
MANAGER_AT = (1.35, 0.72)
DOOR_IN = (ROOM_X[0] + 0.5, DOOR_Y)

SHOTS = {
    # line 1: over the cashier's shoulder, old man holds out the bill
    "A": dict(frames=125, cam=((0.3, 1.8, 1.92), (0.25, 1.5, 1.88), (-0.3, -0.8, 1.45), 36, None),
              cast={"old_casual": dict(path=[(1, OLD_AT_COUNTER)], face=180, anim=[("Idle", 1, "loop", 1.0), ("Interact", 25, "hold", 0.5, 17)]),
                    "narrator": dict(path=[(1, NARRATOR_AT)], face=0, anim=[("Idle", 1, "loop", 1.0)]),
                    "manager": dict(path=[(1, (1.9, 1.1))], face=-30, anim=[("Idle_Neutral", 1, "loop", 1.0)])},
              props={"bill": ("old_casual", "Wrist.R", 0.11)}),
    # line 2: manager snatches it and holds it up to the light
    "B": dict(frames=150, cam=((1.15, -1.55, 1.7), (1.2, -1.2, 1.68), (1.35, 0.72, 1.55), 32, None),
              cast={"manager": dict(path=[(1, MANAGER_AT)], face=-10, anim=[("Interact", 1, "hold", 0.8, 17), ("Wave", 32, "hold", 0.5, 14)]),
                    "narrator": dict(path=[(1, (-0.3, 0.8))], face=25, anim=[("Idle", 1, "loop", 1.0)]),
                    "old_casual": dict(path=[(1, (0.45, -0.95))], face=170, anim=[("Idle", 1, "loop", 1.0)])},
              props={"bill": ("manager", "Wrist.L", 0.13)}),
    # line 3: he smiles and walks out
    "C": dict(frames=75, cam=((3.4, 1.9, 2.55), (3.3, 1.6, 2.5), (-1.8, -2.1, 1.0), 26, None),
              cast={"old_casual": dict(path=[(1, (-0.5, -1.15)), (75, (-3.1, -2.4))], anim=[("Walk", 1, "loop", 1.0)]),
                    "narrator": dict(path=[(1, NARRATOR_AT)], face=-25, anim=[("Idle", 1, "loop", 1.0)]),
                    "manager": dict(path=[(1, MANAGER_AT)], face=-35, anim=[("Idle_Neutral", 1, "loop", 1.0)])},
              props={}),
    # line 4: next morning, he walks back in wearing a suit
    "D": dict(frames=70, cam=((-1.0, -0.4, 1.75), (-1.15, -0.55, 1.72), (-4.2, -2.6, 1.35), 30, None),
              cast={"old_suit": dict(path=[(1, DOOR_IN), (70, (-2.0, -1.55))], anim=[("Walk", 1, "loop", 1.0)])},
              props={}),
    # line 6a: close-up, "Still think it's fake?"
    "F1": dict(frames=60, cam=((0.1, 0.95, 1.95), (0.05, 0.8, 1.93), (-0.25, -0.78, 1.72), 55, (-0.25, -0.78, 1.75)),
               cast={"old_suit": dict(path=[(1, OLD_AT_COUNTER)], face=180, anim=[("Idle", 1, "loop", 0.8)]),
                     "manager": dict(path=[(1, (0.45, 0.75))], face=10, anim=[("Idle_Neutral", 1, "loop", 1.0)])},
               props={}),
    # line 6b: the manager flinches
    "F2": dict(frames=60, cam=((1.2, -0.95, 1.85), (1.22, -0.75, 1.83), (1.35, 0.72, 1.72), 55, (1.35, 0.72, 1.75)),
               cast={"manager": dict(path=[(1, MANAGER_AT)], face=-5, anim=[("Idle_Neutral", 1, "loop", 1.0), ("HitRecieve", 12, "hold", 0.7)])},
               props={}),
    # line 7: he hands the name tag to the narrator
    "G": dict(frames=60, cam=((4.6, -0.12, 1.75), (4.35, -0.12, 1.7), (-0.25, -0.1, 1.38), 27, None),
              cast={"old_suit": dict(path=[(1, OLD_AT_COUNTER)], face=180, anim=[("Idle", 1, "loop", 1.0), ("Interact", 4, "hold", 0.6, 17)]),
                    "narrator": dict(path=[(1, NARRATOR_AT)], face=0, anim=[("Idle", 1, "loop", 1.0), ("Interact", 18, "hold", 0.6, 17)]),
                    "manager": dict(path=[(1, (1.5, 0.9))], face=-40, anim=[("Idle_Neutral", 1, "loop", 1.0)])},
              props={"nametag": ("old_suit", "Wrist.R", 0.07)}),
    # line 8: "I'm the manager now."
    "H": dict(frames=60, cam=((-0.15, -1.45, 1.75), (-0.18, -1.2, 1.72), (-0.25, 0.62, 1.6), 42, (-0.25, 0.62, 1.7)),
              cast={"narrator": dict(path=[(1, NARRATOR_AT)], face=0, anim=[("Idle", 1, "loop", 1.0), ("Wave", 8, "hold", 0.9)])},
              props={}),
}

# ---------------------------------------------------------------- render settings
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
ee = scene.eevee
ee.taa_render_samples = 8 if MODE == "preview" else 24
for attr, val in (("use_shadows", True), ("use_gtao", True), ("use_raytracing", MODE != "preview")):
    if hasattr(ee, attr):
        setattr(ee, attr, val)
try:
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            pass
except TypeError:
    pass
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.render.resolution_percentage = 40 if MODE == "preview" else 100

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "coffee_shop.blend"))

for shot_id, sh in SHOTS.items():
    if ONLY and shot_id not in ONLY:
        continue
    frames = sh["frames"]
    for key, char in CAST.items():
        set_visible(char, key in sh["cast"])
    for key, spec in sh["cast"].items():
        place(CAST[key], spec["path"], frames, spec.get("face"))
        set_anim(CAST[key], spec["anim"], frames)
    for pname, prop in PROPS.items():
        spec = sh["props"].get(pname)
        prop.hide_render = spec is None
        if spec:
            attach(prop, CAST[spec[0]], spec[1], spec[2])
    loc0, loc1, target, lens, dof = sh["cam"]
    cam = camera(f"Cam_{shot_id}", frames, loc0, loc1, target, lens, dof)
    scene.camera = cam
    scene.frame_start, scene.frame_end = 1, frames
    if MODE == "preview":
        scene.frame_set(int(frames * 0.6))
        dg = bpy.context.evaluated_depsgraph_get()
        for key in sh["cast"]:
            ch = CAST[key]
            hb = ch["arm"].matrix_world @ ch["arm"].pose.bones["Head"].head
            print(f"DEBUG {shot_id} {key}: root={ch['root'].name} parent={ch['arm'].parent} "
                  f"loc={tuple(round(v, 2) for v in ch['root'].matrix_world.translation)} "
                  f"rotz={round(math.degrees(ch['root'].matrix_world.to_euler().z))} headbone={tuple(round(v, 2) for v in hb)}")
            a_ = ch["arm"]
            print(f"   arm rotq={tuple(round(v,3) for v in a_.rotation_quaternion)} mw_euler={tuple(round(math.degrees(v)) for v in a_.matrix_world.to_euler())} action={a_.animation_data.action}")
            for t in a_.animation_data.nla_tracks:
                for st in t.strips:
                    print(f"   strip {st.name} act={st.action.name} slot={st.action_slot.identifier if getattr(st,'action_slot',None) else None} {st.frame_start}-{st.frame_end} rep={st.repeat} scale={st.scale} mute={st.mute} extrap={st.extrapolation}")
            for m_ in ch["meshes"]:
                ev = m_.evaluated_get(dg)
                pts = [ev.matrix_world @ v.co for v in ev.data.vertices]
                c = sum(pts, Vector()) / len(pts)
                print(f"   mesh {m_.name}: parent={m_.parent.name if m_.parent else None} ptype={m_.parent_type} "
                      f"mods={[(md.type, md.object.name if getattr(md, 'object', None) else None) for md in m_.modifiers]} "
                      f"center={tuple(round(v, 2) for v in c)}")
        scene.render.filepath = os.path.join(OUT, f"preview_{shot_id}.jpg")
        bpy.ops.render.render(write_still=True)
    else:
        scene.render.filepath = os.path.join(OUT, shot_id, "####")
        bpy.ops.render.render(animation=True)
    print(f"RENDERED {shot_id}")
