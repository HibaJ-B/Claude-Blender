"""Furniture modelled after VIP Home Gallery (viphomegallery.ae) catalogue pieces.

Shapes and materials follow each product's published description; exact
dimensions are not published by the shop, so standard luxury proportions
are used. Every builder returns a parent Empty placed at (loc, rot_z).
"""
import math, random
from lib import (box, cyl, sphere, sector, lathe, torus, plane, group, bevel, subsurf,
                 mat_art, point_light, spot, area_light)


# ---------------------------------------------------------------- sofas ---

def curved_sofa(name, P, loc, rot_z=0, R=2.4, arc=110, fabric=None, depth=1.0, back_h=0.78,
                seat_h=0.42, cushions=4, pillows=None):
    """Kuren / Cloudscape / Nuvola curved sofa: arc of seat + backrest + cushions.
    Origin = arc centre (sofa faces the centre)."""
    f = fabric or P['boucle']
    a0, a1 = 90 - arc / 2, 90 + arc / 2
    o = []
    o.append(sector(f'{name}_plinth', R - depth + 0.08, R - 0.02, a0 + 1, a1 - 1, 0.0, 0.12, P['black'], 48))
    base = sector(f'{name}_base', R - depth, R, a0, a1, 0.12, seat_h - 0.12, f, 48)
    o.append(bevel(base, 0.04, 4))
    back = sector(f'{name}_back', R - 0.24, R, a0, a1, seat_h - 0.12, back_h, f, 48)
    o.append(bevel(back, 0.09, 5))
    step = (a1 - a0) / cushions
    for i in range(cushions):
        c = sector(f'{name}_cush{i}', R - depth + 0.02, R - 0.22, a0 + i * step + 0.6, a0 + (i + 1) * step - 0.6,
                   seat_h - 0.12, seat_h + 0.04, f, 12)
        o.append(bevel(c, 0.06, 5))
    rnd = random.Random(len(name))
    for i, pm in enumerate(pillows or []):
        a = math.radians(a0 + (a1 - a0) * (i + 0.7) / (len(pillows) + 0.4))
        r = R - 0.36
        pl = box(f'{name}_pillow{i}', (0.5, 0.16, 0.45), (r * math.cos(a), r * math.sin(a), seat_h - 0.02), pm, bev=0.07, segs=4)
        pl.rotation_euler = (math.radians(-12), 0, a - math.pi / 2)
        o.append(pl)
    return group(name, o, loc, rot_z)


def sectional_sofa(name, P, loc, rot_z=0, L=3.4, L2=2.2, fabric=None, depth=1.0, seat_h=0.42):
    """Lino / Noma style L-shaped low sectional. Origin = outer back corner, runs +x then +y."""
    f = fabric or P['linen']
    o = []
    # long run along x (backrest at y=0)
    o.append(bevel(box(f'{name}_b1', (L, depth, seat_h - 0.08), (L / 2, depth / 2, 0.08), f), 0.04, 4))
    o.append(bevel(box(f'{name}_k1', (L, 0.22, 0.38), (L / 2, 0.11, seat_h), f), 0.08, 5))
    n = 3
    for i in range(n):
        o.append(bevel(box(f'{name}_c1{i}', (L / n - 0.03, depth - 0.24, 0.14),
                           ((i + 0.5) * L / n, 0.22 + (depth - 0.24) / 2, seat_h - 0.1), f), 0.06, 5))
    # return along y (backrest at x=0)
    o.append(bevel(box(f'{name}_b2', (depth, L2, seat_h - 0.08), (depth / 2, depth + L2 / 2, 0.08), f), 0.04, 4))
    o.append(bevel(box(f'{name}_k2', (0.22, L2, 0.38), (0.11, depth + L2 / 2, seat_h), f), 0.08, 5))
    for i in range(2):
        o.append(bevel(box(f'{name}_c2{i}', (depth - 0.24, L2 / 2 - 0.03, 0.14),
                           (0.22 + (depth - 0.24) / 2, depth + (i + 0.5) * L2 / 2, seat_h - 0.1), f), 0.06, 5))
    o.append(box(f'{name}_plinth', (L - 0.1, depth - 0.1, 0.08), (L / 2, depth / 2, 0), P['black']))
    o.append(box(f'{name}_plinth2', (depth - 0.1, L2, 0.08), (depth / 2, depth + L2 / 2, 0), P['black']))
    return group(name, o, loc, rot_z)


def straight_sofa(name, P, loc, rot_z=0, L=2.6, fabric=None, depth=0.95, seat_h=0.42, legs='brass', arms=True):
    """Piano Grande / Bellini style. Origin = front-centre, sofa back towards -y... (faces +y)."""
    f = fabric or P['cognac']
    o = []
    o.append(bevel(box(f'{name}_base', (L, depth, 0.22), (0, -depth / 2, 0.14), f), 0.04, 4))
    o.append(bevel(box(f'{name}_back', (L, 0.24, 0.45), (0, -depth + 0.12, 0.34), f), 0.08, 5))
    if arms:
        for s in (-1, 1):
            o.append(bevel(box(f'{name}_arm', (0.22, depth, 0.30), (s * (L / 2 - 0.11), -depth / 2, 0.34), f), 0.08, 5))
    inner = L - (0.44 if arms else 0)
    for i in range(3):
        o.append(bevel(box(f'{name}_c{i}', (inner / 3 - 0.02, depth - 0.26, 0.14),
                           (-inner / 2 + (i + 0.5) * inner / 3, -(depth - 0.26) / 2 - 0.02, 0.34), f), 0.06, 5))
    lm = P['brass'] if legs == 'brass' else P['walnut']
    for sx in (-1, 1):
        for sy in (0.06, depth - 0.06):
            o.append(cyl(f'{name}_leg', 0.02, 0.14, (sx * (L / 2 - 0.1), -sy, 0), lm, 16))
    return group(name, o, loc, rot_z)

# --------------------------------------------------------------- chairs ---

def lounge_chair(name, P, loc, rot_z=0, fabric=None, style='looma'):
    """Looma swivel bouclé (button tuft + wood accent) / Tan Haven leather / Sartor."""
    f = fabric or P['boucle']
    o = []
    if style == 'looma':
        o.append(cyl(f'{name}_base', 0.3, 0.04, (0, 0, 0), P['walnut'], 48, bev=0.01))
        o.append(cyl(f'{name}_stem', 0.06, 0.16, (0, 0, 0.04), P['brass'], 24))
        seat = cyl(f'{name}_seat', 0.42, 0.2, (0, 0, 0.2), f, 48)
        o.append(bevel(seat, 0.08, 5))
        back = sector(f'{name}_back', 0.24, 0.44, 200, 340, 0.36, 0.82, f, 32)
        o.append(bevel(back, 0.09, 5))
        o.append(sphere(f'{name}_tuft', 0.025, (0, -0.33, 0.62), P['walnut'], 16))
    else:  # tan haven / sartor: boxy club chair on wood plinth
        o.append(box(f'{name}_plinth', (0.82, 0.8, 0.1), (0, 0, 0), P['walnut'], bev=0.01))
        o.append(bevel(box(f'{name}_body', (0.86, 0.84, 0.32), (0, 0, 0.1), f), 0.05, 4))
        o.append(bevel(box(f'{name}_back', (0.86, 0.2, 0.42), (0, -0.32, 0.38), f), 0.08, 5))
        for s in (-1, 1):
            o.append(bevel(box(f'{name}_arm', (0.16, 0.84, 0.2), (s * 0.35, 0, 0.38), f), 0.07, 5))
        o.append(bevel(box(f'{name}_cush', (0.54, 0.6, 0.12), (0, 0.06, 0.4), f), 0.05, 5))
    return group(name, o, loc, rot_z)


def dining_chair(name, P, loc, rot_z=0, fabric=None):
    """Paloma dining chair: upholstered shell with wood legs. Faces +y."""
    f = fabric or P['boucle']
    o = []
    for sx in (-0.2, 0.2):
        for sy in (-0.2, 0.2):
            o.append(cyl(f'{name}_leg', 0.018, 0.45, (sx, sy, 0), P['walnut'], 16, r_top=0.014))
    o.append(bevel(box(f'{name}_seat', (0.5, 0.5, 0.09), (0, 0, 0.44), f), 0.035, 4))
    back = sector(f'{name}_back', 0.2, 0.27, 210, 330, 0.5, 0.92, f, 24)
    back.location = (0, 0.02, 0)
    o.append(bevel(back, 0.03, 4))
    return group(name, o, loc, rot_z)


def office_chair(name, P, loc, rot_z=0):
    """Regent executive recliner: leather high back on 5-star base."""
    o = []
    for i in range(5):
        a = 2 * math.pi * i / 5
        b = box(f'{name}_star', (0.34, 0.05, 0.04), (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.04), P['steel'])
        b.rotation_euler.z = a
        o.append(b)
        o.append(sphere(f'{name}_caster', 0.03, (math.cos(a) * 0.33, math.sin(a) * 0.33, 0.03), P['black'], 12))
    o.append(cyl(f'{name}_gas', 0.03, 0.36, (0, 0, 0.06), P['steel'], 16))
    o.append(bevel(box(f'{name}_seat', (0.56, 0.54, 0.12), (0, 0, 0.42), P['brown_leather']), 0.05, 4))
    bk = box(f'{name}_back', (0.54, 0.12, 0.78), (0, -0.28, 0.5), P['brown_leather'])
    bk.rotation_euler.x = math.radians(-10)
    o.append(bevel(bk, 0.05, 4))
    for s in (-1, 1):
        o.append(bevel(box(f'{name}_arm', (0.07, 0.4, 0.05), (s * 0.3, 0, 0.66), P['brown_leather']), 0.02, 3))
    return group(name, o, loc, rot_z)

# --------------------------------------------------------------- tables ---

def plinth_coffee_table(name, P, loc, rot_z=0, mat=None, size=(1.3, 0.8), h=0.36, style='emperador'):
    """Emperador / Vektor plinth: monolithic top on recessed plinth."""
    m = mat or P['walnut']
    o = []
    sx, sy = size
    if style == 'emperador':
        o.append(box(f'{name}_plinth', (sx * 0.62, sy * 0.55, h - 0.08), (0, 0, 0), m, bev=0.008))
        o.append(box(f'{name}_top', (sx, sy, 0.08), (0, 0, h - 0.08), m, bev=0.01))
    else:  # oval stone top on drum (Marbrex / Emerald marble)
        top = cyl(f'{name}_top', 0.5, 0.05, (0, 0, h - 0.05), m, 64, bev=0.006)
        top.scale = (sx / 1.0, sy / 1.0, 1)
        o.append(top)
        o.append(cyl(f'{name}_drum', 0.26, h - 0.05, (0, 0, 0), P['brass'], 48))
    return group(name, o, loc, rot_z)


def wave_coffee_table(name, P, loc, rot_z=0, mat=None):
    """Thalassa Monolith: sculptural undulating top."""
    m = mat or P['onyx']
    o = []
    top = box(f'{name}_top', (1.4, 0.75, 0.38), (0, 0, 0), m)
    dm = top.modifiers.new('Sub', 'SUBSURF')
    dm.levels = dm.render_levels = 3
    for p in top.data.polygons:
        p.use_smooth = True
    sd = top.modifiers.new('Wave', 'WAVE')
    sd.use_normal = False
    sd.height = 0.025
    sd.width = 0.35
    sd.narrowness = 1.0
    sd.use_x = True
    sd.use_y = False
    top.modifiers.new('Bev', 'BEVEL').width = 0.02
    o.append(top)
    return group(name, o, loc, rot_z)


def nesting_tables(name, P, loc, rot_z=0, m1=None, m2=None):
    """Kubo / Lagoon Gold nesting pair: round marble + brass ring tables."""
    o = []
    o.append(cyl(f'{name}_t1', 0.45, 0.04, (0, 0, 0.36), m1 or P['stone'], 64, bev=0.005))
    o.append(torus(f'{name}_r1', 0.4, 0.012, (0, 0, 0.02), P['gold']))
    for i in range(3):
        a = 2 * math.pi * i / 3
        o.append(cyl(f'{name}_l1', 0.012, 0.36, (math.cos(a) * 0.4, math.sin(a) * 0.4, 0), P['gold'], 12))
    o.append(cyl(f'{name}_t2', 0.3, 0.035, (0.55, -0.25, 0.26), m2 or P['emerald_marble'], 64, bev=0.005))
    o.append(cyl(f'{name}_s2', 0.08, 0.26, (0.55, -0.25, 0), P['gold'], 32))
    return group(name, o, loc, rot_z)


def side_table(name, P, loc, rot_z=0, mat=None, kind='cube'):
    """Cube 01 honey onyx / Willow drum."""
    m = mat or P['onyx']
    if kind == 'cube':
        o = [box(f'{name}', (0.45, 0.45, 0.5), (0, 0, 0), m, bev=0.008)]
    else:
        o = [cyl(f'{name}', 0.24, 0.5, (0, 0, 0), m, 48, bev=0.02)]
    return group(name, o, loc, rot_z)


def oval_dining_table(name, P, loc, rot_z=0, L=3.0, Wd=1.2, mat=None):
    """Arco Oval marble dining table (scaled up to 10-12 seats for the villa)."""
    m = mat or P['stone']
    o = []
    top = cyl(f'{name}_top', 0.5, 0.05, (0, 0, 0.71), m, 96, bev=0.008)
    top.scale = (L, Wd, 1)
    o.append(top)
    for s in (-1, 1):
        ped = cyl(f'{name}_ped', 0.5, 0.71, (s * L * 0.28, 0, 0), m, 64, r_top=0.36)
        ped.scale = (0.55, 0.7, 1)
        o.append(ped)
    return group(name, o, loc, rot_z)

# --------------------------------------------------------- casegoods ------

def sideboard(name, P, loc, rot_z=0, L=2.2, h=0.78, d=0.48, body=None, top=None, fluted=True):
    """Vittoria / Kuroda sideboard: fluted walnut doors, stone top, brass plinth."""
    b = body or P['walnut']
    o = [box(f'{name}_plinth', (L - 0.1, d - 0.06, 0.08), (0, 0, 0), P['brass'])]
    o.append(box(f'{name}_body', (L, d, h - 0.12), (0, 0, 0.08), b, bev=0.006))
    o.append(box(f'{name}_top', (L + 0.02, d + 0.02, 0.04), (0, 0, h - 0.04), top or P['breccia'], bev=0.004))
    if fluted:
        n = int(L / 0.045)
        for i in range(n):
            x = -L / 2 + (i + 0.5) * L / n
            o.append(cyl(f'{name}_flute', 0.018, h - 0.18, (x, d / 2 - 0.004, 0.11), b, 12))
    return group(name, o, loc, rot_z)


def console(name, P, loc, rot_z=0, L=1.6, h=0.82, style='palazzo'):
    """Palazzo fluted console (glass flutes + steel) or Breccia Noir slab console."""
    o = []
    if style == 'palazzo':
        o.append(box(f'{name}_top', (L, 0.4, 0.03), (0, 0, h - 0.03), P['bronze_glass'], bev=0.004))
        for s in (-1, 1):
            for i in range(7):
                o.append(cyl(f'{name}_flute', 0.025, h - 0.03, (s * (L / 2 - 0.2) + (i - 3) * 0.05, 0, 0),
                             P['bronze_glass'], 16))
            o.append(box(f'{name}_cap', (0.4, 0.12, 0.02), (s * (L / 2 - 0.2), 0, 0), P['steel']))
    else:
        o.append(box(f'{name}_top', (L, 0.42, 0.06), (0, 0, h - 0.06), P['breccia'], bev=0.005))
        for s in (-1, 1):
            o.append(box(f'{name}_leg', (0.08, 0.38, h - 0.06), (s * (L / 2 - 0.12), 0, 0), P['breccia'], bev=0.005))
        o.append(box(f'{name}_shelf', (L - 0.3, 0.34, 0.04), (0, 0, 0.12), P['walnut'], bev=0.004))
    return group(name, o, loc, rot_z)


def nightstand(name, P, loc, rot_z=0):
    """Jerome Buro: rounded leather-wrapped body, walnut face frame, open cubby."""
    o = []
    o.append(bevel(box(f'{name}_body', (0.6, 0.45, 0.55), (0, 0, 0.04), P['cream_leather']), 0.05, 5))
    o.append(box(f'{name}_frame', (0.5, 0.02, 0.42), (0, 0.225, 0.09), P['walnut'], bev=0.004))
    o.append(box(f'{name}_cubby', (0.44, 0.03, 0.14), (0, 0.232, 0.38), P['black']))
    o.append(box(f'{name}_pull', (0.16, 0.02, 0.012), (0, 0.245, 0.24), P['brass']))
    o.append(box(f'{name}_plinth', (0.5, 0.36, 0.04), (0, 0, 0), P['black']))
    return group(name, o, loc, rot_z)


def bed(name, P, loc, rot_z=0, W=2.0, L=2.2, headboard=None, throw=None):
    """King bed with tall channel-tufted headboard. Faces +y (head at -y)."""
    hb = headboard or P['velvet_taupe']
    o = []
    o.append(bevel(box(f'{name}_base', (W + 0.2, L + 0.1, 0.32), (0, L / 2, 0.06), hb), 0.05, 4))
    o.append(box(f'{name}_plinth', (W, L - 0.1, 0.06), (0, L / 2, 0), P['black']))
    o.append(bevel(box(f'{name}_matt', (W, L - 0.05, 0.26), (0, L / 2 + 0.02, 0.38), P['porcelain']), 0.06, 5))
    n = 9
    for i in range(n):
        x = -(W + 0.6) / 2 + (i + 0.5) * (W + 0.6) / n
        o.append(bevel(box(f'{name}_hb{i}', ((W + 0.6) / n - 0.01, 0.14, 1.25), (x, -0.07, 0.05), hb), 0.05, 4))
    sheet = mat_soft = P['linen'] if throw is None else throw
    o.append(bevel(box(f'{name}_duvet', (W + 0.04, L * 0.62, 0.08), (0, L * 0.62, 0.6), P['boucle']), 0.04, 4))
    o.append(bevel(box(f'{name}_throw', (W + 0.1, 0.55, 0.03), (0, L * 0.78, 0.67), sheet), 0.015, 3))
    for i, x in enumerate((-0.5, 0.5)):
        o.append(bevel(box(f'{name}_pil{i}', (0.8, 0.22, 0.5), (x, 0.2, 0.58), P['porcelain']), 0.09, 5))
        o.append(bevel(box(f'{name}_pd{i}', (0.55, 0.16, 0.4), (x * 0.85, 0.36, 0.6), sheet), 0.07, 5))
    return group(name, o, loc, rot_z)


def desk(name, P, loc, rot_z=0):
    """Tavolo Nero solid wood executive desk with acrylic legs."""
    o = [box(f'{name}_top', (2.2, 0.95, 0.06), (0, 0, 0.72), P['walnut'], bev=0.006)]
    o.append(box(f'{name}_ped', (0.5, 0.75, 0.72), (0.75, 0, 0), P['walnut'], bev=0.006))
    o.append(box(f'{name}_acr', (0.04, 0.75, 0.72), (-1.0, 0, 0), P['glass']))
    o.append(box(f'{name}_pad', (0.9, 0.45, 0.005), (-0.2, 0.05, 0.78), P['brown_leather']))
    return group(name, o, loc, rot_z)


def vanity(name, P, loc, rot_z=0, L=2.4):
    """Savona vanity console: floating stone counter, twin vessel basins, walnut drawers."""
    o = [box(f'{name}_body', (L, 0.55, 0.35), (0, 0, 0.5), P['walnut'], bev=0.006)]
    o.append(box(f'{name}_top', (L + 0.04, 0.58, 0.05), (0, 0, 0.85), P['stone'], bev=0.004))
    for s in (-1, 1):
        o.append(lathe(f'{name}_basin', [(0.0, 0.0), (0.2, 0.0), (0.22, 0.04), (0.22, 0.14), (0.205, 0.14),
                                         (0.19, 0.03), (0.0, 0.02)], (s * L / 4, 0.02, 0.9), P['porcelain']))
        o.append(cyl(f'{name}_tap', 0.012, 0.3, (s * L / 4, -0.22, 0.9), P['gold'], 16))
        sp = cyl(f'{name}_spout', 0.01, 0.16, (s * L / 4, -0.22, 1.18), P['gold'], 16)
        sp.rotation_euler.x = math.radians(-90)
        o.append(sp)
    return group(name, o, loc, rot_z)

# ---------------------------------------------------------- art & decor ---

ART = {
    # name: (palette, kind, gold)
    'Aurum Crust': ([(0.05, 0.04, 0.03), (0.45, 0.32, 0.15), (0.9, 0.75, 0.45), (0.98, 0.95, 0.88)], 'noise', True),
    'Convergent Blue': ([(0.01, 0.03, 0.12), (0.05, 0.2, 0.55), (0.8, 0.85, 0.9), (0.95, 0.9, 0.8)], 'flow', False),
    'The Obsidian Rift': ([(0.01, 0.01, 0.01), (0.15, 0.13, 0.12), (0.85, 0.7, 0.45), (0.02, 0.02, 0.02)], 'flow', True),
    'The Four Seasons': ([(0.75, 0.62, 0.45), (0.25, 0.35, 0.2), (0.85, 0.5, 0.25), (0.92, 0.9, 0.85)], 'noise', False),
    'Tide and Ember': ([(0.03, 0.1, 0.15), (0.2, 0.45, 0.5), (0.75, 0.35, 0.15), (0.95, 0.85, 0.7)], 'flow', False),
    'Midnight Botanica': ([(0.01, 0.03, 0.02), (0.05, 0.2, 0.1), (0.6, 0.55, 0.35), (0.02, 0.05, 0.03)], 'cells', True),
    'Serene Tides': ([(0.85, 0.82, 0.76), (0.55, 0.65, 0.68), (0.2, 0.35, 0.42), (0.95, 0.93, 0.9)], 'flow', False),
    'Echoes in the Embers': ([(0.08, 0.03, 0.02), (0.55, 0.18, 0.06), (0.95, 0.6, 0.25), (0.1, 0.05, 0.03)], 'noise', True),
}


def wall_art(name, P, loc, rot_z=0, size=(1.6, 1.1), art='Aurum Crust', frame=True):
    """Framed canvas standing in for a VIP Home Gallery wall-art piece. Faces +y; loc = centre."""
    pal, kind, gold = ART[art]
    m = mat_art(f'Art {art}', pal, kind=kind, gold_leaf=gold)
    o = []
    cv = plane(f'{name}_canvas', size[0], size[1], (0, 0.03, 0), m, rot=(math.radians(90), 0, 0))
    o.append(cv)
    o.append(box(f'{name}_back', (size[0], 0.03, size[1]), (0, 0.0, -size[1] / 2), P['linen']))
    if frame:
        fw = 0.03
        for sx, sz, x, z in ((size[0] + 2 * fw, fw, 0, size[1] / 2), (size[0] + 2 * fw, fw, 0, -size[1] / 2 - fw),
                             (fw, size[1], -size[0] / 2 - fw / 2, -size[1] / 2), (fw, size[1], size[0] / 2 + fw / 2, -size[1] / 2)):
            o.append(box(f'{name}_fr', (sx, 0.05, sz), (x, 0.01, z), P['gold']))
    return group(name, o, loc, rot_z)


def sculpture(name, P, loc, rot_z=0, kind='ribbon', scale=1.0):
    """Infinity Ribbon (steel), Cellular Void (champagne gold), Milos Balloon (steel)."""
    o = []
    if kind == 'ribbon':
        t = torus(f'{name}_r', 0.35 * scale, 0.05 * scale, (0, 0, 0.75 * scale), P['steel'],
                  rot=(math.radians(90), math.radians(25), 0))
        t.scale = (1.0, 0.45, 1.0)
        tw = t.modifiers.new('Twist', 'SIMPLE_DEFORM')
        tw.deform_method = 'TWIST'
        tw.angle = math.radians(180)
        o.append(t)
        o.append(box(f'{name}_base', (0.4 * scale, 0.4 * scale, 0.35 * scale), (0, 0, 0), P['floor_dark'], bev=0.005))
    elif kind == 'cellular':
        s = sphere(f'{name}_s', 0.4 * scale, (0, 0, 0.75 * scale), P['gold'], 32)
        w = s.modifiers.new('Wire', 'WIREFRAME')
        w.thickness = 0.06 * scale
        s.modifiers.new('Sub', 'SUBSURF').levels = 1
        o.append(s)
        o.append(cyl(f'{name}_base', 0.25 * scale, 0.35 * scale, (0, 0, 0), P['floor_dark'], 48))
    elif kind == 'balloon':
        for i, (dx, dz) in enumerate(((0, 0.6), (0.18, 0.75), (-0.18, 0.75), (0, 0.95), (0, 1.15))):
            o.append(sphere(f'{name}_b{i}', 0.14 * scale, (dx * scale, 0, dz * scale), P['steel'], 32,
                            scale=(1, 0.8, 1.1)))
        o.append(cyl(f'{name}_base', 0.22 * scale, 0.45 * scale, (0, 0, 0), P['stone'], 48))
    return group(name, o, loc, rot_z)


def vase(name, P, loc, kind='amber', h=0.45):
    mats = {'amber': P['bronze_glass'], 'gold': P['gold'], 'ceramic': P['porcelain'], 'dark': P['black']}
    prof = [(0.0, 0.0), (0.08, 0.0), (0.13, h * 0.3), (0.12, h * 0.6), (0.06, h * 0.85), (0.07, h), (0.0, h * 0.95)]
    return group(name, [lathe(f'{name}_v', prof, (0, 0, 0), mats[kind], 48)], loc)


def books(name, P, loc, rot_z=0, n=4):
    rnd = random.Random(len(name) * 13)
    cols = [P['cream_leather'], P['velvet_em'], P['brown_leather'], P['linen'], P['black']]
    o = []
    z = 0
    for i in range(n):
        t = 0.03 + rnd.random() * 0.025
        o.append(box(f'{name}_bk{i}', (0.32 - i * 0.02, 0.24 - i * 0.01, t), (0, 0, z), rnd.choice(cols), bev=0.003))
        z += t
    return group(name, o, loc, rot_z)


def rug(name, P, loc, size=(3.5, 2.6), mat=None, rot_z=0, round_=False):
    m = mat or P['rug']
    if round_:
        o = [cyl(f'{name}', size[0] / 2, 0.012, (0, 0, 0), m, 96)]
    else:
        o = [box(f'{name}', (size[0], size[1], 0.012), (0, 0, 0), m, bev=0.004)]
    return group(name, o, loc, rot_z)


def plant(name, P, loc, h=1.6):
    """Olive tree in stone planter (VIP 'Planters')."""
    rnd = random.Random(int(loc[0] * 37 + loc[1] * 11))
    o = [lathe(f'{name}_pot', [(0, 0), (0.28, 0), (0.32, 0.45), (0.3, 0.47), (0, 0.44)], (0, 0, 0), P['trav'])]
    o.append(cyl(f'{name}_trunk', 0.035, h * 0.5, (0, 0, 0.44), P['trunk'], 10, r_top=0.02))
    from lib import _mesh_from_bm
    import bmesh
    bm = bmesh.new()
    for i in range(1400):
        a = rnd.random() * 2 * math.pi
        r = (rnd.random() ** 0.6) * 0.55
        z = 0.44 + h * 0.48 + rnd.random() * h * 0.5 * (1 - r * 0.6)
        c = (math.cos(a) * r, math.sin(a) * r, z)
        ang = rnd.random() * 2 * math.pi
        L, Wd = 0.08 + rnd.random() * 0.05, 0.022
        dx, dy = math.cos(ang), math.sin(ang)
        dz = (rnd.random() - 0.3) * 0.5
        v = [bm.verts.new((c[0] + dx * L, c[1] + dy * L, c[2] + dz * L)),
             bm.verts.new((c[0] - dy * Wd, c[1] + dx * Wd, c[2])),
             bm.verts.new((c[0] - dx * L * 0.3, c[1] - dy * L * 0.3, c[2] - dz * L * 0.3)),
             bm.verts.new((c[0] + dy * Wd, c[1] - dx * Wd, c[2]))]
        bm.faces.new(v)
    for k in range(5):
        a = 2 * math.pi * k / 5
        br = cyl(f'{name}_br{k}', 0.012, h * 0.35, (0, 0, 0.44 + h * 0.42), P['trunk'], 6, r_top=0.006)
        br.rotation_euler = (math.radians(35) * math.cos(a), math.radians(35) * math.sin(a), 0)
        o.append(br)
    o.append(_mesh_from_bm(f'{name}_leaves', bm, P['plant']))
    return group(name, o, loc)


def ring_chandelier(name, P, loc, R=0.9, rings=2):
    """Modern champagne-gold ring chandelier with glowing inner LED."""
    o = []
    for i in range(rings):
        r = R * (1 - 0.32 * i)
        z = -0.25 * i
        o.append(torus(f'{name}_ring{i}', r, 0.025, (0, 0, z), P['gold']))
        o.append(torus(f'{name}_led{i}', r - 0.028, 0.008, (0, 0, z - 0.012), P['led']))
        for k in range(3):
            a = 2 * math.pi * k / 3 + i
            o.append(cyl(f'{name}_wire', 0.002, 0.9 + 0.25 * i, (math.cos(a) * r, math.sin(a) * r, z), P['steel'], 6))
    g = group(name, o, loc)
    point_light(f'{name}_glow', (loc[0], loc[1], loc[2] - 0.15), 120, radius=R * 0.6)
    return g


def pendant_cluster(name, P, loc, n=5, drop=1.2):
    """Cluster of opal globes on brass rods (bar / island / dining)."""
    rnd = random.Random(n * 3)
    o = []
    for i in range(n):
        x = (i - (n - 1) / 2) * 0.45
        d = drop * (0.7 + 0.3 * rnd.random())
        o.append(cyl(f'{name}_rod', 0.004, d, (x, 0, -d), P['brass'], 8))
        o.append(sphere(f'{name}_g{i}', 0.11, (x, 0, -d - 0.08), P['led_soft'], 24))
    return group(name, o, loc)


def floor_lamp(name, P, loc, h=1.6):
    o = [cyl(f'{name}_base', 0.16, 0.03, (0, 0, 0), P['floor_dark'], 32)]
    o.append(cyl(f'{name}_pole', 0.012, h, (0, 0, 0.03), P['brass'], 12))
    o.append(cyl(f'{name}_shade', 0.22, 0.3, (0, 0, h - 0.15), P['linen'], 48, r_top=0.18))
    g = group(name, o, loc)
    point_light(f'{name}_l', (loc[0], loc[1], loc[2] + h - 0.05), 25, 0.08)
    return g


def tv_wall(name, P, loc, rot_z=0, L=4.2, h=3.0):
    """Fluted walnut media wall with recessed screen, floating stone ledge, LED backlight."""
    o = []
    n = int(L / 0.06)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        o.append(cyl(f'{name}_fl', 0.026, h, (x, 0.0, 0), P['walnut'], 10))
    o.append(box(f'{name}_screen', (1.9, 0.04, 1.07), (0, 0.06, 1.05), P['screen']))
    o.append(box(f'{name}_bezel', (1.94, 0.03, 1.11), (0, 0.04, 1.03), P['black']))
    o.append(box(f'{name}_ledge', (L * 0.8, 0.45, 0.12), (0, 0.24, 0.35), P['breccia'], bev=0.004))
    o.append(box(f'{name}_ledled', (L * 0.78, 0.02, 0.01), (0, 0.44, 0.34), P['led']))
    return group(name, o, loc, rot_z)


def kitchen_island(name, P, loc, rot_z=0, L=3.6, d=1.2):
    o = [box(f'{name}_body', (L - 0.2, d - 0.2, 0.86), (0, 0, 0.06), P['walnut'], bev=0.005)]
    o.append(box(f'{name}_top', (L, d, 0.06), (0, 0, 0.88), P['stone'], bev=0.006))
    o.append(box(f'{name}_wf1', (0.06, d, 0.88), (-L / 2 + 0.03, 0, 0), P['stone']))
    o.append(box(f'{name}_wf2', (0.06, d, 0.88), (L / 2 - 0.03, 0, 0), P['stone']))
    o.append(box(f'{name}_toe', (L - 0.3, d - 0.3, 0.06), (0, 0, 0), P['led_soft']))
    return group(name, o, loc, rot_z)


def bar_stool(name, P, loc, rot_z=0):
    o = [cyl(f'{name}_base', 0.2, 0.02, (0, 0, 0), P['gold'], 32)]
    o.append(cyl(f'{name}_stem', 0.025, 0.62, (0, 0, 0.02), P['gold'], 16))
    o.append(bevel(cyl(f'{name}_seat', 0.22, 0.09, (0, 0, 0.64), P['cognac'], 32), 0.03, 4))
    o.append(bevel(sector(f'{name}_back', 0.16, 0.22, 210, 330, 0.72, 0.92, P['cognac'], 16), 0.02, 3))
    return group(name, o, loc, rot_z)


def bench(name, P, loc, rot_z=0, L=1.6):
    """The Loaf upholstered bench (bouclé)."""
    return group(name, [bevel(box(f'{name}_b', (L, 0.5, 0.45), (0, 0, 0), P['boucle']), 0.12, 6)], loc, rot_z)


def daybed(name, P, loc, rot_z=0):
    """Datum Chaise Daybed: leather on walnut frame."""
    o = [box(f'{name}_frame', (2.0, 0.8, 0.2), (0, 0, 0.05), P['walnut'], bev=0.01)]
    for sx in (-0.9, 0.9):
        for sy in (-0.32, 0.32):
            o.append(box(f'{name}_leg', (0.06, 0.06, 0.05), (sx, sy, 0), P['walnut']))
    o.append(bevel(box(f'{name}_pad', (1.96, 0.76, 0.14), (0, 0, 0.25), P['cognac']), 0.05, 5))
    hr = bevel(box(f'{name}_head', (0.5, 0.76, 0.3), (-0.8, 0, 0.32), P['cognac']), 0.12, 5)
    o.append(hr)
    return group(name, o, loc, rot_z)


def outdoor_lounger(name, P, loc, rot_z=0):
    """The Cove lounge chair + ottoman (outdoor)."""
    o = [box(f'{name}_frame', (0.8, 1.9, 0.3), (0, 0, 0), P['oak'], bev=0.01)]
    o.append(bevel(box(f'{name}_pad', (0.74, 1.3, 0.1), (0, 0.25, 0.3), P['linen']), 0.04, 4))
    bk = bevel(box(f'{name}_back', (0.74, 0.6, 0.1), (0, -0.6, 0.35), P['linen']), 0.04, 4)
    bk.rotation_euler.x = math.radians(40)
    o.append(bk)
    return group(name, o, loc, rot_z)
