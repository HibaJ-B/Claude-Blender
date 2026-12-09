"""Villa interior build library (Blender 5.x, bpy module).

Units: metres. Z up. Rooms are built at the origin with the floor at z=0,
room spans x in [0, W], y in [0, D].
"""
import bpy, bmesh, math, random
from mathutils import Vector

# ---------------------------------------------------------------- scene ---

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


def setup_render(samples=128, res=(1920, 1080), pano=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 8
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 8
    cy.sample_clamp_indirect = 8.0
    cy.blur_glossy = 1.0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    sc.render.threads_mode = 'AUTO'


def world_sky(elev_deg=35, rot_deg=200, strength=0.35):
    w = bpy.data.worlds.new('Sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    sky.sun_disc = False
    sky.altitude = 50
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def world_night(color=(0.01, 0.012, 0.025), strength=1.0):
    w = bpy.data.worlds.new('Night')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    return w


def sun(elev_deg=35, rot_deg=200, energy=4.0, angle=0.6, color=(1.0, 0.93, 0.82)):
    ld = bpy.data.lights.new('Sun', 'SUN')
    ld.energy = energy
    ld.angle = math.radians(angle)
    ld.color = color
    ob = bpy.data.objects.new('Sun', ld)
    bpy.context.collection.objects.link(ob)
    e, a = math.radians(elev_deg), math.radians(rot_deg)
    to_sun = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    ob.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
    return ob


def area_light(name, loc, rot, size, energy, color=(1, 1, 1), portal=False, shape='RECTANGLE', size_y=None):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = shape
    ld.size = size
    if size_y is not None:
        ld.size_y = size_y
    ld.energy = energy
    ld.color = color
    if portal:
        ld.cycles.is_portal = True
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.collection.objects.link(ob)
    return ob


def point_light(name, loc, energy, radius=0.05, color=(1, 0.85, 0.65)):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy
    ld.shadow_soft_size = radius
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob


def spot(name, loc, energy, size_deg=60, blend=0.6, color=(1, 0.86, 0.68), radius=0.03, target_z=0.0):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = energy
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (0, 0, 0)  # points down -Z
    bpy.context.collection.objects.link(ob)
    return ob


def camera(name, loc, look_at, lens=24, pano=False, shift_y=0.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 200
    cd.shift_y = shift_y
    if pano:
        cd.type = 'PANO'
        cd.panorama_type = 'EQUIRECTANGULAR'
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    d = Vector(look_at) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if pano:
        # equirect camera: look along +Y horizon by default orientation
        ob.rotation_euler = (math.radians(90), 0, math.atan2(d.y, d.x) - math.radians(90))
    return ob

# ------------------------------------------------------------- materials ---

_MATS = {}


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    return m, nt, b


def _texcoord(nt, scale=1.0, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coord], mp.inputs['Vector'])
    return mp.outputs['Vector']


def mat_basic(name, color, rough=0.5, metal=0.0, coat=0.0, sheen=0.0, spec=0.5):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Specular IOR Level'].default_value = spec
    _MATS[name] = m
    return m


def mat_emission(name, color, strength):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Emission Strength'].default_value = strength
    _MATS[name] = m
    return m


def mat_marble(name, base=(0.93, 0.92, 0.9), vein=(0.35, 0.33, 0.32), scale=1.2,
               rough=0.12, vein_amt=0.55, gold=None, coord='Object'):
    """Calacatta-style marble: distorted wave veins over warm white."""
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    v = _texcoord(nt, scale, coord)
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 2.0
    noise.inputs['Detail'].default_value = 12
    noise.inputs['Distortion'].default_value = 1.4
    nt.links.new(v, noise.inputs['Vector'])
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'DIAGONAL'
    wave.inputs['Scale'].default_value = 1.3
    wave.inputs['Distortion'].default_value = 9.0
    wave.inputs['Detail'].default_value = 10
    wave.inputs['Detail Scale'].default_value = 1.6
    nt.links.new(v, wave.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'FLOAT'
    mix.inputs['Factor'].default_value = 0.35
    nt.links.new(wave.outputs['Fac'], mix.inputs['A'])
    nt.links.new(noise.outputs['Fac'], mix.inputs['B'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*vein, 1)
    cr.elements[1].position = 1.0 - vein_amt * 0.9
    cr.elements[1].color = (*base, 1)
    e = cr.elements.new(0.06)
    e.color = (*(gold if gold else vein), 1)
    e2 = cr.elements.new(0.16)
    e2.color = (*[c * 0.97 for c in base], 1)
    nt.links.new(mix.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.3
    b.inputs['Coat Roughness'].default_value = 0.05
    b.inputs['Subsurface Weight'].default_value = 0.05
    _MATS[name] = m
    return m


def mat_travertine(name, color=(0.80, 0.72, 0.60), scale=1.5, rough=0.55):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    v = _texcoord(nt, scale)
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 2.5
    wave.inputs['Detail'].default_value = 6
    nt.links.new(v, wave.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 40
    noise.inputs['Detail'].default_value = 8
    nt.links.new(v, noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[c * 0.88 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.06) for c in color], 1)
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    _MATS[name] = m
    return m


def mat_wood(name, color=(0.22, 0.12, 0.07), scale=2.0, rough=0.35, coat=0.4, axis='X'):
    """Walnut / oak style grain via stretched noise + wave rings."""
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    s = {'X': (scale * 0.15, scale * 3, scale * 3), 'Y': (scale * 3, scale * 0.15, scale * 3),
         'Z': (scale * 3, scale * 3, scale * 0.15)}[axis]
    mp.inputs['Scale'].default_value = s
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 3
    noise.inputs['Detail'].default_value = 10
    noise.inputs['Distortion'].default_value = 2
    nt.links.new(mp.outputs[0], noise.inputs['Vector'])
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = 2.5
    wave.inputs['Distortion'].default_value = 6
    wave.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs[0], wave.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'FLOAT'
    mix.inputs['Factor'].default_value = 0.5
    nt.links.new(noise.outputs['Fac'], mix.inputs['A'])
    nt.links.new(wave.outputs['Fac'], mix.inputs['B'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[c * 0.55 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.5) for c in color], 1)
    nt.links.new(mix.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.05
    nt.links.new(mix.outputs['Result'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.15
    _MATS[name] = m
    return m


def mat_fabric(name, color, rough=0.85, sheen=0.6, bump_scale=180, bump=0.25, boucle=False):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    v = _texcoord(nt, 1.0)
    if boucle:
        tex = nt.nodes.new('ShaderNodeTexVoronoi')
        tex.inputs['Scale'].default_value = 160
        out = tex.outputs['Distance']
    else:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 4
        out = tex.outputs['Fac']
    nt.links.new(v, tex.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump * (2.2 if boucle else 1)
    nt.links.new(out, bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.4
    b.inputs['Specular IOR Level'].default_value = 0.25
    _MATS[name] = m
    return m


def mat_leather(name, color, rough=0.42):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    v = _texcoord(nt, 1.0)
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 90
    nt.links.new(v, vor.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.12
    nt.links.new(vor.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.15
    _MATS[name] = m
    return m


def mat_glass(name='Glass', color=(0.95, 0.97, 0.97), rough=0.0):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['IOR'].default_value = 1.45
    _MATS[name] = m
    return m


def mat_water(name='Water'):
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    v = _texcoord(nt, 1.0)
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3
    n.inputs['Detail'].default_value = 6
    nt.links.new(v, n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.15
    nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Base Color'].default_value = (0.05, 0.42, 0.5, 1)
    b.inputs['Roughness'].default_value = 0.03
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.0
    b.inputs['Subsurface Weight'].default_value = 0.3
    _MATS[name] = m
    return m


def mat_art(name, palette, scale=2.0, kind='flow', gold_leaf=False):
    """Procedural abstract canvas standing in for a VIP Home Gallery wall-art piece."""
    if name in _MATS:
        return _MATS[name]
    m, nt, b = _new_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    if kind == 'flow':
        t = nt.nodes.new('ShaderNodeTexWave')
        t.inputs['Scale'].default_value = 1.2
        t.inputs['Distortion'].default_value = 7
        t.inputs['Detail'].default_value = 6
        fac = t.outputs['Fac']
    elif kind == 'cells':
        t = nt.nodes.new('ShaderNodeTexVoronoi')
        t.inputs['Scale'].default_value = 4
        fac = t.outputs['Distance']
    else:
        t = nt.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = 2.5
        t.inputs['Detail'].default_value = 8
        t.inputs['Distortion'].default_value = 1.5
        fac = t.outputs['Fac']
    nt.links.new(mp.outputs[0], t.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].color = (*palette[0], 1)
    cr.elements[1].color = (*palette[-1], 1)
    for i, c in enumerate(palette[1:-1]):
        e = cr.elements.new((i + 1) / (len(palette) - 1))
        e.color = (*c, 1)
    nt.links.new(fac, ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    if gold_leaf:
        # metallic where the ramp is brightest
        sep = nt.nodes.new('ShaderNodeMath')
        sep.operation = 'GREATER_THAN'
        sep.inputs[1].default_value = 0.72
        nt.links.new(fac, sep.inputs[0])
        nt.links.new(sep.outputs[0], b.inputs['Metallic'])
    _MATS[name] = m
    return m


def mat_tiled_marble(name, base, vein, gold, tile=1.2, scale=0.8, rough=0.1):
    m = mat_marble(name, base=base, vein=vein, gold=gold, scale=scale, rough=rough, vein_amt=0.6)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.inputs['Scale'].default_value = 1.0 / tile
    br.inputs['Mortar Size'].default_value = 0.0025
    br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Brick Width'].default_value = 1.0
    br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = (1, 1, 1, 1)
    br.inputs['Mortar'].default_value = (0.55, 0.5, 0.44, 1)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(src, mul.inputs['A'])
    nt.links.new(br.outputs['Color'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    return m


def palette():
    """House material palette."""
    return dict(
        floor=mat_tiled_marble('Calacatta Oro Floor', base=(0.80, 0.76, 0.70), vein=(0.30, 0.26, 0.22), gold=(0.58, 0.45, 0.28), tile=1.2, scale=0.9),
        stone=mat_marble('Calacatta Slab', base=(0.86, 0.83, 0.78), vein=(0.32, 0.28, 0.24), gold=(0.6, 0.48, 0.3), scale=1.6, rough=0.08, vein_amt=0.6),
        floor_dark=mat_marble('Nero Marquina', base=(0.03, 0.03, 0.03), vein=(0.8, 0.8, 0.78), scale=0.5, rough=0.08, vein_amt=0.25),
        trav=mat_travertine('Travertine Wall'),
        plaster=mat_travertine('Greige Limewash', color=(0.60, 0.53, 0.45), scale=0.6, rough=0.85),
        ceiling=mat_basic('Ceiling White', (0.9, 0.89, 0.86), rough=0.9, spec=0.2),
        walnut=mat_wood('Walnut', (0.20, 0.11, 0.06)),
        oak=mat_wood('Smoked Oak', (0.33, 0.22, 0.13), rough=0.45),
        gold=mat_basic('Champagne Gold', (0.86, 0.68, 0.42), rough=0.22, metal=1.0),
        brass=mat_basic('Brushed Brass', (0.80, 0.60, 0.33), rough=0.35, metal=1.0),
        steel=mat_basic('Polished Steel', (0.9, 0.9, 0.9), rough=0.05, metal=1.0),
        black=mat_basic('Black Lacquer', (0.015, 0.015, 0.015), rough=0.2, coat=0.6),
        bronze_glass=mat_glass('Bronze Glass', (0.55, 0.4, 0.28), 0.02),
        glass=mat_glass(),
        boucle=mat_fabric('Ivory Boucle', (0.84, 0.80, 0.72), boucle=True),
        linen=mat_fabric('Sand Linen', (0.70, 0.62, 0.52)),
        velvet_em=mat_fabric('Emerald Velvet', (0.03, 0.18, 0.12), rough=0.6, sheen=1.0),
        velvet_blue=mat_fabric('Midnight Velvet', (0.03, 0.05, 0.14), rough=0.6, sheen=1.0),
        velvet_taupe=mat_fabric('Taupe Velvet', (0.36, 0.29, 0.24), rough=0.6, sheen=1.0),
        cognac=mat_leather('Cognac Leather', (0.38, 0.15, 0.05)),
        brown_leather=mat_leather('Espresso Leather', (0.12, 0.06, 0.035)),
        cream_leather=mat_leather('Cream Leather', (0.80, 0.74, 0.64)),
        emerald_marble=mat_marble('Emerald Marble', base=(0.04, 0.22, 0.14), vein=(0.75, 0.8, 0.72), scale=1.5, vein_amt=0.25),
        onyx=mat_marble('Honey Onyx', base=(0.85, 0.55, 0.22), vein=(0.98, 0.85, 0.6), scale=1.2, vein_amt=0.4, rough=0.06),
        breccia=mat_marble('Breccia Noir', base=(0.06, 0.05, 0.05), vein=(0.7, 0.62, 0.5), scale=2.2, vein_amt=0.3),
        rug=mat_fabric('Wool Rug', (0.62, 0.56, 0.48), rough=1.0, sheen=0.8, bump_scale=300, bump=0.4),
        rug_dark=mat_fabric('Charcoal Rug', (0.12, 0.11, 0.10), rough=1.0, sheen=0.8, bump_scale=300, bump=0.4),
        led=mat_emission('LED Warm', (1.0, 0.78, 0.52), 18.0),
        led_soft=mat_emission('LED Soft', (1.0, 0.80, 0.58), 6.0),
        frame=mat_basic('Bronze Frame', (0.12, 0.09, 0.06), rough=0.35, metal=1.0),
        sand=mat_basic('Sand', (0.72, 0.6, 0.45), rough=0.95),
        grass=mat_fabric('Lawn', (0.05, 0.11, 0.025), rough=0.95, sheen=0.2, bump_scale=400, bump=0.5),
        palm=mat_basic('Palm Leaf', (0.05, 0.12, 0.03), rough=0.55),
        hedge=mat_fabric('Hedge', (0.025, 0.07, 0.02), rough=0.9, sheen=0.3, bump_scale=60, bump=1.0),
        trunk=mat_basic('Palm Trunk', (0.3, 0.22, 0.14), rough=0.9),
        water=mat_water(),
        mirror=mat_basic('Mirror', (0.95, 0.95, 0.95), rough=0.0, metal=1.0),
        porcelain=mat_basic('Porcelain', (0.95, 0.95, 0.93), rough=0.1, coat=0.5),
        screen=mat_basic('Screen', (0.01, 0.01, 0.012), rough=0.15),
        plant=mat_basic('Olive Leaf', (0.13, 0.17, 0.08), rough=0.5),
        pot=mat_basic('Terracotta Pot', (0.5, 0.36, 0.26), rough=0.8),
        acoustic=mat_fabric('Acoustic Felt', (0.08, 0.06, 0.05), rough=1.0, sheen=0.5),
    )

# ----------------------------------------------------------- primitives ---

def _link(ob, col=None):
    (col or bpy.context.collection).objects.link(ob)
    return ob


def _mesh_from_bm(name, bm, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    return _link(ob)


def bevel(ob, width=0.01, segs=3, angle=None):
    md = ob.modifiers.new('Bevel', 'BEVEL')
    md.width = width
    md.segments = segs
    md.limit_method = 'ANGLE'
    md.angle_limit = math.radians(angle or 30)
    md.harden_normals = False
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def subsurf(ob, lv=2):
    md = ob.modifiers.new('Sub', 'SUBSURF')
    md.levels = lv
    md.render_levels = lv
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def box(name, size, loc, mat=None, bev=0.0, segs=3, rot_z=0.0):
    """size=(sx,sy,sz); loc = centre of bottom face."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z = (v.co.z + 0.5) * size[2]
    ob = _mesh_from_bm(name, bm, mat)
    ob.location = loc
    ob.rotation_euler.z = rot_z
    if bev > 0:
        bevel(ob, bev, segs)
    return ob


def cyl(name, r, h, loc, mat=None, verts=48, bev=0.0, r_top=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=r, radius2=r if r_top is None else r_top, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    ob = _mesh_from_bm(name, bm, mat, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    if bev > 0:
        bevel(ob, bev, 3)
    return ob


def sphere(name, r, loc, mat=None, segs=48, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=r)
    ob = _mesh_from_bm(name, bm, mat, smooth=True)
    ob.location = loc
    ob.scale = scale
    return ob


def torus(name, R, r, loc, mat=None, rot=(0, 0, 0), maj=96, mn=16):
    bm = bmesh.new()
    for i in range(maj):
        a = 2 * math.pi * i / maj
        for j in range(mn):
            b = 2 * math.pi * j / mn
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    for i in range(maj):
        for j in range(mn):
            a = i * mn + j
            b = ((i + 1) % maj) * mn + j
            c = ((i + 1) % maj) * mn + (j + 1) % mn
            d = i * mn + (j + 1) % mn
            bm.faces.new([bm.verts[a], bm.verts[b], bm.verts[c], bm.verts[d]])
    ob = _mesh_from_bm(name, bm, mat, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def plane(name, sx, sy, loc, mat=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / sx + 0.5, l.vert.co.y / sy + 0.5)
    ob = _mesh_from_bm(name, bm, mat)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def sector(name, r_in, r_out, a0, a1, z0, z1, mat=None, segs=32, center=(0, 0, 0)):
    """Annular sector prism (angles in degrees) — basis for curved sofas."""
    bm = bmesh.new()
    ring = []
    for i in range(segs + 1):
        a = math.radians(a0 + (a1 - a0) * i / segs)
        ca, sa = math.cos(a), math.sin(a)
        ring.append([bm.verts.new((r * ca, r * sa, z)) for r, z in
                     ((r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1))])
    for i in range(segs):
        A, B = ring[i], ring[i + 1]
        for k in range(4):
            bm.faces.new([A[k], B[k], B[(k + 1) % 4], A[(k + 1) % 4]])
    bm.faces.new(list(reversed(ring[0])))
    bm.faces.new(ring[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _mesh_from_bm(name, bm, mat, smooth=True)
    ob.location = center
    return ob


def lathe(name, profile, loc, mat=None, segs=64):
    """Revolve [(r,z),...] around Z."""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for k in range(len(profile) - 1):
            bm.faces.new([A[k], B[k], B[k + 1], A[k + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _mesh_from_bm(name, bm, mat, smooth=True)
    ob.location = loc
    return ob


def group(name, objs, loc=(0, 0, 0), rot_z=0.0):
    """Parent objs to an empty so furniture can be placed as a unit."""
    e = bpy.data.objects.new(name, None)
    _link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler.z = math.radians(rot_z)
    return e

# ------------------------------------------------------------ room shell ---

def room(W, D, H, P, walls=None, floor_mat=None, windows=(), cove=True, wall_mat=None,
         ceiling_mat=None, skirting=True, open_sides=()):
    """Build a room shell.

    windows: list of dicts {wall: 'N'|'S'|'E'|'W', c: centre offset along wall,
             w: width, sill: z, head: z, mullions: n}
    Walls: S at y=0 (x axis), N at y=D, W at x=0, E at x=W.
    open_sides: walls to omit (open plan / camera side).
    """
    T = 0.25
    fm = floor_mat or P['floor']
    wm = wall_mat or P['plaster']
    cm = ceiling_mat or P['ceiling']
    objs = []
    objs.append(box('Floor', (W + 2 * T, D + 2 * T, 0.05), (W / 2, D / 2, -0.05), fm))
    objs.append(box('Ceiling', (W + 2 * T, D + 2 * T, 0.1), (W / 2, D / 2, H), cm))
    lens = {'S': W, 'N': W, 'W': D, 'E': D}

    def wall_piece(side, a, b, z0, z1, mat):
        if b - a < 0.005 or z1 - z0 < 0.005:
            return
        L = b - a
        c = (a + b) / 2
        if side == 'S':
            o = box(f'Wall{side}', (L, T, z1 - z0), (c, -T / 2, z0), mat)
        elif side == 'N':
            o = box(f'Wall{side}', (L, T, z1 - z0), (c, D + T / 2, z0), mat)
        elif side == 'W':
            o = box(f'Wall{side}', (T, L, z1 - z0), (-T / 2, c, z0), mat)
        else:
            o = box(f'Wall{side}', (T, L, z1 - z0), (W + T / 2, c, z0), mat)
        objs.append(o)

    for side in 'SNWE':
        if side in open_sides:
            continue
        L = lens[side]
        mat = (walls or {}).get(side, wm)
        ws = sorted([w for w in windows if w['wall'] == side], key=lambda w: w['c'])
        cur = -T
        for w in ws:
            a, b = w['c'] - w['w'] / 2, w['c'] + w['w'] / 2
            wall_piece(side, cur, a, 0, H, mat)
            wall_piece(side, a, b, 0, w.get('sill', 0.0), mat)
            wall_piece(side, a, b, w.get('head', H), H, mat)
            _window_frame(side, a, b, w.get('sill', 0.0), w.get('head', H), W, D, T, P, w.get('mullions', 0), objs)
            cur = b
        wall_piece(side, cur, L + T, 0, H, mat)
        if skirting and side not in open_sides:
            pass
    if cove:
        _cove(W, D, H, P, objs)
    return objs


def _window_frame(side, a, b, z0, z1, W, D, T, P, mullions, objs):
    f = 0.05
    fr = P['frame']

    def place(u, sz, z, sx_len, sz_h):
        # u along wall, returns box placed in wall plane
        if side in 'SN':
            y = -T / 2 if side == 'S' else D + T / 2
            return box('Frame', (sx_len, 0.08, sz_h), (u, y, z), fr)
        x = -T / 2 if side == 'W' else W + T / 2
        return box('Frame', (0.08, sx_len, sz_h), (x, u, z), fr)

    objs.append(place((a + b) / 2, 0, z0, b - a, f))
    objs.append(place((a + b) / 2, 0, z1 - f, b - a, f))
    objs.append(place(a + f / 2, 0, z0, f, z1 - z0))
    objs.append(place(b - f / 2, 0, z0, f, z1 - z0))
    for i in range(1, mullions + 1):
        u = a + (b - a) * i / (mullions + 1)
        objs.append(place(u, 0, z0, 0.04, z1 - z0))
    # sheer-free, glass omitted for clean exterior read; light portal added
    if side in 'SN':
        y = 0.02 if side == 'S' else D - 0.02
        rot = (math.radians(-90), 0, 0) if side == 'S' else (math.radians(90), 0, 0)
        area_light('Portal', ((a + b) / 2, y, (z0 + z1) / 2), rot, b - a, 0, portal=True, size_y=z1 - z0)
    else:
        x = 0.02 if side == 'W' else W - 0.02
        rot = (0, math.radians(90), 0) if side == 'W' else (0, math.radians(-90), 0)
        area_light('Portal', (x, (a + b) / 2, (z0 + z1) / 2), (rot[0], rot[1], math.radians(90)), b - a, 0,
                   portal=True, size_y=z1 - z0)


def _cove(W, D, H, P, objs, drop=0.22, inset=0.45):
    """Perimeter drop-ceiling band with concealed warm LED strip."""
    cm = P['ceiling']
    t = inset
    z = H - drop
    objs.append(box('Cove', (W, t, drop), (W / 2, t / 2, z), cm))
    objs.append(box('Cove', (W, t, drop), (W / 2, D - t / 2, z), cm))
    objs.append(box('Cove', (t, D - 2 * t, drop), (t / 2, D / 2, z), cm))
    objs.append(box('Cove', (t, D - 2 * t, drop), (W - t / 2, D / 2, z), cm))
    # LED strip facing up inside the recess, at the inner lip
    s = 0.02
    led = P['led_soft']
    for o in (
        box('LED', (W - 2 * t, s, s), (W / 2, t + 0.04, z + 0.01), led),
        box('LED', (W - 2 * t, s, s), (W / 2, D - t - 0.04, z + 0.01), led),
        box('LED', (s, D - 2 * t, s), (t + 0.04, D / 2, z + 0.01), led),
        box('LED', (s, D - 2 * t, s), (W - t - 0.04, D / 2, z + 0.01), led),
    ):
        objs.append(o)


def downlights(points, H, energy=30, P=None):
    for i, (x, y) in enumerate(points):
        spot(f'Down{i}', (x, y, H - 0.02), energy, size_deg=55, blend=0.8)
        if P:
            cyl('DownTrim', 0.05, 0.005, (x, y, H - 0.006), P['led'], verts=24)


def exterior(W, D, P, pool=None, palms=(), ground='grass', margin=30):
    """Ground plane + optional pool + palms outside the room."""
    g = P['grass'] if ground == 'grass' else P['sand']
    plane('Ground', margin * 2 + W, margin * 2 + D, (W / 2, D / 2, -0.12), g)
    box('Terrace', (W + 12, D + 12, 0.06), (W / 2, D / 2, -0.12), P['trav'])
    if pool:
        x0, y0, x1, y1 = pool
        box('PoolEdge', (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.08), ((x0 + x1) / 2, (y0 + y1) / 2, -0.12), P['trav'])
        box('Pool', (x1 - x0, y1 - y0, 0.02), ((x0 + x1) / 2, (y0 + y1) / 2, -0.06), P['water'])
    for (x, y, h) in palms:
        palm_tree(x, y, h, P)
    m = 22
    hedge = P['hedge']
    for (cx, cy, sx, sy) in ((W / 2, D + m, W + 2 * m, 0.8), (W / 2, -m, W + 2 * m, 0.8),
                             (-m, D / 2, 0.8, D + 2 * m), (W + m, D / 2, 0.8, D + 2 * m)):
        box('Hedge', (sx if sx > 1 else 1.6, sy if sy > 1 else 1.6, 3.2), (cx, cy, -0.12), hedge, bev=0.4)
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.2
        palm_tree(W / 2 + math.cos(a) * (m - 2), D / 2 + math.sin(a) * (m - 2), 6.5 + (i % 3), P)


def palm_tree(x, y, h, P):
    rnd = random.Random(int(x * 100 + y * 7))
    cyl('Trunk', 0.18, h, (x, y, -0.1), P['trunk'], verts=12, r_top=0.12)
    for i in range(11):
        a = 2 * math.pi * i / 11 + rnd.random() * 0.3
        L = 2.2 + rnd.random() * 0.6
        tilt = math.radians(20 + rnd.random() * 18)
        bm = bmesh.new()
        for k in range(9):
            t = k / 8
            wdt = 0.28 * math.sin(math.pi * min(1, t * 1.2 + 0.05))
            bm.verts.new((t * L, -wdt, -0.35 * L * t * t))
            bm.verts.new((t * L, wdt, -0.35 * L * t * t))
        bm.verts.ensure_lookup_table()
        for k in range(8):
            v = bm.verts
            bm.faces.new([v[2 * k], v[2 * k + 2], v[2 * k + 3], v[2 * k + 1]])
        o = _mesh_from_bm('Frond', bm, P['palm'], smooth=True)
        o.location = (x, y, h - 0.1)
        o.rotation_euler = (0, tilt, a)


def apply_rotation_about(ob, pivot, rot_z_deg):
    a = math.radians(rot_z_deg)
    v = Vector(ob.location) - Vector(pivot)
    v.rotate(__import__('mathutils').Euler((0, 0, a)))
    ob.location = Vector(pivot) + v
    ob.rotation_euler.z += a
