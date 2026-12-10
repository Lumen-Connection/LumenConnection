import { test, describe } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { ARCH_EXAMPLES } from '../../src/data/arquitetura-3d.ts'
import { MODEL_BASE, SCENE_CONFIG } from '../../src/components/arquitetura/scenes/config.ts'

const pub = (p: string) => `public${p}`

describe('arquitetura 3D: exemplos', () => {
  test('cada render existe em public/', () => {
    for (const ex of ARCH_EXAMPLES) {
      for (const im of ex.images) {
        assert.ok(existsSync(pub(im.src)), `${ex.id}: falta ${im.src}`)
        if (im.srcEn) assert.ok(existsSync(pub(im.srcEn)), `${ex.id}: falta ${im.srcEn}`)
        assert.ok(im.alt.pt && im.alt.en, `${ex.id}: ${im.src} sem texto alternativo`)
      }
    }
  })

  test('cada cena tem modelo, céu e as câmeras dos botões de vista', () => {
    for (const ex of ARCH_EXAMPLES) {
      const cfg = SCENE_CONFIG[ex.id]
      assert.ok(cfg, `${ex.id}: sem configuração de cena`)
      assert.equal(cfg.views.length, ex.views.length, `${ex.id}: botões e câmeras em número diferente`)
      for (const f of [`${ex.id}.glb`, `${ex.id}.json`, `ceu-${ex.id}.webp`]) {
        assert.ok(existsSync(pub(`${MODEL_BASE}/${f}`)), `${ex.id}: falta ${f}`)
      }
      const meta = JSON.parse(readFileSync(pub(`${MODEL_BASE}/${ex.id}.json`), 'utf8'))
      for (const v of cfg.views) assert.ok(meta.views[v], `${ex.id}: câmera ${v} não exportada`)
      for (const imp of Object.values(meta.impostors) as { tex: string }[]) {
        assert.ok(existsSync(pub(`${MODEL_BASE}/${imp.tex}`)), `${ex.id}: falta ${imp.tex}`)
      }
      // luz pré-calculada: as duas resoluções e a calibração do sol/céu
      for (const lm of Object.values(meta.lightmaps ?? {}) as { tex: string; lite: string; scale: number }[]) {
        assert.ok(existsSync(pub(`${MODEL_BASE}/${lm.tex}`)), `${ex.id}: falta ${lm.tex}`)
        assert.ok(existsSync(pub(`${MODEL_BASE}/${lm.lite}`)), `${ex.id}: falta ${lm.lite}`)
        assert.ok(lm.scale > 0, `${ex.id}: escala do lightmap inválida`)
      }
      if (meta.lightmaps) assert.ok(meta.light?.sun > 0 && meta.light?.env > 0, `${ex.id}: falta a calibração da luz`)
      for (const [name, v] of Object.entries(meta.lightmapVariants ?? {}) as [string, { views: string[]; maps: Record<string, { tex: string; lite: string }> }][]) {
        for (const view of v.views) assert.ok(cfg.views.includes(view), `${ex.id}: luz ${name} para vista inexistente ${view}`)
        for (const lm of Object.values(v.maps)) {
          assert.ok(existsSync(pub(`${MODEL_BASE}/${lm.tex}`)) && existsSync(pub(`${MODEL_BASE}/${lm.lite}`)), `${ex.id}: falta ${lm.tex}`)
        }
      }
      for (const [view, file] of Object.entries(meta.probes ?? {}) as [string, string][]) {
        assert.ok(cfg.views.includes(view), `${ex.id}: sonda para vista inexistente ${view}`)
        assert.ok(existsSync(pub(`${MODEL_BASE}/${file}`)), `${ex.id}: falta ${file}`)
      }
      if (ex.plantaView !== undefined) {
        assert.ok(meta.views[cfg.views[ex.plantaView]].ortho, `${ex.id}: a vista de planta não é ortográfica`)
      }
    }
  })
})
