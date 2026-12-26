"""Goat in Christmas clothes: profile picture / mascot. python goat.py out.png [samples]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, scene as S, santa3d as T
from mathutils import Euler


def goat():
    M = S.mat_simple
    fur = M("gfur", (.66, .47, .29), rough=.75); lite = M("glite", (.93, .87, .77), rough=.75); horn = M("horn", (.16, .10, .06), rough=.45); pink = M("gpink", (.85, .42, .38), rough=.55)
    red = M("coat", (.62, .012, .018), rough=.45); wf = M("fur", (.93, .93, .95), rough=.85); grn = M("scarf", (.01, .26, .08), rough=.7); gold = M("buckle", (1, .65, .15), rough=.2, metal=1)
    blk = M("boot", (.012, .012, .015), rough=.2, coat=1); wh = M("eyewhite", (.95, .95, .95), rough=.2, coat=1); hoof = M("hoof", (.10, .06, .04), rough=.35); iris = M("iris", (.55, .27, .03), rough=.2, coat=1)

    def ball(r, loc, m, sc=(1, 1, 1), rot=(0, 0, 0)):
        o = S.mesh_obj("p", S.make_sphere_mesh("p", r, 64, 32), loc, m); o.scale = sc; o.rotation_euler = Euler(rot); return o

    def lathe(prof, loc, m, rot=(0, 0, 0)):
        o = S.mesh_obj("p", T.lathe("p", prof, 96), loc, m); o.rotation_euler = Euler(rot); return o
    # coat, buttons, scarf
    lathe([(2.3, 1.5), (2.4, 2.3), (2.2, 3.4), (1.8, 4.3), (1.2, 5.0), (.7, 5.3)], (0, 0, 0), red)
    for z, y in ((3.9, -2.05), (3.0, -2.36)): ball(.17, (0, y, z), gold, (1, .5, 1))
    lathe([(.8, -.36), (1.32, -.3), (1.5, 0), (1.32, .3), (.8, .36)], (0, -.05, 5.05), grn)
    T.tube("sc", [(.75, -1.25, 5.0, .34), (.95, -1.75, 4.5, .36), (1.0, -2.1, 3.8, .36), (1.02, -2.3, 3.2, .34)], grn)
    for z in (3.95, 3.55): ball(.375, (1.0, -2.09 - (3.95 - z) * .3, z), wf, (1.03, 1.03, .22), (.25, 0, 0))
    # arms: one waves
    T.tube("arm", [(1.3, 0, 4.5, .6), (2.2, -.2, 4.1, .62), (2.9, -.5, 4.6, .55), (3.15, -.7, 5.3, .48)], red); ball(.56, (3.2, -.72, 5.5), wf, (1.05, 1.05, .5), (0, .15, 0))
    ball(.46, (3.28, -.76, 5.95), fur, (1, .9, 1.1))
    for s in (-1, 1): ball(.27, (3.32 + s * .19, -.8, 6.42), hoof, (.8, .85, 1.25), (0, s * .15, 0))
    T.tube("arm", [(-1.3, 0, 4.5, .6), (-2.3, -.1, 3.9, .62), (-2.7, -.4, 3.1, .55), (-2.7, -.7, 2.5, .5)], red)
    # head
    ball(1.5, (0, 0, 7.25), fur, (1, .93, 1.02)); ball(.98, (0, -.95, 6.55), lite, (1.05, .95, .82))
    nose = M("gnose", (.13, .055, .04), rough=.25, coat=1)
    ball(.17, (0, -1.87, 6.86), nose, (1.0, .5, .75))
    for s in (-1, 1): ball(.13, (s * .13, -1.85, 6.96), nose, (1.25, .5, .7), (0, s * .5, 0))
    T.tube("lip", [(0, -1.9, 6.8, .028), (0, -1.91, 6.6, .028), (0, -1.9, 6.42, .028)], hoof)
    T.tube("smile", [(-.62, -1.5, 6.62, .03), (-.5, -1.76, 6.42, .042), (0, -1.96, 6.22, .046), (.5, -1.76, 6.42, .042), (.62, -1.5, 6.62, .03)], hoof)
    ball(.19, (0, -1.79, 6.16), M("tongue", (.75, .12, .13), rough=.5), (1.15, .5, .8))
    # goatee
    for x, y, z, r in ((0, -1.5, 5.75, .34), (-.22, -1.4, 5.88, .27), (.22, -1.4, 5.88, .27), (0, -1.62, 5.4, .25), (.03, -1.7, 5.1, .16)): ball(r, (x, y, z), wf, (1, .8, 1.15))
    for s in (-1, 1):
        ball(.36, (s * .62, -1.17, 7.5), wh, (.95, .55, 1.15)); ball(.25, (s * .59, -1.33, 7.49), blk, (.95, .5, 1.15)); ball(.08, (s * .59 + .09, -1.46, 7.62), M("glint", (1, 1, 1), emit=2)); ball(.04, (s * .59 - .08, -1.46, 7.38), M("glint", (1, 1, 1), emit=2))
        ball(.27, (s * .64, -1.12, 8.1), hoof, (.95, .4, .2), (0, s * .16, 0)); ball(.27, (s * 1.08, -.98, 6.98), M("rosy", (.85, .22, .18), rough=.5), (.95, .45, .75))
        # ears: long, sideways, a little drooping, pink inside
        ball(.62, (s * 1.95, .05, 7.25), fur, (1.35, .42, .62), (0, s * .38, 0)); ball(.5, (s * 1.98, -.17, 7.24), pink, (1.2, .3, .46), (0, s * .38, 0))
        # horns: sweep out from under the hat, ringed
        P = [(s * .95, .1, 8.35, .36), (s * 1.45, .15, 9.0, .33), (s * 1.95, .25, 9.65, .27), (s * 2.55, .35, 9.9, .19), (s * 3.0, .4, 9.7, .07)]
        T.tube("horn", P, horn)
    # Santa hat
    lathe([(1.0, -.27), (1.28, -.21), (1.38, 0), (1.28, .21), (1.0, .27)], (0, -.12, 8.5), wf, (-.1, 0, 0))
    T.tube("hat", [(0, -.05, 8.5, 1.16), (0, 0, 9.1, 1.0), (-.08, 0, 9.8, .7), (-.5, -.1, 10.3, .46), (-1.1, -.3, 10.25, .32), (-1.5, -.45, 9.8, .2)], red); ball(.36, (-1.58, -.5, 9.55), wf)
    # holly on the brim
    for s in (-1, 1): ball(.27, (.62 + s * .24, -1.42, 8.55), grn, (1.25, .35, .6), (0, s * -.5, 0))
    for x, z in ((.55, 8.5), (.7, 8.5), (.62, 8.64)): ball(.105, (x, -1.56, z), red)


if __name__ == "__main__":
    S.clear(); S.setup_world_and_floor(); S.night_set(0, 7); goat()
    S.setup_lights_camera(1.0, int(sys.argv[2]) if len(sys.argv) > 2 else 48); S.fit_camera(10.7, 3.6)
    sc = bpy.context.scene; cam = sc.camera; vh = 7.5; cam.location = (.2, -vh * 50 / 36 - 1.5, 7.35); cam.rotation_euler = Euler((math.pi / 2, 0, 0))
    sc.render.resolution_x = sc.render.resolution_y = 1080; sc.render.resolution_percentage = 100
    sc.frame_set(1); sc.render.filepath = os.path.abspath(sys.argv[1]); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
