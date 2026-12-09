"""Render driver.

usage: python render.py <room> <still|pano|both> [samples] [outdir] [scale]
"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import lib
import rooms

room = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else 'still'
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 96
out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(__file__), 'renders')
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
os.makedirs(out, exist_ok=True)

lib.reset()
spec = rooms.ROOMS[room]()
sc = bpy.context.scene

if spec.get('exposure') is not None:
    sc.view_settings.exposure = spec['exposure']


def go(kind):
    t = time.time()
    if kind == 'still':
        loc, tgt, lens = spec['still']
        lib.setup_render(samples, (int(1920 * scale), int(1080 * scale)))
        cam = lib.camera('CamStill', loc, tgt, lens=lens, shift_y=spec.get('shift', 0.0))
    else:
        loc, tgt = spec['pano']
        lib.setup_render(max(32, int(samples * 0.75)), (int(4096 * scale), int(2048 * scale)))
        cam = lib.camera('CamPano', loc, tgt, pano=True)
    if spec.get('exposure') is not None:
        sc.view_settings.exposure = spec['exposure']
    sc.camera = cam
    sc.render.filepath = os.path.join(out, f'{room}_{kind}.jpg')
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED {room} {kind} {time.time() - t:.0f}s -> {sc.render.filepath}', flush=True)


if mode in ('still', 'both'):
    go('still')
if mode in ('pano', 'both'):
    go('pano')
