# DROP TABLE: a real dinner table made only with code.  z up, camera looks along +y, metres.
import bpy, bmesh, math, random, sys, pathlib
import numpy as np
from mathutils import Vector, Matrix, Euler
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H))
import eye
TW, TL, TT, TOP = 1.02, 2.0, .045, .76               # table: width, length, board thickness, height
ROWS = [-.72, -.24, .24, .72]; COLS = [-.30, .30]
MATS = {}

class G:
    """tiny helper around a node tree"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; MATS[name] = s.m
    def n(s, kind, **k):
        o = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a.startswith('_'): o.inputs[a[1:].replace('_', ' ')].default_value = v
            else: setattr(o, a, v)
        return o
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, **k):
        for a, v in k.items(): s.b.inputs[a.replace('_', ' ')].default_value = v
        return s
    def coord(s, scale=(1, 1, 1)):
        a = s.n('Attribute', attribute_name='oc'); m = s.n('Mapping'); m.inputs['Scale'].default_value = scale; s.l(a.outputs['Vector'], m.inputs[0]); return m.outputs[0]
    def noise(s, v, scale, detail=6, rough=.6, dist=0.):
        o = s.n('TexNoise', _Scale=scale, _Detail=detail, _Roughness=rough, _Distortion=dist); s.l(v, o.inputs['Vector']); return o.outputs[0]
    def ramp(s, f, stops):
        o = s.n('ValToRGB'); e = o.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
        s.l(f, o.inputs[0]); return o.outputs[0]
    def bump(s, f, strength, dist=.002):
        o = s.n('Bump', _Strength=strength, _Distance=dist); s.l(f, o.inputs['Height']); s.l(o.outputs[0], s.b.inputs['Normal'])

def materials():
    for nm, dark, mid, lite in (('wood', (.035, .013, .005), (.12, .046, .017), (.23, .10, .04)), ('floor', (.012, .008, .006), (.035, .022, .015), (.065, .042, .028))):
        g = G(nm); v = g.coord((14, 1.1, 14)); a = g.noise(v, 2.2, 8, .62, 1.2); fine = g.noise(g.coord((160, 5, 160)), 3, 4, .7)
        mx = g.n('Math', operation='MULTIPLY_ADD'); g.l(fine, mx.inputs[0]); mx.inputs[1].default_value = .28; g.l(a, mx.inputs[2])
        g.l(g.ramp(mx.outputs[0], [(.42, dark), (.62, mid), (.80, lite)]), g.b.inputs['Base Color'])
        g.l(g.ramp(fine, [(.3, (.30,) * 3), (.7, (.48,) * 3)]), g.b.inputs['Roughness']); g.bump(mx.outputs[0], .35, .0015)
    g = G('raw'); v = g.coord((60, 2, 60)); a = g.noise(v, 3, 6, .7); g.l(g.ramp(a, [(.3, (.30, .16, .07)), (.7, (.62, .40, .21))]), g.b.inputs['Base Color']); g.set(Roughness=.85); g.bump(a, 1., .006)
    G('china').set(Base_Color=(.80, .77, .71, 1), Roughness=.13, Coat_Weight=.6, Coat_Roughness=.04, Subsurface_Weight=.08, Subsurface_Scale=.004)
    G('chinaraw').set(Base_Color=(.86, .83, .77, 1), Roughness=.75)
    G('gold').set(Base_Color=(.95, .60, .22, 1), Metallic=1., Roughness=.17)
    G('silver').set(Base_Color=(.86, .84, .80, 1), Metallic=1., Roughness=.16)
    g = G('brass').set(Metallic=1.); a = g.noise(g.coord(), 26, 5); g.l(g.ramp(a, [(.35, (.42, .23, .07)), (.65, (.83, .55, .20))]), g.b.inputs['Base Color']); g.l(g.ramp(a, [(.3, (.38,) * 3), (.7, (.17,) * 3)]), g.b.inputs['Roughness'])
    G('glass').set(Base_Color=(1, 1, 1, 1), Transmission_Weight=1., Roughness=.0, IOR=1.46)
    G('wine').set(Base_Color=(.32, .004, .018, 1), Transmission_Weight=.85, Roughness=.02, IOR=1.34)
    G('wax').set(Base_Color=(.88, .80, .64, 1), Roughness=.45, Subsurface_Weight=.6, Subsurface_Radius=(.02, .01, .005), Subsurface_Scale=.6)
    g = G('orange').set(Roughness=.38, Subsurface_Weight=.12, Subsurface_Scale=.01); g.l(g.ramp(g.noise(g.coord(), 14, 3), [(.3, (.78, .19, .012)), (.75, (.90, .33, .02))]), g.b.inputs['Base Color'])
    vo = g.n('TexVoronoi', _Scale=420.); g.l(g.coord(), vo.inputs['Vector']); g.bump(vo.outputs[0], .6, .0016)
    g = G('leaf').set(Base_Color=(.03, .10, .02, 1), Roughness=.4)
    g = G('rope'); a = g.noise(g.coord((1, 1, .3)), 420, 4, .7); g.l(g.ramp(a, [(.3, (.20, .12, .055)), (.7, (.55, .38, .20))]), g.b.inputs['Base Color']); g.set(Roughness=.95); g.bump(a, .8, .002)
    g = G('wall').set(Roughness=.92); a = g.noise(g.coord(), 1.6, 9, .62); g.l(g.ramp(a, [(.3, (.020, .030, .030)), (.72, (.070, .092, .088))]), g.b.inputs['Base Color']); g.bump(a, .5, .02)
    g = G('flame'); e = g.n('Emission', _Color=(1., .42, .10, 1), _Strength=38.); g.l(e.outputs[0], g.t.nodes['Material Output'].inputs[0])

# ------------------------------------------------------------------ mesh makers: every maker returns a closed bmesh at its place
def new(): return bmesh.new()
def lathe(prof, at=(0, 0, 0), seg=64, mats=None):
    """closed profile [(r, z)] turned round z; mats: material index per profile edge"""
    b = new(); P = len(prof); rings = []
    for r, z in prof: rings.append([b.verts.new((0, 0, z))] if r < 1e-6 else [b.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for k in range(P - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(seg):
            j = (i + 1) % seg; q = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]; q = list(dict.fromkeys(q))
            if len(q) > 2: f = b.faces.new(q); f.smooth = True; f.material_index = mats[k] if mats else 0
    bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.translate(b, verts=b.verts, vec=at); return b
def box(size, at, bev=.004, seg=3):
    b = new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, verts=b.verts, vec=size)
    if bev: bmesh.ops.bevel(b, geom=b.edges[:] + b.verts[:], offset=bev, segments=seg, profile=.5, affect='EDGES')
    bmesh.ops.translate(b, verts=b.verts, vec=at); return b
def smoothprof(pts, n=5):
    """Catmull-Rom through the points"""
    p = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; a = [np.array(q, float) for q in p[i - 1:i + 3]]
            out.append(tuple(np.maximum(.5 * ((2 * a[1]) + (a[2] - a[0]) * t + (2 * a[0] - 5 * a[1] + 4 * a[2] - a[3]) * t * t + (3 * a[1] - a[0] - 3 * a[2] + a[3]) * t ** 3), (0, -9))))
    return out + [tuple(pts[-1])]
def plate(at, r=.128):
    s = r / .128
    p = [(0, .004), (.070, .004), (.076, .0), (.082, .0), (.086, .005), (.108, .013), (.1265, .019), (.128, .0205), (.1265, .022), (.118, .0198), (.106, .0165), (.088, .0095), (.080, .0082), (0, .0078)]
    return lathe([(a * s, z) for a, z in p], at, 72, [0, 0, 0, 0, 0, 0, 2, 2, 2, 0, 0, 0, 0])
def glass(at):
    out = smoothprof([(.034, .0012), (.030, .003), (.008, .006), (.0042, .016), (.0038, .050), (.0044, .082), (.014, .092), (.032, .112), (.0385, .136), (.036, .165), (.0315, .192)], 4)
    inn = smoothprof([(.0305, .192), (.0350, .165), (.0374, .136), (.0308, .113), (.013, .0945), (0, .0925)], 4)
    return lathe([(0, 0), (.034, 0)] + out + inn, at, 48)
def wine(at): return lathe([(0, .0927)] + smoothprof([(.0128, .0947), (.0306, .1132), (.0368, .131)], 4) + [(0, .131)], at, 48)
def blade(outline, thick, at, rot=0., bend=None):
    """flat outline (x across, y along) made solid, bent by z = bend(y)"""
    b = new(); vs = [b.verts.new((x, y, 0)) for x, y in outline]; f = b.faces.new(vs); r = bmesh.ops.extrude_face_region(b, geom=[f])
    bmesh.ops.translate(b, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, thick)); bmesh.ops.triangulate(b, faces=b.faces)
    bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .02], cuts=3); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for v in b.verts: v.co.z += bend(v.co.y) if bend else 0
    bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, 'Z')); bmesh.ops.translate(b, verts=b.verts, vec=at); return b
def fork(at, rot=0.):
    R = [(.0035, -.095), (.0055, -.090), (.0045, -.03), (.0028, .012), (.0045, .026), (.0115, .040), (.0125, .052), (.0125, .094), (.0095, .094), (.0092, .056), (.0060, .056), (.0056, .096), (.0026, .096), (.0022, .056)]
    return blade(R + [(-x, y) for x, y in R[::-1]], .0022, at, rot, lambda y: .010 * math.sin(max(0, y) / .096 * 2.6) ** 2 + .001)
def knife(at, rot=0.): return blade([(-.005, -.105), (.005, -.105), (.0055, -.02), (.0095, 0), (.0105, .07), (.006, .100), (-.002, .108), (-.0045, .09), (-.005, 0)], .0026, at, rot)
def blob(r, at, sq=1., seg=40, noise=0.):
    b = new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=r)
    for v in b.verts: u = v.co.normalized(); k = 1 - .05 * math.exp(-((1 - abs(u.z)) / .02)); v.co = Vector((u.x, u.y, u.z * sq)) * r * k
    for f in b.faces: f.smooth = True
    bmesh.ops.translate(b, verts=b.verts, vec=at); return b
LEG = [(0, 0), (.020, 0), (.026, .012), (.027, .05), (.018, .085), (.024, .11), (.030, .20), (.038, .40), (.030, .52), (.022, .555), (.034, .575), (.034, .59), (.024, .605), (.036, .625), (.036, .632), (0, .632)]

def commit(b, name, mats, col=None, smooth_angle=None):
    """bmesh -> object whose origin is its centre; keeps the original place in the attribute 'oc' so textures stick to broken pieces"""
    lay = b.verts.layers.float_vector.get('oc') or b.verts.layers.float_vector.new('oc')
    if not b.verts: return None
    if all(v[lay].length == 0 for v in b.verts):
        for v in b.verts: v[lay] = v.co
    c = sum((v.co for v in b.verts), Vector()) / len(b.verts); bmesh.ops.translate(b, verts=b.verts, vec=-c)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(MATS[m])
    o = bpy.data.objects.new(name, me); o.location = c; (col or bpy.context.scene.collection).objects.link(o); return o

def table_parts():
    """[(kind, bmesh, materials)] of the whole laid table, standing on z=0"""
    P = []; n = 5; w = TW / n; R = random.Random(4)
    for i in range(n):
        b = box((w - .0015, TL, TT), (-TW / 2 + w * (i + .5), 0, TOP - TT / 2), .0035); L = b.verts.layers.float_vector.new('oc'); sh = Vector((R.uniform(-9, 9), R.uniform(-9, 9), 0))
        for v in b.verts: v[L] = v.co + sh
        P.append(('board', b, ['wood', 'raw']))
    ax, ay = TW / 2 - .085, TL / 2 - .10; zt = TOP - TT - .05
    for sx in (-1, 1):
        P.append(('rail', box((.024, 2 * ay - .06, .095), (sx * ax, 0, zt), .002), ['wood', 'raw']))
        for sy in (-1, 1):
            P.append(('leg', lathe([(0, 0)] + smoothprof(LEG[1:-1], 4) + [(0, .632)], (sx * ax, sy * ay, 0), 32), ['wood', 'raw'])); P.append(('block', box((.072, .072, .083), (sx * ax, sy * ay, .632 + .0415), .003), ['wood', 'raw']))
    for sy in (-1, 1): P.append(('rail', box((2 * ax - .075, .024, .095), (0, sy * ay, zt), .002), ['wood', 'raw']))
    for i, (k, b, m) in enumerate(P):                          # the grain runs along each piece
        if k == 'board': continue
        L = b.verts.layers.float_vector.get('oc') or b.verts.layers.float_vector.new('oc'); sz = [max(v.co[a] for v in b.verts) - min(v.co[a] for v in b.verts) for a in range(3)]; a = 2 if k in ('leg', 'block') else sz.index(max(sz))
        for v in b.verts: c = v.co; v[L] = Vector((c.x, c.z, c.y) if a == 2 else (c.y, c.x, c.z) if a == 0 else c) + Vector((i * 1.7, i * .9, 0))
    z = TOP + .0006
    for y in ROWS:
        for x in COLS:
            s = 1 if x > 0 else -1; px = s * .345
            P.append(('plate', plate((px, y, z)), ['china', 'chinaraw', 'gold'])); P.append(('plate', plate((px, y, z + .0105), .092), ['china', 'chinaraw', 'gold']))
            P.append(('glass', glass((s * .17, y + .13, z)), ['glass'])); P.append(('wine', wine((s * .17, y + .13, z)), ['wine']))
            P.append(('silver', fork((px + .01 * s, y - .158, z), math.radians(90 * -s)), ['silver'])); P.append(('silver', knife((px, y + .158, z), math.radians(90 * -s)), ['silver']))
    for y in (-.5, .5):
        stick = smoothprof([(.052, 0), (.054, .006), (.040, .014), (.016, .026), (.011, .05), (.018, .075), (.010, .10), (.012, .15), (.026, .168), (.027, .178), (.013, .182)], 4)
        P.append(('stick', lathe([(0, 0)] + stick + [(0, .182)], (0, y, z), 48), ['brass'])); h = .15 if y < 0 else .12
        P.append(('candle', lathe([(0, .183)] + smoothprof([(.0105, .183), (.0105, .183 + h * .6), (.0102, .183 + h), (.0085, .185 + h), (.005, .183 + h - .002)], 4) + [(0, .183 + h - .003)], (0, y, z), 28), ['wax']))
        P.append(('flame', lathe([(0, .19 + h)] + smoothprof([(.0028, .193 + h), (.0050, .201 + h), (.0036, .214 + h), (.0008, .232 + h)], 5) + [(0, .234 + h)], (0, y, z), 20), ['flame']))
    P.append(('bowl', lathe(smoothprof([(.0, .0), (.050, .0), (.052, .008), (.095, .030), (.135, .070), (.140, .078)], 4) + smoothprof([(.136, .078), (.128, .066), (.090, .034), (.045, .014), (0, .012)], 4), (0, 0, z), 64), ['brass']))
    for i, (x, y, h) in enumerate([(.055, .0, .052), (-.030, .050, .053), (-.032, -.048, .052), (.012, .006, .112), (.072, .070, .080), (-.088, .004, .079), (.060, -.072, .080)]): P.append(('fruit', blob(.0385 + .002 * (i % 3), (x, y, z + h), .95), ['orange']))
    return P

def room(sc):
    n = 13; w = .24; R = random.Random(9)
    for i in range(-n, n):
        for k in range(-2, 4):
            L = 1.9; b = box((w - .003, L - .003, .03), (w * (i + .5), L * (k + .5 * (i % 2)), -.015), .002, 2); la = b.verts.layers.float_vector.new('oc'); sh = Vector((R.uniform(-9, 9), R.uniform(-9, 9), 0))
            for v in b.verts: v[la] = v.co + sh
            commit(b, 'floor', ['floor'])
    commit(box((12, .1, 7), (0, 4.4, 3.4), 0), 'wall', ['wall']); commit(box((6.6, .025, .16), (0, 4.34, .08), .004), 'skirt', ['floor'])

def light(sc, kind, at, tgt, power, col, size=1., sy=None):
    d = bpy.data.lights.new('l', kind); o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); d.energy = power; d.color = col; o.location = at
    if kind == 'AREA': d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy or size; o.rotation_euler = (Vector(tgt) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    else: d.shadow_soft_size = size
    return o
def lights(sc, z=0.):
    light(sc, 'AREA', (-2.6, -1.2, 3.6 + z * .5), (0, 0, .7 + z), 310, (1., .80, .58), 1.1, 1.6); light(sc, 'AREA', (2.8, 2.6, 2.7), (0, .2, .7 + z), 190, (.50, .74, 1.), .7, 2.2); light(sc, 'AREA', (0, -4.5, 2.2), (0, 0, .8), 40, (1., .88, .76), 3)
    light(sc, 'AREA', (-1.2, 3.2, 3.6), (0, 4.4, 1.2), 70, (1., .66, .38), .8)

def camera(sc, at, tgt, lens=50, f=2.8, focus=None):
    d = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', d); sc.collection.objects.link(o); sc.camera = o; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.lens = lens; o.location = at
    o.rotation_euler = (Vector(tgt) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); d.dof.use_dof = True; d.dof.aperture_fstop = f; d.dof.focus_distance = (Vector(focus or tgt) - Vector(at)).length; return o
def rope(sc, a, b, r=.011):
    """three strands twisted together"""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = int(L / .008)
    for s in range(3):
        cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r * .56; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(n - 1)
        for i in range(n): p = a.lerp(b, i / (n - 1)); w = i * .008 / .06 * 2 * math.pi + s * 2 * math.pi / 3; sp.points[i].co = (p.x + r * .55 * math.cos(w), p.y + r * .55 * math.sin(w), p.z, 1)
        o = bpy.data.objects.new('rope', cu); sc.collection.objects.link(o); cu.materials.append(MATS['ropeg'])
def start(samples, pct):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.preferences.addon_enable(module='cycles'); eye.cycles(sc, samples, pct); c = sc.cycles; c.max_bounces = 10; c.transmission_bounces = 10; c.glossy_bounces = 5; c.diffuse_bounces = 4
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .013, .016, 1); materials()
    g = G('ropeg'); c = g.n('TexCoord'); n = g.noise(c.outputs['Object'], 300, 4, .7); g.l(g.ramp(n, [(.3, (.20, .12, .055)), (.7, (.55, .38, .20))]), g.b.inputs['Base Color']); g.set(Roughness=.95); g.bump(n, .8, .002)
    return sc
