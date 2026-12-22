"""Hollyhop 'ornament figure' loop: a Christmas figure made of 26 glass ornaments; on every note of
Jingle Bells (public domain) one ornament shatters and its shards rain onto the floor. The renderer only
draws the shattering half; assemble.py adds the rewind (rebuild) half so the video loops.

  python scene.py --shape santa --out frames/santa [--scale 1.0] [--samples 48] [--frames 0-320] [--step 1]

Works with bpy 4.2+ (pip install bpy). Uses every GPU Cycles can see, else the CPU.
"""
import argparse, math, os, random, sys, json, zlib

import bpy
from mathutils import Vector, Euler

FPS = 30
BPM = 200
LEAD_S = 0.6   # whole figure on screen before the first note
TAIL_S = 0.8   # shards settle after the last note
# Jingle Bells chorus, first half = 26 notes (one per ornament): (note, beats)
MELODY = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2),
          ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", .5), ("E5", 4),
          ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", .5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5),
          ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]
assert len(MELODY) == 26
# We Wish You a Merry Christmas (traditional, public domain), 26 notes, 3/4: (note, beats)
WISH = [("G4", 1), ("C5", 1), ("C5", .5), ("D5", .5), ("C5", .5), ("B4", .5), ("A4", 1), ("A4", 1),
        ("A4", 1), ("D5", 1), ("D5", .5), ("E5", .5), ("D5", .5), ("C5", .5), ("B4", 1), ("G4", 1),
        ("G4", 1), ("E5", 1), ("E5", .5), ("F5", .5), ("E5", .5), ("D5", .5), ("C5", 1), ("A4", 1),
        ("B4", 1), ("C5", 3)]
assert len(WISH) == 26
SONGS = {"jingle_bells": (MELODY, 200), "wish": (WISH, 176)}
SONG = "jingle_bells"


def note_times():
    t, out = LEAD_S, []
    mel, bpm = SONGS[SONG]
    for n, b in mel:
        out.append((t, n)); t += b * 60.0 / bpm
    return out, t + TAIL_S


R = 0.5          # ornament radius
DX = 1.0         # spacing in a row
DZ = 0.88        # spacing between rows


def rows(spec, top):
    """spec: list of rows, each a list of style names (left->right). Returns [(x, z, style)]."""
    out = []
    for i, row in enumerate(spec):
        z = top - i * DZ
        n = len(row)
        for j, st in enumerate(row):
            if st:
                out.append(((j - (n - 1) / 2) * DX, z, st))
    return out


# ---------- the figures (26 ornaments each) + their non-breaking features ----------
def shape_santa():
    W, S, RS, RD, GD = "pearl", "skin", "red_stripe", "red_dot", "gold_dot"
    orn = rows([[GD], [RS], [RD, RS], [RS, RD, RS], [W, "white_dot", "white_dot", W],
                [W, S, S, S, W], [W, W, W, W], [W, "white_dot", W], [W, W], ["white_dot"]], 11.4)
    z_face = 11.4 - 5 * DZ
    feat = [("eye", (-1.0, z_face + 0.12)), ("eye", (1.0, z_face + 0.12)), ("nose_red", (0.0, z_face - 0.05)),
            ("mustache", (0.0, z_face - 0.42))]
    return orn, feat


def shape_reindeer():
    B, BD, G, C = "brown", "brown_dot", "gold", "caramel_stripe"
    orn = rows([[B, BD, BD, B], [BD, C, B, C, BD], [B, BD, B, B, BD, B], [BD, B, C, B, BD], [B, BD, BD, B], [C, C]], 10.2)
    z_eyes = 10.2 - 2 * DZ
    feat = [("eye", (-1.0, z_eyes + 0.05)), ("eye", (1.0, z_eyes + 0.05)), ("nose_big", (0.0, 10.2 - 5 * DZ - 0.05)),
            ("antlers", (0.0, 10.2 + 0.45))]
    return orn, feat


def shape_snowman():
    W, WD, SV, RS = "pearl", "white_dot", "silver", "red_stripe"
    head = rows([[W, WD], [WD, W, W], [W, WD]], 11.0)
    body = rows([[RS, RS, RS], [W, WD, W, SV], [WD, W, SV, W, WD], [W, SV, W, WD], [WD, W, W]], 11.0 - 3 * DZ - 0.05)
    feat = [("eye", (-0.32, 11.0 - DZ + 0.28)), ("eye", (0.32, 11.0 - DZ + 0.28)), ("carrot", (0.0, 11.0 - DZ - 0.05)),
            ("hat", (0.0, 11.0 + 0.45)), ("button", (0.0, 11.0 - 5 * DZ)), ("button", (0.0, 11.0 - 6 * DZ))]
    return head + body, feat


def shape_tree():
    G, GD, R_, Au, RS, B = "green", "green_dot", "red", "gold", "red_stripe", "brown"
    orn = rows([[Au], [G, RS], [GD, Au, G], [G, R_, GD, Au], [RS, G, Au, G, R_], [G, GD, R_, G, GD, Au],
                [B, B], [B, "brown_dot", B]], 11.2)
    feat = [("star", (0.0, 11.2 + 0.95))]
    return orn, feat


def shape_bell():
    Au, GD, RS, R_ = "gold", "gold_dot", "red_stripe", "red"
    orn = rows([[Au], [GD, GD], [Au, RS, Au], [GD, Au, Au, GD], [Au, GD, RS, GD, Au], [GD, Au, Au, Au, Au, GD],
                [R_, R_, R_, R_, R_]], 11.0)
    feat = [("clapper", (0.0, 11.0 - 7 * DZ + 0.1)), ("bow", (0.0, 11.0 + 0.8))]
    return orn, feat


def shape_gingerbread():
    C, CS, W, RD = "caramel", "caramel_stripe", "pearl", "red_dot"
    orn = rows([[C, C], [C, CS, C], [C, C], [CS, C, C, C, C, C, CS], [C, RD, C], [C, W, C],
                [C, None, C], [C, None, C], [CS, None, CS]], 11.6)
    zf = 11.6 - DZ
    feat = [("eye", (-0.5, zf + 0.15)), ("eye", (0.5, zf + 0.15)), ("smile", (0.0, zf - 0.35))]
    return orn, feat


def shape_gift():
    R_, Au, RD, GD = "red", "gold", "red_dot", "gold_dot"
    spec = [[Au]]
    for i in range(5):
        spec.append([Au if (j == 2 or i == 2) else (RD if (i + j) % 2 else R_) for j in range(5)])
    orn = []
    for i, row in enumerate(spec):  # square grid, not offset
        z = 11.0 - i * 1.0
        n = len(row)
        for j, st in enumerate(row):
            orn.append(((j - (n - 1) / 2) * DX, z, st))
    feat = [("bow", (0.0, 11.0 + 0.85))]
    return orn, feat


def shape_star():
    Au, GD, RS, W = "gold", "gold_dot", "red_stripe", "white_dot"
    orn = rows([[Au], [GD, Au, GD], [Au, GD, Au, RS, Au, GD, Au], [GD, Au, W, W, Au, GD], [Au, GD, RS, GD, Au],
                [GD, Au, None, Au, GD]], 11.2)
    feat = []
    return orn, feat


def shape_penguin():
    K, W, WD, S = "black", "pearl", "white_dot", "silver"
    orn = rows([[K, K], [K, W, K], [K, W, W, K], [K, W, WD, W, K], [K, W, W, K], [K, W, WD, W, K], [K, K, K]], 11.0)
    zf = 11.0 - DZ
    feat = [("eye", (-0.5, zf + 0.05)), ("eye", (0.5, zf + 0.05)), ("beak", (0.0, zf - 0.5)),
            ("feet", (0.0, 11.0 - 6 * DZ - 0.55))]
    return orn, feat


def shape_wreath():
    G, GD, R_, Au, RS = "green", "green_dot", "red", "gold", "red_stripe"
    cyc = [G, R_, GD, Au, G, RS, GD, G, Au, R_, G, GD, RS]
    orn = []
    for k in range(26):
        a = math.pi / 2 + 2 * math.pi * k / 26
        orn.append((4.15 * math.cos(a), 7.3 + 4.15 * math.sin(a), cyc[k % len(cyc)]))
    feat = [("bow", (0.0, 7.3 - 4.15 - 0.2))]
    return orn, feat


SHAPES = {"santa": shape_santa, "reindeer": shape_reindeer, "snowman": shape_snowman, "tree": shape_tree,
          "bell": shape_bell,
          "gingerbread": shape_gingerbread, "gift": shape_gift, "star": shape_star, "penguin": shape_penguin,
          "wreath": shape_wreath}

# ---------- materials ----------
PAL = {
    "red": (0.62, 0.02, 0.03), "white": (0.78, 0.78, 0.76), "pearl": (0.72, 0.7, 0.66), "skin": (0.95, 0.66, 0.5),
    "gold": (0.95, 0.68, 0.25), "silver": (0.85, 0.87, 0.9), "green": (0.03, 0.28, 0.1), "brown": (0.32, 0.15, 0.06),
    "caramel": (0.62, 0.3, 0.1), "cream": (0.93, 0.86, 0.7), "black": (0.01, 0.01, 0.012),
}
STYLE = {  # base, pattern color, pattern kind, metallic base
    "red_stripe": ("red", "white", "stripe", 0.0), "red_dot": ("red", "white", "dot", 0.0), "red": ("red", None, None, 0.0),
    "white_dot": ("white", "gold", "dot", 0.0), "pearl": ("pearl", None, None, 0.0), "gold_dot": ("cream", "gold", "dot", 0.0),
    "skin": ("skin", None, None, 0.0), "gold": ("gold", None, None, 1.0), "silver": ("silver", None, None, 1.0),
    "green": ("green", None, None, 0.0), "green_dot": ("green", "gold", "dot", 0.0), "brown": ("brown", None, None, 0.0),
    "brown_dot": ("brown", "gold", "dot", 0.0), "caramel": ("caramel", None, None, 0.0),
    "caramel_stripe": ("caramel", "cream", "stripe", 0.0), "black": ("black", None, None, 0.0),
}


def _nodes(mat):
    try:
        mat.use_nodes = True
    except Exception:
        pass
    return mat.node_tree.nodes, mat.node_tree.links


def _bsdf(nodes):
    b = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    return b


def _set(b, name, val):
    if name in b.inputs:
        b.inputs[name].default_value = val


_MATS = {}


def mat_style(style):
    if style in _MATS:
        return _MATS[style]
    base, pat, kind, metal = STYLE[style]
    m = bpy.data.materials.new("orn_" + style)
    nodes, links = _nodes(m)
    b = _bsdf(nodes)
    _set(b, "Roughness", 0.12 if metal == 0 else 0.22)
    _set(b, "Coat Weight", 1.0); _set(b, "Coat Roughness", 0.03)
    _set(b, "Metallic", metal)
    col = (*PAL[base], 1)
    if not pat:
        _set(b, "Base Color", col)
    else:
        tc = nodes.new("ShaderNodeTexCoord")
        mix = nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = col
        mix.inputs[7].default_value = (*PAL[pat], 1)
        if kind == "stripe":
            w = nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"
            w.inputs["Scale"].default_value = 2.2; w.inputs["Distortion"].default_value = 0.0
            links.new(tc.outputs["Object"], w.inputs["Vector"])
            ramp = nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
            ramp.color_ramp.elements[1].position = 0.5
            links.new(w.outputs["Fac"], ramp.inputs["Fac"]); fac = ramp.outputs["Color"]
        else:
            v = nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 7.0
            links.new(tc.outputs["Object"], v.inputs["Vector"])
            lt = nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.22
            links.new(v.outputs["Distance"], lt.inputs[0]); fac = lt.outputs[0]
            if pat == "gold":  # gold dots are metallic
                links.new(lt.outputs[0], b.inputs["Metallic"])
        links.new(fac, mix.inputs[0])
        links.new(mix.outputs[2], b.inputs["Base Color"])
    _MATS[style] = m
    return m


def mat_simple(name, rgb, rough=0.3, metal=0.0, emit=0.0, coat=0.0):
    key = "s_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    nodes, _ = _nodes(m)
    b = _bsdf(nodes)
    _set(b, "Base Color", (*rgb, 1)); _set(b, "Roughness", rough); _set(b, "Metallic", metal)
    _set(b, "Coat Weight", coat)
    if emit:
        _set(b, "Emission Color", (*rgb, 1)); _set(b, "Emission Strength", emit)
    if hasattr(m, "emission_sampling"):
        m.emission_sampling = "NONE"  # glowing snow/star must not become hundreds of lights
    _MATS[key] = m
    return m


# ---------- scene building ----------
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_obj(name, mesh, loc=(0, 0, 0), mat=None):
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    if mat:
        if len(mesh.materials) == 0:
            mesh.materials.append(mat)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    return link(o)


def make_sphere_mesh(name, r, seg=48, ring=24):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def make_cyl_mesh(name, r, h, seg=24):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


ORN = "ball"  # "ball" = round ornaments, "bell" = glass bell ornaments (set by --orn)


def make_bell_mesh(name="bellorn", seg=48):
    """Christmas-bell shaped ornament, about the size of a ball ornament (mouth down, crown at +0.42)."""
    import bmesh
    prof = [(0.001, 0.42), (0.16, 0.41), (0.22, 0.34), (0.25, 0.2), (0.28, 0.02), (0.34, -0.18),
            (0.45, -0.34), (0.52, -0.42), (0.5, -0.47), (0.44, -0.44), (0.001, -0.3)]
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, angle=2 * math.pi, steps=seg, axis=(0, 0, 1), cent=(0, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def make_cone_mesh(name, r1, r2, h, seg=24):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def make_shard_meshes(n=6):
    """Curved glass shards: small irregular triangles/quads cut from a sphere shell, thin and solid."""
    import bmesh
    out = []
    rnd = random.Random(7)
    for k in range(n):
        bm = bmesh.new()
        sides = rnd.choice([3, 3, 4, 5])
        size = rnd.uniform(0.09, 0.17)
        top, bot = [], []
        for i in range(sides):
            a = 2 * math.pi * i / sides + rnd.uniform(-0.4, 0.4)
            rr = size * rnd.uniform(0.6, 1.25)
            x, y = rr * math.cos(a), rr * math.sin(a)
            bend = -(x * x + y * y) * 0.9  # curvature like the ornament shell
            top.append(bm.verts.new((x, y, bend + 0.008)))
            bot.append(bm.verts.new((x, y, bend - 0.008)))
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new([top[i], top[j], bot[j], bot[i]])
        bm.normal_update()
        me = bpy.data.meshes.new(f"shard{k}"); bm.to_mesh(me); bm.free()
        out.append(me)
    return out


def setup_world_and_floor():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky"); sc.world = w
    nodes, links = _nodes(w)
    for n in list(nodes):
        nodes.remove(n)
    tc = nodes.new("ShaderNodeTexCoord"); sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.42, 0.56, 0.82, 1)
    ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (0.13, 0.22, 0.5, 1)
    mr = nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.1; mr.inputs["From Max"].default_value = 0.6
    links.new(sep.outputs["Z"], mr.inputs["Value"]); links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    bg = nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = nodes.new("ShaderNodeOutputWorld"); links.new(bg.outputs[0], out.inputs[0])
    # floor: big disc that fades into the sky colour
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=60, segments=64)
    me = bpy.data.meshes.new("floor"); bm.to_mesh(me); bm.free()
    # floor = flat horizon colour (no shadow catcher: it cost ~40% render time); shards still read clearly on it
    fm = bpy.data.materials.new("floor_flat")
    fn, fl_links = _nodes(fm)
    for n in list(fn):
        fn.remove(n)
    em = fn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.42, 0.56, 0.82, 1); em.inputs["Strength"].default_value = 1.0
    df = fn.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.42, 0.56, 0.82, 1)
    mx = fn.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.25
    fl_links.new(em.outputs[0], mx.inputs[1]); fl_links.new(df.outputs[0], mx.inputs[2])
    out = fn.new("ShaderNodeOutputMaterial"); fl_links.new(mx.outputs[0], out.inputs[0])
    if hasattr(fm, "emission_sampling"):
        fm.emission_sampling = "NONE"
    mesh_obj("floor", me, (0, 0, 0), fm)


def setup_lights_camera(scale, samples):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new("cam"); cam.lens = 50; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
    co = link(bpy.data.objects.new("cam", cam)); co.location = (0, -22.5, 8.5)
    co.rotation_euler = Euler((math.radians(90 - math.degrees(math.atan2(8.5 - 6.4, 22.5))), 0, 0)); sc.camera = co
    for name, loc, rot, size, energy, col in [
        ("key", (-6, -9, 15), (math.radians(45), 0, math.radians(-30)), 7, 2600, (1.0, 0.95, 0.88)),
        ("fill", (8, -10, 7), (math.radians(65), 0, math.radians(40)), 9, 450, (0.85, 0.9, 1.0)),
        ("rim", (0, 8, 13), (math.radians(-40), 0, 0), 6, 1500, (1.0, 1.0, 1.0))]:
        L = bpy.data.lights.new(name, "AREA"); L.size = size; L.energy = energy; L.color = col
        o = link(bpy.data.objects.new(name, L)); o.location = loc; o.rotation_euler = Euler(rot)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x = int(1080 * scale); sc.render.resolution_y = int(1920 * scale)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.3
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 2
    sc.cycles.diffuse_bounces = 2; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.render.use_persistent_data = True
    # GPU if there is one
    dev = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = "GPU"; dev = kind + f" x{len(gpus)}"
                    # Kaggle's driver can't create the OptiX denoiser, and OIDN on the GPU reloaded its kernels
                    # every frame (~60 s/frame): denoise with OIDN on the CPU instead.
                    sc.cycles.denoiser = "OPENIMAGEDENOISE"
                    if hasattr(sc.cycles, "denoising_use_gpu"):
                        sc.cycles.denoising_use_gpu = False
                    break
            except Exception:
                continue
    except Exception as e:
        print("gpu setup failed", e)
    print("render device:", dev, flush=True)
    if dev == "CPU" and os.environ.get("REQUIRE_GPU") == "1":
        raise SystemExit("no GPU visible to Cycles")


def key_vis(o, frame, before, after):
    """Show/hide switch at `frame` (1 = visible). Uses hide_render, never scale 0: zero-scale instances have
    singular transforms that make GPU (OptiX) ray traversal crawl."""
    o.hide_render = not before; o.keyframe_insert("hide_render", frame=max(0, frame - 1))
    o.hide_render = not after; o.keyframe_insert("hide_render", frame=frame)
    o.hide_viewport = False


def _fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []  # Blender 5 layered actions
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def build_features(feat):
    for kind, (x, z) in feat:
        if kind == "eye":
            white = mat_simple("eyewhite", (0.95, 0.95, 0.95), rough=0.2, coat=1)
            blk = mat_simple("black", (0.01, 0.01, 0.012), rough=0.15, coat=1)
            mesh_obj("eyew", make_sphere_mesh("eyew", 0.21, 32, 16), (x, -0.45, z), white)
            mesh_obj("pupil", make_sphere_mesh("pupil", 0.11, 24, 12), (x + 0.02, -0.62, z - 0.02), blk)
        elif kind in ("nose_red", "nose_big"):
            r = 0.2 if kind == "nose_red" else 0.42
            mesh_obj("nose", make_sphere_mesh("nose", r), (x, -0.55 if r < 0.3 else -0.75, z), mat_simple("nose", (0.75, 0.02, 0.02), rough=0.12, coat=1))
        elif kind == "mustache":
            m = mat_simple("fluff", (0.97, 0.97, 0.97), rough=0.6)
            for s in (-1, 1):
                o = mesh_obj("must", make_sphere_mesh("must", 0.5), (x + s * 0.5, -0.5, z), m)
                o.scale = (1.15, 0.35, 0.34); o.rotation_euler = Euler((0, math.radians(-s * 14), 0))
        elif kind == "antlers":
            g = mat_simple("antler", (0.95, 0.7, 0.3), rough=0.2, metal=1)
            for s in (-1, 1):
                pts = [(s * 0.9, z), (s * 1.6, z + 1.2), (s * 2.0, z + 2.4)]
                for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                    _branch(g, (x0, z0), (x1, z1), 0.09)
                _branch(g, (s * 1.45, z + 0.95), (s * 2.4, z + 1.35), 0.07)
                _branch(g, (s * 1.8, z + 1.9), (s * 1.3, z + 2.7), 0.06)
        elif kind == "carrot":
            o = mesh_obj("carrot", make_cone_mesh("carrot", 0.13, 0.0, 0.8), (x, -0.75, z), mat_simple("carrot", (0.95, 0.35, 0.03), rough=0.4))
            o.rotation_euler = Euler((math.radians(90), 0, 0))
        elif kind == "hat":
            blk = mat_simple("hatblack", (0.02, 0.02, 0.025), rough=0.35, coat=0.5)
            mesh_obj("brim", make_cyl_mesh("brim", 1.05, 0.1), (x, 0, z + 0.05), blk)
            mesh_obj("crown", make_cyl_mesh("crown", 0.7, 1.1), (x, 0, z + 0.6), blk)
            mesh_obj("band", make_cyl_mesh("band", 0.72, 0.22), (x, 0, z + 0.25), mat_simple("red", (0.6, 0.02, 0.03), rough=0.3))
        elif kind == "button":
            mesh_obj("btn", make_sphere_mesh("btn", 0.12, 24, 12), (x, -0.55, z), mat_simple("black", (0.01, 0.01, 0.012), rough=0.15, coat=1))
        elif kind == "star":
            mesh_obj("star", _star_mesh(0.75, 0.33, 0.22), (x, 0, z), mat_simple("star", (1.0, 0.78, 0.3), rough=0.15, metal=1, emit=0.6))
        elif kind == "smile":
            blk = mat_simple("black", (0.01, 0.01, 0.012), rough=0.15, coat=1)
            for i in range(5):
                a = math.radians(200 + i * 35)
                mesh_obj("sm", make_sphere_mesh("sm", 0.05, 12, 8), (x + 0.32 * math.cos(a), -0.52, z + 0.32 * math.sin(a) + 0.2), blk)
        elif kind == "beak":
            o = mesh_obj("beak", make_cone_mesh("beak", 0.2, 0.0, 0.55), (x, -0.7, z), mat_simple("beak", (0.95, 0.5, 0.05), rough=0.3))
            o.rotation_euler = Euler((math.radians(90), 0, 0))
        elif kind == "feet":
            for sx in (-0.9, 0.9):
                o = mesh_obj("foot", make_sphere_mesh("foot", 0.4), (x + sx, -0.3, z), mat_simple("beak", (0.95, 0.5, 0.05), rough=0.3))
                o.scale = (1.2, 0.8, 0.35)
        elif kind == "clapper":
            mesh_obj("clap", make_sphere_mesh("clap", 0.32), (x, 0, z), mat_simple("gold", (0.95, 0.68, 0.25), rough=0.2, metal=1))
        elif kind == "bow":
            m = mat_simple("bow", (0.75, 0.03, 0.05), rough=0.35, coat=0.5)
            for s in (-1, 1):
                o = mesh_obj("bow", make_sphere_mesh("bow", 0.5), (x + s * 0.55, 0, z), m)
                o.scale = (1.0, 0.35, 0.55); o.rotation_euler = Euler((0, math.radians(s * 25), 0))
            mesh_obj("knot", make_sphere_mesh("knot", 0.22), (x, -0.05, z), m)


def _branch(mat, a, b, r):
    (x0, z0), (x1, z1) = a, b
    L = math.hypot(x1 - x0, z1 - z0)
    o = mesh_obj("br", make_cyl_mesh("br", r, L, 16), ((x0 + x1) / 2, 0.1, (z0 + z1) / 2), mat)
    o.rotation_euler = Euler((0, math.atan2(x1 - x0, z1 - z0), 0))


def _star_mesh(r1, r2, depth):
    import bmesh
    bm = bmesh.new()
    front, back, ring = [], [], []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = r1 if i % 2 == 0 else r2
        ring.append((r * math.cos(a), r * math.sin(a)))
    cf = bm.verts.new((0, -depth / 2, 0)); cb = bm.verts.new((0, depth / 2, 0))
    vs = [bm.verts.new((x, 0, z)) for x, z in ring]
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new([cf, vs[j], vs[i]]); bm.faces.new([cb, vs[i], vs[j]])
    me = bpy.data.meshes.new("star"); bm.to_mesh(me); bm.free()
    return me


def build(shape, frames_hint=None):
    orn, feat = SHAPES[shape]()
    assert len(orn) == 26, (shape, len(orn))
    notes, total = note_times()
    nframes = int(round(total * FPS))
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, nframes - 1
    setup_world_and_floor()
    sph = make_bell_mesh() if ORN == "bell" else make_sphere_mesh("orn", R)
    clap = make_sphere_mesh("clap", 0.1, 16, 8)
    capm = make_cyl_mesh("cap", 0.13, 0.16)
    ringm = make_sphere_mesh("loop", 0.06, 12, 8)
    silver = mat_simple("capsilver", (0.88, 0.88, 0.9), rough=0.25, metal=1)
    shards = make_shard_meshes()
    rnd = random.Random(zlib.crc32(shape.encode()))  # same in every process (hash() is salted per run)
    g = 9.8 * 1.5
    events = []
    for k, ((x, z, st), (t, note)) in enumerate(zip(orn, notes)):
        hit = int(round(t * FPS))
        m = mat_style(st)
        jitter_y = rnd.uniform(-0.15, 0.15)
        o = mesh_obj(f"orn{k}", sph, (x, jitter_y, z), m)
        if ORN == "bell":
            o.rotation_euler = Euler((0, 0, rnd.uniform(0, 6.28)))
            # each bell rings (swings) just before it breaks
            for df, ang in ((-9, 0.0), (-6, 0.3), (-3, -0.3), (-1, 0.15)):
                o.rotation_euler[1] = ang; o.keyframe_insert("rotation_euler", frame=max(0, hit + df))
            cl = mesh_obj(f"clap{k}", clap, (x, jitter_y, z - 0.36), silver)
            key_vis(cl, hit, 1, 0)
        else:
            o.rotation_euler = Euler((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 6.28)))
        cap = mesh_obj(f"cap{k}", capm, (x, jitter_y, z + R + 0.04), silver)
        lp = mesh_obj(f"loop{k}", ringm, (x, jitter_y, z + R + 0.15), silver)
        key_vis(o, hit, 1, 0); key_vis(lp, hit, 1, 0)
        events.append({"frame": hit, "t": t, "note": note, "x": x, "z": z, "style": st})
        # the cap falls as one piece
        _fall(cap, (x, jitter_y, z + R + 0.04), (rnd.uniform(-1, 1), rnd.uniform(-1.5, -0.3), rnd.uniform(1, 3)), hit, nframes, g, rnd, spin=6)
        # shards
        for s in range(34):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            p = Vector((x, jitter_y, z)) + d * R
            sh = mesh_obj(f"sh{k}_{s}", shards[s % len(shards)], p, m if rnd.random() > 0.08 else silver)
            sh.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            sc_ = rnd.uniform(0.7, 1.4)
            sh.scale = (sc_,) * 3
            key_vis(sh, hit, 0, 1)
            v = d * rnd.uniform(1.5, 3.8) + Vector((0, 0, rnd.uniform(0.3, 1.8)))
            v.y = min(v.y, 1.5)  # keep the burst in front, not hidden behind the figure
            _fall(sh, p, v, hit, nframes, g, rnd, spin=14)
    build_features(feat)
    _snow(nframes, rnd)
    for o in bpy.data.objects:
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                if kp.interpolation != "CONSTANT":
                    kp.interpolation = "LINEAR"
    return events, nframes


def _fall(o, p0, v0, hit, nframes, g, rnd, spin=10):
    p = Vector(p0); v = Vector(v0)
    rot = Vector(o.rotation_euler[:]); w = Vector((rnd.uniform(-spin, spin), rnd.uniform(-spin, spin), rnd.uniform(-spin, spin)))
    o.location = p; o.rotation_euler = Euler(rot); o.keyframe_insert("location", frame=hit); o.keyframe_insert("rotation_euler", frame=hit)
    dt = 1.0 / FPS
    rest = False
    f = hit
    floor_z = 0.02
    while f < nframes - 1 and not rest:
        for _ in range(2):  # key every 2 frames
            f += 1
            v.z -= g * dt
            p += v * dt
            rot += w * dt
            if p.z <= floor_z:
                p.z = floor_z
                if abs(v.z) > 2.0:
                    v.z = -v.z * 0.22; v.x *= 0.45; v.y *= 0.45; w *= 0.4
                else:
                    v = Vector((0, 0, 0)); w = Vector((0, 0, 0))
                    rot.x = rnd.choice([0, math.pi]) + rnd.uniform(-0.2, 0.2); rot.y = rnd.uniform(-0.2, 0.2)
                    rest = True
        o.location = p; o.rotation_euler = Euler(rot)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)


def _snow(nframes, rnd):
    m = mat_simple("snow", (1, 1, 1), rough=0.5, emit=1.2)
    me = make_sphere_mesh("flake", 0.045, 8, 6)
    for i in range(160):
        x = rnd.uniform(-7, 7); y = rnd.uniform(-6, 10); z0 = rnd.uniform(0, 16)
        speed = rnd.uniform(0.35, 0.8)
        o = mesh_obj("flake", me, (x, y, z0), m)
        o.scale = (rnd.uniform(0.6, 1.6),) * 3
        dur = nframes / FPS
        z1 = z0 - speed * dur
        o.keyframe_insert("location", frame=0)
        o.location = (x + rnd.uniform(-0.6, 0.6), y, z1)
        o.keyframe_insert("location", frame=nframes - 1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shape", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--frames", default="")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--orn", default="ball", choices=["ball", "bell"])
    ap.add_argument("--song", default="jingle_bells", choices=sorted(SONGS))
    a = ap.parse_args(argv)
    clear()
    global ORN, SONG
    ORN, SONG = a.orn, a.song
    events, nframes = build(a.shape)
    setup_lights_camera(a.scale, a.samples)
    os.makedirs(a.out, exist_ok=True)
    json.dump({"fps": FPS, "frames": nframes, "events": events, "song": SONG}, open(os.path.join(a.out, "events.json"), "w"))
    lo, hi = 0, nframes - 1
    if a.frames:
        lo, hi = map(int, a.frames.split("-"))
    sc = bpy.context.scene
    import time
    t0 = time.time()
    for f in range(lo, hi + 1, a.step):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(a.out, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f % 30 == 0:
            print(a.shape, "frame", f, "/", hi, round(time.time() - t0), "s", flush=True)
    print("done", a.shape, nframes, "frames", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
