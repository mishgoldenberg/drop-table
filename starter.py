# A table falls and breaks. The smallest version of the reel: one file, no downloads.
#   blender -b --python starter.py            3 test pictures (about a minute)
#   blender -b --python starter.py -- all     every frame, then see README for the video
import bpy, bmesh, math, random, sys
from mathutils import Vector

# ---- things to change -------------------------------------------------------
HEIGHT = 0.9          # how high the table hangs before it falls (metres)
PIECES = 5            # cuts per board: more = smaller pieces
WOOD   = (0.30, 0.13, 0.05)
PLATE  = (0.85, 0.82, 0.75)
SLOWMO = 4            # 1 = real speed, 4 = four times slower
SEED   = 7            # another number = another way to break
FRAMES = 150
# -----------------------------------------------------------------------------
R = random.Random(SEED); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

def material(name, color, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    return m
def grain(m, color):
    """wood lines: noise, stretched along the board"""
    n = m.node_tree; b = n.nodes['Principled BSDF']; co = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (22, 1.6, 22)
    no = n.nodes.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value = 8; ra = n.nodes.new('ShaderNodeValToRGB')
    ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .35, .7
    ra.color_ramp.elements[0].color = (*[c * .35 for c in color], 1); ra.color_ramp.elements[1].color = (*color, 1)
    n.links.new(co.outputs['Object'], mp.inputs[0]); n.links.new(mp.outputs[0], no.inputs[0]); n.links.new(no.outputs[0], ra.inputs[0]); n.links.new(ra.outputs[0], b.inputs['Base Color'])
wood = material('wood', WOOD, .45); grain(wood, WOOD); china = material('china', PLATE, .12); floor_m = material('floor', (.09, .05, .03), .4); wall_m = material('wall', (.16, .17, .13), .9)

def box(size, at):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: v.co = Vector((v.co.x * size[0] + at[0], v.co.y * size[1] + at[1], v.co.z * size[2] + at[2]))
    return b
def plate(at, r=.12):
    ring = [(0, 0), (r * .62, 0), (r, .018), (r, .024), (r * .60, .007), (0, .007)]; b = bmesh.new(); n = 40; rows = []
    for x, z in ring: rows.append([b.verts.new((at[0] + x * math.cos(6.2832 * i / n), at[1] + x * math.sin(6.2832 * i / n), at[2] + z)) for i in range(n)] if x else [b.verts.new((at[0], at[1], at[2] + z))])
    for p, q in zip(rows, rows[1:]):
        for i in range(n):
            f = [p[i % len(p)], p[(i + 1) % len(p)], q[(i + 1) % len(q)], q[i % len(q)]]; f = list(dict.fromkeys(f)); b.faces.new(f)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); return b
def cut(b, point, normal):
    """cut a closed shape in two and close both halves"""
    out = []
    for sign in (1, -1):
        c = b.copy(); g = c.verts[:] + c.edges[:] + c.faces[:]; e = bmesh.ops.bisect_plane(c, geom=g, plane_co=point, plane_no=normal * sign, clear_inner=True)
        edges = [x for x in e['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if edges: bmesh.ops.holes_fill(c, edges=edges)
        if len(c.verts) > 3: out.append(c)
    return out
def pieces(b, cuts, flat):
    parts = [b]
    for _ in range(cuts):
        parts.sort(key=lambda p: -sum(f.calc_area() for f in p.faces)); p = parts.pop(0); vs = [v.co for v in p.verts]; c = sum(vs, Vector()) / len(vs); a = R.uniform(0, 6.2832)
        n = Vector((math.cos(a), math.sin(a), 0)) if flat else Vector((R.gauss(0, .35), 1, R.gauss(0, .25))); at = c + Vector([R.uniform(-.25, .25) * (max(v[i] for v in vs) - min(v[i] for v in vs)) for i in range(3)]); parts += cut(p, at, n.normalized())
    return parts

# ---- physics: every piece is its own body, and the pieces fall together ------
bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.collection = bpy.data.collections.new('bodies'); w.substeps_per_frame = 12; w.time_scale = 1 / SLOWMO * 1.25; w.point_cache.frame_end = FRAMES
def body(b, mat, kind='ACTIVE', mass=.3):
    c = sum((v.co for v in b.verts), Vector()) / len(b.verts); bmesh.ops.translate(b, verts=b.verts, vec=-c); me = bpy.data.meshes.new('p'); b.to_mesh(me); b.free(); me.materials.append(mat); o = bpy.data.objects.new('p', me); o.location = c; sc.collection.objects.link(o); w.collection.objects.link(o)
    r = o.rigid_body; r.type = kind; r.mass = mass; r.collision_shape = 'CONVEX_HULL' if kind == 'ACTIVE' else 'BOX'; r.friction = .6; r.restitution = .12; r.use_margin = True; r.collision_margin = .0005; return o
Z = HEIGHT + .72; table = []
for i in range(5): table += [(p, wood, .5) for p in pieces(box((.196, 1.9, .04), (-.4 + i * .2, 0, Z)), PIECES, False)]
for x in (-.42, .42):
    for y in (-.85, .85): table += [(p, wood, .6) for p in cut(box((.07, .07, .68), (x, y, Z - .362)), (x, y, Z - .36 + R.uniform(-.12, .12)), Vector((R.gauss(0, .3), R.gauss(0, .3), 1)).normalized())]
for x in (-.28, .28):
    for y in (-.66, -.22, .22, .66): table += [(p, china, .06) for p in pieces(plate((x, y, Z + .0215)), 6, True)]
for b, m, k in table: o = body(b, m, mass=k)
body(box((12, 12, .4), (0, 0, -.2)), floor_m, 'PASSIVE'); body(box((12, .4, 6), (0, 2.6, 3)), wall_m, 'PASSIVE')

# ---- light, camera, render ---------------------------------------------------
def area(at, to, power, color, size):
    d = bpy.data.lights.new('l', 'AREA'); d.energy, d.color, d.size = power, color, size; o = bpy.data.objects.new('l', d); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-2.6, -1.4, 3.4), (0, 0, .5), 260, (1, .78, .55), 1.2); area((2.8, 1.6, 2.8), (0, .2, .5), 120, (.5, .72, 1), 1.8)
d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', d); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (.55, -5.4, 1.75); cam.rotation_euler = (Vector((0, 0, .85)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); d.sensor_fit = 'VERTICAL'; d.lens = 38
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.02, .025, .03, 1)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 50, 30; r.use_motion_blur = True; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.frame_end = FRAMES
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):                          # use the graphics card if there is one
    try: prefs.compute_device_type = kind; prefs.get_devices()
    except TypeError: continue
    if any(x.type == kind for x in prefs.devices):
        for x in prefs.devices: x.use = x.type == kind
        sc.cycles.device = 'GPU'; break
every = 'all' in sys.argv; want = range(1, FRAMES + 1) if every else (1, 60, 90)
import os; os.makedirs('frames', exist_ok=True)
for f in range(1, FRAMES + 1):
    sc.frame_set(f)                                                                # the physics has to run through every frame
    if f in want: r.filepath = os.path.abspath(f'frames/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('T', f, flush=True)
