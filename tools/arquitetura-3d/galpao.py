"""
Centro Logístico Litoral — galpão de 2.400 m² com 8 docas, pátio de
manobra, escritórios em dois pavimentos e portaria (projeto demonstrativo).

Uso:
  blender -b -P galpao.py -- [--preview] [--views geral,docas] [--out DIR] [--save x.blend]

Rua em -Y. Galpão de 60 × 40 × 12 m com as docas na face y = -8.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import mobilia as mb  # noqa: E402
from lib import box, cyl, place  # noqa: E402

GW, GD, GH = 60.0, 40.0, 12.0
GX, GY = 4.0, 12.0
FRONT = GY - GD / 2  # face das docas (y = -8)
DOCK_H = 1.2  # piso do galpão acima do pátio


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opt = {'preview': '--preview' in a, 'views': None, 'out': None, 'save': None}
    for k in ('--views', '--out', '--save'):
        if k in a:
            opt[k[2:]] = a[a.index(k) + 1]
    return opt


def mat_bands(name, color, period=0.5, rough=0.45, metal=0.3, strength=0.6):
    """Painel com frisos horizontais (porta seccional, chapa lisa frisada)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = lib.mat_basic(name, color, rough, metal)
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    p = n.get('Principled BSDF')
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    d = n.new('ShaderNodeMath')
    d.operation = 'DIVIDE'
    d.inputs[1].default_value = period
    l.new(sep.outputs['Z'], d.inputs[0])
    f = n.new('ShaderNodeMath')
    f.operation = 'FRACT'
    l.new(d.outputs['Value'], f.inputs[0])
    c = n.new('ShaderNodeMath')
    c.operation = 'GREATER_THAN'
    c.inputs[1].default_value = 0.04
    l.new(f.outputs['Value'], c.inputs[0])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = 0.01
    l.new(c.outputs['Value'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_chainlink(name='Alambrado'):
    """Tela de alambrado: losangos de arame galvanizado, o resto transparente."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m['arq_kind'] = 'fence'
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    p = n.get('Principled BSDF')
    out = n.get('Material Output')
    p.inputs['Base Color'].default_value = (0.55, 0.56, 0.57, 1)
    p.inputs['Metallic'].default_value = 0.8
    p.inputs['Roughness'].default_value = 0.4
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    hs = n.new('ShaderNodeMath')
    hs.operation = 'ADD'
    l.new(sep.outputs['X'], hs.inputs[0])
    l.new(sep.outputs['Y'], hs.inputs[1])
    cb = n.new('ShaderNodeCombineXYZ')
    l.new(hs.outputs['Value'], cb.inputs['X'])
    l.new(sep.outputs['Z'], cb.inputs['Y'])
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(45))
    l.new(cb.outputs['Vector'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 0.055
    br.inputs['Row Height'].default_value = 0.055
    br.inputs['Mortar Size'].default_value = 0.0045
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader')
    l.new(br.outputs['Fac'], mx.inputs['Fac'])
    l.new(tr.outputs['BSDF'], mx.inputs[1])
    l.new(p.outputs['BSDF'], mx.inputs[2])
    l.new(mx.outputs['Shader'], out.inputs['Surface'])
    return m


def materials():
    M = mb.materials()
    M['concreto'] = lib.mat_tex('Concreto pré-moldado', 'concrete_wall_008', 3.0, tint=(0.95, 0.93, 0.9), variation=0.08)
    M['piso_concreto'] = lib.mat_tex('Pátio de concreto', 'hangar_concrete_floor', 6.0, tint=(2.3, 2.27, 2.2), variation=0.1, sat=0.3)
    M['asfalto'] = lib.mat_tex('Asfalto', 'asphalt_02', 6.0, variation=0.12)
    M['calcada'] = lib.mat_tex('Calçada', 'concrete_tiles', 2.4, variation=0.1)
    M['telha'] = lib.mat_tex('Telha trapezoidal', 'box_profile_metal_sheet', 2.0, tint=(1.9, 1.95, 2.0), variation=0.04, sat=0.05)
    M['telha_cob'] = lib.mat_tex('Telha cobertura', 'box_profile_metal_sheet', 2.0, tint=(1.7, 1.72, 1.75), variation=0.06, sat=0.05)
    M['policarbonato'] = lib.mat_glass('Policarbonato', (0.92, 0.92, 0.9), 0.2)
    M['grafite'] = lib.mat_paint('Pintura grafite', (0.1, 0.1, 0.11), rough=0.6)
    M['branco'] = lib.mat_paint('Pintura branca', (0.82, 0.81, 0.78), rough=0.7)
    M['laranja'] = lib.mat_basic('Laranja Litoral', (0.9, 0.3, 0.04), rough=0.45)
    M['amarelo'] = lib.mat_basic('Amarelo segurança', (0.85, 0.6, 0.02), rough=0.5)
    M['faixa'] = lib.mat_basic('Tinta viária', (0.85, 0.85, 0.82), 0.6)
    M['faixa_amarela'] = lib.mat_basic('Tinta viária amarela', (0.8, 0.55, 0.05), 0.6)
    M['borracha'] = lib.mat_basic('Borracha', (0.02, 0.02, 0.02), rough=0.8)
    M['pneu'] = lib.mat_basic('Pneu', (0.018, 0.018, 0.018), rough=0.75)
    M['aro'] = lib.mat_basic('Aro', (0.55, 0.55, 0.56), rough=0.3, metal=0.9)
    M['bau'] = mat_bands('Baú', (0.82, 0.82, 0.8), period=0.6, rough=0.35, metal=0.2, strength=0.25)
    M['porta_doca'] = mat_bands('Porta seccional', (0.62, 0.64, 0.66), period=0.5, rough=0.4, metal=0.4)
    M['cabine_branca'] = lib.mat_basic('Cabine branca', (0.8, 0.8, 0.78), rough=0.2, **{'Coat Weight': 1.0})
    M['cabine_azul'] = lib.mat_basic('Cabine azul', (0.04, 0.12, 0.3), rough=0.2, **{'Coat Weight': 1.0})
    M['cabine_vermelha'] = lib.mat_basic('Cabine vermelha', (0.45, 0.04, 0.03), rough=0.2, **{'Coat Weight': 1.0})
    M['vidro_escuro'] = lib.mat_basic('Vidro escuro', (0.02, 0.025, 0.03), rough=0.03, **{'Coat Weight': 1.0})
    M['farol'] = lib.mat_emit('Farol', (1.0, 0.95, 0.85), 2.0)
    M['lanterna'] = lib.mat_emit('Lanterna', (0.9, 0.05, 0.02), 1.5)
    M['alambrado'] = mat_chainlink()
    M['vidro_fachada'] = lib.mat_glass('Vidro fachada', (0.55, 0.62, 0.62), 0.0)
    M['interior'] = lib.mat_basic('Interior escuro', (0.03, 0.028, 0.026), rough=0.9)
    M['solo'] = lib.mat_tex('Solo do gramado', 'leafy_grass', 2.0, tint=(0.3, 0.5, 0.18), variation=0.15)
    M['gramado'] = lib.mat_lawn_far()
    M['letra'] = lib.mat_basic('Letreiro', (0.92, 0.92, 0.9), rough=0.3)
    return M


# ---------------------------------------------------------------------------
# Caminhão (cavalo cara-chata + semirreboque baú), frente em -Y local
# ---------------------------------------------------------------------------


def wheel(name, x, y, r, w, M, side):
    t = cyl(f'{name}_pneu', r, w, 0, 0, 0, M['pneu'], 28)
    t.rotation_euler = (0, math.pi / 2 * side, 0)
    t.location = (x, y, r)
    a = cyl(f'{name}_aro', r * 0.58, 0.02, 0, 0, 0, M['aro'], 20)
    a.rotation_euler = (0, math.pi / 2 * side, 0)
    a.location = (x + side * (w + 0.005), y, r)
    return [t, a]


def trailer(prefix, M, parts, y_rear=0.0, L=13.6):
    """Baú de L m com a traseira em y_rear e a frente em y_rear - L."""
    yc = y_rear - L / 2
    parts.append(box(f'{prefix}_bau', 2.6, L, 2.75, 0, yc, 1.3, M['bau'], 0.03))
    parts.append(box(f'{prefix}_faixa', 2.62, L - 0.4, 0.12, 0, yc, 1.42, M['laranja'], 0.0))
    parts.append(box(f'{prefix}_chassi', 1.0, L - 0.4, 0.25, 0, yc, 1.05, M['preto'], 0.01))
    parts.append(box(f'{prefix}_saia_e', 0.03, 5.5, 0.5, -1.25, y_rear - 8.0, 0.8, M['grafite'], 0.0))
    parts.append(box(f'{prefix}_saia_d', 0.03, 5.5, 0.5, 1.25, y_rear - 8.0, 0.8, M['grafite'], 0.0))
    # portas traseiras com travas
    for k, dx in enumerate((-0.65, 0.65)):
        parts.append(box(f'{prefix}_porta_{k}', 1.27, 0.03, 2.62, dx, y_rear + 0.01, 1.36, M['bau'], 0.004))
        for bx in (dx - 0.35, dx + 0.35):
            parts.append(cyl(f'{prefix}_trava_{k}_{bx}', 0.018, 2.5, bx, y_rear + 0.05, 1.42, M['aro'], 8))
    parts.append(box(f'{prefix}_parachoque', 2.4, 0.12, 0.14, 0, y_rear - 0.1, 0.48, M['grafite'], 0.01))
    for k, dx in enumerate((-1.1, 1.1)):
        parts.append(box(f'{prefix}_lanterna_{k}', 0.25, 0.03, 0.1, dx, y_rear + 0.02, 1.15, M['lanterna'], 0.0))
    for k, ay in enumerate((y_rear - 1.6, y_rear - 2.95, y_rear - 4.3)):
        for side in (-1, 1):
            parts += wheel(f'{prefix}_roda_{k}_{side}', side * 0.62, ay, 0.5, 0.58, M, side)
    for side in (-1, 1):
        parts.append(box(f'{prefix}_pe_{side}', 0.12, 0.12, 1.0, side * 0.85, y_rear - L + 2.6, 0.05, M['grafite'], 0.0))
        parts.append(box(f'{prefix}_sapata_{side}', 0.3, 0.3, 0.05, side * 0.85, y_rear - L + 2.6, 0.0, M['grafite'], 0.0))


def tractor(prefix, M, parts, y_back, color):
    """Cavalo mecânico; a quinta roda fica em y_back, cabine para -Y."""
    yc = y_back - 3.4
    parts.append(box(f'{prefix}_chassi_cav', 1.0, 6.4, 0.3, 0, y_back - 2.8, 0.75, M['preto'], 0.01))
    parts.append(box(f'{prefix}_quinta', 1.4, 1.2, 0.12, 0, y_back, 1.05, M['grafite'], 0.01))
    cab = box(f'{prefix}_cabine', 2.5, 2.3, 2.75, 0, y_back - 4.9, 1.15, M[color], 0.1)
    parts.append(cab)
    parts.append(box(f'{prefix}_defletor', 2.4, 1.6, 0.55, 0, y_back - 4.7, 3.9, M[color], 0.15))
    yf = y_back - 6.05
    parts.append(box(f'{prefix}_parabrisa', 2.2, 0.04, 1.0, 0, yf - 0.01, 2.6, M['vidro_escuro'], 0.02))
    for side in (-1, 1):
        parts.append(box(f'{prefix}_janela_{side}', 0.04, 0.9, 0.75, side * 1.26, y_back - 5.4, 2.65, M['vidro_escuro'], 0.01))
        parts.append(box(f'{prefix}_espelho_{side}', 0.08, 0.18, 0.45, side * 1.45, yf + 0.15, 2.65, M['preto'], 0.02))
        parts.append(box(f'{prefix}_farol_{side}', 0.38, 0.04, 0.16, side * 0.85, yf - 0.02, 1.15, M['farol'], 0.01))
        parts.append(cyl(f'{prefix}_tanque_{side}', 0.32, 1.2, 0, 0, 0, M['aro'], 20))
        tk = parts[-1]
        tk.rotation_euler = (math.pi / 2, 0, 0)
        tk.location = (side * 1.05, y_back - 2.6, 0.75)
    parts.append(box(f'{prefix}_grade', 1.8, 0.04, 0.6, 0, yf - 0.01, 1.4, M['grafite'], 0.01))
    parts.append(box(f'{prefix}_parachoque_cav', 2.5, 0.25, 0.45, 0, yf - 0.06, 0.5, M['grafite'], 0.03))
    for side in (-1, 1):
        parts += wheel(f'{prefix}_dianteira_{side}', side * 0.95, y_back - 4.9, 0.52, 0.32, M, side)
        for k, ay in enumerate((y_back - 0.6, y_back + 0.75)):
            parts += wheel(f'{prefix}_tracao_{k}_{side}', side * 0.62, ay, 0.52, 0.58, M, side)


def truck(prefix, x, y, rot, M, cab='cabine_branca', with_tractor=True):
    parts = []
    trailer(prefix, M, parts)
    if with_tractor:
        tractor(prefix, M, parts, -12.4, cab)
    return mb._group(prefix, parts, x, y, 0, rot)


# ---------------------------------------------------------------------------
# Cena
# ---------------------------------------------------------------------------


def site(M):
    lib.plane('Terreno', 1400, 1400, 0, 0, -0.03, M['gramado'])
    box('Patio', 96, 92, 0.05, 0, -10, -0.04, M['piso_concreto'], 0)
    box('Asfalto_rua', 1400, 14, 0.05, 0, -66, -0.05, M['asfalto'], 0)
    for x in range(-300, 301, 9):
        box(f'Faixa_{x}', 4.0, 0.18, 0.006, x, -66, 0.0, M['faixa'], 0)
    box('Calcada', 1400, 3.0, 0.12, 0, -57.6, -0.04, M['calcada'], 0.004)
    box('Calcada_oposta', 1400, 3.0, 0.12, 0, -74.6, -0.04, M['calcada'], 0.004)
    # vagas, faixas do pátio e caminhos de pedestre
    for i in range(10):
        box(f'Vaga_{i}', 0.12, 5.0, 0.006, -45.0 + i * 2.7, -33.0, 0.01, M['faixa'], 0)
    box('Vagas_fundo', 24.4, 0.12, 0.006, -32.85, -35.5, 0.01, M['faixa'], 0)
    for i in range(8):
        box(f'Faixa_doca_{i}', 0.2, 14.0, 0.006, -20.0 + i * 6.0, -15.0, 0.01, M['faixa_amarela'], 0)
    box('Faixa_manobra', 60, 0.25, 0.006, 4, -44, 0.01, M['faixa_amarela'], 0)
    for i in range(7):
        box(f'Zebrado_{i}', 0.5, 2.6, 0.006, -27.6 + i * 1.0, -27.0, 0.01, M['faixa'], 0)
    # alambrado com mourões
    for nm, w, d, x, y in (('n', 96, 0.02, 0, 36), ('s_a', 70, 0.02, -13, -56), ('s_b', 12, 0.02, 42, -56),
                           ('e', 0.02, 92, -48, -10), ('d', 0.02, 92, 48, -10)):
        box(f'Alambrado_{nm}', w, d, 2.2, x, y, 0, M['alambrado'], 0)
        box(f'Alambrado_topo_{nm}', max(w, 0.05), max(d, 0.05), 0.05, x, y, 2.2, M['aro'], 0)
        n = int(max(w, d) / 3)
        for i in range(n + 1):
            px = x - w / 2 + i * w / n if w > 1 else x
            py = y - d / 2 + i * d / n if d > 1 else y
            cyl(f'Mourao_{nm}_{i}', 0.04, 2.3, px, py, 0, M['aro'], 10)
    # portaria com cancela
    box('Portaria', 4.0, 3.5, 3.0, 30, -52, 0, M['branco'], 0.01)
    box('Portaria_vidro', 3.6, 0.05, 1.2, 30, -53.78, 1.2, M['vidro'], 0, 'VIDRO')
    box('Portaria_laje', 5.0, 4.5, 0.25, 30, -52, 3.0, M['grafite'], 0.01)
    box('Cancela_base', 0.4, 0.4, 1.0, 33, -54.5, 0, M['amarelo'], 0.02)
    box('Cancela', 8.0, 0.1, 0.12, 37.2, -54.5, 1.0, M['laranja'], 0.01)
    lawn = lib.lawn_grid('Gramado_frente', -47.8, 47.8, -55.8, -49.0, exclude=((24.0, 36.0, -56.0, -49.0),), cell=0.25, mat=M['solo'])
    lawn2 = lib.lawn_grid('Gramado_escritorio', -46.0, -20.0, -22.0, -20.0, cell=0.25, mat=M['solo'])
    near = lib.lawn_grid('Gramado_entorno', -110, 110, -55.9, 90, exclude=((-48.2, 48.2, -56.2, 36.2),), cell=1.0, mat=M['gramado'])
    near.location.z = -0.02
    return [lawn, lawn2], near


def warehouse(M):
    x0, x1 = GX - GW / 2, GX + GW / 2
    y0, y1 = GY - GD / 2, GY + GD / 2
    box('Base', GW + 0.6, GD + 0.6, DOCK_H, GX, GY, 0, M['concreto'], 0.01)
    # painéis de concreto (até 3,4 m) e telha metálica acima
    for nm, sx, sy, xx, yy in (('f', GW, 0.25, GX, y0), ('t', GW, 0.25, GX, y1), ('e', 0.25, GD, x0, GY), ('d', 0.25, GD, x1, GY)):
        box(f'Painel_{nm}', sx, sy, 2.2, xx, yy, DOCK_H, M['concreto'], 0.01)
        box(f'Telha_{nm}', sx, sy, GH - 3.4, xx, yy, 3.4, M['telha'], 0.0)
        box(f'Platibanda_{nm}', sx + 0.5, sy + 0.5, 1.0, xx, yy, GH, M['branco'], 0.01)
        box(f'Faixa_topo_{nm}', sx + 0.52, sy + 0.52, 0.18, xx, yy, GH + 0.55, M['laranja'], 0.0)
    # pilares pré-moldados aparentes na fachada das docas
    for i in range(11):
        box(f'Pilar_{i}', 0.6, 0.5, GH, x0 + 0.3 + i * (GW - 0.6) / 10, y0 - 0.2, 0, M['concreto'], 0.01)
    box('Cobertura', GW + 0.2, GD + 0.2, 0.2, GX, GY, GH - 0.05, M['telha_cob'], 0.0)
    for k in range(5):
        box(f'Lanternim_{k}', 2.2, GD - 6, 0.25, GX - 24 + k * 12, GY, GH + 0.15, M['policarbonato'], 0.01, 'VIDRO')
    for i in range(6):
        for j in range(3):
            xx, yy = GX - 21 + i * 8.4, GY - 12 + j * 12
            cyl(f'Exaustor_{i}_{j}', 0.35, 0.6, xx, yy, GH + 0.15, M['aro'], 16)
            cyl(f'Exaustor_topo_{i}_{j}', 0.42, 0.4, xx, yy, GH + 0.75, M['aro'], 16, r_top=0.12)
    # docas
    for i in range(8):
        x = GX - 21 + i * 6
        box(f'Doca_vedacao_{i}', 3.5, 0.45, 3.5, x, y0 - 0.32, DOCK_H - 0.05, M['borracha'], 0.03)
        box(f'Doca_porta_{i}', 2.9, 0.05, 3.0, x, y0 - 0.56, DOCK_H + 0.1, M['porta_doca'], 0.004)
        box(f'Doca_faixa_{i}', 3.0, 0.08, 0.18, x, y0 - 0.58, DOCK_H + 3.12, M['amarelo'], 0.0)
        for dx in (-1.35, 1.35):
            box(f'Doca_batente_{i}_{dx}', 0.28, 0.35, 0.5, x + dx, y0 - 0.35, DOCK_H - 0.55, M['borracha'], 0.02)
        box(f'Doca_nivelador_{i}', 2.2, 0.4, 0.06, x, y0 - 0.32, DOCK_H - 0.06, M['aro'], 0.005)
        cyl(f'Doca_luz_{i}', 0.08, 0.6, x + 1.95, y0 - 0.35, DOCK_H + 2.6, M['grafite'], 10)
        for dx in (-2.4, 2.4):
            cyl(f'Defensa_{i}_{dx}', 0.11, 1.0, x + dx, y0 - 0.7, 0, M['amarelo'], 14)
    # marquise das docas com tirantes
    box('Marquise_docas', 50, 4.4, 0.22, GX, y0 - 2.2, 5.6, M['telha_cob'], 0.01)
    box('Marquise_rufo', 50, 0.12, 0.35, GX, y0 - 4.4, 5.5, M['branco'], 0.004)
    for k in range(7):
        xx = GX - 24 + k * 8
        tr = cyl(f'Tirante_{k}', 0.025, 5.6, xx, y0 - 0.2, 0, M['aro'], 8)
        tr.location = (xx, y0 - 0.1, 9.6)
        tr.rotation_euler = (math.radians(-142), 0, 0)
    # portas de pessoal e escada
    box('Porta_pessoal', 1.0, 0.06, 2.2, GX + 27, y0 - 0.14, DOCK_H, M['grafite'], 0.004)
    for k in range(6):
        box(f'Degrau_pessoal_{k}', 1.4, 0.3, 0.2 * (k + 1), GX + 27, y0 - 0.45 - (5 - k) * 0.3, 0, M['concreto'], 0.004)


def office(M):
    ox, oy = -33.0, -14.0
    box('Esc_base', 18, 11, 0.3, ox, oy, 0, M['concreto'], 0.01)
    for k, z in enumerate((0.3, 4.2)):
        box(f'Esc_miolo_{k}', 16.2, 9.2, 3.6, ox, oy, z, M['interior'], 0)
        box(f'Esc_forro_{k}', 16.8, 9.8, 0.02, ox, oy, z + 3.25, lib.mat_basic('Forro escritório', (0.7, 0.68, 0.64), 0.9), 0)
        for nm, sx, sy, xx, yy in (('f', 17, 0.02, ox, oy - 5.0), ('t', 17, 0.02, ox, oy + 5.0), ('e', 0.02, 10, ox - 8.5, oy), ('d', 0.02, 10, ox + 8.5, oy)):
            box(f'Esc_vidro_{k}_{nm}', sx, sy, 3.6, xx, yy, z, M['vidro_fachada'], 0, 'VIDRO')
        for i in range(10):
            cyl(f'Esc_luz_{k}_{i}', 0.25, 0.02, ox - 6.5 + (i % 5) * 3.2, oy - 2.0 + (i // 5) * 4.0, z + 3.22, M['luz'], 20)
        r = lib.rng(k + 5)
        for i in range(7):
            box(f'Esc_persiana_{k}_{i}', r.uniform(1.0, 2.0), 0.03, r.uniform(0.6, 2.2), ox - 7.5 + i * 2.4 + r.uniform(-0.3, 0.3), oy - 4.85, z + 3.6 - 0.05 - 2.2, M['cortina'], 0)
    box('Esc_laje', 17.6, 10.6, 0.3, ox, oy, 3.9, M['branco'], 0.01)
    box('Esc_cobertura', 17.6, 10.6, 0.5, ox, oy, 7.8, M['branco'], 0.01)
    for i in range(9):
        x = ox - 8 + i * 2
        box(f'Esc_brise_{i}', 0.2, 0.6, 7.5, x, oy - 5.3, 0.3, M['branco'], 0.006)
    for i in range(6):
        box(f'Esc_brise_lat_{i}', 0.6, 0.2, 7.5, ox + 8.8, oy - 4.0 + i * 1.6, 0.3, M['branco'], 0.006)
    box('Esc_marquise', 6, 3, 0.25, ox - 3, oy - 6.6, 3.0, M['grafite'], 0.01)
    for x in (ox - 5.8, ox - 0.2):
        box(f'Esc_pilar_marquise_{x}', 0.2, 0.2, 3.0, x, oy - 7.9, 0, M['grafite'], 0.004)
    # letreiro em letras caixa
    band = box('Esc_letreiro_fundo', 12.5, 0.2, 1.6, ox + 2.2, oy - 5.45, 8.4, M['grafite'], 0.01)
    bpy.ops.object.text_add(location=(ox - 3.4, oy - 5.56, 8.75))
    tx = bpy.context.object
    tx.name = 'Esc_letreiro'
    tx.data.body = 'LITORAL LOGÍSTICA'
    tx.data.size = 0.95
    tx.data.extrude = 0.04
    tx.data.space_character = 1.05
    tx.rotation_euler = (math.pi / 2, 0, 0)
    tx.data.materials.append(M['letra'])
    for c in tx.users_collection:
        c.objects.unlink(tx)
    lib.col('ARQ').objects.link(tx)
    box('Esc_marca', 0.22, 0.05, 1.0, ox - 3.85, oy - 5.57, 8.7, M['laranja'], 0.004)
    # passarela coberta até o galpão
    box('Passarela', 3, 7.8, 0.25, ox + 6.5, oy + 9.4, 3.2, M['branco'], 0.01)
    for y in (oy + 7.0, oy + 11.0):
        for x in (ox + 5.2, ox + 7.8):
            box(f'Passarela_pilar_{x}_{y}', 0.2, 0.2, 3.2, x, y, 0, M['grafite'], 0.004)
    box('Esc_calcada', 22, 4.0, 0.12, ox, oy - 7.0, 0, M['calcada'], 0.004)


def landscape(M):
    r = lib.rng(3)
    for x in range(-44, 45, 8):
        place('island_tree_01' if (x // 8) % 2 else 'tree_small_02', x, -52.0, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.3, 1.6), lod=0)
    for y in range(-48, 33, 10):
        place('tree_small_02', -52.0, y, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.3, 1.7), lod=0)
        place('island_tree_01', 52.0, y + 4, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.3, 1.7), lod=0)
    for x in range(-44, -21, 3):
        place('shrub_02', x, -21.0, 0, rot=r.uniform(0, 6.28), scale=r.uniform(0.55, 0.7), lod=1)
    lib.hedge('Cerca_viva_frente', 70, 1.0, 1.4, -13.0, -54.8, seed=4)
    # vizinhança: outros galpões e árvores ao longe
    tel = M['telha']
    for i, (x, y, w, d, h) in enumerate(((-120, 40, 70, 50, 11), (110, 30, 60, 45, 12), (-20, 120, 90, 50, 13),
                                         (140, -120, 60, 40, 10), (-150, -130, 70, 45, 11), (60, 140, 50, 40, 9))):
        box(f'Galpao_vizinho_{i}', w, d, h, x, y, 0, tel, 0.0)
        box(f'Galpao_vizinho_{i}_cob', w + 0.4, d + 0.4, 0.6, x, y, h, M['branco'], 0.0)
    for i in range(220):
        x, y = r.uniform(-260, 260), r.uniform(-220, 260)
        if -60 < x < 60 and -80 < y < 45:
            continue
        place(r.choice(('island_tree_01', 'tree_small_02')), x, y, 0, rot=r.uniform(0, 6.28), scale=r.uniform(1.4, 2.2), lod=0)
    for x in (-30, 0, 30):
        place('street_lamp_01', x, -58.6, 0, rot=math.pi / 2, collection='VEG')


def trucks(M):
    y0 = GY - GD / 2
    truck('Caminhao_a', GX - 15, y0 - 0.6, 0, M, 'cabine_branca')
    truck('Caminhao_b', GX + 3, y0 - 0.6, 0, M, 'cabine_azul')
    truck('Carreta_solta', GX + 15, y0 - 0.6, 0, M, with_tractor=False)
    truck('Caminhao_c', 40.5, -13.0, 0, M, 'cabine_vermelha')


def cameras():
    return {
        'geral': lib.camera('cam_geral', (-74.0, -86.0, 36.0), (-2.0, -6.0, 2.0), fov_v=38),
        'escritorio': lib.camera('cam_escritorio', (-17.0, -44.0, 1.7), (-31.0, -14.0, 1.7), fov_v=52, level=True, shift_y=0.12),
        'docas': lib.camera('cam_docas', (37.0, -47.0, 12.5), (7.0, -10.0, 3.5), fov_v=42),
        'implantacao': lib.camera('cam_implantacao', (2.0, -38.0, 128.0), (0.0, -8.0, 0.0), fov_v=40),
    }


if __name__ == '__main__':
    o = args()
    lib.reset_scene()
    lib.setup_render(samples=48 if o['preview'] else 384, width=800 if o['preview'] else 1600, height=500 if o['preview'] else 1000)
    lib.world(os.environ.get('ARQ_HDRI', 'kloofendal_48d_partly_cloudy_puresky'), 1.0, sun_azimuth_deg=int(os.environ.get('ARQ_SUN', '250')))
    M = materials()
    lawns, near = site(M)
    warehouse(M)
    office(M)
    landscape(M)
    trucks(M)
    for i, lw in enumerate(lawns):
        lib.lawn_hair(lw, per_m2=150 if o['preview'] else 280, children=30 if o['preview'] else 42, seed=i)
    lib.lawn_hair(near, per_m2=8 if o['preview'] else 14, children=40, length=0.09, seed=7, steps=2)
    cams = cameras()
    if o['save']:
        bpy.ops.wm.save_as_mainfile(filepath=o['save'])
    out = os.path.abspath(o['out'] or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
    views = o['views'].split(',') if o['views'] else list(cams)
    for v in (v for v in views if v in cams):
        lib.render(cams[v], os.path.join(out, f'galpao-{v}.png'), exposure=0.6)
