# DROP: the table hits the floor.  -> drop/smash.blend (all pieces, at rest pose) + drop/smash.npz (pose of every piece, 1 step = SLOW/30 s)
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from props import *
t0 = time.time(); N = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else 220; sc = start(48, 100); materials2(); R = random.Random(12); SLOW, V = .22, 3.5; DT = SLOW / 30; HOLD = 3; PCS = bpy.data.collections.new('pieces'); sc.collection.children.link(PCS)
src = (H / 'smash.py').read_text(encoding='utf-8'); exec(src[src.index('def cut('):src.index('items = []')])             # cut, shatter, splinter
P = laid_table(); items = []; fly = []; splash = []; cen = lambda g: Vector(np.asarray(g[0]).mean(0)) if isinstance(g, tuple) else mid(g)
for k, b, m, row in P:
    c = cen(b)
    if k in ('dowel', 'flame', 'wick'): continue
    if k in ('wine', 'bwine', 'sauce'): splash.append((k, tuple(c))); continue
    if k in ('noodle', 'parm', 'bits', 'basil', 'leafy', 'stem', 'card'): o = npmesh(k, *b, m, PCS) if isinstance(b, tuple) else commit(b, k, m, PCS); fly.append((o, k)); continue
    if k == 'board': pc = splinter(b, 1, [R.uniform(-.45, -.05), R.uniform(.25, .6)][:R.choice((1, 2, 2))])
    elif k == 'rail': ax = 1 if abs(c.x) > .2 and abs(c.y) < .1 else 0; pc = splinter(b, ax, [R.uniform(-.3, .3) if ax else R.uniform(-.1, .1)])
    elif k == 'leg': pc = splinter(b, 2, [R.uniform(.20, .5)])
    elif k == 'plate': pc = shatter(b, R.randint(6, 11), flat)
    elif k == 'glass': pc = shatter(b, R.randint(9, 13), rnd)
    elif k == 'bottle': pc = shatter(b, 16, rnd)
    elif k == 'candle': pc = shatter(b, 1, lambda: Vector((.2, .1, 1)))
    elif k == 'cutboard': pc = splinter(b, 1, [c.y + .02])
    else: pc = [b]
    for x in pc:
        if len(m) == 1: m = m * 2
        o = commit(x, k, m, PCS)
        if o: items.append((o, k))
print('# pieces', len(items), 'flying', len(fly), round(time.time() - t0, 1), flush=True)
bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.time_scale = SLOW; W.substeps_per_frame = 10; W.solver_iterations = 20; W.point_cache.frame_start = 1; W.point_cache.frame_end = N + 1
def rb(o, kind, mass, fr, bo, shape='CONVEX_HULL'):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = fr; r.restitution = bo; r.use_margin = True; r.collision_margin = .0004; r.linear_damping = .02; r.angular_damping = .05; return r
fl = commit(box((12, 12, .4), (0, 0, -.2), 0), 'ground', ['floor']); rb(fl, 'PASSIVE', 1, .7, .15, 'BOX')
DEN = dict(board=650, rail=650, leg=650, block=650, cutboard=650, plate=2300, glass=2400, bottle=2400, silver=7800, stick=5000, candle=900, bowl=2600, fruit=900, cork=250, foil=2500, blabel=600, napkin=300, bread=300, cheese=1000, grape=1000, meat=1000, shaker=900); LATE = {'board', 'rail', 'leg', 'block'}; base = []
def linear(o):
    for la in o.animation_data.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if 'kinematic' in fc.data_path else 'LINEAR'
def launch(k, p):
    """start velocity (m/s): the table stops, what stands on it jumps"""
    if k not in LATE: hop = R.uniform(.25, 1.) * {'fruit': 1.35, 'grape': 1.3, 'meat': 1.4, 'noodle': 1.35, 'stick': .7, 'bowl': .55, 'cutboard': .5, 'napkin': 1.1, 'bread': .8, 'cheese': .8}.get(k, 1.); return Vector(((p.x * 1.1 + R.gauss(0, .35)) * 1.1, (p.y * .5 + R.gauss(0, .35)) * 1.1, 1.5 * hop + .5))
    return Vector(((p.x * 1.1 + R.gauss(0, .35)) * .35, (p.y * .5 + R.gauss(0, .35)) * .35, -V * {'board': .55, 'rail': .3}.get(k, 0)))
for o, k in items:
    bb = [max(c[i] for c in o.bound_box) - min(c[i] for c in o.bound_box) for i in range(3)]; vol = max(1e-7, bb[0] * bb[1] * bb[2] * .5); r = rb(o, 'ACTIVE', max(.003, vol * DEN[k]), .55, {'fruit': .35, 'plate': .22, 'glass': .25, 'grape': .3, 'meat': .1}.get(k, .12)); b0 = o.location.copy(); base.append(tuple(b0)); v = launch(k, b0) * DT; r.kinematic = True; r.keyframe_insert('kinematic', frame=1)
    for q in range(HOLD + 1): o.location = b0 + v * q; o.keyframe_insert('location', frame=1 + q)
    if k not in LATE: o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=1); g = {'plate': .10, 'glass': .10, 'grape': .2, 'meat': .15}.get(k, .05); o.rotation_euler = [R.gauss(0, g) for _ in range(3)]; o.keyframe_insert('rotation_euler', frame=1 + HOLD)
    linear(o); r.kinematic = False; r.keyframe_insert('kinematic', frame=2 + HOLD)
n = len(items); A = np.zeros((N + 1, n + len(fly), 7)); A[..., 3] = 1
for f in range(1, N + 2):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for i, (o, k) in enumerate(items): m = o.evaluated_get(dg).matrix_world; A[f - 1, i, :3] = m.translation; A[f - 1, i, 3:] = m.to_quaternion()
print('# simulated', round(time.time() - t0, 1), flush=True)
for j, (o, k) in enumerate(fly):                                     # noodles, leaves, cheese flakes, cards: thrown, no collisions, they stop on the floor
    p = o.location.copy(); base.append(tuple(p)); v = launch(k, p); ax = rnd(); w = R.uniform(1, 5) * {'parm': 6, 'bits': 6, 'card': 2}.get(k, 1); drag = {'basil': 3.2, 'leafy': 2.6, 'parm': 1.2, 'card': 3.}.get(k, .25); q = p.copy(); ang = 0; lo = .004 + R.uniform(0, .02) * (k == 'noodle'); land = False
    for f in range(N + 1):
        A[f, n + j, :3] = q; A[f, n + j, 3:] = Quaternion(ax, ang)
        for _ in range(4): h = DT / 4; v.z -= 9.8 * h; v *= 1 - drag * h; q = q + v * h
        if q.z < lo: q.z = lo; v = Vector((v.x * .6, v.y * .6, 0)); w *= .5
        ang += w * DT
bolts = ropes(sc, 0.); BI = [i for i, (o, k) in enumerate(items) if k == 'board']; att = []; base = np.array(base)
for c, k, o in bolts:
    if k == 'rope': bpy.data.objects.remove(o); continue
    p = np.array([*BOLT[c], TOP - .01]); bi = min(BI, key=lambda i: min((Vector(v.co) + Vector(base[i]) - Vector(p)).length for v in items[i][0].data.vertices)); o.name = f'{k}_{c}'; PCS.objects.link(o); sc.collection.objects.unlink(o); o['piece'] = bi
    if k == 'knot': att.append((c, bi))
# limp rope ends: a hanging chain fixed to each knot
M = 15; SEG = .034; RP = np.zeros((N + 1, 4, M, 3)); rg = np.random.default_rng(2)
for c, bi in att:
    x, y = BOLT[c]; top = np.array([x * .80, y * .74, 5.2]); u = top - np.array([x, y, TOP + .064]); u /= np.linalg.norm(u); loc = [np.array([x, y, TOP + .059]) + u * s - base[bi] for s in (.330, .358)]; X = np.array([loc[1] + base[bi] + u * SEG * i for i in range(M)]); O = X.copy(); side = rg.normal(0, 1, 3) * .5; side[2] = 0; O -= (np.array([0, 0, -V])[None] + side[None] * np.linspace(0, 1, M)[:, None]) * DT / 4
    for f in range(N + 1):
        q = Quaternion(A[f, bi, 3:]); a = [np.array(q @ Vector(l)) + A[f, bi, :3] for l in loc]; RP[f, c] = X; RP[f, c, 0] = a[1]
        for _ in range(4):
            Y = X + (X - O) * .9985; Y[:, 2] -= 9.8 * (DT / 4) ** 2; O = X; X = Y; X[0] = a[1]; X[1] = a[1] + (a[1] - a[0]) / np.linalg.norm(a[1] - a[0]) * SEG
            for _ in range(24):
                d = X[1:] - X[:-1]; L = np.linalg.norm(d, axis=1)[:, None] + 1e-9; k_ = d * (1 - SEG / L) * .5; X[:-1] += k_; X[1:] -= k_; b = X[2:] + X[:-2] - 2 * X[1:-1]; X[1:-1] += b * .06; X[0] = a[1]
            X[:, 2] = np.maximum(X[:, 2], .012)
W2 = [dict(k=k, c=c) for k, c in splash]; bpy.ops.rigidbody.world_remove(); bpy.data.objects.remove(fl)
for i, o in enumerate([o for o, _ in items] + [o for o, _ in fly]): o.animation_data_clear(); o.name = f'p{i:04d}'; o['kind'] = ([k for _, k in items] + [k for _, k in fly])[i]; o.rotation_mode = 'QUATERNION'; o.location = base[i]; o.rotation_quaternion = (1, 0, 0, 0)
import json; np.savez_compressed(H / 'smash.npz', A=A, base=base, dt=DT, rope=RP, splash=json.dumps(W2)); bpy.ops.wm.save_as_mainfile(filepath=str(H / 'smash.blend'), compress=False); print('# saved', round(time.time() - t0, 1), 'lowest', round(float(A[:, :n, 2].min()), 3), 'highest', round(float(A[..., 2].max()), 2))
