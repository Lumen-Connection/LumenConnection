/**
 * Configuração das cenas 3D exportadas do Blender. Sem Three.js, para os
 * testes poderem conferir as vistas contra os JSONs exportados.
 */
import type { ArchSceneId } from '@/data/arquitetura-3d'

export const MODEL_BASE = '/models/arquitetura-3d'

export type SceneConfig = {
  /** câmeras do Blender, na ordem dos botões de vista em data/arquitetura-3d.ts */
  views: string[]
  orbit: { minDistance: number; maxDistance: number; maxPolar?: number }
  /** tamanho da área de sombra do sol (m) */
  shadowSize: number
  /** distância em que a névoa fecha o horizonte (m) */
  fogFar: number
  /** vistas com fundo neutro em vez do céu (maquete em corte) */
  paper?: string[]
  /** camadas do modelo (nós do GLB) ligadas só em certas vistas */
  layers?: Record<string, string[]>
  /** exposição (stops) igual à dos renders; por vista quando muda */
  exposure?: { default: number } & Record<string, number>
}

export const SCENE_CONFIG: Record<ArchSceneId, SceneConfig> = {
  casa: {
    views: ['quintal', 'deck', 'fachada', 'aerea', 'interior'],
    orbit: { minDistance: 1.2, maxDistance: 90 },
    shadowSize: 34,
    fogFar: 520,
    exposure: { default: 0.6, interior: 1.3 },
  },
  apartamento: {
    views: ['maquete', 'planta', 'sala', 'quartos'],
    orbit: { minDistance: 1.2, maxDistance: 40 },
    shadowSize: 14,
    fogFar: 520,
    paper: ['maquete', 'planta', 'quartos'],
    layers: { Forro: ['sala'] },
    exposure: { default: 0.4, sala: 2.4 },
  },
  predio: {
    views: ['torre', 'rua', 'lazer', 'fundos'],
    orbit: { minDistance: 6, maxDistance: 220 },
    shadowSize: 52,
    fogFar: 900,
    exposure: { default: 0.6 },
  },
  galpao: {
    views: ['geral', 'escritorio', 'docas', 'implantacao'],
    orbit: { minDistance: 10, maxDistance: 260 },
    shadowSize: 78,
    fogFar: 900,
    exposure: { default: 0.6 },
  },
}
