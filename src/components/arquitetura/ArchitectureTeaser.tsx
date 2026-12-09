'use client'

import Image from 'next/image'
import { ArrowRight } from 'lucide-react'
import { CornerBrackets } from '@/components/ui/corner-brackets'
import { architecturePath } from '@/data/service-links'
import { useLocale } from '@/lib/i18n/LocaleContext'

const COPY = {
  pt: {
    eyebrow: 'Arquitetura 3D',
    title: 'Maquetes 3D para construtoras e incorporadoras.',
    body: 'Casa, apartamento decorado, prédio com escolha de unidade e galpão: renders realistas e modelos que o cliente gira no navegador, sem instalar nada.',
    cta: 'Ver exemplos',
    alt: 'Render da Casa Jacarandá vista do quintal, com piscina e deck',
  },
  en: {
    eyebrow: 'Architecture 3D',
    title: '3D models for builders and developers.',
    body: 'House, show apartment, tower with a unit picker and warehouse: realistic renders and models your clients can spin in the browser, nothing to install.',
    cta: 'See examples',
    alt: 'Render of Casa Jacarandá seen from the garden, with pool and deck',
  },
} as const

/** Chamada para /arquitetura-3d na categoria Modelagem 3D do portfólio. */
export function ArchitectureTeaser() {
  const { locale } = useLocale()
  const copy = COPY[locale]

  return (
    <a
      href={architecturePath(locale)}
      className="group relative mt-12 sm:mt-16 max-w-6xl mx-auto grid md:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)] border border-white/15 bg-white/[0.02] hover:border-white/35 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
    >
      <CornerBrackets color="rgba(255,255,255,0.38)" size={12} inset={-6} />
      <div className="relative aspect-[16/10] md:aspect-auto md:min-h-[16rem] overflow-hidden border-b md:border-b-0 md:border-r border-white/10">
        <Image
          src="/images/arquitetura-3d/casa-quintal.webp"
          alt={copy.alt}
          fill
          sizes="(min-width: 768px) 40rem, 100vw"
          className="object-cover transition-transform duration-700 group-hover:scale-[1.03]"
        />
      </div>
      <div className="flex flex-col justify-center gap-3 p-6 sm:p-8">
        <p className="text-[10px] font-medium tracking-[0.3em] uppercase text-orange-500">{copy.eyebrow}</p>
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
