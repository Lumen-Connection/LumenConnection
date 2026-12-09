"""
Apartamento Brisa — 2 quartos (1 suíte) com varanda gourmet (projeto demonstrativo).

Uso:
  blender -b -P apartamento.py -- [--preview] [--views maquete,planta] [--out DIR] [--save x.blend]

Varanda em -Y. Faixa social (estar, jantar e cozinha) de y -3.8 a 0.4;
faixa íntima (quartos e banhos) de y 0.4 a 3.8. Pé-direito 2,70 m.
As áreas batem com APARTAMENTO_ROOMS (src/components/arquitetura/scenes).
"""
import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import mobilia as mb  # noqa: E402
from lib import box, cyl, place  # noqa: E402

H = 2.7
EXT = 0.2
INT = 0.12

ROOMS = [
    {'pt': 'Suíte', 'en': 'Master suite', 'area': 12.2, 'x': -3.4, 'y': 2.1},
    {'pt': 'Banho', 'en': 'Bath', 'area': 4.0, 'x': -0.7, 'y': 2.7},
    {'pt': 'Quarto', 'en': 'Bedroom', 'area': 10.9, 'x': 1.8, 'y': 1.4},
    {'pt': 'Banho', 'en': 'Bath', 'area': 6.1, 'x': 4.3, 'y': 1.6},
    {'pt': 'Estar e jantar', 'en': 'Living & dining', 'area': 28.6, 'x': -1.6, 'y': -2.9},
    {'pt': 'Cozinha', 'en': 'Kitchen', 'area': 15.1, 'x': 3.3, 'y': -0.75},
    {'pt': 'Varanda gourmet', 'en': 'Balcony', 'area': 12.2, 'x': -1.8, 'y': -5.05},
]


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opt = {'preview': '--preview' in a, 'views': None, 'out': None, 'save': None}
    for k in ('--views', '--out', '--save'):
        if k in a:
            opt[k[2:]] = a[a.index(k) + 1]
    return opt


def materials():
    M = mb.materials()
    M['laje'] = lib.mat_tex('Laje concreto', 'concrete_wall_008', 3.0, tint=(0.9, 0.88, 0.85), variation=0.06)
    M['deck'] = lib.mat_tex('Porcelanato varanda', 'square_concrete_pavers', 1.6, tint=(0.95, 0.93, 0.9), variation=0.05)
    M['churrasqueira'] = lib.mat_tex('Churrasqueira', 'grey_cartago_02', 1.2, tint=(0.55, 0.55, 0.55), variation=0.02)
    M['terra'] = lib.mat_tex('Terra vaso', 'leafy_grass', 1.0, tint=(0.3, 0.25, 0.2), variation=0.1)
    return M


def floor(name, x0, x1, y0, y1, mat, z=0.0):
    return box(name, x1 - x0, y1 - y0, 0.02, (x0 + x1) / 2, (y0 + y1) / 2, z, mat, 0)


def build(M):
    # laje do andar e laje da varanda
    box('Laje', 11.0, 8.2, 0.25, 0, 0, -0.25, M['laje'], 0.01)
    box('Laje_varanda', 7.2, 1.8, 0.25, -1.8, -4.85, -0.25, M['laje'], 0.01)

    # pisos
    floor('Piso_estar', -5.2, 1.6, -3.8, 0.4, M['piso_madeira'])
    floor('Piso_cozinha', 1.6, 5.2, -3.8, 0.4, M['piso_porcelanato'])
    floor('Piso_suite', -5.2, -1.6, 0.4, 3.8, M['piso_madeira'])
    floor('Piso_hall', -1.6, 0.2, 0.4, 1.6, M['piso_madeira'])
    floor('Piso_banho_suite', -1.6, 0.2, 1.6, 3.8, M['piso_banho'])
    floor('Piso_quarto', 0.2, 3.4, 0.4, 3.8, M['piso_madeira'])
    floor('Piso_banho', 3.4, 5.2, 0.4, 3.8, M['piso_banho'])
    floor('Piso_varanda', -5.2, 1.6, -5.65, -3.8, M['deck'])

    # paredes externas
    mb.wall('Ext_fundo', -5.4, 5.4, 3.9, EXT, H, M, 'x', [(1.0, 2.6, 'janela'), (3.95, 4.75, 'janela_alta')])
    mb.wall('Ext_frente', -5.4, 5.4, -3.9, EXT, H, M, 'x', [(-5.05, 1.45, 'vidro'), (2.6, 4.6, 'janela')])
    mb.wall('Ext_esq', -3.8, 3.8, -5.3, EXT, H, M, 'y', [(1.3, 2.9, 'janela')])
    mb.wall('Ext_dir', -3.8, 3.8, 5.3, EXT, H, M, 'y', [(-0.75, 0.15, 'porta')])

    # paredes internas
    mb.wall('Int_quartos', -5.2, 5.2, 0.4, INT, H, M, 'x', [(-1.4, -0.6, 'porta'), (1.0, 1.8, 'porta'), (3.6, 4.4, 'porta')])
    mb.wall('Int_suite', 0.46, 3.84, -1.6, INT, H, M, 'y', [(0.7, 1.5, 'porta')])
    mb.wall('Int_banho_quarto', 0.46, 3.84, 0.2, INT, H, M, 'y')
    mb.wall('Int_quarto_banho', 0.46, 3.84, 3.4, INT, H, M, 'y')
    mb.wall('Int_hall_banho', -1.54, 0.14, 1.6, INT, H, M, 'x', [(-1.2, -0.4, 'porta')])
    # portas abertas
    mb.door_leaf('Porta_hall', -1.4, 0.46, 0.8, M, 90, 1, 'x')
    mb.door_leaf('Porta_quarto', 1.0, 0.46, 0.8, M, 90, 1, 'x')
    mb.door_leaf('Porta_banho', 4.4, 0.46, 0.8, M, -90, -1, 'x')
    mb.door_leaf('Porta_suite', -1.66, 1.5, 0.8, M, 90, -1, 'y')
    mb.door_leaf('Porta_banho_suite', -0.4, 1.66, 0.8, M, -90, 1, 'x')
    mb.door_leaf('Porta_entrada', 5.24, -0.75, 0.9, M, 90, 1, 'y')

    # revestimento dos banheiros (meia altura no box)
    for nm, x0, x1, y0, y1 in (('bs', -1.54, 0.14, 1.66, 3.8), ('b2', 3.46, 5.2, 0.46, 3.8)):
        box(f'Revest_{nm}_fundo', x1 - x0, 0.012, 2.1, (x0 + x1) / 2, y1 - 0.006, 0.02, M['revest_banho'], 0)
        box(f'Revest_{nm}_esq', 0.012, y1 - y0, 2.1, x0 + 0.006, (y0 + y1) / 2, 0.02, M['revest_banho'], 0)
        box(f'Revest_{nm}_dir', 0.012, y1 - y0, 2.1, x1 - 0.006, (y0 + y1) / 2, 0.02, M['revest_banho'], 0)

    # ---------------- Estar e jantar ----------------
    mb.rug('Tapete_estar', -3.5, -1.8, 2.6, 2.0, M)
    # sofá e poltrona de frente para o painel da TV (em -X)
    mb.sofa('Sofa', -2.35, -1.8, 2.3, M, rot=-math.pi / 2)
    place('throw_pillows_01', -2.4, -1.2, 0.46, rot=-math.pi / 2 + 0.3, collection='VEG')
    mb.coffee_table('Mesa_centro', -3.55, -1.8, M, 0.42)
    mb.tv_wall('Painel_TV', -5.08, -1.8, 2.3, M, rot=math.pi / 2)
    place('mid_century_lounge_chair', -3.7, -3.05, 0, rot=math.radians(-135), collection='VEG')
    place('pachira_aquatica_01', -4.75, -0.25, 0, rot=0.4, scale=0.9, collection='VEG', var='b')
    place('potted_plant_04', -0.5, 0.12, 0.8, rot=0.4, collection='VEG')
    mb.dining_table('Mesa_jantar', 0.1, -1.6, 1.6, 0.9, M)
    for dx in (-0.4, 0.4):
        place('dining_chair_02', dx + 0.1, -2.25, 0, rot=math.pi, collection='VEG')
        place('dining_chair_02', dx + 0.1, -0.95, 0, rot=0, collection='VEG')
    place('modern_ceiling_lamp_01', 0.1, -1.6, H - 0.95, collection='VEG')
    mb.curtain('Cortina_sala', -4.6, -3.68, 1.1, H - 0.08, M, folds=9)
    mb.curtain('Cortina_sala_b', 0.95, -3.68, 0.9, H - 0.08, M, folds=8)
    box('Aparador', 1.4, 0.4, 0.8, -0.9, 0.12, 0, M['madeira_escura'], 0.006)
    box('Quadro', 1.0, 0.03, 0.7, -0.9, 0.31, 1.35, M['quadro'], 0.004)

    # ---------------- Cozinha ----------------
    mb.kitchen_run('Bancada', 4.9, -2.0, 2.4, M, rot=-math.pi / 2, sink_at=-0.6, cook_at=0.6)
    mb.fridge('Geladeira', 4.86, -3.42, M, rot=-math.pi / 2)
    box('Ilha', 1.8, 0.8, 0.88, 2.7, -2.0, 0, M['laca_cozinha'], 0.006)
    box('Ilha_tampo', 1.95, 0.95, 0.03, 2.7, -2.0, 0.88, M['bancada'], 0.003)
    for dx in (2.2, 3.2):
        place('bar_chair_round_01', dx, -1.3, 0, rot=0, collection='VEG')  # de frente para a ilha (-Y)
    for dx in (2.3, 3.1):
        place('modern_ceiling_lamp_01', dx, -2.0, H - 0.85, scale=0.7, collection='VEG')
    place('calathea_orbifolia_01', 1.95, 0.05, 0, collection='VEG', var='b')

    # ---------------- Suíte ----------------
    mb.bed('Cama_suite', -3.5, 2.75, 1.6, 2.0, M, duvet='linho_cinza', throw='manta')
    mb.nightstand('Criado_a', -4.6, 3.5, M)
    mb.nightstand('Criado_b', -2.4, 3.5, M)
    mb.wardrobe('Roupeiro_suite', -1.95, 2.65, 2.2, M, d=0.58, rot=-math.pi / 2)
    mb.rug('Tapete_suite', -3.5, 1.5, 2.2, 1.4, M, mat='tapete')
    mb.curtain('Cortina_suite', -5.12, 2.1, 1.9, H - 0.08, M, rot=-math.pi / 2, mat_key='blackout', folds=12)

    # ---------------- Quarto ----------------
    mb.bed('Cama_quarto', 1.25, 2.75, 1.2, 1.95, M, rot=math.pi / 2, duvet='linho_areia', throw='manta_verde')
    mb.nightstand('Criado_q', 0.6, 3.55, M, lamp=True)
    mb.wardrobe('Roupeiro_quarto', 3.05, 1.35, 1.6, M, d=0.55, rot=-math.pi / 2)
    mb.desk('Escrivaninha', 2.85, 3.45, 1.0, M, rot=-math.pi / 2)
    place('modern_arm_chair_01', 2.25, 3.25, 0, rot=math.radians(110), scale=0.85, collection='VEG')
    mb.curtain('Cortina_quarto', 1.8, 3.72, 1.8, H - 0.08, M, mat_key='blackout', folds=12)

    # ---------------- Banheiros ----------------
    mb.shower('Box_suite', -1.54, 0.14, 2.85, 3.8, M)
    mb.toilet('Vaso_suite', -1.25, 2.35, M, rot=math.pi / 2)
    mb.vanity('Lavat_suite', -0.15, 2.2, 0.9, M, rot=-math.pi / 2)
    mb.shower('Box_b2', 3.46, 5.2, 2.75, 3.8, M)
    mb.toilet('Vaso_b2', 3.75, 1.9, M, rot=math.pi / 2)
    mb.vanity('Lavat_b2', 4.92, 1.3, 1.0, M, rot=-math.pi / 2)

    # ---------------- Varanda ----------------
    box('Guarda_corpo', 6.8, 0.02, 1.1, -1.8, -5.62, 0, M['vidro'], 0, 'VIDRO')
    box('Guarda_corpo_e', 0.02, 1.8, 1.1, -5.22, -4.72, 0, M['vidro'], 0, 'VIDRO')
    box('Guarda_corpo_d', 0.02, 1.8, 1.1, 1.62, -4.72, 0, M['vidro'], 0, 'VIDRO')
    box('Corrimao', 6.84, 0.05, 0.04, -1.8, -5.62, 1.1, M['aluminio'], 0.004)
    box('Churrasqueira', 1.7, 0.6, 0.9, 0.7, -4.12, 0, M['churrasqueira'], 0.006)
    box('Churrasqueira_tampo', 1.75, 0.65, 0.03, 0.7, -4.12, 0.9, M['bancada'], 0.003)
    box('Churrasqueira_grelha', 0.62, 0.42, 0.02, 1.05, -4.12, 0.93, M['inox'], 0.002)
    box('Churrasqueira_coifa', 0.7, 0.5, 0.5, 1.05, -4.05, 1.95, M['inox'], 0.008)
    mb.dining_table('Mesa_varanda', -2.7, -4.72, 1.2, 0.8, M)
    for dx in (-0.3, 0.3):
        place('dining_chair_02', -2.7 + dx, -5.27, 0, rot=math.pi, scale=0.95, collection='VEG')
        place('dining_chair_02', -2.7 + dx, -4.17, 0, rot=0, scale=0.95, collection='VEG')
    place('pachira_aquatica_01', -4.75, -5.15, 0, rot=1.0, scale=0.85, collection='VEG', var='c')
    place('calathea_orbifolia_01', 1.15, -5.25, 0, rot=0.6, scale=1.3, collection='VEG', var='a')

    # ---------------- Forro (só nas vistas internas) ----------------
    forro = bpy.data.collections.new('FORRO')
    bpy.context.scene.collection.children.link(forro)
    box('Forro', 10.8, 9.6, 0.12, 0, -0.9, H, M['teto'], 0, forro)
    for x in (-4.0, -2.5, -1.0, 0.7, 2.3, 3.9):
        for y in (-3.0, -1.2):
            cyl(f'Spot_{x}_{y}', 0.045, 0.008, x, y, H - 0.008, M['luz'], 12, collection=forro)
            sp = lib.spot(f'Luz_{x}_{y}', x, y, H - 0.03, energy=18, color=(1.0, 0.85, 0.68))
            lib.col('LUZ').objects.unlink(sp)
            forro.objects.link(sp)
    return forro


def city():
    """Entorno urbano visto pelas janelas (só na vista interna): o apartamento
    fica a ~30 m do chão, com prédios vizinhos a 60-400 m."""
    ent = bpy.data.collections.new('ENTORNO')
    bpy.context.scene.collection.children.link(ent)
    lib.plane('Chao_cidade', 2000, 2000, 0, 0, -30, lib.mat_basic('Chão urbano', (0.16, 0.17, 0.13), 0.9), ent)
    pal = [((0.75, 0.72, 0.66), (0.05, 0.06, 0.07)), ((0.55, 0.56, 0.58), (0.04, 0.05, 0.06)),
           ((0.82, 0.8, 0.76), (0.07, 0.08, 0.09)), ((0.62, 0.52, 0.44), (0.05, 0.05, 0.06))]
    r = lib.rng(4)
    n = 0
    while n < 140:
        ang = r.uniform(0, math.tau)
        d = r.uniform(70, 420)
        x, y = math.cos(ang) * d, math.sin(ang) * d
        if y > 40:
            continue  # o lado de trás não aparece
        w, dd = r.uniform(14, 30), r.uniform(14, 26)
        h = r.uniform(12, 75)
        wall_c, glass_c = pal[n % len(pal)]
        mat = lib.mat_facade(f'Fachada_{n % len(pal)}', wall_c, glass_c, bay=(3.2, 3.0), win=(0.55, 0.5))
        b = box(f'Predio_{n}', w, dd, h, x, y, -30, mat, 0, ent, rot_z=r.uniform(-0.2, 0.2) + (0 if n % 2 else math.pi / 2))
        n += 1
    for i in range(60):
        ang = r.uniform(math.pi * 1.05, math.pi * 1.95)
        d = r.uniform(45, 160)
        place('island_tree_01', math.cos(ang) * d, math.sin(ang) * d, -30, rot=r.uniform(0, 6.28), scale=r.uniform(1.6, 2.4), lod=1, collection=ent)
    sun = bpy.data.lights.new('Sol_tarde', 'SUN')
    sun.energy = 3.2
    sun.angle = math.radians(0.6)
    sun.color = (1.0, 0.9, 0.78)
    so = bpy.data.objects.new('Sol_tarde', sun)
    so.rotation_euler = (math.radians(66), 0, math.radians(20))
    ent.objects.link(so)
    return ent


def stage(M):
    """Piso de apoio que só recebe sombra (fundo neutro nas maquetes)."""
    pl = lib.plane('Apoio', 80, 80, 0, -1, -0.26, None, 'ARQ')
    pl.is_shadow_catcher = True
    return pl


def cameras():
    c = {
        'maquete': lib.camera('cam_maquete', (-9.5, -13.5, 12.5), (0.0, -0.6, -0.2), fov_v=36),
        'sala': lib.camera('cam_sala', (4.3, -0.15, 1.55), (-3.0, -3.6, 1.05), fov_v=62, level=True),
        'quartos': lib.camera('cam_quartos', (9.5, 10.0, 10.0), (-0.2, 0.9, -0.2), fov_v=36),
    }
    cam = bpy.data.cameras.new('cam_planta')
    cam.type = 'ORTHO'
    cam.ortho_scale = 17.5
    ob = bpy.data.objects.new('cam_planta', cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (0, -0.85, 30)
    c['planta'] = ob
    return c


def label_positions(cam, W, Hpx):
    """Pixel de cada rótulo na planta (câmera ortográfica de topo)."""
    s = cam.data.ortho_scale
    cx, cy = cam.location.x, cam.location.y
    k = W / s
    return [dict(r, px=W / 2 + (r['x'] - cx) * k, py=Hpx / 2 - (r['y'] - cy) * k) for r in ROOMS]


if __name__ == '__main__':
    o = args()
    lib.reset_scene()
    W, Hpx = (800, 500) if o['preview'] else (1600, 1000)
    lib.setup_render(samples=48 if o['preview'] else 512, width=W, height=Hpx)
    lib.world(os.environ.get('ARQ_HDRI', 'kloofendal_48d_partly_cloudy_puresky'), 1.0, sun_azimuth_deg=int(os.environ.get('ARQ_SUN', '235')))
    M = materials()
    M['quadro'] = lib.mat_tex('Quadro abstrato', 'velour_velvet', 0.9, tint=(0.75, 0.45, 0.3), variation=0.3, sat=0.5)
    forro = build(M)
    apoio = stage(M)
    entorno = city()
    cams = cameras()
    if o['save']:
        bpy.ops.wm.save_as_mainfile(filepath=o['save'])
    out = os.path.abspath(o['out'] or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
    sc = bpy.context.scene
    views = o['views'].split(',') if o['views'] else list(cams)
    for v in (v for v in views if v in cams):
        interior = v == 'sala'
        for ob in forro.objects:
            ob.hide_render = not interior
        sc.render.film_transparent = not interior
        apoio.hide_render = interior or v == 'planta'
        for ob in entorno.all_objects:
            ob.hide_render = not interior
        lib.render(cams[v], os.path.join(out, f'apartamento-{v}.png'), exposure=2.4 if interior else 0.4)
        if v == 'planta':
            with open(os.path.join(out, 'apartamento-planta.json'), 'w', encoding='utf-8') as f:
                json.dump(label_positions(cams[v], W, Hpx), f, ensure_ascii=False)
