"""Bake de luz (lightmap) das malhas fixas, dentro da cena completa.

O export_web.py --lightmap junta a arquitetura em poucas malhas, cria nelas
um segundo UV ('LM') e as salva em out/web/<cena>-lm.blend. Este script abre
a cena original (com árvores de verdade, móveis, grama e luzes), troca as
peças de origem por essas malhas e calcula no Cycles a luz que chega em cada
ponto (direta + rebatida, sem a cor do material). No site, cor x lightmap
reproduz a iluminação do render.

Com --probes, renderiza também uma sonda de luz (panorama HDR) no meio de
cada vista pedida: nos interiores ela substitui o céu como ambiente dos
móveis, que não têm lightmap.

Uso:
  blender -b out/web/<cena>.blend -P bake_lm.py -- --scene casa [--size 4096] [--samples 512]
      [--probes interior[,sala]] [--probes-only]

Saída: public/models/arquitetura-3d/lm/<cena>-<malha>.webp (e -2k.webp),
lm/<cena>-sonda-<vista>.hdr e os blocos "lightmaps"/"light"/"probes" no
<cena>.json.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'models', 'arquitetura-3d'))
LM_DIR = os.path.join(OUT, 'lm')
CACHE = os.path.join(HERE, 'out', 'web', 'lm')
SKIP_KINDS = ('glass', 'water', 'fence')


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []

    def val(k, d):
        return type(d)(a[a.index(k) + 1]) if k in a else d
    probes = val('--probes', '')
    return {'scene': val('--scene', ''), 'size': val('--size', 4096), 'samples': val('--samples', 512),
            'probes': [p for p in probes.split(',') if p], 'probes_only': '--probes-only' in a}


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 0), 1 / 2.4) - 0.055)


# ---------------------------------------------------------------------------
# Cena
# ---------------------------------------------------------------------------


def hide_web_removed(sc):
    """O que o export_web apaga também não faz sombra no bake."""
    for c in bpy.data.collections:
        if c.name in ('ENTORNO', 'CIDADE'):
            for ob in c.all_objects:
                if ob is not None:
                    ob.hide_render = True
    for ob in sc.objects:
        if ob.name in ('Apoio', 'Destaque') or ob.name.startswith(('Vizinho', 'Predio_vizinho')):
            ob.hide_render = True


def load_targets(scene_name):
    path = os.path.join(HERE, 'out', 'web', f'{scene_name}-lm.blend')
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        names = [str(n) for n in src.objects]
        dst.objects = list(names)  # o Blender troca os itens desta lista pelos objetos
    targets = {}
    for name, ob in zip(names, dst.objects):
        bpy.context.scene.collection.objects.link(ob)
        ob.hide_render = False
        targets[name] = ob
    mine = set(targets.values())
    hidden = 0
    for ob in targets.values():
        for n in ob.get('src', []):
            o = bpy.data.objects.get(n)
            if o is not None and o not in mine:
                o.hide_render = True
                hidden += 1
    print('LM alvos', list(targets), 'peças escondidas', hidden)
    return targets


def bake_material(m, img):
    """Material só para o bake: difuso com a cor média; vidro e água deixam
    a luz passar."""
    kind = m.get('arq_kind') if m else None
    nm = bpy.data.materials.new(f'LMB_{m.name if m else "vazio"}')
    nm.use_nodes = True
    nt = nm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if kind in ('glass', 'water'):
        sh = nt.nodes.new('ShaderNodeBsdfTransparent')
    elif kind == 'fence':
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        df = nt.nodes.new('ShaderNodeBsdfDiffuse')
        sh = nt.nodes.new('ShaderNodeMixShader')
        sh.inputs['Fac'].default_value = 0.35
        nt.links.new(tr.outputs[0], sh.inputs[1])
        nt.links.new(df.outputs[0], sh.inputs[2])
    else:
        sh = nt.nodes.new('ShaderNodeBsdfDiffuse')
        alb = list(m.get('lm_albedo', (0.6, 0.6, 0.6))) if m else [0.6] * 3
        sh.inputs['Color'].default_value = (*[min(max(c, 0.0), 0.95) for c in alb[:3]], 1)
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.select = True
    nt.nodes.active = t
    return nm


# ---------------------------------------------------------------------------
# Céu: irradiância do sol e do céu (calibra as luzes do three)
# ---------------------------------------------------------------------------


def sky_light(sc, scene_name):
    nt = sc.world.node_tree
    env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT')
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    strength = bg.inputs['Strength'].default_value
    img = env.image
    W, H = img.size
    px = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    rgb = px.reshape(H, W, 4)[..., :3].astype(np.float64) * strength
    el = ((np.arange(H) + 0.5) / H - 0.5) * math.pi  # linha 0 = base
    dom = (2 * math.pi / W) * (math.pi / H) * np.cos(el)
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    upper = el > 0
    sun = lum > 100 * np.median(lum[upper])
    sun &= upper[:, None]
    w_sun = dom[:, None] * sun
    e_sun = (rgb * w_sun[..., None]).sum(axis=(0, 1))
    w_sky = (dom * np.sin(el) * upper)[:, None] * ~sun
    e_sky = float(((rgb * w_sky[..., None]).sum(axis=(0, 1)) @ np.array([0.2126, 0.7152, 0.0722])))

    # o céu do site (webp já com a transformação de cor): mesma integral
    tex = bpy.data.images.load(os.path.join(OUT, f'ceu-{scene_name}.webp'))
    tw, th = tex.size
    tp = np.empty(tw * th * tex.channels, dtype=np.float32)
    tex.pixels.foreach_get(tp)
    trgb = srgb_to_lin(tp.reshape(th, tw, tex.channels)[..., :3].astype(np.float64))
    tel = ((np.arange(th) + 0.5) / th - 0.5) * math.pi
    tw_up = ((2 * math.pi / tw) * (math.pi / th) * np.cos(tel) * np.sin(tel) * (tel > 0))[:, None]
    e_tex = float(((trgb * tw_up[..., None]).sum(axis=(0, 1))) @ np.array([0.2126, 0.7152, 0.0722]))
    e_sun_l = float(e_sun @ np.array([0.2126, 0.7152, 0.0722]))
    col = (e_sun / max(e_sun.max(), 1e-6)).tolist()
    light = {'sun': round(e_sun_l, 3), 'sunColor': [round(c, 3) for c in col], 'env': round(e_sky / max(e_tex, 1e-6), 3),
             'skyIrradiance': round(e_sky, 3)}
    print('luz', light)
    return light


# ---------------------------------------------------------------------------
# Bake
# ---------------------------------------------------------------------------


def denoise(img):
    """Denoiser do compositor numa cena vazia; volta à imagem crua se falhar."""
    w, h = img.size
    try:
        tmp = bpy.data.scenes.new('LM_denoise')
        tmp.render.engine = 'BLENDER_WORKBENCH'
        tmp.render.resolution_x, tmp.render.resolution_y = w, h
        tmp.render.resolution_percentage = 100
        cam = bpy.data.objects.new('LM_cam', bpy.data.cameras.new('LM_cam'))
        tmp.collection.objects.link(cam)
        tmp.camera = cam
        tree = bpy.data.node_groups.new('LM_denoise', 'CompositorNodeTree')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        n_img = tree.nodes.new('CompositorNodeImage')
        n_img.image = img
        dn = tree.nodes.new('CompositorNodeDenoise')
        go = tree.nodes.new('NodeGroupOutput')
        tree.links.new(n_img.outputs['Image'], dn.inputs['Image'])
        tree.links.new(dn.outputs['Image'], go.inputs[0])
        tmp.compositing_node_group = tree
        tmp.render.use_compositing = True
        st = tmp.render.image_settings
        st.file_format = 'OPEN_EXR'
        st.color_depth = '32'
        st.color_mode = 'RGBA'
        fp = os.path.join(CACHE, f'{img.name}_dn.exr')
        tmp.render.filepath = fp
        bpy.ops.render.render(write_still=True, scene=tmp.name)
        res = bpy.data.images.load(fp)
        a = np.empty(w * h * 4, dtype=np.float32)
        res.pixels.foreach_get(a)
        bpy.data.images.remove(res)
        bpy.data.scenes.remove(tmp)
        print('denoise ok', img.name)
        return a.reshape(h, w, 4)
    except Exception as e:  # noqa: BLE001
        print('denoise falhou, sem denoise:', e)
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(h, w, 4)


def save_webp(rgb, path, quality=88):
    h, w = rgb.shape[:2]
    a = np.ones((h, w, 4), dtype=np.float32)
    a[..., :3] = rgb
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(a.ravel())
    img.file_format = 'WEBP'
    img.filepath_raw = path
    try:
        img.save(filepath=path, quality=quality)
    except TypeError:
        img.save()
    bpy.data.images.remove(img)
    print('lightmap', path, os.path.getsize(path) // 1024, 'KB')


def prepare_target(name, ob, size, scene_name):
    """Imagem do lightmap e materiais de bake (todos antes do primeiro bake,
    para as outras malhas já refletirem a cor certa)."""
    img = bpy.data.images.new(f'LM_{scene_name}_{name}', size, size, alpha=True, float_buffer=True)
    img.generated_color = (0, 0, 0, 0)
    for slot in ob.material_slots:
        slot.material = bake_material(slot.material, img)
    ob['lm_image'] = img


# Cenas cuja luz muda por vista. No apartamento, maquete, planta e quartos são
# cortes sem forro (luz de cima) e a sala tem forro: duas versões da luz,
# trocadas por vista no site.
VARIANTS = {
    'apartamento': {
        'hide': ['Forro'],
        'alt': {'fechado': {'views': ['sala'], 'show': ['Forro'], 'targets': ['Arquitetura', 'Forro']}},
    },
}


def target_size(tname, size):
    """Resolução do lightmap: a arquitetura principal em `size`; andares e
    forro em 1K (área pequena); terreno e o resto em até 2K."""
    if tname == 'Arquitetura':
        return size
    if tname.startswith('Andar_') or tname == 'Forro':
        return min(size // 4, 1024)
    return min(size, 2048)


def swap_bake_image(ob, size, label):
    """Imagem nova para uma segunda versão do bake da mesma malha."""
    img = bpy.data.images.new(f'LM_{label}', size, size, alpha=True, float_buffer=True)
    img.generated_color = (0, 0, 0, 0)
    for slot in ob.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.image = img
    ob['lm_image'] = img


def bake_target(sc, name, ob, size, scene_name, suffix=''):
    os.makedirs(CACHE, exist_ok=True)
    img = ob['lm_image']
    me = ob.data
    me.uv_layers.active = me.uv_layers['LM']
    for o in sc.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    margin = max(4, size // 340)
    bk = sc.render.bake
    bk.margin = margin
    bk.margin_type = 'EXTEND'
    bk.use_clear = True
    bk.target = 'IMAGE_TEXTURES'
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, uv_layer='LM', margin=margin,
                        margin_type='EXTEND', use_clear=True, target='IMAGE_TEXTURES')
    raw = np.empty(size * size * 4, dtype=np.float32)
    img.pixels.foreach_get(raw)
    raw = raw.reshape(size, size, 4)
    covered = raw[..., 3] > 0.5
    px = denoise(img)[..., :3]
    px = np.maximum(px, 0)
    peak = px.max(axis=2)[covered] if covered.any() else px.max(axis=2).ravel()
    scale = float(max(1.0, np.percentile(peak, 99.5)))
    enc = lin_to_srgb(np.clip(px / scale, 0, 1))
    base = f'{scene_name}-{name}{suffix}'.lower()
    save_webp(enc, os.path.join(LM_DIR, f'{base}.webp'))
    small = px.reshape(size // 2, 2, size // 2, 2, 3).mean(axis=(1, 3))
    save_webp(lin_to_srgb(np.clip(small / scale, 0, 1)), os.path.join(LM_DIR, f'{base}-2k.webp' if size == 4096 else f'{base}-lite.webp'))
    return {'tex': f'lm/{base}.webp', 'lite': f'lm/{base}-2k.webp' if size == 4096 else f'lm/{base}-lite.webp',
            'scale': round(scale, 4)}


# ---------------------------------------------------------------------------
# Sonda de luz
# ---------------------------------------------------------------------------


# pontos livres (Blender) para a sonda; sem entrada, o meio da vista
PROBE_AT = {
    ('casa', 'interior'): (-2.4, 0.6, 1.5),  # entre a mesa de jantar e o sofá
}


def probe_position(scene_name, view_name, view):
    """Ponto da sonda: PROBE_AT ou o meio entre a câmera e o alvo (three -> Blender)."""
    if (scene_name, view_name) in PROBE_AT:
        return Vector(PROBE_AT[(scene_name, view_name)])
    p = [(a + b) / 2 for a, b in zip(view['position'], view['target'])]
    return Vector((p[0], -p[2], p[1]))


def render_probe(sc, scene_name, view_name, pos, face=128, samples=256):
    """Seis renders de 90° (cubo) a partir de `pos`, montados num panorama
    equirretangular na convenção do three (u = atan2(z, x), v = elevação),
    salvo em HDR linear."""
    cam = bpy.data.objects.new('Sonda', bpy.data.cameras.new('Sonda'))
    cam.data.lens_unit = 'FOV'
    cam.data.angle = math.pi / 2
    cam.data.clip_start = 0.02
    sc.collection.objects.link(cam)
    cam.location = pos
    cam.rotation_mode = 'QUATERNION'
    old_cam = sc.camera
    sc.camera = cam
    r = sc.render
    r.resolution_x = r.resolution_y = face
    r.resolution_percentage = 100
    r.film_transparent = False
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    st = r.image_settings
    st.file_format = 'OPEN_EXR'
    st.color_depth = '32'
    st.color_mode = 'RGB'
    faces = []
    for i, d in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
        q = Vector(d).to_track_quat('-Z', 'Y')
        cam.rotation_quaternion = q
        bpy.context.view_layer.update()
        fp = os.path.join(CACHE, f'sonda_{scene_name}_{view_name}_{i}.exr')
        r.filepath = fp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(fp)
        a = np.empty(face * face * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        faces.append((np.array(cam.matrix_world.to_3x3()), a.reshape(face, face, 4)[..., :3]))
    sc.camera = old_cam
    bpy.data.objects.remove(cam)

    W, H = face * 2, face
    el = ((np.arange(H) + 0.5) / H - 0.5) * math.pi  # linha 0 = base
    az = ((np.arange(W) + 0.5) / W - 0.5) * 2 * math.pi
    EL, AZ = np.meshgrid(el, az, indexing='ij')
    x3, y3, z3 = np.cos(EL) * np.cos(AZ), np.sin(EL), np.cos(EL) * np.sin(AZ)
    d = np.stack([x3, -z3, y3], axis=-1)  # three -> Blender
    pano = np.zeros((H, W, 3), dtype=np.float32)
    for R, img in faces:
        loc = d @ R  # = R^T d: direção no espaço da câmera
        fwd = -loc[..., 2]
        safe = np.maximum(fwd, 1e-9)
        sx, sy = loc[..., 0] / safe, loc[..., 1] / safe
        ok = (fwd > 0) & (np.abs(sx) <= 1) & (np.abs(sy) <= 1)
        px = np.clip(((sx + 1) / 2 * face).astype(int), 0, face - 1)
        py = np.clip(((sy + 1) / 2 * face).astype(int), 0, face - 1)
        pano[ok] = img[py[ok], px[ok]]
    out = np.ones((H, W, 4), dtype=np.float32)
    out[..., :3] = pano
    name = f'{scene_name}-sonda-{view_name}.hdr'
    path = os.path.join(LM_DIR, name)
    img = bpy.data.images.new(name, W, H, float_buffer=True, alpha=False)
    img.pixels.foreach_set(out.ravel())
    img.filepath_raw = path
    img.file_format = 'HDR'
    img.save()
    bpy.data.images.remove(img)
    print('sonda', path, os.path.getsize(path) // 1024, 'KB', 'média', pano.mean(axis=(0, 1)).round(3).tolist())
    return f'lm/{name}'


def main():
    o = args()
    name = o['scene']
    os.makedirs(LM_DIR, exist_ok=True)
    sc = bpy.context.scene
    lib.setup_render(samples=o['samples'], width=64, height=64)
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.sample_clamp_indirect = 4
    hide_web_removed(sc)
    meta_path = os.path.join(OUT, f'{name}.json')
    with open(meta_path, encoding='utf-8') as fh:
        meta = json.load(fh)
    if o['probes']:
        os.makedirs(CACHE, exist_ok=True)
        meta['probes'] = {v: render_probe(sc, name, v, probe_position(name, v, meta['views'][v])) for v in o['probes']}
        lib.setup_render(samples=o['samples'], width=64, height=64)
        sc.cycles.use_denoising = False
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.sample_clamp_indirect = 4
    if o['probes_only']:
        with open(meta_path, 'w', encoding='utf-8') as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=1)
        print('sondas ok', meta.get('probes'))
        return
    targets = load_targets(name)
    var = VARIANTS.get(name, {})
    for t in var.get('hide', []):
        targets[t].hide_render = True
    sizes = {t: target_size(t, o['size']) for t in targets}
    for tname, ob in targets.items():
        prepare_target(tname, ob, sizes[tname], name)
    lms = {}
    for tname, ob in targets.items():
        if tname not in var.get('hide', []):
            lms[tname] = bake_target(sc, tname, ob, sizes[tname], name)
    meta['lightmaps'] = lms
    alts = {}
    for vname, spec in var.get('alt', {}).items():
        for t in spec.get('show', []):
            targets[t].hide_render = False
        maps = {}
        for t in spec['targets']:
            if t in lms:
                swap_bake_image(targets[t], sizes[t], f'{name}_{t}_{vname}')
            maps[t] = bake_target(sc, t, targets[t], sizes[t], name, suffix=f'-{vname}')
        alts[vname] = {'views': spec['views'], 'maps': maps}
        for t in spec.get('show', []):
            targets[t].hide_render = True
    if alts:
        meta['lightmapVariants'] = alts
    else:
        meta.pop('lightmapVariants', None)
    meta['light'] = sky_light(sc, name)
    meta.pop('lightmap', None)
    with open(meta_path, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('LM ok', meta_path, lms)


if __name__ == '__main__':
    main()
