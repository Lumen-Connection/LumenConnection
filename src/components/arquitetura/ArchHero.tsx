'use client'

import { useEffect, useRef, useState } from 'react'
import dynamic from 'next/dynamic'
import Image from 'next/image'
import { Box } from 'lucide-react'
import type { ArchExample } from '@/data/arquitetura-3d'
import type { Locale } from '@/lib/i18n/translations'

const Viewer3D = dynamic(() => import('./Viewer3D'), { ssr: false })

const COPY = {
  pt: { open: 'Explorar em 3D', badge: 'Projeto demonstrativo' },
  en: { open: 'Explore in 3D', badge: 'Demo project' },
} as const

type NavigatorWithConnection = Navigator & { connection?: { saveData?: boolean } }

/**
 * Abertura com o modelo da casa. A imagem aparece primeiro; o Three.js só
 * carrega quando o 3D entra na tela, no computador, ou com um toque no celular.
 */
export function ArchHero({ example, locale }: { example: ArchExample; locale: Locale }) {
  const copy = COPY[locale]
  const ref = useRef<HTMLDivElement>(null)
  const [active, setActive] = useState(false)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    const desktop = window.matchMedia('(pointer: fine) and (min-width: 1024px)').matches
    const saveData = (navigator as NavigatorWithConnection).connection?.saveData === true
    if (!desktop || saveData) return
    let idle = 0
    let timer: ReturnType<typeof setTimeout> | undefined
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return
      io.disconnect()
      const start = () => setActive(true)
      if (typeof window.requestIdleCallback === 'function') idle = window.requestIdleCallback(start, { timeout: 2500 })
      else timer = setTimeout(start, 800)
    })
    io.observe(el)
    return () => {
      io.disconnect()
      if (idle) window.cancelIdleCallback(idle)
      clearTimeout(timer)
    }
  }, [])

  return (
    <div ref={ref} className="relative h-[62vh] min-h-[22rem] max-h-[46rem] lg:h-[70vh] border border-white/15 bg-[#0b0b0c] overflow-hidden">
      <Image
        src={example.images[0].src}
        alt={example.images[0].alt[locale]}
        fill
        priority
        sizes="(min-width: 1280px) 80rem, 100vw"
        className={`object-cover transition-opacity duration-700 ${ready ? 'opacity-0' : 'opacity-100'}`}
      />
      {active ? (
        <Viewer3D example={example} locale={locale} onReady={() => setReady(true)} className="absolute inset-0" />
      ) : (
        <div className="absolute inset-0 flex items-end justify-center p-6 bg-gradient-to-t from-black/70 via-black/10 to-transparent">
          <button
            type="button"
            onClick={() => setActive(true)}
            className="inline-flex items-center gap-2 h-12 px-6 bg-orange-500 text-black text-xs font-semibold tracking-[0.2em] uppercase hover:bg-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
          >
            <Box className="h-4 w-4" aria-hidden="true" />
            {copy.open}
          </button>
        </div>
      )}
      <p className="pointer-events-none absolute left-3 top-3 text-[10px] tracking-[0.25em] uppercase text-white/80 bg-black/55 px-2.5 py-1.5">
        {copy.badge} · {example.name}
      </p>
    </div>
  )
}
