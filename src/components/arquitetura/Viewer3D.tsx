'use client'

import { useEffect, useRef, useState } from 'react'
import { Building2, Image as ImageIcon, Minus, Pause, Play, Plus } from 'lucide-react'
import { imageSrc, type ArchExample } from '@/data/arquitetura-3d'
import type { Locale } from '@/lib/i18n/translations'
import { SCENE_CONFIG } from './scenes/config'
import { PREDIO_FLOORS, unitsOf, type UnitStatus } from './scenes/predio-units'
import type { Stage } from './stage'

const COPY = {
  pt: {
    loading: 'Carregando o modelo 3D…',
    error: 'Não foi possível abrir o 3D neste navegador. As imagens ao lado mostram o projeto.',
    tour: 'Tour automático',
    stopTour: 'Parar tour',
    zoomIn: 'Aproximar',
    zoomOut: 'Afastar',
    views: 'Vistas',
    hint: 'Arraste para girar. Botão direito ou dois dedos para mover.',
    floor: 'Andar',
    pickFloor: 'Clique em um andar do prédio ou escolha aqui',
    chooseFloor: 'Escolha o andar',
    unit: 'Apto',
    bedrooms: (n: number) => `${n} quartos`,
    status: { disponivel: 'Disponível', reservado: 'Reservado', vendido: 'Vendido' } as Record<UnitStatus, string>,
    canvas: (name: string) => `Modelo 3D interativo de ${name}`,
    render: 'Render',
    renderOn: 'Ver o render do Blender desta vista',
    renderNone: 'Esta vista não tem render',
    renderCaption: 'Render do Blender (Cycles) · mesma vista',
  },
  en: {
    loading: 'Loading the 3D model…',
    error: 'The 3D view could not open in this browser. The images show the project.',
    tour: 'Auto tour',
    stopTour: 'Stop tour',
    zoomIn: 'Zoom in',
    zoomOut: 'Zoom out',
    views: 'Views',
    hint: 'Drag to orbit. Right-click or two fingers to pan.',
    floor: 'Floor',
    pickFloor: 'Click a floor of the tower or choose here',
    chooseFloor: 'Choose a floor',
    unit: 'Unit',
    bedrooms: (n: number) => `${n} bedrooms`,
    status: { disponivel: 'Available', reservado: 'Reserved', vendido: 'Sold' } as Record<UnitStatus, string>,
    canvas: (name: string) => `Interactive 3D model of ${name}`,
    render: 'Render',
    renderOn: 'Show the Blender render of this view',
    renderNone: 'This view has no render',
    renderCaption: 'Blender render (Cycles) · same view',
  },
} as const

const STATUS_STYLE: Record<UnitStatus, string> = {
  disponivel: 'bg-emerald-500/15 text-emerald-300 border-emerald-400/40',
  reservado: 'bg-amber-500/15 text-amber-200 border-amber-400/40',
  vendido: 'bg-white/5 text-white/45 border-white/15',
}


type Props = {
  example: ArchExample
  locale: Locale
  /** roda do mouse aproxima: só no modal, para não prender a rolagem da página */
  wheelZoom?: boolean
  /** começa o tour assim que carregar */
  autoTour?: boolean
  onReady?: () => void
  className?: string
}

/** Visualizador 3D de um exemplo: órbita, vistas, tour e escolha de unidade. */
export default function Viewer3D({ example, locale, wheelZoom = false, autoTour = false, onReady, className = '' }: Props) {
  const copy = COPY[locale]
  const wrapRef = useRef<HTMLDivElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const stageRef = useRef<Stage | null>(null)
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading')
  const [view, setView] = useState(0)
  const [touring, setTouring] = useState(false)
  const [floor, setFloor] = useState<number | null>(null)
  const [hoverFloor, setHoverFloor] = useState<number | null>(null)
  const [showRender, setShowRender] = useState(false)
  const onReadyRef = useRef(onReady)
  useEffect(() => {
    onReadyRef.current = onReady
  }, [onReady])

  useEffect(() => {
    const canvas = canvasRef.current
    const wrap = wrapRef.current
    if (!canvas || !wrap) return
    let disposed = false
    let stage: Stage | null = null
    let io: IntersectionObserver | null = null
    let ro: ResizeObserver | null = null
    const onVisibility = () => {
      if (!stage) return
      if (document.hidden) stage.stop()
      else stage.start()
    }

    ;(async () => {
      try {
        const [{ createStage }, { loadScene }] = await Promise.all([import('./stage'), import('./scenes/glb')])
        const lite = window.matchMedia('(pointer: coarse)').matches || window.innerWidth < 768
        const build = await loadScene(example.id, { lite })
        if (disposed) {
          const { disposeTree } = await import('./scenes/types')
          disposeTree(build.root)
          build.sky?.dispose()
          for (const v of build.views) v.probe?.dispose()
          return
        }
        const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
        stage = createStage(canvas, build, {
          lite,
          reducedMotion,
          wheelZoom,
          onTourChange: setTouring,
          onPick: (p) => {
            if (p && typeof p.floor === 'number') setFloor(p.floor)
          },
          onHover: (p) => setHoverFloor(p && typeof p.floor === 'number' ? p.floor : null),
        })
        stageRef.current = stage
        const size = () => stage?.setSize(wrap.clientWidth, wrap.clientHeight)
        size()
        ro = new ResizeObserver(size)
        ro.observe(wrap)
        // só desenha enquanto o 3D está na tela e a aba está aberta
        io = new IntersectionObserver(([e]) => {
          if (e.isIntersecting && !document.hidden) stage?.start()
          else stage?.stop()
        })
        io.observe(wrap)
        document.addEventListener('visibilitychange', onVisibility)
        stage.renderOnce()
        setStatus('ready')
        onReadyRef.current?.()
        if (autoTour && !reducedMotion) stage.startTour()
      } catch {
        if (!disposed) setStatus('error')
      }
    })()

    return () => {
      disposed = true
      io?.disconnect()
      ro?.disconnect()
      document.removeEventListener('visibilitychange', onVisibility)
      stage?.dispose()
      stageRef.current = null
    }
  }, [example.id, wheelZoom, autoTour])

  // destaque do andar escolhido e do andar sob o mouse
  useEffect(() => {
    stageRef.current?.highlight((p) => (p.floor === floor ? 'active' : p.floor === hoverFloor ? 'hover' : null))
  }, [floor, hoverFloor, status])

  const goView = (i: number) => {
    setView(i)
    stageRef.current?.setView(i)
  }
  const toggleTour = () => {
    const st = stageRef.current
    if (!st) return
    if (st.touring) st.stopTour()
    else {
      st.startTour()
      setView(-1)
    }
  }

  const units = floor ? unitsOf(floor) : null
  // render do Blender da vista atual (<cena>-<vista>.webp), quando existe
  const viewName = view >= 0 ? SCENE_CONFIG[example.id].views[view] : undefined
  const shot = viewName ? example.images.find((im) => im.src.endsWith(`/${example.id}-${viewName}.webp`)) : undefined
  const renderShown = showRender && !!shot
  const btn =
    'inline-flex items-center gap-1.5 h-8 px-3 text-[11px] font-medium tracking-[0.12em] uppercase border transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400'

  return (
    <div className={`flex flex-col bg-[#0b0b0c] ${className || 'relative'}`}>
      <div ref={wrapRef} className="relative flex-1 min-h-0">
        <canvas
          ref={canvasRef}
          className="absolute inset-0 w-full h-full block outline-none"
          aria-label={copy.canvas(example.name)}
          role="img"
        />
        {status !== 'ready' && (
          <div className="absolute inset-0 flex items-center justify-center p-6 text-center text-sm text-white/70" aria-live="polite">
            {status === 'loading' ? (
              <span className="inline-flex items-center gap-3">
                <span className="h-4 w-4 rounded-full border-2 border-white/20 border-t-orange-500 animate-spin" aria-hidden="true" />
                {copy.loading}
              </span>
            ) : (
              copy.error
            )}
          </div>
        )}
        {renderShown && shot && (
          <figure className="absolute inset-0 m-0 bg-[#0b0b0c]">
            <img src={imageSrc(shot, locale)} alt={shot.alt[locale]} className="w-full h-full object-contain" />
            <figcaption className="absolute left-3 bottom-3 bg-black/70 border border-white/15 px-2 py-1 text-[10px] tracking-[0.18em] uppercase text-white/75">
              {copy.renderCaption}
            </figcaption>
          </figure>
        )}
        {status === 'ready' && !renderShown && (
          <div className="absolute right-3 top-3 flex flex-col gap-1.5">
            <button type="button" onClick={() => stageRef.current?.zoom(0.8)} aria-label={copy.zoomIn} className="h-9 w-9 grid place-items-center bg-black/60 border border-white/20 text-white hover:border-orange-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400">
              <Plus className="h-4 w-4" aria-hidden="true" />
            </button>
            <button type="button" onClick={() => stageRef.current?.zoom(1.25)} aria-label={copy.zoomOut} className="h-9 w-9 grid place-items-center bg-black/60 border border-white/20 text-white hover:border-orange-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400">
              <Minus className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        )}
        {example.unitPicker && status === 'ready' && (
          <div className="absolute left-3 top-3 w-[min(19rem,calc(100%-4.5rem))] bg-black/75 backdrop-blur-sm border border-white/15 p-3 text-white">
            <label className="flex items-center gap-2 text-[10px] tracking-[0.25em] uppercase text-white/60">
              <Building2 className="h-3.5 w-3.5 text-orange-500" aria-hidden="true" />
              <span className="sr-only">{copy.chooseFloor}</span>
              <select
                value={floor ?? ''}
                onChange={(e) => setFloor(e.target.value ? Number(e.target.value) : null)}
                className="flex-1 bg-transparent border border-white/20 px-2 py-1 text-xs tracking-normal normal-case text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
              >
                <option value="" className="bg-black">{copy.chooseFloor}</option>
                {Array.from({ length: PREDIO_FLOORS }, (_, i) => PREDIO_FLOORS - i).map((f) => (
                  <option key={f} value={f} className="bg-black">
                    {copy.floor} {f}
                  </option>
                ))}
              </select>
            </label>
            {units ? (
              <ul className="mt-3 grid grid-cols-2 gap-1.5" aria-live="polite">
                {units.map((u) => (
                  <li key={u.number} className={`border px-2 py-1.5 ${STATUS_STYLE[u.status]}`}>
                    <p className="text-xs font-semibold text-white">
                      {copy.unit} {u.number}
                    </p>
                    <p className="text-[11px] text-white/60">
                      {copy.bedrooms(u.bedrooms)} · {u.area} m²
                    </p>
                    <p className="text-[10px] font-medium tracking-[0.12em] uppercase mt-0.5">{copy.status[u.status]}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-xs text-white/55">{copy.pickFloor}</p>
            )}
          </div>
        )}
      </div>

      {status === 'ready' && (
        <div className="flex flex-wrap items-center gap-2 border-t border-white/10 bg-black px-3 py-2.5">
          <span className="sr-only">{copy.views}</span>
          {example.views.map((v, i) => (
            <button
              key={v.pt}
              type="button"
              onClick={() => goView(i)}
              aria-pressed={view === i}
              className={`${btn} ${view === i ? 'border-orange-500 bg-orange-500 text-black' : 'border-white/20 text-white/80 hover:border-white/50'}`}
            >
              {v[locale]}
            </button>
          ))}
          <button
            type="button"
            onClick={() => setShowRender((x) => !x)}
            disabled={!shot}
            aria-pressed={renderShown}
            title={shot ? copy.renderOn : copy.renderNone}
            className={`${btn} ml-auto disabled:opacity-35 disabled:cursor-not-allowed ${renderShown ? 'border-orange-500 text-orange-400' : 'border-white/20 text-white/80 enabled:hover:border-white/50'}`}
          >
            <ImageIcon className="h-3.5 w-3.5" aria-hidden="true" />
            {copy.render}
          </button>
          <button
            type="button"
            onClick={toggleTour}
            aria-pressed={touring}
            className={`${btn} ${touring ? 'border-orange-500 text-orange-400' : 'border-white/20 text-white/80 hover:border-white/50'}`}
          >
            {touring ? <Pause className="h-3.5 w-3.5" aria-hidden="true" /> : <Play className="h-3.5 w-3.5" aria-hidden="true" />}
            {touring ? copy.stopTour : copy.tour}
          </button>
          <p className="basis-full text-[11px] text-white/45 hidden sm:block">{copy.hint}</p>
        </div>
      )}
    </div>
  )
}
