"""
Exporta uma cena (.blend salvo pelos scripts com --save) para o 3D da página:
GLB leve com texturas WebP, impostores das árvores, céu e um JSON com as
vistas de câmera, a direção do sol e os impostores.

Uso:
  blender -b out/web/casa.blend -P export_web.py -- --scene casa

Saída em public/models/arquitetura-3d/:
  <cena>.glb, <cena>.json, veg/<coleção>.webp, ceu-<cena>.webp

Coordenadas: o JSON já vem no sistema do three.js (Y para cima):
three (x, y, z) = Blender (x, z, -y).
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'models', 'arquitetura-3d'))
CACHE = os.path.join(HERE, 'out', 'web', 'tex')
TEX_SIZE = 512
IMPOSTOR_TRIS = 40000  # coleção com mais triângulos que isso vira impostor
IMPOSTOR_TOTAL = 200000  # ou quando as cópias somadas passam disso


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opt = {'scene': None, 'no_impostors': '--no-impostors' in a, 'lightmap': '--lightmap' in a}
    if '--scene' in a:
        opt['scene'] = a[a.index('--scene') + 1]
    return opt


def t3(v):
    """Blender -> three.js."""
    return [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]


def tris_of(coll):
    n = 0
    for o in coll.all_objects:
        if o.type == 'MESH':
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


# ---------------------------------------------------------------------------
# Câmeras, sol e céu
# ---------------------------------------------------------------------------


def camera_views(aspect=1.6):
    views = {}
    for ob in bpy.data.objects:
        if ob.type != 'CAMERA':
            continue
        cam = ob.data
        name = ob.name.removeprefix('cam_')
        pos = Vector(ob.location)
        if cam.type == 'ORTHO':
            views[name] = {'position': t3(pos), 'target': t3((pos.x, pos.y, 0.0)), 'ortho': round(cam.ortho_scale, 3)}
            continue
        fov = math.degrees(cam.angle_y)
        target = Vector(ob.get('arq_target', (0, 0, 0)))
        shift = float(ob.get('arq_shift', 0.0))
        if shift:
            # deslocamento de lente -> mira mais alta (aproximação)
            d = (target - pos).length
            target.z += shift * aspect * 2 * d * math.tan(math.radians(fov) / 2)
        views[name] = {'position': t3(pos), 'target': t3(target), 'fov': round(fov, 2)}
    return views


def sky_and_sun(scene_name):
    w = bpy.context.scene.world
    nt = w.node_tree
    env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT')
    mp = next(n for n in nt.nodes if n.type == 'MAPPING')
    rot = mp.inputs['Rotation'].default_value[2]
    img = env.image
    W, H = img.size
    px = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(H, W, 4)
    lum = px[..., :3].sum(axis=2)
    y, x = np.unravel_index(np.argmax(lum), lum.shape)
    u, v = (x + 0.5) / W, (y + 0.5) / H
    el = (v - 0.5) * math.pi
    phi = 2 * math.pi * (1 - u) - rot  # azimute do sol no mundo (Blender)
    sun = Vector((math.cos(el) * math.cos(phi), math.cos(el) * math.sin(phi), math.sin(el)))
    # céu para o three: equirretangular girado (u_three = u_blender - 0,5 + rot/2π)
    small = px.reshape(H // 2, 2, W // 2, 2, 4).mean(axis=(1, 3))
    h2, w2 = small.shape[:2]
    shift = int(round(w2 * (0.5 - rot / (2 * math.pi)))) % w2
    small = np.roll(small, -shift, axis=1)
    small[..., 3] = 1.0
    out = bpy.data.images.new('ceu_web', w2, h2, float_buffer=True, alpha=False)
    out.pixels.foreach_set(small.ravel())
    sc = bpy.context.scene
    st = sc.render.image_settings
    old = (st.file_format, st.color_mode)
    st.file_format = 'WEBP'
    st.color_mode = 'RGB'
    st.quality = 82
    path = os.path.join(OUT, f'ceu-{scene_name}.webp')
    out.save_render(path, scene=sc)
    st.file_format, st.color_mode = old
    print('ceu', path)
    return {'direction': t3(sun), 'elevation': round(math.degrees(el), 2)}


# ---------------------------------------------------------------------------
# Impostores (árvores e arbustos pesados)
# ---------------------------------------------------------------------------


def coll_bounds(coll):
    mins = Vector((1e9,) * 3)
    maxs = Vector((-1e9,) * 3)
    for o in coll.all_objects:
        if o.type != 'MESH':
            continue
        for corner in o.bound_box:
            p = o.matrix_world @ Vector(corner) - Vector(coll.instance_offset)
            mins = Vector(map(min, mins, p))
            maxs = Vector(map(max, maxs, p))
    return mins, maxs


def ortho_cam(loc, rot, scale):
    cam = bpy.data.cameras.new('imp_cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = scale
    cam.clip_start = 0.1
    cam.clip_end = 1000
    ob = bpy.data.objects.new('imp_cam', cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def render_tiles(shots, res, path):
    """Renderiza cada (câmera) num quadro res×res e junta lado a lado."""
    sc = bpy.context.scene
    sc.render.resolution_x = res[0]
    sc.render.resolution_y = res[1]
    tiles = []
    for i, cam in enumerate(shots):
        sc.camera = cam
        fp = os.path.join(CACHE, f'_tile{i}.png')
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(fp)
        a = np.empty(res[0] * res[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        tiles.append(a.reshape(res[1], res[0], 4))
        bpy.data.images.remove(im)
    atlas = np.concatenate(tiles, axis=1)
    img = bpy.data.images.new('atlas', atlas.shape[1], atlas.shape[0], alpha=True)
    img.pixels.foreach_set(atlas.ravel())
    img.filepath_raw = path
    img.file_format = 'WEBP' if path.endswith('.webp') else 'PNG'
    img.save()
    bpy.data.images.remove(img)


def hide_all():
    state = {o.name: o.hide_render for o in bpy.context.scene.objects}
    for o in bpy.context.scene.objects:
        o.hide_render = True
    return state


def restore(state):
    for o in bpy.context.scene.objects:
        if o.name in state:
            o.hide_render = state[o.name]


def impostor(coll, out_dir):
    """Três vistas ortográficas (frente, lado, topo) da coleção, num atlas."""
    path = os.path.join(out_dir, f'{coll.name}.webp')
    mins, maxs = coll_bounds(coll)
    size = maxs - mins
    c = (mins + maxs) / 2
    sv = max(size.x, size.y, size.z) * 1.04
    st = max(size.x, size.y) * 1.04
    meta = {
        'tex': f'veg/{coll.name}.webp',
        'sv': round(sv, 3),  # lado dos quadros verticais (m)
        'st': round(st, 3),  # lado do quadro de topo (m)
        'c': t3(c),  # centro, em coordenadas locais do three
        'top': round(mins.z + size.z * 0.62 - 0.0, 3),  # altura do plano de topo
    }
    if os.path.exists(path):
        return meta
    state = hide_all()
    coll.hide_render = False  # coleções desligadas no render viram atlas vazio
    inst = bpy.data.objects.new('imp_inst', None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = coll
    bpy.context.scene.collection.objects.link(inst)
    far = 200
    shots = [
        ortho_cam((c.x, mins.y - far, c.z), (math.radians(90), 0, 0), sv),
        ortho_cam((maxs.x + far, c.y, c.z), (math.radians(90), 0, math.radians(90)), sv),
        ortho_cam((c.x, c.y, maxs.z + far), (0, 0, 0), st),
    ]
    render_tiles(shots, (512, 512), path)
    for ob in shots + [inst]:
        bpy.data.objects.remove(ob)
    restore(state)
    print('impostor', coll.name, meta)
    return meta


def hedge_textures(core, holder, scene_name):
    """Textura da cerca viva: um trecho de 2 m visto de lado e de cima."""
    side = os.path.join(CACHE, f'{scene_name}-cerca-lado.png')
    top = os.path.join(CACHE, f'{scene_name}-cerca-topo.png')
    mw = core.matrix_world
    pts = [mw @ Vector(v) for v in core.bound_box]
    mn = Vector(map(min, *pts))
    mx = Vector(map(max, *pts))
    along_x = (mx.x - mn.x) >= (mx.y - mn.y)
    h = mx.z - mn.z + 0.35
    depth = (mx.y - mn.y if along_x else mx.x - mn.x) + 0.5
    c = (mn + mx) / 2
    if not (os.path.exists(side) and os.path.exists(top)):
        state = hide_all()
        core.hide_render = False
        holder.hide_render = False
        sc = bpy.context.scene
        far = 100
        if along_x:
            cam_s = ortho_cam((c.x, mn.y - far, mn.z + h / 2), (math.radians(90), 0, 0), max(2.0, h))
            cam_t = ortho_cam((c.x, c.y, mx.z + far), (0, 0, 0), max(2.0, depth))
        else:
            cam_s = ortho_cam((mx.x + far, c.y, mn.z + h / 2), (math.radians(90), 0, math.radians(90)), max(2.0, h))
            cam_t = ortho_cam((c.x, c.y, mx.z + far), (0, 0, math.radians(90)), max(2.0, depth))
        for cam, fp, res in ((cam_s, side, (512, int(512 * h / 2.0))), (cam_t, top, (512, int(512 * depth / 2.0)))):
            if res[1] > 512:  # o lado maior manda no ortho_scale
                res = (int(512 * 512 / res[1]), 512)
            sc.render.resolution_x, sc.render.resolution_y = res
            sc.camera = cam
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam)
        restore(state)
    return side, top, h, depth


# ---------------------------------------------------------------------------
# Materiais
# ---------------------------------------------------------------------------


def srgb_to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(a):
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - 0.055)


def hsv_saturation(rgb, sat):
    """Saturação como o nó Hue/Saturation do Blender (em HSV, linear): o
    valor (canal mais forte) fica, não a luminância. Dessaturar uma textura
    avermelhada dá um cinza claro, não escuro."""
    v = rgb.max(axis=-1, keepdims=True)
    return v - (v - rgb) * sat


def processed_texture(tex, tint, sat):
    """Difusa do Poly Haven reduzida, com saturação e tom já aplicados."""
    key = f'{tex}_hsv{sat:.2f}_' + '_'.join(f'{t:.2f}' for t in tint)
    fp = os.path.join(CACHE, f'{key}.png')
    if not os.path.exists(fp):
        folder = f'{lib.ASSETS}/textures/{tex}'
        src = next(f'{folder}/{tex}_diff_2k.{e}' for e in ('jpg', 'png') if os.path.exists(f'{folder}/{tex}_diff_2k.{e}'))
        im = bpy.data.images.load(src)
        im.scale(TEX_SIZE, TEX_SIZE)
        a = np.empty(TEX_SIZE * TEX_SIZE * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        # pixels de imagem sRGB vêm lineares em float? Não: para byte images o
        # foreach_get devolve os valores já em sRGB normalizado.
        rgb = srgb_to_lin(a[:, :3])
        if sat != 1.0:
            rgb = hsv_saturation(rgb, sat)
        rgb = np.clip(rgb * np.array(tint), 0, 1)
        a[:, :3] = lin_to_srgb(rgb)
        a[:, 3] = 1
        out = bpy.data.images.new(key, TEX_SIZE, TEX_SIZE)
        out.pixels.foreach_set(a.ravel())
        out.filepath_raw = fp
        out.file_format = 'PNG'
        out.save()
        bpy.data.images.remove(out)
        bpy.data.images.remove(im)
    return bpy.data.images.load(fp, check_existing=True)


def mean_roughness(tex, rs, ra):
    folder = f'{lib.ASSETS}/textures/{tex}'
    for e in ('jpg', 'png'):
        fp = f'{folder}/{tex}_rough_2k.{e}'
        if os.path.exists(fp):
            im = bpy.data.images.load(fp, check_existing=True)
            im.scale(64, 64)
            a = np.empty(64 * 64 * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            return float(np.clip(a.reshape(-1, 4)[:, 0].mean() * rs + ra, 0.05, 1))
    return 0.6


def simple_material(m, image=None, color=None, rough=None, metal=None, alpha=None, emit=None, kind=None):
    """Troca a árvore de nós por uma que o exportador glTF entende direto."""
    old = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
    get = (lambda k, d: old.inputs[k].default_value if old else d)
    linked = old is not None and old.inputs['Base Color'].is_linked
    base = color or (tuple(m.diffuse_color)[:3] if linked else tuple(get('Base Color', (0.7, 0.7, 0.7, 1)))[:3])
    r = rough if rough is not None else get('Roughness', 0.5)
    mt = metal if metal is not None else get('Metallic', 0.0)
    em_c = tuple(get('Emission Color', (0, 0, 0, 1)))[:3]
    em_s = get('Emission Strength', 0.0)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Roughness'].default_value = r
    p.inputs['Metallic'].default_value = mt
    if image:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = image
        uv = nt.nodes.new('ShaderNodeUVMap')
        uv.uv_map = 'UVMap'
        nt.links.new(uv.outputs['UV'], t.inputs['Vector'])
        nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
        if alpha == 'clip':
            nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    elif alpha is not None and alpha != 'clip':
        p.inputs['Alpha'].default_value = alpha
    if emit is not None or (em_s and max(em_c) > 0):
        c, s = emit or (em_c, em_s)
        p.inputs['Emission Color'].default_value = (*c, 1)
        p.inputs['Emission Strength'].default_value = min(s, 6.0)
    if kind:
        m['arq_kind'] = kind


def image_mean(img, channel=0):
    w, h = img.size
    if not w:
        return None
    a = np.empty(w * h * img.channels, dtype=np.float32)
    img.pixels.foreach_get(a)
    return float(a.reshape(-1, img.channels)[:, min(channel, img.channels - 1)].mean())


def strip_maps(m):
    """Modelos do Poly Haven: mantém a textura de cor e troca rugosidade,
    metal e normal por valores médios (bem mais leve na web)."""
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p:
        return
    for sock, ch in (('Roughness', 1), ('Metallic', 2)):
        inp = p.inputs[sock]
        if not inp.is_linked:
            continue
        src = inp.links[0].from_node
        val = None
        if src.type == 'TEX_IMAGE' and src.image:
            val = image_mean(src.image, 0)
        elif src.type in ('SEPARATE_COLOR', 'SEPRGB', 'SEPARATE_RGB'):
            up = src.inputs[0].links[0].from_node if src.inputs[0].is_linked else None
            idx = {'Red': 0, 'Green': 1, 'Blue': 2, 'R': 0, 'G': 1, 'B': 2}.get(inp.links[0].from_socket.name, ch)
            if up is not None and up.type == 'TEX_IMAGE' and up.image:
                val = image_mean(up.image, idx)
        for lk in list(inp.links):
            nt.links.remove(lk)
        inp.default_value = val if val is not None else (0.6 if sock == 'Roughness' else 0.0)
    nrm = p.inputs['Normal']
    for lk in list(nrm.links):
        nt.links.remove(lk)


def convert_materials(used):
    textured = {}
    for m in used:
        kind = m.get('arq_kind')
        if kind == 'glass':
            col = tuple(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value)[:3]
            simple_material(m, color=col, rough=0.04, metal=0.0, kind='glass')
        elif kind == 'water':
            simple_material(m, color=(0.16, 0.42, 0.46), rough=0.02, metal=0.0, kind='water')
        elif kind == 'solar':
            simple_material(m, color=(0.025, 0.04, 0.075), rough=0.18, metal=0.35, kind='solar')
        elif kind == 'facade':
            simple_material(m, color=(0.6, 0.6, 0.58), rough=0.8, metal=0.0, kind='facade')
        elif kind == 'fence':
            simple_material(m, color=(0.55, 0.56, 0.57), rough=0.4, metal=0.8, kind='fence')
        elif kind == 'hedge':
            continue
        elif 'arq_tex' in m:
            img = processed_texture(m['arq_tex'], tuple(m['arq_tint']), float(m['arq_sat']))
            rs, ra = m['arq_rough']
            simple_material(m, image=img, rough=mean_roughness(m['arq_tex'], rs, ra), metal=0.0)
            textured[m.name] = (float(m['arq_scale']), float(m['arq_rot']))
        elif m.use_nodes and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes):
            # cores lisas (pintura, metais, tecidos sem textura)
            simple_material(m)
        elif m.use_nodes:
            strip_maps(m)
    return textured


# ---------------------------------------------------------------------------
# Geometria
# ---------------------------------------------------------------------------


def box_uv(ob, textured):
    """UV por projeção em caixa nas coordenadas do objeto, como no Cycles."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap')
    mats = me.materials
    for f in bm.faces:
        m = mats[f.material_index] if f.material_index < len(mats) else None
        sc, rot = textured.get(m.name, (1.0, 0.0)) if m else (1.0, 0.0)
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        cr, sr = math.cos(rot), math.sin(rot)
        for lp in f.loops:
            co = lp.vert.co
            x, y = co.x * cr - co.y * sr, co.x * sr + co.y * cr
            z = co.z
            if ax == 2:
                u, v = x, y
            elif ax == 0:
                u, v = y, z
            else:
                u, v = x, z
            lp[uv].uv = (u / sc, v / sc)
    bm.to_mesh(me)
    bm.free()
    # o UV gerado vira o primeiro, que é o que o glTF exporta como TEXCOORD_0
    names = [l.name for l in me.uv_layers]
    for nm in names:
        if nm != 'UVMap':
            me.uv_layers.remove(me.uv_layers[nm])
    me.uv_layers.active = me.uv_layers['UVMap']


def hedge_box(core, side_img, top_img, h, depth):
    """Troca o miolo da cerca viva por uma caixa um pouco maior com as
    texturas renderizadas (recorte por alfa dá o contorno das folhas)."""
    mw = core.matrix_world
    pts = [mw @ Vector(v) for v in core.bound_box]
    mn = Vector(map(min, *pts))
    mx = Vector(map(max, *pts))
    along_x = (mx.x - mn.x) >= (mx.y - mn.y)
    pad = 0.25
    x0, x1 = mn.x - (0.1 if along_x else pad), mx.x + (0.1 if along_x else pad)
    y0, y1 = mn.y - (pad if along_x else 0.1), mx.y + (pad if along_x else 0.1)
    z0, z1 = mn.z, mn.z + h
    me = bpy.data.meshes.new(core.name + '_web')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    bottom = [f for f in bm.faces if f.normal.z < -0.5]
    bmesh.ops.delete(bm, geom=bottom, context='FACES')
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        if n.z > 0.5:
            f.material_index = 1
            for lp in f.loops:
                co = lp.vert.co
                a, b = (co.x, co.y - y0) if along_x else (co.y, x1 - co.x)
                lp[uv].uv = (a / 2.0, b / depth)
        else:
            f.material_index = 0
            for lp in f.loops:
                co = lp.vert.co
                a = co.x if abs(n.y) > 0.5 else co.y
                lp[uv].uv = (a / 2.0, (co.z - z0) / h)
    bm.to_mesh(me)
    bm.free()
    for nm, img in (('Cerca viva lado', side_img), ('Cerca viva topo', top_img)):
        m = bpy.data.materials.get(nm)
        if not m:
            m = bpy.data.materials.new(nm)
            m.use_nodes = True
            simple_material(m, image=bpy.data.images.load(img, check_existing=True), rough=0.85, metal=0.0, alpha='clip', kind='hedge')
        me.materials.append(m)
    ob = bpy.data.objects.new(core.name + '_web', me)
    for c in core.users_collection:
        c.objects.link(ob)
    return ob


def decimate_collection(coll, target=4000):
    """Simplifica os modelos instanciados direto na malha, para que as
    cópias continuem compartilhando a mesma geometria no glTF."""
    n = tris_of(coll)
    if n <= target:
        return
    ratio = max(0.12, target / n)
    done = set()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in coll.all_objects:
        if o.type != 'MESH' or o.data.name in done:
            continue
        d = o.modifiers.new('web', 'DECIMATE')
        d.ratio = ratio
        d.use_collapse_triangulate = True
        dg.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.remove(d)
        me.shade_smooth()
        old = o.data
        for other in coll.all_objects:
            if other.type == 'MESH' and other.data == old:
                other.data = me
        done.add(me.name)


def apply_and_join(objs, name):
    """Aplica modificadores e junta numa malha só (uma por material no glTF)."""
    objs = [o for o in objs if o.type in ('MESH', 'FONT', 'CURVE')]
    if not objs:
        return None
    src = [o.name for o in objs]
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        meshes.append(me)
    bm = bmesh.new()
    mats = []
    for me in meshes:
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m) if m else 0)
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    for me in meshes:
        bpy.data.meshes.remove(me)
    ob = bpy.data.objects.new(name + '_tmp', out)
    bpy.context.scene.collection.objects.link(ob)
    for o in objs:
        bpy.data.objects.remove(o)
    # o nome final só depois de apagar os originais (senão vira 'Nome.001')
    clash = bpy.data.objects.get(name)
    if clash:
        clash.name = name + '_old'
    ob.name = name
    out.name = name
    ob['src'] = src
    return ob


# ---------------------------------------------------------------------------
# Lightmap: segundo UV nas malhas fixas; o bake roda depois (bake_lm.py)
# ---------------------------------------------------------------------------

LM_SKIP = ('glass', 'water', 'fence')


def material_albedo(m):
    """Cor média (linear) do material, para o bake calcular a luz rebatida."""
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
    if p is None:
        return list(m.diffuse_color)[:3]
    inp = p.inputs['Base Color']
    if not inp.is_linked:
        return list(inp.default_value)[:3]
    node, seen = inp.links[0].from_node, 0
    while node is not None and node.type != 'TEX_IMAGE' and seen < 6:
        ins = [i for i in node.inputs if i.is_linked]
        node = ins[0].links[0].from_node if ins else None
        seen += 1
    img = node.image if node is not None and node.type == 'TEX_IMAGE' else None
    if img is None or not img.size[0]:
        return list(m.diffuse_color)[:3]
    a = np.empty(img.size[0] * img.size[1] * img.channels, dtype=np.float32)
    img.pixels.foreach_get(a)
    rgb = a.reshape(-1, img.channels)[::7, :3]
    if not img.is_float and img.colorspace_settings.name == 'sRGB':
        rgb = srgb_to_lin(rgb)
    return [float(x) for x in rgb.mean(axis=0)]


def lightmap_uv(ob):
    """UV 'LM' (TEXCOORD_1) com ilhas na mesma densidade, sem sobreposição.
    Vidro, água e tela ficam fora (colapsados fora do quadro)."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    base = me.uv_layers[0]
    lm = me.uv_layers.new(name='LM')
    me.uv_layers.active = lm
    base.active_render = True
    skip = {i for i, m in enumerate(me.materials) if m is not None and m.get('arq_kind') in LM_SKIP}
    for poly in me.polygons:
        poly.select = poly.material_index not in skip
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.object.mode_set(mode='OBJECT')
    for poly in me.polygons:
        poly.select = poly.material_index not in skip
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    data = me.uv_layers['LM'].data  # o modo de edição realoca as camadas: busca de novo
    for poly in me.polygons:
        if poly.material_index in skip:
            for li in poly.loop_indices:
                data[li].uv = (5.0, 5.0)
    me.uv_layers.active = me.uv_layers[0]
    area = sum(p.area for p in me.polygons if p.material_index not in skip)
    print('LM uv', ob.name, len(me.polygons), 'faces', round(area), 'm2')
    return area


def lightmap_prepare(scene_name, targets):
    """Cria o UV do lightmap e salva as malhas (com o albedo médio de cada
    material) num .blend que o bake_lm.py usa dentro da cena completa."""
    info = {}
    for ob in targets:
        for m in ob.data.materials:
            if m is not None and 'lm_albedo' not in m:
                m['lm_albedo'] = material_albedo(m)
        info[ob.name] = {'area': round(lightmap_uv(ob), 1)}
    path = os.path.join(HERE, 'out', 'web', f'{scene_name}-lm.blend')
    bpy.data.libraries.write(path, set(targets), fake_user=True)
    print('LM alvos', path, info)
    return info


def main():
    o = args()
    name = o['scene']
    os.makedirs(os.path.join(OUT, 'veg'), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    sc = bpy.context.scene
    meta = {'views': camera_views()}
    lib.setup_render(samples=48, width=512, height=512, exposure=sc.view_settings.exposure)
    sc.render.film_transparent = True
    meta['sun'] = sky_and_sun(name)

    # operandos de boolean e objetos fora do render: ficam até os recortes
    # serem aplicados e não entram no GLB
    skip = {m.object.name for ob in sc.objects for m in ob.modifiers if m.type == 'BOOLEAN' and m.object}
    skip |= {ob.name for ob in sc.objects if ob.type == 'MESH' and ob.hide_render}
    for c in list(bpy.data.collections):
        if c.name in ('ENTORNO', 'CIDADE'):
            for ob in list(c.all_objects):
                bpy.data.objects.remove(ob)
        elif c.name == 'FORRO':
            # forro vira uma camada própria, ligada só nas vistas internas
            for ob in c.all_objects:
                ob['arq_group'] = 'Forro'
    for ob in list(sc.objects):
        if ob.type in ('LIGHT', 'CAMERA') or ob.name in ('Apoio', 'Destaque') or ob.name.startswith(('Vizinho', 'Predio_vizinho')):
            bpy.data.objects.remove(ob)
            continue
        for m in [m for m in ob.modifiers if m.type == 'PARTICLE_SYSTEM']:
            ob.modifiers.remove(m)

    # cercas vivas: textura renderizada no lugar das folhas
    hedges = [ob for ob in sc.objects if ob.get('arq_hedge')]
    holders = {ob.name: ob for ob in sc.objects if ob.get('arq_drop')}
    if hedges:
        h0 = hedges[0]
        side, top, h, depth = hedge_textures(h0, holders.get(f'{h0.name}_folhas_obj'), name)
        for core in hedges:
            hb = hedge_box(core, side, top, h, depth)
            hb['arq_keep'] = True
            bpy.data.objects.remove(core)
    for ob in holders.values():
        bpy.data.objects.remove(ob)

    # vegetação pesada -> impostores; o resto dos modelos fica, simplificado
    insts = [ob for ob in sc.objects if ob.type == 'EMPTY' and ob.instance_type == 'COLLECTION' and ob.instance_collection]
    count = {}
    for ob in insts:
        count[ob.instance_collection.name] = count.get(ob.instance_collection.name, 0) + 1
    meta['impostors'] = {}
    imp_root = bpy.data.objects.new('Impostores', None)
    sc.collection.objects.link(imp_root)
    for ob in insts:
        coll = ob.instance_collection
        n = tris_of(coll)
        if n > IMPOSTOR_TRIS or n * count[coll.name] > IMPOSTOR_TOTAL:
            if coll.name not in meta['impostors']:
                meta['impostors'][coll.name] = impostor(coll, os.path.join(OUT, 'veg'))
            e = bpy.data.objects.new(f'imp_{coll.name}', None)
            e.matrix_world = ob.matrix_world.copy()
            e['imp'] = coll.name
            sc.collection.objects.link(e)
            e.parent = imp_root
            e.matrix_world = ob.matrix_world.copy()
            bpy.data.objects.remove(ob)
        else:
            decimate_collection(coll)

    # materiais simples + UV em caixa
    used = set()
    for ob in sc.objects:
        if ob.type in ('MESH', 'FONT', 'CURVE'):
            used.update(m for m in ob.data.materials if m)
    for coll in {ob.instance_collection for ob in sc.objects if ob.type == 'EMPTY' and ob.instance_collection}:
        for ob in coll.all_objects:
            if ob.type == 'MESH':
                for m in ob.data.materials:
                    if m:
                        used.add(m)
                        for n in (m.node_tree.nodes if m.use_nodes else []):
                            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > TEX_SIZE:
                                n.image.scale(TEX_SIZE, TEX_SIZE * n.image.size[1] // n.image.size[0])
    textured = convert_materials(used)

    loose = [ob for ob in sc.objects if ob.type in ('MESH', 'FONT', 'CURVE') and not ob.get('arq_keep') and ob.name not in skip]
    for ob in loose:
        if ob.type != 'MESH':
            continue
        if any(m and m.name in textured for m in ob.data.materials):
            if ob.data.users > 1:
                ob.data = ob.data.copy()
            box_uv(ob, textured)

    # faces coplanares viram uma só (gramados em grade, pisos, paredes)
    for ob in loose:
        if ob.type == 'MESH' and len(ob.data.polygons) > 12:
            d = ob.modifiers.new('plano', 'DECIMATE')
            d.decimate_type = 'DISSOLVE'
            d.angle_limit = math.radians(0.5)
            d.delimit = {'MATERIAL', 'UV'}

    # andares do prédio separados (clicáveis); o resto numa malha só
    floors = {}
    rest = []
    groups = {}
    for ob in loose:
        if ob.get('arq_group'):
            groups.setdefault(ob['arq_group'], []).append(ob)
            continue
        f = ob.get('andar')
        if f is None:
            for c in ob.users_collection:
                if c.name.startswith('Andar_'):
                    f = int(c.name.split('_')[1])
        (floors.setdefault(int(f), []) if f is not None else rest).append(ob)
    for f, objs in sorted(floors.items()):
        j = apply_and_join(objs, f'Andar_{f:02d}')
        if j:
            j['andar'] = f
    for gname, objs in groups.items():
        apply_and_join(objs, gname)
    keep = [ob for ob in sc.objects if ob.get('arq_keep')]
    if o['lightmap']:
        apply_and_join(keep, 'Cercas')
    else:
        rest += keep
    dropped = [ob for ob in sc.objects if ob.name in skip]
    big = [ob for ob in rest if max(ob.dimensions) > 150]
    terrain = apply_and_join(big, 'Terreno')
    arch = apply_and_join([ob for ob in rest if ob not in big], 'Arquitetura')
    for ob in dropped:
        bpy.data.objects.remove(ob)
    if o['lightmap']:
        targets = [ob for ob in (arch, terrain) if ob is not None]
        targets += [ob for ob in sc.objects if ob.type == 'MESH' and (ob.get('andar') is not None or ob.name in groups)]
        meta['lightmap'] = lightmap_prepare(name, targets)

    # dados só do bake não vão para o GLB
    for ob in sc.objects:
        if 'src' in ob:
            del ob['src']
    for m in bpy.data.materials:
        if 'lm_albedo' in m:
            del m['lm_albedo']

    path = os.path.join(OUT, f'{name}.glb')
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        export_image_format='WEBP',
        export_image_quality=80,
        export_extras=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_gpu_instances=False,
        use_visible=False,
    )
    with open(os.path.join(OUT, f'{name}.json'), 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('GLB', path, os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
