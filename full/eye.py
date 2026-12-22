# render settings and a smooth step
import bpy, numpy as np
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cycles(sc, samples=48, pct=100):
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = sc.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True
    c.max_bounces = 6; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4; sc.render.use_persistent_data = False
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, pct, 30; r.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.014, .024, .032, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
