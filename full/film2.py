# DROP TABLE, the film.  blender -b --python drop/film.py -- frames=a-b|a,b,c samples=64 pct=100 out=fr
#   0..73 and 622..779 use the broken table (drop/smash.blend + smash.npz), 74..621 the whole one (+ tilt.npz)
import sys, pathlib, time, json, os; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from props import *
opt = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:]); OUT = H / opt.get('out', 'fr'); OUT.mkdir(exist_ok=True); SAMP, PCT = int(opt.get('samples', 64)), int(opt.get('pct', 100)); FR_ = opt['frames']; FR = [int(x) for x in FR_.split(',')] if ',' in FR_ or '-' not in FR_ else list(range(*[int(x) for x in FR_.split('-')], int(opt.get('step', 1))))
FR = [f for f in FR if 'force' in opt or not (OUT / f'{f:05d}.png').exists()]
TM = json.loads((H / 'timing.json').read_text()); END = TM['end']; NF = round(END * 30); ss = lambda a, b, t: float(eye.ss(a, b, t)); word = lambda l, w: next(x['t'] for x in TM['lines'][l]['words'] if x['w'].lower().startswith(w))
Z = .62; REW0, REWH, REWU = 1.95, 2.45, 3.12; SNAP = 20.02; IMPACT = SNAP + .70; RV = 25.05; TA = .07; F1, F2 = 74, 622
HOP = [word(2, 'every') + .12 + .36 * i for i in range(4)]; DEL1 = word(3, 'takes') + .05; DELA = word(4, 'takes') + .02; BACK1 = (12.72, 13.36); TILT = word(5, 'clears') - .30; RATE = .92; BACK2 = (17.55, 18.16); BRK = [19.22, 19.62, SNAP]
def tau_main(t):
    """how far the smash has run (seconds of real time)"""
    a = TA + .22 * REW0
    if t < REW0: return TA + .22 * t
    if t < REWH: return a * (1 - ss(REW0, REWH, t))
    f = lambda q: .22 * (q - IMPACT) + .04 * (1 - math.exp(-(q - IMPACT) / .05))
    return max(0, f(t)) if t < RV else f(RV) + (TA - f(RV)) * ss(RV, END, t)
SH_main = lambda t: 0 if t < 18.26 else 1 if t < SNAP + .15 else 2
D0 = [(Vector((x * .80, y * .74, 5.2)) - Vector((x, y, TOP + Z + .064))) for x, y in BOLT]; Q0 = Vector((*BOLT[0], TOP + Z + .059)) + D0[0].normalized() * .80
K = {0: [(0, (.55, -3.35, 1.35), (0, -.05, .62), 40, (0, -.75, .6)), (1.95, (.47, -3.10, 1.28), (0, -.05, .66), 40, (0, -.75, .6)), (3.10, (.50, -3.45, 2.25), (0, -.10, 1.36), 44, (0, -.8, 1.4)), (4.20, (-.44, -1.62, 2.02), (.03, -.60, 1.50), 42, (.0, -.80, 1.42)), (5.25, (.34, -1.60, 2.08), (0, -.50, 1.49), 41, (.0, -.72, 1.42)), (6.05, (.10, -2.40, 2.85), (0, -.06, 1.34), 40, (0, -.4, 1.4)), (7.45, (-.12, -2.46, 2.80), (0, -.05, 1.34), 40, (0, -.3, 1.4)),
         (8.6, (-.45, -2.72, 2.42), (0, -.10, 1.44), 40, (0, -.4, 1.4)), (10.3, (-.52, -2.60, 2.38), (0, -.10, 1.42), 40, (0, -.4, 1.4)), (12.7, (-.22, -2.80, 2.55), (0, -.08, 1.42), 40, (0, -.4, 1.4)), (13.6, (.0, -2.80, 2.36), (0, -.10, 1.38), 40, (0, -.5, 1.4)), (15.5, (-.25, -2.66, 2.22), (.04, -.12, 1.33), 40, (0, -.5, 1.38)), (17.2, (-.28, -2.20, 1.98), (0, -.28, 1.36), 40, (0, -.75, 1.38)), (18.3, (-.12, -2.6, 2.25), (0, -.15, 1.38), 40, (0, -.5, 1.38))],
     1: [(18.26, Q0 + Vector((-.20, -.62, .10)), Q0, 58, Q0), (20.2, Q0 + Vector((-.10, -.47, .05)), Q0, 58, Q0)],
     2: [(20.0, (.72, -3.30, 2.10), (0, -.10, 1.40), 40, (0, -.75, 1.38)), (20.38, (.68, -3.32, 1.90), (0, -.10, 1.22), 40, (0, -.75, 1.2)), (IMPACT, (.58, -3.34, 1.44), (0, -.08, .74), 40, (0, -.75, .7)), (22.8, (.34, -3.02, 1.16), (0, -.10, .56), 40, (0, -.75, .55)), (24.9, (.48, -3.20, 1.28), (0, -.07, .58), 40, (0, -.75, .55)), (END, (.55, -3.35, 1.35), (0, -.05, .62), 40, (0, -.75, .6))]}
def spline(k, t, m0=None, m1=None):
    T = [q[0] for q in k]; Y = np.array([[*q[1], *q[2], q[3], (Vector(q[4]) - Vector(q[1])).length] for q in k]); n = len(k); d = np.diff(Y, axis=0) / np.diff(T)[:, None]; m = np.zeros_like(Y)
    for i in range(1, n - 1): m[i] = np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / (d[i - 1] + d[i] + 1e-12 * np.sign(d[i] + 1e-30)), 0)   # smooth, never overshoots
    if m0 is not None: m[0] = m0
    if m1 is not None: m[-1] = m1
    t = min(max(t, T[0]), T[-1]); i = min(n - 2, max(0, int(np.searchsorted(T, t, 'right')) - 1)); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    y = (1 + 2 * u) * (1 - u) ** 2 * Y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * Y[i + 1] + u * u * (u - 1) * h * m[i + 1]
    return y
def wob(y, t, w):
    y[:3] += w * np.array([math.sin(t * 1.9) + .5 * math.sin(t * 4.3), math.sin(t * 1.4 + 2), math.sin(t * 2.3 + 1) + .4 * math.sin(t * 5.1)])
    return y
def shake(y, q):
    if q > 0: a = .030 * math.exp(-q / .16); y[2] += a * math.sin(q * 62); y[5] += a * .9 * math.sin(q * 55 + 1); y[3] += a * .5 * math.sin(q * 71)
    return y
# ---------------------------------------------------------------- the two new parts, each on its own clock
PART = opt['part']; WIRE = 'wire' in opt; NEV = 1e9; OFF = .8; T1 = 751 / 30; SL = lambda k, t: (spline(K[k], t + .002) - spline(K[k], t - .002)) / .004; OK_ = (0, (.50, -3.72, 2.14), (0, -.10, 1.17), 40, (0, -.75, 1.38)); HOP = [NEV] * 4; DEL1 = DELA = TILT = NEV; BACK1 = BACK2 = (NEV, NEV + 1); FS = lambda t: 3.2
f_ = lambda q: .22 * q + .04 * (1 - math.exp(-q / .05)); TAIL = f_(T1 - IMPACT); SH = lambda t: 0
if PART == 'open':
    SNAP, IMPACT, REW0, REWH, REWU = .50, 1.05, 2.75, 3.25, -9.; BRK = [.17, .33, SNAP]; CUTF = 32; NF = 98; KO = [OK_, (.50, (.49, -3.64, 2.10), (0, -.10, 1.16), 40, (0, -.75, 1.38)), (IMPACT, (.50, -3.42, 1.50), (0, -.06, .76), 40, (0, -.75, .72)), (2.75, *K[0][1][1:])]
    def tau(t): return max(0., f_(t - IMPACT)) if t < REW0 else f_(REW0 - IMPACT) * (1 - ss(REW0, REWH, t))
    def cam(t, sh): y = spline(K[0], t - OFF) if t - OFF >= 1.95 else spline(KO, t, None, SL(0, 1.95)); return shake(wob(y, t - OFF, .0045 * min(1, t / .6)), t - IMPACT)
    whole = lambda f: f < CUTF; SWT = MT = lambda t: t - OFF; CF = CB = NEV
else:
    U = json.loads((H / 'outro.json').read_text()); SNAP = IMPACT = NEV; BRK = [NEV] * 3; REW, REWU = 1.20, 1.92; CUTF = 36; NF = U['frames']; ENDO = NF / 30; CF, CB = U['flip'], U['back']; CARD = Vector((-.175, -.805, TOP + Z + .036))
    KU = [(0, *[None] * 4), (REW, (.50, -3.25, 1.44), (0, -.06, .76), 40, (0, -.75, .75)), (2.05, (.42, -3.02, 2.02), (0, -.10, 1.27), 40, (0, -.75, 1.38)), (U['hold'], (-.30, -2.72, 2.24), (0, -.10, 1.30), 40, (0, -.60, 1.38)), (U['close'], (-.215, -1.325, 1.535), tuple(CARD), 50, tuple(CARD + Vector((0, -.012, 0)))), (U['away'], (-.190, -1.300, 1.520), tuple(CARD), 50, tuple(CARD + Vector((0, -.012, 0)))), (ENDO, *OK_[1:])]
    y0 = spline(K[2], T1); fdir = Vector(y0[3:6]) - Vector(y0[:3]); KU[0] = (0, tuple(y0[:3]), tuple(y0[3:6]), y0[6], tuple(Vector(y0[:3]) + fdir.normalized() * y0[7]))
    def tau(t): return TAIL * (1 - ss(0, REW, t))
    def cam(t, sh): y = spline(KU, t, SL(2, T1)); return wob(y, t + T1, .0045 * min(1, (ENDO - t) / .6) * min(1, y[7] / 2))
    def FS(t): return 3.2 + 5.8 * ss(U['hold'], U['close'], t) * (1 - ss(U['away'], ENDO - .3, t))
    whole = lambda f: f >= CUTF; SWT = lambda t: t - ENDO - OFF; MT = lambda t: (T1 - END) + (END - T1 - OFF) * t / ENDO + 1.5 * math.sin(math.pi * t / ENDO) ** 2
# ---------------------------------------------------------------- bulk keyframes: three per frame, so motion blur is right and cuts stay clean
SUB = (-.4, 0., .4)
def curves(o, path, F, V):
    V = np.asarray(V, float).reshape(len(F), -1); ad = o.animation_data or o.animation_data_create(); act = ad.action or bpy.data.actions.new('a'); ad.action = act
    for i in range(V.shape[1]):
        fc = act.fcurve_ensure_for_datablock(o, data_path=path, index=i) if not path.endswith(('energy', 'lens', 'focus_distance', 'fstop')) else act.fcurve_ensure_for_datablock(o, data_path=path)
        n = len(F); fc.keyframe_points.add(n); co = np.empty(2 * n); co[0::2] = F; co[1::2] = V[:, i]; fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', [1] * n); fc.update()
def poses(o, F, L, Q=None, S=None):
    L = np.asarray(L); o.rotation_mode = 'QUATERNION'
    if Q is not None:
        Q = np.array(Q, float)
        for i in range(1, len(Q)):
            if Q[i] @ Q[i - 1] < 0: Q[i] *= -1
    for path, V in (('location', L), ('rotation_quaternion', Q), ('scale', S)):
        if V is None: continue
        V = np.asarray(V, float)
        if np.ptp(V, axis=0).max() < 1e-7: setattr(o, path, V[0])
        else: curves(o, path, F, V)
def rig(sc):
    d = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', d); sc.collection.objects.link(o); sc.camera = o; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.dof.use_dof = True; d.dof.aperture_fstop = 3.2; d.clip_start = .02; F, L, Q, le, fo = [], [], [], [], []
    for f in FR:
        for s in SUB: y = cam((f + s) / 30, SH(f / 30)); F.append(f + s); L.append(y[:3]); Q.append((Vector(y[3:6]) - Vector(y[:3])).to_track_quat('-Z', 'Y')); le.append(y[6]); fo.append(y[7])
    poses(o, F, L, Q); curves(d, 'lens', F, le); curves(d, 'dof.focus_distance', F, fo); curves(d, 'dof.aperture_fstop', F, [FS(x / 30) for x in F])
def setrender(sc):
    eye.cycles(sc, SAMP, PCT); c = sc.cycles; c.max_bounces = 10; c.transmission_bounces = 10; c.glossy_bounces = 5; c.diffuse_bounces = 4; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .013, .016, 1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.render.motion_blur_position = 'CENTER'
def scenery(sc): room2(sc); lights(sc, .3); window(sc)
def dustmotes(sc):
    L = motes(sc); R = random.Random(6)
    for o in L: v = np.array([R.gauss(0, .035), R.gauss(0, .03), R.uniform(-.03, .015)]); p = np.array(o.location); poses(o, TF, [p + v * MT(t) for t in TT_])
class Liquid:
    """drops thrown from points; joined, smoothed, and rebuilt for every frame"""
    def __init__(s, sc, name, mat, res): s.sc, s.mat = sc, mat; s.mb = bpy.data.metaballs.new(name); s.mb.resolution = s.mb.render_resolution = res; s.mb.threshold = .22; s.o = bpy.data.objects.new(name, s.mb); sc.collection.objects.link(s.o); s.o.hide_render = True; s.dr = []; s.lq = None
    def burst(s, at, d, n=120, r=(.020, .030), t0=0., R=random):
        at, d = Vector(at), Vector(d); arms = [d + Vector((R.gauss(0, .45), R.gauss(0, .45), R.gauss(0, .35))) * min(1, d.length / 2) for _ in range(4)]
        for i in range(n): u = (i // 4 / (n / 4)) ** .9; v = arms[i % 4] * (.35 + .8 * u) + Vector((R.gauss(0, .035), R.gauss(0, .035), R.gauss(0, .035))) * (.3 + 4 * u ** 3); e = s.mb.elements.new(); e.radius = R.uniform(*r) * (1.35 - 1.05 * u ** .7); s.dr.append((e, e.radius, at + Vector((R.gauss(0, .012), R.gauss(0, .012), R.uniform(-.015, .02))), v, t0))
    def show(s, tm):
        if s.lq: me = s.lq.data; bpy.data.objects.remove(s.lq); bpy.data.meshes.remove(me); s.lq = None
        on = 0
        for e, r, p, v, t0 in s.dr:
            t = tm - t0
            if t <= 0: e.co = (0, 0, -50 - 5 * (r * 100 % 7)); e.radius = .0001; continue
            q = p + v * t; q.z -= 4.9 * t * t; on += 1; e.radius = r
            if q.z < .004: h = max(.0, (v.z + math.sqrt(max(0, v.z ** 2 + 19.6 * (p.z - .004)))) / 9.8); q = p + v * h * 1.02; q.z = .001; e.radius = r * .85
            e.co = q
        if not on: return
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(s.o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if not len(me.vertices): return
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s.lq = bpy.data.objects.new('liquid', me); s.sc.collection.objects.link(s.lq); me.materials.clear(); me.materials.append(MATS[s.mat]); md = s.lq.modifiers.new('s', 'SMOOTH'); md.factor = .8; md.iterations = 14
def swap(old, name, L):
    if old: me = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me)
    return npmesh(name, *tubes(L), ['ropeg']) if L else None
def tuft(e, d, n, rg, L=(.012, .034), r=.0042):
    out = []
    for _ in range(n): v = np.asarray(d) + rg.normal(0, .42, 3); t = np.linspace(0, 1, 7)[:, None]; out.append(tube(e + rg.normal(0, r, 3) + v * rg.uniform(*L) * t + np.array([0, 0, -.014]) * t ** 2 * rg.uniform(0, 1.2), .00042, 4, False))
    return out
def wires(sc):
    """the same picture as bare 3D geometry"""
    m = bpy.data.materials.new('wire'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; w = N('ShaderNodeWireframe'); w.use_pixel_size = True; w.inputs[0].default_value = .9 * PCT / 100; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; b = N('ShaderNodeMix'); b.data_type = 'RGBA'; b.inputs[6].default_value = (.026, .040, .052, 1); b.inputs[7].default_value = (.005, .008, .012, 1); nt.links.new(lw.outputs['Facing'], b.inputs[0]); c = N('ShaderNodeMix'); c.data_type = 'RGBA'; nt.links.new(w.outputs[0], c.inputs[0]); nt.links.new(b.outputs[2], c.inputs[6]); ge = N('ShaderNodeNewGeometry'); dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = (-.42, -.62, .66); nt.links.new(ge.outputs['Normal'], dt.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = 1.; nt.links.new(dt.outputs['Value'], mr.inputs[0]); lc = N('ShaderNodeMix'); lc.data_type = 'RGBA'; lc.inputs[6].default_value = (.045, .040, .040, 1); lc.inputs[7].default_value = (1.25, .52, .07, 1); nt.links.new(mr.outputs[0], lc.inputs[0]); nt.links.new(lc.outputs[2], c.inputs[7]); e = N('ShaderNodeEmission'); nt.links.new(c.outputs[2], e.inputs[0]); o = N('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); sc.view_layers[0].material_override = m; sc.cycles.max_bounces = 0; sc.render.use_motion_blur = True
def go(sc, each):
    t0 = time.time(); sc.frame_start, sc.frame_end = 0, NF; WIRE and wires(sc)
    for f in FR:
        t1 = time.time(); sc.frame_set(f); each(f / 30); sc.render.filepath = str(OUT / f'{f:05d}.png'); bpy.ops.render.render(write_still=True); print('T', f, round(time.time() - t1, 1), flush=True)
TF = [f + s for f in FR for s in SUB]; TT_ = [x / 30 for x in TF]; BROKEN = [f for f in FR if not whole(f)]
if not FR: print('# nothing to do'); sys.exit()
assert len(BROKEN) in (0, len(FR)), 'mix of whole and broken frames'
if BROKEN:
    # ============================================================ the broken table
    bpy.ops.wm.open_mainfile(filepath=str(H / 'smash.blend')); sc = bpy.context.scene; materials(); materials2(); D = np.load(H / 'smash.npz'); A, DT, RP = D['A'], float(D['dt']), D['rope']; setrender(sc); scenery(sc); rig(sc); dustmotes(sc); R = random.Random(21)
    TU = np.array([tau(t) for t in TT_]); I = np.clip(TU / DT, 0, len(A) - 1.001); i0 = I.astype(int); u = (I - i0)[:, None]
    for i in range(A.shape[1]):
        a, b = A[i0, i], A[i0 + 1, i]; q = b[:, 3:] * np.sign((a[:, 3:] * b[:, 3:]).sum(1, keepdims=True) + 1e-9); q = a[:, 3:] * (1 - u) + q * u; q /= np.linalg.norm(q, axis=1, keepdims=True); poses(bpy.data.objects[f'p{i:04d}'], TF, a[:, :3] * (1 - u) + b[:, :3] * u, q)
    for o in [o for o in bpy.data.objects if o.name.startswith(('bolt_', 'knot_'))]: pc = bpy.data.objects[f'p{o["piece"]:04d}']; rest = o.location - Vector(D['base'][o['piece']]); o.parent = pc; o.matrix_parent_inverse = Matrix(); o.location = rest
    # the tied ends are limp: knot and rope hang in the ring like a chain (first link = the lashed part)
    KN = {int(o.name.split('_')[1].split('.')[0]): o for o in bpy.data.objects if o.name.startswith('knot_')}; NS, M = len(A), 15; RP = np.zeros((NS, 4, M, 3)); KP = np.zeros((NS, 4, 3)); KQ = np.zeros((NS, 4, 4)); rg = np.random.default_rng(2); KL = {}
    for c, o in KN.items():
        bi = o['piece']; x, y = BOLT[c]; p0 = np.array([x, y, TOP + .064]); d0 = np.array([x * .80, y * .74, 5.2]) - p0; d0 /= np.linalg.norm(d0); lp = Vector(p0 - D['base'][bi]); LN = np.array([.353] + [.034] * (M - 1)); X = p0 + d0 * np.r_[0, np.cumsum(LN)][:, None]; O = X.copy(); side = rg.normal(0, 1, 3) * .7; side[2] = 0; w = np.linspace(0, 1, M + 1)[:, None]; O -= (np.array([0, 0, -3.5]) + side * w) * DT / 4; KL[c] = (Vector(o.location) + Vector(D['base'][bi]) - Vector(p0), Vector(d0))
        for f in range(NS):
            p = np.array(Quaternion(A[f, bi, 3:]) @ lp) + A[f, bi, :3]; X[0] = p; KP[f, c] = p; e = X[1] - X[0]; e /= np.linalg.norm(e); KQ[f, c] = Vector(d0).rotation_difference(Vector(e)); RP[f, c] = X[1:]
            for _ in range(4):
                Y = X + (X - O) * .9985; Y[:, 2] -= 9.8 * (DT / 4) ** 2; O = X; X = Y; X[0] = p
                for _ in range(16):
                    d = X[1:] - X[:-1]; L_ = np.linalg.norm(d, axis=1); k_ = d * ((1 - LN / L_) * .5)[:, None]; X[:-1] += k_; X[1:] -= k_; b = X[3:] + X[1:-2] - 2 * X[2:-1]; X[2:-1] += b * .05; X[0] = p
                X[1:, 2] = np.maximum(X[1:, 2], .03)
        o.parent = None; r0, _ = KL[c]; k = lambda a: a[i0, c] * (1 - u) + a[i0 + 1, c] * u
        for f in range(1, NS):
            if KQ[f, c] @ KQ[f - 1, c] < 0: KQ[f, c] *= -1
        qs = [Quaternion(q).normalized() for q in k(KQ)]; poses(o, TF, [Vector(a) + q @ r0 for a, q in zip(k(KP), qs)], qs)
    wl, sl = Liquid(sc, 'mw', 'wine', .0030), Liquid(sc, 'ms', 'sauce', .0030)
    for w in json.loads(str(D['splash'])):
        c = w['c']; d = Vector((c[0] * 2.5 + R.gauss(0, .3), R.gauss(0, .5), R.uniform(1.6, 2.5)))
        if w['k'] == 'sauce': sl.burst(c, (c[0] * 1.6 + R.gauss(0, .3), R.gauss(0, .4), R.uniform(1.2, 1.9)), 44, (.012, .019), 0, R)
        elif w['k'] == 'bwine': wl.burst(c, d * 1.05, 200, (.024, .036), 0, R)
        else: wl.burst(c, d, 110, (.020, .030), 0, R)
    for i in range(800):
        w = R.random() < .6; s = R.uniform(.0012, .0035); p = np.array([R.uniform(-.5, .5), R.uniform(-1, 1), R.choice((TOP, .3)) if w else TOP]); v = np.array([p[0] * 2 + R.gauss(0, .7), R.gauss(0, .8), R.uniform(.2, 2.6)]); ax = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); sp = R.uniform(3, 30); o = commit(box((s, s * (R.uniform(4, 11) if w else 1.4), s * .7), (0, 0, 0), 0), 'crumbx', ['raw' if w else 'chinaraw']); h = (v[2] + math.sqrt(v[2] ** 2 + 19.6 * p[2])) / 9.8; tt = np.minimum(TU, h); poses(o, TF, [p + v * x - np.array([0, 0, 4.9 * x * x - .002]) for x in tt], [Quaternion(ax, sp * x) for x in tt], [[min(1, x / .02)] * 3 for x in TU])
    ST = {'r': None}; rg0 = 5
    def each(t):
        x = tau(t); wl.show(x); sl.show(x); i = min(x / DT, len(RP) - 1.001); k = int(i); P = RP[k] * (1 - i + k) + RP[k + 1] * (i - k); L = []; rg = np.random.default_rng(rg0)
        for c in range(4): pt = crpath(P[c], 5); L += strands(pt, .0105, .052, 0, 160, np.random.default_rng(c)); d = pt[-1] - pt[-3]; L += tuft(pt[-1], d / np.linalg.norm(d), 60, rg)
        ST['r'] = swap(ST['r'], 'limp', L)
    go(sc, each); sys.exit()
# ================================================================ the whole table
sc = start(SAMP, PCT); materials2(); setrender(sc); scenery(sc); rig(sc); dustmotes(sc); P = laid_table(); GR = groups(P); D = np.load(H / 'tilt.npz'); A, DT = D['A'], float(D['dt']); ANGS = D['ang']; NA = len(A); R = random.Random(77); TS_ = np.array(TT_)
def height(t):
    if PART == 'outro': u = min(1, max(0, (t - REW) / (REWU - REW))); return Z * (1 - (1 - u) ** 2)
    if t > SNAP: u = min(1, (t - SNAP) / (IMPACT - SNAP)); return Z * (1 - u * u)
    return Z - sum(.0035 * (1 - math.exp(-(t - b) / .05) * math.cos((t - b) * 45)) for b in BRK[:2] if t > b)
def stilt(t):
    """time inside the tilt simulation"""
    return 0.
def table(t):
    s = min(stilt(t) / DT, NA - 1.001); i = int(s); a = float(ANGS[i] * (1 - s + i) + ANGS[i + 1] * (s - i)); sw = .0035 * math.sin(SWT(t) * 1.7); e = t - (TILT + 1.95 / RATE)
    if 0 < e < 3: a += .035 * math.exp(-e / .55) * math.sin(e * 7.5) * (1 - ss(1.0, 1.5, e))
    C = Matrix.Translation((0, 0, TOP - TT / 2)); return Matrix.Translation((.006 * math.sin(SWT(t) * 1.3), 0, height(t))) @ C @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(sw * .5, 4, 'X') @ C.inverted(), s
def rowout(row, dl, t):
    """0 on the table .. 1 gone (DELETE); comes back when the film rewinds"""
    a = DEL1 if row == 1 else DELA + {0: 0, 2: .24, 3: .48}[row]; return ss(a + dl, a + dl + (1.15 if row == 1 else .85), t) * (1 - ss(BACK1[0] + dl, BACK1[1], t))
M_ = [table(t) for t in TT_]; OBJ = {}; flames = []; ntx = 0; spill = Liquid(sc, 'sp', 'wine', .0034)
for gi, (name, row, side, L) in enumerate(GR):
    obs = [(put(P[i]), P[i][0]) for i in L]; em = bpy.data.objects.new('g', None); sc.collection.objects.link(em)
    flip = name == 'card' and row == 0 and side is not None and PART == 'outro' and np.mean([v.co.x for v in obs[0][0].data.vertices]) + obs[0][0].location.x < 0
    if name == 'table': base = Vector((0, 0, 0))
    else: base = Vector(D['base'][gi]) if name != 'bits' else Vector((0, 0, TOP))
    for o, k in obs: o.location = o.location - base; o.parent = em
    ax = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .5))).normalized(); dl = {'nest': 0., 'plate': .05 if base.z > TOP + .016 else .10, 'glass': .03, 'card': .02}.get(name, R.uniform(.02, .12)); s_ = 1 if base.x > 0 else -1; dr = Vector((s_ * R.uniform(.25, .75), R.uniform(-.55, .1), 2.5)); amt = .28 if name == 'glass' else R.uniform(.5, 1.5); hopk = R.uniform(.8, 1.15) * {'nest': 1.12, 'plate': .92, 'glass': .8, 'card': 1.2}.get(name, 1.); jl = R.uniform(.002, .012); LL, QQ, SS = [], [], []; hid = None
    if name == 'glass':                                              # the wine leaves the glass when it tips over
        for i in range(NA):
            up = Quaternion(A[i, gi, 3:]) @ Vector((0, 0, 1))
            if up.z < .62: hid = i * DT; v = (A[min(NA - 1, i + 1), gi, :3] - A[max(0, i - 1), gi, :3]) / (2 * DT); spill.burst(Vector(A[i, gi, :3]) + up * .05 + Vector((0, 0, Z)), Vector(v) + up * .7, 60, (.016, .024), hid, R); break
    for t, (M, s) in zip(TT_, M_):
        sc3 = 1.
        if name == 'table': m = M
        elif s > 0 and name != 'bits':
            i = int(s); u = s - i; a, b = A[i, gi], A[i + 1, gi]; qa, qb = Quaternion(a[3:]), Quaternion(b[3:]); w_ = ss(2, 20, s); fx = M @ Matrix.Translation(base); sp_ = Vector(a[:3] * (1 - u) + b[:3] * u) + Vector((0, 0, height(t))); m = Matrix.Translation(fx.translation.lerp(sp_, w_)) @ fx.to_quaternion().slerp(qa.slerp(qb, u), w_).to_matrix().to_4x4()
        else:
            off = Vector((0, 0, 0)); rot = Quaternion((1, 0, 0, 0))
            if row is not None:
                h = (t - HOP[row]) / .42; g = 0 if not 0 < h < 1 else 4 * h * (1 - h); off.z += .088 * hopk * g; rot = Quaternion(ax, .10 * g * (.5 if name == 'glass' else 1)); p = rowout(row, dl, t)
                if p > 0: off += Vector((dr.x * p ** 2.2, dr.y * p ** 2.2, .10 * min(1, p * 4) + dr.z * p ** 2.4)); rot = rot @ Quaternion(ax, amt * p ** 1.4)
                if p > .985: sc3 = 0.
            if t > SNAP: f_ = min(1, (t - SNAP) / .5); off.z += jl * math.sin(f_ * math.pi) * 1.6; rot = rot @ Quaternion(ax, .05 * math.sin(f_ * math.pi))
            if name == 'bits' and s > 2: sc3 = 0.
            if flip:                                               # row 1's card jumps, spins once and lands as the TABLE card; later it spins back
                for a_, up in ((CF, 1), (CB, 0)):
                    h = min(1, max(0, (t - a_) / .55)); g = 4 * h * (1 - h); off.z += .075 * g; rot = Quaternion((0, 0, 1), 2 * math.pi * ss(0, 1, h)) @ rot
                k_ = ss(CF + .1, CF + .45, t) * (1 - ss(CB + .1, CB + .45, t)); sc3 = 1 + .55 * k_; off.z += .0079 * k_
            m = M @ Matrix.Translation(base + off) @ rot.to_matrix().to_4x4()
        LL.append(m.translation.copy()); QQ.append(m.to_quaternion()); SS.append((sc3,) * 3)
    poses(em, TF, LL, QQ, SS)
    if flip:
        g = G('cardT').set(Roughness=.85); tx = g.n('TexImage'); tx.image = bpy.data.images.load(str(H / 'cardT.png')); uv = g.n('UVMap'); uv.uv_map = 'uv'; g.l(uv.outputs[0], tx.inputs[0]); g.l(tx.outputs[0], g.b.inputs['Base Color']); o0 = obs[0][0]; o2 = o0.copy(); o2.data = o0.data.copy(); o2.data.materials[0] = MATS['cardT']; sc.collection.objects.link(o2); vis = [CF + .275 < t < CB + .275 for t in TT_]
        for o_, v_ in ((o0, [not a for a in vis]), (o2, vis)): poses(o_, TF, [o_.location] * len(TF), None, [(1. if a else 0.,) * 3 for a in v_])
    for o, k in obs:
        if k == 'wine' and hid is not None: poses(o, TF, [o.location] * len(TF), None, [(0. if stilt(t) > hid else 1.,) * 3 for t in TT_])
        if k == 'flame':
            ph = side * 2.1; lit = [(1 - ss(.03, .12, abs(stilt(t)))) * (1 - ss(SNAP + .02, SNAP + .22, t)) * ss(REWU - .25, REWU + .1, t) for t in TT_]; fl = [1 + .10 * math.sin(t * 11 + ph) + .07 * math.sin(t * 23.7 + ph * 2) for t in TT_]; poses(o, TF, [o.location - Vector((0, 0, .025 * (1 - a_ * b_))) for a_, b_ in zip(lit, fl)], None, [(a_ ** .5, a_ ** .5, max(1e-4, a_ * b_)) for a_, b_ in zip(lit, fl)])
            li = light(sc, 'POINT', (0, 0, 0), None, 2.2, (1., .50, .18), .010); li.parent = em; li.location = o.location + Vector((0, 0, .015)); curves(li.data, 'energy', TF, [max(1e-4, 2.2 * a_ * b_ ** 2) for a_, b_ in zip(lit, fl)])
# ropes: every knot turns in its ring so the rope always points at the ceiling
CUT = .80; rgs = np.random.default_rng(9); DYN = {'r': None}
for c, (x, y) in enumerate(BOLT):
    p0 = Vector((x, y, TOP + Z + .064)); top = Vector((x * .80, y * .74, 5.2)); d0 = (top - p0).normalized(); o0 = np.array([x, y, TOP + Z + .059]); un = np.array(d0); rot = math.atan2(y, x) + math.pi / 2; bolt = commit(ringbolt(x, y, TOP + Z, rot), 'bolt', ['iron']); kn, _ = tied(x, y, TOP + Z, tuple(top), 11 + c); knot = npmesh('knot', *tubes(kn), ['ropeg']); at = lambda s: o0 + un * s
    stub = npmesh('stub', *tubes(strands([at(.36), at(CUT)], .0105, .052, 0, 300, rgs)), ['ropeg']); upper = npmesh('upper', *tubes(strands([at(CUT), at(4.4)], .0105, .052, 2 * np.pi * (CUT - .36) / .052, 300, rgs)), ['ropeg']); f1 = npmesh('fray', *tubes(tuft(at(CUT), un, 90, rgs)), ['ropeg']); f2 = npmesh('fray', *tubes(tuft(at(CUT), -un, 90, rgs)), ['ropeg'])
    B0 = Matrix.Translation((0, 0, Z)).inverted(); W = []
    for M, s in M_: p = M @ Vector((x, y, TOP + .064)); d = (top - p).normalized(); W.append((p, d0.rotation_difference(d)))
    poses(bolt, TF, [(M @ B0 @ Matrix.Translation(bolt.location)).translation for M, s in M_], [M.to_quaternion() for M, s in M_])
    for o, kind in ((knot, 'k'), (stub, 's'), (upper, 'u'), (f1, 'fs'), (f2, 'fu')):
        r0 = o.location - p0; LL, QQ, SS = [], [], []
        for t, (p, q) in zip(TT_, W):
            loc, sc3 = p + q @ r0, 1.; e = t - SNAP; whole = t < SNAP; macro = c == 0 and SH(t) == 1
            if kind in 'u fu' and not whole:
                a = 1 - math.exp(-e / .16); hp = Vector((x, y, TOP + Z + .064)); loc = hp + r0 + Vector((.10 * math.sin(e * 16 + c) * a, .06 * math.sin(e * 13 + 2 * c) * a, 2.4 * a)); q = Quaternion((1, 0, 0, 0))
            if kind in ('fs', 'fu') and whole: sc3 = 0.
            if macro and kind in ('s', 'u', 'fs', 'fu'): sc3 = 0.
            LL.append(loc); QQ.append(q); SS.append((sc3,) * 3)
        poses(o, TF, LL, QQ, SS)
def fraying(t):
    """the rope in close-up: strand after strand gives way"""
    x, y = BOLT[0]; top = np.array([x * .80, y * .74, 5.2]); un = top - np.array([x, y, TOP + Z + .064]); un /= np.linalg.norm(un); o0 = np.array([x, y, TOP + height(t) + .059]); U = np.cross(un, (0, 0, 1.)); U /= np.linalg.norm(U); V = np.cross(un, U); r = .0105; L = []; rg = np.random.default_rng(3); gone = sum(t > b for b in BRK)
    def pos(u, w, rad): return o0 + u[:, None] * un + rad[:, None] * (np.cos(w)[:, None] * U + np.sin(w)[:, None] * V)
    for k in range(3):
        b = BRK[(k + 1) % 3]; ph = 2 * np.pi * (k / 3) + 1.1
        if t < b:
            u = np.linspace(.40, 1.45, 330); near = np.exp(-((u - CUT) / .05) ** 2); w = (u - .36) / .052 * 2 * np.pi + ph; L.append(tube(pos(u, w - .5 * near * gone, r * .52 * (1 - .45 * near * (gone > 0) - .2 * near * (gone > 1))), r * .56 * (1 - .10 * near * gone), 12)); n = int(14 + 60 * gone)
            for _ in range(n): c = rg.normal(CUT, .035); i = np.array([c]); q = pos(i, (i - .36) / .052 * 2 * np.pi + ph, np.array([r * 1.0]))[0]; v = rg.normal(0, 1, 3); v /= np.linalg.norm(v); s = np.linspace(0, 1, 6)[:, None]; L.append(tube(q + v * rg.uniform(.006, .020) * s, .00022, 3, False))
        else:
            e = 1 - math.exp(-(t - b) / .07) * math.cos((t - b) * 38)
            for sg, a, z in ((1, .40, CUT), (-1, 1.45, CUT)):
                end = z - sg * .012 * min(1, max(e, 0)); u = np.linspace(a, end, 170); d = np.abs(u - end); cu = e * np.exp(-d / .034); w = (u - .36) / .052 * 2 * np.pi + ph + sg * 1.5 * cu; P_ = pos(u, w, r * .52 + .036 * cu); P_[:, 2] -= .012 * cu ** 2; P_[:, 2] += (Z - height(t) + .22 * (1 - math.exp(-(t - SNAP) / .06))) if sg < 0 and t > SNAP else 0; L.append(tube(P_, r * .56 * (1 - .15 * cu), 12)); g = P_[-1] - P_[-4]; L += tuft(P_[-1], g / np.linalg.norm(g), 46, rg, (.010, .030), .0032)
    return L
def each(t):
    spill.show(stilt(t)); DYN['r'] = swap(DYN['r'], 'fraying', fraying(t) if SH(t) == 1 else None)
go(sc, each)
