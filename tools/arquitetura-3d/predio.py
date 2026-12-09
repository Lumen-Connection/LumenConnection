"""
Residencial Mirante — torre de 13 andares-tipo sobre pilotis, com lazer
(projeto demonstrativo).

Uso:
  blender -b -P predio.py -- [--preview] [--views torre,rua] [--out DIR] [--save x.blend] [--andar 8]

Rua em -Y. Torre de 18 × 14 m centrada em (6, 2); térreo de 4,5 m e
andar-tipo de 3,0 m. Cada andar fica numa coleção própria "Andar_NN"
para a escolha de unidade na web.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import mobilia as mb  # noqa: E402
from lib import box, cyl, place  # noqa: E402

W, D = 18.0, 14.0
TX, TY = 6.0, 2.0
GROUND = 4.5
FH = 3.0
FLOORS = 13


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opt = {'preview': '--preview' in a, 'views': None, 'out': None, 'save': None, 'andar': '8'}
    for k in ('--views', '--out', '--save', '--andar'):
        if k in a:
            opt[k[2:]] = a[a.index(k) + 1]
    return opt


def materials():
    M = mb.materials()
    M['branco'] = lib.mat_paint('Pintura fachada', (0.82, 0.81, 0.78), rough=0.7)
    M['cinza'] = lib.mat_paint('Pintura grafite', (0.16, 0.16, 0.17), rough=0.7)
    M['porcelanato_fachada'] = lib.mat_paint('Revestimento empena', (0.6, 0.59, 0.57), rough=0.6, bump=0.1)
    M['madeira_fachada'] = lib.mat_tex('Madeira fachada', 'synthetic_wood', 2.4, tint=(0.95, 0.85, 0.74), sat=0.8)
    M['concreto'] = lib.mat_tex('Concreto aparente', 'concrete_wall_008', 3.0, tint=(0.92, 0.9, 0.86), variation=0.08)
    M['vidro_fachada'] = lib.mat_glass('Vidro fachada', (0.55, 0.62, 0.62), 0.0)
    M['interior'] = lib.mat_basic('Interior escuro', (0.03, 0.028, 0.026), rough=0.9)
    M['forro'] = lib.mat_basic('Forro', (0.6, 0.58, 0.55), rough=0.9)
    M['calcada'] = lib.mat_tex('Calçada', 'concrete_tiles', 2.4, variation=0.1)
    M['piso_ext'] = lib.mat_tex('Piso externo', 'square_concrete_pavers', 2.0, tint=(1.0, 0.98, 0.95), variation=0.06)
    M['asfalto'] = lib.mat_tex('Asfalto', 'asphalt_02', 6.0, variation=0.12)
    M['deck'] = lib.mat_tex('Deck', 'wood_floor_deck', 2.2, tint=(0.8, 0.74, 0.68), sat=0.6)
    M['pastilha'] = lib.mat_tex('Pastilha piscina', 'marble_mosaic_tiles', 0.9, tint=(0.38, 0.78, 1.0), rough_scale=0.5, variation=0.03)
    M['agua'] = lib.mat_water()
    M['solo'] = lib.mat_tex('Solo do gramado', 'leafy_grass', 2.0, tint=(0.3, 0.5, 0.18), variation=0.15)
    M['gramado'] = lib.mat_lawn_far()
    M['emborrachado'] = lib.mat_basic('Piso emborrachado', (0.45, 0.16, 0.08), rough=0.9)
    M['brinquedo'] = lib.mat_basic('Brinquedo laranja', (0.85, 0.32, 0.06), rough=0.45)
    M['faixa'] = lib.mat_basic('Tinta viária', (0.85, 0.85, 0.82), 0.6)
    M['terra'] = lib.mat_tex('Terra canteiro', 'leafy_grass', 2.0, tint=(0.45, 0.38, 0.3), variation=0.2)
    M['manta'] = lib.mat_basic('Manta asfáltica', (0.42, 0.42, 0.41), rough=0.85)
    M['lona'] = lib.mat_basic('Lona espreguiçadeira', (0.86, 0.84, 0.8), rough=0.9)
    return M


def array_x(ob, count, step):
    m = ob.modifiers.new('Repetir', 'ARRAY')
    m.count = count
    m.use_relative_offset = False
    m.use_constant_offset = True
    m.constant_offset_displace = (step, 0, 0)
    return ob


def site(M):
    # terreno com furo da piscina, rua e calçadas
    lib.plane_hole('Terreno', 900, (-21.0, -3.3, 3.25, 8.75), -0.02, M['gramado'])
    box('Asfalto', 900, 12, 0.05, 0, -30, -0.05, M['asfalto'], 0)
    for x in range(-200, 201, 9):
        box(f'Faixa_{x}', 4.0, 0.15, 0.006, x, -30, 0.0, M['faixa'], 0)
    box('Meio-fio', 900, 0.18, 0.16, 0, -24.0, -0.05, M['concreto'], 0.01)
    box('Calçada', 900, 4.0, 0.12, 0, -22.0, -0.02, M['calcada'], 0.004)
    box('Meio-fio_oposto', 900, 0.18, 0.16, 0, -36.0, -0.05, M['concreto'], 0.01)
    box('Calçada_oposta', 900, 3.6, 0.12, 0, -37.8, -0.02, M['calcada'], 0.004)
    # muros laterais e de fundo, gradil na frente
    box('Muro_esq', 0.25, 38, 2.2, -25, -1, 0, M['branco'], 0.01)
    box('Muro_dir', 0.25, 38, 2.2, 21, -1, 0, M['branco'], 0.01)
    box('Muro_fundo', 46.25, 0.25, 2.2, -2, 18, 0, M['branco'], 0.01)
    box('Mureta_gradil', 46, 0.25, 0.5, -2, -20, 0, M['porcelanato_fachada'], 0.01)
    array_x(box('Gradil', 0.04, 0.04, 1.6, -24.8, -20, 0.5, M['aco'], 0), 371, 0.12)
    box('Gradil_topo', 46, 0.06, 0.06, -2, -20, 2.1, M['aco'], 0.003)
    box('Portao', 3.2, 0.08, 2.1, 5.0, -20, 0.0, M['aco'], 0.004)
    box('Guarita', 3.2, 2.6, 2.8, 12.0, -18.0, 0, M['porcelanato_fachada'], 0.01)
    box('Guarita_vidro', 3.0, 0.05, 1.3, 12.0, -19.32, 1.0, M['vidro'], 0, 'VIDRO')
    box('Guarita_laje', 3.8, 3.2, 0.2, 12.0, -18.0, 2.8, M['branco'], 0.01)
    # caminhos e pisos
    box('Caminho_entrada', 2.6, 12.2, 0.04, 5.0, -13.9, 0, M['piso_ext'], 0.003)
    box('Piso_pilotis', W + 2, D + 2, 0.12, TX, TY, 0, M['piso_ext'], 0.006)
    box('Deck_piscina', 21, 10, 0.08, -12.6, 6.0, 0, M['deck'], 0.004)
    box('Piso_gourmet', 10, 7, 0.06, -15.0, -8.0, 0, M['piso_ext'], 0.004)
    box('Piso_playground', 7, 6, 0.05, -5.8, -9.0, 0, M['emborrachado'], 0.004)
    box('Caminho_lazer', 14, 1.6, 0.04, -9.0, -3.2, 0, M['piso_ext'], 0.003)
    lawn = lib.lawn_grid('Gramado_lote', -24.8, 20.8, -19.8, 17.8, exclude=(
        (-4.0, 16.0, -6.0, 10.0),  # torre e pilotis
        (-23.2, -2.0, 0.9, 11.1),  # deck da piscina
        (-20.1, -9.9, -11.6, -4.4),  # gourmet
        (-9.4, -2.2, -12.1, -5.9),  # playground
        (3.6, 6.4, -20.0, -6.0),  # caminho de entrada
        (-16.1, -1.9, -4.1, -2.3),  # caminho do lazer
        (10.3, 13.7, -19.8, -16.6),  # guarita
    ), cell=0.25, mat=M['solo'])
    # entorno próximo com grama e vizinhança
    near = [lib.lawn_grid('Gramado_entorno', -70, 70, -19.9, 60, exclude=((-25.2, 21.2, -20.2, 18.2),), cell=1.0, mat=M['gramado'])]
    near[0].location.z = -0.015
    return lawn, near


def tower(M, highlight=None):
    """Torre: térreo em pilotis e andares-tipo, cada um numa coleção."""
    x0, x1 = TX - W / 2, TX + W / 2
    y0, y1 = TY - D / 2, TY + D / 2
    # pilotis
    for ix in range(4):
        for iy in range(3):
            box(f'Pilar_{ix}_{iy}', 0.6, 0.6, GROUND, x0 + 0.5 + ix * ((W - 1) / 3), y0 + 0.5 + iy * ((D - 1) / 2), 0.12, M['branco'], 0.01)
    # hall envidraçado com interior iluminado
    box('Hall_piso', 9, 6, 0.02, TX - 1, TY - 1, 0.12, M['piso_porcelanato'], 0)
    lib.window('Hall_frente', 9, GROUND - 0.32, TX - 1, TY - 4.0, 0.12, panes=5, frame=0.06, depth=0.1, mat_frame=M['aluminio'], mat_glass=M['vidro'])
    box('Hall_fundo', 9, 0.2, GROUND - 0.32, TX - 1, TY + 2.0, 0.12, M['madeira_fachada'], 0.004)
    box('Hall_lat_e', 0.2, 6, GROUND - 0.32, TX - 5.5, TY - 1, 0.12, M['porcelanato_fachada'], 0.004)
    box('Hall_lat_d', 0.2, 6, GROUND - 0.32, TX + 3.5, TY - 1, 0.12, M['porcelanato_fachada'], 0.004)
    box('Hall_balcao', 2.2, 0.6, 1.1, TX + 1.5, TY + 0.6, 0.14, M['madeira_escura'], 0.006)
    mb.sofa('Hall_sofa', TX - 3.5, TY + 0.8, 2.2, M, rot=0)
    place('pachira_aquatica_01', TX - 5.0, TY + 1.4, 0.14, rot=0.5, collection='VEG', var='b')
    for x in (TX - 3.5, TX - 1.0, TX + 1.5):
        cyl(f'Hall_luz_{x}', 0.3, 0.02, x, TY - 1, GROUND - 0.22, M['luz'], 32)
        lib.spot(f'Hall_spot_{x}', x, TY - 1, GROUND - 0.25, energy=120, size_deg=120)
    box('Hall_forro', 9.2, 6.2, 0.2, TX - 1, TY - 1, GROUND - 0.2, M['branco'], 0.01)
    box('Marquise', 3.6, 2.6, 0.22, TX - 1, TY - 5.3, GROUND - 0.7, M['branco'], 0.01)
    box('Laje_pilotis', W + 0.5, D + 0.5, 0.3, TX, TY, GROUND - 0.3, M['concreto'], 0.01)

    vid = M['vidro_fachada']
    for f in range(1, FLOORS + 1):
        col = bpy.data.collections.new(f'Andar_{f:02d}')
        lib.col('ARQ').children.link(col)
        z = GROUND + (f - 1) * FH
        nm = f'A{f:02d}'
        box(f'{nm}_laje', W + 0.5, D + 0.5, 0.3, TX, TY, z, M['branco'], 0.01, col)
        # miolo escuro recuado dá profundidade atrás do vidro
        box(f'{nm}_miolo', W - 2.4, D - 2.4, FH - 0.3, TX, TY, z + 0.3, M['interior'], 0, col)
        box(f'{nm}_forro', W - 0.6, D - 0.6, 0.02, TX, TY, z + FH - 0.04, M['forro'], 0, col)
        # pele de vidro nas fachadas da frente e do fundo, empenas nas laterais
        for side, yy in ((-1, y0 + 0.25), (1, y1 - 0.25)):
            box(f'{nm}_vidro_{side}', W - 0.8, 0.02, FH - 0.3, TX, yy, z + 0.3, vid, 0, 'VIDRO')
            m = box(f'{nm}_mont_{side}', 0.05, 0.08, FH - 0.3, x0 + 0.4, yy, z + 0.3, M['aluminio'], 0, col)
            array_x(m, 13, (W - 0.8) / 12)
            box(f'{nm}_peitoril_{side}', W - 0.8, 0.06, 0.05, TX, yy, z + 1.1, M['aluminio'], 0, col)
            # cortinas em parte das janelas (cada unidade de um jeito)
            r = lib.rng(f * 31 + side)
            for k in range(6):
                if r.random() < 0.55:
                    cx = x0 + 1.2 + k * 2.9 + r.uniform(-0.4, 0.4)
                    box(f'{nm}_cortina_{side}_{k}', r.uniform(0.8, 1.8), 0.03, FH - 0.4, cx, yy - side * 0.12, z + 0.32, M['cortina'], 0, col)
        box(f'{nm}_empena_e', 0.4, D - 0.2, FH - 0.3, x0 + 0.2, TY, z + 0.3, M['porcelanato_fachada'], 0.004, col)
        box(f'{nm}_empena_d', 0.4, D - 0.2, FH - 0.3, x1 - 0.2, TY, z + 0.3, M['porcelanato_fachada'], 0.004, col)
        # nas empenas: faixa de madeira e janelas dos banheiros
        for xe, sgn in ((x0, -1), (x1, 1)):
            box(f'{nm}_faixa_{sgn}', 0.06, 1.6, FH - 0.3, xe + sgn * 0.03, TY, z + 0.3, M['madeira_fachada'], 0.003, col)
            for yy in (TY - 4.2, TY + 4.2):
                box(f'{nm}_jb_{sgn}_{yy}', 0.04, 0.9, 0.9, xe + sgn * 0.01, yy, z + 1.5, vid, 0, 'VIDRO')
                box(f'{nm}_jbm_{sgn}_{yy}', 0.05, 1.0, 1.0, xe + sgn * 0.0, yy, z + 1.45, M['aluminio'], 0.002, col)
        # varandas alternadas
        shift = 0.8 if f % 2 == 0 else -0.8
        for side in (-1, 1):
            for k in (-1, 1):
                bx = TX + k * 4.4 + shift * side
                by = TY + side * (D / 2 + 0.9)
                box(f'{nm}_varanda_{side}_{k}', 6.2, 1.8, 0.22, bx, by, z, M['branco'], 0.008, col)
                box(f'{nm}_vg_{side}_{k}', 6.2, 0.02, 1.05, bx, by + side * 0.88, z + 0.22, M['vidro'], 0, 'VIDRO')
                box(f'{nm}_vgl_{side}_{k}_a', 0.02, 1.8, 1.05, bx - 3.08, by, z + 0.22, M['vidro'], 0, 'VIDRO')
                box(f'{nm}_vgl_{side}_{k}_b', 0.02, 1.8, 1.05, bx + 3.08, by, z + 0.22, M['vidro'], 0, 'VIDRO')
                box(f'{nm}_corrimao_{side}_{k}', 6.2, 0.05, 0.04, bx, by + side * 0.88, z + 1.27, M['aluminio'], 0.003, col)
            box(f'{nm}_brise_{side}', 0.25, 1.2, FH, TX, TY + side * (D / 2 + 0.6), z, M['madeira_fachada'], 0.004, col)
        for ob in col.all_objects:
            ob['andar'] = f
        for ob in list(lib.col('VIDRO').objects):
            if ob.name.startswith(nm + '_'):
                ob['andar'] = f
    # cobertura
    top = GROUND + FLOORS * FH
    box('Cobertura', W + 0.5, D + 0.5, 0.4, TX, TY, top, M['branco'], 0.01)
    box('Cobertura_manta', W - 0.2, D - 0.2, 0.01, TX, TY, top + 0.4, M['manta'], 0)
    for nm_, sx, sy, xx, yy in (('n', W + 0.5, 0.2, TX, y1 + 0.15), ('s', W + 0.5, 0.2, TX, y0 - 0.15),
                                ('l', 0.2, D + 0.5, x1 + 0.15, TY), ('o', 0.2, D + 0.5, x0 - 0.15, TY)):
        box(f'Platibanda_{nm_}', sx, sy, 1.1, xx, yy, top + 0.4, M['branco'], 0.008)
    box('Casa_maquinas', 6, 5, 3.2, TX + 2, TY + 2, top + 0.4, M['porcelanato_fachada'], 0.01)
    box('Casa_maquinas_laje', 6.6, 5.6, 0.15, TX + 2, TY + 2, top + 3.6, M['cinza'], 0.006)
    solar = lib.mat_solar()
    for row in range(4):
        for k in range(4):
            pn = box(f'Placa_{row}_{k}', 1.05, 1.75, 0.035, TX - 6.5 + k * 1.12, TY - 4.5 + row * 1.95, top + 0.75, solar, 0.003)
            pn.rotation_euler = (math.radians(-12), 0, 0)

    # destaque de um andar (imagem "escolha de unidade")
    if highlight:
        f = int(highlight)
        z = GROUND + (f - 1) * FH
        hm = bpy.data.materials.new('Destaque andar')
        nt = hm.node_tree if hm.use_nodes else None
        hm.use_nodes = True
        nt = hm.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (1.0, 0.36, 0.06, 1)
        em.inputs['Strength'].default_value = 3.0
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = 0.32
        nt.links.new(tr.outputs['BSDF'], mx.inputs[1])
        nt.links.new(em.outputs['Emission'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
        hl = box('Destaque', W + 4.4, D + 4.4, FH - 0.04, TX, TY, z + 0.02, hm, 0)
        hl.visible_shadow = False
        hl['destaque'] = True
        return hl
    return None


def leisure(M):
    # piscina adulto e prainha
    L, Wp, Dp = 14.0, 5.5, 1.4
    PX, PY = -14.0, 6.0
    for nm, l, w, d, px in (('Piscina', L, Wp, Dp, PX), ('Prainha', 3.2, 3.2, 0.4, -4.9)):
        box(f'{nm}_fundo', l, w, 0.05, px, PY, -d, M['pastilha'], 0)
        box(f'{nm}_p1', l, 0.05, d, px, PY - w / 2, -d, M['pastilha'], 0)
        box(f'{nm}_p2', l, 0.05, d, px, PY + w / 2, -d, M['pastilha'], 0)
        box(f'{nm}_p3', 0.05, w, d, px - l / 2, PY, -d, M['pastilha'], 0)
        box(f'{nm}_p4', 0.05, w, d, px + l / 2, PY, -d, M['pastilha'], 0)
        lib.plane(f'{nm}_agua', l, w, px, PY, -0.06, M['agua'], 'VIDRO')
        cutter = box(f'{nm}_recorte', l, w, 1.0, px, PY, -0.5, None, 0)
        lib.cut(bpy.data.objects['Deck_piscina'], cutter)
    # espreguiçadeiras
    # cabeceira em -Y, longe da borda: quem deita olha para a piscina
    for i in range(6):
        mb.lounger(f'Espreg_{i}', -20.0 + i * 2.2, 1.9, 0.08, M, 'madeira', 'lona', head=-1)
    # espaço gourmet com pérgola
    for x, y in ((-19.4, -10.9), (-10.6, -10.9), (-19.4, -5.1), (-10.6, -5.1)):
        box(f'Pilar_pergola_{x}_{y}', 0.25, 0.25, 3.0, x, y, 0.06, M['aco'], 0.004)
    box('Viga_pergola_a', 9.1, 0.2, 0.25, -15.0, -10.9, 2.85, M['aco'], 0.004)
    box('Viga_pergola_b', 9.1, 0.2, 0.25, -15.0, -5.1, 2.85, M['aco'], 0.004)
    array_x(box('Ripas_pergola', 0.08, 6.0, 0.22, -19.3, -8.0, 3.1, M['madeira_fachada'], 0.003), 37, 0.24)
    box('Churrasqueira', 4.0, 0.7, 0.95, -15.0, -10.4, 0.06, M['concreto'], 0.01)
    box('Churrasqueira_tampo', 4.1, 0.75, 0.04, -15.0, -10.4, 1.01, M['bancada'], 0.003)
    box('Churrasqueira_coifa', 1.2, 0.7, 0.6, -14.0, -10.4, 1.9, M['inox'], 0.01)
    box('Churrasqueira_duto', 0.3, 0.3, 1.0, -14.0, -10.4, 2.5, M['inox'], 0.005)
    for x in (-17.0, -13.0):
        mb.dining_table(f'Mesa_gourmet_{x}', x, -7.6, 1.8, 0.9, M)
        for dx in (-0.5, 0.5):
            place('dining_chair_02', x + dx, -8.25, 0.06, rot=math.pi, collection='VEG')
            place('dining_chair_02', x + dx, -6.95, 0.06, rot=0, collection='VEG')
    # playground
    for x, y in ((-8.0, -10.0), (-8.0, -8.0)):
        box(f'Balanco_poste_{y}', 0.12, 0.12, 2.4, x, y, 0.05, M['brinquedo'], 0.01)
    box('Balanco_trave', 0.12, 2.3, 0.12, -8.0, -9.0, 2.4, M['brinquedo'], 0.01)
    for y in (-9.5, -8.5):
        box(f'Balanco_assento_{y}', 0.45, 0.2, 0.04, -8.0, y, 0.45, M['preto'], 0.005)
        for dx in (-0.18, 0.18):
            box(f'Balanco_corrente_{y}_{dx}', 0.01, 0.01, 1.95, -8.0 + dx, y, 0.49, M['aco'], 0)
    box('Torre_brinquedo', 1.6, 1.6, 1.4, -4.6, -10.4, 0.05, M['madeira'], 0.01)
    box('Torre_telhado', 1.8, 1.8, 0.1, -4.6, -10.4, 2.6, M['brinquedo'], 0.01)
    for x, y in ((-5.3, -11.1), (-3.9, -11.1), (-5.3, -9.7), (-3.9, -9.7)):
        box(f'Torre_pilar_{x}_{y}', 0.08, 0.08, 1.2, x, y, 1.45, M['madeira'], 0.003)
    # escorregador: sai da borda da plataforma (y -9.6, z 1.45) e desce
    # para +Y até quase o chão; as caixas giram em torno do centro da base
    top_z, foot_z, ls = 1.45, 0.1, 2.6
    a = math.asin((top_z - foot_z) / ls)
    cy, cz = -9.6 + ls / 2 * math.cos(a), (top_z + foot_z) / 2
    for nm, w, dx, h in (('Escorregador', 0.7, 0.0, 0.06), ('Escorregador_borda_e', 0.05, -0.36, 0.2),
                         ('Escorregador_borda_d', 0.05, 0.36, 0.2)):
        box(nm, w, ls, h, -4.6 + dx, cy, cz, M['brinquedo'], 0.01).rotation_euler = (-a, 0, 0)
    # escada de acesso do outro lado da torre
    for dx in (-0.28, 0.28):
        box(f'Torre_escada_lat_{dx}', 0.05, 0.05, 1.5, -4.6 + dx, -11.3, 0.05, M['madeira'], 0.003)
    for k in range(5):
        box(f'Torre_escada_degrau_{k}', 0.56, 0.05, 0.04, -4.6, -11.3, 0.3 + k * 0.28, M['madeira'], 0.003)


def landscape(M):
    r = lib.rng(11)
    for x, y, s, k in ((-23, -16, 1.3, 'island_tree_01'), (-23, 14, 1.4, 'tree_small_02'), (-6, 15.5, 1.2, 'island_tree_01'),
                       (18.5, 14, 1.5, 'island_tree_01'), (18.5, -6, 1.3, 'tree_small_02'), (-1.5, -15.5, 1.2, 'tree_small_02'),
                       (17.5, -15, 1.2, 'island_tree_01')):
        place(k, x, y, 0, rot=r.uniform(0, 6.28), scale=s, lod=0)
    # cercas vivas junto aos muros
    lib.hedge('Cerca_e', 1.0, 35.0, 2.0, -24.2, -1.5, seed=1)
    lib.hedge('Cerca_d', 1.0, 35.0, 2.0, 20.2, -1.5, seed=2)
    lib.hedge('Cerca_f', 44.0, 1.0, 2.0, -2.0, 17.2, seed=3)
    for i in range(10):
        place('shrub_02', -22 + i * 2.8, -18.8, 0, rot=r.uniform(0, 6.28), scale=r.uniform(0.5, 0.7), lod=1)
    # árvores de rua
    for x in range(-60, 61, 12):
        place('island_tree_01' if x % 24 else 'tree_small_02', x + 3, -22.8, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.2, 1.5), lod=0)
        place('tree_small_02', x - 2, -38.0, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.2, 1.5), lod=0)
    for x in (-30, 30):
        place('street_lamp_01', x, -23.4, 0, rot=math.pi / 2, collection='VEG')


def city(M):
    """Vizinhança: prédios e casas a 35-350 m, sem tapar a vista principal."""
    pal = [((0.75, 0.72, 0.66), (0.05, 0.06, 0.07)), ((0.55, 0.56, 0.58), (0.04, 0.05, 0.06)),
           ((0.82, 0.8, 0.76), (0.07, 0.08, 0.09)), ((0.62, 0.52, 0.44), (0.05, 0.05, 0.06))]
    r = lib.rng(9)
    n = 0
    tries = 0
    while n < 90 and tries < 5000:
        tries += 1
        x, y = r.uniform(-600, 600), r.uniform(-500, 600)
        if -40 < x < 36 and -44 < y < 30:
            continue
        if -48 < y < -18 and abs(x) < 120:
            continue  # rua da frente livre
        d = math.hypot(x, y)
        if d < 210:
            continue
        w, dd = r.uniform(14, 28), r.uniform(12, 24)
        h = r.uniform(14, 60)
        wall_c, glass_c = pal[n % len(pal)]
        mat = lib.mat_facade(f'Fachada_{n % len(pal)}', wall_c, glass_c, bay=(3.2, 3.0), win=(0.55, 0.5))
        box(f'Vizinho_{n}', w, dd, h, x, y, 0, mat, 0.02, rot_z=r.uniform(-0.15, 0.15))
        box(f'Vizinho_{n}_cob', w + 0.4, dd + 0.4, 0.3, x, y, h, M['branco'], 0.01, rot_z=0)
        n += 1
    for i in range(300):
        x, y = r.uniform(-200, 200), r.uniform(-140, 240)
        if -30 < x < 26 and -40 < y < 24:
            continue
        place(r.choice(('island_tree_01', 'tree_small_02')), x, y, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.3, 2.0), lod=0)


def cameras():
    return {
        'torre': lib.camera('cam_torre', (-40.0, -54.0, 18.0), (2.0, 0.0, 19.0), fov_v=44),
        'andar': lib.camera('cam_andar', (-40.0, -54.0, 18.0), (2.0, 0.0, 19.0), fov_v=44),
        'lazer': lib.camera('cam_lazer', (-22.6, 10.6, 2.1), (-5.0, 1.5, 4.5), fov_v=54),
        'rua': lib.camera('cam_rua', (15.0, -48.0, 1.65), (6.0, 2.0, 1.65), fov_v=62, level=True, shift_y=0.4),
        'fundos': lib.camera('cam_fundos', (48.0, 62.0, 30.0), (4.0, 0.0, 16.0), fov_v=40),
    }


if __name__ == '__main__':
    o = args()
    lib.reset_scene()
    lib.setup_render(samples=48 if o['preview'] else 384, width=800 if o['preview'] else 1600, height=500 if o['preview'] else 1000)
    lib.world(os.environ.get('ARQ_HDRI', 'kloofendal_48d_partly_cloudy_puresky'), 1.0, sun_azimuth_deg=int(os.environ.get('ARQ_SUN', '300')))
    M = materials()
    lawn, near = site(M)
    hl = tower(M, highlight=o['andar'])
    leisure(M)
    landscape(M)
    city(M)
    lib.lawn_hair(lawn, per_m2=150 if o['preview'] else 280, children=30 if o['preview'] else 42)
    for i, ob in enumerate(near):
        lib.lawn_hair(ob, per_m2=10 if o['preview'] else 16, children=40, length=0.08, seed=5 + i, steps=2)
    cams = cameras()
    if o['save']:
        if hl:
            hl.hide_render = True
        bpy.ops.wm.save_as_mainfile(filepath=o['save'])
    out = os.path.abspath(o['out'] or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
    views = o['views'].split(',') if o['views'] else ['torre', 'andar', 'lazer', 'rua']
    for v in (v for v in views if v in cams):
        if hl:
            hl.hide_render = v != 'andar'
        lib.render(cams[v], os.path.join(out, f'predio-{v}.png'), exposure=0.6)
