"""
Pós-produção dos renders: aplica o fundo neutro nas maquetes (PNG com
transparência), escreve os rótulos da planta humanizada (PT e EN) e grava
WebP em public/images/arquitetura-3d/.

Uso: python post.py [pasta_dos_renders]   (padrão: out/final)
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out', 'final'))
DST = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'images', 'arquitetura-3d'))
BG = (236, 234, 230)
FONTS = 'C:/Windows/Fonts'

NAMES = [
    'casa-quintal', 'casa-fachada', 'casa-interior', 'casa-deck',
    'apartamento-planta', 'apartamento-maquete', 'apartamento-sala', 'apartamento-quartos',
    'predio-torre', 'predio-andar', 'predio-lazer', 'predio-rua',
    'galpao-geral', 'galpao-docas', 'galpao-escritorio', 'galpao-implantacao',
]


def font(name, size):
    for f in (name, 'arialbd.ttf' if 'b' in name else 'arial.ttf'):
        p = os.path.join(FONTS, f)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def flatten(im):
    if im.mode != 'RGBA':
        return im.convert('RGB')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def labels(im, rooms, locale, scale):
    """Rótulo de cada ambiente: nome e área numa etiqueta clara."""
    im = im.copy()
    d = ImageDraw.Draw(im, 'RGBA')
    f_name = font('seguisb.ttf', int(21 * scale))
    f_area = font('segoeui.ttf', int(17 * scale))
    for r in rooms:
        name = r[locale]
        area = f"{r['area']:.1f}".replace('.', ',' if locale == 'pt' else '.') + ' m²'
        cx, cy = r['px'] * scale, r['py'] * scale
        wn = d.textlength(name, font=f_name)
        wa = d.textlength(area, font=f_area)
        w = max(wn, wa) + 22 * scale
        h = 52 * scale
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        d.rounded_rectangle(box, radius=8 * scale, fill=(255, 255, 255, 222))
        d.text((cx, cy - 11 * scale), name, font=f_name, fill=(29, 30, 34, 255), anchor='mm')
        d.text((cx, cy + 13 * scale), area, font=f_area, fill=(90, 92, 98, 255), anchor='mm')
    return im


def save(im, name):
    os.makedirs(DST, exist_ok=True)
    path = os.path.join(DST, f'{name}.webp')
    im.save(path, 'WEBP', quality=84, method=6)
    print(f'{name}.webp', im.size, os.path.getsize(path) // 1024, 'KB')


def main():
    for name in NAMES:
        src = os.path.join(SRC, f'{name}.png')
        if not os.path.exists(src):
            print('falta', name)
            continue
        im = flatten(Image.open(src))
        if name == 'apartamento-planta':
            meta = os.path.join(SRC, 'apartamento-planta.json')
            rooms = json.load(open(meta, encoding='utf-8'))
            scale = im.size[0] / 1600
            save(labels(im, rooms, 'pt', scale), name)
            save(labels(im, rooms, 'en', scale), name + '-en')
        else:
            save(im, name)


if __name__ == '__main__':
    main()
