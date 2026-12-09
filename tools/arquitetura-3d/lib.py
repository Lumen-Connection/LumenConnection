"""
Biblioteca comum das cenas de Arquitetura 3D (Blender 5.x, Cycles).

Convenção: metros, Z para cima, rua em -Y. As cenas montam a geometria com
`box()` e afins (com chanfro, para as arestas pegarem luz), usam texturas
escaneadas do Poly Haven (CC0) em D:/HubLumen/assets-3d e instanciam modelos
de vegetação e mobiliário do mesmo acervo.

Coleções usadas na exportação para a web:
  ARQ   arquitetura e piso: vira textura com a luz já calculada (bake)
  VIDRO vidros e água: material em tempo real no navegador
  VEG   vegetação e móveis instanciados
  GRAMA tufos de grama: só no render
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ASSETS = os.environ.get('ARQ_ASSETS', 'D:/HubLumen/assets-3d')

# ---------------------------------------------------------------------------
# Cena, render e luz
# ---------------------------------------------------------------------------


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    for name in ('ARQ', 'VIDRO', 'VEG', 'GRAMA', 'LUZ'):
        col = bpy.data.collections.new(name)
        sc.collection.children.link(col)
    return sc


def col(name):
    return bpy.data.collections[name]


def setup_render(samples=256, width=1600, height=1000, exposure=0.6):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                break
        except TypeError:
            continue
    sc.cycles.device = 'GPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPTIX'
    except TypeError:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.sample_clamp_indirect = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'AgX - Base Contrast', 'None'):
        try:
            vs.look = look
            break
        except TypeError:
            continue
    vs.exposure = exposure


def hdri_sun_direction(img):
    """Direção (azimute, elevação) do pixel mais forte do HDRI: o sol."""
    import numpy as np
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    lum = px.reshape(h, w, 4)[..., :3].sum(axis=2)
    y, x = np.unravel_index(np.argmax(lum), lum.shape)
    u = (x + 0.5) / w
    v = (y + 0.5) / h  # 0 = base da imagem no Blender
    azimuth = (u - 0.5) * 2 * math.pi
    elevation = (v - 0.5) * math.pi
    return azimuth, elevation


def world(hdri='kloofendal_48d_partly_cloudy_puresky', strength=1.0, sun_azimuth_deg=None):
    """Céu HDRI. sun_azimuth_deg gira o céu para o sol vir dessa direção
    (0 = sol a +X, 90 = sol a +Y, ...). Devolve a elevação do sol em graus."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('Ceu')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    mp = nt.nodes.new('ShaderNodeMapping')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    path = f'{ASSETS}/hdri/{hdri}_4k.hdr'
    env.image = bpy.data.images.load(path, check_existing=True)
    az, el = hdri_sun_direction(env.image)
    rot = 0.0
    if sun_azimuth_deg is not None:
        # equiretangular do Blender: u = atan2(y, -x)/2π + 0.5, então o sol
        # do HDRI está no azimute 180° - a; a rotação do Mapping gira o
        # vetor de consulta, logo o céu gira no sentido contrário.
        current = 180.0 - math.degrees(az)
        rot = math.radians(current - sun_azimuth_deg)
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return math.degrees(el), rot


# ---------------------------------------------------------------------------
# Materiais
# ---------------------------------------------------------------------------


def _bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    p = nt.nodes.get('Principled BSDF')
    return nt, p


def mat_basic(name, color, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        p.inputs[k].default_value = v
    m.diffuse_color = (*color, 1)
    return m


def mat_paint(name, color=(0.82, 0.81, 0.78), rough=0.75, bump=0.15):
    """Pintura acrílica: cor lisa com textura fina de rolo e leve variação."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    fine = n.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 180
    fine.inputs['Detail'].default_value = 4
    big = n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 0.6
    l.new(tc.outputs['Object'], fine.inputs['Vector'])
    l.new(tc.outputs['Object'], big.inputs['Vector'])
    rng_ = n.new('ShaderNodeMapRange')
    rng_.inputs['To Min'].default_value = 0.96
    rng_.inputs['To Max'].default_value = 1.03
    l.new(big.outputs['Fac'], rng_.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    mix.inputs['A'].default_value = (*color, 1)
    l.new(rng_.outputs['Result'], mix.inputs['B'])
    l.new(mix.outputs['Result'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = 0.002
    l.new(fine.outputs['Fac'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*color, 1)
    return m


def cut(obj, cutter):
    """Recorta `obj` com `cutter` (booleano exato)."""
    m = obj.modifiers.new('Recorte', 'BOOLEAN')
    m.object = cutter
    m.operation = 'DIFFERENCE'
    m.solver = 'EXACT'
    obj.modifiers.move(len(obj.modifiers) - 1, 0)
    cutter.hide_render = True
    cutter.hide_viewport = True
    return m


def shadow_transparent(m):
    """Sombra atravessa o material (vidro, água): luz do sol entra nos
    ambientes e no fundo da piscina sem precisar de cáusticas."""
    nt = m.node_tree
    out = nt.nodes.get('Material Output')
    p = nt.nodes.get('Principled BSDF')
    lp = nt.nodes.new('ShaderNodeLightPath')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    nt.links.new(p.outputs['BSDF'], mix.inputs[1])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])


def mat_glass(name='Vidro', tint=(0.86, 0.93, 0.93), rough=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m['arq_kind'] = 'glass'
    nt, p = _bsdf(m)
    p.inputs['Base Color'].default_value = (*tint, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = 1.0
    p.inputs['IOR'].default_value = 1.5
    shadow_transparent(m)
    m['web'] = 'vidro'
    return m


def mat_water(name='Agua'):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m['arq_kind'] = 'water'
    nt, p = _bsdf(m)
    p.inputs['Base Color'].default_value = (0.62, 0.9, 0.97, 1)
    p.inputs['Roughness'].default_value = 0.02
    p.inputs['Transmission Weight'].default_value = 1.0
    p.inputs['IOR'].default_value = 1.333
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.2
    noise.inputs['Detail'].default_value = 6
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    bump.inputs['Distance'].default_value = 0.05
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    shadow_transparent(m)
    m['web'] = 'agua'
    return m


def mat_solar(name='Painel solar'):
    """Módulo fotovoltaico: células azul-escuras com a malha prateada."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m['arq_kind'] = 'solar'
    nt, p = _bsdf(m)
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 0.165
    br.inputs['Row Height'].default_value = 0.165
    br.inputs['Mortar Size'].default_value = 0.004
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Color1'].default_value = (0.012, 0.018, 0.04, 1)
    br.inputs['Color2'].default_value = (0.016, 0.022, 0.05, 1)
    br.inputs['Mortar'].default_value = (0.35, 0.36, 0.38, 1)
    l.new(tc.outputs['Object'], br.inputs['Vector'])
    l.new(br.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.12
    p.inputs['Coat Weight'].default_value = 0.6
    m.diffuse_color = (0.02, 0.03, 0.06, 1)
    return m


def mat_facade(name, wall=(0.7, 0.68, 0.64), glass=(0.06, 0.07, 0.08), bay=(3.0, 3.0), win=(0.6, 0.55)):
    """Fachada distante: grade de janelas (vidro escuro e reflexivo) sobre
    a pintura, em coordenadas do objeto. bay = módulo (largura, altura) em m;
    win = fração do módulo ocupada pela janela."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m['arq_kind'] = 'facade'
    nt, p = _bsdf(m)
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    # coordenada horizontal = x + y (serve para as duas orientações de face)
    hsum = n.new('ShaderNodeMath')
    hsum.operation = 'ADD'
    l.new(sep.outputs['X'], hsum.inputs[0])
    l.new(sep.outputs['Y'], hsum.inputs[1])

    def frac_mask(sock, size, frac):
        d = n.new('ShaderNodeMath')
        d.operation = 'DIVIDE'
        d.inputs[1].default_value = size
        l.new(sock, d.inputs[0])
        f = n.new('ShaderNodeMath')
        f.operation = 'FRACT'
        l.new(d.outputs['Value'], f.inputs[0])
        c = n.new('ShaderNodeMath')
        c.operation = 'LESS_THAN'
        c.inputs[1].default_value = frac
        l.new(f.outputs['Value'], c.inputs[0])
        return c.outputs['Value']

    mh = frac_mask(hsum.outputs['Value'], bay[0], win[0])
    mv = frac_mask(sep.outputs['Z'], bay[1], win[1])
    mm = n.new('ShaderNodeMath')
    mm.operation = 'MULTIPLY'
    l.new(mh, mm.inputs[0])
    l.new(mv, mm.inputs[1])
    # cada janela com um tom (vidro, cortina clara, persiana): índice da célula
    ih = n.new('ShaderNodeMath')
    ih.operation = 'DIVIDE'
    ih.inputs[1].default_value = bay[0]
    l.new(hsum.outputs['Value'], ih.inputs[0])
    fh = n.new('ShaderNodeMath')
    fh.operation = 'FLOOR'
    l.new(ih.outputs['Value'], fh.inputs[0])
    iv = n.new('ShaderNodeMath')
    iv.operation = 'DIVIDE'
    iv.inputs[1].default_value = bay[1]
    l.new(sep.outputs['Z'], iv.inputs[0])
    fv = n.new('ShaderNodeMath')
    fv.operation = 'FLOOR'
    l.new(iv.outputs['Value'], fv.inputs[0])
    oi = n.new('ShaderNodeObjectInfo')
    cmb = n.new('ShaderNodeCombineXYZ')
    l.new(fh.outputs['Value'], cmb.inputs['X'])
    l.new(fv.outputs['Value'], cmb.inputs['Y'])
    l.new(oi.outputs['Random'], cmb.inputs['Z'])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '3D'
    l.new(cmb.outputs['Vector'], wn.inputs['Vector'])
    gr = n.new('ShaderNodeValToRGB')
    el = gr.color_ramp.elements
    el[0].color = (*glass, 1)
    el[1].position = 0.75
    el[1].color = (glass[0] * 2.2, glass[1] * 2.4, glass[2] * 2.8, 1)
    e2 = el.new(0.8)
    e2.color = (0.42, 0.4, 0.36, 1)
    e3 = el.new(0.93)
    e3.color = (0.62, 0.6, 0.56, 1)
    gr.color_ramp.interpolation = 'CONSTANT'
    l.new(wn.outputs['Value'], gr.inputs['Fac'])
    # laje marcada a cada andar
    band = frac_mask(sep.outputs['Z'], bay[1], 0.1)
    wall_mix = n.new('ShaderNodeMix')
    wall_mix.data_type = 'RGBA'
    l.new(band, wall_mix.inputs['Factor'])
    wall_mix.inputs['A'].default_value = (*wall, 1)
    wall_mix.inputs['B'].default_value = (wall[0] * 0.8, wall[1] * 0.8, wall[2] * 0.8, 1)
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(mm.outputs['Value'], mix.inputs['Factor'])
    l.new(wall_mix.outputs['Result'], mix.inputs['A'])
    l.new(gr.outputs['Color'], mix.inputs['B'])
    # névoa: quanto mais longe, mais a cor se aproxima do tom do céu
    cd = n.new('ShaderNodeCameraData')
    dv = n.new('ShaderNodeMath')
    dv.operation = 'DIVIDE'
    dv.inputs[1].default_value = -320.0
    l.new(cd.outputs['View Distance'], dv.inputs[0])
    ex = n.new('ShaderNodeMath')
    ex.operation = 'EXPONENT'
    l.new(dv.outputs['Value'], ex.inputs[0])
    inv = n.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    l.new(ex.outputs['Value'], inv.inputs[1])
    haze = n.new('ShaderNodeMix')
    haze.data_type = 'RGBA'
    l.new(inv.outputs['Value'], haze.inputs['Factor'])
    l.new(mix.outputs['Result'], haze.inputs['A'])
    haze.inputs['B'].default_value = (0.5, 0.56, 0.64, 1)
    l.new(haze.outputs['Result'], p.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = 0.8
    rr.inputs['To Max'].default_value = 0.08
    l.new(mm.outputs['Value'], rr.inputs['Value'])
    l.new(rr.outputs['Result'], p.inputs['Roughness'])
    m.diffuse_color = (*wall, 1)
    return m


def mat_emit(name, color=(1.0, 0.85, 0.65), strength=8.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Emission Color'].default_value = (*color, 1)
    p.inputs['Emission Strength'].default_value = strength
    return m


def mat_tex(name, tex, scale=1.0, tint=None, rough_scale=1.0, rough_add=0.0, normal=1.0, variation=0.15, rot=0.0, sat=1.0):
    """Material PBR com textura do Poly Haven projetada em caixa sobre as
    coordenadas do objeto (metros), para não depender de UV.
    `scale` = tamanho real, em metros, de uma repetição da textura.
    `variation` escurece/clareia manchas grandes para quebrar a repetição."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    nodes, links = nt.nodes, nt.links
    folder = f'{ASSETS}/textures/{tex}'
    # parâmetros guardados para a exportação web (export_web.py)
    m['arq_tex'] = tex
    m['arq_scale'] = scale
    m['arq_tint'] = list(tint or (1.0, 1.0, 1.0))
    m['arq_sat'] = sat
    m['arq_rot'] = rot
    m['arq_rough'] = [rough_scale, rough_add]

    def img(kind, color=True):
        for ext in ('jpg', 'png'):
            fp = f'{folder}/{tex}_{kind}_2k.{ext}'
            if os.path.exists(fp):
                n = nodes.new('ShaderNodeTexImage')
                n.image = bpy.data.images.load(fp, check_existing=True)
                if not color:
                    n.image.colorspace_settings.name = 'Non-Color'
                n.projection = 'BOX'
                n.projection_blend = 0.25
                return n
        return None

    tc = nodes.new('ShaderNodeTexCoord')
    mp = nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / scale, 1 / scale, 1 / scale)
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    links.new(tc.outputs['Object'], mp.inputs['Vector'])

    diff = img('diff')
    col_out = None
    if diff:
        links.new(mp.outputs['Vector'], diff.inputs['Vector'])
        col_out = diff.outputs['Color']
        if sat != 1.0:
            hs = nodes.new('ShaderNodeHueSaturation')
            hs.inputs['Saturation'].default_value = sat
            links.new(col_out, hs.inputs['Color'])
            col_out = hs.outputs['Color']
        if tint:
            mix = nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            links.new(col_out, mix.inputs['A'])
            mix.inputs['B'].default_value = (*tint, 1)
            col_out = mix.outputs['Result']
        if variation:
            noise = nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value = 0.35
            noise.inputs['Detail'].default_value = 2
            links.new(tc.outputs['Object'], noise.inputs['Vector'])
            ramp = nodes.new('ShaderNodeMapRange')
            ramp.inputs['To Min'].default_value = 1 - variation
            ramp.inputs['To Max'].default_value = 1 + variation * 0.6
            links.new(noise.outputs['Fac'], ramp.inputs['Value'])
            mul = nodes.new('ShaderNodeMix')
            mul.data_type = 'RGBA'
            mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1.0
            links.new(col_out, mul.inputs['A'])
            links.new(ramp.outputs['Result'], mul.inputs['B'])
            col_out = mul.outputs['Result']
        links.new(col_out, p.inputs['Base Color'])
    rough = img('rough', False)
    if rough:
        links.new(mp.outputs['Vector'], rough.inputs['Vector'])
        mr = nodes.new('ShaderNodeMath')
        mr.operation = 'MULTIPLY_ADD'
        mr.inputs[1].default_value = rough_scale
        mr.inputs[2].default_value = rough_add
        mr.use_clamp = True
        links.new(rough.outputs['Color'], mr.inputs[0])
        links.new(mr.outputs['Value'], p.inputs['Roughness'])
    nor = img('nor_gl', False)
    if nor and normal > 0:
        links.new(mp.outputs['Vector'], nor.inputs['Vector'])
        nm = nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = normal
        links.new(nor.outputs['Color'], nm.inputs['Color'])
        links.new(nm.outputs['Normal'], p.inputs['Normal'])
    if diff:
        m.diffuse_color = (*(tint or (0.7, 0.7, 0.7)), 1)
    return m


# ---------------------------------------------------------------------------
# Geometria
# ---------------------------------------------------------------------------


def _link(obj, collection):
    (col(collection) if isinstance(collection, str) else collection).objects.link(obj)


def box(name, sx, sy, sz, x=0.0, y=0.0, z=0.0, mat=None, bevel=0.008, collection='ARQ', rot_z=0.0):
    """Caixa sx×sy×sz com a base em z, centrada em x/y."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z = (v.co.z + 0.5) * sz
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, rot_z)
    if mat:
        me.materials.append(mat)
    if bevel and min(sx, sy, sz) > bevel * 2.5:
        bv = ob.modifiers.new('Chanfro', 'BEVEL')
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = 'ANGLE'
        bv.harden_normals = False
    _link(ob, collection)
    return ob


def cyl(name, r, h, x=0.0, y=0.0, z=0.0, mat=None, seg=24, collection='ARQ', r_top=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r_top is None else r_top, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = abs(poly.normal.z) < 0.5
    ob = bpy.data.objects.new(name, me)
    ob.location = (x, y, z)
    if mat:
        me.materials.append(mat)
    _link(ob, collection)
    return ob


def plane(name, sx, sy, x=0.0, y=0.0, z=0.0, mat=None, collection='ARQ', subdiv=0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=max(1, subdiv), y_segments=max(1, subdiv), size=0.5)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (x, y, z)
    if mat:
        me.materials.append(mat)
    _link(ob, collection)
    return ob


def plane_hole(name, size, hole, z=0.0, mat=None, collection='ARQ'):
    """Plano quadrado `size` com um furo retangular hole=(x0, x1, y0, y1)."""
    h = size / 2
    x0, x1, y0, y1 = hole
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    o = [bm.verts.new(c) for c in ((-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))]
    i = [bm.verts.new(c) for c in ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))]
    for k in range(4):
        bm.faces.new((o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (0, 0, z)
    if mat:
        me.materials.append(mat)
    _link(ob, collection)
    return ob


def spot(name, x, y, z, energy=25.0, color=(1.0, 0.78, 0.55), size_deg=100, blend=0.7, radius=0.03):
    """Spot embutido apontado para baixo."""
    li = bpy.data.lights.new(name, 'SPOT')
    li.energy = energy
    li.color = color
    li.spot_size = math.radians(size_deg)
    li.spot_blend = blend
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    ob.location = (x, y, z)
    _link(ob, 'LUZ')
    return ob


def lawn_grid(name, x0, x1, y0, y1, exclude=(), cell=0.5, z=0.0, mat=None, collection='ARQ'):
    """Gramado em células de `cell` m, sem as áreas de `exclude`
    [(xa, xb, ya, yb), ...]: a grama não nasce sob pisos, deck e piscina."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    nx = int(round((x1 - x0) / cell))
    ny = int(round((y1 - y0) / cell))
    verts = {}

    def v(i, j):
        k = (i, j)
        if k not in verts:
            verts[k] = bm.verts.new((x0 + i * cell, y0 + j * cell, 0))
        return verts[k]

    for i in range(nx):
        for j in range(ny):
            cx = x0 + (i + 0.5) * cell
            cy = y0 + (j + 0.5) * cell
            if any(a <= cx <= b and c <= cy <= d for a, b, c, d in exclude):
                continue
            bm.faces.new((v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (0, 0, z)
    if mat:
        me.materials.append(mat)
    _link(ob, collection)
    return ob


def window(name, w, h, x, y, z, rot_z=0.0, panes=1, frame=0.05, depth=0.06, mat_frame=None, mat_glass=None, collection='ARQ'):
    """Esquadria de alumínio com vidro, no plano XZ (normal -Y), pela base.
    Gira em Z para as outras fachadas."""
    parts = []
    f = frame
    parts.append(box(f'{name}_base', w, depth, f, 0, 0, 0, mat_frame, 0.003, collection))
    parts.append(box(f'{name}_topo', w, depth, f, 0, 0, h - f, mat_frame, 0.003, collection))
    parts.append(box(f'{name}_esq', f, depth, h, -w / 2 + f / 2, 0, 0, mat_frame, 0.003, collection))
    parts.append(box(f'{name}_dir', f, depth, h, w / 2 - f / 2, 0, 0, mat_frame, 0.003, collection))
    pw = (w - f * 2) / panes
    for i in range(1, panes):
        parts.append(box(f'{name}_mont{i}', f * 0.8, depth, h, -w / 2 + f + pw * i, 0, 0, mat_frame, 0.003, collection))
    glass = box(f'{name}_vidro', w - f, 0.012, h - f, 0, 0, f / 2, mat_glass, 0, 'VIDRO')
    parts.append(glass)
    root = bpy.data.objects.new(name, None)
    _link(root, collection)
    for p in parts:
        p.parent = root
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, rot_z)
    return root


# ---------------------------------------------------------------------------
# Modelos do Poly Haven
# ---------------------------------------------------------------------------

_loaded = {}


def asset(name, lod=None, collection_name=None):
    """Carrega a coleção de um modelo (uma vez) e devolve a coleção, fora da cena.
    `lod` escolhe a coleção '<nome>_LODn' quando existe."""
    key = (name, lod, collection_name)
    if key in _loaded:
        return _loaded[key]
    folder = f'{ASSETS}/models/{name}'
    path = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.blend')][0]
    want = collection_name or (f'{name}_LOD{lod}' if lod is not None else name)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        names = list(src.collections)
        pick = want if want in names else (name if name in names else names[0])
        dst.collections = [pick]
    c = dst.collections[0]
    # alguns modelos vêm com deslocamento de instância: zera para que o
    # ponto de inserção seja a origem do modelo
    c.instance_offset = (0, 0, 0)
    # alguns arquivos trazem a coleção desligada no render (instâncias somem)
    c.hide_render = False
    _loaded[key] = c
    return c


def variant(name, suffix, lod=None, collection_name=None):
    """Vários modelos do Poly Haven trazem variantes lado a lado na mesma
    coleção (…_a, …_b, …). Devolve uma coleção só com a variante pedida,
    com o ponto de inserção na posição dela."""
    key = (name, lod, collection_name, suffix)
    if key in _loaded:
        return _loaded[key]
    src = asset(name, lod, collection_name)
    objs = [o for o in src.all_objects if o.name.endswith(f'_{suffix}') or f'_{suffix}_LOD' in o.name or o.name.endswith(f'_{suffix}.001')]
    c = bpy.data.collections.new(f'{src.name}_{suffix}')
    for o in objs:
        c.objects.link(o)
    if objs:
        c.instance_offset = objs[0].location.copy()
    _loaded[key] = c
    return c


def place(name, x, y, z=0.0, rot=0.0, scale=1.0, lod=None, collection='VEG', collection_name=None, var=None):
    """Instancia um modelo (empty que instancia a coleção). `var` escolhe
    uma variante (ver variant()).

    Os modelos do Poly Haven têm a frente em -Y: com `rot` a frente aponta
    para (sin rot, -cos rot). Para virar para o ângulo θ, use rot = θ + 90°
    (rot=0 olha para -Y, rot=π para +Y, rot=π/2 para +X, rot=-π/2 para -X)."""
    c = variant(name, var, lod, collection_name) if var else asset(name, lod, collection_name)
    ob = bpy.data.objects.new(f'{name}_inst', None)
    ob.instance_type = 'COLLECTION'
    ob.instance_collection = c
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, rot)
    ob.scale = (scale, scale, scale)
    _link(ob, collection)
    return ob


def asset_bounds(name, lod=None):
    c = asset(name, lod)
    mins = Vector((1e9,) * 3)
    maxs = Vector((-1e9,) * 3)
    for o in c.all_objects:
        if o.type != 'MESH':
            continue
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            mins = Vector(map(min, mins, w))
            maxs = Vector(map(max, maxs, w))
    return mins, maxs


# ---------------------------------------------------------------------------
# Grama por espalhamento (Geometry Nodes)
# ---------------------------------------------------------------------------


def scatter(target, source_collection, density=6.0, scale=(0.7, 1.2), seed=0, name='Espalhar', max_tilt=0.08, mask_obj=None, up_only=True):
    """Espalha instâncias de uma coleção sobre a face de cima de `target`."""
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n, l = ng.nodes, ng.links
    gi = n.new('NodeGroupInput')
    go = n.new('NodeGroupOutput')
    dist = n.new('GeometryNodeDistributePointsOnFaces')
    dist.inputs['Density'].default_value = density
    dist.inputs['Seed'].default_value = seed
    ci = n.new('GeometryNodeCollectionInfo')
    ci.inputs['Collection'].default_value = source_collection
    ci.inputs['Separate Children'].default_value = True
    ci.inputs['Reset Children'].default_value = True
    inst = n.new('GeometryNodeInstanceOnPoints')
    inst.inputs['Pick Instance'].default_value = True
    rnd_rot = n.new('FunctionNodeRandomValue')
    rnd_rot.data_type = 'FLOAT_VECTOR'
    rnd_rot.inputs['Min'].default_value = (-max_tilt, -max_tilt, 0)
    rnd_rot.inputs['Max'].default_value = (max_tilt, max_tilt, math.tau)
    rnd_rot.inputs['Seed'].default_value = seed + 1
    rnd_sc = n.new('FunctionNodeRandomValue')
    rnd_sc.data_type = 'FLOAT'
    rnd_sc.inputs['Min'].default_value = scale[0]
    rnd_sc.inputs['Max'].default_value = scale[1]
    rnd_sc.inputs['Seed'].default_value = seed + 2
    rnd_idx = n.new('FunctionNodeRandomValue')
    rnd_idx.data_type = 'INT'
    rnd_idx.inputs['Min'].default_value = 0
    rnd_idx.inputs['Max'].default_value = 1000
    rnd_idx.inputs['Seed'].default_value = seed + 3
    # só faces viradas para cima
    normal = n.new('GeometryNodeInputNormal')
    sep = n.new('ShaderNodeSeparateXYZ')
    cmp = n.new('FunctionNodeCompare')
    cmp.data_type = 'FLOAT'
    cmp.operation = 'GREATER_THAN'
    cmp.inputs['B'].default_value = 0.7
    l.new(normal.outputs['Normal'], sep.inputs['Vector'])
    l.new(sep.outputs['Z'], cmp.inputs['A'])
    if up_only:
        l.new(cmp.outputs['Result'], dist.inputs['Selection'])
    l.new(gi.outputs['Geometry'], dist.inputs['Mesh'])
    l.new(dist.outputs['Points'], inst.inputs['Points'])
    l.new(ci.outputs['Instances'], inst.inputs['Instance'])
    l.new(rnd_rot.outputs['Value'], inst.inputs['Rotation'])
    l.new(rnd_sc.outputs['Value'], inst.inputs['Scale'])
    l.new(rnd_idx.outputs['Value'], inst.inputs['Instance Index'])
    join = n.new('GeometryNodeJoinGeometry')
    l.new(inst.outputs['Instances'], join.inputs['Geometry'])
    l.new(join.outputs['Geometry'], go.inputs['Geometry'])
    holder = bpy.data.objects.new(f'{name}_obj', target.data)
    # matrix_world ainda não foi atualizada aqui: copia a transformação
    holder.location = target.location.copy()
    holder.rotation_euler = target.rotation_euler.copy()
    holder.scale = target.scale.copy()
    mod = holder.modifiers.new(name, 'NODES')
    mod.node_group = ng
    _link(holder, 'GRAMA')
    return holder


def hedge(name, sx, sy, sz, x, y, z=0.0, density=150, seed=0):
    """Cerca viva: miolo verde-escuro coberto de cachos de folhas
    (folhagem da island_tree_01) espalhados em todas as faces."""
    core = box(name, sx, sy, sz, x, y, z, mat_basic('Miolo cerca viva', (0.02, 0.04, 0.012), 0.9), 0.15)
    leaves = asset('island_tree_01', collection_name='island_tree_01_leaves_LOD1')
    sc = scatter(core, leaves, density=density, scale=(1.6, 2.6), seed=seed, name=f'{name}_folhas', max_tilt=math.pi, up_only=False)
    core['arq_hedge'] = True
    sc['arq_drop'] = True
    return core, sc


def mat_lawn_far(name='Grama distante'):
    """Grama vista de longe: textura escaneada esverdeada, com manchas
    grandes de tom (corte, sol, umidade) para não repetir."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    base = mat_tex(name + ' base', 'leafy_grass', 2.5, tint=(0.2, 0.32, 0.1), variation=0.0, normal=0.6, sat=0.55)
    m = base.copy()
    m.name = name
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    p = n.get('Principled BSDF')
    src = p.inputs['Base Color'].links[0].from_socket
    tc = n.new('ShaderNodeTexCoord')
    big = n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 0.05
    big.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], big.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.75, 0.8, 0.6, 1)
    ramp.color_ramp.elements[1].color = (1.15, 1.1, 0.85, 1)
    l.new(big.outputs['Fac'], ramp.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(src, mul.inputs['A'])
    l.new(ramp.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], p.inputs['Base Color'])
    m.diffuse_color = (0.1, 0.16, 0.05, 1)
    return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    big = n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 0.08
    big.inputs['Detail'].default_value = 4
    small = n.new('ShaderNodeTexNoise')
    small.inputs['Scale'].default_value = 3.0
    small.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], big.inputs['Vector'])
    l.new(tc.outputs['Object'], small.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.04, 0.075, 0.02, 1)
    ramp.color_ramp.elements[1].color = (0.1, 0.15, 0.05, 1)
    mix = n.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = 0.35
    l.new(small.outputs['Fac'], mix.inputs[0])
    l.new(big.outputs['Fac'], mix.inputs[2])
    l.new(mix.outputs['Value'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.85
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.3
    l.new(small.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (0.1, 0.2, 0.05, 1)
    return m


def mat_grass_hair(name='Fios de grama'):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    n, l = nt.nodes, nt.links
    info = n.new('ShaderNodeHairInfo')
    ramp = n.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].color = (0.045, 0.11, 0.02, 1)
    el[1].color = (0.2, 0.3, 0.07, 1)
    mid = el.new(0.7)
    mid.color = (0.11, 0.21, 0.04, 1)
    l.new(info.outputs['Random'], ramp.inputs['Fac'])
    # ponta mais clara e base mais escura
    grad = n.new('ShaderNodeMix')
    grad.data_type = 'RGBA'
    grad.blend_type = 'MULTIPLY'
    l.new(info.outputs['Intercept'], grad.inputs['Factor'])
    grad.inputs['A'].default_value = (0.45, 0.45, 0.4, 1)
    grad.inputs['B'].default_value = (1, 1, 1, 1)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mul.inputs['A'])
    l.new(grad.outputs['Result'], mul.inputs['B'])
    l.new(mul.outputs['Result'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.7
    p.inputs['Specular IOR Level'].default_value = 0.25
    p.inputs['Subsurface Weight'].default_value = 0.0
    p.inputs['Transmission Weight'].default_value = 0.0
    return m


def lawn_hair(obj, per_m2=140, length=0.07, children=40, seed=1, steps=3):
    """Gramado aparado com fios (Cycles renderiza curvas com eficiência)."""
    area = sum(p.area for p in obj.data.polygons)
    obj.data.materials.append(mat_grass_hair())
    mod = obj.modifiers.new('Grama', 'PARTICLE_SYSTEM')
    ps = obj.particle_systems[-1]
    ps.seed = seed
    st = ps.settings
    st.type = 'HAIR'
    st.count = int(area * per_m2)
    st.hair_length = length
    st.use_advanced_hair = True
    st.emit_from = 'FACE'
    st.use_emit_random = True
    st.use_even_distribution = True
    st.hair_step = steps
    st.display_step = 2
    st.render_step = steps
    st.material = len(obj.data.materials)
    st.child_type = 'INTERPOLATED'
    st.child_percent = 1
    st.rendered_child_count = children
    st.child_radius = 0.06
    st.child_roundness = 0.6
    st.clump_factor = 0.0
    st.roughness_1 = 0.012
    st.roughness_1_size = 1.0
    st.roughness_endpoint = 0.025
    st.roughness_end_shape = 1.0
    st.child_length = 1.0
    st.child_length_threshold = 0.3
    st.factor_random = 0.04
    st.use_hair_bspline = False
    st.radius_scale = 0.0022
    st.root_radius = 1.0
    st.tip_radius = 0.0
    st.display_percentage = 2
    st.hair_length = length
    return ps


# ---------------------------------------------------------------------------
# Câmeras e render
# ---------------------------------------------------------------------------


def camera(name, pos, target, lens=None, fov_v=None, shift_y=0.0, level=False, dof=None):
    cam = bpy.data.cameras.new(name)
    cam.sensor_fit = 'VERTICAL'
    cam.sensor_height = 24
    if fov_v:
        cam.angle_y = math.radians(fov_v)
    elif lens:
        cam.lens = lens
    cam.clip_start = 0.05
    cam.clip_end = 2000
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob['arq_target'] = list(target)
    ob['arq_shift'] = shift_y
    d = Vector(target) - Vector(pos)
    if level:
        # câmera nivelada (verticais retas) e deslocamento para enquadrar
        ob.rotation_euler = (math.radians(90), 0, math.atan2(d.y, d.x) - math.radians(90))
        cam.shift_y = shift_y
    else:
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if dof:
        cam.dof.use_dof = True
        cam.dof.focus_distance = dof[0]
        cam.dof.aperture_fstop = dof[1]
    return ob


def render(cam, path, samples=None, exposure=None):
    sc = bpy.context.scene
    sc.camera = cam
    if exposure is not None:
        sc.view_settings.exposure = exposure
    if samples:
        sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def rng(seed):
    return random.Random(seed)
