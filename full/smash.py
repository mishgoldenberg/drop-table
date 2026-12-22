# the smash, with real physics.  blender -b --python drop/smash.py -- samples pct frame,frame,...
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from world import *
A = sys.argv[sys.argv.index('--') + 1:]; SHOTS = [int(x) for x in A[2].split(',')]; sc = start(int(A[0]), int(A[1])); room(sc); lights(sc, 0); R = random.Random(12)
SLOW, V = .22, 3.6                                                   # slow motion factor, speed at impact (m/s)

def cut(b, p, n):
    """split a closed bmesh by a plane into two closed ones; the new faces get material 1 (raw inside)"""
    out = []
    for s in (1, -1):
        c = b.copy(); r = bmesh.ops.bisect_plane(c, geom=c.verts[:] + c.edges[:] + c.faces[:], plane_co=p, plane_no=Vector(n) * s, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if e:
            f = bmesh.ops.triangle_fill(c, edges=e, use_beauty=True, use_dissolve=False)
            for x in f['geom']:
                if isinstance(x, bmesh.types.BMFace): x.material_index = 1; x.smooth = False
        if len(c.faces) > 3: out.append(c)
        else: c.free()
    return out
def mid(b): return sum((v.co for v in b.verts), Vector()) / len(b.verts)
def rnd(): return Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
def shatter(b, n, normal, pick=None):
    """keep halving the biggest piece"""
    L = [b]
    for _ in range(n):
        L.sort(key=lambda x: max(((v.co - mid(x)).length for v in x.verts))); x = L.pop(); v = R.choice(x.verts[:]).co.lerp(mid(x), R.uniform(.35, 1.)); L += cut(x, v, normal()) or [x]
    return L
flat = lambda: (lambda a: Vector((math.cos(a), math.sin(a), R.uniform(-.35, .35))))(R.uniform(0, 6.283))
def splinter(b, axis, spots):
    """break a plank across at the spots, in long slivers"""
    L = [b]; side = [i for i in range(3) if i != axis]
    for s in spots:
        N = []
        for x in L:
            lo, hi = min(v.co[axis] for v in x.verts), max(v.co[axis] for v in x.verts)
            if not lo + .05 < s < hi - .05: N.append(x); continue
            w = [(min(v.co[i] for v in x.verts), max(v.co[i] for v in x.verts)) for i in side]; k = 0 if w[0][1] - w[0][0] > w[1][1] - w[1][0] else 1; st = [x]
            for j in range(R.choice((1, 1, 2))):
                y = max(st, key=lambda q: max(v.co[side[k]] for v in q.verts) - min(v.co[side[k]] for v in q.verts)); st.remove(y); no = Vector((0, 0, 0)); no[side[k]] = 1; no[axis] = R.uniform(-.10, .10); no[side[1 - k]] = R.uniform(-.3, .3); st += cut(y, mid(y) + Vector((R.uniform(-.012, .012),) * 3), no)
            for y in st:
                p = mid(y); p[axis] = s + R.uniform(-.09, .09); no = Vector((0, 0, 0)); no[axis] = 1; no[side[k]] = R.choice((-1, 1)) * R.uniform(1.2, 3.); no[side[1 - k]] = R.uniform(-1, 1); N += cut(y, p, no)
        L = N
    return L

items = []                                                           # (object, kind, mass density, start velocity)
for k, b, m in table_parts():
    c = mid(b); near = 1.
    if k == 'board': pc = splinter(b, 1, [R.uniform(-.45, -.05), R.uniform(.25, .6)][:R.choice((1, 2, 2))])
    elif k == 'rail': ax = 1 if abs(c.x) > .2 and abs(c.y) < .1 else 0; pc = splinter(b, ax, [R.uniform(-.3, .3) if ax else R.uniform(-.1, .1)])
    elif k == 'leg': pc = splinter(b, 2, [R.uniform(.20, .5)])
    elif k == 'plate': pc = shatter(b, R.randint(6, 11), flat)
    elif k == 'glass': pc = shatter(b, R.randint(9, 13), rnd)
    elif k == 'candle': pc = shatter(b, 1, lambda: Vector((.2, .1, 1)))
    elif k in ('flame', 'wine'):
        if k == 'wine': items.append((None, 'splash', c.copy()))
        b.free(); continue
    else: pc = [b]
    for x in pc:
        o = commit(x, k, m if len(m) > 1 or k in ('glass',) else m)
        if o: items.append((o, k, None))
for o in [o for o in sc.objects if o.name.startswith(('glass',))]:
    while len(o.data.materials) < 2: o.data.materials.append(MATS['glass'])

bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.time_scale = SLOW; W.substeps_per_frame = 12; W.solver_iterations = 24; W.point_cache.frame_start = 1; W.point_cache.frame_end = max(SHOTS)
def rb(o, kind, mass, fr, bo, shape='CONVEX_HULL'):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = fr; r.restitution = bo; r.use_margin = True; r.collision_margin = .0004; r.linear_damping = .02; r.angular_damping = .05; return r
fl = commit(box((12, 12, .4), (0, 0, -.2), 0), 'ground', ['floor']); fl.hide_render = True; rb(fl, 'PASSIVE', 1, .7, .15, 'BOX')
DEN = dict(board=650, rail=650, leg=650, block=650, plate=2300, glass=2400, silver=7800, stick=5000, candle=900, bowl=2600, fruit=900)
STEP = V * SLOW / 30; HOLD = 3                                       # three frames of falling give every piece its speed
for o, k, at in items:
    if o is None: continue
    bb = [max(c[i] for c in o.bound_box) - min(c[i] for c in o.bound_box) for i in range(3)]; vol = max(1e-7, bb[0] * bb[1] * bb[2] * .5)
    r = rb(o, 'ACTIVE', max(.004, vol * DEN[k]), .55, {'fruit': .35, 'plate': .22, 'glass': .25}.get(k, .12), 'CONVEX_HULL')
    late = 0 if k in ('board', 'rail', 'leg', 'block') else 1        # what stands on the table keeps falling a moment longer
    z = o.location.z; hop = R.uniform(.25, 1.) if late else 0; sp = Vector((o.location.x * 1.1 + R.gauss(0, .35), o.location.y * .5 + R.gauss(0, .35), 0)) * (SLOW / 30) * (1.1 if late else .35)
    up = (1.5 * hop + .5) * SLOW / 30 if late else -STEP * (.55 if k == 'board' else .3 if k == 'rail' else 0); base = o.location.copy(); r.kinematic = True; r.keyframe_insert('kinematic', frame=1)
    for q in range(HOLD + 1): o.location = base + (sp + Vector((0, 0, up))) * q; o.keyframe_insert('location', frame=1 + q)
    if late:
        e = Euler((0, 0, 0)); o.rotation_euler = e; o.keyframe_insert('rotation_euler', frame=1); g = .10 if k in ('plate', 'glass') else .05; o.rotation_euler = [R.gauss(0, g) for _ in range(3)]; o.keyframe_insert('rotation_euler', frame=1 + HOLD)
    for ac in ([o.animation_data.action] if o.animation_data else []):
        for la in ac.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if 'kinematic' not in fc.data_path else 'CONSTANT'
    r.kinematic = False; r.keyframe_insert('kinematic', frame=2 + HOLD)

mb = bpy.data.metaballs.new('splash'); mb.resolution = mb.render_resolution = .0028; mb.threshold = .22; mo = bpy.data.objects.new('splash', mb); sc.collection.objects.link(mo); mb.materials.append(MATS['wine']); drops = []
for o, k, at in items:
    if k != 'splash': continue
    d = Vector((at.x * 2.5 + R.gauss(0, .3), R.gauss(0, .5), R.uniform(1.6, 2.5)))
    arms = [d + Vector((R.gauss(0, .45), R.gauss(0, .45), R.gauss(0, .35))) for _ in range(4)]
    for i in range(120):
        s = (i // 4 / 30) ** .9; v = arms[i % 4] * (.35 + .8 * s) + Vector((R.gauss(0, .035), R.gauss(0, .035), R.gauss(0, .035))) * (.3 + 4 * s ** 3); e = mb.elements.new(); e.radius = R.uniform(.020, .030) * (1.35 - 1.05 * s ** .7); drops.append((e, at + Vector((R.gauss(0, .012), R.gauss(0, .012), R.uniform(-.015, .02))), v))
dust = []                                                            # fine wood crumbs and china dust
for i in range(900):
    w = R.random() < .6; o0 = Vector((R.uniform(-.5, .5), R.uniform(-1, 1), TOP if not w else R.choice((TOP, .3)))); dust.append((o0, Vector((o0.x * 2 + R.gauss(0, .7), R.gauss(0, .8), R.uniform(.2, 2.6))), rnd(), R.uniform(3, 30), w))
crumbs = []
for (o0, v, ax, sp, w) in dust:
    s = R.uniform(.0012, .0035); b = box((s, s * (R.uniform(4, 11) if w else 1.4), s * .7), (0, 0, 0), 0); o = commit(b, 'crumb', ['raw' if w else 'chinaraw']); crumbs.append(o)
camera(sc, (.55, -3.35, 1.35), (0, -.05, .62), 40, 3.2, (0, -.75, .6)); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4
t0 = time.time()
for f in range(1, max(SHOTS) + 1):
    sc.frame_set(f)
    if f in SHOTS:
        t = max(0, (f - 1)) / 30 * SLOW
        for e, p, v in drops: q = p + v * t; q.z = max(.004, q.z - 4.9 * t * t); e.co = q
        for o, (p, v, ax, sp, w) in zip(crumbs, dust): q = p + v * t; q.z = max(.002, q.z - 4.9 * t * t); o.location = q; o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (sp * t, *ax)
        mo.hide_render = True; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()))   # liquid skin: the drops, joined and smoothed
        for x in me.polygons: x.use_smooth = True
        lq = bpy.data.objects.new('liquid', me); sc.collection.objects.link(lq); me.materials.clear(); me.materials.append(MATS['wine']); md = lq.modifiers.new('s', 'SMOOTH'); md.factor = .8; md.iterations = 14
        sc.render.filepath = str(H / f'smash_{f:03d}.png'); t1 = time.time(); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(lq); print('T smash', f, round(time.time() - t1, 1), 'pieces', len(items), 'sim', round(t1 - t0, 1))
