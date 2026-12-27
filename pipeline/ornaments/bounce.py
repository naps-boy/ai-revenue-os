"""New format: a little party ball with a face bounces down floating glass bars, every bounce is one note of the tune."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import bmesh
from mathutils import Euler, Vector
import scene as S, santa3d as T

COL = {"G4": (.45, .05, .8), "A4": (.2, .1, .95), "B4": (.02, .35, .95), "C5": (.0, .6, .75), "D5": (.02, .65, .2), "E5": (.55, .75, .02), "F5": (1, .6, .02),
       "G5": (1, .3, .02), "A5": (.95, .06, .04), "C6": (1, .06, .35), "D6": (.8, .06, .75)}
DROP, R = 1.85, .66


def build_anim():
    mel, bpm = S.SONGS[S.SONG]; bpm *= .8; t, notes = 1.15, []
    for n, b in mel: notes.append((t, n)); t += b * 60 / bpm
    end = notes[-1][0]; nf = int((end + 3.6) * S.FPS); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, nf - 1
    S.setup_world_and_floor(); S.night_set(0, 7); rnd = random.Random(9); M = S.mat_simple; N = len(notes); top = (N - 2) * DROP + 5.5
    for o in [o for o in bpy.data.objects if o.name.startswith("bokeh")]: bpy.data.objects.remove(o)
    for n in sc.world.node_tree.nodes:
        if n.type == "VALTORGB": n.color_ramp.elements[0].color = (.12, .035, .22, 1); n.color_ramp.elements[1].color = (.012, .01, .075, 1)
    for i in range(130):  # coloured lights and stars all the way down
        c = rnd.choice(list(COL.values())); z = rnd.uniform(-2, top + 12)
        o = S.mesh_obj("li", S.make_sphere_mesh("li", rnd.choice((.1, .16, .26)), 12, 8), (rnd.uniform(-9, 9), rnd.uniform(7, 14), z), M("dl%d" % (hash(c) % 97), c, emit=rnd.choice((1.2, 1.2)))); o.visible_shadow = False
    def ev(o, path, f, v, i=None): setattr(o, path, v); o.keyframe_insert(path, frame=f)
    pos = [Vector(((-1) ** i * (1.4 + .3 * math.sin(i * 1.7)) * (1 if i < N - 1 else 0), 0, top - i * DROP)) for i in range(N)]
    pos[-1].z = 2.75
    spm = S.make_sphere_mesh("sp", .07, 8, 6); events = []
    for i, ((tt, n), p) in enumerate(zip(notes, pos)):
        f = int(round(tt * S.FPS)); c = COL[n]; events.append({"frame": f, "t": tt, "note": n, "x": p.x, "z": p.z, "style": "bounce"})
        glow = M(f"gl{n}", c, rough=.2, emit=1.5)
        if i < N - 1:
            pts = []
            for cx, a0 in ((.78, -90), (-.78, 90)): pts += [(cx + .1 * math.cos(math.radians(a0 + 18 * q)), .1 * math.sin(math.radians(a0 + 18 * q))) for q in range(11)]
            dim = M(f"bar{n}", tuple(.55 * k + .03 for k in c), rough=.12, coat=1); base = p + Vector((0, 0, -R - .17))
            nxt = pos[i + 1].x - p.x; til = max(-.2, min(.2, nxt * .09)); pair = []
            for nm, mt in (("bar", dim), ("barl", glow)):
                o = bpy.data.objects.new(nm, T.flat(nm, pts, mt, .42, .08)); sc.collection.objects.link(o); pair.append(o)
            for k, o in enumerate(pair):
                o.rotation_euler = Euler((math.pi / 2, til, 0))
                for ff, hid in ((0, k == 1), (f, k == 0), (f + 26, k == 1)): ev(o, "hide_render", ff, hid)  # lights up, then settles
                for df, dz in ((-1, 0), (2, -.3), (6, .1), (10, -.03), (14, 0)): ev(o, "location", f + df, base + Vector((0, 0, dz)))
        for s in range(12):
            a = s / 12 * 6.283 + rnd.random(); far = rnd.uniform(1.1, 1.9); o = S.mesh_obj("spark", spm, p, glow)
            for ff, hid in ((0, True), (f, False), (f + 13, True)): ev(o, "hide_render", ff, hid)
            q = p + Vector((0, -.5, -R)); ev(o, "location", f, q); ev(o, "scale", f, (1.5,) * 3); ev(o, "location", f + 13, q + Vector((far * math.cos(a), -.3, .75 * far * math.sin(a) + .35))); ev(o, "scale", f + 13, (.15,) * 3)
    # the hero
    root = bpy.data.objects.new("ball", None); sc.collection.objects.link(root); body = M("hero", (1.0, .52, .03), rough=.18, coat=1); blk = M("boot", (.012, .012, .015), rough=.2, coat=1); wh = M("eyewhite", (.95, .95, .95), rough=.2, coat=1)
    def put(o, sc_=(1, 1, 1), rot=(0, 0, 0)): o.scale = sc_; o.rotation_euler = Euler(rot); o.parent = root; return o
    put(S.mesh_obj("b", S.make_sphere_mesh("b", R, 64, 32), (0, 0, 0), body)); eyes = []
    for s in (-1, 1):
        eyes += [put(S.mesh_obj("e", S.make_sphere_mesh("e", .17, 32, 16), (s * .23, -.54, .13), wh), (1, .5, 1.25)), put(S.mesh_obj("e", S.make_sphere_mesh("e", .11, 24, 12), (s * .22, -.625, .12), blk), (1, .5, 1.25)), put(S.mesh_obj("e", S.make_sphere_mesh("e", .036, 12, 8), (s * .22 + .04, -.68, .19), M("glint", (1, 1, 1), emit=2)))]
        put(S.mesh_obj("c", S.make_sphere_mesh("c", .1, 16, 8), (s * .42, -.48, -.1), M("rosy", (.95, .16, .1), rough=.5)), (1, .4, .7))
    put(T.tube("sm", [(-.2, -.585, -.1, .016), (-.12, -.625, -.17, .02), (0, -.645, -.2, .02), (.12, -.625, -.17, .02), (.2, -.585, -.1, .016)], blk))
    mouth = put(S.mesh_obj("m", S.make_sphere_mesh("m", .12, 24, 12), (0, -.6, -.235), M("mouth", (.3, .01, .02), rough=.5)), (1.2, .4, .5))
    hat = put(S.mesh_obj("h", S.make_cone_mesh("h", .36, .03, .75), (.12, 0, .85), M("phat", (.75, .02, .3), rough=.35, coat=1)), rot=(0, .16, 0)); put(S.mesh_obj("h", S.make_sphere_mesh("h", .13, 16, 8), (.19, 0, 1.24), wh)); put(S.mesh_obj("h", T.lathe("h", [(.33, -.05), (.41, -.03), (.41, .04), (.33, .06)]), (.055, 0, .5), wh), rot=(0, .16, 0))
    fr = [e["frame"] for e in events]; path = {}
    g = 26.0
    segs = [(0, fr[0], pos[0] + Vector((0, 0, .5 * g * (fr[0] / S.FPS) ** 2 * .55)), pos[0])] + [(fr[i], fr[i + 1], pos[i], pos[i + 1]) for i in range(N - 1)]
    for a, b, p, q in segs:
        T_ = (b - a) / S.FPS
        for f in range(a, b + 1):
            u = (f - a) / max(1, b - a); h = (.62 + 2.3 * T_ * T_ if a else 0) * 4 * u * (1 - u); z = p.z + (q.z - p.z) * (u if a else u * u) + h
            path[f] = Vector((p.x + (q.x - p.x) * u, 0, z))
    for f in range(fr[-1], nf):  # happy little hops on the present
        u = (f - fr[-1]) / S.FPS; path[f] = pos[-1] + Vector((0, 0, .9 * abs(math.sin(math.pi * u * 1.9)) * math.exp(-.35 * u)))
    hits = set(fr)
    for f in range(nf):
        p = path[f]; near = min((abs(f - h) for h in fr), default=9); sq = max(0, 1 - near / 3) * .26 if f >= fr[0] - 2 else 0; vz = (path[min(nf - 1, f + 1)].z - path[max(0, f - 1)].z) * S.FPS / 2; st = min(.13, abs(vz) * .007) * (near > 2)
        root.location = p + Vector((0, 0, -R * sq)); root.scale = (1 + sq * .55 - st * .5, 1 + sq * .55 - st * .5, 1 - sq + st)
        vx = (path[min(nf - 1, f + 2)].x - path[max(0, f - 2)].x) * 7; root.rotation_euler = Euler((max(-.2, min(.2, vz * .012)), max(-.35, min(.35, vx * .05)), -max(-.5, min(.5, vx * .06))))
        for c_ in ("location", "scale", "rotation_euler"): root.keyframe_insert(c_, frame=f)
        mouth.scale = (1.15, .35, .12 + 1.0 * min(1, max(0, vz * .09) + max(0, 1 - near / 4))); mouth.keyframe_insert("scale", frame=f)
    # finish: a big present
    red, gold = M("g_red", (.62, .01, .03), rough=.3, coat=1), M("g_gold", (1, .62, .12), rough=.25, metal=1)
    def box(c, d, m):
        me = bpy.data.meshes.new("bx"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.07, segments=3, affect="EDGES"); bm.to_mesh(me); bm.free(); return S.mesh_obj("bx", me, c, m)
    box((0, 0, .95), (3.2, 2.6, 1.9), red); box((0, 0, 1.98), (3.45, 2.85, .3), red); box((0, 0, 1.0), (.5, 2.7, 1.95), gold); box((0, 0, 2.0), (.52, 2.92, .37), gold); box((0, 0, .95), (3.28, .5, 1.93), gold); box((0, 0, 2.0), (3.52, .52, .34), gold)
    before = set(bpy.data.objects); T.flying(fr[-1] + 2, nf - 1, rnd); S._snow(nf, rnd)
    for o in [o for o in bpy.data.objects if o not in before and o.name.startswith("emo") and o.parent is None and abs(o.location.x) < 1.5 and o.location.y < 0]: pass
    for o in bpy.data.objects:
        for fc in S._fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
    return events, nf, path, fr


def camera(path, nf, fr):
    cam = bpy.context.scene.camera; vh = 10.2; d = vh * 50 / 36; z = path[0].z; x = 0; zs = []
    import numpy as np
    raw = np.array([path[f].z for f in range(nf)]); k = np.hanning(61); k /= k.sum(); sm = np.convolve(np.pad(raw, 30, "edge"), k, "valid")
    for f in range(nf):
        cz = max(4.3, sm[f] - 1.4); cam.location = (0, -d - 1, cz + 1.0); cam.rotation_euler = Euler((math.pi / 2 - .07, 0, 0)); cam.keyframe_insert("location", frame=f)
    for n, e in (("key", 2600), ("fill", 1100), ("rim", 2200)):  # lights travel with the camera
        lo = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data == bpy.data.lights[n]); lo.data.energy = e; b = Vector(lo.location)
        for f in range(0, nf, 4): lo.location = b + Vector((0, 0, max(4.3, sm[f] - 1.4) - 5)); lo.keyframe_insert("location", frame=f)
