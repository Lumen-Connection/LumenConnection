import type * as THREE from 'three'

export type View = {
  /** posição da câmera */
  position: [number, number, number]
  /** ponto para onde a câmera olha */
  target: [number, number, number]
  fov?: number
  /** vista de cima ortográfica (planta); `size` é a largura visível em metros */
  ortho?: { size: number }
  /** fundo neutro em vez do céu */
  paper?: boolean
  /** camadas (SceneBuild.layers) visíveis nesta vista */
  show?: string[]
  /** exposição em stops, como no render do Blender */
  exposure?: number
  /** sonda de luz (panorama HDR do Cycles) usada como ambiente nesta vista */
  probe?: THREE.Texture
  /** versão da luz pré-calculada desta vista (sem nome: a base) */
  lightmap?: string
}

/** Luz medida no HDRI (bake_lm.py): sol e céu na mesma escala do Cycles. */
export type SceneLight = { sun: number; sunColor: [number, number, number]; env: number; skyIrradiance?: number }

export type SceneBuild = {
  root: THREE.Group
  /** vistas de câmera: a primeira é a inicial; usadas também no tour */
  views: View[]
  /** limites da órbita */
  orbit: { minDistance: number; maxDistance: number; maxPolar?: number }
  /** tamanho da área de sombra do sol */
  shadowSize: number
  /** céu equirretangular (fundo e reflexos) */
  sky?: THREE.Texture
  /** direção do sol (aponta para o sol) */
  sunDirection?: [number, number, number]
  /** distância em que a névoa fecha o horizonte */
  fogFar?: number
  /** partes do modelo ligadas só em algumas vistas (ex.: forro) */
  layers?: THREE.Object3D[]
  /** cena com luz pré-calculada: sol/céu calibrados e tone mapping AgX */
  light?: SceneLight
  /** troca a versão da luz pré-calculada (View.lightmap) */
  setLightmap?: (variant?: string) => void
  /** irradiância de referência do reflexo do céu nas malhas com lightmap */
  lightmapSpec?: { value: number }
}

export function disposeTree(root: THREE.Object3D): void {
  const mats = new Set<THREE.Material>()
  root.traverse((o) => {
    const m = o as THREE.Mesh
    if (m.isMesh) {
      m.geometry.dispose()
      const list = Array.isArray(m.material) ? m.material : [m.material]
      for (const x of list) mats.add(x)
      const depth = (m as THREE.Mesh & { customDepthMaterial?: THREE.Material }).customDepthMaterial
      if (depth) mats.add(depth)
    }
  })
  for (const m of mats) {
    for (const v of Object.values(m)) if (v && (v as THREE.Texture).isTexture) (v as THREE.Texture).dispose()
    m.dispose()
  }
}
