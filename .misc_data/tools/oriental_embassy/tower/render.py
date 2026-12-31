"""Preview render in Cycles.
blender -b --python render.py -- <texture dir> <out.png> <view> [samples] [scale %] [lod]     view: main, front, back, portal, crown, night, top, street, corner, banner, gallery, slope and uphill (hillside)
With a lod (0..3) it draws the shipped .rdm and DDS files instead of the draft, back faces culled as in the game.
Runs in Blender 3.5 and 4.x.
"""
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

TEX, OUT, VIEW, *rest = sys.argv[sys.argv.index("--") + 1:]
SAMPLES = int(rest[0]) if rest else 48
SCALE = int(rest[1]) if len(rest) > 1 else 50
GAME = int(rest[2]) if len(rest) > 2 else None
MAPS = os.path.join(HERE, "../../../../data/graphics/buildings/orient/oriental_embassy/maps")
RDM = os.path.join(HERE, "../../../../data/graphics/buildings/orient/oriental_embassy/rdm")
night = VIEW == "night"
NEW = bpy.app.version >= (4, 1, 0)
EMIT = "Emission Color" if NEW else "Emission"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# steepest plots of the Old World: the ground reaches 0.54 above and below the middle at the corners
hill = (lambda x, y: .12 * y - .10 * x) if VIEW == "slope" else (lambda x, y: -.12 * y - .10 * x) if VIEW == "uphill" else (lambda x, y: 0.0)  # height of the ground


def add(name, faces, mat, smooth=True):
    verts, idx, polys, uvs, sm = [], {}, [], [], []
    for pts, uv, s in faces:
        row, seen = [], set()
        for p, u in zip(pts, uv):
            k = tuple(round(c, 4) for c in p)
            if k in seen:
                continue
            seen.add(k)
            if k not in idx:
                idx[k] = len(verts)
                verts.append(k)
            row.append((idx[k], u))
        if len(row) > 2:
            polys.append([i for i, _ in row])
            uvs += [c for _, u in row for c in u]
            sm.append(s)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    if uvs:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs)
    me.polygons.foreach_set("use_smooth", sm)
    if NEW:
        me.set_sharp_from_angle(angle=math.radians(50))
    else:
        me.use_auto_smooth, me.auto_smooth_angle = True, math.radians(50)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def atlas_material():
    mat = bpy.data.materials.new("embassy")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED") if nt.nodes else nt.nodes.new("ShaderNodeBsdfPrincipled")

    def img(k, color=False):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(TEX, f"embassy_tower_{k}.png"))
        n.image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        return n
    diff = img("diff", True)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1
    mul.inputs[7].default_value = (.75, .75, .75, 1)  # cDiffuseColor of the mod's buildings
    nt.links.new(diff.outputs[0], mul.inputs[6])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(diff.outputs[1], bsdf.inputs["Alpha"])
    nt.links.new(img("metal").outputs[0], bsdf.inputs["Metallic"])
    inv = nt.nodes.new("ShaderNodeMapRange")
    inv.inputs[3].default_value, inv.inputs[4].default_value = .92, .22
    nt.links.new(img("gloss").outputs[0], inv.inputs[0])
    nt.links.new(inv.outputs[0], bsdf.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .55, .02
    nt.links.new(img("height").outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    if night:
        glow = nt.nodes.new("ShaderNodeMath")
        glow.operation = "MULTIPLY"
        glow.inputs[1].default_value = 3.2
        nt.links.new(img("glow").outputs[0], glow.inputs[0])
        warm = nt.nodes.new("ShaderNodeMix")  # lamp light; in game this is cEmissiveColor
        warm.data_type, warm.blend_type = "RGBA", "MULTIPLY"
        warm.inputs[0].default_value = 1
        warm.inputs[7].default_value = (1, .50, .17, 1)
        nt.links.new(diff.outputs[0], warm.inputs[6])
        nt.links.new(warm.outputs[2], bsdf.inputs[EMIT])
        nt.links.new(glow.outputs[0], bsdf.inputs["Emission Strength"])
    return mat


def plain(name, col, rough=.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    return mat


def shipped(lod):
    """object from the shipped mesh, with its own normals and the shipped textures"""
    b = open(os.path.join(RDM, f"oriental_embassy_tower_lod{lod}.rdm"), "rb").read()
    u = lambda o: struct.unpack_from("<I", b, o)[0]
    e = u(32)
    vb, ib = u(e + 12), u(e + 16)
    raw = np.frombuffer(b, np.uint8, u(vb - 8) * 24, vb).reshape(-1, 24)
    half = raw.copy().view(np.float16).astype(np.float32)
    P, uv = half[:, :3], half[:, 10:12]
    d = raw[:, 8:20].reshape(-1, 3, 4)[:, :, :3] / 127.5 - 1
    tri = np.frombuffer(b, "<u2", u(ib - 8), ib).reshape(-1, 3)
    p, t = P[tri], uv[tri]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    e1, e2, a, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    det = (a[:, 0] * c[:, 1] - c[:, 0] * a[:, 1])[:, None]
    ok = (np.abs(det[:, 0]) > 1e-9) & (np.linalg.norm(n, axis=1) > 1e-6)
    det = np.where(np.abs(det) > 1e-9, det, 1)
    du, dv = (e1 * c[:, 1:] - e2 * a[:, 1:]) / det, (e2 * a[:, :1] - e1 * c[:, :1]) / det
    good = [float(((x * d[tri][:, :, k].sum(1)).sum(1) * s > 0)[ok].mean()) for k, x, s in ((0, n, 1), (1, du, -1), (2, dv, -1))]
    flags = raw[:, 8:20].reshape(-1, 3, 4)
    print("CHECK lod", lod, "verts", len(P), "tris", len(tri), "max index", tri.max(), "winding/T/B agree", good, "flag byte", bool(((flags[:, :, 2] < 128) == (flags[:, :, 3] == 1)).all()),
          "uv", uv.min(0), uv.max(0), "finite", bool(np.isfinite(half[:, [0, 1, 2, 10, 11]]).all()))
    me = bpy.data.meshes.new("game")
    order = tri[:, ::-1]  # the axis swap mirrors
    me.from_pydata(P[:, [0, 2, 1]].tolist(), [], order.tolist())
    uvs = uv[order.ravel()].copy()
    uvs[:, 1] = 1 - uvs[:, 1]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs.ravel())
    if not NEW:
        me.use_auto_smooth = True
    me.normals_split_custom_set(d[:, 0][order.ravel()][:, [0, 2, 1]].tolist())
    mat = bpy.data.materials.new("game")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")

    def img(k, color=False):
        q = nt.nodes.new("ShaderNodeTexImage")
        q.image = bpy.data.images.load(os.path.join(MAPS, f"oriental_embassy_tower_{k}_{min(lod, 2)}.dds"))
        q.image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        q.image.alpha_mode = "CHANNEL_PACKED"
        return q

    def math_(op, x, y):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = op
        for i, w in enumerate((x, y)):
            if isinstance(w, float):
                q.inputs[i].default_value = w
            else:
                nt.links.new(w, q.inputs[i])
        return q.outputs[0]
    diff, norm, metal = img("diff", True), img("norm"), img("metal")
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    nt.links.new(diff.outputs[0], mul.inputs[0])
    nt.links.new(math_("MULTIPLY", metal.outputs[1], .75), mul.inputs["Scale"])
    nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])
    front = math_("SUBTRACT", 1.0, nt.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"])
    nt.links.new(math_("MULTIPLY", front, math_("GREATER_THAN", diff.outputs[1], .4)), bsdf.inputs["Alpha"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(metal.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(math_("SUBTRACT", .92, math_("MULTIPLY", norm.outputs[1], .7)), bsdf.inputs["Roughness"])
    s2, com, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeCombineColor"), nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(norm.outputs[0], s2.inputs[0])
    nt.links.new(s2.outputs[0], com.inputs[0])
    nt.links.new(s2.outputs[1], com.inputs[1])
    com.inputs[2].default_value = .95
    nt.links.new(com.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    if night:  # what the glow shader does: grey of the diffuse, times a fixed orange
        bw, col = nt.nodes.new("ShaderNodeRGBToBW"), nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(diff.outputs[0], bw.inputs[0])
        for i, f in enumerate((.9 * 1.88, .3 * 1.88, 0.0)):  # cEmissiveColor 1.333 is a gamma value
            nt.links.new(math_("MULTIPLY", bw.outputs[0], f), col.inputs[i])
        s3 = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(img("mask").outputs[0], s3.inputs[0])
        nt.links.new(col.outputs[0], bsdf.inputs[EMIT])
        level = math_("MINIMUM", 1.0, math_("MULTIPLY", math_("MULTIPLY", s3.outputs[0], s3.outputs[0]), 11.4))
        nt.links.new(math_("MULTIPLY", level, 4.0), bsdf.inputs["Emission Strength"])
    me.materials.append(mat)
    ob = bpy.data.objects.new("game", me)
    sc.collection.objects.link(ob)

    # the banner cloth at rest: 60 byte vertices, one sheet seen from both sides, hung twice
    b = open(os.path.join(RDM, "oriental_embassy_tower_banner_cloth.rdm"), "rb").read()
    e = u(32)
    vb, ib = u(e + 12), u(e + 16)
    v = np.frombuffer(b, np.uint8, u(vb - 8) * 60, vb).reshape(-1, 60)[:, :56].copy().view("<f4")
    tri = np.frombuffer(b, "<u2", u(ib - 8), ib).reshape(-1, 3)
    c = bpy.data.materials.new("cloth")
    c.use_nodes = True
    q, bs = c.node_tree.nodes.new("ShaderNodeTexImage"), next(x for x in c.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    q.image = bpy.data.images.load(os.path.join(MAPS, "oriental_embassy_tower_diff_0.dds"))
    q.image.colorspace_settings.name = "sRGB"
    q.image.alpha_mode = "CHANNEL_PACKED"
    cut = c.node_tree.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = .4
    c.node_tree.links.new(q.outputs[1], cut.inputs[0])
    c.node_tree.links.new(cut.outputs[0], bs.inputs["Alpha"])
    c.node_tree.links.new(q.outputs[0], bs.inputs["Base Color"])
    for x, y, z in m.banners:
        add("cloth", [([(x + v[i, 0], y + v[i, 2], z + v[i, 1]) for i in t], [(v[i, 12], 1 - v[i, 13]) for i in t], False) for t in tri[:, ::-1].tolist()], c)

    g = bpy.data.materials.new("decal")
    g.use_nodes = True
    nt = g.node_tree
    q = nt.nodes.new("ShaderNodeTexImage")
    q.image = bpy.data.images.load(os.path.join(MAPS, "oriental_embassy_tower_ground_diff_0.dds"))
    q.image.colorspace_settings.name = "sRGB"
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = .9
    nt.links.new(q.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(q.outputs[1], bsdf.inputs["Alpha"])
    c = [(-3, -2), (3, -2), (3, 2), (-3, 2)]  # image row 0 is the +z edge
    add("decal", [([(*x, .012 + hill(*x)) for x in c], [(0, 0), (1, 0), (1, 1), (0, 1)], False)], g)


m = model.build()
xs = [[p[k] for f in m.faces for p in f[0]] for k in range(3)]
print("STATS tris", m.tris(), "box", [(round(min(x), 2), round(max(x), 2)) for x in xs])
if GAME is None:
    add("embassy", m.faces, atlas_material())
else:
    shipped(GAME)

ground = [([(x, y, hill(x, y)) for x, y in ((-900, -900), (900, -900), (900, 900), (-900, 900))], [(0, 0)] * 4, False)]
add("ground", ground, plain("ground", (.30, .29, .27)))
if GAME is None:
    lot = [([(-3, -2, .012), (3, -2, .012), (3, 2, .012), (-3, 2, .012)], [(x * model.PX / model.N, 1 - (254 - (y + 2) * 63) / model.N) for x, y in ((-3, -2), (3, -2), (3, 2), (-3, 2))], False)]
    add("lot", lot, bpy.data.materials["embassy"])

# camera: target, azimuth from the street side, elevation, distance, focal length, resolution
VIEWS = {
    "top": ((0, 0, 7), 32, 52, 36, 50, (1500, 1600)),
    "main": ((.5, 0, 8.35), 32, 19, 33, 58, (1500, 2000)), "front": ((0, 0, 7.8), 0, 5, 40, 70, (1200, 1900)),
    "back": ((0, 0, 7.4), 205, 30, 36, 58, (1200, 1600)), "uphill": ((0, 0, 2.0), 38, 24, 15, 50, (1600, 1100)), "corner": ((2.2, -1.7, .35), 24, 36, 4.6, 50, (1800, 1100)), "banner": ((-.3, -.9, 5.5), -14, 34, 7, 50, (1600, 1000)), "gallery": ((0, .36, 13.4), 6, 44, 9, 50, (1400, 1200)), "street": ((-.6, -1.6, .7), 14, 34, 9, 50, (1800, 1100)), "slope": ((0, 0, 2.0), 38, 14, 15, 50, (1600, 1100)), "portal": ((0, -.8, 2.1), 16, 12, 12.5, 58, (1600, 1300)),
    "crown": ((0, .4, 12), 30, 20, 15, 62, (1300, 1500)), "night": ((.3, 0, 8.4), 32, 13, 33, 58, (1500, 2000)),
}
tgt, az, el, dist, lens, res = VIEWS[VIEW]
az, el = math.radians(az), math.radians(el)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
cam.location = Vector(tgt) + d * dist
cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
cam.data.lens = lens
sc.camera = cam

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)
sun.rotation_euler = Vector((-.62, -.72, .85)).to_track_quat("Z", "Y").to_euler()
sun.data.angle = math.radians(1.2)
sun.data.energy, sun.data.color = (.5, (.55, .66, 1)) if night else (4.0, (1, .94, .85))
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None) or nt.nodes.new("ShaderNodeBackground")
out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None) or nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(bg.outputs[0], out.inputs[0])
ramp, tc, sep = nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs[2], ramp.inputs[0])
nt.links.new(ramp.outputs[0], bg.inputs[0])
lo, hi = ((.16, .10, .13, 1), (.012, .02, .06, 1)) if night else ((.72, .75, .78, 1), (.30, .44, .68, 1))
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lo, hi
ramp.color_ramp.elements[1].position = .55
bg.inputs[1].default_value = .8 if night else .85

sc.render.engine = "CYCLES"
pref = bpy.context.preferences
if "cycles" not in pref.addons:
    bpy.ops.preferences.addon_enable(module="cycles")
cp = pref.addons["cycles"].preferences
cp.compute_device_type = "OPTIX"
cp.get_devices()
for dev in cp.devices:
    dev.use = dev.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "AgX" if NEW else "Filmic"
sc.view_settings.look = "AgX - Medium High Contrast" if NEW else "Medium High Contrast"
sc.view_settings.exposure = .9 if night else .15
sc.render.resolution_x, sc.render.resolution_y = res
sc.render.resolution_percentage = SCALE
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT)
