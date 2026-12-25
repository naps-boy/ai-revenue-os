"""Five little 3D carolers (3 girls, 2 boys) sing and dance 'We Wish You a Merry Christmas' (audio: sing.py)."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import scene as S
import santa3d as T

FUR = (0.93, 0.93, 0.95); RED = (0.62, 0.012, 0.018); GREEN = (0.01, 0.28, 0.07); GOLD = (1.0, 0.62, 0.12)
#        name    girl  x     y    z    size skin                 hair                  coat                  trim  hair style
CAST = [("a", 1, -2.75, -.5, 0, 1.24, (0.27, 0.115, 0.055), (0.012, 0.008, 0.006), GREEN, FUR, "puffs"),
        ("b", 1, 0.0, -1.4, 0, 1.34, (0.42, 0.20, 0.105), (0.02, 0.011, 0.007), RED, FUR, "long"),
        ("c", 1, 2.75, -.5, 0, 1.24, (0.86, 0.50, 0.36), (0.45, 0.16, 0.03), (0.80, 0.76, 0.70), RED, "tails"),
        ("d", 0, -1.95, 2.3, 3.55, 1.24, (0.86, 0.52, 0.38), (0.11, 0.045, 0.015), RED, FUR, "short"),
        ("e", 0, 1.95, 2.3, 3.55, 1.24, (0.20, 0.085, 0.042), (0.012, 0.008, 0.006), GREEN, FUR, "short")]


def rig(name, girl, x, y, z, size, skin, hair, coat, trim, style):
    M = S.mat_simple; col = bpy.context.scene.collection
    sk = M(f"sk{name}", skin, rough=.45); hr = M(f"hr{name}", hair, rough=.6); ct = M(f"ct{name}", coat, rough=.5); tr = M(f"tr{name}", trim, rough=.8)
    blk = M("boot", (.012, .012, .015), rough=.2, coat=1); gold = M("buckle", GOLD, rough=.2, metal=1); wh = M("eyewhite", (.95, .95, .95), rough=.2, coat=1)
    hatc = {"a": RED, "b": RED, "c": GREEN, "d": GREEN, "e": RED}[name]; hat = M(f"ht{name}", hatc, rough=.5); fur = M("fur", FUR, rough=.85)

    def emp(n, loc, par=None):
        e = bpy.data.objects.new(f"{name}_{n}", None); col.objects.link(e); e.location = loc; e.parent = par; return e

    def put(o, par, loc=None, sc=None, rot=None):
        if loc is not None: o.location = loc
        if sc: o.scale = sc
        if rot: o.rotation_euler = Euler(rot)
        o.parent = par; return o

    def ball(r, par, loc, m, sc=(1, 1, 1), rot=(0, 0, 0)):
        return put(S.mesh_obj("p", S.make_sphere_mesh("p", r, 40, 20), loc, m), par, None, sc, rot)
    root = emp("root", (x, y, z)); root.scale = (size,) * 3; body = emp("body", (0, 0, 0), root); R = {"root": root, "body": body, "base": Vector((x, y, z))}
    for s, k in ((-1, "legL"), (1, "legR")):
        L = emp(k, (s * .3, 0, 1.2), body); R[k] = L
        put(T.tube("leg", [(0, 0, 0, .2), (0, 0, -.45, .19), (0, 0, -.85, .18)], M(f"lg{name}", (.9, .88, .86) if girl else (.03, .03, .05), rough=.6)), L)
        ball(.27, L, (0, -.1, -.98), blk, (1, 1.4, .8)); ball(.24, L, (0, 0, -.72), fur, (1.05, 1.05, .4))
    if girl:
        prof = [(.95, .95), (1.02, 1.02), (.8, 1.6), (.56, 2.15), (.46, 2.5), (.25, 2.72)]; hem = (.98, 1.0)
    else:
        prof = [(.62, 1.05), (.7, 1.12), (.68, 1.7), (.6, 2.2), (.47, 2.5), (.25, 2.72)]; hem = (.68, 1.1)
    put(S.mesh_obj("p", T.lathe("p", prof), (0, 0, 0), ct), body)
    r, h = hem; put(S.mesh_obj("p", T.lathe("p", [(r - .1, h - .13), (r + .08, h - .09), (r + .12, h), (r + .06, h + .1), (r - .1, h + .13)]), (0, 0, 0), tr), body)
    if not girl:
        put(S.mesh_obj("p", T.lathe("p", [(.66, 1.5), (.73, 1.52), (.72, 1.7), (.64, 1.72)]), (0, 0, 0), blk), body); ball(.13, body, (0, -.72, 1.61), gold, (1.2, .5, 1))
    for i in range(2):
        ball(.075, body, (0, (-.66 if girl else -.66) + i * .09, 1.95 + i * .27), gold)
    put(S.mesh_obj("p", T.lathe("p", [(.3, 2.55), (.46, 2.58), (.48, 2.68), (.4, 2.78), (.2, 2.8)]), (0, 0, 0), tr), body)
    for s, k in ((-1, "armL"), (1, "armR")):
        A = emp(k, (s * .42, 0, 2.38), body); R[k] = A
        put(T.tube("arm", [(0, 0, 0, .2), (0, -.02, -.4, .19), (0, -.03, -.78, .17)], ct), A)
        ball(.215, A, (0, -.03, -.8), tr, (1, 1, .5)); ball(.19, A, (0, -.04, -1.0), sk)
    H = emp("head", (0, 0, 2.7), body); R["head"] = H
    ball(.92, H, (0, 0, .82), sk, (1, .95, .95)); ball(.15, H, (-.9, .02, .78), sk); ball(.15, H, (.9, .02, .78), sk)
    ball(.965, H, (0, .13, .93), hr, (1.0, .97, .97))
    if style == "puffs":
        for s in (-1, 1): ball(.46, H, (s * .98, .2, .72), hr); ball(.13, H, (s * .84, -.1, .98), gold)
    elif style == "long":
        for s in (-1, 1): put(T.tube("lk", [(s * .8, .1, 1.0, .26), (s * .95, .08, .4, .3), (s * .86, 0, -.15, .24), (s * .78, -.08, -.5, .12)], hr), H)
        ball(.8, H, (0, .45, .35), hr, (1.05, .6, 1.2))
    elif style == "tails":
        for s in (-1, 1): put(T.tube("tl", [(s * .85, .15, .85, .2), (s * 1.25, .15, .7, .28), (s * 1.35, .1, .15, .25), (s * 1.2, .05, -.25, .08)], hr), H); ball(.17, H, (s * .97, .12, .84), M("bow", RED, rough=.4))
    for s in (-1, 1):
        e = emp(f"eye{s}", (s * .34, -.8, .86), H); R[f"eye{s}"] = e
        ball(.19, e, (0, 0, 0), wh, (.95, .5, 1.25)); ball(.135, e, (-s * .01, -.065, -.01), blk, (.95, .5, 1.25)); ball(.042, e, (.045, -.14, .07), M("glint", (1, 1, 1), emit=2))
        ball(.13, H, (s * .36, -.76, 1.27), hr, (1.05, .4, .24), (0, s * .09, 0)); ball(.17, H, (s * .56, -.68, .55), M(f"ck{name}", tuple(min(1, c * 1.0 + a) for c, a in zip(skin, (.30, .02, .03))), rough=.6), (1, .45, .7))
        if girl: ball(.05, H, (s * .53, -.8, 1.0), blk, (1.6, .5, .6), (0, -s * .7, 0))
    ball(.075, H, (0, -.92, .68), sk)
    put(T.tube("smile", [(-.27, -.83, .5, .016), (-.18, -.865, .425, .02), (0, -.89, .385, .021), (.18, -.865, .425, .02), (.27, -.83, .5, .016)], M("lip", (.07, .012, .012), rough=.6)), H)
    mo = emp("mouth", (0, -.83, .4), H); R["mouth"] = mo
    ball(.19, mo, (0, 0, 0), M("mouth", (.22, .008, .015), rough=.5), (1.2, .4, 1)); ball(.11, mo, (0, -.045, -.09), M("tongue", (.75, .12, .13), rough=.5), (1.1, .4, .6))
    hb = emp("hat", (0, .1, 1.5), H); hb.rotation_euler = Euler((-.12, (.14 if name in "ad" else -.14 if name in "ce" else 0), 0)); R["hat"] = hb; q = -1 if name in "ad" else 1
    put(S.mesh_obj("p", T.lathe("p", [(.6, -.17), (.82, -.13), (.88, 0), (.8, .13), (.6, .17)]), (0, 0, 0), fur), hb)
    put(T.tube("ht", [(0, 0, 0, .74), (0, 0, .35, .62), (q * .08, 0, .8, .4), (q * .42, -.03, 1.05, .26), (q * .85, -.08, .9, .15), (q * 1.02, -.1, .62, .09)], hat), hb); ball(.2, hb, (q * 1.04, -.1, .5), fur)
    return R


def stage(rnd):
    """the boys stand on big presents; a Christmas tree with lights behind everybody"""
    import bmesh
    M = S.mat_simple

    def box(c, d, m):
        me = bpy.data.meshes.new("box"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.06, segments=3, affect="EDGES"); bm.to_mesh(me); bm.free(); return S.mesh_obj("box", me, c, m)
    red, grn, gold, wht = M("g_red", (.6, .01, .02), rough=.35, coat=1), M("g_grn", (.01, .25, .08), rough=.35, coat=1), M("g_gold", GOLD, rough=.25, metal=1), M("g_wht", (.85, .83, .8), rough=.4)
    for x, m, r in ((-1.95, grn, red), (1.95, red, wht)):
        box((x, 2.3, 1.75), (3.0, 2.5, 3.5), m); box((x, 2.3, 1.76), (.42, 2.56, 3.56), r); box((x, 2.3, 1.76), (3.06, .42, 3.56), r)
    for x, y, d, m, r in ((-4.6, .9, 1.5, red, gold), (4.6, .9, 1.5, grn, gold), (-4.1, -.3, .85, wht, red), (4.15, -.35, .85, gold, red)):
        box((x, y, d / 2), (d, d, d), m); box((x, y, d / 2 + .01), (d * .18, d + .05, d + .05), r); box((x, y, d / 2 + .01), (d + .05, d * .18, d + .05), r)
    tree = M("bigtree", (.012, .15, .055), rough=.75); ty = 6.0
    for j in range(5):
        S.mesh_obj("tr", S.make_cone_mesh("tr", 4.4 - .78 * j, .15, 4.6 - .35 * j), (0, ty, 3.4 + 2.15 * j), tree)
    cols = [(1, .5, .1), (1, .05, .04), (.1, .8, .25), (1, .75, .3), (.15, .35, 1)]; lights = []
    for i in range(95):
        h = rnd.uniform(1.6, 13.0); a = rnd.uniform(math.pi * 1.05, math.pi * 1.95); w = 4.55 * (1 - (h - 1.0) / 13.6) + .12
        lights.append((S.mesh_obj("li", S.make_sphere_mesh("li", rnd.choice((.12, .15, .2)), 12, 8), (w * math.cos(a), ty + w * math.sin(a), h), M(f"li{i % 5}", cols[i % 5], emit=2.2)), rnd.random()))
    pts = [((1.05 if i % 2 == 0 else .45) * math.sin(i * math.pi / 5), (1.05 if i % 2 == 0 else .45) * math.cos(i * math.pi / 5)) for i in range(10)]
    st = bpy.data.objects.new("star", T.flat("star", pts, M("starm", (1, .55, .06), emit=1.3), .14, .08)); bpy.context.scene.collection.objects.link(st)
    st.location = (0, ty - .2, 14.7); st.rotation_euler = Euler((math.pi / 2, 0, 0)); return lights, st


def choreo(nf, D):
    """pose tracks per dancer, as functions of the beat, then smoothed so moves flow into each other"""
    t = np.arange(nf) / S.FPS; b = (t - D["lead"]) * D["bpm"] / 60; pi = np.pi; out = []
    fin = (D["sung"] - D["lead"]) * D["bpm"] / 60 - 2.6  # beat of the last word: everybody jumps
    for i, c in enumerate(CAST):
        m = -1 if i in (0, 3) else 1; back = i >= 3; bb = b
        P = {k: np.zeros(nf) for k in ("x", "z", "yaw", "lean", "nod", "tilt", "aL", "aR", "fL", "fR", "lL", "lR", "sL", "sR")}
        sec = np.where(b < 1, 0, np.floor((b - 1) / 6)); w = np.sin(pi * bb); ab = np.abs(w)
        # 0: arms overhead, waving side to side together
        k = sec == 0; P["aL"][k] = 2.55 - .42 * w[k]; P["aR"][k] = 2.55 + .42 * w[k]; P["lean"][k] = .13 * w[k]; P["x"][k] = .16 * w[k]; P["z"][k] = .1 * ab[k]; P["tilt"][k] = .12 * w[k]
        # 1: clap in front + side kicks
        k = sec == 1; cl = .5 + .5 * np.cos(2 * pi * bb)
        for q in ("L", "R"): P["f" + q][k] = 1.35; P["a" + q][k] = -.42 * cl[k] + .5 * (1 - cl[k])
        P["sL"][k] = np.maximum(0, w[k]) * .75; P["sR"][k] = np.maximum(0, -w[k]) * .75; P["z"][k] = .2 * ab[k]; P["lean"][k] = -.1 * w[k]; P["tilt"][k] = -.12 * w[k]
        # 2: spin with open arms, then knees up
        k = sec == 2; u = np.clip((b - 13) / 3, 0, 1); u = u * u * (3 - 2 * u); P["yaw"] += m * 2 * pi * u
        P["aL"][k] = 1.5 + .2 * w[k]; P["aR"][k] = 1.5 - .2 * w[k]; P["z"][k] = .18 * ab[k]; h = k & (b >= 16)
        P["lL"][h] = np.maximum(0, w[h]) * 1.1; P["lR"][h] = np.maximum(0, -w[h]) * 1.1
        # 3: punch the air left/right
        k = (sec >= 3) & (b < fin); P["aL"][k] = 1.5 + 1.25 * np.maximum(0, w[k]) - .7 * np.maximum(0, -w[k]); P["aR"][k] = 1.5 + 1.25 * np.maximum(0, -w[k]) - .7 * np.maximum(0, w[k])
        P["x"][k] = .2 * w[k]; P["z"][k] = .22 * ab[k]; P["lean"][k] = .1 * w[k]; P["yaw"][k] += .3 * w[k]
        # finale: big jump, star pose, then both hands wave
        k = b >= fin; v = b - fin; j = np.clip(v / 1.3, 0, 1); P["z"][k] = (1.0 * np.sin(pi * j))[k] + (.09 * ab * (v > 1.4))[k]
        P["aL"][k] = (2.35 + .28 * np.sin(2 * pi * bb))[k]; P["aR"][k] = (2.35 + .28 * np.sin(2 * pi * bb))[k]
        P["sL"][k] = P["sR"][k] = (.7 * np.sin(pi * j))[k]; P["tilt"][k] = (.1 * np.sin(pi * bb))[k]
        P["nod"] = .07 * np.cos(2 * pi * bb)
        if back:
            P["x"] *= .6; P["sL"] *= .6; P["sR"] *= .6
        ker = np.hanning(7); ker /= ker.sum()
        for q in P: P[q] = np.convolve(np.pad(P[q], 3, "edge"), ker, "valid")
        # end pose glides back to the first frame so the video loops
        e = np.clip((np.arange(nf) - (nf - 14)) / 13, 0, 1); e = e * e * (3 - 2 * e)
        for q in P: P[q] = P[q] * (1 - e) + (P[q][0] + (m * 2 * pi if q == "yaw" else 0)) * e
        out.append(P)
    return out


def build_anim():
    D = json.load(open(os.path.join(HERE, "carolers.json"))); nf = int(round(D["total"] * S.FPS)); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, nf - 1
    S.setup_world_and_floor(); S.night_set(0, 7); rnd = random.Random(12); lights, star = stage(rnd); tracks = choreo(nf, D); env = D["env"] + [0] * 20
    for i, (c, P) in enumerate(zip(CAST, tracks)):
        R = rig(*c); blink = {f + d for f in range(28 + i * 13, nf - 8, 83 + i * 7) for d in (0, 1, 2)}

        def key(o, f, loc=None, rot=None, scl=None):
            if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
            if rot is not None: o.rotation_euler = Euler(rot); o.keyframe_insert("rotation_euler", frame=f)
            if scl is not None: o.scale = scl; o.keyframe_insert("scale", frame=f)
        for f in range(nf):
            if f % 2 == 0 or f == nf - 1:
                p = {k: float(v[f]) for k, v in P.items()}
                key(R["root"], f, R["base"] + Vector((p["x"], 0, p["z"])), (0, 0, p["yaw"])); sq = 1 - .05 * math.cos(2 * math.pi * (f / S.FPS - D["lead"]) * D["bpm"] / 60) * (p["z"] < .3)
                key(R["body"], f, rot=(0, p["lean"], 0), scl=(1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
                key(R["head"], f, rot=(p["nod"], p["tilt"], 0))
                key(R["armL"], f, rot=(-p["fL"], p["aL"], 0)); key(R["armR"], f, rot=(-p["fR"], -p["aR"], 0))
                key(R["legL"], f, rot=(-p["lL"], p["sL"], 0)); key(R["legR"], f, rot=(-p["lR"], -p["sR"], 0))
            v = min(1, 1.9 * max(env[f], env[f + 1])) if f < nf - 6 else 0
            key(R["mouth"], f, scl=(.55 + .4 * v, 1, max(.06, 1.1 * v)))
            if f % 2 == 0 or f in blink:
                for s in (-1, 1): key(R[f"eye{s}"], f, scl=(1, 1, .12 if f in blink else 1))
    for o, ph in lights:  # fairy lights twinkle on the beat
        for f in range(0, nf + 12, 12):
            k = 1.0 if (f // 12 + int(ph * 3)) % 3 else 1.7; o.scale = (k,) * 3; o.keyframe_insert("scale", frame=min(f, nf - 1))
    for f in range(0, nf, 12):
        k = 1 + .08 * ((f // 12) % 2); star.scale = (k,) * 3; star.keyframe_insert("scale", frame=f)
    T.flying(int((D["sung"] - .75) * S.FPS), nf - 2, rnd); S._snow(nf, rnd)
    for o in bpy.data.objects:
        for fc in S._fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
    return [{"frame": 0, "t": 0, "note": "C5", "x": 0, "z": 0, "style": "sing"}], nf, 13.6, 3.7
