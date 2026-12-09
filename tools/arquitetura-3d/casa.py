"""
Casa Jacarandá — sobrado contemporâneo (projeto demonstrativo).

Uso:
  blender -b -P casa.py -- [--preview] [--views quintal,fachada] [--out DIR] [--save casa.blend]

Rua em -Y; quintal com piscina em +Y. Térreo de -8 a 8 em X e de -5 a 5 em Y.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
from lib import box, cyl, place, plane, window  # noqa: E402


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opt = {'preview': '--preview' in a, 'views': None, 'out': None, 'save': None}
    for k in ('--views', '--out', '--save'):
        if k in a:
            opt[k[2:]] = a[a.index(k) + 1]
    return opt


def materials():
    M = {}
    M['reboco'] = lib.mat_paint('Pintura branca', (0.8, 0.79, 0.76))
    M['reboco_muro'] = lib.mat_tex('Reboco muro', 'white_plaster_02', 2.5, tint=(1.12, 1.1, 1.05), variation=0.06, normal=0.5)
    M['concreto'] = lib.mat_tex('Concreto aparente', 'concrete_wall_008', 3.0, tint=(0.92, 0.9, 0.86), variation=0.08)
    M['madeira'] = lib.mat_tex('Madeira ripada', 'synthetic_wood', 2.4, tint=(0.95, 0.85, 0.74), rough_add=0.05, sat=0.8)
    M['deck'] = lib.mat_tex('Deck', 'wood_floor_deck', 2.2, tint=(0.8, 0.74, 0.68), sat=0.6)
    M['tapete'] = lib.mat_tex('Tapete', 'rough_linen', 0.35, tint=(0.55, 0.52, 0.48), variation=0.04, normal=0.8)
    M['interior'] = lib.mat_basic('Interior escuro', (0.035, 0.032, 0.03), rough=0.9)
    M['cortina'] = lib.mat_basic('Cortina voil', (0.85, 0.83, 0.79), rough=0.95, **{'Transmission Weight': 0.35})
    M['manta'] = lib.mat_basic('Manta asfáltica', (0.42, 0.42, 0.41), rough=0.85)
    M['piso'] = lib.mat_tex('Piso madeira', 'laminate_floor_02', 2.0, rough_scale=0.8, sat=0.6, tint=(0.95, 0.92, 0.88))
    M['porcelanato'] = lib.mat_tex('Porcelanato externo', 'square_concrete_pavers', 2.0, tint=(1.0, 0.98, 0.95), variation=0.06)
    M['calcada'] = lib.mat_tex('Calçada', 'concrete_tiles', 2.4, variation=0.1)
    M['asfalto'] = lib.mat_tex('Asfalto', 'asphalt_02', 6.0, variation=0.12)
    M['gramado'] = lib.mat_lawn_far()
    M['solo'] = lib.mat_tex('Solo do gramado', 'leafy_grass', 2.0, tint=(0.3, 0.5, 0.18), variation=0.15)
    M['pastilha'] = lib.mat_tex('Pastilha piscina', 'marble_mosaic_tiles', 0.9, tint=(0.38, 0.78, 1.0), rough_scale=0.5, variation=0.03)
    M['marmore'] = lib.mat_tex('Mármore', 'marble_01', 1.6, rough_scale=0.5, variation=0.02)
    M['nogueira'] = lib.mat_tex('Nogueira', 'walnut_veneer', 1.2, rough_scale=0.7, variation=0.02)
    M['carvalho'] = lib.mat_tex('Carvalho', 'kitchen_wood', 1.2, tint=(1.0, 0.95, 0.88), variation=0.02)
    M['linho'] = lib.mat_tex('Linho', 'rough_linen', 0.5, tint=(0.93, 0.9, 0.84), variation=0.02)
    M['aluminio'] = lib.mat_basic('Alumínio preto', (0.035, 0.035, 0.038), rough=0.35, metal=0.9)
    M['aco'] = lib.mat_basic('Aço grafite', (0.08, 0.085, 0.09), rough=0.4, metal=0.85)
    M['inox'] = lib.mat_basic('Inox', (0.75, 0.75, 0.74), rough=0.25, metal=1.0)
    M['laca'] = lib.mat_basic('Laca branca', (0.86, 0.85, 0.82), rough=0.3)
    M['laca_escura'] = lib.mat_basic('Laca grafite', (0.09, 0.09, 0.1), rough=0.35)
    M['tela'] = lib.mat_basic('Tela TV', (0.01, 0.01, 0.012), rough=0.08)
    M['terra'] = lib.mat_tex('Terra canteiro', 'leafy_grass', 2.0, tint=(0.45, 0.38, 0.3), variation=0.2)
    M['vidro'] = lib.mat_glass()
    M['agua'] = lib.mat_water()
    M['luz'] = lib.mat_emit('Luz quente', (1.0, 0.82, 0.6), 12.0)
    M['tecido_guarda'] = lib.mat_basic('Lona ombrelone', (0.85, 0.82, 0.76), rough=0.9, **{'Sheen Weight': 0.3})
    return M


def build(M):
    T = 3.0  # piso a piso do térreo (até a laje)
    P = 0.14  # embasamento

    # ---------------- Terreno, rua e calçada ----------------
    L, W, D = 10.0, 4.0, 1.4  # piscina
    PX, PY = -2.0, 11.6
    lib.plane_hole('Terreno', 600, (PX - L / 2, PX + L / 2, PY - W / 2, PY + W / 2), -0.02, M['gramado'])
    box('Asfalto', 400, 10, 0.05, 0, -18, -0.05, M['asfalto'], 0)
    for x in range(-150, 151, 8):
        box(f'Faixa_{x}', 3.5, 0.14, 0.006, x, -18, 0.0, lib.mat_basic('Tinta viária', (0.85, 0.85, 0.82), 0.6), 0)
    box('Meio-fio', 400, 0.18, 0.16, 0, -12.95, -0.05, M['concreto'], 0.01)
    box('Calçada', 400, 2.9, 0.12, 0, -11.45, -0.02, M['calcada'], 0.004)
    # calçada do outro lado da rua, com faixa de grama
    box('Meio-fio_oposto', 400, 0.18, 0.16, 0, -23.05, -0.05, M['concreto'], 0.01)
    box('Calçada_oposta', 400, 2.2, 0.12, 0, -24.2, -0.02, M['calcada'], 0.004)

    # ---------------- Lote ----------------
    for name, sx, sy, x, y in (('Muro_esq', 0.2, 27, -12, 3.5), ('Muro_dir', 0.2, 27, 14, 3.5), ('Muro_fundo', 26.2, 0.2, 1, 17)):
        box(name, sx, sy, 1.6, x, y, 0, M['reboco_muro'], 0.01)
        box(name + '_rufo', sx + 0.06, sy + 0.06, 0.04, x, y, 1.6, M['concreto'], 0.005)
    # gramado do lote, sem a casa, pisos, deck e piscina (para a grama)
    lawn = lib.lawn_grid('Gramado_lote', -11.9, 13.9, -10.0, 16.9, exclude=(
        (-8.3, 8.3, -5.3, 8.7),  # casa e deck
        (-8.3, 4.3, 8.3, 14.9),  # borda da piscina (a borda cobre a célula parcial)
        (8.1, 13.7, -10.0, -0.9),  # garagem
        (5.0, 7.0, -10.0, -5.0),  # caminho
        (-12.0, -1.5, -10.0, -8.3),  # canteiro
    ), cell=0.25, mat=M['solo'])
    # caminho da porta e acesso da garagem
    box('Caminho', 1.8, 5.2, 0.04, 6, -7.6, 0, M['porcelanato'], 0.003)
    box('Acesso_garagem', 5.4, 9.0, 0.04, 10.9, -5.5, 0, M['porcelanato'], 0.003)
    # canteiro frontal com mureta baixa
    box('Mureta_frente', 10.4, 0.25, 0.45, -6.8, -9.6, 0, M['concreto'], 0.01)
    box('Canteiro_frente', 10.4, 1.2, 0.3, -6.8, -9.0, 0, M['terra'], 0.005)

    # ---------------- Térreo ----------------
    box('Embasamento', 16.4, 10.4, P, 0, 0, 0, M['concreto'], 0.01)
    box('Piso_interno', 15.6, 9.6, 0.01, 0, 0, P, M['piso'], 0)
    # fundo (+Y): pano de vidro de correr na área social + trecho cego
    window('Pano_vidro', 12.0, T - P, -2, 4.95, P, rot_z=math.pi, panes=4, frame=0.06, depth=0.12, mat_frame=M['aluminio'], mat_glass=M['vidro'])
    box('Parede_fundo_cega', 4.0, 0.2, T - P, 6.0, 4.9, P, M['reboco'])
    # frente (-Y): parede com porta pivotante de madeira e janela alta
    box('Parede_frente_a', 13.3, 0.2, T - P, -1.35, -4.9, P, M['reboco'])
    box('Parede_frente_b', 1.3, 0.2, T - P, 7.35, -4.9, P, M['reboco'])
    box('Porta', 1.4, 0.08, 2.7, 6.0, -4.98, P, M['madeira'], 0.004)
    box('Puxador', 0.04, 0.06, 1.2, 6.5, -5.05, P + 0.75, M['inox'], 0.004)
    box('Parede_sobre_porta', 1.4, 0.2, T - P - 2.7, 6.0, -4.9, P + 2.7, M['reboco'])
    place('security_light', 7.0, -5.0, 2.3, rot=0, collection='VEG')
    box('Marquise', 2.6, 1.5, 0.16, 6.0, -5.7, 2.95, M['concreto'], 0.006)
    for i in range(30):
        box(f'Ripa_frente_{i}', 0.07, 0.06, T - P - 0.1, -7.75 + i * 0.2, -5.06, P + 0.05, M['madeira'], 0.003)
    for i, ch in enumerate((0.0, 0.16, 0.32)):
        box(f'Numero_{i}', 0.1, 0.02, 0.22, 4.9 + ch, -5.02, 1.9, M['aco'], 0.002)
    # laterais
    box('Parede_esq', 0.2, 10.0, T - P, -8.0, 0, P, M['reboco'])
    box('Parede_dir', 0.2, 10.0, T - P, 8.0, 0, P, M['reboco'])
    # laje do térreo: vira terraço onde não há pavimento superior
    box('Laje_terreo', 16.8, 11.0, 0.3, 0, 0.1, T, M['reboco'], 0.01)

    # ---------------- Interior (visto pelo vidro) ----------------
    z0 = P + 0.01
    place('sofa_03', -5.0, 0.6, z0, rot=math.pi, collection='VEG')
    place('throw_pillows_01', -5.9, 0.75, z0 + 0.42, rot=math.pi + 0.2, collection='VEG')
    place('modern_coffee_table_01', -5.0, 2.1, z0, collection='VEG')
    place('modern_arm_chair_01', -6.9, 2.6, z0, rot=math.pi * 0.75, collection='VEG')
    box('Tapete', 3.4, 2.6, 0.012, -5.0, 1.9, z0, M['linho'], 0)
    # jantar: mesa de carvalho e cadeiras
    box('Tapete_jantar', 3.6, 2.6, 0.01, 0, 1.6, z0, M['tapete'], 0)
    place('pachira_aquatica_01', 2.6, 4.3, z0, rot=1.3, scale=0.9, collection='VEG')
    place('potted_plant_04', -2.6, 4.4, z0, rot=0.4, collection='VEG')
    place('side_table_01', -3.3, 0.5, z0, collection='VEG')
    # cortinas de voil recolhidas nas pontas do pano de vidro
    for x in (-7.75, 3.75):
        for k in range(5):
            box(f'Voil_{x}_{k}', 0.09, 0.09, T - P - 0.08, x + (k - 2) * 0.07, 4.62 + (k % 2) * 0.05, P + 0.03, M['cortina'], 0.03)
    box('Mesa_tampo', 2.4, 1.0, 0.05, 0, 1.6, z0 + 0.7, M['carvalho'], 0.006)
    for dx in (-1.0, 1.0):
        box(f'Mesa_pe_{dx}', 0.08, 0.8, 0.7, dx, 1.6, z0, M['aco'], 0.004)
    for dx in (-0.75, 0.0, 0.75):
        place('dining_chair_02', dx, 2.45, z0, rot=math.pi, collection='VEG')
        place('dining_chair_02', dx, 0.75, z0, rot=0, collection='VEG')
    for dx in (-0.6, 0.6):
        place('modern_ceiling_lamp_01', dx, 1.6, T - 0.95, collection='VEG')
    # cozinha: ilha com tampo de mármore e armários ao fundo
    box('Ilha', 3.2, 1.0, 0.88, 4.2, 1.2, z0, M['nogueira'], 0.006)
    box('Ilha_tampo', 3.3, 1.1, 0.04, 4.2, 1.2, z0 + 0.88, M['marmore'], 0.004)
    for dx in (3.3, 4.2, 5.1):
        place('bar_chair_round_01', dx, 2.0, z0, rot=math.pi, collection='VEG')
    box('Armarios_baixos', 3.8, 0.62, 0.88, 6.0, 4.45, z0, M['laca'], 0.006)
    box('Bancada_fundo', 3.8, 0.64, 0.04, 6.0, 4.45, z0 + 0.88, M['marmore'], 0.004)
    box('Armarios_altos', 3.8, 0.38, 0.9, 6.0, 4.6, z0 + 1.75, M['laca'], 0.006)
    box('Torre_quente', 0.8, 0.62, 2.6, 7.5, 2.2, z0, M['laca_escura'], 0.006, rot_z=math.pi / 2)
    box('Coifa', 0.9, 0.5, 0.06, 6.0, 4.5, z0 + 1.62, M['inox'], 0.004)
    # estar: painel da TV na parede lateral
    box('Painel_TV', 0.05, 2.8, 2.2, -7.86, 1.2, z0 + 0.3, M['nogueira'], 0.004)
    box('TV', 0.04, 1.65, 0.95, -7.8, 1.2, z0 + 1.0, M['tela'], 0.004)
    place('modern_wooden_cabinet', -7.55, 1.2, z0, rot=-math.pi / 2, collection='VEG')
    place('pachira_aquatica_01', -7.1, 4.2, z0, collection='VEG')
    place('calathea_orbifolia_01', 3.6, 4.2, z0, collection='VEG')
    # escada em balanço até o pavimento superior
    for i in range(13):
        box(f'Degrau_{i}', 1.1, 0.28, 0.06, -1.2, -4.25 + i * 0.27, z0 + 0.17 + i * 0.22, M['carvalho'], 0.004)
    box('Parede_escada', 0.15, 4.2, T - P, -1.85, -2.8, P, M['concreto'], 0.006)
    # luz: spots embutidos e luz de preenchimento quente
    for x in (-6, -3, 0, 3, 6):
        for y in (-2.5, 1.5):
            cyl(f'Spot_{x}_{y}', 0.05, 0.01, x, y, T - 0.012, M['luz'], 12)
            lib.spot(f'Luz_spot_{x}_{y}', x, y, T - 0.03, energy=30, color=(1.0, 0.86, 0.7))
    bpy.ops.object.light_add(type='AREA', location=(-1, 0.5, T - 0.15))
    fill = bpy.context.object
    fill.data.shape = 'RECTANGLE'
    fill.data.size, fill.data.size_y = 12, 6
    fill.data.energy = 250
    fill.visible_camera = False
    fill.visible_glossy = False
    fill.visible_transmission = False
    fill.data.color = (1.0, 0.93, 0.85)
    col_move(fill, 'LUZ')

    # ---------------- Pavimento superior ----------------
    U = T + 0.3
    H2 = 3.0
    box('Volume_superior', 12.0, 9.2, H2, -1.0, 1.0, U, M['reboco'])
    # fachada do quintal revestida de madeira com janela em fita
    box('Revestimento_madeira', 12.1, 0.1, H2, -1.0, 5.65, U, M['madeira'], 0.004)
    window('Janela_fita', 9.0, 1.5, -1.6, 5.72, U + 0.9, rot_z=math.pi, panes=3, frame=0.06, depth=0.1, mat_frame=M['aluminio'], mat_glass=M['vidro'])
    box('Peitoril_fita', 9.1, 0.3, 0.06, -1.6, 5.8, U + 0.84, M['aluminio'], 0.003)
    box('Fundo_fita', 9.0, 0.02, 1.5, -1.6, 5.61, U + 0.9, M['interior'], 0)
    for i, (x, w) in enumerate(((-5.2, 1.6), (-0.6, 1.1), (2.4, 0.9))):
        box(f'Cortina_fita_{i}', w, 0.03, 1.46, x, 5.64, U + 0.92, M['cortina'], 0)
    # fachada da rua: brises verticais de madeira
    box('Viga_brises', 12.1, 0.6, 0.12, -1.0, -3.85, U + H2 - 0.12, M['reboco'])
    for i in range(29):
        x = -6.6 + i * 0.4
        box(f'Brise_{i}', 0.1, 0.12, H2 - 0.12, x, -4.1, U, M['madeira'], 0.004)
    window('Vidro_quartos', 11.0, 2.2, -1.0, -3.65, U + 0.4, panes=4, mat_frame=M['aluminio'], mat_glass=M['vidro'])
    box('Fundo_quartos', 11.0, 0.02, 2.2, -1.0, -3.58, U + 0.4, M['interior'], 0)
    for i, (x, w) in enumerate(((-5.4, 1.8), (-1.5, 1.2), (3.0, 1.6))):
        box(f'Cortina_quartos_{i}', w, 0.03, 2.16, x, -3.61, U + 0.42, M['cortina'], 0)
    # cobertura com beiral e platibanda
    box('Laje_cobertura', 13.0, 10.4, 0.28, -1.0, 1.0, U + H2, M['reboco'], 0.01)
    box('Rufo_cobertura', 13.06, 10.46, 0.05, -1.0, 1.0, U + H2 + 0.28, M['concreto'], 0.004)
    R = U + H2 + 0.28
    box('Platibanda_manta', 12.6, 10.0, 0.012, -1.0, 1.0, R + 0.05, M['manta'], 0)
    for name, sx, sy, x, y in (('Plat_n', 13.06, 0.2, -1.0, 6.13), ('Plat_s', 13.06, 0.2, -1.0, -4.13),
                               ('Plat_l', 0.2, 10.46, 5.43, 1.0), ('Plat_o', 0.2, 10.46, -7.43, 1.0)):
        box(name, sx, sy, 0.35, x, y, R, M['reboco'], 0.008)
    solar = lib.mat_solar()
    for row in range(2):
        for k in range(7):
            pn = box(f'Placa_{row}_{k}', 1.05, 1.75, 0.035, -6.0 + k * 1.12, 2.2 + row * 1.95, R + 0.35, solar, 0.003)
            pn.rotation_euler = (math.radians(-12), 0, 0)
            box(f'Placa_moldura_{row}_{k}', 1.07, 1.77, 0.03, -6.0 + k * 1.12, 2.2 + row * 1.95, R + 0.33, M['aluminio'], 0.003).rotation_euler = pn.rotation_euler
            for dy in (-0.7, 0.7):
                box(f'Placa_suporte_{row}_{k}_{dy}', 0.04, 0.04, 0.33 + (0.15 if dy < 0 else -0.15) + 0.15, -6.0 + k * 1.12, 2.2 + row * 1.95 + dy, R + 0.05, M['aco'], 0)
    for i, x in enumerate((1.6, 2.7)):
        box(f'Condensadora_{i}', 0.85, 0.32, 0.6, x, -2.9, R + 0.06, M['laca'], 0.01)
        cyl(f'Condensadora_grade_{i}', 0.22, 0.005, x - 0.12, -3.065, R + 0.36, M['aco'], 20).rotation_euler = (math.pi / 2, 0, 0)
    box('Caixa_dagua', 1.6, 1.6, 1.1, 3.6, 0.6, R + 0.06, M['concreto'], 0.02)
    # terraço sobre o térreo, com guarda-corpo de vidro
    box('Deck_terraco', 3.2, 10.8, 0.03, 6.7, 0.1, U, M['deck'], 0.003)
    box('Guarda_terraco_lat', 0.02, 10.8, 1.05, 8.32, 0.1, U, M['vidro'], 0, 'VIDRO')
    box('Guarda_terraco_f', 3.2, 0.02, 1.05, 6.7, 5.48, U, M['vidro'], 0, 'VIDRO')
    box('Guarda_terraco_r', 3.2, 0.02, 1.05, 6.7, -5.28, U, M['vidro'], 0, 'VIDRO')
    box('Corrimao', 0.05, 10.8, 0.04, 8.32, 0.1, U + 1.05, M['aluminio'], 0.003)
    place('planter_box_01', 7.5, 4.6, U, rot=math.pi / 2, collection='VEG')
    place('planter_box_01', 7.5, -4.4, U, rot=math.pi / 2, collection='VEG')
    place('mid_century_lounge_chair', 6.4, 2.0, U, rot=math.pi * 1.2, collection='VEG')

    # ---------------- Garagem ----------------
    for x, y in ((8.6, -8.6), (13.2, -8.6), (8.6, -0.4), (13.2, -0.4)):
        box(f'Pilar_garagem_{x}_{y}', 0.15, 0.15, 2.8, x, y, 0, M['aco'], 0.004)
    box('Viga_garagem', 5.0, 8.6, 0.12, 10.9, -4.5, 2.8, M['aco'], 0.006)
    for i in range(19):
        y = -8.5 + i * 0.45
        box(f'Ripa_pergola_{i}', 4.9, 0.06, 0.18, 10.9, y, 2.62, M['madeira'], 0.004)
    box('Policarbonato', 5.0, 8.6, 0.012, 10.9, -4.5, 2.93, lib.mat_glass('Policarbonato', (0.92, 0.92, 0.9), 0.15), 0, 'VIDRO')

    # ---------------- Quintal ----------------
    box('Deck', 16.4, 3.6, 0.08, 0, 6.8, 0, M['deck'], 0.004)
    box('Borda_piscina', 12.8, 6.8, 0.1, -2, 11.6, 0, M['porcelanato'], 0.004)
    # piscina: casca em pastilha (paredes e fundo) e lâmina d'água
    box('Piscina_fundo', L, W, 0.05, -2, 11.6, -D, M['pastilha'], 0)
    box('Piscina_p1', L, 0.05, D, -2, 11.6 - W / 2, -D, M['pastilha'], 0)
    box('Piscina_p2', L, 0.05, D, -2, 11.6 + W / 2, -D, M['pastilha'], 0)
    box('Piscina_p3', 0.05, W, D, -2 - L / 2, 11.6, -D, M['pastilha'], 0)
    box('Piscina_p4', 0.05, W, D, -2 + L / 2, 11.6, -D, M['pastilha'], 0)
    # a borda vira moldura em volta da piscina
    cutter = box('Recorte', L, W, 1.0, -2, 11.6, -0.5, None, 0)
    lib.cut(bpy.data.objects['Borda_piscina'], cutter)
    plane('Agua', L, W, -2, 11.6, -0.06, M['agua'], 'VIDRO')
    # espreguiçadeiras de madeira com almofada
    for i, x in enumerate((-5.6, -4.0)):
        box(f'Espreg_base_{i}', 0.72, 1.95, 0.28, x, 15.2, 0.1, M['carvalho'], 0.01)
        box(f'Espreg_almof_{i}', 0.66, 1.3, 0.07, x, 14.85, 0.38, M['linho'], 0.025)
        enc = box(f'Espreg_encosto_{i}', 0.66, 0.7, 0.07, x, 15.85, 0.42, M['linho'], 0.025)
        enc.rotation_euler = (math.radians(-38), 0, 0)
    box('Mesa_apoio_piscina', 0.45, 0.45, 0.4, -4.8, 15.6, 0.1, M['carvalho'], 0.01)

    # ---------------- Paisagismo ----------------
    place('tree_small_02', 11.6, 14.6, 0, rot=0.6, lod=0)
    place('island_tree_01', -9.6, 13.6, 0, rot=2.0, scale=1.15, lod=0)
    place('tree_small_02', -10.3, -7.2, 0, rot=2.6, scale=0.9, lod=0)
    place('shrub_02', 12.6, 7.5, 0, rot=1.0, scale=1.1, lod=0)
    place('shrub_02', -10.8, 5.5, 0, rot=4.0, scale=1.0, lod=0)
    place('island_tree_01', 12.2, 2.0, 0, rot=0.4, scale=0.9, lod=0)
    place('island_tree_01', 19, -15.5, 0, rot=1.2, scale=1.3, lod=0)
    place('tree_small_02', -20, -15.5, 0, rot=0.3, scale=1.2, lod=0)
    r = lib.rng(7)
    for i in range(14):
        x = -9.5 + i * 1.25
        place('shrub_02', x, 16.2 + r.uniform(-0.2, 0.2), 0, rot=r.uniform(0, 6.28), scale=r.uniform(0.45, 0.6), lod=1)
    for i in range(7):
        place('shrub_02', -11.0, -2.5 + i * 1.3, 0, rot=r.uniform(0, 6.28), scale=r.uniform(0.4, 0.5), lod=1)
    for i in range(10):
        place('fern_02', -11.6 + i * 1.0, -9.0, 0.3, rot=r.uniform(0, 6.28), scale=r.uniform(0.6, 0.8))
    for i in range(6):
        place('shrub_01', 3.0 + i * 0.5, -9.0 + r.uniform(-0.3, 0.3), 0, rot=r.uniform(0, 6.28), scale=2.2, lod=1)
    for i in range(6):
        place('shrub_02', -11.0 + i * 1.7, -9.0, 0.3, rot=r.uniform(0, 6.28), scale=r.uniform(0.35, 0.45), lod=1)
    for x in (-7.0, -3.4):
        place('searsia_lucida', x, -7.4, 0, rot=r.uniform(0, 6.28), scale=0.9, lod=1)

    # entorno arborizado (condomínio): árvores e arbustos além dos muros
    r2 = lib.rng(21)
    placed = 0
    while placed < 150:
        x, y = r2.uniform(-110, 110), r2.uniform(-90, 120)
        if -13.5 < x < 15.5 and -10.5 < y < 18.5:
            continue  # lote
        if -26.5 < y < -9.5:
            continue  # rua e calçadas
        kind = r2.choice(('tree_small_02', 'island_tree_01', 'island_tree_01'))
        far = math.hypot(x, y) > 45
        place(kind, x, y, 0, rot=r2.uniform(0, 6.28), scale=r2.uniform(1.4, 2.2) if far else r2.uniform(1.0, 1.6), lod=0)
        if r2.random() < 0.6:
            place('shrub_02', x + r2.uniform(-3, 3), y + r2.uniform(-3, 3), 0, rot=r2.uniform(0, 6.28), scale=r2.uniform(0.9, 1.4), lod=1)
        placed += 1
    # cerca viva do lado de fora dos muros
    lib.hedge('Cerca_viva_e', 1.0, 27.5, 2.4, -12.9, 3.6, seed=1)
    lib.hedge('Cerca_viva_d', 1.0, 27.5, 2.4, 14.9, 3.6, seed=2)
    lib.hedge('Cerca_viva_f', 28.8, 1.0, 2.4, 1.0, 17.9, seed=3)

    # postes na calçada
    for x in (-16, 16):
        place('street_lamp_01', x, -12.6, 0, rot=math.pi / 2, collection='VEG')

    # gramado com fios também no entorno próximo (menos denso)
    out = (-12.7, 14.7, -10.2, 17.7)
    near = [lib.lawn_grid('Gramado_entorno_fundo', -44, 46, -9.6, 46, exclude=(out,), cell=1.0, mat=M['gramado']),
            lib.lawn_grid('Gramado_entorno_frente', -44, 46, -56, -25.3, cell=1.0, mat=M['gramado'])]
    for ob in near:
        ob.location.z = -0.015
    return lawn, near


def col_move(ob, name):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    lib.col(name).objects.link(ob)


def grass(lawn, near, preview=False):
    lib.lawn_hair(lawn, per_m2=150 if preview else 300, children=30 if preview else 45)
    for i, ob in enumerate(near):
        lib.lawn_hair(ob, per_m2=14 if preview else 22, children=40, length=0.08, seed=5 + i, steps=2)


def cameras():
    return {
        'quintal': lib.camera('cam_quintal', (7.5, 16.7, 4.4), (-1.8, 3.2, 2.2), fov_v=52),
        'deck': lib.camera('cam_deck', (-7.2, 15.9, 1.6), (0.0, 4.0, 1.9), fov_v=50, level=True, shift_y=0.1),
        'fachada': lib.camera('cam_fachada', (21.0, -27.5, 1.7), (2.0, -2.0, 3.0), fov_v=34, level=True, shift_y=0.12),
        'aerea': lib.camera('cam_aerea', (24.0, 30.0, 30.0), (0.5, 3.0, 0.0), fov_v=38),
        'grama': lib.camera('cam_grama', (-9.0, 10.0, 1.2), (-9.0, 14.0, 0.0), fov_v=40),
        'cerca': lib.camera('cam_cerca', (-18.0, 4.0, 2.0), (-12.9, 6.0, 1.2), fov_v=45),
        'interior': lib.camera('cam_interior', (4.6, -1.6, 1.4), (-6.0, 2.6, 1.15), fov_v=56, level=True),
    }


if __name__ == '__main__':
    o = args()
    lib.reset_scene()
    lib.setup_render(samples=48 if o['preview'] else 384, width=800 if o['preview'] else 1600, height=500 if o['preview'] else 1000)
    elev, rot = lib.world(os.environ.get('ARQ_HDRI', 'kloofendal_48d_partly_cloudy_puresky'), 1.0, sun_azimuth_deg=int(os.environ.get('ARQ_SUN', '135')))
    print('sol elevação', round(elev, 1))
    M = materials()
    lawn, near = build(M)
    grass(lawn, near, o['preview'])
    cams = cameras()
    if o['save']:
        bpy.ops.wm.save_as_mainfile(filepath=o['save'])
    out = os.path.abspath(o['out'] or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
    views = o['views'].split(',') if o['views'] else list(cams)
    expo = {'interior': 1.3}
    for v in (v for v in views if v in cams):
        lib.render(cams[v], os.path.join(out, f'casa-{v}.png'), exposure=expo.get(v, 0.6))
