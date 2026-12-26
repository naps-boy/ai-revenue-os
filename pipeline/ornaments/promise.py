"""Santa and the lamb promise toys: 1 toy per 100 new followers. Every bell drops a toy into the sack. Audio: promise_audio.py"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Euler, Matrix, Vector
import scene as S, santa3d as T, carolers as C, lamb as L


def emp(n, loc, par=None):
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.location = loc; e.parent = par; return e


def adopt(objs, e, off):
    for o in objs: o.location = Vector(o.location) - Vector(off); o.parent = e


def toy(kind, e):
    M = S.mat_simple; sph = lambda r, l, m, sc=(1, 1, 1): put(S.mesh_obj("t", S.make_sphere_mesh("t", r, 32, 16), l, m), sc)
    def put(o, sc=(1, 1, 1), rot=(0, 0, 0)): o.scale = sc; o.rotation_euler = Euler(rot); o.parent = e; return o
    def box(l, d, m):
        import bmesh
        me = bpy.data.meshes.new("b"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.07, segments=3, affect="EDGES"); bm.to_mesh(me); bm.free(); return put(S.mesh_obj("t", me, l, m))
    red, blu, yel, grn, brn, crm, blk = M("t_red", (.75, .02, .03), rough=.3, coat=1), M("t_blu", (.03, .2, .75), rough=.3, coat=1), M("t_yel", (1, .55, .04), rough=.3, coat=1), M("t_grn", (.03, .5, .12), rough=.3, coat=1), M("t_brn", (.36, .16, .06), rough=.8), M("t_crm", (.85, .66, .45), rough=.8), M("boot", (.012, .012, .015), rough=.2, coat=1)
    if kind == "bear":
        sph(.42, (0, 0, -.25), brn); sph(.36, (0, -.02, .35), brn); sph(.2, (0, -.3, .27), crm, (1, .7, .8)); sph(.06, (0, -.46, .33), blk); sph(.26, (0, -.28, -.25), crm, (1, .6, 1.1))
        for s in (-1, 1): sph(.14, (s * .28, 0, .64), brn); sph(.05, (s * .13, -.33, .45), blk); sph(.16, (s * .42, -.12, -.1), brn, (1, 1, 1.4)); sph(.18, (s * .25, -.3, -.6), brn)
    elif kind == "ball":
        sph(.5, (0, 0, 0), yel); put(S.mesh_obj("t", T.lathe("t", [(.47, -.2), (.515, -.08), (.515, .08), (.47, .2)]), (0, 0, 0), red), rot=(.5, .4, 0))
        put(S.mesh_obj("t", T.lathe("t", [(.02, .5), (.2, .478), (.21, .465)]), (0, 0, 0), blu), rot=(.5, .4, 0))
    elif kind == "car":
        box((0, 0, 0), (1.25, .6, .4), red); box((-.05, 0, .32), (.7, .54, .36), blu)
        for x in (-.38, .38): put(S.mesh_obj("t", S.make_cyl_mesh("t", .2, .74, 32), (x, 0, -.2), blk), rot=(math.pi / 2, 0, 0))
        for x in (-.38, .38): sph(.09, (x, -.38, -.2), yel)
    elif kind == "block":
        box((0, 0, 0), (.8, .8, .8), grn); box((0, -.02, 0), (.55, .82, .55), yel); sph(.17, (0, -.43, 0), red, (1, .3, 1))
    elif kind == "rocket":
        put(S.mesh_obj("t", T.lathe("t", [(.2, -.6), (.32, -.3), (.32, .25), (.2, .6), (.03, .85)]), (0, 0, 0), M("t_wht", (.9, .9, .92), rough=.3, coat=1)))
        put(S.mesh_obj("t", T.lathe("t", [(.215, .58), (.14, .72), (.02, .88)]), (0, 0, 0), red)); sph(.15, (0, -.28, .15), blu, (1, .4, 1))
        for a in (0, 2.1, 4.2): sph(.2, (.32 * math.cos(a), .32 * math.sin(a), -.5), red, (.8, .8, 1.3))


def build_anim():
    D = json.load(open(os.path.join(HERE, "promise.json"))); nf = int(D["total"] * S.FPS); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, nf - 1
    S.setup_world_and_floor(); S.night_set(0, 7); rnd = random.Random(6); C.stage(rnd)
    for o in [o for o in bpy.data.objects if o.name.startswith("box")]: bpy.data.objects.remove(o)
    M = S.mat_simple; K = .74
    # Santa on the left
    P = T.parts(); sroot = emp("santa", (-2.45, 0, 0)); sroot.scale = (K,) * 3; body = emp("sb", (0, 0, 0), sroot); head = emp("sh", (0, 0, 5.9), body); arm = emp("sa", (1.25, 0, 5.1), body)
    adopt([o for i in list(range(11)) for o in P[i]], body, (0, 0, 0)); adopt([o for i in (11, 12, 13) for o in P[i]], arm, (1.25, 0, 5.1)); adopt([o for g in P[14:] for o in g], head, (0, 0, 5.9))
    smouth = next(o for o in bpy.data.objects if any(m.material and "mouth" in m.material.name for m in o.material_slots))
    seyes = [o for i in (20, 21) for o in P[i]]
    # lamb on the right (boots and hem added: the portrait has no legs)
    before = set(bpy.data.objects); L.lamb(); lo = [o for o in bpy.data.objects if o not in before]
    lroot = emp("lamb", (2.5, 0, 0)); lroot.scale = (K * .9,) * 3; lb = emp("lb", (0, 0, 0), lroot); lh = emp("lh", (0, 0, 5.4), lb); la = emp("la", (1.3, 0, 4.5), lb)
    legs = []
    for s in (-1, 1):
        legs.append(T.tube("lg", [(s * .85, 0, 1.7, .5), (s * .85, 0, 1.0, .48), (s * .85, 0, .6, .46)], M("bluecoat", (.02, .12, .42), rough=.5))); q = S.mesh_obj("p", S.make_sphere_mesh("p", .6, 40, 20), (s * .85, -.25, .42), M("boot", (.012, .012, .015), rough=.2, coat=1)); q.scale = (1, 1.4, .72); legs.append(q)
        q = S.mesh_obj("p", S.make_sphere_mesh("p", .58, 40, 20), (s * .85, 0, .98), M("fur", (.93, .93, .95), rough=.85)); q.scale = (1.1, 1.1, .4); legs.append(q)
    legs.append(S.mesh_obj("p", T.lathe("p", [(2.05, 1.25), (2.4, 1.32), (2.5, 1.6), (2.38, 1.85), (2.05, 1.92)]), (0, 0, 0), M("fur", (.93, .93, .95), rough=.85)))
    def centre(o):
        bpy.context.view_layer.update(); b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(b, Vector()) / 8
    cs = {o: centre(o) for o in lo}; H = [o for o in lo if cs[o].z > 5.62 and not (cs[o].x > 2.5 and cs[o].z < 6.8 and cs[o].y < -.6)]; AR = [o for o in lo if o not in H and cs[o].x > 1.7 and cs[o].z > 3.5]
    adopt(H, lh, (0, 0, 5.4)); adopt(AR, la, (1.3, 0, 4.5)); adopt([o for o in lo if o not in H and o not in AR] + legs, lb, (0, 0, 0))
    ltong = next(o for o in lo if any(m.material and "tongue" in m.material.name for m in o.material_slots))
    lm = S.mesh_obj("lm", S.make_sphere_mesh("lm", .36, 32, 16), (0, -1.72, 6.12), M("mouth", (.45, .02, .03), rough=.5)); adopt([lm], lh, (0, 0, 5.4))
    leyes = [o for o in H if any(m.material and m.material.name.split(".")[0] in ("eyewhite", "boot", "glint") for m in o.material_slots)]
    # sack in the middle
    burl = M("sack", (.42, .20, .075), rough=.9); rope = M("rope", (.95, .72, .35), rough=.7); sack = emp("sack", (0, -2.3, 0))
    for o in (S.mesh_obj("sk", T.lathe("sk", [(.9, .0), (1.35, .15), (1.55, .8), (1.45, 1.6), (1.15, 2.15), (1.22, 2.45), (1.42, 2.75), (1.3, 2.72), (1.08, 2.35), (1.0, 1.9)], 72), (0, 0, 0), burl), S.mesh_obj("rp", T.lathe("rp", [(1.1, 2.03), (1.24, 2.07), (1.27, 2.16), (1.24, 2.25), (1.1, 2.29)], 72), (0, 0, 0), rope)): o.parent = sack
    st = [((.62 if i % 2 == 0 else .27) * math.sin(i * math.pi / 5), (.62 if i % 2 == 0 else .27) * math.cos(i * math.pi / 5)) for i in range(10)]
    so = bpy.data.objects.new("sst", T.flat("sst", st, M("starm", (1, .55, .06), emit=1.3), .06, .05)); sc.collection.objects.link(so); so.parent = sack; so.location = (0, -1.56, 1.05); so.rotation_euler = Euler((math.pi / 2, 0, 0))
    # toys: each lands on its bell; the pile grows out of the sack
    kinds = ["bear", "ball", "car", "block", "rocket"]
    spots = [(-.5, 0, 2.2), (.45, .1, 2.2), (0, -.4, 2.5), (-.75, -.1, 2.9), (.75, 0, 2.9), (0, .25, 3.1), (-.45, -.35, 3.45), (.5, -.3, 3.45), (0, .1, 3.95), (-.8, .2, 3.6), (.85, .25, 3.65), (0, -.2, 4.65)]
    for i, (t, p) in enumerate(zip(D["drops"], spots)):
        e = emp(f"toy{i}", (0, 0, 0)); toy(["bear", "ball", "car", "block", "rocket", "bear", "car", "ball", "block", "rocket", "ball", "bear"][i], e); hit = int(t * S.FPS); end = Vector((p[0], -2.3 + p[1], p[2])); rz = rnd.uniform(-.35, .35); sx = rnd.uniform(-1.2, 1.2)
        for o in e.children:
            for f, hid in ((0, True), (hit - 17, False)): o.hide_render = hid; o.keyframe_insert("hide_render", frame=f)
        for df, dz, r in [(-17 + j * 2, 13.5 * (1 - ((j * 2) / 17) ** 2), 1 - j * 2 / 17) for j in range(9)] + [(0, 0, 0), (3, .38, .1), (6, 0, 0), (8, .1, 0), (10, 0, 0)]:
            e.location = end + Vector((sx * r, 0, dz)); e.rotation_euler = Euler((r * 2.5, rz + r * 3.0, rz)); e.scale = (.92,) * 3
            e.keyframe_insert("location", frame=hit + df); e.keyframe_insert("rotation_euler", frame=hit + df)
        for df, a, b in ((-1, 1, 1), (2, 1.07, .92), (6, .98, 1.03), (9, 1, 1)):
            sack.scale = (a, a, b); sack.keyframe_insert("scale", frame=hit + df)
    # acting
    env = {w: v + [0] * 9 for w, v in D["env"].items()}; talk = {"santa": 0.0, "lamb": 0.0}; b0 = Vector(smouth.scale); l0 = Vector(smouth.location); last = D["said"][-1][1]; first = D["said"][0][2]
    ey = {o: Vector(o.scale) for o in seyes + leyes}; ez = {o: o.location.z for o in seyes + leyes}; blinks = {"s": {f + d for f in range(25, nf, 97) for d in range(3)}, "l": {f + d for f in range(52, nf, 83) for d in range(3)}}
    for f in range(nf):
        t = f / S.FPS
        for w in talk: talk[w] += .14 * ((1.0 if any(a - .1 <= t <= b and q == w for q, a, b, _ in D["said"]) else 0.0) - talk[w])
        s, l = talk["santa"], talk["lamb"]; es, el = max(env["santa"][f], env["santa"][f + 1]), max(env["lamb"][f], env["lamb"][f + 1])
        smouth.scale = (b0.x * (1 - .1 * es), b0.y, b0.z * (.7 + 2.0 * es)); smouth.location = l0 + Vector((0, -.05, -.2 * es)); smouth.keyframe_insert("scale", frame=f); smouth.keyframe_insert("location", frame=f)
        lm.scale = (.55 + .45 * el, .4, max(.05, .95 * el)); lm.keyframe_insert("scale", frame=f)
        for grp, bl in ((seyes, "s"), (leyes, "l")):
            for o in grp:
                if f in blinks[bl] or f - 1 in blinks[bl] or f + 1 in blinks[bl] or f == 0: o.scale = ey[o] * 1.0; o.scale[2] = ey[o].z * (.1 if f in blinks[bl] else 1); o.keyframe_insert("scale", frame=f)
        if f % 2: continue
        w = math.sin(2 * math.pi * t * 1.1); w2 = math.sin(2 * math.pi * t * 2.6)
        def rot(o, *r): o.rotation_euler = Euler(r); o.keyframe_insert("rotation_euler", frame=f)
        rot(body, 0, .035 * w * (.4 + s), .12); rot(head, .05 * w2 * s - .03, .07 * w * (.35 + s), .25 * (1 - s) + .08); wave = max(0, min(1, (first + .3 - t) * 3)) + max(0, min(1, (t - last) * 3))
        rot(arm, 0, .2 * w2 * wave + (.45 - .1 * w2 * s) * (1 - min(1, wave)), 0)
        rot(lb, 0, -.04 * w * (.4 + l), -.12); rot(lh, .06 * w2 * l - .02, -.08 * w * (.4 + l), -.28 * (1 - l) - .06); rot(la, 0, .16 * w2 * max(l, min(1, max(0, (t - last) * 3))) + .1, 0)
        lroot.location = (2.5, 0, .22 * abs(math.sin(2 * math.pi * t * 1.3)) * max(l, min(1, max(0, (t - last) * 2)))); lroot.keyframe_insert("location", frame=f)
    T.flying(int(last * S.FPS) + 8, nf - 1, rnd); S._snow(nf, rnd)
    for o in bpy.data.objects:
        for fc in S._fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
    return [{"frame": 0, "t": 0, "note": "C5", "x": 0, "z": 0, "style": "sing", "audio": "promise.wav"}], nf, 13.6, 3.75
