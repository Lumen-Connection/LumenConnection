'use client'

import { ArrowRight } from 'lucide-react'
import { AppLattice } from '@/components/downloads/AppLattice'
import { CornerBrackets } from '@/components/ui/corner-brackets'
import { lumenApps } from '@/data/apps'
import { downloadsPath } from '@/data/service-links'
import { useLocale } from '@/lib/i18n/LocaleContext'

const COPY = {
  pt: {
    title: 'Use os apps que a gente faz.',
    body: 'Volumen, Lumen Sync, Lumen Chat e Zum: gratuitos e de código aberto, para Windows, Linux e Android.',
    cta: 'Baixar os apps',
  },
  en: {
    title: 'Use the apps we make.',
    body: 'Volumen, Lumen Sync, Lumen Chat and Zum: free and open source, for Windows, Linux and Android.',
    cta: 'Download the apps',
  },
} as const

/** Chamada para /downloads no fim da seção de projetos da home. */
export function DownloadsTeaser() {
  const { locale } = useLocale()
  const copy = COPY[locale]

  return (
    <a
      href={downloadsPath(locale)}
      className="group relative mt-12 sm:mt-16 max-w-6xl mx-auto grid md:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)] border border-white/15 bg-white/[0.02] hover:border-white/35 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
    >
      <CornerBrackets color="rgba(255,255,255,0.38)" size={12} inset={-6} />
      <div className="flex items-center justify-center p-6 bg-black border-b md:border-b-0 md:border-r border-white/10">
        <AppLattice apps={lumenApps.filter((app) => app.slug !== 'orbit')} className="w-52 sm:w-60" />
      </div>
      <div className="flex flex-col justify-center gap-3 p-6 sm:p-8">
        <h3 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">{copy.title}</h3>
        <p className="text-sm text-white/70 leading-relaxed">{copy.body}</p>
        <span className="mt-2 inline-flex items-center gap-2 text-xs font-medium tracking-[0.2em] uppercase text-white group-hover:text-orange-400 transition-colors">
          {copy.cta}
          <ArrowRight aria-hidden="true" className="w-3.5 h-3.5 transition-transform group-hover:translate-x-1" />
        </span>
      </div>
    </a>
  )
}
