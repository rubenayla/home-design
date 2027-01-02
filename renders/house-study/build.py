"""Blender 5.1. Run in a clean background session, outputs beside this script."""

from pathlib import Path
import bpy, math, sys
from mathutils import Vector

D = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0
groups = {}


def group(name):
    global C, P
    C = bpy.data.collections.new(name)
    S.collection.children.link(C)
    P = bpy.data.objects.new(name, None)
    C.objects.link(P)
    groups[name] = C


def mat(name, rgb, a=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Alpha"].default_value = a
    p.inputs["Roughness"].default_value = 0.36 if a < 1 else 0.68
    m.diffuse_color = (*rgb, a)
    if a < 1:
        m.surface_render_method = "BLENDED"
    return m


stone = mat("Limestone concrete", (0.62, 0.575, 0.49))
floor = mat("Honed slab", (0.41, 0.405, 0.36))
oak = mat("Ash", (0.68, 0.415, 0.205))
cedar = mat("Cedar", (0.43, 0.19, 0.075))
trim = mat("Anthracite", (0.045, 0.054, 0.06))
pv = mat("Solar", (0.027, 0.069, 0.124))
grid = mat("Anodised silver", (0.235, 0.29, 0.34))
glass = mat("Glass", (0.23, 0.52, 0.62), 0.235)
tint = mat("Privacy", (0.54, 0.72, 0.72), 0.76)
grass = mat("Meadow", (0.285, 0.385, 0.186))
earth = mat("Earth", (0.27, 0.2, 0.125))
road = mat("Road", (0.15, 0.16, 0.165))


def mesh(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    origin = sum((Vector(v) for v in verts), Vector()) / len(verts)
    me.from_pydata([Vector(v) - origin for v in verts], [], faces)
    me.update()
    assert not me.validate() and all(p.area > 0 for p in me.polygons), name
    ob = bpy.data.objects.new(name, me)
    C.objects.link(ob)
    ob.parent = P
    ob.location = origin
    me.materials.append(m)
    return ob


def val(z, y):
    return z(y) if callable(z) else z


def box(name, a, b, c, d, e, f, m):
    assert a < b and c < d and all(val(e, y) < val(f, y) for y in (c, d)), (name, a, b, c, d, e, f)
    v = [(x, y, val(z, y)) for z in (e, f) for x, y in ((a, c), (b, c), (b, d), (a, d))]
    return mesh(
        name, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m
    )


def rail(x, y, u, v, z):
    n = math.ceil(math.hypot(u - x, v - y) / 1.2)
    for i in range(n + 1):
        a, b = x + (u - x) * i / n, y + (v - y) * i / n
        box("Stanchion", a - 0.025, a + 0.025, b - 0.025, b + 0.025, z, z + 1, trim)
    box(
        "Oak rail",
        min(x, u) - 0.04,
        max(x, u) + 0.04,
        min(y, v) - 0.04,
        max(y, v) + 0.04,
        z + 1,
        z + 1.075,
        oak,
    )
    box(
        "Guard",
        min(x, u) - 0.008,
        max(x, u) + 0.008,
        min(y, v) - 0.008,
        max(y, v) + 0.008,
        z + 0.08,
        z + 0.98,
        glass,
    )


def wall(name, x, y, l, z, h, door=None, along=False, m=stone, t=0.14):
    def part(i, j, k, w, material, n=name):
        a, b = (x + i, x + j) if not along else (x, x + t)
        c, d = (y, y + t) if not along else (y + i, y + j)
        box(n, a, b, c, d, k, w, material)

    if door is None:
        return part(0, l, z, h, m)
    a, b = door
    part(0, a, z, h, m)
    part(b, l, z, h, m)
    part(a, b, z + 2.25, h, m)
    part(a, b, z, z + 2.25, cedar, name + " door")


# Terrain surfaces stop at the excavation. Both alternatives share a level pad.
for name, slope in [("SiteFlat", 0), ("SiteSlope", 0.15)]:
    group(name)
    for a, b, c, d in [
        (-15, -5.5, -11, 8),
        (5.5, 15, -11, 8),
        (-5.5, 5.5, -11, -8),
        (-5.5, 5.5, 1.6, 8),
    ]:
        box("Grade", a, b, c, d, -3.6, (-0.22 if c == 1.6 else -0.14), grass)
    box("Garden", -15, 15, -25, -11, -3.6, lambda y: -0.14 + slope * (y + 11), grass)
    for ob in C.objects:
        if ob.type == "MESH":
            ob.data.materials.append(earth)
            for p in ob.data.polygons:
                p.material_index = int(p.normal.z < 0.5)
group("Approach")
box("Road", -15, 15, 8, 15, -3.6, -0.02, road)
box("Entry path", 6.3, 8.05, 1, 8, -0.14, -0.02, stone)
box("Entry porch", 5.5, 8.5, -4, 1, -0.14, -0.02, stone)
box("Dining deck", -5.5, 5.5, -11, -8, -0.14, -0.02, oak)
for east in (True, False):
    group("PergolaEast" if east else "PergolaSouth")

    def part(n, a, b, c, d, z, h):
        if east:
            box(n, 5.5 + c, 5.5 + d, a, b, z, h, cedar)
        else:
            box(n, a, b, -8 - d, -8 - c, z, h, cedar)

    left, right = (-3.85, 0.85) if east else (-5.35, 1.8)
    for q in (left, (left + right) / 2, right):
        part("Pier", q - 0.08, q + 0.08, 2.7, 2.86, -0.02, 2.63)
    for p in (0, 2.7):
        part("Beam", left - 0.13, right + 0.13, p, p + 0.16, 2.63, 2.85)
    for q in (left + 0.13, right - 0.13):
        part("Header bracket", q - 0.045, q + 0.045, 0, 0.1, 2.85, 3.14)
    for i in range(19):
        q = left + (right - left) * i / 18
        part("Trellis", q - 0.055, q + 0.055, 0, 3, 2.85, 3.01)


# West stair landing x -3.2..-2, two flights and an east return.
def slab(n, a, b, c, d, h):
    box(n, a, b, c, d, h - 0.22, h, floor)


def cutslab(n, y0, y1, h):
    xmin, xmax = (-5.28, 5.36) if h == 3.2 else (-5.5, 5.5)
    for a, b, c, d in [(xmin, -2, y0, y1), (2.5, xmax, y0, y1), (-2, 2.5, y0, -2.2), (-2, 2.5, 0.1, y1)]:
        slab(n, a, b, c, d, h)


group("Basement")
slab("Lower floor", -5.5, 5.5, -8, 1.6, -3.2)
for x in (-5.5, 5.24):
    box("Retaining wall", x, x + 0.26, -8, 1.6, -3.2, -0.22, stone)
for y in (-8, 1.34):
    box("Retaining wall", -5.24, 5.24, y, y + 0.26, -3.2, -0.22, stone)
wall("Gym and play", -5.24, -3.75, 10.48, -3.2, -0.22, (4.5, 5.65))
group("Ground")
cutslab("Ground floor", -8, 1.6, 0)
slab("Workshop slab", -5.5, 5.5, 1.6, 8, 0)
wall("Workshop seal", -5.5, 1.38, 11, 0, 7.38, (4.9, 6.05), t=0.22)
for x in (-5.5, 5.28):
    box("Workshop side", x, x + 0.22, 1.6, 7.78, 0, 7.38, stone)
for a, b in [(-5.5, -3), (3, 5.5)]:
    box("Road wall", a, b, 7.78, 8, 0, 7.38, stone)
box("Road lintel", -3, 3, 7.78, 8, 3.6, 7.38, stone)
for i in range(12):
    box("Overhead door", -3, 3, 7.83, 7.91, 0.3 * i, 0.3 * (i + 1) - 0.012, trim)
box("Roller backing", -3, 3, 7.8, 7.83, 0, 3.6, road)
wall("Laundry", 2, -7.86, 3.16, 0, 2.98, (1.6, 2.6), True)
wall("Laundry north", 2, -4.7, 3.36, 0, 2.98)
slab("Laundry ceiling", 2, 5.36, -7.86, -4.56, 3.2)
group("Upper")
cutslab("Mezzanine", -4.56, 1.38, 3.2)
slab("Music floor", -5.28, -2, -7.86, -4.56, 3.2)
wall("Music room", -5.28, -4.7, 3.28, 3.2, 5.66, (1.5, 2.5))
wall("Music east", -2.14, -7.86, 3.16, 3.2, 5.66, along=True)
box("Music lid", -5.28, -2, -7.86, -4.56, 5.66, 5.78, oak)
wall("Bedroom", 2.8, -4.56, 3.02, 3.2, 6.08, along=True)
wall("Bedroom garden", 2.8, -4.7, 2.56, 3.2, 6.08)
wall("Bedroom door", 2.8, -1.54, 2.56, 3.2, 6.08, (0.4, 1.4))
box("Bedroom lid", 2.8, 5.36, -4.7, -1.4, 6.08, 6.2, oak)
rail(-1.95, -4.49, 1.97, -4.49, 3.2)
rail(2.07, -7.79, 2.07, -4.56, 3.2)
group("Stairs")
for z, h, n in [(-3.2, 0, 9), (0, 3.2, 9), (3.2, 7.6, 12)]:
    slab("Return", 1.3, 2.5, -2.2, 0.1, (z + h) / 2)
    rise = (h - z) / (2 * n)
    for side in range(2):
        y = -2.2 + side * 1.2
        for i in range(n):
            x = -2 + 3.3 * (i if not side else n - 1 - i) / n
            top = z + rise * (i + 1 + side * n)
            box("Open tread", x, x + 3.3 / n, y, y + 1.1, top - 0.095, top, oak)
        # inclined steel stringers and guard rails, parallel to nosings
        for yy, w, lift in [
            (y + 0.1, 0.065, -0.145),
            (y + 1, 0.065, -0.145),
            (y + 0.04, 0.045, 0.94),
            (y + 1.06, 0.045, 0.94),
        ]:
            p = z + rise * 0.5 + lift if not side else h + rise * 0.5 + lift
            q = (h - z) / 2 * (-1 if side else 1)
            ob = box(
                "Stringer" if lift < 0 else "Handrail",
                -math.hypot(3.3, q) / 2,
                math.hypot(3.3, q) / 2,
                -w / 2,
                w / 2,
                -w / 2,
                w / 2,
                trim,
            )
            ob.location = (-0.35, yy, p + q / 2)
            ob.rotation_euler.y = -math.atan2(q, 3.3)
            if lift > 0:
                for i in (0, n // 2, n - 1):
                    x = -2 + 3.3 * (i + 0.5) / n
                    t = p + q * (i + 0.5) / n
                    box("Baluster", x - 0.016, x + 0.016, yy - 0.016, yy + 0.016, t - lift, t, trim)
    rail(2.44, -2.14, 2.44, 0.04, (z + h) / 2)
    rail(-1.96, 0.16, 2.56, 0.16, h)
    if h < 7:
        rail(-1.96, -2.26, 2.56, -2.26, h)
    rail(2.56, -2.2, 2.56, 0.1, h)


def low(y):
    return 5.85 + (y + 8) * 0.21


def high(y):
    return 9.98 + (y + 2.4) * 0.13


group("Envelope")
for a, b in [(-8, -4.55), (-2.6, -2.4), (-2.4, 1.38)]:
    box("West wall", -5.5, -5.28, a, b, 0, low if b <= -2.4 else 7.38, stone)
for e, f, m in [
    (0, 0.75, stone),
    (0.75, 2.7, glass),
    (2.7, 4.1, stone),
    (4.1, 5.5, glass),
    (5.5, low, stone),
]:
    box("West sunset", -5.5, -5.28, -4.55, -2.6, e, f, m)
box("Roof step", -5.28, 5.36, -2.4, -2.25, low(-2.4), 7.38, oak)
for i, (a, b) in enumerate(zip([-5.28, -3.64, -2, 0, 2, 3.68], [-3.64, -2, 0, 2, 3.68, 5.36])):
    box("South jamb", a, a + 0.085, -8, -7.86, 0, low, trim)
    for z, h in ((0, 3.02), (3.16, low)):
        if i == 2 and not z:
            box("Open slider", 0.055, 1.97, -7.855, -7.815, 0, 3.02, glass)
            box("Sliding pull", 0.09, 0.135, -7.815, -7.78, 0.79, 1.35, trim)
            continue
        box(
            "South sliding leaf" if not z and i in (0, 1, 2) else "South pane",
            a + 0.085,
            b,
            -7.96,
            -7.92,
            z,
            h,
            tint if not z and i >= 4 else glass,
        )
    box("Transom", a + 0.085, b, -8, -7.86, 3.02, 3.16, trim)
    if i < 2:
        box("Sliding pull", b - 0.1, b - 0.065, -7.99, -7.96, 0.79, 1.35, trim)
for a, b in [(-8, -6.3), (-6.3, -4.7), (-4.7, -3.55), (-3.55, -2.4), (-2.4, -1.4), (-1.4, 0), (0, 1.38)]:
    H = low if b <= -2.4 else 7.38
    box("East jamb", 5.36, 5.5, a, a + 0.1, 0, H, trim)
    for z, h in ((0, 3.02), (3.16, H)):
        if a == -1.4 and not z:
            box("Entry", 5.38, 5.47, a + 0.1, b, 0, 2.42, cedar)
            box("Pull", 5.47, 5.53, -0.19, -0.15, 0.77, 1.55, trim)
            box("Fanlight", 5.4, 5.44, a + 0.1, b, 2.42, h, glass)
        else:
            box("East pane", 5.4, 5.44, a + 0.1, b, z, h, tint if not z and b <= -4.7 else glass)
    box("Transom", 5.36, 5.5, a + 0.1, b, 3.02, 3.16, trim)
group("Attic")
cutslab("Attic and terrace", -2.4, 8, 7.6)
box("Attic north", -5.5, 5.5, 7.8, 8, 7.6, high, stone)
box("Attic west", -5.5, -5.32, -2.4, 7.8, 7.6, high, cedar)
box("Attic east", 5.31, 5.5, 4.5, 7.8, 7.6, high, cedar)
box("Terrace backdrop", 2.85, 5.31, 4.5, 4.68, 7.6, high, oak)
for i in range(5):
    x = -5.32 + 1.6 * i
    box("Clerestory frame", x, x + 0.09, -2.4, -2.23, 7.6, high, trim)
    box("Clerestory glass", x + 0.09, x + 1.6, -2.35, -2.31, 7.6, high, glass)
for a, b in [(-2.4, -0.7), (-0.7, 1), (1, 2.5), (2.5, 4.68)]:
    box("Terrace jamb", 2.68, 2.85, a, a + 0.1, 7.6, high, trim)
    box("Terrace slider" if a == 1 else "Terrace glass", 2.73, 2.78, a + 0.1, b, 7.6, high, glass)
box("Terrace pull", 2.78, 2.83, 1.17, 1.21, 8.35, 8.95, trim)
rail(2.92, -2.3, 5.39, -2.3, 7.6)
rail(5.39, -2.18, 5.39, 4.4, 7.6)
group("Roof")


def roof(n, a, b, c, d, fn, nx, ny):
    box(n + " soffit", a, b, c, d, fn, lambda y: fn(y) + 0.175, oak)
    box(n + " backing", a, b, c, d, lambda y: fn(y) + 0.175, lambda y: fn(y) + 0.25, grid)
    dx, dy = (b - a) / nx, (d - c) / ny
    for i in range(nx):
        for j in range(ny):
            ob = box(
                n + " PV",
                a + i * dx + 0.015,
                a + (i + 1) * dx - 0.015,
                c + j * dy + 0.015,
                c + (j + 1) * dy - 0.015,
                lambda y: fn(y) + 0.25,
                lambda y: fn(y) + 0.284,
                pv,
            )
            p = ob.data.polygons[1]
            assert p.normal.y < 0 and p.normal.z > 0.9
            for v in ob.data.vertices[:4]:
                x, y, z = v.co + ob.location
                assert abs(z - fn(y) - 0.25) < 1e-5


roof("South", -5.85, 6.1, -10.2, -2.4, low, 10, 5)
roof("High", -5.85, 3.18, -2.92, 8, high, 8, 7)
roof("Return", 3.18, 5.87, 4.2, 8, high, 2, 2)
assert low(-2.4) + 0.284 < 7.38
assert high(-2.4) - 7.6 > 2.25
bpy.context.view_layer.update()


# Walk through open threshold and test clearances using scene geometry.
def walk(a, b):
    v = Vector(b) - Vector(a)
    hit = S.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(a), v.normalized(), distance=v.length)
    assert not hit[0], (a, b, hit[4].name)


for h in (0.05, 1, 2):
    walk((-1, -9, h), (-1, -3, h))
    walk((5.3, -0.6, h), (4.2, -0.6, h))
    for f in (0, 3.2):
        for y in (0.25, 0.75, 1.3):
            walk((4.2, y, h + f), (-3, y, h + f))
        walk((-3, 0.75, h + f), (-3, -4.5, h + f))
    walk((3.7, 0.75, h + 3.2), (3.7, -1.38, h + 3.2))
    walk((-3, -0.5, h + 7.6), (-3, 1.7, h + 7.6))
    walk((-3, 1.7, h + 7.6), (2.66, 1.7, h + 7.6))
bpy.ops.export_scene.gltf(
    filepath=str(D / "house.glb"),
    export_format="GLB",
    export_yup=True,
    export_cameras=False,
    export_lights=False,
)


def toggle(names):
    for name in ["SiteSlope", "SiteFlat", "PergolaEast", "PergolaSouth"]:
        groups[name].hide_viewport = groups[name].hide_render = name not in names


toggle(["SiteSlope", "PergolaEast"])
S.render.engine = "CYCLES"
S.cycles.samples = 6
S.cycles.use_denoising = True
S.cycles.max_bounces = 3
S.world = bpy.data.worlds.new("Sky")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.9, 1, 1)
S.render.resolution_x = 960
S.render.resolution_y = 720
S.render.resolution_percentage = 100
S.render.image_settings.file_format = "PNG"
cam = bpy.data.cameras.new("Study")
S.camera = ob = bpy.data.objects.new("Study", cam)
S.collection.objects.link(ob)
cam.lens = 48
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 4
sun.angle = 0.05
light = bpy.data.objects.new("Sun", sun)
S.collection.objects.link(light)


def view(pos, target, source):
    ob.location = pos
    ob.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    light.rotation_euler = (-Vector(source)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


midday = (0, -1, math.tan(math.radians(70)))
view((23, -32, 17), (0, 0, 4), midday)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.region_3d.view_distance = 30
            sp.region_3d.view_location = (0, 0, 4)
            sp.region_3d.view_rotation = ob.rotation_euler.to_quaternion()
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
            sp.shading.show_cavity = True
bpy.ops.wm.save_as_mainfile(filepath=str(D / "house.blend"), compress=True)
if "--views" in sys.argv:
    for n, pos, target, src in [
        ("midday", (23, -32, 17), (0, 0, 4), midday),
        ("morning", (33, -12, 9), (0, 0, 4), (1, 0, 0.32)),
        ("roof", (-22, -21, 40), (0, 0, 5), midday),
        ("road", (17, 32, 14), (0, 1, 4), midday),
    ]:
        if n == "roof":
            toggle(["SiteFlat", "PergolaSouth"])
        view(pos, target, src)
        S.render.filepath = str(D / (n + ".png"))
        bpy.ops.render.render(write_still=True)
