/**
 * Palco 3D: renderer, luz, céu, câmera com órbita, transições entre vistas,
 * tour automático e seleção de objetos (andares do prédio). Sem React.
 */
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { installBlenderAgX } from './agx'
import { disposeTree, type SceneBuild, type View } from './scenes/types'

export type PickInfo = Record<string, unknown> | null

export type StageOptions = {
  /** celular ou máquina fraca: menos pixels e sombra menor */
  lite?: boolean
  reducedMotion?: boolean
  /** objetos com userData.pick respondem a hover e clique */
  onPick?: (info: PickInfo) => void
  onHover?: (info: PickInfo) => void
  onTourChange?: (touring: boolean) => void
  /** mantém o buffer para capturar a imagem (só no script de renders) */
  capture?: boolean
  /** zoom pela roda do mouse; desligado quando o 3D fica no meio da página */
  wheelZoom?: boolean
}

export type Stage = ReturnType<typeof createStage>

function skyTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas')
  c.width = 4
  c.height = 256
  const g = c.getContext('2d') as CanvasRenderingContext2D
  const grad = g.createLinearGradient(0, 0, 0, 256)
  grad.addColorStop(0, '#7fb0d8')
  grad.addColorStop(0.55, '#c9def0')
  grad.addColorStop(1, '#eef1ee')
  g.fillStyle = grad
  g.fillRect(0, 0, 4, 256)
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

/** cor do destaque do andar em materiais com lightmap */
const HIGHLIGHT = new THREE.Color('#f97316')

const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2)

export function createStage(canvas: HTMLCanvasElement, build: SceneBuild, opts: StageOptions = {}) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: 'high-performance',
    preserveDrawingBuffer: !!opts.capture,
  })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, opts.lite ? 1.5 : 2))
  renderer.outputColorSpace = THREE.SRGBColorSpace
  // com luz pré-calculada: mesma transformação de cor (AgX) e exposição do Blender
  const light = build.light
  if (light) installBlenderAgX()
  renderer.toneMapping = light ? THREE.CustomToneMapping : THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap

  const scene = new THREE.Scene()
  // céu do HDRI usado nos renders, quando a cena traz; senão um degradê
  const sky = build.sky ?? skyTexture()
  scene.background = sky
  const paper = new THREE.Color('#efece6')
  const fogFar = build.fogFar ?? 320
  scene.fog = new THREE.Fog('#dde5ea', fogFar * 0.35, fogFar)

  const pmrem = new THREE.PMREMGenerator(renderer)
  const room = build.sky ? null : new RoomEnvironment()
  const envRT = build.sky ? pmrem.fromEquirectangular(build.sky) : pmrem.fromScene(room as RoomEnvironment, 0.04)
  scene.environment = envRT.texture
  // sondas de luz (interiores): ambiente medido no Cycles, já na escala certa
  const probeRT = new Map<THREE.Texture, THREE.WebGLRenderTarget>()
  for (const v of build.views) if (v.probe && !probeRT.has(v.probe)) probeRT.set(v.probe, pmrem.fromEquirectangular(v.probe))
  const envBase = light ? light.env : build.sky ? 0.9 : 0.55
  scene.environmentIntensity = envBase

  // luz em tempo real: só nos móveis quando há lightmap (sol e céu medidos no HDRI)
  scene.add(new THREE.HemisphereLight('#e4f0ff', '#8a7a62', light ? 0 : build.sky ? 0.35 : 0.85))
  const sun = light
    ? new THREE.DirectionalLight(new THREE.Color().setRGB(...light.sunColor), light.sun)
    : new THREE.DirectionalLight('#fff0db', build.sky ? 2.6 : 3.1)
  const sunDir = build.sunDirection ? new THREE.Vector3(...build.sunDirection) : new THREE.Vector3(-34, 40, -24)
  sun.position.copy(sunDir).setLength(Math.max(60, build.shadowSize * 1.8))
  sun.castShadow = true
  const s = build.shadowSize
  sun.shadow.camera.left = -s
  sun.shadow.camera.right = s
  sun.shadow.camera.top = s
  sun.shadow.camera.bottom = -s
  sun.shadow.camera.near = 1
  sun.shadow.camera.far = Math.max(160, build.shadowSize * 4.5)
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.mapSize.setScalar(opts.lite ? 1024 : 2048)
  sun.shadow.bias = -0.0004
  sun.shadow.normalBias = 0.03
  sun.target.position.set(0, 0, 0)
  scene.add(sun, sun.target)

  scene.add(build.root)

  const persp = new THREE.PerspectiveCamera(40, 1, 0.1, Math.max(500, fogFar * 1.2))
  const ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 500)
  let camera: THREE.Camera = persp
  let aspect = 1

  const controls = new OrbitControls<THREE.PerspectiveCamera | THREE.OrthographicCamera>(persp, canvas)
  controls.enableDamping = true
  controls.dampingFactor = 0.08
  controls.minDistance = build.orbit.minDistance
  controls.maxDistance = build.orbit.maxDistance
  controls.maxPolarAngle = build.orbit.maxPolar ?? Math.PI / 2.05
  controls.zoomSpeed = 0.8
  controls.enableZoom = opts.wheelZoom ?? true

  let orthoSize = 20
  const applyOrtho = () => {
    const h = orthoSize / aspect
    ortho.left = -orthoSize / 2
    ortho.right = orthoSize / 2
    ortho.top = h / 2
    ortho.bottom = -h / 2
    ortho.updateProjectionMatrix()
  }

  /* -------- transições entre vistas e tour -------- */
  type Anim = { from: [THREE.Vector3, THREE.Vector3, number]; to: [THREE.Vector3, THREE.Vector3, number]; t0: number; dur: number; done?: () => void }
  let anim: Anim | null = null
  let touring = false
  let tourIndex = 0
  let tourTimer: ReturnType<typeof setTimeout> | null = null
  let current = 0

  /** fundo e camadas de cada vista (também no início das transições) */
  const applyLook = (v: View) => {
    scene.background = v.ortho || v.paper ? paper : sky
    if (v.exposure !== undefined) renderer.toneMappingExposure = 2 ** v.exposure
    const probe = v.probe && probeRT.get(v.probe)
    scene.environment = probe ? probe.texture : envRT.texture
    scene.environmentIntensity = probe ? 1 : envBase
    build.setLightmap?.(v.lightmap)
    // reflexo do céu some onde chega menos da metade da luz do céu aberto;
    // com a sonda, o reflexo já é o do próprio interior
    if (build.lightmapSpec) build.lightmapSpec.value = probe ? 0 : 0.5 * (light?.skyIrradiance ?? 1.5)
    for (const l of build.layers ?? []) l.visible = !!v.show?.includes(l.name)
  }

  const applyView = (v: View) => {
    applyLook(v)
    if (v.ortho) {
      camera = ortho
      orthoSize = v.ortho.size
      applyOrtho()
      ortho.position.set(...v.position)
      ortho.up.set(0, 0, -1)
      ortho.lookAt(new THREE.Vector3(...v.target))
      controls.object = ortho
      controls.enableRotate = false
      controls.target.set(...v.target)
      controls.minZoom = 0.6
      controls.maxZoom = 4
    } else {
      camera = persp
      persp.up.set(0, 1, 0)
      controls.object = persp
      controls.enableRotate = true
    }
  }

  const setView = (i: number, animate = true, done?: () => void) => {
    const v = build.views[i]
    if (!v) return
    current = i
    if (v.ortho || camera === ortho || !animate || opts.reducedMotion) {
      anim = null
      applyView(v)
      if (!v.ortho) {
        persp.position.set(...v.position)
        persp.fov = v.fov ?? 40
        persp.updateProjectionMatrix()
        controls.target.set(...v.target)
      } else {
        ortho.zoom = 1
        ortho.updateProjectionMatrix()
      }
      controls.update()
      done?.()
      return
    }
    applyLook(v)
    anim = {
      from: [persp.position.clone(), controls.target.clone(), persp.fov],
      to: [new THREE.Vector3(...v.position), new THREE.Vector3(...v.target), v.fov ?? 40],
      t0: performance.now(),
      dur: 1900,
      done,
    }
  }

  const tourViews = () => build.views.map((v, i) => (v.ortho ? -1 : i)).filter((i) => i >= 0)

  const stopTour = () => {
    if (!touring) return
    touring = false
    if (tourTimer) clearTimeout(tourTimer)
    tourTimer = null
    anim = null
    opts.onTourChange?.(false)
  }

  const nextTourStop = () => {
    if (!touring) return
    const list = tourViews()
    tourIndex = (tourIndex + 1) % list.length
    setView(list[tourIndex], true, () => {
      tourTimer = setTimeout(nextTourStop, 1600)
    })
  }

  const startTour = () => {
    if (touring) return
    if (camera === ortho) setView(0, false)
    touring = true
    opts.onTourChange?.(true)
    const list = tourViews()
    tourIndex = Math.max(0, list.indexOf(current))
    nextTourStop()
  }

  controls.addEventListener('start', () => {
    anim = null
    stopTour()
  })

  /* -------- seleção -------- */
  const raycaster = new THREE.Raycaster()
  const pointer = new THREE.Vector2()
  let hovered: THREE.Object3D | null = null
  const pickables: THREE.Object3D[] = []
  build.root.traverse((o) => {
    if (o.userData.pick) pickables.push(o)
  })

  const findPick = (e: PointerEvent): THREE.Object3D | null => {
    if (!pickables.length) return null
    const r = canvas.getBoundingClientRect()
    pointer.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1)
    raycaster.setFromCamera(pointer, camera as THREE.PerspectiveCamera)
    const hit = raycaster.intersectObjects(pickables, true)[0]
    let o: THREE.Object3D | null = hit?.object ?? null
    while (o && !o.userData.pick) o = o.parent
    return o
  }

  let downAt: [number, number] | null = null
  const onMove = (e: PointerEvent) => {
    if (!pickables.length) return
    const o = findPick(e)
    if (o !== hovered) {
      hovered = o
      canvas.style.cursor = o ? 'pointer' : ''
      opts.onHover?.(o ? (o.userData.pick as Record<string, unknown>) : null)
    }
  }
  const onDown = (e: PointerEvent) => {
    downAt = [e.clientX, e.clientY]
  }
  const onUp = (e: PointerEvent) => {
    if (!downAt || !pickables.length) return
    const moved = Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1])
    downAt = null
    if (moved > 6) return
    const o = findPick(e)
    opts.onPick?.(o ? (o.userData.pick as Record<string, unknown>) : null)
  }
  canvas.addEventListener('pointermove', onMove)
  canvas.addEventListener('pointerdown', onDown)
  canvas.addEventListener('pointerup', onUp)

  /* -------- laço de render -------- */
  let raf = 0
  let running = false

  const frame = (now: number) => {
    if (anim) {
      const k = Math.min(1, (now - anim.t0) / anim.dur)
      const e = ease(k)
      persp.position.lerpVectors(anim.from[0], anim.to[0], e)
      controls.target.lerpVectors(anim.from[1], anim.to[1], e)
      persp.fov = anim.from[2] + (anim.to[2] - anim.from[2]) * e
      persp.updateProjectionMatrix()
      if (k >= 1) {
        const done = anim.done
        anim = null
        done?.()
      }
    }
    controls.update()
    renderer.render(scene, camera)
  }

  const loop = (now: number) => {
    if (!running) return
    frame(now)
    raf = requestAnimationFrame(loop)
  }

  const setSize = (w: number, h: number) => {
    aspect = w / Math.max(1, h)
    renderer.setSize(w, h, false)
    persp.aspect = aspect
    persp.updateProjectionMatrix()
    applyOrtho()
  }

  setView(0, false)

  return {
    renderer,
    scene,
    controls,
    get touring() {
      return touring
    },
    get view() {
      return current
    },
    setView: (i: number, animate = true) => {
      stopTour()
      setView(i, animate)
    },
    startTour,
    stopTour,
    setSize,
    /** aproxima (fator < 1) ou afasta (> 1) a câmera, respeitando os limites */
    zoom(factor: number) {
      stopTour()
      anim = null
      if (camera === ortho) {
        ortho.zoom = THREE.MathUtils.clamp(ortho.zoom / factor, controls.minZoom, controls.maxZoom)
        ortho.updateProjectionMatrix()
        return
      }
      const offset = persp.position.clone().sub(controls.target)
      const len = THREE.MathUtils.clamp(offset.length() * factor, controls.minDistance, controls.maxDistance)
      persp.position.copy(controls.target).add(offset.setLength(len))
    },
    /** destaca objetos selecionáveis (andares) com uma cor de emissão */
    highlight(match: (pick: Record<string, unknown>) => 'hover' | 'active' | null) {
      for (const p of pickables) {
        const state = match(p.userData.pick as Record<string, unknown>)
        p.traverse((o) => {
          const m = o as THREE.Mesh
          if (!m.isMesh || !o.userData.tint) return
          const mat = m.material as THREE.MeshStandardMaterial | THREE.MeshBasicMaterial
          if ('emissive' in mat) {
            mat.emissive.set(state === 'active' ? '#f97316' : state === 'hover' ? '#fb923c' : '#000000')
            mat.emissiveIntensity = state === 'active' ? 0.75 : state === 'hover' ? 0.35 : 0
          } else {
            // com lightmap não há emissive: tinge a cor
            const base = (mat.userData.baseColor ??= mat.color.clone()) as THREE.Color
            mat.color.copy(base).lerp(HIGHLIGHT, state === 'active' ? 0.6 : state === 'hover' ? 0.3 : 0)
          }
        })
      }
    },
    renderOnce() {
      frame(performance.now())
    },
    start() {
      if (running) return
      running = true
      raf = requestAnimationFrame(loop)
    },
    stop() {
      running = false
      cancelAnimationFrame(raf)
    },
    dispose() {
      running = false
      cancelAnimationFrame(raf)
      stopTour()
      canvas.removeEventListener('pointermove', onMove)
      canvas.removeEventListener('pointerdown', onDown)
      canvas.removeEventListener('pointerup', onUp)
      controls.dispose()
      disposeTree(build.root)
      sky.dispose()
      envRT.dispose()
      for (const [t, rt] of probeRT) {
        t.dispose()
        rt.dispose()
      }
      pmrem.dispose()
      room?.traverse((o) => {
        const m = o as THREE.Mesh
        if (m.isMesh) {
          m.geometry.dispose()
          ;(m.material as THREE.Material).dispose()
        }
      })
      renderer.dispose()
    },
  }
}
