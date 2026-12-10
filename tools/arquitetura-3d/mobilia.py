"""
Mobiliário e acabamentos modelados (o que o acervo do Poly Haven não tem):
camas com roupa de cama, armários, louças, bancadas de cozinha, portas,
cortinas e paredes com vãos. Tudo em metros, Z para cima.
"""
import math

import bpy

import lib
from lib import box, cyl


def soft(ob, levels=2, noise=0.0, seed=0):
    """Arredonda (subdivisão) e, se pedido, amassa de leve (tecidos)."""
    sub = ob.modifiers.new('Suave', 'SUBSURF')
    sub.levels = levels
    sub.render_levels = levels
    if noise:
        tex = bpy.data.textures.new(f'{ob.name}_amassado', 'CLOUDS')
        tex.noise_scale = 0.18
        tex.noise_depth = 2
        d = ob.modifiers.new('Amassado', 'DISPLACE')
        d.texture = tex
        d.strength = noise
        d.mid_level = 0.5
        d.texture_coords = 'GLOBAL'
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def cushion(name, sx, sy, sz, x, y, z, mat, round_=0.04, noise=0.004, rot_z=0.0, collection='ARQ'):
    ob = box(name, sx, sy, sz, x, y, z, mat, min(round_, min(sx, sy, sz) * 0.38), collection, rot_z)
    bv = ob.modifiers.get('Chanfro')
    if bv:
        bv.segments = 3
        bv.limit_method = 'NONE'
    return soft(ob, 1, noise)


# ---------------------------------------------------------------------------
# Estar
# ---------------------------------------------------------------------------


def sofa(prefix, x, y, w, M, rot=0.0, mat='sofa', seats=3, depth=0.95):
    """Sofá de linhas retas com almofadas soltas; frente em -Y local."""
    f = M[mat]
    arm = 0.2
    parts = [cushion(f'{prefix}_base', w, depth, 0.2, 0, 0, 0.07, f, 0.03, 0.0),
             cushion(f'{prefix}_encosto', w, 0.2, 0.52, 0, depth / 2 - 0.1, 0.25, f, 0.05, 0.0)]
    for i, dx in enumerate((-w / 2 + arm / 2, w / 2 - arm / 2)):
        parts.append(cushion(f'{prefix}_braco_{i}', arm, depth, 0.36, dx, 0, 0.25, f, 0.06, 0.0))
    for dx in (-w / 2 + 0.08, w / 2 - 0.08):
        for dy in (-depth / 2 + 0.08, depth / 2 - 0.08):
            parts.append(cyl(f'{prefix}_pe_{dx}_{dy}', 0.018, 0.07, dx, dy, 0, M['preto'], 10))
    sw = (w - 2 * arm) / seats
    for i in range(seats):
        cx = -w / 2 + arm + sw * (i + 0.5)
        parts.append(cushion(f'{prefix}_assento_{i}', sw - 0.01, depth - 0.24, 0.17, cx, -0.1, 0.27, f, 0.05, 0.004))
        bk = cushion(f'{prefix}_almofada_{i}', sw - 0.03, 0.2, 0.46, cx, depth / 2 - 0.27, 0.42, f, 0.07, 0.006)
        bk.rotation_euler = (math.radians(-10), 0, 0)
        parts.append(bk)
    _group(prefix, parts, x, y, 0, rot)


def lounger(prefix, x, y, z, M, base, pad, head=1, soft_pad=True):
    """Espreguiçadeira de madeira com almofada. O encosto fica na ponta
    `head` (+1 = +Y, -1 = -Y), articulado no fim do assento e subindo para
    a cabeceira: quem deita olha para o lado oposto (ex.: a piscina)."""
    h = 1 if head >= 0 else -1

    def pad_part(name, sy, yy, zz):
        if soft_pad:
            return cushion(name, 0.66, sy, 0.07, x, yy, zz, M[pad], 0.025, 0.0)
        return box(name, 0.66, sy, 0.07, x, yy, zz, M[pad], 0.025)

    box(f'{prefix}_base', 0.72, 1.95, 0.28, x, y, z, M[base], 0.01)
    top = z + 0.28
    pad_part(f'{prefix}_almof', 1.3, y - h * 0.35, top)
    # a caixa gira em torno do centro da base: posiciona o centro para a
    # ponta de baixo encostar na articulação
    a = math.radians(38)
    hinge_y, hinge_z = y + h * 0.3, top + 0.05
    enc = pad_part(f'{prefix}_encosto', 0.7, hinge_y + h * 0.35 * math.cos(a), hinge_z + 0.35 * math.sin(a))
    enc.rotation_euler = (h * a, 0, 0)
    return enc


def rug(name, x, y, w, l, M, rot=0.0, mat='tapete'):
    ob = box(name, w, l, 0.012, x, y, 0.0, M[mat], 0.004, rot_z=rot)
    return ob


def coffee_table(prefix, x, y, M, r=0.45, rot=0.0):
    parts = [cyl(f'{prefix}_tampo', r, 0.03, 0, 0, 0.36, M['marmore'], 48),
             cyl(f'{prefix}_base', r * 0.55, 0.36, 0, 0, 0, M['madeira_escura'], 48)]
    parts.append(box(f'{prefix}_livro_a', 0.28, 0.2, 0.04, 0.12, -0.05, 0.39, M['tecido_cor'], 0.003))
    parts.append(box(f'{prefix}_livro_b', 0.24, 0.17, 0.03, 0.12, -0.05, 0.43, M['laca'], 0.003))
    parts.append(cyl(f'{prefix}_vaso', 0.06, 0.16, -0.18, 0.1, 0.39, M['ceramica'], 24, r_top=0.04))
    _group(prefix, parts, x, y, 0, rot)


def dining_table(prefix, x, y, w, l, M, rot=0.0):
    parts = [box(f'{prefix}_tampo', w, l, 0.035, 0, 0, 0.74, M['madeira'], 0.006)]
    for dx in (-w / 2 + 0.08, w / 2 - 0.08):
        for dy in (-l / 2 + 0.08, l / 2 - 0.08):
            parts.append(box(f'{prefix}_pe_{dx}_{dy}', 0.045, 0.045, 0.74, dx, dy, 0, M['preto'], 0.003))
    parts.append(cyl(f'{prefix}_fruteira', 0.16, 0.06, 0, 0, 0.775, M['ceramica'], 32, r_top=0.2))
    _group(prefix, parts, x, y, 0, rot)


def tv_wall(prefix, x, y, w, M, rot=0.0):
    """Painel ripado com TV e rack suspenso; parede em +Y local."""
    parts = []
    n = int(w / 0.09)
    for i in range(n):
        parts.append(box(f'{prefix}_ripa_{i}', 0.06, 0.025, 2.5, -w / 2 + 0.045 + i * 0.09, 0.0, 0.1, M['madeira'], 0.003))
    parts.append(box(f'{prefix}_tv', 1.45, 0.035, 0.83, 0, -0.04, 1.05, M['tela'], 0.004))
    parts.append(box(f'{prefix}_rack', w * 0.85, 0.42, 0.32, 0, -0.22, 0.32, M['laca'], 0.006))
    parts.append(box(f'{prefix}_som', 0.7, 0.07, 0.07, 0, -0.08, 0.92, M['preto'], 0.01))
    _group(prefix, parts, x, y, 0, rot)


# ---------------------------------------------------------------------------
# Quarto
# ---------------------------------------------------------------------------


def bed(prefix, x, y, w, l, M, rot=0.0, z=0.0, headboard=True, duvet='lencol', throw='manta'):
    """Cama com a cabeceira em +Y local (gira com rot). w = largura, l = comprimento."""
    parts = []
    parts.append(box(f'{prefix}_base', w + 0.04, l + 0.02, 0.3, 0, 0, 0.08, M['madeira_escura'], 0.01))
    parts.append(box(f'{prefix}_pes', w - 0.1, l - 0.1, 0.08, 0, 0, 0, M['preto'], 0.003))
    parts.append(cushion(f'{prefix}_colchao', w, l, 0.24, 0, 0, 0.38, M['lencol'], 0.05, 0.0))
    # edredom dobrado no pé, lençol aparente na cabeceira
    parts.append(cushion(f'{prefix}_edredom', w + 0.08, l * 0.72, 0.09, 0, -l * 0.14, 0.56, M[duvet], 0.05, 0.008))
    parts.append(cushion(f'{prefix}_peseira', w + 0.1, 0.5, 0.06, 0, -l / 2 + 0.38, 0.64, M[throw], 0.03, 0.006))
    n = 2 if w > 1.1 else 1
    for i in range(n):
        px = 0 if n == 1 else (-w / 4 if i == 0 else w / 4)
        pw = w / n - 0.12
        parts.append(cushion(f'{prefix}_trav_{i}', pw, 0.36, 0.16, px, l / 2 - 0.3, 0.6, M['lencol'], 0.06, 0.006))
        parts.append(cushion(f'{prefix}_almof_{i}', pw * 0.8, 0.14, 0.34, px, l / 2 - 0.2, 0.66, M[throw], 0.05, 0.004))
    if headboard:
        parts.append(cushion(f'{prefix}_cabeceira', w + 0.5, 0.1, 1.15, 0, l / 2 + 0.06, 0.08, M['veludo'], 0.03, 0.0))
    _group(prefix, parts, x, y, z, rot)


def nightstand(prefix, x, y, M, rot=0.0, lamp=True):
    parts = [box(f'{prefix}_corpo', 0.48, 0.4, 0.46, 0, 0, 0.1, M['madeira'], 0.006),
             box(f'{prefix}_gaveta', 0.44, 0.01, 0.16, 0, -0.2, 0.37, M['madeira_escura'], 0.002)]
    for dx in (-0.2, 0.2):
        for dy in (-0.16, 0.16):
            parts.append(cyl(f'{prefix}_pe_{dx}_{dy}', 0.012, 0.1, dx, dy, 0, M['preto'], 8))
    if lamp:
        parts.append(cyl(f'{prefix}_abajur_base', 0.06, 0.26, 0.08, 0.04, 0.56, M['ceramica'], 24))
        parts.append(cyl(f'{prefix}_abajur', 0.13, 0.2, 0.08, 0.04, 0.82, M['cupula'], 32, r_top=0.11))
        li = bpy.data.lights.new(f'{prefix}_luz', 'POINT')
        li.energy = 6
        li.color = (1.0, 0.8, 0.55)
        li.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(f'{prefix}_luz', li)
        lo.location = (0.08, 0.04, 0.9)
        lib._link(lo, 'LUZ')
        parts.append(lo)
    _group(prefix, parts, x, y, 0, rot)


def wardrobe(prefix, x, y, w, M, d=0.6, h=2.4, rot=0.0, doors=None):
    """Roupeiro com portas de laca, frisos e puxadores; frente em -Y local."""
    parts = [box(f'{prefix}_corpo', w, d, h, 0, 0, 0, M['laca'], 0.004)]
    n = doors or max(2, round(w / 0.55))
    dw = w / n
    for i in range(n):
        cx = -w / 2 + dw * (i + 0.5)
        parts.append(box(f'{prefix}_porta_{i}', dw - 0.006, 0.02, h - 0.12, cx, -d / 2 - 0.008, 0.08, M['laca'], 0.003))
        hx = cx + (dw / 2 - 0.06) * (1 if i % 2 == 0 else -1)
        parts.append(box(f'{prefix}_puxador_{i}', 0.015, 0.02, 0.5, hx, -d / 2 - 0.028, 0.95, M['latao'], 0.003))
    _group(prefix, parts, x, y, 0, rot)


def desk(prefix, x, y, w, M, rot=0.0):
    parts = [box(f'{prefix}_tampo', w, 0.55, 0.03, 0, 0, 0.74, M['madeira'], 0.004)]
    for dx in (-w / 2 + 0.03, w / 2 - 0.03):
        parts.append(box(f'{prefix}_lat_{dx}', 0.025, 0.53, 0.74, dx, 0, 0, M['preto'], 0.002))
    parts.append(box(f'{prefix}_tela', 0.55, 0.02, 0.34, 0, 0.12, 0.95, M['tela'], 0.003))
    parts.append(box(f'{prefix}_tela_pe', 0.08, 0.12, 0.2, 0, 0.16, 0.77, M['aco'], 0.003))
    parts.append(box(f'{prefix}_livros', 0.28, 0.2, 0.06, -w / 2 + 0.3, 0.05, 0.77, M['tecido_cor'], 0.003))
    _group(prefix, parts, x, y, 0, rot)


# ---------------------------------------------------------------------------
# Banheiro
# ---------------------------------------------------------------------------


def toilet(prefix, x, y, M, rot=0.0):
    """Bacia com caixa acoplada; encosto em +Y local."""
    parts = [
        soft(box(f'{prefix}_pe', 0.3, 0.42, 0.36, 0, -0.05, 0, M['ceramica'], 0.06), 1),
        soft(box(f'{prefix}_bacia', 0.38, 0.56, 0.06, 0, -0.08, 0.36, M['ceramica'], 0.025), 1),
        soft(box(f'{prefix}_tampa', 0.37, 0.5, 0.025, 0, -0.1, 0.42, M['ceramica'], 0.012), 1),
        soft(box(f'{prefix}_caixa', 0.38, 0.18, 0.36, 0, 0.2, 0.36, M['ceramica'], 0.03), 1),
        cyl(f'{prefix}_botao', 0.025, 0.01, 0, 0.2, 0.72, M['cromado'], 16),
    ]
    _group(prefix, parts, x, y, 0, rot)


def vanity(prefix, x, y, w, M, rot=0.0):
    """Gabinete suspenso, tampo com cuba, torneira e espelho; parede em +Y local."""
    parts = [
        box(f'{prefix}_gabinete', w, 0.46, 0.45, 0, 0, 0.35, M['madeira'], 0.004),
        box(f'{prefix}_tampo', w + 0.02, 0.5, 0.03, 0, 0, 0.8, M['marmore'], 0.003),
        soft(box(f'{prefix}_cuba', 0.42, 0.34, 0.13, 0, -0.02, 0.83, M['ceramica'], 0.05), 1),
        box(f'{prefix}_agua_cuba', 0.34, 0.26, 0.01, 0, -0.02, 0.955, M['ceramica_funda'], 0.0),
        cyl(f'{prefix}_torneira', 0.015, 0.28, 0, 0.17, 0.83, M['cromado'], 12),
        box(f'{prefix}_bica', 0.025, 0.14, 0.025, 0, 0.11, 1.09, M['cromado'], 0.006),
        box(f'{prefix}_espelho', w * 0.9, 0.02, 0.85, 0, 0.23, 1.15, M['espelho'], 0.004),
        box(f'{prefix}_led', w * 0.9, 0.01, 0.02, 0, 0.215, 2.02, M['luz_fria'], 0.0),
    ]
    _group(prefix, parts, x, y, 0, rot)


def shower(prefix, x0, x1, y0, y1, M, open_side='-y', z=0.0):
    """Box de vidro com piso e barra de chuveiro, na área retangular dada."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box(f'{prefix}_piso', x1 - x0, y1 - y0, 0.015, cx, cy, z, M['piso_banho'], 0)
    box(f'{prefix}_ralo', min(x1 - x0 - 0.2, 0.7), 0.06, 0.004, cx, cy, z + 0.015, M['cromado'], 0)
    if open_side == '-y':
        box(f'{prefix}_vidro', (x1 - x0) * 0.55, 0.01, 1.95, x0 + (x1 - x0) * 0.275, y0, z, M['vidro'], 0, 'VIDRO')
    cyl(f'{prefix}_barra', 0.012, 1.0, cx, y1 - 0.05, 1.1, M['cromado'], 12)
    cyl(f'{prefix}_ducha', 0.1, 0.012, cx, y1 - 0.25, 2.15, M['cromado'], 24)
    box(f'{prefix}_braco', 0.02, 0.22, 0.02, cx, y1 - 0.13, 2.16, M['cromado'], 0.004)
    box(f'{prefix}_nicho', 0.5, 0.06, 0.3, cx, y1 - 0.02, 1.2, M['marmore'], 0.003)


# ---------------------------------------------------------------------------
# Cozinha
# ---------------------------------------------------------------------------


def kitchen_run(prefix, x, y, length, M, rot=0.0, sink_at=None, cook_at=None, uppers=True):
    """Bancada com armários inferiores, tampo, cuba, cooktop e aéreos;
    parede em +Y local, comprimento ao longo de X local."""
    parts = [box(f'{prefix}_rodape', length, 0.52, 0.1, 0, 0.02, 0, M['preto'], 0.002)]
    n = max(1, round(length / 0.6))
    dw = length / n
    for i in range(n):
        cx = -length / 2 + dw * (i + 0.5)
        parts.append(box(f'{prefix}_frente_{i}', dw - 0.004, 0.58, 0.76, cx, 0, 0.1, M['laca_cozinha'], 0.003))
        parts.append(box(f'{prefix}_puxador_{i}', dw - 0.08, 0.02, 0.012, cx, -0.3, 0.82, M['preto'], 0.002))
    parts.append(box(f'{prefix}_tampo', length + 0.01, 0.63, 0.03, 0, 0, 0.88, M['bancada'], 0.003))
    parts.append(box(f'{prefix}_backsplash', length, 0.015, 0.6, 0, 0.31, 0.91, M['revest_cozinha'], 0.0))
    if sink_at is not None:
        parts.append(box(f'{prefix}_cuba', 0.55, 0.4, 0.005, sink_at, -0.02, 0.912, M['inox'], 0.0))
        parts.append(box(f'{prefix}_cuba_fundo', 0.5, 0.35, 0.004, sink_at, -0.02, 0.905, M['ceramica_funda'], 0.0))
        parts.append(cyl(f'{prefix}_torneira', 0.018, 0.36, sink_at, 0.22, 0.91, M['inox'], 12))
        parts.append(box(f'{prefix}_bica', 0.03, 0.22, 0.03, sink_at, 0.12, 1.24, M['inox'], 0.008))
    if cook_at is not None:
        parts.append(box(f'{prefix}_cooktop', 0.6, 0.5, 0.008, cook_at, -0.02, 0.91, M['vidro_preto'], 0.003))
        for dx in (-0.15, 0.15):
            for dy in (-0.12, 0.1):
                parts.append(cyl(f'{prefix}_boca_{dx}_{dy}', 0.08, 0.002, cook_at + dx, -0.02 + dy, 0.918, M['grafite'], 32))
        parts.append(box(f'{prefix}_coifa', 0.6, 0.4, 0.08, cook_at, 0.08, 1.58, M['inox'], 0.006))
    if uppers:
        for i in range(n):
            cx = -length / 2 + dw * (i + 0.5)
            if cook_at is not None and abs(cx - cook_at) < 0.35:
                continue
            parts.append(box(f'{prefix}_aereo_{i}', dw - 0.004, 0.35, 0.7, cx, 0.14, 1.62, M['laca_cozinha'], 0.003))
    _group(prefix, parts, x, y, 0, rot)


def fridge(prefix, x, y, M, rot=0.0, w=0.75):
    parts = [box(f'{prefix}_corpo', w, 0.68, 1.85, 0, 0, 0.02, M['inox'], 0.01),
             box(f'{prefix}_friso', w, 0.005, 0.004, 0, -0.343, 1.25, M['preto'], 0.0),
             box(f'{prefix}_friso2', 0.004, 0.005, 1.23, 0, -0.343, 0.02, M['preto'], 0.0)]
    for dx in (-0.05, 0.05):
        parts.append(box(f'{prefix}_puxador_{dx}', 0.02, 0.04, 0.5, dx, -0.36, 0.95, M['aco'], 0.004))
    _group(prefix, parts, x, y, 0, rot)


# ---------------------------------------------------------------------------
# Paredes com vãos, portas, cortinas
# ---------------------------------------------------------------------------


def wall(name, a, b, at, t, H, M, axis='x', openings=(), cap=True, mat_key='parede', mat_key2=None):
    """Parede de `a` a `b` ao longo do eixo `axis` ('x' ou 'y'), na linha `at`.
    openings: [(a, b, tipo)] com tipo 'porta', 'janela', 'janela_alta' ou 'vidro'.
    mat_key2 pinta a face do outro lado (banheiros com revestimento)."""
    def seg(nm, s0, s1, z0, z1, mat=None):
        L = s1 - s0
        c = (s0 + s1) / 2
        if L <= 0.001 or z1 - z0 <= 0.001:
            return
        m = mat or M[mat_key]
        if axis == 'x':
            box(nm, L, t, z1 - z0, c, at, z0, m, 0.003)
        else:
            box(nm, t, L, z1 - z0, at, c, z0, m, 0.003)

    cur = a
    for i, (o0, o1, kind) in enumerate(sorted(openings)):
        seg(f'{name}_{i}', cur, o0, 0, H)
        w = o1 - o0
        c = (o0 + o1) / 2
        rot = 0.0 if axis == 'x' else math.pi / 2
        wx, wy = (c, at) if axis == 'x' else (at, c)
        if kind == 'porta':
            seg(f'{name}_{i}_verga', o0, o1, 2.12, H)
            # batente
            if axis == 'x':
                box(f'{name}_{i}_bat_a', 0.04, t + 0.02, 2.12, o0 + 0.02, at, 0, M['laca'], 0.002)
                box(f'{name}_{i}_bat_b', 0.04, t + 0.02, 2.12, o1 - 0.02, at, 0, M['laca'], 0.002)
                box(f'{name}_{i}_bat_c', w, t + 0.02, 0.04, c, at, 2.08, M['laca'], 0.002)
            else:
                box(f'{name}_{i}_bat_a', t + 0.02, 0.04, 2.12, at, o0 + 0.02, 0, M['laca'], 0.002)
                box(f'{name}_{i}_bat_b', t + 0.02, 0.04, 2.12, at, o1 - 0.02, 0, M['laca'], 0.002)
                box(f'{name}_{i}_bat_c', t + 0.02, w, 0.04, at, c, 2.08, M['laca'], 0.002)
        elif kind in ('janela', 'janela_alta'):
            sill = 1.0 if kind == 'janela' else 1.6
            head = 2.2
            seg(f'{name}_{i}_peitoril', o0, o1, 0, sill)
            seg(f'{name}_{i}_verga', o0, o1, head, H)
            lib.window(f'{name}_{i}_esq', w, head - sill, wx, wy, sill, rot_z=rot, panes=2, frame=0.045, depth=0.08,
                       mat_frame=M['aluminio'], mat_glass=M['vidro'])
            if axis == 'x':
                box(f'{name}_{i}_soleira', w, t + 0.06, 0.02, c, at, sill - 0.02, M['marmore'], 0.002)
            else:
                box(f'{name}_{i}_soleira', t + 0.06, w, 0.02, at, c, sill - 0.02, M['marmore'], 0.002)
        elif kind == 'vidro':
            seg(f'{name}_{i}_verga', o0, o1, H - 0.25, H)
            lib.window(f'{name}_{i}_esq', w, H - 0.25, wx, wy, 0, rot_z=rot, panes=max(2, round(w / 1.5)), frame=0.05,
                       depth=0.1, mat_frame=M['aluminio'], mat_glass=M['vidro'])
        cur = o1
    seg(f'{name}_fim', cur, b, 0, H)
    if cap:
        if axis == 'x':
            box(f'{name}_corte', b - a, t + 0.004, 0.012, (a + b) / 2, at, H, M['corte'], 0)
        else:
            box(f'{name}_corte', t + 0.004, b - a, 0.012, at, (a + b) / 2, H, M['corte'], 0)


def door_leaf(name, hinge_x, hinge_y, w, M, angle_deg=90, side=1, axis='x'):
    """Folha de porta aberta, com a dobradiça em (hinge_x, hinge_y).
    axis = eixo da parede; side = +1/-1 escolhe para que lado abre."""
    from mathutils import Matrix
    lw = w - 0.03
    ob = box(name, lw, 0.035, 2.06, 0, 0, 0.01, M['porta'], 0.003)
    ob.data.transform(Matrix.Translation((lw / 2, 0, 0)))
    for k, dy in enumerate((0.045, -0.045)):
        knob = cyl(f'{name}_mac_{k}', 0.022, 0.05, 0, 0, 0, M['latao'], 16)
        knob.rotation_euler = (math.pi / 2, 0, 0)
        knob.parent = ob
        knob.location = (lw - 0.08, dy + (0.025 if dy > 0 else -0.025), 1.0)
    base = 0.0 if axis == 'x' else math.pi / 2
    ob.location = (hinge_x, hinge_y, 0)
    ob.rotation_euler = (0, 0, base + math.radians(angle_deg) * side)
    return ob


def curtain(name, x, y, w, h, M, rot=0.0, folds=None, z=0.0, mat_key='cortina'):
    """Cortina pregueada: sequência de dobras arredondadas."""
    n = folds or max(4, int(w / 0.12))
    parts = []
    fw = w / n
    for i in range(n):
        cx = -w / 2 + fw * (i + 0.5)
        dy = 0.03 if i % 2 else -0.03
        o = box(f'{name}_{i}', fw * 1.25, 0.05, h, cx, dy, 0, M[mat_key], 0.02)
        parts.append(soft(o, 1))
    parts.append(box(f'{name}_trilho', w + 0.1, 0.04, 0.03, 0, 0, h, M['aluminio'], 0.004))
    _group(name, parts, x, y, z, rot)


def _group(name, parts, x, y, z, rot):
    root = bpy.data.objects.new(name, None)
    lib._link(root, 'ARQ')
    for p in parts:
        if p.parent is None:
            p.parent = root
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, rot)
    return root


def materials():
    """Materiais de interiores (somam-se aos de cada cena)."""
    M = {}
    M['parede'] = lib.mat_paint('Pintura parede', (0.88, 0.87, 0.85), rough=0.8)
    M['parede_cor'] = lib.mat_paint('Pintura verde-sálvia', (0.34, 0.4, 0.33), rough=0.8)
    M['teto'] = lib.mat_paint('Pintura teto', (0.86, 0.86, 0.85), rough=0.9)
    M['corte'] = lib.mat_basic('Corte das paredes', (0.03, 0.03, 0.032), rough=0.9)
    M['laca'] = lib.mat_basic('Laca branca acetinada', (0.8, 0.79, 0.76), rough=0.35)
    M['laca_cozinha'] = lib.mat_basic('Laca verde-oliva', (0.18, 0.2, 0.15), rough=0.4)
    M['porta'] = lib.mat_tex('Porta carvalho', 'kitchen_wood', 1.4, tint=(1.0, 0.95, 0.88), variation=0.02)
    M['madeira'] = lib.mat_tex('Freijó', 'kitchen_wood', 1.2, tint=(0.95, 0.85, 0.72), variation=0.03)
    M['madeira_escura'] = lib.mat_tex('Nogueira escura', 'walnut_veneer', 1.2, tint=(0.75, 0.68, 0.62), variation=0.02)
    M['lencol'] = lib.mat_tex('Lençol algodão', 'rough_linen', 0.3, tint=(1.6, 1.58, 1.52), variation=0.02, normal=0.6, sat=0.0)
    M['linho_cinza'] = lib.mat_tex('Edredom linho cinza', 'rough_linen', 0.3, tint=(0.9, 0.9, 0.88), variation=0.03, normal=0.8, sat=0.0)
    M['linho_areia'] = lib.mat_tex('Edredom linho areia', 'rough_linen', 0.3, tint=(1.3, 1.12, 0.88), variation=0.03, normal=0.8, sat=0.0)
    M['manta'] = lib.mat_tex('Manta terracota', 'rough_linen', 0.25, tint=(1.1, 0.5, 0.3), variation=0.03, normal=0.9, sat=0.0)
    M['manta_verde'] = lib.mat_tex('Manta verde', 'rough_linen', 0.25, tint=(0.5, 0.62, 0.45), variation=0.03, normal=0.9, sat=0.0)
    M['veludo'] = lib.mat_tex('Veludo cabeceira', 'velour_velvet', 0.5, tint=(1.3, 1.15, 0.95), variation=0.02, sat=0.0)
    M['sofa'] = lib.mat_tex('Tecido sofá', 'rough_linen', 0.35, tint=(1.0, 0.95, 0.88), variation=0.03, normal=0.7, sat=0.0)
    M['couro'] = lib.mat_tex('Couro caramelo', 'fabric_leather_02', 0.6, tint=(0.9, 0.62, 0.4), variation=0.03)
    M['tapete'] = lib.mat_tex('Tapete lã', 'rough_linen', 0.2, tint=(1.15, 1.08, 0.95), variation=0.05, normal=1.0, sat=0.0)
    M['ceramica'] = lib.mat_basic('Louça branca', (0.85, 0.85, 0.84), rough=0.08, **{'Coat Weight': 0.5})
    M['ceramica_funda'] = lib.mat_basic('Louça fundo', (0.72, 0.72, 0.71), rough=0.1)
    M['cupula'] = lib.mat_basic('Cúpula linho', (0.86, 0.82, 0.74), rough=0.9, **{'Transmission Weight': 0.4})
    M['cromado'] = lib.mat_basic('Cromado', (0.9, 0.9, 0.9), rough=0.05, metal=1.0)
    M['latao'] = lib.mat_basic('Latão escovado', (0.8, 0.62, 0.36), rough=0.3, metal=1.0)
    M['inox'] = lib.mat_basic('Inox escovado', (0.7, 0.7, 0.69), rough=0.28, metal=1.0)
    M['aco'] = lib.mat_basic('Aço grafite', (0.08, 0.085, 0.09), rough=0.4, metal=0.85)
    M['preto'] = lib.mat_basic('Preto fosco', (0.025, 0.025, 0.027), rough=0.6)
    M['grafite'] = lib.mat_basic('Grafite', (0.06, 0.06, 0.065), rough=0.3)
    M['vidro_preto'] = lib.mat_basic('Vidro preto', (0.01, 0.01, 0.012), rough=0.05, **{'Coat Weight': 1.0})
    M['espelho'] = lib.mat_basic('Espelho', (0.95, 0.95, 0.95), rough=0.0, metal=1.0)
    M['tela'] = lib.mat_basic('Tela', (0.01, 0.01, 0.012), rough=0.08)
    M['tecido_cor'] = lib.mat_basic('Capas de livro', (0.45, 0.2, 0.12), rough=0.7)
    M['aluminio'] = lib.mat_basic('Alumínio preto', (0.035, 0.035, 0.038), rough=0.35, metal=0.9)
    M['vidro'] = lib.mat_glass()
    M['luz_fria'] = lib.mat_emit('LED espelho', (1.0, 0.92, 0.82), 6.0)
    M['luz'] = lib.mat_emit('Luz quente', (1.0, 0.82, 0.6), 12.0)
    M['cortina'] = lib.mat_basic('Cortina voil', (0.86, 0.84, 0.8), rough=0.95, **{'Transmission Weight': 0.35})
    M['blackout'] = lib.mat_tex('Cortina linho', 'rough_linen', 0.3, tint=(1.25, 1.15, 0.98), variation=0.03, sat=0.0)
    M['marmore'] = lib.mat_tex('Mármore', 'marble_01', 1.6, rough_scale=0.5, variation=0.02)
    M['bancada'] = lib.mat_tex('Quartzo', 'marble_01', 2.2, tint=(1.25, 1.24, 1.2), rough_scale=0.4, variation=0.01, sat=0.15)
    M['revest_cozinha'] = lib.mat_tex('Revestimento cozinha', 'long_white_tiles', 0.9, tint=(0.95, 0.94, 0.9), variation=0.02, rot=math.pi / 2)
    M['revest_banho'] = lib.mat_tex('Revestimento banho', 'long_white_tiles', 1.0, variation=0.02)
    M['piso_banho'] = lib.mat_tex('Piso banho', 'terrazzo_tiles', 1.2, tint=(0.95, 0.95, 0.93), rough_scale=0.7, variation=0.02)
    M['piso_madeira'] = lib.mat_tex('Piso vinílico carvalho', 'laminate_floor_02', 2.0, rough_scale=0.8, sat=0.55, tint=(0.95, 0.92, 0.88), variation=0.04)
    M['piso_porcelanato'] = lib.mat_tex('Porcelanato', 'terrazzo_tiles', 1.6, tint=(1.0, 0.99, 0.97), rough_scale=0.6, variation=0.02)
    return M
