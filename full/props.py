# everything on and around the table: food, napkins, bottle, ring bolts, tied ropes.  All made in code.
from world import *
import world as Wd
from mathutils import noise as mn, Quaternion
Z0 = TOP + .0006
def nz(p, s, seed=0.): return mn.noise(Vector(p) * s + Vector((seed, seed * 1.7, -seed)))
def oc_set(b, fn=None, sh=(0, 0, 0)):
    L = b.verts.layers.float_vector.get('oc') or b.verts.layers.float_vector.new('oc')
    for v in b.verts: v[L] = (fn(v.co) if fn else v.co) + Vector(sh)
    return b
def smooth(b):
    for f in b.faces: f.smooth = True
    return b
def move(b, at=(0, 0, 0), rot=0., tilt=None):
    if tilt: bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Euler(tilt).to_matrix())
    if rot: bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, 'Z'))
    bmesh.ops.translate(b, verts=b.verts, vec=at); return b
def join(a, b, mat=None):
    """copy b into a"""
    me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); n = len(a.faces); a.from_mesh(me); bpy.data.meshes.remove(me); a.faces.ensure_lookup_table()
    if mat is not None:
        for f in a.faces[n:]: f.material_index = mat
    return a
def frames_along(P):
    """parallel-transport frames for a polyline (n,3)"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; u = np.cross(T[0], (0, 0, 1.)); u = np.cross(T[0], (1., 0, 0)) if np.linalg.norm(u) < .1 else u; u /= np.linalg.norm(u); U = [u]
    for i in range(1, len(P)): u = U[-1] - T[i] * (U[-1] @ T[i]); U.append(u / (np.linalg.norm(u) + 1e-12))
    U = np.array(U); return T, U, np.cross(T, U)
def tube(P, r, seg=6, cap=True):
    """numpy tube -> (verts, faces); r: number or one per point"""
    P = np.asarray(P, float); n = len(P); T, U, V = frames_along(P); r = np.broadcast_to(r, (n,)); a = np.arange(seg) * 2 * np.pi / seg
    v = (P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * V[:, None])).reshape(-1, 3)
    i = np.arange(n - 1)[:, None] * seg + np.arange(seg)[None]; j = np.arange(n - 1)[:, None] * seg + (np.arange(seg)[None] + 1) % seg; f = np.stack([i, j, j + seg, i + seg], -1).reshape(-1, 4).tolist()
    if cap: f += [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
    return v, f
def tubes(L):
    vs, fs, o = [], [], 0
    for v, f in L: vs.append(v); fs += [[k + o for k in q] for q in f]; o += len(v)
    return np.concatenate(vs), fs
def npmesh(name, v, f, mats, col=None, mi=None):
    """mesh object from numpy, origin at its centre, 'oc' kept"""
    c = v.mean(0); me = bpy.data.meshes.new(name); me.from_pydata((v - c).tolist(), [], f); a = me.attributes.new('oc', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f))
    for m in mats: me.materials.append(MATS[m])
    if mi is not None: me.polygons.foreach_set('material_index', mi)
    o = bpy.data.objects.new(name, me); o.location = c; (col or bpy.context.scene.collection).objects.link(o); return o

def materials2():
    H_ = pathlib.Path(__file__).parent
    # table wood again, with knots, worn edges and ring marks
    g = G('wood'); v = g.coord((14, 1.1, 14)); base = g.coord((1, 1, 1)); kv = g.coord((3.1, 1.25, 3.1)); vo = g.n('TexVoronoi', _Scale=1.35); vo.inputs['Randomness'].default_value = 1.; g.l(kv, vo.inputs['Vector']); kd = vo.outputs['Distance']
    kn = g.ramp(kd, [(.0, (1, 1, 1)), (.055, (.75,) * 3), (.16, (0, 0, 0))]); w = g.n('VectorMath', operation='SCALE'); g.l(vo.outputs['Distance'], w.inputs['Scale']); w.inputs[0].default_value = (2.4, 0, 0); ad = g.n('VectorMath', operation='ADD'); g.l(v, ad.inputs[0]); g.l(w.outputs[0], ad.inputs[1])
    a = g.noise(ad.outputs[0], 2.2, 8, .62, 1.2); fine = g.noise(g.coord((160, 5, 160)), 3, 4, .7); mx = g.n('Math', operation='MULTIPLY_ADD'); g.l(fine, mx.inputs[0]); mx.inputs[1].default_value = .28; g.l(a, mx.inputs[2])
    col = g.ramp(mx.outputs[0], [(.40, (.022, .0075, .003)), (.56, (.075, .027, .010)), (.68, (.135, .052, .019)), (.84, (.22, .092, .036))]); m1 = g.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); m1.inputs['Factor'].default_value = 1; g.l(col, m1.inputs[6]); g.l(g.ramp(kd, [(.0, (.22, .15, .11)), (.05, (.40, .30, .24)), (.13, (1, 1, 1))]), m1.inputs[7])
    geo = g.n('NewGeometry'); ed = g.ramp(geo.outputs['Pointiness'], [(.505, (0, 0, 0)), (.56, (1, 1, 1))]); m2 = g.n('Mix', data_type='RGBA'); ml = g.n('Math', operation='MULTIPLY'); g.l(ed, ml.inputs[0]); g.l(g.noise(base, 30, 4, .7), ml.inputs[1]); g.l(ml.outputs[0], m2.inputs['Factor']); g.l(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (.30, .16, .075, 1); g.l(m2.outputs[2], g.b.inputs['Base Color'])
    ro = g.n('Math', operation='ADD'); g.l(g.ramp(fine, [(.3, (.24,) * 3), (.7, (.40,) * 3)]), ro.inputs[0]); g.l(g.ramp(g.noise(base, 7, 6, .7), [(.45, (0,) * 3), (.7, (.22,) * 3)]), ro.inputs[1]); g.l(ro.outputs[0], g.b.inputs['Roughness']); g.bump(mx.outputs[0], .4, .0016)
    g = G('iron').set(Metallic=1.); a = g.noise(g.coord(), 90, 6, .7); g.l(g.ramp(a, [(.35, (.045, .042, .040)), (.62, (.13, .125, .12)), (.74, (.20, .10, .055))]), g.b.inputs['Base Color']); g.l(g.ramp(a, [(.3, (.32,) * 3), (.7, (.62,) * 3)]), g.b.inputs['Roughness']); g.bump(a, .5, .0008)
    for nm, c1, c2 in (('noodle', (.80, .55, .20), (.90, .70, .34)), ('noodler', (.72, .26, .05), (.85, .46, .13))):
        g = G(nm).set(Roughness=.28, Subsurface_Weight=.25, Subsurface_Scale=.003, Coat_Weight=.35, Coat_Roughness=.15); g.l(g.ramp(g.noise(g.coord(), 60, 3), [(.35, c1), (.65, c2)]), g.b.inputs['Base Color'])
    g = G('sauce').set(Roughness=.16, Subsurface_Weight=.2, Subsurface_Radius=(1, .15, .05), Subsurface_Scale=.004, Coat_Weight=.6, Coat_Roughness=.06); a = g.noise(g.coord(), 150, 6, .7); g.l(g.ramp(a, [(.35, (.24, .012, .004)), (.6, (.50, .040, .010)), (.75, (.66, .12, .02))]), g.b.inputs['Base Color']); g.bump(a, .7, .0016)
    g = G('meat').set(Coat_Weight=.15, Coat_Roughness=.3); a = g.noise(g.coord(), 120, 8, .75); g.l(g.ramp(a, [(.32, (.070, .020, .008)), (.50, (.20, .080, .034)), (.62, (.34, .165, .080)), (.72, (.46, .055, .014))]), g.b.inputs['Base Color']); g.l(g.ramp(a, [(.3, (.3,) * 3), (.7, (.6,) * 3)]), g.b.inputs['Roughness']); g.bump(a, 1., .0034)
    g = G('basil').set(Roughness=.36, Subsurface_Weight=.2, Subsurface_Radius=(.3, 1, .1), Subsurface_Scale=.002, Coat_Weight=.3); a = g.noise(g.coord(), 130, 4); g.l(g.ramp(a, [(.3, (.020, .105, .010)), (.7, (.070, .25, .026))]), g.b.inputs['Base Color']); g.bump(a, .6, .001)
    G('parm').set(Base_Color=(.90, .78, .48, 1), Roughness=.55, Subsurface_Weight=.2, Subsurface_Scale=.002)
    g = G('crust'); at = g.n('Attribute', attribute_name='k'); a = g.noise(g.coord(), 34, 7, .68); c = g.ramp(a, [(.32, (.13, .040, .010)), (.55, (.36, .140, .036)), (.72, (.56, .27, .080))]); m = g.n('Mix', data_type='RGBA'); g.l(at.outputs['Fac'], m.inputs['Factor']); g.l(c, m.inputs[6]); m.inputs[7].default_value = (.80, .58, .30, 1)
    fl = g.n('Mix', data_type='RGBA'); g.l(g.ramp(g.noise(g.coord(), 95, 5, .8), [(.55, (0,) * 3), (.72, (.75,) * 3)]), fl.inputs['Factor']); g.l(m.outputs[2], fl.inputs[6]); fl.inputs[7].default_value = (.86, .80, .68, 1); g.l(fl.outputs[2], g.b.inputs['Base Color']); g.set(Roughness=.62); g.bump(a, .8, .004)
    g = G('crumb').set(Roughness=.9, Subsurface_Weight=.25, Subsurface_Scale=.004); h = g.ramp(g.noise(g.coord((1, 1, 1.3)), 135, 5, .62, .4), [(.36, (0,) * 3), (.50, (.85,) * 3), (.7, (1,) * 3)]); g.l(g.ramp(g.noise(g.coord(), 60, 5), [(.3, (.76, .60, .37)), (.7, (.90, .79, .58))]), g.b.inputs['Base Color']); g.bump(h, .75, .0026)
    g = G('cheese').set(Roughness=.42, Subsurface_Weight=.45, Subsurface_Radius=(1, .6, .2), Subsurface_Scale=.008); a = g.noise(g.coord(), 40, 5); g.l(g.ramp(a, [(.3, (.88, .55, .12)), (.7, (.95, .68, .22))]), g.b.inputs['Base Color']); g.bump(a, .3, .001)
    g = G('redwax').set(Roughness=.30, Coat_Weight=.4, Coat_Roughness=.12, Base_Color=(.42, .012, .010, 1)); g.bump(g.noise(g.coord(), 45, 4), .35, .0015)
    g = G('grape').set(Subsurface_Weight=.35, Subsurface_Radius=(.6, .1, .3), Subsurface_Scale=.004); a = g.noise(g.coord(), 70, 5, .65); g.l(g.ramp(a, [(.36, (.035, .006, .035)), (.56, (.10, .014, .060)), (.74, (.30, .20, .34))]), g.b.inputs['Base Color']); g.l(g.ramp(a, [(.4, (.12,) * 3), (.7, (.5,) * 3)]), g.b.inputs['Roughness'])
    G('stem').set(Base_Color=(.20, .17, .05, 1), Roughness=.7)
    g = G('linen').set(Roughness=.92, Sheen_Weight=.4); at = g.n('Attribute', attribute_name='k'); m = g.n('Mix', data_type='RGBA'); g.l(at.outputs['Fac'], m.inputs['Factor']); m.inputs[6].default_value = (.70, .66, .57, 1); m.inputs[7].default_value = (.055, .13, .20, 1); g.l(m.outputs[2], g.b.inputs['Base Color'])
    w1 = g.n('TexWave', _Scale=190., _Distortion=.6); w1.bands_direction = 'X'; w2 = g.n('TexWave', _Scale=190., _Distortion=.6); w2.bands_direction = 'Y'; c = g.coord(); g.l(c, w1.inputs[0]); g.l(c, w2.inputs[0]); s = g.n('Math', operation='ADD'); g.l(w1.outputs[1], s.inputs[0]); g.l(w2.outputs[1], s.inputs[1]); g.bump(s.outputs[0], .35, .0007)
    G('bottle').set(Base_Color=(.050, .135, .045, 1), Transmission_Weight=1., Roughness=.02, IOR=1.5)
    G('foil').set(Base_Color=(.22, .010, .014, 1), Metallic=.75, Roughness=.34)
    g = G('label').set(Roughness=.8); t = g.n('TexImage'); t.image = bpy.data.images.load(str(H_ / 'label.png')); uv = g.n('UVMap'); uv.uv_map = 'uv'; g.l(uv.outputs[0], t.inputs[0]); g.l(t.outputs[0], g.b.inputs['Base Color'])
    for i in range(1, 5):
        g = G(f'card{i}').set(Roughness=.85); t = g.n('TexImage'); t.image = bpy.data.images.load(str(H_ / f'card{i}.png')); uv = g.n('UVMap'); uv.uv_map = 'uv'; g.l(uv.outputs[0], t.inputs[0]); g.l(t.outputs[0], g.b.inputs['Base Color'])
    G('paper').set(Base_Color=(.80, .75, .64, 1), Roughness=.85)
    G('wick').set(Base_Color=(.015, .012, .010, 1), Roughness=.9)
    G('dowel').set(Base_Color=(.055, .022, .009, 1), Roughness=.5)
    g = G('flame'); at = g.n('Attribute', attribute_name='k'); e = g.n('Emission'); g.l(g.ramp(at.outputs['Fac'], [(.0, (.05, .12, .9)), (.16, (.9, .22, .03)), (.45, (1., .50, .13)), (1., (1., .30, .05))]), e.inputs[0]); g.l(g.ramp(at.outputs['Fac'], [(0., (.03,) * 3), (.3, (.9,) * 3), (.7, (1,) * 3), (1., (.25,) * 3)]), (sx := g.n('Math', operation='MULTIPLY')).inputs[0]); sx.inputs[1].default_value = 26.; g.l(sx.outputs[0], e.inputs[1])
    tr = g.n('BsdfTransparent'); ms = g.n('MixShader'); g.l(g.ramp(at.outputs['Fac'], [(0., (.25,) * 3), (.3, (.9,) * 3), (1., (.7,) * 3)]), ms.inputs[0]); g.l(tr.outputs[0], ms.inputs[1]); g.l(e.outputs[0], ms.inputs[2]); g.l(ms.outputs[0], g.t.nodes['Material Output'].inputs[0])
    g = G('ropeg'); a = g.noise(g.coord((1, 1, 1)), 330, 5, .75); b2 = g.noise(g.coord(), 9, 3); mm = g.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs['Factor'].default_value = .6; g.l(g.ramp(a, [(.28, (.17, .095, .040)), (.5, (.42, .27, .13)), (.74, (.66, .48, .27))]), mm.inputs[6]); g.l(g.ramp(b2, [(.3, (.55, .5, .45)), (.7, (1, 1, 1))]), mm.inputs[7]); g.l(mm.outputs[2], g.b.inputs['Base Color']); g.set(Roughness=.95, Sheen_Weight=.3); g.bump(a, .9, .002)
    G('mote').set(Base_Color=(.9, .85, .75, 1), Roughness=1., Emission_Color=(1, .8, .55, 1), Emission_Strength=.25)
    g = G('panel').set(Roughness=.55); a = g.noise(g.coord((9, 9, 1.2)), 3, 7, .65); g.l(g.ramp(a, [(.3, (.010, .022, .023)), (.7, (.030, .052, .052))]), g.b.inputs['Base Color']); g.bump(a, .3, .002)

def karr(b, fn):
    """per-vertex number 'k' used by some materials"""
    L = b.verts.layers.float.get('k') or b.verts.layers.float.new('k')
    for v in b.verts: v[L] = fn(v)
    return b
def boards(P):
    """the tabletop boards, slightly uneven, with peg plugs"""
    out = []; R = random.Random(4); n = 5; w = TW / n
    for i in range(n):
        b = box((w - .0015, TL + R.uniform(-.006, .006), TT), (0, 0, 0), .0045, 3); long = [e for e in b.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > 1]; bmesh.ops.subdivide_edges(b, edges=long, cuts=46, use_grid_fill=True); sh = Vector((R.uniform(-9, 9), R.uniform(-9, 9), 0))
        for v in b.verts:
            e = max(0, abs(v.co.x) - (w / 2 - .012)) / .012; v.co.x += .0011 * e * nz((0, v.co.y, i), 9) * 2; v.co.z += (.0016 * e * nz((v.co.x, v.co.y, i + 3), 14) + .0007 * nz((v.co.x * 3, v.co.y, i), 5)) * (v.co.z > 0)
        for f in b.faces: f.smooth = False
        bmesh.ops.translate(b, verts=b.verts, vec=(-TW / 2 + w * (i + .5), 0, TOP - TT / 2)); oc_set(b, None, sh); out.append(('board', b, ['wood', 'raw'])); x = -TW / 2 + w * (i + .5)
        for y in (-TL / 2 + .10, TL / 2 - .10):
            for dx in (-.045, .045):
                d = lathe([(0, -.004), (.0062, -.004), (.0062, .0004), (.0056, .0009), (0, .0011)], (x + dx, y, TOP), 20); out.append(('dowel', d, ['dowel']))
    return out + [p for p in P if p[0] in ('rail', 'leg', 'block')]

# ------------------------------------------------------------------ food
def spaghetti(at, seed, R):
    """[(name, verts, faces, materials)] noodles + bmesh parts"""
    out = []; at = np.array(at); rg = np.random.default_rng(seed)
    for i in range(44):
        n = 74; t = np.linspace(0, 1, n); lvl = i / 44; tw = rg.uniform(.8, 1.75) * rg.choice((-1, 1), p=(.15, .85)); a = rg.uniform(0, 6.28) + tw * 6.283 * t; r0 = rg.uniform(.018, .050) * (1 - .42 * lvl); r = r0 + .010 * np.sin(rg.uniform(0, 6) + t * rg.uniform(4, 11)) + .004 * np.sin(t * 23 + i); r = np.clip(np.abs(r), .003, .056)
        cx, cy = rg.normal(0, .005, 2); x = cx + r * np.cos(a); y = cy + r * np.sin(a); q = np.hypot(x, y); dome = .031 * np.clip(1 - (q / .060) ** 2, 0, 1) ** .8; z = .0013 + dome * (.10 + .90 * lvl) + .0016 * np.sin(t * rg.uniform(8, 20) + i)
        if i % 7 == 3: k = t > .8; s = (t[k] - .8) / .2; q2 = r[k] + .028 * s; x[k] = cx + q2 * np.cos(a[k]); y[k] = cy + q2 * np.sin(a[k]); z[k] = z[k] * (1 - s) + .0016 * s   # a loose end on the plate
        P = np.stack([x * 1.22, y * 1.22, np.maximum(z * 1.2, .0012)], 1) + at; v, f = tube(P, .00125, 6); out.append(('noodle', v, f, ['noodler' if rg.random() < .3 + .35 * lvl else 'noodle']))
    return out
def sauceblob(at, seed):
    b = new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1)
    for v in b.verts:
        u = v.co.copy(); a = math.atan2(u.y, u.x); rr = .037 * (1 + .35 * mn.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, seed)))); k = 1 + .10 * nz(u, 3.5, seed) + .05 * nz(u, 9, seed); v.co = Vector((u.x * rr * k, u.y * rr * k, (.0075 if u.z > 0 else .012) * u.z * k)); q = math.hypot(v.co.x, v.co.y); v.co.z += .0402 - q * q * 11.
    return oc_set(move(smooth(b), at), None, (seed, 0, 0))
def meatball(at, r, seed):
    b = new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=r)
    for v in b.verts: v.co *= 1 + .16 * nz(v.co, 75, seed) + .13 * nz(v.co, 190, seed) + .07 * nz(v.co, 420, seed)
    return oc_set(move(smooth(b), at), None, (seed, 0, 0))
def leaf(at, L, rot, tilt, seed=0):
    b = new(); n, m = 16, 8; G_ = []
    for i in range(n + 1):
        t = i / n; w = L * .34 * math.sin(math.pi * min(1, t * 1.02) ** .82) ** .8 if 0 < t < 1 else .0002; row = []
        for j in range(-m, m + 1): s = j / m; row.append(b.verts.new((s * w, (t - .5) * L, .20 * L * (abs(s) ** 1.5) * w / (.34 * L) - .28 * L * (t - .5) ** 2 + .012 * L * math.sin(t * 34) * abs(s))))
        G_.append(row)
    top = [b.faces.new((G_[i][j], G_[i][j + 1], G_[i + 1][j + 1], G_[i + 1][j])) for i in range(n) for j in range(2 * m)]
    bmesh.ops.solidify(b, geom=top, thickness=.0005); return oc_set(move(smooth(b), at, rot, tilt), None, (seed, 0, 0))
def loaf(at, rot):
    """a crusty loaf with three slashes; returns (cut loaf, [slices])"""
    b = new(); bmesh.ops.create_icosphere(b, subdivisions=6, radius=1); L = b.verts.layers.float.new('k')
    for v in b.verts:
        u = v.co.copy(); x = u.x * .062 * (1 - .10 * u.y ** 2); y = u.y * .128; z = u.z * .052 if u.z > 0 else u.z * .020; s = 0.
        if u.z > .1:
            for c in (-.075, -.030, .015, .060): d = abs((y - c) - x * .75) / .0085; q = math.exp(-d * d) * min(1, max(0, (u.z - .1) / .3)); s = max(s, q)
            z += -.0085 * s + .0045 * math.exp(-((s - .32) / .16) ** 2)
        k = 1 + .035 * nz((x, y, z), 28) + .016 * nz((x, y, z), 90); v.co = Vector((x * k, y * k, z * k)); v[L] = min(1, s * 1.15)
    lo = min(v.co.z for v in b.verts); bmesh.ops.translate(b, verts=b.verts, vec=(0, 0, -lo)); smooth(b); return b
def wedge(r, h, a0, a1, bev=.004):
    """part of a cheese wheel: material 0 wax outside, 1 cheese on the cuts"""
    b = new(); n = max(6, int((a1 - a0) / .07)); pr = [(0, 0), (r - bev, 0), (r - bev * .3, bev * .3), (r, bev), (r, h - bev), (r - bev * .3, h - bev * .3), (r - bev, h), (0, h)]; R_ = [[b.verts.new((q * math.cos(a0 + (a1 - a0) * i / n), q * math.sin(a0 + (a1 - a0) * i / n), z)) if q else None for q, z in pr] for i in range(n + 1)]; c0, c1 = b.verts.new((0, 0, 0)), b.verts.new((0, 0, h))
    for row in R_: row[0], row[-1] = c0, c1
    for i in range(n):
        for k in range(len(pr) - 1): q = list(dict.fromkeys([R_[i][k], R_[i + 1][k], R_[i + 1][k + 1], R_[i][k + 1]])); f = b.faces.new(q); f.smooth = 0 < k < 6
    for row in (R_[0], R_[-1]): f = b.faces.new(row); f.material_index = 1
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(b, faces=b.faces); return b
def napkin(at, flip, seed):
    """three folded layers of linen with a stripe"""
    b = new(); L = b.verts.layers.float.new('k'); nx, ny = 40, 16
    for q in range(3):
        g = [[None] * (ny + 1) for _ in range(nx + 1)]; sx, sy = .083 - .002 * q, .037 - .0014 * q
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y = (i / nx * 2 - 1) * sx, (j / ny * 2 - 1) * sy; e = max(0, abs(y) / sy - .86) / .14; e2 = max(0, abs(x) / sx - .95) / .05
                z = .0012 + q * .0021 + .0011 * nz((x, y, q * .4), 26, seed) + .0009 * nz((x, y, q), 60, seed) - .0011 * (e * e + .6 * e2 * e2) * (1 if q else .3); v = b.verts.new((x + .0016 * nz((y, q, 1), 30, seed), y + .0014 * nz((x, q, 2), 26, seed), z)); d = abs(x) / sx; v[L] = 1. if .80 < d < .86 or .885 < d < .905 else 0.; g[i][j] = v
        fs = [b.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])) for i in range(nx) for j in range(ny)]; bmesh.ops.solidify(b, geom=fs, thickness=.0013)
    return oc_set(move(smooth(b), at, math.radians(1.5 * (seed % 3 - 1))))
def bottle(at):
    out = smoothprof([(.034, .0015), (.0372, .006), (.0375, .06), (.0375, .175), (.034, .200), (.018, .228), (.0142, .250), (.0140, .292), (.0158, .294), (.0158, .304), (.0145, .306)], 5); inn = smoothprof([(.0105, .306), (.0105, .25), (.0150, .228), (.0305, .200), (.0345, .175), (.0345, .012), (.028, .008), (.012, .020)], 5)
    P = [('bottle', lathe([(0, .012), (.016, .008), (.028, 0)] + out + inn + [(0, .024)], at, 56), ['bottle', 'bottle'])]
    P.append(('bwine', lathe([(0, .0245)] + smoothprof([(.012, .0205), (.028, .0086), (.0341, .0125), (.0341, .150)], 4) + [(0, .150)], at, 48), ['wine']))
    b = new(); uv = b.loops.layers.uv.new('uv'); n = 30; a0, a1 = -1.15, 1.15; r = .03785; ring = [[b.verts.new((r * math.sin(a0 + (a1 - a0) * i / n), -r * math.cos(a0 + (a1 - a0) * i / n), z)) for z in (.058, .058 + .066)] for i in range(n + 1)]
    for i in range(n):
        f = b.faces.new((ring[i][0], ring[i + 1][0], ring[i + 1][1], ring[i][1])); f.smooth = True
        for lo, (u, w) in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): lo[uv].uv = (u, w)
    P.append(('blabel', move(b, at, math.radians(14)), ['label'])); P.append(('cork', lathe([(0, .285), (.0102, .285), (.0102, .309), (.0098, .3125), (0, .3125)], at, 24), ['raw']))
    P.append(('foil', lathe([(.0146, .262), (.0149, .262), (.0149, .290), (.0166, .2935), (.0166, .3045), (.0152, .307), (.0148, .3062), (.0160, .304), (.0160, .2940), (.0146, .290), (.0146, .262)], at, 32), ['foil'])); return P
def tent(at, rot):
    """folded place card, printed on the side that faces the camera"""
    b = new(); uv = b.loops.layers.uv.new('uv'); w, h, d = .031, .043, .017; q = [b.verts.new(p) for p in ((-w, -d, 0), (w, -d, 0), (w, 0, h), (-w, 0, h), (-w, d, 0), (w, d, 0))]; f = b.faces.new(q[:4])
    for lo, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lo[uv].uv = c
    f2 = b.faces.new((q[3], q[2], q[5], q[4])); f2.material_index = 1; return oc_set(move(b, at, rot))
def shaker(at, metal):
    b = lathe([(0, 0)] + smoothprof([(.018, 0), (.0205, .004), (.019, .012), (.0125, .034), (.0145, .058), (.0165, .072), (.0150, .080), (.0125, .084), (.0135, .090), (.0125, .099), (.007, .104)], 5) + [(0, .1045)], at, 40); return ('shaker', oc_set(b, lambda c: Vector((c.x, c.z, c.y))), [metal])
def candle(y, h):
    """candle with drips, wick and flame"""
    b = lathe([(0, .183)] + smoothprof([(.0112, .183), (.0110, .183 + h * .6), (.0107, .180 + h), (.0095, .1845 + h), (.0070, .1825 + h), (.0035, .1795 + h)], 4) + [(0, .179 + h)], (0, 0, 0), 36); R = random.Random(int(y * 10) + 50); out = [b]
    for i in range(5):
        a = R.uniform(0, 6.28); L = R.uniform(.25, .85) * h; z1 = .183 + h; n = 14; P = [(.0112 * math.cos(a + .10 * math.sin(k / 3)), .0112 * math.sin(a + .10 * math.sin(k / 3)), z1 - L * k / (n - 1)) for k in range(n)]; r = [.0016 + .0006 * math.sin(k) * (k < n - 3) + (.0014 if k in (n - 2, n - 3) else 0) - (.0012 if k == n - 1 else 0) for k in range(n)]
        v, f = tube(P, r, 10); c = new(); vs = [c.verts.new(q) for q in v]; [c.faces.new([vs[k] for k in q]) for q in f]; smooth(c); join(b, c)
    oc_set(move(b, (0, y, Z0))); w = tube([(0, y, Z0 + .178 + h), (.0002, y, Z0 + .186 + h), (.0012, y, Z0 + .190 + h)], .0008, 6); fl = lathe([(0, .185 + h)] + smoothprof([(.0022, .187 + h), (.0046, .194 + h), (.0050, .201 + h), (.0036, .213 + h), (.0012, .230 + h)], 6) + [(0, .236 + h)], (.0006, y, Z0), 24); z0 = Z0 + .185 + h; karr(fl, lambda v: min(1, max(0, (v.co.z - z0) / .051)))
    return [('candle', b, ['wax', 'wax']), ('wick', w, ['wick']), ('flame', fl, ['flame'])]

def laid_table():
    """[(kind, geometry, materials, row)]; geometry is a bmesh or (verts, faces); row 0..3 for what belongs to a table row, else None"""
    P = [(k, g, m, None) for k, g, m in boards(table_parts())]; R = random.Random(8); z = Z0
    def add(k, g, m, row=None): P.append((k, g, m, row))
    for ri, y in enumerate(ROWS):
        for x in COLS:
            s = 1 if x > 0 else -1; px = s * .352; sd = ri * 2 + (s > 0) + 1; jx, jy = R.uniform(-.004, .004), R.uniform(-.004, .004)
            add('plate', plate((px + jx, y + jy, z), .139), ['china', 'chinaraw', 'gold'], ri); pz = z + .0114; add('plate', plate((px + jx * 2, y, pz), .113), ['china', 'chinaraw', 'gold'], ri); fz = pz + .0069; c = (px + jx * 2, y, fz)
            for q in spaghetti(c, 40 + sd, R): add('noodle', (q[1], q[2]), q[3], ri)
            add('sauce', sauceblob(c, sd * 1.3), ['sauce'], ri); a0 = R.uniform(0, 6.28)
            for k in range(3): a = a0 + k * 2.094 + R.uniform(-.2, .2); r = R.uniform(.0145, .0168); add('meat', meatball((c[0] + 0.0195 * math.cos(a), y + .0195 * math.sin(a), fz + .0520 + R.uniform(-.001, .002)), r, sd * 7 + k), ['meat', 'meat'], ri)
            for k in range(2): a = a0 + .9 + 2.6 * k; add('basil', leaf((c[0] + .013 * math.cos(a), y + .013 * math.sin(a), fz + .0690 + .002 * k), (.036 - .006 * k), a, (.25, .15, 0), sd + k), ['basil'], ri)
            for k in range(26): a = R.uniform(0, 6.28); q = abs(R.gauss(0, .030)); h = .046 * max(0, 1 - (q / .074) ** 2) ** .8 + .004; s_ = R.uniform(.0010, .0026); add('parm', move(box((s_ * 2.6, s_, s_ * .5), (0, 0, 0), 0), (c[0] + q * math.cos(a), y + q * math.sin(a), fz + h), a * 3, (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)), ['parm'], ri)
            add('glass', glass((s * .165, y + .135, z)), ['glass', 'glass'], ri); add('wine', wine((s * .165, y + .135, z)), ['wine'], ri); add('napkin', napkin((px + .004 * s, y - .190, z), s, sd), ['linen'], ri)
            add('card', tent((s * .175, y - .085, z), .10 * s), [f'card{ri + 1}', 'paper'], ri)
            add('silver', fork((px + .008 * s, y - .190, z + .0072), math.radians(90 * -s + R.uniform(-3, 3))), ['silver'], ri); add('silver', knife((px, y + .168, z), math.radians(90 * -s + R.uniform(-2, 2))), ['silver'], ri)
    for y, h in ((-.5, .150), (.5, .122)):
        stick = smoothprof([(.052, 0), (.054, .006), (.040, .014), (.016, .026), (.011, .05), (.018, .075), (.010, .10), (.012, .15), (.026, .168), (.027, .178), (.013, .182)], 5); add('stick', lathe([(0, 0)] + stick + [(0, .182)], (0, y, z), 56), ['brass'])
        for q in candle(y, h): add(*q)
    add('bowl', lathe(smoothprof([(.0, .0), (.050, .0), (.052, .008), (.095, .030), (.135, .070), (.140, .078)], 4) + smoothprof([(.136, .078), (.128, .066), (.090, .034), (.045, .014), (0, .012)], 4), (0, .03, z), 72), ['brass'])
    for i, (x, y, h) in enumerate([(.055, .0, .052), (-.030, .050, .053), (-.032, -.048, .052), (.012, .006, .112), (.072, .070, .080), (-.088, .004, .079), (.060, -.072, .080)]):
        b = blob(.0385 + .002 * (i % 3), (0, 0, 0), .95); add('fruit', oc_set(move(b, (x, y + .03, z + h), i, (i * .7, i * .4, 0)), None, (i, 0, 0)), ['orange'])
        if i in (3, 4): st = lathe([(0, 0), (.0035, 0), (.0042, .0015), (.002, .003), (0, .0034)], (0, 0, .0345), 12); up = (0, .3, 0) if i == 3 else (.3, .4, 0); add('leafy', oc_set(move(st, (x, y + .03, z + h), 0, up)), ['stem']); add('leafy', leaf((x + .022, y + .035, z + h + .040), .058, 1.9 + i, (.2, .1, 0), i), ['basil'])
    # bread on a board, two slices cut
    bb = box((.165, .285, .014), (0, 0, .007), .004, 3); oc_set(bb, None, (3, 5, 0)); add('cutboard', move(bb, (.004, -.285, z), .07), ['raw', 'raw']); lf = loaf(None, 0); a = cut_part(lf, Vector((0, -.045, 0)), Vector((0, 1, 0)), True); lf.free(); bz = z + .0142
    oc_set(a); add('bread', move(a, (.008, -.262, bz), .10), ['crust', 'crumb'])
    for k, (dy, tl, zz) in enumerate(((-.108, -1.18, .009), (-.128, -1.32, .006))):
        l2 = loaf(None, 0); s1 = cut_part(l2, Vector((0, -.045 - .016 * k, 0)), Vector((0, -1, 0)), True); s2 = cut_part(s1, Vector((0, -.058 - .016 * k, 0)), Vector((0, 1, 0)), True); l2.free(); s1.free(); oc_set(s2); bmesh.ops.translate(s2, verts=s2.verts, vec=(0, .0515 + .016 * k, 0)); add('bread', move(s2, (.010 - .012 * k, -.262 + dy + .008, bz + zz), .12 - .2 * k, (tl, 0, 0)), ['crust', 'crumb'])
    for k in range(60): s_ = R.uniform(.0008, .0024); add('bits', move(box((s_, s_ * 1.3, s_ * .8), (0, 0, 0), 0), (R.gauss(.01, .07), R.gauss(-.40, .035), z + s_ * .4 + (.0142 if False else 0)), R.uniform(0, 6)), ['crust'])
    # cheese and grapes at the front
    cb = lathe([(0, 0), (.112, 0), (.116, .003), (.116, .011), (.113, .014), (0, .014)], (0, 0, 0), 72); oc_set(cb, None, (7, 2, 0)); add('cutboard', move(cb, (0, -.79, z)), ['wood', 'raw']); cz = z + .0143
    add('cheese', oc_set(move(wedge(.060, .042, .9, 5.6), (-.030, -.770, cz))), ['redwax', 'cheese']); add('cheese', move(oc_set(wedge(.060, .042, -.36, .36), None, (2, 0, 0)), (.004, -.862, cz), .35), ['redwax', 'cheese'])
    gp = []; rg = random.Random(5); tries = 0
    while len(gp) < 34 and tries < 40000:
        tries += 1; t = rg.random(); w = .034 * (1 - .65 * t); q = Vector((.064 + rg.uniform(-w, w), -.735 - .100 * t, .0108 + rg.random() ** 1.6 * .040 * (1 - .7 * t))); r = rg.uniform(.0098, .0112)
        if all((q - a_).length > (r + b_) * .90 for a_, b_ in gp): gp.append((q, r))
    for i, (q, r) in enumerate(gp): b = blob(r, (0, 0, 0), 1.10, 24); add('grape', oc_set(move(b, (q.x, q.y, q.z + cz - .0005), i, (rg.uniform(-1, 1), rg.uniform(-1, 1), 0)), None, (i * .3, 0, 0)), ['grape'])
    v, f = tube([(.064, -.835, cz + .012), (.064, -.79, cz + .030), (.063, -.735, cz + .046), (.058, -.712, cz + .060), (.050, -.700, cz + .062)], [.0010, .0014, .0018, .0020, .0024], 8); add('stem', (v, f), ['stem'])
    for q in bottle((.015, .305, z)): add(*q)
    P.append((*shaker((-.035, .735, z), 'wood'), None)); P.append((*shaker((.030, .765, z), 'china'), None)); return P
def cut_part(b, p, n, fill=True):
    """the side of a closed bmesh that lies against the normal n; the cut gets material 1"""
    c = b.copy(); r = bmesh.ops.bisect_plane(c, geom=c.verts[:] + c.edges[:] + c.faces[:], plane_co=p, plane_no=n, clear_outer=False, clear_inner=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
    if e:
        for x in bmesh.ops.triangle_fill(c, edges=e, use_beauty=True)['geom']:
            if isinstance(x, bmesh.types.BMFace): x.material_index = 1; x.smooth = False
    return c
def put(item, name=None):
    k, g, m = item[:3]
    return npmesh(k, *g, m) if isinstance(g, tuple) else commit(g, k, m)

# ------------------------------------------------------------------ ropes that are really tied on
BOLT = [(sx * (TW / 2 - .038), sy * (TL / 2 - .038)) for sx in (-1, 1) for sy in (-1, 1)]
def ringbolt(x, y, z, rot):
    b = lathe([(0, 0), (.030, 0), (.0315, .0015), (.0305, .0038), (.012, .0050), (.0095, .008), (.0085, .015), (0, .016)], (0, 0, 0), 40)
    for a in range(4): q = a * math.pi / 2 + .78; join(b, lathe([(0, .0036), (.0048, .0036), (.0046, .0052), (.003, .0064), (0, .0068)], (.0215 * math.cos(q), .0215 * math.sin(q), 0), 16)); join(b, box((.0070, .0011, .0008), (.0215 * math.cos(q), .0215 * math.sin(q), .0067), 0))
    n = 48; P = [(.0255 * math.cos(a), 0, .0385 + .0255 * math.sin(a)) for a in np.linspace(-math.pi / 2, 1.5 * math.pi, n)]; v, f = tube(P, .0050, 14, False); c = new(); vs = [c.verts.new(q) for q in v]; [c.faces.new([vs[k] for k in q]) for q in f]; bmesh.ops.remove_doubles(c, verts=c.verts, dist=1e-5); smooth(c); join(b, c); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return oc_set(move(b, (x, y, z), rot))
def strands(P, r=.0105, pitch=.052, phase=0., fuzz=0, rg=None, seg=9):
    """three twisted strands (+ loose fibres) along a path -> list of tubes"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(8, int(d[-1] / .0035)); s = np.linspace(0, d[-1], n); Q = np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1); T, U, V = frames_along(Q); out = []
    for k in range(3): w = phase + s / pitch * 2 * np.pi + k * 2 * np.pi / 3; out.append(tube(Q + r * .52 * (np.cos(w)[:, None] * U + np.sin(w)[:, None] * V), r * .56, seg))
    for _ in range(int(fuzz * d[-1])):
        i = rg.integers(1, n - 2); a = rg.uniform(0, 6.283); o = np.cos(a) * U[i] + np.sin(a) * V[i]; L = rg.uniform(.004, .014); m = 6; t = np.linspace(0, 1, m)[:, None]; b = Q[i] + o * r * .95; out.append(tube(b + o * L * .7 * t + T[i] * L * rg.uniform(-1, 1) * t ** 1.6 + rg.normal(0, .0012, 3) * t ** 2 * 1.2, .00016, 3, False))
    return out
def crpath(pts, n=14):
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float); o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + [p[-1:]])
def tied(x, y, z, top, seed=1, cutat=None):
    """rope from 'top' down to the ring, through it, back up beside itself and lashed; -> (knot tubes, standing rope tubes)"""
    rg = np.random.default_rng(seed); top = np.array(top, float); c = np.array([x, y, z + .064]); up = top - c; H_ = np.linalg.norm(up); up /= H_; rot = math.atan2(y, x) + math.pi / 2; q = np.array([-math.sin(rot), math.cos(rot), 0.]); q -= up * (q @ up); q /= np.linalg.norm(q); o = np.array([x, y, z + .059])   # q: through the ring
    A = lambda u, s, w=0.: o + up * u + q * s
    path = crpath([A(.36, 0.), A(.24, -.0005), A(.145, -.006), A(.075, -.0115), A(.030, -.017), A(.004, -.0150), A(-.0105, 0.), A(.004, .0150), A(.030, .017), A(.075, .0115), A(.145, .0125), A(.166, .0165), A(.196, .031)], 16)
    knot = strands(path, .0105, .052, 0., 420, rg); e = path[-1]; dr = path[-1] - path[-4]; dr /= np.linalg.norm(dr)
    for k in range(60): v = dr + rg.normal(0, .42, 3); t = np.linspace(0, 1, 7)[:, None]; L = rg.uniform(.012, .034); knot.append(tube(e - dr * .004 + rg.normal(0, .0042, 3) + v * L * t + np.array([0, 0, -.018]) * t ** 2 * rg.uniform(0, 1.2), .00042, 4, False))   # frayed end
    n = 9; t = np.linspace(0, 1, n * 26); a = t * n * 2 * np.pi; w_ = np.cross(up, q); L = .078; u0 = .062; rad = lambda aa: (.0235 + .0008 * np.sin(aa * .5))   # the lashing
    m = lambda uu: np.interp(uu, [.03, .075, .145, .2], [0, 0, .0032, .006]); uu = u0 + L * t; lash = o + uu[:, None] * up + (m(uu) + np.cos(a) * .0238)[:, None] * q + (np.sin(a) * .0135)[:, None] * w_; knot += strands(lash, .0040, .017, 1., 160, rg, 7); e2 = lash[-1]; knot += strands(crpath([lash[-6], e2, e2 + w_ * .010 + up * .006, e2 + w_ * .022 - up * .006, e2 + w_ * .026 - up * .024], 8), .0040, .017, 0., 200, rg, 7)
    hi = min(H_, cutat) if cutat else H_; rope_ = strands([A(.36, 0.), A(hi, 0.)], .0105, .052, 2 * np.pi * (.0) , 300, rg) if hi > .37 else []
    return knot, rope_
def ropes(sc, Z=0., top=5.2, only=None):
    """ring bolts, knots and ropes at the four corners; returns [(corner, kind, object)]"""
    out = []
    for i, (x, y) in enumerate(BOLT):
        if only is not None and i not in only: continue
        rot = math.atan2(y, x) + math.pi / 2; out.append((i, 'bolt', commit(ringbolt(x, y, TOP + Z, rot + math.pi / 2 - math.pi / 2), 'bolt', ['iron']))); k, r = tied(x, y, TOP + Z, (x * .80, y * .74, top), 11 + i); out.append((i, 'knot', npmesh('knot', *tubes(k), ['ropeg']))); out.append((i, 'rope', npmesh('rope', *tubes(r), ['ropeg'])))
    return out

# ------------------------------------------------------------------ the room
def room2(sc):
    room(sc); y = 4.33
    for o in [o for o in sc.objects if o.name.startswith('skirt')]: bpy.data.objects.remove(o)
    commit(box((8, .03, .20), (0, y, .10), .006), 'skirt', ['panel']); commit(box((8, .05, .045), (0, y - .005, 1.12), .010), 'railtop', ['panel']); commit(box((8, .012, 1.1), (0, y + .012, .55), 0), 'pback', ['panel'])
    for i in range(-5, 6):
        x = i * .72; commit(box((.09, .024, .90), (x, y, .65), .004), 'stile', ['panel'])
        for a, b_ in (((.012, .02, .70), (x + .36 - .265, y + .004, .65)), ((.012, .02, .70), (x + .36 + .265, y + .004, .65)), ((.542, .02, .012), (x + .36, y + .004, .995)), ((.542, .02, .012), (x + .36, y + .004, .305))): commit(box(a, b_, .004), 'mould', ['panel'])
    commit(box((8, .024, .09), (0, y, 1.05), .004), 'rail2', ['panel'])
def window(sc, power=16000):
    """evening light through a window, falling on the wall"""
    d = bpy.data.lights.new('win', 'SPOT'); o = bpy.data.objects.new('win', d); sc.collection.objects.link(o); d.energy = power; d.color = (1., .60, .30); d.spot_size = .62; d.spot_blend = .1; d.shadow_soft_size = .035; p, t = Vector((-6.2, -2.4, 4.3)), Vector((.75, 4.4, 2.45)); o.location = p; o.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); M = o.rotation_euler.to_matrix().to_4x4(); M.translation = p + (t - p) * .30
    def bar(s, a): b = box((*s, .02), (*a, 0), 0); ob = commit(b, 'gobo', ['wall']); ob.matrix_world = M @ Matrix.Translation((*a, 0)); ob.visible_camera = False
    W_, H_ = .34, .52
    for s, a in (((.030, 2 * H_), (0, 0)), ((2 * W_, .026), (0, .17)), ((2 * W_, .026), (0, -.17)), ((2, 2), (-1 - W_, 0)), ((2, 2), (1 + W_, 0)), ((2 * W_ + .1, 2), (0, 1 + H_)), ((2 * W_ + .1, 2), (0, -1 - H_))): bar(s, a)
def motes(sc, n=260, lo=(-1.6, -3.0, .3), hi=(1.6, 2.4, 3.2), seed=3):
    rg = random.Random(seed); L = []
    for i in range(n): b = new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=rg.uniform(.0006, .0016)); o = commit(b, 'mote', ['mote']); o.location = [rg.uniform(a, c) for a, c in zip(lo, hi)]; L.append(o)
    return L

def groups(P):
    """which pieces move together: [(name, row, side, [indices])]; group 0 is the table itself"""
    D = {}; cen = []
    for i, (k, g, m, row) in enumerate(P):
        c = g[0].mean(0) if isinstance(g, tuple) else np.array([v.co for v in g.verts]).mean(0); cen.append(c); s = int(c[0] > 0); y = int(c[1] > 0)
        if k in ('board', 'dowel', 'rail', 'leg', 'block'): key = ('table',)
        elif k in ('noodle', 'sauce', 'meat', 'basil', 'parm') and row is not None: key = ('nest', row, s)
        elif k in ('glass', 'wine'): key = ('glass', row, s)
        elif k in ('candle', 'wick', 'flame'): key = ('candle', None, y)
        elif k in ('bottle', 'bwine', 'blabel', 'cork', 'foil'): key = ('bottle',)
        elif k == 'bits': key = ('bits',)
        elif k == 'leafy': key = min((q for q in D if q[0] == 'fruit'), key=lambda q: np.linalg.norm(cen[D[q][0]] - c))
        elif k == 'stem': key = [q for q in D if q[0] == 'grape'][-1]
        else: key = (k, row, i)
        D.setdefault(key, []).append(i)
    return [(q[0], q[1] if len(q) > 1 else None, q[2] if len(q) > 2 else None, L) for q, L in D.items()]
