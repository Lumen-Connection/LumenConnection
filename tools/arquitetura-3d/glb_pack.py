"""
Compacta um GLB sem exigir decodificador no navegador (a CSP do site não
permite wasm): posições em int16 e normais em int8 (KHR_mesh_quantization,
lido nativamente pelo three.js) e buffer reescrito sem sobras.

Cada malha ganha um nó filho com a escala/translação que desfaz a
quantização, então a cena final fica idêntica.

Uso: python glb_pack.py entrada.glb [saida.glb]
"""
import json
import struct
import sys

import numpy as np

COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF'
    off = 12
    js, binc = None, b''
    while off < len(b):
        ln, kind = struct.unpack('<II', b[off:off + 8])
        chunk = b[off + 8:off + 8 + ln]
        if kind == 0x4E4F534A:
            js = json.loads(chunk)
        elif kind == 0x004E4942:
            binc = chunk
        off += 8 + ln
    return js, binc


def accessor_array(j, binc, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    n = NCOMP[a['type']]
    dt = np.dtype(COMP[a['componentType']])
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride', dt.itemsize * n)
    if stride == dt.itemsize * n:
        return np.frombuffer(binc, dtype=dt, count=a['count'] * n, offset=start).reshape(a['count'], n).copy()
    rows = np.frombuffer(binc, dtype=np.uint8, count=stride * a['count'], offset=start).reshape(a['count'], stride)
    return rows[:, :dt.itemsize * n].copy().view(dt).reshape(a['count'], n)


class Builder:
    def __init__(self):
        self.parts = []
        self.size = 0
        self.views = []

    def add(self, data, target=None, stride=None):
        pad = (-self.size) % 4
        if pad:
            self.parts.append(b'\0' * pad)
            self.size += pad
        v = {'buffer': 0, 'byteOffset': self.size, 'byteLength': len(data)}
        if target:
            v['target'] = target
        if stride:
            v['byteStride'] = stride
        self.parts.append(data)
        self.size += len(data)
        self.views.append(v)
        return len(self.views) - 1

    def blob(self):
        b = b''.join(self.parts)
        return b + b'\0' * ((-len(b)) % 4)


def pack(src, dst):
    j, binc = read(src)
    B = Builder()
    new_acc = []
    acc_map = {}

    def keep(i):
        """Copia um accessor como está (índices, UV, imagens…)."""
        if i in acc_map:
            return acc_map[i]
        a = dict(j['accessors'][i])
        arr = accessor_array(j, binc, i)
        if a['componentType'] == 5125 and arr.max(initial=0) < 65535:
            arr = arr.astype(np.uint16)
            a['componentType'] = 5123
        target = 34963 if a['type'] == 'SCALAR' and a['componentType'] in (5121, 5123, 5125) else 34962
        a['bufferView'] = B.add(arr.tobytes(), target)
        a.pop('byteOffset', None)
        new_acc.append(a)
        acc_map[i] = len(new_acc) - 1
        return acc_map[i]

    def add_acc(arr, comp, typ, normalized, stride, mn=None, mx=None):
        n = NCOMP[typ]
        dt = np.dtype(COMP[comp])
        if stride != dt.itemsize * n:
            pad = stride // dt.itemsize - n
            arr = np.concatenate([arr, np.zeros((len(arr), pad), dtype=dt)], axis=1)
        a = {'bufferView': B.add(np.ascontiguousarray(arr.astype(dt)).tobytes(), 34962, stride if stride != dt.itemsize * n else None),
             'componentType': comp, 'count': len(arr), 'type': typ}
        if normalized:
            a['normalized'] = True
        if mn is not None:
            a['min'], a['max'] = mn, mx
        new_acc.append(a)
        return len(new_acc) - 1

    mesh_xf = {}
    for mi, m in enumerate(j['meshes']):
        pos_all = [accessor_array(j, binc, p['attributes']['POSITION']) for p in m['primitives']]
        allp = np.concatenate(pos_all)
        lo, hi = allp.min(axis=0), allp.max(axis=0)
        center = (lo + hi) / 2
        half = np.maximum((hi - lo) / 2, 1e-4)
        mesh_xf[mi] = (center, half)
        for p, pos in zip(m['primitives'], pos_all):
            q = np.round((pos - center) / half * 32767).clip(-32767, 32767).astype(np.int16)
            at = {}
            # min/max no domínio inteiro (o three aplica a normalização)
            at['POSITION'] = add_acc(q, 5122, 'VEC3', True, 8, q.min(axis=0).astype(int).tolist(), q.max(axis=0).astype(int).tolist())
            for k, ai in p['attributes'].items():
                if k == 'POSITION':
                    continue
                if k == 'NORMAL':
                    nrm = accessor_array(j, binc, ai).astype(np.float32)
                    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-8)
                    at[k] = add_acc(np.round(nrm * 127).astype(np.int8), 5120, 'VEC3', True, 4)
                else:
                    at[k] = keep(ai)
            p['attributes'] = at
            if 'indices' in p:
                p['indices'] = keep(p['indices'])
    # imagens
    for img in j.get('images', []):
        if 'bufferView' in img:
            v = j['bufferViews'][img['bufferView']]
            data = binc[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
            img['bufferView'] = B.add(data)

    # nós: a malha passa para um filho com a transformação que desfaz a quantização
    nodes = j['nodes']
    for ni in range(len(nodes)):
        n = nodes[ni]
        if 'mesh' not in n:
            continue
        c, h = mesh_xf[n['mesh']]
        child = {'name': n.get('name', '') + '_q', 'mesh': n.pop('mesh'), 'translation': c.tolist(), 'scale': h.tolist()}
        nodes.append(child)
        n.setdefault('children', []).append(len(nodes) - 1)

    j['accessors'] = new_acc
    j['bufferViews'] = B.views
    blob = B.blob()
    j['buffers'] = [{'byteLength': len(blob)}]
    for k in ('extensionsUsed', 'extensionsRequired'):
        lst = j.setdefault(k, [])
        if 'KHR_mesh_quantization' not in lst:
            lst.append('KHR_mesh_quantization')
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * ((-len(js)) % 4)
    out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(blob))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js
    out += struct.pack('<II', len(blob), 0x004E4942) + blob
    before = len(open(src, 'rb').read())
    open(dst, 'wb').write(out)
    return before, len(out)


if __name__ == '__main__':
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src
    a, b = pack(src, dst)
    print(f'{src}: {a // 1024} KB -> {b // 1024} KB')
