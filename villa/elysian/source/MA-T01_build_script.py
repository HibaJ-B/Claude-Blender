"""MA-T01 Elysian Mansions — rebuild in Blender from the plan data traced off the four PDF floor plans.
Plan coords: x metres east of grid 01, z metres south of grid A.  Blender: X = x, Y = -z, Z = up."""
import bpy, bmesh, json, math, sys, os
from mathutils import Vector

D = json.load(open(os.environ.get('PLAN_JSON', 'plan.json')))
RM, DOORS, HOLES, POOLP, PLOT, POOLR, SPA = D['RM'], D['DOORS'], D['HOLES'], D['POOLP'], D['PLOT'], D['POOLR'], D['SPA']
BY = [-3.68, 0.0, 4.12, 8.27]            # floor levels (ground FFL +0.58 = 0)
T = 0.32                                 # slab thickness
WH = [3.36, 3.80, 3.83, 3.0]             # wall heights per level
FLN = ['B Basement', 'G Ground floor', '1 First floor', 'R Upper roof']
FLIGHTS = [dict(a=0, b=1, r=[5.75, 7.2, 24.4, 29.4], ax='z', lo=29.4, hi=24.4),
           dict(a=1, b=2, r=[4.3, 5.7, 24.4, 29.4], ax='z', lo=29.4, hi=24.4),
           dict(a=2, b=3, r=[3.6, 7.2, 14.5, 16.0], ax='x', lo=7.2, hi=3.6)]

# ---------- reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c
ROOT = coll('MA-T01 Elysian Mansions')
LV = [coll(n, ROOT) for n in FLN]
SUB = {}
for i, c in enumerate(LV):
    for s in ('Walls', 'Windows', 'Doors', 'Floors', 'Ceilings & roofs', 'Stairs & rails'):
        SUB[(i, s)] = coll(f'{FLN[i][0]} · {s}', c)
SITE = coll('Site · plot, pool, landscape', ROOT)
CAMS = coll('Cameras & lights', ROOT)

# ---------- materials ----------
def mat(name, col, rough=.5, metal=0., trans=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = 1.45
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    m.diffuse_color = (*col, alpha)
    return m
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
M = {
 'wall': mat('Plaster wall', srgb('efe7da'), .9), 'facade': mat('Travertine facade', srgb('e9dcc4'), .75),
 'marble': mat('Travertine floor', srgb('efe4d1'), .25), 'oak': mat('Oak floor', srgb('9a7050'), .45),
 'stone': mat('Limestone floor', srgb('e1d6c3'), .55), 'deck': mat('Teak deck', srgb('8f6440'), .7),
 'paver': mat('Paver', srgb('ddd0bb'), .8), 'pebble': mat('Pebble', srgb('c9c0b0'), 1), 'roof': mat('Roof gravel', srgb('b8b1a5'), 1),
 'rug': mat('Carpet', srgb('8e7c66'), 1), 'slab': mat('Slab edge', srgb('3a2e24'), .8), 'ceiling': mat('Ceiling', srgb('f7f3ec'), .95),
 'glass': mat('Glazing', (.85, .92, .93), .02, 0, 1., .25), 'frame': mat('Bronze frame', srgb('6b4a2c'), .35, .9),
 'door': mat('Walnut door', srgb('5d3d27'), .4), 'tread': mat('Stair tread', srgb('efe4d1'), .3),
 'water': mat('Pool water', srgb('2a86ab'), .05, 0, .6), 'tile': mat('Pool tile', srgb('4f9fbe'), .4),
 'lawn': mat('Lawn', srgb('7f9461'), 1), 'sand': mat('Sand', srgb('e7dcc8'), 1), 'fence': mat('White fence', srgb('fbfaf7'), .6),
}

# ---------- geometry helpers ----------
def P(x, z, y=0.): return Vector((x, -z, y))
def box(name, c, x0, x1, z0, z1, y0, y1, m):
    """axis-aligned box in plan coords (x east, z south, y up)"""
    if x1 - x0 < 1e-3 or z1 - z0 < 1e-3 or y1 - y0 < 1e-3: return None
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + .5) * (x1 - x0)
        v.co.y = -(z0 + (v.co.y + .5) * (z1 - z0))
        v.co.z = y0 + (v.co.z + .5) * (y1 - y0)
    bm.to_mesh(me); bm.free()
    me.materials.append(M[m] if isinstance(m, str) else m)
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o
def inR(x, z, r, e=0): return r[0] - e <= x <= r[1] + e and r[2] - e <= z <= r[3] + e
def rect_minus(r, h):
    if h[0] >= r[1] or h[1] <= r[0] or h[2] >= r[3] or h[3] <= r[2]: return [r]
    o = []
    if h[2] > r[2]: o.append([r[0], r[1], r[2], h[2]])
    if h[3] < r[3]: o.append([r[0], r[1], h[3], r[3]])
    z0, z1 = max(r[2], h[2]), min(r[3], h[3])
    if h[0] > r[0]: o.append([r[0], h[0], z0, z1])
    if h[1] < r[1]: o.append([h[1], r[1], z0, z1])
    return o
def rects_minus(rs, hs):
    for h in hs: rs = [p for r in rs for p in rect_minus(r, h)]
    return rs

ROOMS = [dict(id=r[0], n=r[1], L=r[2], r=r[3], t=r[4], f=r[5], g='g' in r[7], c='c' in r[7], d='d' in r[7]) for r in RM]
def room_at(L, x, z):
    for r in ROOMS:
        if r['L'] == L and r['t'] != 'site' and inR(x, z, r['r']): return r
    return None

# ---------- walls, windows, doors (same rules as the plan data) ----------
NW = {'walls': 0, 'windows': 0, 'doors': 0, 'glass': 0}
def wall_run(L, horiz, f, a0, a1, ops, h, t, facade, label):
    cw = SUB[(L, 'Walls')]; y0 = BY[L]
    m = 'facade' if facade else 'wall'
    def piece(s, e, b, top):
        if e - s < .002 or top - b < .002: return
        if horiz: box(f'{label} wall', cw, s, e, f - t / 2, f + t / 2, y0 + b, y0 + top, m)
        else: box(f'{label} wall', cw, f - t / 2, f + t / 2, s, e, y0 + b, y0 + top, m)
        NW['walls'] += 1
    s = a0
    for (c, w, b, top, door) in sorted(ops, key=lambda o: o[0]):
        o0, o1 = max(s, c - w / 2), min(a1, c + w / 2)
        if o1 <= o0: continue
        piece(s, o0, 0, h); piece(o0, o1, 0, b); piece(o0, o1, min(top, h), h)
        if door: add_door(L, horiz, f, o0, o1, min(top, h), t, label)
        else: add_window(L, horiz, f, o0, o1, b, min(top, h), label)
        s = o1
    piece(s, a1, 0, h)
def add_window(L, horiz, f, o0, o1, b, top, label):
    cw = SUB[(L, 'Windows')]; y0 = BY[L]; ln = o1 - o0
    if horiz: g = box(f'{label} glazing', cw, o0, o1, f - .015, f + .015, y0 + b, y0 + top, 'glass')
    else: g = box(f'{label} glazing', cw, f - .015, f + .015, o0, o1, y0 + b, y0 + top, 'glass')
    NW['windows'] += 1
    n = max(1, round(ln / 1.8))
    for i in range(n + 1):
        a = o0 + ln * i / n
        if horiz: box(f'{label} mullion', cw, a - .025, a + .025, f - .04, f + .04, y0 + b, y0 + top, 'frame')
        else: box(f'{label} mullion', cw, f - .04, f + .04, a - .025, a + .025, y0 + b, y0 + top, 'frame')
    for yy in (b, top - .05):
        if horiz: box(f'{label} sill/head', cw, o0, o1, f - .04, f + .04, y0 + yy, y0 + yy + .05, 'frame')
        else: box(f'{label} sill/head', cw, f - .04, f + .04, o0, o1, y0 + yy, y0 + yy + .05, 'frame')
def add_door(L, horiz, f, o0, o1, top, t, label):
    cw = SUB[(L, 'Doors')]; y0 = BY[L]; w = o1 - o0
    NW['doors'] += 1
    # frame (jambs + head)
    for a in (o0, o1 - .05):
        if horiz: box(f'{label} door jamb', cw, a, a + .05, f - t / 2 - .01, f + t / 2 + .01, y0, y0 + top, 'frame')
        else: box(f'{label} door jamb', cw, f - t / 2 - .01, f + t / 2 + .01, a, a + .05, y0, y0 + top, 'frame')
    if w >= 1.7:      # wide opening = sliding glass / open portal: glass panels slid to one side
        lw = w / 2 - .05
        if horiz: box(f'{label} sliding glass door', cw, o1 - .05 - lw, o1 - .05, f - .05, f - .02, y0, y0 + top - .02, 'glass')
        else: box(f'{label} sliding glass door', cw, f - .05, f - .02, o1 - .05 - lw, o1 - .05, y0, y0 + top - .02, 'glass')
        return
    # hinged leaf, shown 90° open on the o0 side
    leaf = w - .1
    if horiz: box(f'{label} door leaf', cw, o0 + .05, o0 + .09, f, f + leaf, y0, y0 + top - .02, 'door')
    else: box(f'{label} door leaf', cw, f, f + leaf, o0 + .05, o0 + .09, y0, y0 + top - .02, 'door')
def rail_run(L, horiz, f, a0, a1, gaps, h=1.05, parapet=False, label='rail'):
    cr = SUB[(L, 'Stairs & rails')]; y0 = BY[L]; s = a0
    def seg(p, q):
        if q - p < .02: return
        if parapet:
            if horiz: box(f'{label} parapet', cr, p, q, f - .125, f + .125, y0, y0 + h, 'facade')
            else: box(f'{label} parapet', cr, f - .125, f + .125, p, q, y0, y0 + h, 'facade')
        else:
            if horiz:
                box(f'{label} glass balustrade', cr, p, q, f - .01, f + .01, y0, y0 + h, 'glass'); box(f'{label} handrail', cr, p, q, f - .025, f + .025, y0 + h, y0 + h + .04, 'frame')
            else:
                box(f'{label} glass balustrade', cr, f - .01, f + .01, p, q, y0, y0 + h, 'glass'); box(f'{label} handrail', cr, f - .025, f + .025, p, q, y0 + h, y0 + h + .04, 'frame')
    for c, w in sorted(gaps):
        seg(s, max(s, c - w / 2)); s = max(s, c + w / 2)
    seg(s, a1)

def build_walls(L):
    rooms = [r for r in ROOMS if r['L'] == L and r['t'] != 'site']
    lines = {}
    for r in rooms:
        x0, x1, z0, z1 = r['r']
        for h, f, a0, a1 in ((1, z0, x0, x1), (1, z1, x0, x1), (0, x0, z0, z1), (0, x1, z0, z1)):
            k = (h, round(f * 10) / 10)
            ln = lines.setdefault(k, dict(h=h, f=f, pts=set()))
            ln['pts'].update((a0, a1))
    for ln in lines.values():
        h, f = ln['h'], ln['f']; pts = sorted(ln['pts']); segs = []
        for p, q in zip(pts, pts[1:]):
            if q - p < .03: continue
            m = (p + q) / 2
            A = room_at(L, m, f - .2) if h else room_at(L, f - .2, m)
            B = room_at(L, m, f + .2) if h else room_at(L, f + .2, m)
            on_edge = any(((abs(r['r'][2] - f) < .12 or abs(r['r'][3] - f) < .12) and r['r'][0] < m < r['r'][1]) if h else
                          ((abs(r['r'][0] - f) < .12 or abs(r['r'][1] - f) < .12) and r['r'][2] < m < r['r'][3]) for r in rooms)
            if not on_edge or A is B: continue
            ta, tb = (A['t'] if A else None), (B['t'] if B else None)
            kind = face = None; gl = False
            if ta == 'in' and tb == 'in': kind = 'int'
            elif ta == 'in' or tb == 'in':
                inr, oth = (A, B) if ta == 'in' else (B, A); ot = oth['t'] if oth else None
                if ot == 'void' and inr['c']: kind = 'rail'
                else: kind = 'ext'; gl = inr['g'] or ot in ('sky', 'void'); face = True
            elif ta == 'void' or tb == 'void':
                oth = B if ta == 'void' else A
                if not oth or oth['t'] != 'void': kind = 'rail' if L >= 1 else None
            elif L >= 2 and ((ta == 'out' and tb not in ('in', 'out', 'void')) or (tb == 'out' and ta not in ('in', 'out', 'void'))):
                kind = 'parapet' if ((A and A['f'] == 'roof') or (B and B['f'] == 'roof')) else 'rail'
            elif L >= 2 and 'sky' in (ta, tb) and 'out' in (ta, tb): kind = 'rail'
            if kind:
                lab = (A or B)['n'] if not (A and B) else f"{A['n']} / {B['n']}"
                segs.append(dict(p=p, q=q, kind=kind, face=face, gl=gl, lab=lab))
        runs = []
        for s in segs:
            l = runs[-1] if runs else None
            if l and l['kind'] == s['kind'] and l['gl'] == s['gl'] and abs(l['q'] - s['p']) < .03: l['q'] = s['q']
            else: runs.append(dict(s))
        dl = [((x if h else z), w) for x, z, w in DOORS[L] if abs((z if h else x) - f) < .12]
        for r in runs:
            ds = [d for d in dl if r['p'] - .05 < d[0] < r['q'] + .05]
            if r['kind'] in ('rail', 'parapet'):
                rail_run(L, h, f, r['p'], r['q'], ds, 1.1 if r['kind'] == 'parapet' else 1.05, r['kind'] == 'parapet', r['lab']); continue
            ht = WH[L]; t = .3 if r['kind'] == 'ext' else .14
            ops = [(c, w, 0, ht - .25 if w >= 1.7 else 2.4, True) for c, w in ds]
            if r['kind'] == 'ext' and L >= 1:
                if r['gl']:
                    s = r['p'] + .3
                    for c, w in sorted(ds):
                        if c - w / 2 - .1 - s > .4: ops.append(((s + c - w / 2 - .1) / 2, c - w / 2 - .1 - s, .05, ht - .25, False))
                        s = c + w / 2 + .1
                    if r['q'] - .3 - s > .4: ops.append(((s + r['q'] - .3) / 2, r['q'] - .3 - s, .05, ht - .25, False))
                elif r['q'] - r['p'] > 2.4 and not ds:
                    w = min(2.4, (r['q'] - r['p']) * .45); ops.append(((r['p'] + r['q']) / 2, w, .9, 2.7, False))
            wall_run(L, h, f, r['p'], r['q'], ops, ht, t, r['kind'] == 'ext', r['lab'])

# ---------- floors, slabs, roofs ----------
POOLHOLES = POOLR + [[SPA[0] - SPA[2], SPA[0] + SPA[2], SPA[1] - SPA[2], SPA[1] + SPA[2]]]
for L in range(4):
    for rm in [r for r in ROOMS if r['L'] == L and r['t'] != 'site']:
        if rm['t'] in ('in', 'out', 'sky') and rm['f']:
            rs = rects_minus([rm['r']], HOLES[L])
            if L == 1: rs = rects_minus(rs, POOLHOLES)
            for r in rs:
                th = T if (L >= 1 and rm['t'] != 'sky') else .05
                o = box(f"{rm['n']} floor", SUB[(L, 'Floors')], r[0], r[1], r[2], r[3], BY[L] - th + .005, BY[L] + .005, rm['f'])
                o['room'] = rm['n']; o['size_m'] = f"{rm['r'][1]-rm['r'][0]:.2f} x {rm['r'][3]-rm['r'][2]:.2f}"
        if rm['t'] == 'in' and not rm['d']:
            above = [o['r'] for o in ROOMS if o['L'] == L + 1 and o['t'] != 'site']
            for r in rects_minus(rects_minus([rm['r']], above), HOLES[L + 1] if L + 1 < 4 else []):
                top = BY[L] + WH[L] + (T - .05 if L == 0 else T)
                box(f"{rm['n']} roof slab", SUB[(L, 'Ceilings & roofs')], r[0], r[1], r[2], r[3], BY[L] + WH[L], top, 'roof' if L >= 1 else 'slab')
    build_walls(L)

# ---------- stairs ----------
for F in FLIGHTS:
    L = F['a']; rise = BY[F['b']] - BY[F['a']]; n = round(rise / .18); x0, x1, z0, z1 = F['r']; run = (F['hi'] - F['lo']) / n
    for i in range(n):
        c = F['lo'] + run * (i + .5); y = BY[L] + (i + 1) * rise / n
        if F['ax'] == 'z': box(f'Stair tread {L}-{i+1}', SUB[(L, 'Stairs & rails')], x0 + .02, x1 - .02, c - abs(run) / 2 - .015, c + abs(run) / 2 + .015, y - .06, y, 'tread')
        else: box(f'Stair tread {L}-{i+1}', SUB[(L, 'Stairs & rails')], c - abs(run) / 2 - .015, c + abs(run) / 2 + .015, z0 + .02, z1 - .02, y - .06, y, 'tread')
# stair rails between flights
rail_run(1, 0, 5.72, 24.4, 29.4, [], label='Stair'); rail_run(1, 1, 29.4, 5.72, 7.3, [], label='Stair'); rail_run(1, 0, 4.3, 24.4, 29.4, [], label='Stair')
rail_run(2, 0, 3.6, 14.5, 16, [], label='Roof stair'); rail_run(2, 1, 14.45, 3.6, 7.2, [], label='Roof stair'); rail_run(2, 1, 16.05, 3.6, 7.2, [], label='Roof stair')
rail_run(3, 1, 14.45, 3.6, 7.2, [], label='Roof stair'); rail_run(3, 1, 16.05, 3.6, 7.2, [], label='Roof stair'); rail_run(3, 0, 7.25, 14.5, 16, [], label='Roof stair')
for L, x, z in ((0, 4.4, 22.9), (1, 5.85, 22.75), (2, 5.6, 22.2)):
    box(f'Lift shaft {FLN[L][2:]}', SUB[(L, 'Stairs & rails')], x - .8, x + .8, z - .8, z + .8, BY[L], BY[L] + WH[L], 'glass')

# ---------- site ----------
def poly_obj(name, pts, y, m, c, holes=()):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(P(x, z, y)) for x, z in pts]; bm.faces.new(vs)
    bm.to_mesh(me); bm.free(); me.materials.append(M[m]); o = bpy.data.objects.new(name, me); c.objects.link(o); return o
box('Ground (sand)', SITE, -60, 90, -50, 90, -.16, -.12, 'sand')
lawn = poly_obj('Lawn (plot outline)', PLOT, -.03, 'lawn', SITE)
if lawn.data.polygons[0].normal.z < 0: lawn.data.flip_normals()
# cut pool, spa, ramp and lightwell out of the lawn
def cutter(name, x0, x1, z0, z1):
    return box(name, SITE, x0, x1, z0, z1, -1, 1, 'lawn')
cuts = [cutter('cut', *r) for r in POOLR + [[0.5, 3.3, 12.2, 27], [9.9, 12.5, 27.5, 31.8]]]
bpy.ops.mesh.primitive_cylinder_add(radius=SPA[2], depth=2, location=P(SPA[0], SPA[1], 0), vertices=48)
sc = bpy.context.active_object; bpy.context.scene.collection.objects.unlink(sc) if sc.name in bpy.context.scene.collection.objects else None; SITE.objects.link(sc) if sc.name not in SITE.objects else None
cuts.append(sc)
sm = lawn.modifiers.new('solid', 'SOLIDIFY'); sm.thickness = .04; sm.offset = -1
for o in bpy.context.selected_objects: o.select_set(False)
for ccut in cuts: ccut.select_set(True)
bpy.context.view_layer.objects.active = cuts[0]; bpy.ops.object.join(); jc = bpy.context.active_object
mod = lawn.modifiers.new('cut', 'BOOLEAN'); mod.object = jc; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.use_self = True
cuts = [jc]
bpy.context.view_layer.objects.active = lawn
for mname in [m.name for m in lawn.modifiers]: bpy.ops.object.modifier_apply(modifier=mname)
for ccut in cuts: bpy.data.objects.remove(ccut, do_unlink=True)
# pool
for r in POOLR: box('Pool basin', SITE, r[0], r[1], r[2], r[3], -.37, -.12, 'tile')
for r in [[10.3,21.9,.6,4.7],[20.55,21.9,4.7,20.4],[18,20.55,10.3,11.9]]: box('Pool water (L-shaped, per plan)', SITE, r[0], r[1], r[2], r[3], -.36, .004, 'water')
bpy.ops.mesh.primitive_cylinder_add(radius=SPA[2], depth=.25, location=P(SPA[0], SPA[1], -.2), vertices=48)
spa = bpy.context.active_object; spa.name = 'Spa (r 1.6 m)'; spa.data.materials.append(M['water'])
for c in spa.users_collection: c.objects.unlink(spa)
SITE.objects.link(spa)
for r in [[10.3, 23, -.6, .6], [21.9, 23, .6, 21.5], [10.2, 20.55, 4.7, 8.5], [0.5, 3.3, 27, 35.3], [7.3, 9.9, 33.7, 35.3]]:
    box('Paving', SITE, r[0], r[1], r[2], r[3], -.02, .006, 'paver')
# 12% ramp to basement garage
me = bpy.data.meshes.new('Ramp'); bm = bmesh.new()
v = [bm.verts.new(P(x, z, y)) for x, z, y in ((.5, 27, 0), (3.3, 27, 0), (3.3, 12.2, BY[0]), (.5, 12.2, BY[0]))]; bm.faces.new(v); bm.to_mesh(me); bm.free()
me.materials.append(M['paver']); o = bpy.data.objects.new('Driveway ramp 12%', me); SITE.objects.link(o)
for x in (.42, 3.38): box('Ramp retaining wall', SITE, x - .08, x + .08, 12.2, 27, BY[0], 1.05, 'facade')
# fence along the plot, gaps for driveway and front path
for i in range(4):
    (ax, az), (bx, bz) = PLOT[i], PLOT[(i + 1) % 4]; L_ = math.hypot(bx - ax, bz - az); n = math.ceil(L_ / 2.4)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; mx, mz = ax + (bx - ax) * (t0 + t1) / 2, az + (bz - az) * (t0 + t1) / 2
        if i == 2 and (0 < mx < 3.8 or 6.9 < mx < 10.3): continue
        bpy.ops.mesh.primitive_cube_add(size=1, location=P(mx, mz, .6)); fo = bpy.context.active_object
        fo.scale = (L_ / n - .06, .05, 1.2); fo.rotation_euler.z = math.atan2(-(bz - az), bx - ax); fo.name = 'Fence panel'; fo.data.materials.append(M['fence'])
        for c in fo.users_collection: c.objects.unlink(fo)
        SITE.objects.link(fo)

# ---------- reference labels (room name + size) as text objects on each floor ----------
for rm in ROOMS:
    if rm['t'] == 'site' or (rm['r'][1] - rm['r'][0]) < 1.6: continue
    cu = bpy.data.curves.new(f"Label {rm['n']}", 'FONT')
    cu.body = f"{rm['n']}\n{rm['r'][1]-rm['r'][0]:.2f} x {rm['r'][3]-rm['r'][2]:.2f} m"
    cu.size = .28; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(f"Label {rm['n']}", cu)
    ob.location = P((rm['r'][0] + rm['r'][1]) / 2, (rm['r'][2] + rm['r'][3]) / 2, BY[rm['L']] + .03)
    ob.hide_render = True
    c = coll(f'{FLN[rm["L"]][0]} · Labels', LV[rm['L']]) if f'{FLN[rm["L"]][0]} · Labels' not in bpy.data.collections else bpy.data.collections[f'{FLN[rm["L"]][0]} · Labels']
    c.objects.link(ob)

# ---------- sun (Dubai, 21 June 16:30, plan north 35° clockwise of plan-up) ----------
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 4.5; sun.angle = math.radians(1.2); sun.color = (1, .93, .82)
so = bpy.data.objects.new('Sun · Dubai June 16:30', sun); CAMS.objects.link(so)
so.rotation_euler = (math.radians(55), 0, math.radians(-35 - 250))
world = bpy.data.worlds.new('Sky'); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.75, .82, .9, 1); bg.inputs['Strength'].default_value = .8
# north arrow
bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=.6, depth=.05, location=P(-5, 36.5, .05)); na = bpy.context.active_object
na.name = 'North arrow (35° from plan-up)'; na.scale.y = 2; na.rotation_euler.z = math.radians(-35); na.data.materials.append(M['frame'])
for c in na.users_collection: c.objects.unlink(na)
CAMS.objects.link(na)

def cam(name, loc, look, lens=24):
    cd = bpy.data.cameras.new(name); cd.lens = lens; co = bpy.data.objects.new(name, cd); CAMS.objects.link(co)
    co.location = loc; d = Vector(look) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return co
c1 = cam('Cam · Aerial', P(34, -12, 30), P(12, 17, 1), 26)
cam('Cam · Pool', P(24, -4, 6), P(12, 12, 1), 24)
cam('Cam · Front entrance', P(8.6, 40, 1.7), P(8.6, 27, 2.2), 24)
cam('Cam · Formal living', P(4.0, 13.3, 1.6), P(11, 9, 1.0), 18)
pc = cam('Cam · Plan top view', P(12.5, 17.5, 80), P(12.5, 17.501, 0), 35); pc.rotation_euler = (0, 0, 0)
scene.camera = c1

result = dict(NW)
print('BUILD', result, 'objects', len(bpy.data.objects))
out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/home/claude/mt/MA-T01_Elysian_Mansions.blend'
bpy.ops.wm.save_as_mainfile(filepath=out)
