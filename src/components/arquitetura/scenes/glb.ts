/**
 * Carrega os modelos feitos no Blender (tools/arquitetura-3d/export_web.py):
 * GLB com materiais PBR, JSON com as câmeras e o sol, impostores das árvores
 * (planos cruzados com o render da própria árvore) e o céu HDRI.
 */
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import type { ArchSceneId } from '@/data/arquitetura-3d'
import type { SceneBuild, View } from './types'
import { MODEL_BASE as BASE, SCENE_CONFIG as CONFIG } from './config'


type Vec3 = [number, number, number]
type ExportView = { position: Vec3; target: Vec3; fov?: number; ortho?: number }
type Impostor = { tex: string; sv: number; st: number; c: Vec3; top: number }
type Meta = {
  views: Record<string, ExportView>
  sun: { direction: Vec3; elevation: number }
  impostors: Record<string, Impostor>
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
      } else if (kind === 'hedge') {
        m.transparent = false
        m.alphaTest = 0.5
      } else if (m.transparent && m.alphaMap === null && m.map && m.opacity === 1) {
        // folhas e recortes com alfa: recorte em vez de mistura
        m.transparent = false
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
        return x
      }
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(clone) : clone(mesh.material)
      const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
      if (list.some((m) => !m.transparent)) mesh.userData.tint = true
    })
  })
}

export async function loadScene(id: ArchSceneId): Promise<SceneBuild> {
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

  const root = new THREE.Group()
  const scene = gltf.scene
  scene.updateMatrixWorld(true)
  tuneMaterials(scene)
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
  }
}
