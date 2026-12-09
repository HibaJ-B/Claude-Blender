"""Room scenes for Elysian Mansions — Maia Type-01 villa (Tilal Al Ghaf).

Room sizes follow the structural grid on the architect's GA plans
(grid bays 3300 / 3950 / 4050 / 1300 / 7100 mm; rows 4800 / 5400 / 7250 /
3800 / 4350 / 2250 / 3600 mm). Each builder returns a camera spec:
  still: (loc, target, lens)   pano: (loc, target)
"""
import math
import lib
from lib import box, cyl, plane, room, downlights, exterior, area_light, point_light, spot, sun, world_sky, world_night
import furniture as F

ROOMS = {}


def reg(fn):
    ROOMS[fn.__name__] = fn
    return fn


def day(elev=32, rot=210, sky=0.3, sun_e=5.0):
    world_sky(elev, rot, sky)
    sun(elev, rot, sun_e)


def night(sky=0.02):
    world_night((0.01, 0.015, 0.035), sky)

# =================================================================== GROUND

@reg
def g_formal_living():
    """Formal living — curved glazing onto pool terrace, travertine fireplace wall."""
    P = lib.palette()
    W, D, H = 7.6, 6.2, 4.0
    day(28, 60)
    room(W, D, H, P,
         walls={'W': P['trav']},
         windows=[dict(wall='N', c=W / 2, w=W - 0.8, sill=0, head=H - 0.35, mullions=4),
                  dict(wall='E', c=D / 2 + 0.4, w=D - 1.6, sill=0, head=H - 0.35, mullions=3)])
    exterior(W, D, P, pool=(1.0, D + 2.5, W + 5, D + 6.5),
             palms=[(-1.5, D + 4, 6), (W + 3, D + 2, 7), (W + 5, 1, 6.5), (2, D + 10, 7.5)])
    # fireplace feature wall (W): recessed slot with flame glow, stone hearth
    box('FireSlot', (0.06, 2.4, 0.32), (0.03, D / 2, 0.55), P['black'])
    box('Flame', (0.02, 2.2, 0.12), (0.07, D / 2, 0.6), lib.mat_emission('Flame', (1.0, 0.45, 0.12), 40))
    box('Hearth', (0.55, 3.6, 0.12), (0.27, D / 2, 0), P['floor_dark'], bev=0.005)
    point_light('FireGlow', (0.4, D / 2, 0.75), 60, radius=0.6, color=(1, 0.5, 0.2))
    F.wall_art('ArtAurum', P, (0.06, D / 2, 2.85), rot_z=-90, size=(2.2, 1.1), art='Aurum Crust')
    # seating group facing the fireplace
    F.rug('Rug', P, (2.8, D / 2, 0), size=(4.4, 4.4), round_=True, mat=P['rug_dark'])
    F.curved_sofa('Cloudscape', P, (1.0, D / 2, 0), rot_z=-90, R=2.9, arc=95, fabric=P['boucle'],
                  pillows=[P['velvet_em'], P['cognac'], P['velvet_em']])
    F.lounge_chair('Looma1', P, (1.55, D / 2 + 1.6, 0), rot_z=-150, fabric=P['velvet_em'])
    F.lounge_chair('Looma2', P, (1.55, D / 2 - 1.6, 0), rot_z=-30, fabric=P['velvet_em'])
    F.wave_coffee_table('Thalassa', P, (2.5, D / 2, 0), rot_z=90)
    F.vase('VaseA', P, (2.55, D / 2 + 0.2, 0.41), 'amber', 0.35)
    F.books('Books', P, (2.45, D / 2 - 0.25, 0.41), rot_z=0.3)
    F.side_table('Onyx1', P, (4.45, D / 2 + 1.4, 0))
    F.side_table('Onyx2', P, (4.45, D / 2 - 1.4, 0))
    F.vase('VaseB', P, (4.45, D / 2 + 1.4, 0.5), 'gold', 0.3)
    # console + art on S wall
    F.console('Palazzo', P, (W / 2 + 0.6, 0.25, 0), L=1.8)
    F.wall_art('ArtBlue', P, (W / 2 + 0.6, 0.02, 2.35), size=(1.5, 1.0), art='Convergent Blue')
    F.vase('VaseC', P, (W / 2 + 1.2, 0.25, 0.82), 'ceramic', 0.4)
    F.sculpture('Cellular', P, (W - 0.8, D - 0.9, 0), kind='cellular', scale=1.1)
    F.plant('Olive1', P, (0.6, D - 0.6, 0), 1.9)
    F.plant('Olive2', P, (W - 0.6, 0.6, 0), 1.7)
    F.ring_chandelier('Chandelier', P, (3.3, D / 2, H - 1.1), R=1.1)
    downlights([(1.2, 1.2), (1.2, D - 1.2), (W - 1.2, 1.2), (W / 2, 1.0)], H - 0.22, 25, P)
    return dict(still=((0.55, 0.55, 1.4), (W - 1.0, D - 1.2, 1.15), 18),
                pano=((W / 2 + 0.9, D / 2 - 0.6, 1.6), (0, D / 2, 1.6)),
                exposure=-0.2)


@reg
def g_formal_dining():
    """Formal dining (grid 03-04 / C-D): 12-seat Arco-style oval marble table."""
    P = lib.palette()
    W, D, H = 4.8, 7.25, 4.0
    day(30, 20)
    room(W, D, H, P, walls={'W': P['trav']},
         windows=[dict(wall='E', c=D / 2, w=D - 1.4, sill=0, head=H - 0.35, mullions=3)])
    exterior(W, D, P, pool=(W + 3, 0.5, W + 7, D + 6), palms=[(W + 9, D / 2, 7), (W + 2, -3, 6)])
    cx, cy = W / 2 + 0.1, D / 2
    F.rug('Rug', P, (cx, cy, 0), size=(3.2, 5.0), mat=P['rug'], rot_z=0)
    F.oval_dining_table('Arco', P, (cx, cy, 0), rot_z=90, L=3.4, Wd=1.25)
    for i in range(5):
        y = cy - 1.36 + i * 0.68
        F.dining_chair(f'ChL{i}', P, (cx - 0.82, y, 0), rot_z=-90, fabric=P['velvet_taupe'])
        F.dining_chair(f'ChR{i}', P, (cx + 0.82, y, 0), rot_z=90, fabric=P['velvet_taupe'])
    F.dining_chair('ChH1', P, (cx, cy - 1.95, 0), rot_z=0, fabric=P['cognac'])
    F.dining_chair('ChH2', P, (cx, cy + 1.95, 0), rot_z=180, fabric=P['cognac'])
    F.pendant_cluster('Pendants', P, (cx, cy, H - 0.1), n=7, drop=1.4)
    for i in range(7):
        e = (i - 3) * 0.45
        F.vase(f'Cand{i}', P, (cx + 0.0, cy + e * 0.9, 0.76), 'gold' if i % 2 else 'amber', 0.18 + 0.06 * (i % 3))
    F.sideboard('Vittoria', P, (0.27, cy, 0), rot_z=-90, L=2.6)
    F.wall_art('ArtSeasons', P, (0.04, cy, 2.3), rot_z=-90, size=(2.4, 1.2), art='The Four Seasons')
    F.vase('SB1', P, (0.27, cy - 0.9, 0.78), 'ceramic', 0.45)
    F.sculpture('Ribbon', P, (0.6, 0.6, 0), kind='ribbon')
    F.plant('Olive', P, (0.6, D - 0.6, 0), 1.9)
    F.wall_art('ArtTide', P, (cx, D - 0.02, 2.2), rot_z=180, size=(1.6, 1.0), art='Tide and Ember')
    downlights([(cx - 1.2, 1.0), (cx + 1.2, 1.0), (cx - 1.2, D - 1.0), (cx + 1.2, D - 1.0)], H - 0.22, 25, P)
    return dict(still=((W - 0.45, 0.5, 1.5), (cx - 0.8, cy + 1.2, 0.9), 18),
                pano=((cx + 0.2, cy - 2.6, 1.55), (cx, D, 1.5)), exposure=-0.1)


@reg
def g_kitchen():
    """Show kitchen (grid 02-03 / C-D): walnut + Calacatta waterfall island, gold stools."""
    P = lib.palette()
    W, D, H = 5.2, 6.0, 3.6
    day(25, 160)
    room(W, D, H, P, windows=[dict(wall='S', c=W / 2 + 0.6, w=2.6, sill=0.95, head=H - 0.4, mullions=1)])
    exterior(W, D, P, palms=[(W / 2, -6, 7)])
    # tall walnut cabinetry wall (W) with integrated appliances + lit niche
    for i in range(6):
        y = 0.6 + i * 0.8
        box(f'Tall{i}', (0.62, 0.78, 2.6), (0.31, y + 0.4, 0), P['walnut'], bev=0.004)
        box(f'Pull{i}', (0.02, 0.02, 1.2), (0.63, y + 0.72, 0.8), P['brass'])
    box('Niche', (0.4, 1.4, 0.9), (0.42, 3.4, 1.2), P['stone'])
    box('NicheLED', (0.3, 1.36, 0.01), (0.45, 3.4, 2.08), P['led'])
    # back counter (N) with full-height slab splash + floating shelf
    box('BackBase', (W - 1.3, 0.62, 0.86), (W / 2 + 0.55, D - 0.31, 0.04), P['walnut'], bev=0.004)
    box('BackTop', (W - 1.3, 0.64, 0.04), (W / 2 + 0.55, D - 0.32, 0.9), P['stone'])
    box('Splash', (W - 1.3, 0.03, 1.6), (W / 2 + 0.55, D - 0.015, 0.94), P['stone'])
    box('Hood', (1.2, 0.5, 0.9), (W / 2 + 0.8, D - 0.25, 2.3), P['brass'], bev=0.01)
    box('Hob', (0.9, 0.5, 0.01), (W / 2 + 0.8, D - 0.32, 0.94), P['black'])
    box('Shelf', (1.4, 0.28, 0.04), (W - 1.0, D - 0.14, 1.85), P['walnut'])
    box('ShelfLED', (1.36, 0.01, 0.01), (W - 1.0, D - 0.26, 1.84), P['led'])
    for i, k in enumerate(('amber', 'ceramic', 'gold')):
        F.vase(f'SV{i}', P, (W - 1.5 + i * 0.45, D - 0.14, 1.89), k, 0.22 + 0.06 * i)
    F.kitchen_island('Island', P, (W / 2 + 0.4, D / 2 - 0.1, 0), rot_z=90, L=3.4, d=1.3)
    for i in range(4):
        F.bar_stool(f'Stool{i}', P, (W / 2 + 1.35, D / 2 - 1.2 + i * 0.75, 0), rot_z=90)
    F.pendant_cluster('IslandPend', P, (W / 2 + 0.4, D / 2 - 0.1, H - 0.05), n=3, drop=1.1)
    o = F.pendant_cluster
    F.vase('Bowl', P, (W / 2 + 0.3, D / 2 + 0.6, 0.94), 'gold', 0.14)
    F.books('CookBooks', P, (W / 2 + 0.4, D / 2 - 1.1, 0.94), n=3)
    F.plant('Olive', P, (W - 0.5, D - 1.2, 0), 1.6)
    downlights([(1.4, 1.2), (1.4, D - 1.2), (W - 1.0, 1.2), (W - 1.0, D - 1.4)], H - 0.22, 25, P)
    return dict(still=((W - 0.4, 0.45, 1.6), (1.0, D - 1.0, 1.0), 18),
                pano=((W / 2 + 1.8, 1.2, 1.6), (0, D / 2, 1.5)), exposure=-0.1)


@reg
def g_family_living():
    """Family living (grid 04-05 / D-E): low sectional, fluted walnut media wall, garden glazing."""
    P = lib.palette()
    W, D, H = 6.4, 5.2, 3.8
    day(22, 250)
    room(W, D, H, P, walls={'N': P['walnut']},
         windows=[dict(wall='E', c=D / 2, w=D - 1.0, sill=0, head=H - 0.35, mullions=2),
                  dict(wall='S', c=W - 1.6, w=2.6, sill=0, head=H - 0.35, mullions=1)])
    exterior(W, D, P, palms=[(W + 4, D / 2, 7), (W + 2, -4, 6.5), (2, -6, 7)])
    F.tv_wall('Media', P, (W / 2 - 0.3, D - 0.05, 0), rot_z=180, L=4.6, h=H - 0.22)
    F.rug('Rug', P, (W / 2 - 0.2, D / 2 - 0.3, 0), size=(4.0, 3.0), mat=P['rug'])
    F.sectional_sofa('Lino', P, (W / 2 - 2.1, 0.45, 0), rot_z=0, L=3.8, L2=1.6, fabric=P['linen'])
    F.plinth_coffee_table('Emperador', P, (W / 2 - 0.1, D / 2 - 0.2, 0), size=(1.4, 0.85), mat=P['walnut'])
    F.books('Books', P, (W / 2 - 0.3, D / 2 - 0.2, 0.36), n=3)
    F.vase('V', P, (W / 2 + 0.25, D / 2 - 0.1, 0.36), 'amber', 0.3)
    F.lounge_chair('Haven', P, (W - 1.4, D / 2 + 0.2, 0), rot_z=120, fabric=P['cognac'], style='club')
    F.side_table('Drum', P, (W - 1.3, D / 2 - 0.7, 0), mat=P['travertine'] if 'travertine' in P else P['trav'], kind='drum')
    F.floor_lamp('Lamp', P, (0.4, 0.4, 0))
    F.sculpture('Balloon', P, (0.5, D - 0.6, 0), kind='balloon', scale=0.9)
    F.wall_art('ArtObs', P, (0.04, D / 2 - 0.3, 2.0), rot_z=-90, size=(1.4, 1.4), art='The Obsidian Rift')
    downlights([(1.2, 1.0), (W - 1.2, 1.0), (1.2, D - 1.4), (W - 1.2, D - 1.4)], H - 0.22, 22, P)
    return dict(still=((W - 0.4, 0.4, 1.35), (1.4, D - 0.8, 1.2), 17),
                pano=((W / 2 + 0.6, D / 2 - 0.5, 1.5), (W / 2, D, 1.4)), exposure=-0.15)


@reg
def g_grand_foyer():
    """Main entrance foyer: double-height void, floating marble stair, statement chandelier."""
    P = lib.palette()
    W, D, H = 5.4, 7.0, 7.2
    day(40, 120)
    room(W, D, H, P, walls={'E': P['trav'], 'W': P['trav']},
         windows=[dict(wall='S', c=W / 2, w=2.4, sill=0, head=3.6, mullions=1),
                  dict(wall='N', c=W / 2, w=W - 1.0, sill=4.0, head=H - 0.4, mullions=3)])
    exterior(W, D, P, palms=[(W / 2 - 3, -5, 7), (W / 2 + 3, -5, 7)])
    # entrance door: bronze pivot door in S opening
    box('PivotDoor', (1.2, 0.08, 3.5), (W / 2 - 0.5, 0.05, 0.02), P['frame'], bev=0.005)
    box('DoorPull', (0.04, 0.06, 1.4), (W / 2 - 1.0, 0.12, 0.8), P['gold'])
    # floating cantilever stair along W wall rising to N gallery at 3.6m
    n = 20
    for i in range(n):
        y = 1.2 + i * 0.27
        if y > D - 0.4:
            break
        box(f'Tread{i}', (1.3, 0.3, 0.06), (0.65, y, 0.18 * (i + 1) - 0.06), P['stone'], bev=0.004)
        box(f'TLED{i}', (1.3, 0.01, 0.008), (0.65, y + 0.12, 0.18 * (i + 1) - 0.07), P['led_soft'])
    box('Balustrade', (0.02, D - 1.4, 1.0), (1.32, D / 2 + 0.5, 0.25), P['glass'])
    # gallery bridge at 3.6m along N with glass balustrade
    box('Gallery', (W, 1.6, 0.35), (W / 2, D - 0.8, 3.6), P['ceiling'])
    box('GalleryEdge', (W, 0.05, 0.36), (W / 2, D - 1.6, 3.6), P['gold'])
    box('GalleryGlass', (W - 1.3, 0.02, 1.05), (W / 2 + 0.65, D - 1.62, 3.95), P['glass'])
    box('GalleryFloor', (W, 1.6, 0.02), (W / 2, D - 0.8, 3.95), P['floor'])
    # centre: round onyx-topped drum table + balloon sculpture + flowers
    F.rug('Inlay', P, (W / 2 + 0.3, D / 2 - 0.6, 0), size=(3.0, 3.0), round_=True, mat=P['floor_dark'])
    cyl('CentreTable', 0.65, 0.78, (W / 2 + 0.3, D / 2 - 0.6, 0), P['walnut'], 64, bev=0.01)
    cyl('CentreTop', 0.72, 0.04, (W / 2 + 0.3, D / 2 - 0.6, 0.78), P['onyx'], 64, bev=0.006)
    F.sculpture('Balloon', P, (W / 2 + 0.3, D / 2 - 0.6, 0.82), kind='ribbon', scale=0.8)
    F.ring_chandelier('Chandelier', P, (W / 2 + 0.3, D / 2 - 0.6, H - 2.0), R=1.3, rings=3)
    F.console('Breccia', P, (W - 0.25, 1.8, 0), rot_z=90, L=1.6, style='breccia')
    F.wall_art('Mirror', P, (W - 0.04, 1.8, 2.3), rot_z=90, size=(1.0, 1.3), art='Echoes in the Embers')
    F.bench('Loaf', P, (W - 0.45, D / 2 + 0.6, 0), rot_z=90, L=1.5)
    F.plant('Olive1', P, (W - 0.55, D - 2.2, 0), 2.2)
    F.plant('Olive2', P, (0.6, 0.6, 0), 1.9)
    downlights([(W - 1.0, 1.0), (W - 1.0, 3.0), (2.0, 1.0)], 3.58, 30, P)
    return dict(still=((W - 0.5, 0.45, 1.5), (1.4, D - 1.5, 2.8), 16),
                pano=((W / 2 + 1.0, 1.8, 1.6), (W / 2, D, 2.0)), exposure=-0.1)

# ==================================================================== FIRST

@reg
def f_master_bedroom():
    """Master bedroom (grid 04-06 / B-C): channel-tufted bed, Jerome Buro nightstands, balcony glazing."""
    P = lib.palette()
    W, D, H = 6.6, 5.6, 3.5
    day(10, 280, sky=0.25, sun_e=3.5)  # golden hour
    room(W, D, H, P, walls={'S': P['walnut']}, floor_mat=P['oak'],
         windows=[dict(wall='E', c=D / 2, w=D - 1.2, sill=0, head=H - 0.35, mullions=2),
                  dict(wall='N', c=W - 1.6, w=2.4, sill=0, head=H - 0.35, mullions=1)])
    exterior(W, D, P, pool=(W + 3, -2, W + 8, D + 3), palms=[(W + 10, D / 2, 7.5), (W + 2, D + 5, 7)])
    bx = W / 2 - 0.4
    F.rug('Rug', P, (bx, 1.9, 0), size=(3.6, 3.2), mat=P['rug'])
    F.bed('KingBed', P, (bx, 0.12, 0), W=2.0, L=2.2, headboard=P['velvet_taupe'], throw=P['cognac'])
    F.nightstand('NS1', P, (bx - 1.65, 0.3, 0))
    F.nightstand('NS2', P, (bx + 1.65, 0.3, 0))
    for s, x in ((1, bx - 1.65), (2, bx + 1.65)):
        F.pendant_cluster(f'BedPend{s}', P, (x, 0.35, H - 0.05), n=1, drop=1.85)
        F.vase(f'NV{s}', P, (x + 0.15, 0.3, 0.6), 'amber', 0.25)
    F.wall_art('ArtSerene', P, (bx, 0.02, 2.55), size=(2.6, 0.8), art='Serene Tides', frame=False)
    F.bench('Loaf', P, (bx, 2.65, 0), L=1.7)
    # lounge corner by the glazing
    F.lounge_chair('Looma1', P, (W - 0.9, 0.9, 0), rot_z=45)
    F.lounge_chair('Looma2', P, (W - 0.9, 2.7, 0), rot_z=135)
    F.nesting_tables('Lagoon', P, (W - 1.65, 1.8, 0))
    F.floor_lamp('Lamp', P, (W - 0.4, 1.8, 0))
    F.sideboard('Dresser', P, (0.27, D / 2 + 0.6, 0), rot_z=-90, L=2.0, top=P['stone'])
    F.wall_art('ArtBot', P, (0.04, D / 2 + 0.6, 2.0), rot_z=-90, size=(1.2, 1.2), art='Midnight Botanica')
    F.plant('Olive', P, (0.55, D - 0.5, 0), 1.7)
    downlights([(1.0, 1.0), (W - 1.0, 1.0), (1.0, D - 1.0)], H - 0.22, 15, P)
    return dict(still=((bx + 1.5, D - 0.35, 1.5), (bx - 0.4, 0.6, 0.9), 18),
                pano=((bx + 0.6, 3.3, 1.55), (bx, 0, 1.4)), exposure=0.1)


@reg
def f_master_bath():
    """Master bath: book-matched Calacatta, sculptural freestanding tub, twin Savona vanity."""
    P = lib.palette()
    W, D, H = 4.6, 4.2, 3.3
    day(30, 70)
    room(W, D, H, P, walls={k: P['stone'] for k in 'NSEW'}, floor_mat=P['floor_dark'],
         windows=[dict(wall='N', c=W / 2 + 0.8, w=2.0, sill=0, head=H - 0.35, mullions=1)])
    exterior(W, D, P, palms=[(W / 2, D + 5, 7)])
    tub = lib.lathe('Tub', [(0.0, 0.0), (0.42, 0.0), (0.5, 0.25), (0.52, 0.58), (0.47, 0.6), (0.44, 0.15), (0.0, 0.12)],
                    (W / 2 + 0.8, D - 1.1, 0), P['porcelain'])
    tub.scale = (1.7, 0.95, 1)
    box('TubWater', (1.4, 0.7, 0.01), (W / 2 + 0.8, D - 1.1, 0.48), P['water'])
    lib.cyl('TubFiller', 0.025, 1.0, (W / 2 + 0.8 + 1.0, D - 1.1, 0), P['gold'], 16)
    F.vanity('Savona', P, (W / 2, 0.3, 0), L=2.6)
    for s in (-1, 1):
        lib.torus(f'MirrorRing{s}', 0.45, 0.02, (W / 2 + s * 0.65, 0.03, 1.75), P['gold'], rot=(math.radians(90), 0, 0))
        lib.cyl(f'Mirror{s}', 0.44, 0.01, (W / 2 + s * 0.65, 0.04, 1.75), P['mirror'], 64, rot=(math.radians(-90), 0, 0))
        lib.cyl(f'MirrorGlow{s}', 0.47, 0.005, (W / 2 + s * 0.65, 0.025, 1.75), P['led'], 64, rot=(math.radians(-90), 0, 0))
    # walk-in shower glass + rain head
    box('ShowerGlass', (0.02, 1.6, 2.2), (1.4, D - 0.8, 0), P['glass'])
    lib.cyl('RainHead', 0.2, 0.01, (0.7, D - 0.8, H - 0.3), P['gold'], 48)
    box('Bench', (1.3, 0.4, 0.45), (0.7, D - 0.2, 0), P['floor_dark'], bev=0.005)
    F.vase('Orchid', P, (W / 2 + 0.05, 0.25, 0.9), 'ceramic', 0.3)
    F.side_table('Stool', P, (W / 2 + 0.8 - 1.2, D - 1.1, 0), mat=P['onyx'], kind='drum')
    F.plant('Olive', P, (W - 0.5, 0.6, 0), 1.6)
    downlights([(W / 2, 1.0), (W / 2 + 0.8, D - 1.1), (0.7, D - 0.8)], H - 0.22, 18, P)
    return dict(still=((0.35, 0.5, 1.5), (W / 2 + 1.1, D - 1.0, 0.9), 18),
                pano=((W / 2 - 0.4, D / 2 - 0.2, 1.55), (W / 2, D, 1.4)), exposure=-0.2)


@reg
def f_master_closet():
    """His & hers walk-in closet: bronze-glass wardrobes, lit shelving, onyx display island."""
    P = lib.palette()
    W, D, H = 5.0, 4.0, 3.3
    night()
    room(W, D, H, P, floor_mat=P['oak'], cove=True)
    import random
    rnd = random.Random(7)
    cloth = [P['boucle'], P['velvet_em'], P['velvet_blue'], P['linen'], P['cognac'], P['black'], P['velvet_taupe']]
    for side, y0, rz in (('S', 0.0, 0), ('N', D, 180)):
        for i in range(5):
            x = 0.6 + i * 0.95
            yy = 0.32 if side == 'S' else D - 0.32
            box(f'Ward{side}{i}', (0.92, 0.62, 2.7), (x, yy, 0), P['walnut'], bev=0.004)
            box(f'WardGlass{side}{i}', (0.86, 0.02, 2.5), (x, yy + (0.32 if side == 'S' else -0.32), 0.1), P['bronze_glass'])
            box(f'WardLED{side}{i}', (0.84, 0.3, 0.01), (x, yy, 2.55), P['led'])
            if i % 2 == 0:
                for k in range(9):
                    c = rnd.choice(cloth)
                    box(f'Gar{side}{i}{k}', (0.03, 0.5, 1.1 + rnd.random() * 0.3),
                        (x - 0.38 + k * 0.095, yy, 2.4 - 1.25 - rnd.random() * 0.2), c)
            else:
                for k in range(5):
                    box(f'Shelf{side}{i}{k}', (0.84, 0.5, 0.02), (x, yy, 0.25 + k * 0.48), P['walnut'])
                    box(f'ShelfLED{side}{i}{k}', (0.84, 0.01, 0.006), (x, yy + (0.24 if side == 'S' else -0.24), 0.24 + k * 0.48), P['led'])
                    for b in range(3):
                        F.vase(f'Bag{side}{i}{k}{b}', P, (x - 0.25 + b * 0.25, yy, 0.27 + k * 0.48),
                               rnd.choice(['dark', 'gold', 'amber', 'ceramic']), 0.16)
    # island
    box('Island', (2.2, 1.0, 0.9), (W / 2, D / 2, 0), P['walnut'], bev=0.006)
    box('IslandTop', (2.3, 1.1, 0.05), (W / 2, D / 2, 0.9), P['onyx'], bev=0.004)
    box('IslandGlass', (2.0, 0.8, 0.02), (W / 2, D / 2, 0.955), P['glass'])
    for i in range(6):
        lib.cyl(f'Watch{i}', 0.04, 0.012, (W / 2 - 0.75 + i * 0.3, D / 2, 0.93), P['gold'], 24)
    F.ring_chandelier('Chand', P, (W / 2, D / 2, H - 0.6), R=0.6, rings=2)
    F.lounge_chair('Looma', P, (W - 0.55, D / 2, 0), rot_z=90)
    box('MirrorTall', (0.04, 1.0, 2.2), (0.03, D / 2, 0.1), P['mirror'])
    box('MirrorFrame', (0.05, 1.08, 2.28), (0.02, D / 2, 0.06), P['gold'])
    downlights([(1.2, D / 2), (W - 1.2, D / 2)], H - 0.22, 25, P)
    return dict(still=((W - 0.3, 0.75, 1.55), (0.8, D - 1.0, 1.0), 16),
                pano=((W / 2 + 0.9, D / 2 + 0.7, 1.55), (0, D / 2, 1.4)), exposure=0.1)


@reg
def f_family_room():
    """First-floor family room (4.25 x 4.27 per plan): intimate lounge, Datum daybed, reading wall."""
    P = lib.palette()
    W, D, H = 4.6, 4.3, 3.4
    day(35, 200)
    room(W, D, H, P, walls={'W': P['walnut']},
         windows=[dict(wall='N', c=W / 2, w=W - 1.0, sill=0, head=H - 0.35, mullions=2)])
    exterior(W, D, P, palms=[(W / 2 + 2, D + 6, 7)])
    # built-in bookcase wall (W)
    for r in range(5):
        box(f'BShelf{r}', (0.38, D - 0.8, 0.03), (0.2, D / 2, 0.4 + r * 0.55), P['walnut'])
        box(f'BLED{r}', (0.01, D - 0.8, 0.006), (0.38, D / 2, 0.39 + r * 0.55), P['led'])
        F.books(f'Bk{r}a', P, (0.2, D / 2 - 0.8 + (r % 2) * 0.4, 0.43 + r * 0.55), n=4)
        F.vase(f'BV{r}', P, (0.2, D / 2 + 0.7 - (r % 2) * 0.5, 0.43 + r * 0.55), ['gold', 'amber', 'ceramic'][r % 3], 0.25)
    F.rug('Rug', P, (W / 2 + 0.3, D / 2, 0), size=(2.6, 2.6), round_=True, mat=P['rug'])
    F.daybed('Datum', P, (W / 2 + 0.3, 0.75, 0), rot_z=0)
    F.lounge_chair('Sartor1', P, (W - 0.7, D / 2 + 0.6, 0), rot_z=135, fabric=P['velvet_em'], style='club')
    F.lounge_chair('Sartor2', P, (1.3, D / 2 + 0.7, 0), rot_z=-135, fabric=P['velvet_em'], style='club')
    F.plinth_coffee_table('Marbrex', P, (W / 2 + 0.3, D / 2 + 0.1, 0), size=(1.1, 0.75), mat=P['emerald_marble'], style='oval')
    F.vase('V', P, (W / 2 + 0.3, D / 2 + 0.1, 0.36), 'gold', 0.28)
    F.wall_art('ArtFour', P, (W / 2 + 0.3, 0.03, 2.1), size=(1.8, 1.0), art='Tide and Ember')
    F.floor_lamp('Lamp', P, (W - 0.4, 0.5, 0))
    F.ring_chandelier('Chand', P, (W / 2 + 0.3, D / 2, H - 0.7), R=0.7, rings=2)
    return dict(still=((W - 0.35, D - 0.4, 1.45), (1.2, 0.8, 1.0), 16),
                pano=((W / 2 + 0.3, D / 2 + 0.9, 1.5), (W / 2, 0, 1.4)), exposure=-0.1)


@reg
def f_ensuite_bedroom():
    """Ensuite guest/children bedroom: midnight-blue velvet, desk nook, balcony."""
    P = lib.palette()
    W, D, H = 4.8, 4.6, 3.3
    day(30, 100)
    room(W, D, H, P, walls={'S': P['velvet_blue']}, floor_mat=P['oak'],
         windows=[dict(wall='E', c=D / 2, w=D - 1.2, sill=0, head=H - 0.35, mullions=2)])
    exterior(W, D, P, palms=[(W + 5, D / 2, 7), (W + 3, -3, 6)])
    bx = W / 2 - 0.5
    F.rug('Rug', P, (bx, 1.8, 0), size=(3.0, 2.6), mat=P['rug'])
    F.bed('Bed', P, (bx, 0.1, 0), W=1.8, L=2.1, headboard=P['boucle'], throw=P['velvet_blue'])
    F.nightstand('NS1', P, (bx - 1.45, 0.3, 0))
    F.nightstand('NS2', P, (bx + 1.45, 0.3, 0))
    for s, x in ((1, bx - 1.45), (2, bx + 1.45)):
        F.pendant_cluster(f'BP{s}', P, (x, 0.35, H - 0.05), n=1, drop=1.7)
    F.wall_art('ArtBlue', P, (bx, 0.02, 2.4), size=(1.4, 0.9), art='Convergent Blue')
    F.desk('Desk', P, (1.2, D - 0.6, 0), rot_z=0)
    F.office_chair('Chair', P, (1.0, D - 1.3, 0), rot_z=180)
    F.wall_art('ArtStorm', P, (1.2, D - 0.02, 1.9), rot_z=180, size=(1.2, 0.8), art='Serene Tides')
    F.lounge_chair('Looma', P, (W - 0.8, D - 0.9, 0), rot_z=-135)
    F.plant('Olive', P, (W - 0.5, 0.5, 0), 1.6)
    downlights([(1.0, 1.0), (W - 1.0, D - 1.0)], H - 0.22, 15, P)
    return dict(still=((W - 0.4, D - 0.35, 1.45), (bx - 0.4, 0.5, 0.9), 18),
                pano=((bx + 0.8, 2.9, 1.5), (bx, 0, 1.4)), exposure=0.0)

# ================================================================= BASEMENT

@reg
def b_home_theater():
    """Home theatre (basement): acoustic walnut walls, star-field ceiling, leather recliners."""
    P = lib.palette()
    W, D, H = 5.2, 6.4, 3.2
    night(0.0)
    room(W, D, H, P, walls={k: P['acoustic'] for k in 'EW'} | {'S': P['black'], 'N': P['walnut']},
         floor_mat=P['rug_dark'], ceiling_mat=P['black'], cove=False)
    import random
    rnd = random.Random(3)
    star = lib.mat_emission('Star', (1, 0.95, 0.85), 60)
    for i in range(260):
        lib.sphere('Star', 0.006 + rnd.random() * 0.006, (rnd.random() * W, rnd.random() * D, H - 0.01), star, 6)
    # screen + glow
    sm = lib.mat_art('ScreenImg', [(0.02, 0.05, 0.12), (0.1, 0.25, 0.5), (0.85, 0.55, 0.3), (0.05, 0.08, 0.15)], kind='flow')
    _b = sm.node_tree.nodes['Principled BSDF']
    sm.node_tree.links.new(_b.inputs['Base Color'].links[0].from_socket, _b.inputs['Emission Color'])
    _b.inputs['Emission Strength'].default_value = 2.0
    plane('Screen', 4.0, 2.25, (W / 2, 0.1, 1.675), sm, rot=(math.radians(90), 0, 0))
    box('ScreenFrame', (4.12, 0.03, 2.37), (W / 2, 0.06, 0.49), P['black'])
    area_light('ScreenLight', (W / 2, 0.3, 1.65), (math.radians(-90), 0, 0), 3.8, 25, color=(0.5, 0.7, 1.0), size_y=2.1)
    # acoustic fins with LED wash
    for side, x in (('W', 0.06), ('E', W - 0.06)):
        for i in range(6):
            y = 1.2 + i * 0.85
            box(f'Fin{side}{i}', (0.12, 0.08, H - 0.4), (x, y, 0.2), P['walnut'])
            box(f'FinLED{side}{i}', (0.02, 0.02, H - 0.5), (x + (0.07 if side == 'W' else -0.07), y + 0.05, 0.25), P['led_soft'])
    # two rows of recliners on riser
    box('Riser', (W - 0.4, 2.2, 0.35), (W / 2, D - 1.2, 0), P['rug_dark'])
    box('RiserLED', (W - 0.4, 0.01, 0.01), (W / 2, D - 2.31, 0.34), P['led'])
    for row, (y, z) in enumerate(((2.9, 0.0), (D - 1.2, 0.35))):
        for i in range(4 if row == 0 else 3):
            n = 4 if row == 0 else 3
            x = W / 2 - (n - 1) * 0.5 + i * 1.0
            F.lounge_chair(f'Rec{row}{i}', P, (x, y, z), rot_z=180, fabric=P['brown_leather'], style='club')
    F.side_table('Bar', P, (0.6, D - 0.5, 0), mat=P['onyx'])
    for i, x in enumerate((0.9, W - 0.9)):
        point_light(f'Sconce{i}', (x, D - 0.2, 1.8), 6, 0.05)
    return dict(still=((W - 0.6, D - 0.35, 1.7), (W / 2 - 0.3, 0.3, 1.2), 16),
                pano=((W / 2 + 0.5, D - 1.3, 1.5), (W / 2, 0, 1.4)), exposure=0.6)


@reg
def b_games_lounge():
    """Basement play room reimagined as a games lounge & bar with VIP automotive gallery."""
    P = lib.palette()
    W, D, H = 6.6, 5.4, 3.2
    night()
    room(W, D, H, P, walls={'N': P['walnut'], 'W': P['floor_dark']}, floor_mat=P['oak'])
    # bar along W wall: backlit onyx front, brass footrail, glass shelves
    box('BarBody', (0.7, 3.2, 1.05), (1.6, D / 2, 0), P['onyx'], bev=0.006)
    box('BarTop', (0.8, 3.3, 0.05), (1.6, D / 2, 1.05), P['breccia'], bev=0.004)
    area_light('BarGlow', (1.98, D / 2, 0.5), (0, math.radians(90), 0), 0.8, 30, color=(1, 0.7, 0.4), size_y=3.0)
    lib.cyl('Footrail', 0.02, 3.2, (2.05, D / 2 - 1.6, 0.2), P['brass'], 16, rot=(math.radians(-90), 0, 0))
    for r in range(3):
        box(f'GlassShelf{r}', (0.32, 3.0, 0.02), (0.18, D / 2, 1.3 + r * 0.45), P['glass'])
        box(f'GSLED{r}', (0.01, 3.0, 0.006), (0.33, D / 2, 1.29 + r * 0.45), P['led'])
        for k in range(8):
            F.vase(f'Bottle{r}{k}', P, (0.18, D / 2 - 1.3 + k * 0.37, 1.32 + r * 0.45),
                   ['amber', 'dark', 'gold'][k % 3], 0.28)
    for i in range(3):
        F.bar_stool(f'Stool{i}', P, (2.35, D / 2 - 1.0 + i * 1.0, 0), rot_z=90)
    # billiard table
    tx, ty = W / 2 + 1.1, D / 2
    box('PoolBody', (1.5, 2.7, 0.62), (tx, ty, 0.12), P['walnut'], bev=0.01)
    box('PoolCloth', (1.3, 2.5, 0.02), (tx, ty, 0.745), P['velvet_blue'])
    box('PoolRail', (1.5, 2.7, 0.03), (tx, ty, 0.72), P['brown_leather'], bev=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('PoolLeg', (0.18, 0.18, 0.12), (tx + sx * 0.55, ty + sy * 1.1, 0), P['brass'])
    F.pendant_cluster('PoolPend', P, (tx, ty, H - 0.05), n=3, drop=1.25)
    import math as _m
    F.pendant_cluster
    # automotive gallery: wall-mounted scale-model car frames (VIP 'Automotive Gallery')
    for i in range(4):
        x = 1.6 + i * 1.2
        box(f'CarFrame{i}', (1.0, 0.1, 0.6), (x, D - 0.06, 1.3), P['black'], bev=0.005)
        box(f'CarBack{i}', (0.92, 0.02, 0.52), (x, D - 0.115, 1.34), P['led_soft'])
        col = [P['velvet_em'], P['cognac'], P['steel'], P['gold']][i]
        box(f'Car{i}', (0.62, 0.06, 0.12), (x, D - 0.14, 1.45), col, bev=0.03)
        box(f'CarTop{i}', (0.32, 0.06, 0.08), (x - 0.03, D - 0.14, 1.56), col, bev=0.03)
    F.sectional_sofa('Lounge', P, (W - 1.3, 0.35, 0), rot_z=90, L=2.6, L2=0.0, fabric=P['velvet_taupe']) if False else None
    F.lounge_chair('Haven1', P, (W - 0.7, 1.0, 0), rot_z=135, fabric=P['cognac'], style='club')
    F.lounge_chair('Haven2', P, (W - 0.7, D - 1.3, 0), rot_z=45, fabric=P['cognac'], style='club')
    F.wall_art('ArtEmbers', P, (W / 2 + 1.1, 0.03, 1.9), size=(1.6, 1.0), art='Echoes in the Embers')
    downlights([(1.6, 1.0), (1.6, D - 1.0), (W - 0.8, D / 2)], H - 0.22, 20, P)
    return dict(still=((W - 0.35, 0.4, 1.6), (1.4, D - 1.0, 1.0), 17),
                pano=((W / 2 - 0.4, D / 2 - 0.9, 1.55), (0, D / 2, 1.4)), exposure=0.4)

# ===================================================================== ROOF

@reg
def r_roof_terrace():
    """Upper roof terrace at dusk: pergola lounge, fire pit, Cove loungers, skyline glow."""
    P = lib.palette()
    W, D, H = 10.0, 8.0, 3.0
    world_sky(3, 250, 0.9)
    sun(3, 250, 3.0, color=(1.0, 0.55, 0.3))
    box('Deck', (W, D, 0.05), (W / 2, D / 2, -0.05), P['oak'])
    box('Parapet', (W, 0.25, 1.1), (W / 2, -0.125, 0), P['trav'])
    box('ParapetGlass', (W, 0.02, 1.1), (W / 2, D + 0.01, 0), P['glass'])
    box('ParapetW', (0.25, D, 1.1), (-0.125, D / 2, 0), P['trav'])
    box('ParapetEglass', (0.02, D, 1.1), (W + 0.01, D / 2, 0), P['glass'])
    plane('Below', 300, 300, (W / 2, D / 2, -12), P['grass'])
    import random
    rnd = random.Random(11)
    for i in range(40):  # distant community villas with lit windows
        a = rnd.random() * 2 * math.pi
        r = 40 + rnd.random() * 80
        x, y = W / 2 + math.cos(a) * r, D / 2 + math.sin(a) * r
        h = 6 + rnd.random() * 6
        box('Villa', (10, 10, h), (x, y, -12), P['trav'])
        box('VillaWin', (6, 10.05, 1.5), (x, y, -12 + h * 0.5), P['led_soft'])
        lib.palm_tree(x + 7, y, -12 + 8, P) if i % 3 == 0 else None
    # pergola with linear LED
    for x in (1.0, 6.0):
        for y in (0.8, 5.2):
            box('Post', (0.15, 0.15, H), (x, y, 0), P['frame'])
    for i in range(17):
        box('Louvre', (5.3, 0.06, 0.18), (3.5, 0.8 + i * 0.275, H - 0.18), P['oak'])
    box('BeamLED', (5.0, 0.03, 0.02), (3.5, 3.0, H - 0.2), P['led'])
    F.rug('OutRug', P, (3.5, 3.0, 0), size=(4.4, 3.6), mat=P['rug'])
    F.sectional_sofa('OutSofa', P, (1.3, 1.0, 0), L=4.0, L2=2.6, fabric=P['linen'])
    # fire pit
    cyl('FirePit', 0.7, 0.4, (3.9, 3.3, 0), P['floor_dark'], 64, bev=0.01)
    cyl('FireGlass', 0.45, 0.03, (3.9, 3.3, 0.4), lib.mat_emission('Embers', (1, 0.4, 0.08), 12), 48)
    point_light('Fire', (3.9, 3.3, 0.7), 150, 0.3, color=(1, 0.5, 0.2))
    for i in range(3):
        F.outdoor_lounger(f'Cove{i}', P, (7.4 + i * 0.95, 4.6, 0), rot_z=180)
    F.side_table('Drum', P, (8.35, 3.3, 0), mat=P['trav'], kind='drum')
    for p in ((0.6, D - 0.6), (W - 0.6, 0.6), (6.5, 0.6)):
        F.plant(f'Olive{p}', P, (p[0], p[1], 0), 1.8)
    F.sculpture('Cellular', P, (W - 0.8, 1.0, 0), kind='cellular', scale=1.2)
    for i in range(10):
        point_light(f'Deck{i}', (0.3 + i * 1.05, 0.15, 0.25), 3, 0.03)
    return dict(still=((W - 0.4, D - 0.6, 1.7), (2.5, 1.5, 0.6), 18),
                pano=((5.2, 4.6, 1.6), (3.9, 0, 1.0)), exposure=0.3)
