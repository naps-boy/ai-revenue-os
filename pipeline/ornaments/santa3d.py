"""Full 3D Santa (one solid part per note) - look test: python santa3d.py out.png [n_parts]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Euler
import scene as S


def lathe(name, prof, seg=64):
    vs, fs = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg; vs.append((r * math.cos(a), r * math.sin(a), z))
    for k in range(len(prof) - 1):
        for i in range(seg):
            j = (i + 1) % seg; fs.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    fs += [tuple(range(seg))[::-1], tuple((len(prof) - 1) * seg + i for i in range(seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    return me


def tube(name, pts, mat):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 10; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = 16
    for q, (x, y, z, r) in zip(sp.points, pts):
        q.co = (x, y, z, 1); q.radius = r
    o = bpy.data.objects.new(name, cu); cu.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o


def parts():
    M = S.mat_simple
    red = M("coat", (0.62, 0.012, 0.018), rough=0.45); fur = M("fur", (0.93, 0.93, 0.95), rough=0.85)
    blk = M("boot", (0.012, 0.012, 0.015), rough=0.2, coat=1); skin = M("skin3", (0.88, 0.50, 0.36), rough=0.45)
    gold = M("buckle", (1.0, 0.7, 0.2), rough=0.2, metal=1); green = M("mitt", (0.02, 0.25, 0.08), rough=0.6)
    rosy = M("rosy", (0.85, 0.22, 0.18), rough=0.5); white = M("eyewhite", (0.95, 0.95, 0.95), rough=0.2, coat=1)

    def ball(r, loc, m, sc=(1, 1, 1), rot=0):
        o = S.mesh_obj("p", S.make_sphere_mesh("p", r, 48, 24), loc, m); o.scale = sc; o.rotation_euler = Euler((0, rot, 0)); return o
    out = []
    for s in (-1, 1):
        out.append([ball(0.62, (s * 0.85, -0.25, 0.42), blk, (1, 1.45, 0.72)), S.mesh_obj("p", lathe("p", [(0.5, 0), (0.55, 0.8)]), (s * 0.85, 0, 0.5), blk)])
        out.append([ball(0.6, (s * 0.85, 0, 1.4), fur, (1.12, 1.12, 0.36))])
    out.append([S.mesh_obj("p", lathe("p", [(1.7, 1.9), (2.15, 2.1), (2.3, 2.9), (2.2, 3.7), (1.85, 4.6), (1.35, 5.4), (0.9, 5.9)]), (0, 0, 0), red)])
    out.append([S.mesh_obj("p", lathe("p", [(1.9, 1.62), (2.2, 1.7), (2.32, 1.95), (2.2, 2.2), (1.9, 2.28)]), (0, 0, 0), fur)])
    out.append([S.mesh_obj("p", lathe("p", [(2.2, 2.95), (2.36, 3.0), (2.36, 3.4), (2.2, 3.45)]), (0, 0, 0), blk)])
    bk = [S.mesh_obj("p", bpy.data.meshes.new("b"), (0, -2.4, 3.2), gold)]
    import bmesh
    bm = bmesh.new()
    for cx, cz, w, h in ((0, .33, .95, .16), (0, -.33, .95, .16), (-.4, 0, .16, .8), (.4, 0, .16, .8)):
        r = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, 0.16, h), verts=r["verts"]); bmesh.ops.translate(bm, vec=(cx, 0, cz), verts=r["verts"])
    bm.to_mesh(bk[0].data); bm.free(); out.append(bk)
    for s in (-1, 1):
        out.append([tube("arm", [(s * 1.2, 0, 5.2, .55), (s * 2.0, -.1, 4.9, .62), (s * 2.7, -.3, 5.2, .56), (s * 3.05, -.5, 5.9, .5)] if s > 0 else
                         [(s * 1.2, 0, 5.2, .55), (s * 2.2, -.1, 4.6, .62), (s * 2.65, -.5, 3.9, .56), (s * 2.6, -.9, 3.4, .5)], red)])
        e = (s * 3.1, -.52, 6.05) if s > 0 else (s * 2.58, -.95, 3.25)
        out.append([ball(0.58, e, fur, (1.05, 1.05, 0.5), s * 0.2)])
        h = (s * 3.2, -.6, 6.6) if s > 0 else (s * 2.55, -1.05, 2.75)
        out.append([ball(0.5, h, green, (1, .8, 1.1)), ball(0.2, (h[0] - s * .45, h[1] - .1, h[2]), green, (1, 1, 1.5), s * -.5)])
    out.append([ball(1.45, (0, -.1, 7.0), skin, (1, .95, .98)), ball(.26, (-1.42, -.1, 7.0), skin), ball(.26, (1.42, -.1, 7.0), skin)])
    beard = []
    for row, (z, n, w, y) in enumerate(((6.55, 7, 1.3, -.95), (6.1, 6, 1.12, -1.25), (5.65, 5, .85, -1.45), (5.2, 3, .48, -1.6), (4.85, 1, 0, -1.65))):
        for i in range(n):
            u = 0 if n == 1 else (i / (n - 1) * 2 - 1)
            beard.append(ball(.46 - row * .02, (u * w, y + .55 * u * u, z + (.32 * u * u if row < 2 else 0)), fur))
    out.append(beard)
    out.append([ball(.5, (s * .5, -1.62, 6.72), fur, (1.15, .55, .42), s * .3) for s in (-1, 1)])
    out.append([ball(.3, (0, -1.68, 7.05), rosy)])
    out[-2].append(ball(.24, (0, -1.72, 6.42), M('mouth', (0.45, 0.02, 0.03), rough=0.5), (1.2, .5, .7)))
    out.append([ball(.36, (s * .85, -1.12, 6.98), rosy, (1, .45, .75)) for s in (-1, 1)])
    for s in (-1, 1):
        out.append([ball(.29, (s * .5, -1.28, 7.45), white, (.9, .6, 1.15)), ball(.19, (s * .47, -1.4, 7.45), blk), ball(.06, (s * .47 + .06, -1.57, 7.54), M("glint", (1, 1, 1), emit=2))])
    out.append([ball(.3, (s * .54, -1.22, 7.93), fur, (1.0, .5, .34), s * .3) for s in (-1, 1)])
    out.append([S.mesh_obj("p", lathe("p", [(1.2, -.28), (1.5, -.22), (1.62, 0), (1.5, .22), (1.2, .28)]), (0, -.05, 8.2), fur)])
    out.append([tube("hat", [(0, 0, 8.2, 1.42), (0, 0, 8.9, 1.25), (.1, 0, 9.7, .85), (.7, -.1, 10.25, .55), (1.5, -.25, 10.1, .36), (2.0, -.35, 9.5, .22)], red)])
    out.append([ball(.42, (2.05, -.4, 9.2), fur)])
    return out


if __name__ == "__main__":
    S.clear(); S.setup_world_and_floor(); S.night_set(0, 6)
    P = parts(); n = int(sys.argv[2]) if len(sys.argv) > 2 else len(P)
    print("parts", len(P))
    for g in P[n:]:
        for o in g:
            o.hide_render = True
    import random
    S.setup_lights_camera(0.5, 24); S._snow(30, random.Random(3)); S.fit_camera(10.7, 3.6)
    sc = bpy.context.scene; sc.frame_set(1); sc.render.filepath = os.path.abspath(sys.argv[1]); sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
