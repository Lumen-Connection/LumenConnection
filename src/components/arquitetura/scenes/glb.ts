/**
 * Carrega os modelos feitos no Blender (tools/arquitetura-3d/export_web.py):
 * GLB com materiais PBR, JSON com as câmeras e o sol, impostores das árvores
 * (planos cruzados com o render da própria árvore) e o céu HDRI.
 */
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import type { ArchSceneId } from '@/data/arquitetura-3d'
import type { SceneBuild, SceneLight, View } from './types'
import { MODEL_BASE as BASE, SCENE_CONFIG as CONFIG } from './config'


type Vec3 = [number, number, number]
type ExportView = { position: Vec3; target: Vec3; fov?: number; ortho?: number }
type Impostor = { tex: string; sv: number; st: number; c: Vec3; top: number }
type Lightmap = { tex: string; lite: string; scale: number }
type Meta = {
  views: Record<string, ExportView>
  sun: { direction: Vec3; elevation: number }
  impostors: Record<string, Impostor>
  /** luz pré-calculada no Cycles (bake_lm.py), por malha do GLB */
  lightmaps?: Record<string, Lightmap>
  light?: SceneLight
  /** sondas de luz por vista (interiores): panorama HDR */
  probes?: Record<string, string>
  /** outras versões da luz, usadas só em algumas vistas (ex.: com forro) */
  lightmapVariants?: Record<string, { views: string[]; maps: Record<string, Lightmap> }>
}

/** lightmap carregado: textura e fator (a textura guarda luz / scale) */
type LoadedLightmap = { tex: THREE.Texture; scale: number }

const LM_SKIP = new Set(['glass', 'water', 'fence'])

/**
 * Referência do brilho do céu nas malhas com lightmap (irradiância abaixo
 * da qual o reflexo do céu é atenuado: sob cobertura não se vê o céu). O
 * palco ajusta por vista; com sonda de interior, ~0 (reflete a sonda).
 */
export const LM_SPEC_REF = { value: 0.75 }

/**
 * Luz do lightmap no lugar do sol e do céu difuso; o reflexo do céu (IBL
 * especular) continua, atenuado onde o lightmap mostra pouca luz.
 */
function lightmappedShader(shader: THREE.WebGLProgramParametersWithUniforms) {
  shader.uniforms.lmSpecRef = LM_SPEC_REF
  shader.fragmentShader = `uniform float lmSpecRef;\n${shader.fragmentShader}`.replace(
    '#include <lights_fragment_end>',
    `reflectedLight.directDiffuse = vec3( 0.0 );
reflectedLight.directSpecular = vec3( 0.0 );
iblIrradiance = vec3( 0.0 );
#ifdef USE_LIGHTMAP
	radiance *= clamp( dot( lightMapIrradiance, vec3( 0.2126, 0.7152, 0.0722 ) ) / max( lmSpecRef, 1e-4 ), 0.0, 1.0 );
#endif
#include <lights_fragment_end>`,
  )
}

/**
 * Malhas com lightmap: cor do material x luz do Cycles (sombra e luz
 * rebatida já estão na textura), mais o reflexo do céu. Vidro, água, tela e
 * materiais que brilham ficam como estão. Devolve a função que troca a
 * versão da luz (variantes por vista); sem nome, a versão base.
 */
function applyLightmaps(
  scene: THREE.Object3D,
  base: Record<string, LoadedLightmap>,
  variants: Record<string, Record<string, LoadedLightmap>>,
): (variant?: string) => void {
  const names = new Set([...Object.keys(base), ...Object.values(variants).flatMap((v) => Object.keys(v))])
  for (const name of names) {
    const node = scene.getObjectByName(name)
    const lm = base[name] ?? Object.values(variants).find((v) => v[name])?.[name]
    if (!node || !lm) continue
    const { tex } = lm
    const cache = new Map<THREE.Material, THREE.Material>()
    const convert = (m: THREE.Material) => {
      const std = m as THREE.MeshStandardMaterial
      const kind = m.userData?.arq_kind as string | undefined
      if (!std.isMeshStandardMaterial || (kind && LM_SKIP.has(kind)) || m.transparent || std.emissive.getHex() !== 0) return m
      let out = cache.get(m)
      if (!out) {
        const lit = std.clone()
        lit.lightMap = tex
        lit.lightMapIntensity = Math.PI * lm.scale
        lit.userData = { ...m.userData, lightmapped: true }
        lit.onBeforeCompile = lightmappedShader
        lit.customProgramCacheKey = () => 'lightmapped'
        out = lit
        cache.set(m, out)
      }
      return out
    }
    node.traverse((o) => {
      const mesh = o as THREE.Mesh
      if (!mesh.isMesh) return
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(convert) : convert(mesh.material)
      // a sombra deles já está no lightmap; continuam fazendo sombra nos móveis
      mesh.receiveShadow = false
    })
  }
  return (variant) => {
    for (const name of names) {
      const lm = (variant && variants[variant]?.[name]) || base[name]
      if (!lm) continue
      scene.getObjectByName(name)?.traverse((o) => {
        const mesh = o as THREE.Mesh
        if (!mesh.isMesh) return
        for (const m of [mesh.material].flat() as THREE.MeshStandardMaterial[]) {
          if (!m.userData.lightmapped) continue
          m.lightMap = lm.tex
          m.lightMapIntensity = Math.PI * lm.scale
        }
      })
    }
  }
}

function loadTexture(url: string): Promise<THREE.Texture> {
  return new Promise((resolve, reject) => new THREE.TextureLoader().load(url, resolve, undefined, reject))
}

/** Ajusta os materiais pelo tipo marcado no Blender (extras do glTF). */
function tuneMaterials(root: THREE.Object3D) {
  root.traverse((o) => {
    const mesh = o as THREE.Mesh
    if (!mesh.isMesh) return
    mesh.castShadow = true
    mesh.receiveShadow = true
    const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
    for (const m of list as THREE.MeshPhysicalMaterial[]) {
      const kind = m.userData?.arq_kind as string | undefined
      if (kind === 'glass') {
        m.transmission = 0
        m.transparent = true
        m.opacity = 0.34
        m.color.set('#1d2728')
        m.roughness = 0.04
        m.metalness = 0
        m.depthWrite = false
        m.envMapIntensity = 1.6
        mesh.castShadow = false
      } else if (kind === 'water') {
        m.transmission = 0
        m.transparent = true
        m.opacity = 0.84
        m.color.set('#2b8a92')
        m.roughness = 0.03
        m.metalness = 0.05
        m.envMapIntensity = 1.4
        mesh.castShadow = false
      } else if (kind === 'fence') {
        m.transparent = true
        m.opacity = 0.35
        m.depthWrite = false
        mesh.castShadow = false
      } else if (kind === 'hedge' || (m.transparent && m.alphaMap === null && m.map && m.opacity === 1)) {
        // folhas e recortes com alfa: recorte em vez de mistura (opaco de
        // novo, então volta a gravar profundidade, que o glTF BLEND desliga)
        m.transparent = false
        m.depthWrite = true
        m.alphaTest = 0.5
      }
    }
  })
}

/** Impostores: dois planos verticais cruzados e um de topo, instanciados. */
function buildImpostors(scene: THREE.Object3D, meta: Meta, textures: Record<string, THREE.Texture>): THREE.Group {
  const group = new THREE.Group()
  const byKind = new Map<string, THREE.Matrix4[]>()
  scene.traverse((o) => {
    const kind = o.userData?.imp as string | undefined
    if (!kind || !meta.impostors[kind]) return
    if (!byKind.has(kind)) byKind.set(kind, [])
    byKind.get(kind)!.push(o.matrixWorld.clone())
  })
  for (const [kind, mats] of byKind) {
    const imp = meta.impostors[kind]
    const tex = textures[kind]
    if (!tex) continue
    const material = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, toneMapped: false })
    const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 })
    const [cx, cy, cz] = imp.c
    const tile = (g: THREE.PlaneGeometry, i: number) => {
      const uv = g.attributes.uv as THREE.BufferAttribute
      for (let k = 0; k < uv.count; k++) uv.setX(k, (i + uv.getX(k)) / 3)
      return g
    }
    const front = tile(new THREE.PlaneGeometry(imp.sv, imp.sv), 0).translate(cx, cy, cz)
    const side = tile(new THREE.PlaneGeometry(imp.sv, imp.sv), 1).rotateY(Math.PI / 2).translate(cx, cy, cz)
    const top = tile(new THREE.PlaneGeometry(imp.st, imp.st), 2).rotateX(-Math.PI / 2).translate(cx, imp.top, cz)
    for (const [geo, shadow] of [[front, true], [side, true], [top, false]] as [THREE.PlaneGeometry, boolean][]) {
      const inst = new THREE.InstancedMesh(geo, material, mats.length)
      mats.forEach((m, i) => inst.setMatrixAt(i, m))
      inst.instanceMatrix.needsUpdate = true
      inst.castShadow = shadow
      inst.receiveShadow = false
      inst.customDepthMaterial = depth
      inst.computeBoundingSphere()
      group.add(inst)
    }
  }
  return group
}

/** Andares do prédio: clicáveis, com material próprio para o destaque. */
function prepareFloors(scene: THREE.Object3D) {
  scene.traverse((o) => {
    const f = o.userData?.andar
    if (typeof f !== 'number') return
    o.userData.pick = { floor: f }
    o.traverse((c) => {
      const mesh = c as THREE.Mesh
      if (!mesh.isMesh) return
      const clone = (m: THREE.Material) => {
        const x = m.clone()
        // clone() não leva o shader do lightmap
        x.onBeforeCompile = m.onBeforeCompile
        x.customProgramCacheKey = m.customProgramCacheKey
        return x
      }
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(clone) : clone(mesh.material)
      const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
      if (list.some((m) => !m.transparent)) mesh.userData.tint = true
    })
  })
}

export async function loadScene(id: ArchSceneId, opts: { lite?: boolean } = {}): Promise<SceneBuild> {
  const cfg = CONFIG[id]
  const [meta, gltf, sky] = await Promise.all([
    fetch(`${BASE}/${id}.json`).then((r) => {
      if (!r.ok) throw new Error(`meta ${r.status}`)
      return r.json() as Promise<Meta>
    }),
    new GLTFLoader().loadAsync(`${BASE}/${id}.glb`),
    loadTexture(`${BASE}/ceu-${id}.webp`),
  ])
  sky.mapping = THREE.EquirectangularReflectionMapping
  sky.colorSpace = THREE.SRGBColorSpace

  const textures: Record<string, THREE.Texture> = {}
  await Promise.all(
    Object.entries(meta.impostors).map(async ([kind, imp]) => {
      const t = await loadTexture(`${BASE}/${imp.tex}`)
      t.colorSpace = THREE.SRGBColorSpace
      t.anisotropy = 4
      textures[kind] = t
    }),
  )

  const loadLightmaps = async (maps: Record<string, Lightmap>) => {
    const out: Record<string, LoadedLightmap> = {}
    await Promise.all(
      Object.entries(maps).map(async ([name, lm]) => {
        const t = await loadTexture(`${BASE}/${opts.lite ? lm.lite : lm.tex}`)
        t.colorSpace = THREE.SRGBColorSpace
        t.flipY = false // mesma convenção de UV do glTF
        t.channel = 1 // TEXCOORD_1 = UV 'LM' do Blender
        t.anisotropy = 4
        out[name] = { tex: t, scale: lm.scale }
      }),
    )
    return out
  }
  const variantEntries = Object.entries(meta.lightmaps ? (meta.lightmapVariants ?? {}) : {})
  const [lightBase, ...lightAlt] = await Promise.all([
    loadLightmaps(meta.lightmaps ?? {}),
    ...variantEntries.map(([, v]) => loadLightmaps(v.maps)),
  ])
  const lightVariants = Object.fromEntries(variantEntries.map(([k], i) => [k, lightAlt[i]]))

  // sondas só fazem sentido com a luz calibrada do lightmap
  const probes: Record<string, THREE.Texture> = {}
  await Promise.all(
    Object.entries(meta.lightmaps ? (meta.probes ?? {}) : {}).map(async ([view, file]) => {
      const t = await new HDRLoader().loadAsync(`${BASE}/${file}`)
      t.mapping = THREE.EquirectangularReflectionMapping
      probes[view] = t
    }),
  )

  const root = new THREE.Group()
  const scene = gltf.scene
  scene.updateMatrixWorld(true)
  tuneMaterials(scene)
  const setLightmap = meta.lightmaps ? applyLightmaps(scene, lightBase, lightVariants) : undefined
  prepareFloors(scene)
  root.add(scene)
  root.add(buildImpostors(scene, meta, textures))
  scene.traverse((o) => {
    if (o.name === 'Terreno' || o.parent?.name === 'Terreno') o.traverse((c) => (c.castShadow = false))
  })

  const layerNames = Object.keys(cfg.layers ?? {})
  const views: View[] = cfg.views.map((name) => {
    const v = meta.views[name]
    if (!v) throw new Error(`vista ${name}`)
    const look = {
      paper: cfg.paper?.includes(name),
      show: layerNames.filter((l) => cfg.layers?.[l].includes(name)),
      exposure: cfg.exposure ? (cfg.exposure[name] ?? cfg.exposure.default) : undefined,
      probe: probes[name],
      lightmap: variantEntries.find(([, v]) => v.views.includes(name))?.[0],
    }
    return v.ortho
      ? { position: v.position, target: v.target, ortho: { size: v.ortho }, ...look }
      : { position: v.position, target: v.target, fov: v.fov, ...look }
  })
  const layers = layerNames.map((n) => scene.getObjectByName(n)).filter((o): o is THREE.Object3D => !!o)

  return {
    root,
    views,
    orbit: cfg.orbit,
    shadowSize: cfg.shadowSize,
    sky,
    sunDirection: meta.sun.direction,
    fogFar: cfg.fogFar,
    layers,
    light: meta.lightmaps ? meta.light : undefined,
    setLightmap,
    lightmapSpec: meta.lightmaps ? LM_SPEC_REF : undefined,
  }
}
