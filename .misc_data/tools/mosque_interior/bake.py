"""Runs inside Blender 3.5 (over MCP, or: blender -b --factory-startup -P bake.py -- <work dir>).
Interior + original mosque as light blocker -> <work dir>/bake/{color,normal,misc,ao,light}.png. Blender = (x, z, y) of the game."""
import bpy, sys, os, math, time, json, traceback
import numpy as np
NAME = 'mosque_interior'
PASSES = (('color', 'EMIT', 'src_color.png', 1), ('misc', 'EMIT', 'src_misc.png', 1), ('normal', 'NORMAL', None, 1), ('ao', 'AO', None, 48), ('light', 'DIFFUSE', None, 96))
def coll():
    c = bpy.data.collections.get(NAME)
    if not c: c = bpy.data.collections.new(NAME); bpy.context.scene.collection.children.link(c)
    return c
def clear():
    for o in list(coll().objects): bpy.data.objects.remove(o, do_unlink=True)
    for g in (bpy.data.meshes, bpy.data.lights): [g.remove(x) for x in list(g) if x.users == 0]
def mesh(name, P, N, I, uvs, mat):
    I = I[:, [0, 2, 1]]; used = np.unique(I); k = np.zeros(len(P), int); k[used] = np.arange(len(used)); I = k[I]; P, N = P[used], N[used]
    me = bpy.data.meshes.new(name); me.from_pydata(P[:, [0, 2, 1]].tolist(), [], I.tolist()); lv = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', lv)
    for n, uv in uvs.items(): l = me.uv_layers.new(name=n); q = uv[used][lv]; l.data.foreach_set('uv', np.c_[q[:, 0], 1 - q[:, 1]].astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.use_auto_smooth = True; me.normals_split_custom_set(N[:, [0, 2, 1]][lv].tolist()); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll().objects.link(o); return o
def tex(nt, path, uv, colour=True):
    n = nt.nodes.new('ShaderNodeTexImage'); im = bpy.data.images.load(path, check_existing=True); im.reload(); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; n.image = im
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; nt.links.new(u.outputs[0], n.inputs[0]); return n
def material(name, color, normal=None, glow=None, uv='src', cull=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links; o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); L.new(tex(nt, color, uv).outputs[0], d.inputs[0]); last = d
    if normal: nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = uv; L.new(tex(nt, normal, uv, False).outputs[0], nm.inputs[1]); L.new(nm.outputs[0], d.inputs[2])
    if cull:
        t, x, g = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeNewGeometry'); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); last = x; m.use_backface_culling = True
    L.new(last.outputs[0], o.inputs[0]); return m
EYES = [(x, y, z) for x, z in ((0, .9), (0, 2.2), (0, 3.8), (0, 5.2), (-2.1, .9), (-2.1, 3.), (-2.1, 5.), (2.1, .9), (2.1, 3.), (2.1, 5.), (-2.8, 3.), (2.8, 3.)) for y in (.3, 1.2, 2.4)]
def trees(*names):
    from mathutils.bvhtree import BVHTree
    P, I, own = [], [], []; k = 0
    for n in names:
        me = bpy.data.objects[n].data; P += [v.co[:] for v in me.vertices]; I += [[i + k for i in p.vertices] for p in me.polygons]; own += [(n, p.index) for p in me.polygons]; k += len(me.vertices)
    return BVHTree.FromPolygons(P, I), own
def front(t, o, d, reach=1e9):
    """first face turned towards the eye, as the game draws it"""
    from mathutils import Vector
    o = Vector(o)
    while reach > 0:
        h, n, i, l = t.ray_cast(o, d, reach)
        if h is None: return None
        if n.dot(d) < 0: return i, h
        o = h + d * 2e-4; reach -= l + 2e-4
def visible(o, t, own):
    """triangles of the original mosque that can be seen from inside the hall"""
    from mathutils import Vector
    keep = np.zeros(len(o['I']), bool); C = o['P'][o['I']]
    for k, (i, tri) in enumerate(zip(o['I'], C)):
        g = np.cross(tri[1] - tri[0], tri[2] - tri[0]); pts = [tri.mean(0)] + [tri.mean(0) * .4 + p * .6 for p in tri]
        for p in pts:
            for e in EYES:
                e = np.array(e, float)
                if g.dot(e - p) <= 0: continue
                a, q = Vector((e[0], e[2], e[1])), Vector((p[0], p[2], p[1])); d = q - a; l = d.length; h = front(t, a, d / l, l + .01)
                if h and (h[1] - q).length < .01: keep[k] = True; break
            if keep[k]: break
    return keep
def holes(n=6000):
    """game-culled rays from the hall that reach the sky, or leave it other than through the five doors"""
    from mathutils import Vector
    t, own = trees('mi_primary', 'mi_shared', 'mi_mosque'); r = np.random.default_rng(1); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; bad = []
    for e in EYES:
        for x in d:
            h = front(t, (e[0], e[2], e[1]), Vector(x)); 
            if x[1] < -1e-6:                               # through a door in the facade?
                g = lambda z: (lambda f: (abs(e[0] + x[0] * f), e[1] + x[2] * f))((z - e[2]) / x[1]); (X, Y), (X2, Y2) = g(.37), g(.312); door = lambda X, Y: Y < 1.77 and (X < 1.05 or 1.89 < X < 2.68)
                if door(X, Y) and door(X2, Y2): continue
            if h is None or not (-3.45 < h[1][0] < 3.45 and .2 < h[1][1] < 6.3 and h[1][2] < 7.5): bad.append((e, np.round(x, 2).tolist(), None if h is None else [round(q, 2) for q in h[1]]))
    return bad, n * len(EYES)
def outside(n=60000):
    """game-culled rays from around the mosque that meet the hall although they do not pass one of the arches of the arcade (the collar behind the slit under the drum is meant to be seen)"""
    from mathutils import Vector
    t, own = trees('mi_primary', 'mi_shared', 'mi_mosque'); r = np.random.default_rng(2); bad = []
    for _ in range(n):
        a, h = r.uniform(0, 2 * math.pi), r.uniform(1, 14); e = np.array([14 * math.cos(a), 14 * math.sin(a), h]); p = np.array([r.uniform(-3.6, 3.6), r.uniform(-.5, 6.3), r.uniform(0, 7.6)]); d = p - e; d /= np.linalg.norm(d); q = front(t, e, Vector(d))
        if q and own[q[0]][0] != 'mi_mosque' and not (d[1] > 0 and q[1][2] < 2.02 and (e + d * ((-.42 - e[1]) / d[1]))[2] < 2.02) and not (abs(math.hypot(q[1][0], q[1][1] - 2.99) - 1.44) < .03 and 5.2 < q[1][2] < 5.4): bad.append([round(x, 2) for x in q[1]])
    return bad, n
def poking(step=.04):
    """points on the hall that lie outside the mosque: nothing of the mosque in front of them on the way out, up or sideways"""
    from mathutils import Vector
    t, _ = trees('mi_mosque'); trees_hall, _ = trees('mi_primary', 'mi_shared'); out = []; D = [Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h))) for h in (.35, .8, 1.2) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)] + [Vector((0, 0, 1))]; n = 0
    for o in ('mi_primary', 'mi_shared'):
        me = bpy.data.objects[o].data; me.calc_loop_triangles()
        for f in me.loop_triangles:
            a, b, c = (me.vertices[i].co for i in f.vertices); k = max(1, min(12, int(max((b - a).length, (c - a).length, (c - b).length) / step)))
            for i in range(k):
                for j in range(k - i):
                    p = a + (b - a) * ((i + 1 / 3) / k) + (c - a) * ((j + 1 / 3) / k)
                    if p.z < 2.05: continue
                    if 4.95 < p.z < 5.27 and max(abs(p.x), abs(p.y - 2.99)) > 1.50: out.append(('drum', round(p.x, 2), round(p.z, 2), round(p.y, 2)))     # the square below the drum
                    n += 1; free = sum(t.ray_cast(p, d)[0] is None for d in D)
                    if free > 6: out.append((round(p.x, 2), round(p.z, 2), round(p.y, 2), free))
    for x in np.arange(-3.3, 3.31, .1):                                 # below the aisle roof: everything stays before the rear and side walls
        for y in np.arange(.1, 2., .1):
            for o, d in ((Vector((x, 3, y)), Vector((0, 1, 0))), (Vector((0, 3 + x * .75, y)), Vector((1, 0, 0))), (Vector((0, 3 + x * .75, y)), Vector((-1, 0, 0)))):
                h, s = Vector(o), []
                while True:
                    q = trees_hall.ray_cast(h, d)
                    if q[0] is None: break
                    s.append((q[0] - o).length); h = q[0] + d * 1e-3
                m = [q for q in walk_out(t, o, d)]; n += 1
                if s and m and s[-1] > m[-1] - .005: out.append(('low', *[round(c, 2) for c in o + d * s[-1]]))
    return out, n
def walk_out(t, o, d):
    h = o.copy()
    while True:
        q = t.ray_cast(h, d)
        if q[0] is None: return
        if q[1].dot(d) > 0 and (q[0] - o).length > 2.95: yield (q[0] - o).length; return
        h = q[0] + d * 1e-3
def lamps(k=1.):
    def pt(x, y, z, w, r=.12): l = bpy.data.lights.new('mi_l', 'POINT'); l.energy = w * k; l.color = (1, .80, .56); l.shadow_soft_size = r; o = bpy.data.objects.new('mi_l', l); o.location = (x, z, y); coll().objects.link(o)
    for i in range(8): a = i * math.pi / 4; pt(1.0 * math.cos(a), 1.30, 2.99 + 1.0 * math.sin(a), 2.6)
    pt(0, 2.2, 2.99, 9, .2)
    for x, y, z in ((-2.2, 1.42, 2.99), (2.2, 1.42, 2.99), (0, 1.82, .95), (0, 1.42, 4.98)): pt(x, y, z, 6, .25)
    for s in (-1, 1):
        for z in (.92, 5.06): pt(s * 2.27, 1.40, z, 3.2)
    for i in range(16):                                      # daylight through the drum windows
        a = 2 * math.pi * (i + .5) / 16; l = bpy.data.lights.new('mi_l', 'AREA'); l.energy = 1.6 * k; l.size = .25; l.color = (1, .92, .78); o = bpy.data.objects.new('mi_l', l); o.location = (1.0 * math.cos(a), 2.99 + 1.0 * math.sin(a), 5.77); o.rotation_euler = (math.radians(75), 0, a + math.pi / 2); coll().objects.link(o)
def cycles():
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'HIP'):
        try: p.compute_device_type = t; p.get_devices()
        except TypeError: continue
        if any(d.type == t for d in p.devices):
            for d in p.devices: d.use = d.type == t
            s.cycles.device = 'GPU'; break
    w = s.world or bpy.data.worlds.new('World'); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.80, .88, 1, 1); b.inputs[1].default_value = 1.0; w.light_settings.distance = .7
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 24; return s
def setup(W, full=False):
    clear(); z = np.load(W + '/interior.npz'); o = np.load(W + '/orig.npz'); T = W + '/tex/'
    m = material('mi_source', T + 'src_color.png', T + 'src_normal.png'); b = z['bake'].astype(bool); uvs = dict(src=z['S'], atlas=z['A'])
    a = mesh('mi_primary', z['P'], z['N'], z['I'][b], uvs, m); mesh('mi_shared', z['P'], z['N'], z['I'][~b], uvs, m)
    M = lambda I: mesh('mi_mosque', o['P'], o['N'], I, dict(src=o['UV']), material('mi_mosque', W + '/s_sultan_mosque_diff_0.png', cull=True)); q = M(o['I'])
    if not full: k = visible(o, *trees('mi_primary', 'mi_shared', 'mi_mosque')); bpy.data.objects.remove(q); M(o['I'][k]); print('seen from the hall:', k.sum(), 'of', len(k), 'triangles')
    for x in bpy.context.scene.objects:                       # e.g. the cube of the start-up scene, which stands in the entrance
        if x.name not in coll().objects: x.hide_render = True
    lamps(); cycles(); return a
def bake(W, only=None):
    s = cycles(); a = bpy.data.objects['mi_primary']; w, h = [int(x) for x in np.load(W + '/interior.npz')['size']]; os.makedirs(W + '/bake', exist_ok=True)
    for o in bpy.context.view_layer.objects: o.select_set(o == a)
    bpy.context.view_layer.objects.active = a; a.data.uv_layers.active = a.data.uv_layers['atlas']; a.data.uv_layers['atlas'].active_render = True
    bpy.data.objects['mi_shared'].hide_render = False; b = s.render.bake; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = True; b.use_selected_to_active = False; b.target = 'IMAGE_TEXTURES'; b.normal_space = 'TANGENT'; m = a.data.materials[0]; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); T = W + '/tex/'; base = out.inputs[0].links[0].from_socket
    for name, kind, src, spp in PASSES:
        if only and name not in only: continue
        t = time.time(); old = bpy.data.images.get('mi_' + name)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new('mi_' + name, w, h, alpha=False, float_buffer=name == 'light'); im.colorspace_settings.name = 'sRGB' if name == 'color' else 'Non-Color' if name != 'light' else 'Linear'
        n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; nt.nodes.active = n; extra = []
        if src: e = nt.nodes.new('ShaderNodeEmission'); q = tex(nt, T + src, 'src', name == 'color'); nt.links.new(q.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0]); extra = [e, q]
        s.cycles.samples = spp; kw = dict(pass_filter={'DIRECT', 'INDIRECT'}) if kind == 'DIFFUSE' else {}
        bpy.ops.object.bake(type=kind, **kw)
        if extra: nt.links.new(base, out.inputs[0]); [nt.nodes.remove(x) for x in extra]
        if name == 'light': px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); np.save(W + '/bake/light.npy', px.reshape(h, w, 4)[::-1, :, :3].astype(np.float16))
        else: im.filepath_raw = W + f'/bake/{name}.png'; im.file_format = 'PNG'; im.save()
        print(name, round(time.time() - t, 1), 's'); JOB.setdefault('done', []).append((name, round(time.time() - t, 1)))
JOB = bpy.app.driver_namespace.setdefault('mi_job', {})
def later(fn, *a):
    JOB.clear(); JOB['state'] = 'running'
    def run():
        try: fn(*a); JOB['state'] = 'done'
        except Exception: JOB['state'] = traceback.format_exc()
    bpy.app.timers.register(run, first_interval=.2)
if __name__ == '__main__' and '--' in sys.argv: W = sys.argv[sys.argv.index('--') + 1]; setup(W); bake(W)
