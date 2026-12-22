# TRUNCATE: the table tilts and everything slides off.  -> drop/tilt.npz  (pose of every group every 1/60 s of real time, table at height 0)
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from props import *
t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; materials(); materials2_ok = True
P = laid_table_nomat() if 'laid_table_nomat' in globals() else laid_table(); GR = groups(P); N = 150; TS = .5
ANG = lambda t: math.radians(41) * float(eye.ss(.0, .62, t)) - math.radians(41) * float(eye.ss(1.28, 1.95, t))
sc.render.fps = 30; bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.time_scale = TS; W.substeps_per_frame = 16; W.solver_iterations = 30; W.point_cache.frame_start = 1; W.point_cache.frame_end = N + 1
name0 = ['']
def rb(o, kind, mass, fr, shape):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = fr; r.restitution = .3 if name0[0] in ('plate', 'fruit', 'glass', 'grape') else .08; r.use_margin = True; r.collision_margin = .0005; r.angular_damping = .08; r.linear_damping = .01; return r
def hullobj(L, name):
    V, F, o = [], [], 0
    for i in L:
        g = P[i][1]
        if isinstance(g, tuple): v, f = np.asarray(g[0]), g[1]
        else: g.verts.index_update(); v = np.array([q.co for q in g.verts]); f = [[q.index for q in x.verts] for x in g.faces]
        V.append(v); F += [[k + o for k in q] for q in f]; o += len(v)
    V = np.concatenate(V); c = V.mean(0); sh = {'nest': (.80, .86), 'grape': (.66, .66), 'fruit': (.66, .66), 'bread': (.72, .72), 'cheese': (.94, .97), 'glass': (.98, 1), 'card': (.9, 1)}.get(name, (1, 1)); lo = V[:, 2].min(); V = np.stack([c[0] + (V[:, 0] - c[0]) * sh[0], c[1] + (V[:, 1] - c[1]) * sh[0], lo + .0004 + (V[:, 2] - lo) * sh[1]], 1); me = bpy.data.meshes.new(name); me.from_pydata((V - c).tolist(), [], F); ob = bpy.data.objects.new(name, me); ob.location = c; sc.collection.objects.link(ob); return ob
MASS = dict(plate=.55, nest=.35, glass=.2, napkin=.05, silver=.06, card=.004, stick=1., candle=.08, bowl=.9, fruit=.18, cutboard=.7, bread=.3, cheese=.4, grape=.008, bottle=1.3, shaker=.2, bits=.01); FR = dict(plate=.24, nest=.34, glass=.30, napkin=.42, silver=.26, card=.4, stick=.34, candle=.9, bowl=.24, fruit=.4, cutboard=.30, bread=.45, cheese=.45, grape=.4, bottle=.32, shaker=.35, bits=.5)
tb = bpy.data.objects.new('tb', None); me = bpy.data.meshes.new('tb'); bx = box((TW, TL, TT), (0, 0, 0), 0); bx.to_mesh(me); tb = bpy.data.objects.new('tb', me); sc.collection.objects.link(tb); C = Vector((0, 0, TOP - TT / 2)); tb.location = C; r = rb(tb, 'PASSIVE', 1, .6, 'BOX'); r.kinematic = True
me = bpy.data.meshes.new('fl'); fb = box((14, 14, .4), (0, 0, 0), 0); fb.to_mesh(me); flo = bpy.data.objects.new('fl', me); sc.collection.objects.link(flo); flo.location = (0, 0, -.62 - .2); rb(flo, 'PASSIVE', 1, .6, 'BOX').restitution = .3
for f in range(1, N + 2): tb.rotation_euler = (0, ANG((f - 1) / 30 * TS), 0); tb.keyframe_insert('rotation_euler', frame=f)
OB = []
for n, row, side, L in GR:
    if n == 'table': OB.append(None); continue
    if n == 'bits': OB.append(None); continue
    name0[0] = n; o = hullobj(L, n); rb(o, 'ACTIVE', MASS[n], FR[n], 'MESH' if n in ('plate', 'bowl') else 'CONVEX_HULL'); OB.append(o)
A = np.zeros((N + 1, len(GR), 7)); A[..., 3] = 1; base = np.array([o.location if o else (0, 0, 0) for o in OB]); print('# bodies', len(OB), round(time.time() - t0, 1), flush=True)
for f in range(1, N + 2):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for i, o in enumerate(OB):
        if o: m = o.evaluated_get(dg).matrix_world; A[f - 1, i, :3] = m.translation; A[f - 1, i, 3:] = m.to_quaternion()
np.savez_compressed(H / 'tilt.npz', A=A, base=base, dt=TS / 30, ang=[ANG(i / 30 * TS) for i in range(N + 1)]); z = A[:, 1:, 2]; mv = np.linalg.norm(A[3, :, :3] - base, axis=1); print('# popped', [(GR[i][0], round(float(mv[i]), 3)) for i in np.argsort(-mv)[:8] if OB[i]]); print('# sim done', round(time.time() - t0, 1), 'still on the table at the end:', [GR[i][0] for i in range(1, len(GR)) if OB[i] and A[-1, i, 2] > .3], 'moved before tilt:', round(float(np.abs(A[3, :, :3] - base)[[i for i in range(len(OB)) if OB[i]]].max()), 4))
