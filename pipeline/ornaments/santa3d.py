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
    out.append(beard[13:]); out.append(beard[:13])  # two notes: lower half, upper half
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


def build_anim(finale=True):
    """Same rhythm as the 'build' loops: he comes apart at once, then every note brings one part back."""
    import random
    from mathutils import Vector
    P = parts(); P = [P[i] for i in (0, 2, 1, 3, 4, 5, 14, 20, 21, 18, 17, 16, 15, 19, 22, 6, 7, 8, 11, 9, 12, 10, 13, 23, 24, 25)]  # face early, hat last
    if finale:
        S.HOLD_S = 3.4
    notes, total = S.build_notes(); assert len(P) == len(notes), (len(P), len(notes))
    nf = int(round(total * S.FPS)); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, nf - 1
    S.setup_world_and_floor(); S.night_set(0, 6)
    rnd = random.Random(8); events = []; B = S.BURST_F
    gold = S.mat_simple("spark", (1.0, 0.7, 0.25), rough=0.3, emit=4); spm = S.make_sphere_mesh("sp", 0.06, 8, 6)
    bpy.context.view_layer.update(); arm = {}
    for k, (grp, (t, note)) in enumerate(zip(P, notes)):
        hit = int(round(t * S.FPS)); go = hit - 12
        pts = [o.matrix_world @ Vector(c) for o in grp for c in o.bound_box]
        lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
        c = (lo + hi) / 2; big = max(hi - lo); small = min(0.5, 1.15 / big) if big > 1 else 0.9; low = min(hi - lo) / 2 * small
        e = bpy.data.objects.new(f"grp{k}", None); sc.collection.objects.link(e); e.location = c
        for o in grp:
            o.location = Vector(o.location) - c; o.parent = e
        def key(f, loc=None, rot=None, scl=None):
            if loc is not None: e.location = loc; e.keyframe_insert("location", frame=f)
            if rot is not None: e.rotation_euler = Euler(rot); e.keyframe_insert("rotation_euler", frame=f)
            if scl is not None: e.scale = (scl,) * 3; e.keyframe_insert("scale", frame=f)
        key(0, c, (0, 0, 0), 1); key(B, c, (0, 0, 0), 1)
        # thrown out in a ring around the spot where he stands, resting on the snow
        a = 2.4 * k + rnd.uniform(-.2, .2); rr = 1.6 + 2.0 * ((k * 7) % 26) / 26
        land = Vector((rr * 1.0 * math.cos(a), -0.6 + rr * 0.95 * math.sin(a), max(0.25, low)))
        top = max(c.z, 3) + rnd.uniform(0.8, 2.6); lf = B + rnd.randint(20, 27); rot = (rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 1.4), rnd.uniform(-2, 2))
        for i in range(1, 9):
            u = i / 8; z = (1 - u) ** 2 * c.z + 2 * u * (1 - u) * (top + 2) + u * u * land.z
            key(B + (lf - B) * u, Vector((c.x + (land.x - c.x) * u, c.y + (land.y - c.y) * u, z)), [r * u for r in rot], 1 + (small - 1) * u)
        key(lf + 3, land + Vector((0, 0, .28)), rot); key(lf + 6, land, rot, small)
        key(max(go, lf + 7), land, rot, small)
        s0 = max(go, lf + 7)
        for i in range(1, 7):
            u = i / 6; q = u * u * (3 - 2 * u)
            key(s0 + (hit - s0) * u, land.lerp(c, q) + Vector((0, -2.2 * math.sin(math.pi * u), 1.0 * math.sin(math.pi * u))), [r * (1 - q) for r in rot], small + (1 - small) * q)
        if k in (18, 20, 22):
            arm[k] = (e, c.copy())
        key(hit, scl=1); key(hit + 2, scl=1.14); key(hit + 5, scl=.97); key(hit + 8, scl=1)
        events.append({"frame": hit, "t": t, "note": note, "x": c.x, "z": c.z, "style": "part"})
        for s_ in range(10):
            b = s_ / 10 * 6.283; far = rnd.uniform(1.2, 2.0); sp = S.mesh_obj("spark", spm, (c.x, -2.6, c.z), gold)
            for f, hid in ((0, True), (hit, False), (hit + 10, True)):
                sp.hide_render = hid; sp.keyframe_insert("hide_render", frame=f)
            sp.keyframe_insert("location", frame=hit); sp.scale = (1.6,) * 3; sp.keyframe_insert("scale", frame=hit)
            sp.location = (c.x + far * math.cos(b), -2.7, c.z + far * math.sin(b)); sp.scale = (.2,) * 3
            sp.keyframe_insert("location", frame=hit + 10); sp.keyframe_insert("scale", frame=hit + 10)
    if finale:  # he waves, fireworks open above the trees; all calm again before the loop point
        from mathutils import Matrix
        last = events[-1]["frame"]; piv = Vector((1.25, 0, 5.1)); f0, f1 = last + 12, nf - 6
        for e, c in arm.values():
            for f in range(f0, f1 + 1, 2):
                u = (f - f0) / (f1 - f0); th = 0.2 * math.sin(u * 4 * 2 * math.pi) * min(1, 6 * u, 6 * (1 - u))
                e.location = piv + Matrix.Rotation(th, 3, "Y") @ (c - piv); e.rotation_euler = Euler((0, th, 0))
                e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)
        cols = [(1.0, 0.45, 0.04), (1.0, 0.04, 0.05), (0.05, 0.75, 0.15), (1.0, 0.6, 0.15)]
        dot = S.make_sphere_mesh("fw", 0.1, 8, 6); FW = ((0, -4.6, 15.5), (9, 4.8, 17), (20, 0.4, 18.5), (32, -5.2, 18), (42, 5.0, 14.8), (54, -1.5, 16.5))
        for j, (df, fx, fz) in enumerate(FW):
            m = S.mat_simple(f"fw{j % 4}", cols[j % 4], emit=1.8); h = last + df
            for ring0, n in ((3.1, 26), (2.3, 20), (1.4, 14), (0.7, 7)):
                for i in range(n):
                    b = i / n * 2 * math.pi + j + ring0 + rnd.uniform(-.09, .09); ring = ring0 * rnd.uniform(.9, 1.1); sp = S.mesh_obj("fw", dot, (fx, 13, fz), m)
                    for f, hid in ((0, True), (h, False), (h + 27, True)):
                        sp.hide_render = hid; sp.keyframe_insert("hide_render", frame=f)
                    for f, q, z in ((h, 0.05, 1.0), (h + 5, .62, 1.3), (h + 12, .9, 1.0), (h + 27, 1.0, 0.05)):
                        sp.location = (fx + ring * q * math.cos(b), 13, fz + ring * q * math.sin(b) - 0.0016 * (f - h) ** 2)
                        sp.scale = (z,) * 3; sp.keyframe_insert("location", frame=f); sp.keyframe_insert("scale", frame=f)
        santa_fw = [(last + d) / S.FPS for d, _, _ in FW]; events[-1]["fireworks"] = santa_fw
    S._snow(nf, rnd)
    for o in bpy.data.objects:
        for fc in S._fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
    return events, nf, 10.7, 3.6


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
