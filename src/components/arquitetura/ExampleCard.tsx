'use client'

import { useState } from 'react'
import dynamic from 'next/dynamic'
import Image from 'next/image'
import { Box, Check, X } from 'lucide-react'
import * as DialogPrimitive from '@radix-ui/react-dialog'
import { CornerBrackets } from '@/components/ui/corner-brackets'
import { imageSrc, type ArchExample } from '@/data/arquitetura-3d'
import type { Locale } from '@/lib/i18n/translations'

const Viewer3D = dynamic(() => import('./Viewer3D'), { ssr: false })

const COPY = {
  pt: { open: 'Explorar em 3D', badge: 'Projeto demonstrativo', close: 'Fechar', image: 'Ver imagem' },
  en: { open: 'Explore in 3D', badge: 'Demo project', close: 'Close', image: 'Show image' },
} as const

/** Card de um exemplo: renders com miniaturas e o 3D em tela cheia. */
export function ExampleCard({ example, locale, priority = false }: { example: ArchExample; locale: Locale; priority?: boolean }) {
  const copy = COPY[locale]
  const [shown, setShown] = useState(0)
  const [open, setOpen] = useState(false)
  const current = example.images[shown]

  return (
    <article className="relative border border-white/15 bg-white/[0.02] flex flex-col">
      <CornerBrackets color="rgba(255,255,255,0.38)" size={12} inset={-6} />
      <div className="relative aspect-[16/10] bg-[#e9e6e0] overflow-hidden border-b border-white/10">
        <Image
          key={current.src}
          src={imageSrc(current, locale)}
          alt={current.alt[locale]}
          fill
          priority={priority}
          sizes="(min-width: 1024px) 36rem, 100vw"
          className="object-cover"
        />
        <span className="absolute left-3 top-3 text-[10px] tracking-[0.25em] uppercase text-white bg-black/65 px-2.5 py-1.5">
          {copy.badge}
        </span>
      </div>
      <div className="grid grid-cols-4 gap-1.5 p-1.5 border-b border-white/10">
        {example.images.map((im, i) => (
          <button
            key={im.src}
            type="button"
            onClick={() => setShown(i)}
            aria-label={`${copy.image}: ${im.alt[locale]}`}
            aria-pressed={shown === i}
            className={`relative aspect-[16/10] overflow-hidden border transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400 ${shown === i ? 'border-orange-500' : 'border-transparent opacity-70 hover:opacity-100'}`}
          >
            <Image src={imageSrc(im, locale)} alt="" fill sizes="9rem" className="object-cover" />
          </button>
        ))}
      </div>

      <div className="flex flex-1 flex-col p-6 sm:p-7">
        <p className="text-[10px] font-medium tracking-[0.3em] uppercase text-orange-500 mb-2">{example.type[locale]}</p>
        <h3 className="text-2xl sm:text-3xl font-bold tracking-tight text-white mb-3">{example.name}</h3>
        <p className="text-sm text-white/70 leading-relaxed">{example.description[locale]}</p>
        <ul className="mt-4 space-y-1.5">
          {example.specs.map((s) => (
            <li key={s.pt} className="flex items-start gap-2 text-sm text-white/80">
              <Check className="mt-0.5 h-4 w-4 shrink-0 text-orange-500" aria-hidden="true" />
              {s[locale]}
            </li>
          ))}
        </ul>

        <DialogPrimitive.Root open={open} onOpenChange={setOpen}>
          <DialogPrimitive.Trigger asChild>
            <button
              type="button"
              className="mt-6 self-start inline-flex items-center gap-2 h-11 px-5 border border-white/30 text-white text-xs font-semibold tracking-[0.2em] uppercase hover:border-orange-500 hover:text-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
            >
              <Box className="h-4 w-4" aria-hidden="true" />
              {copy.open}
            </button>
          </DialogPrimitive.Trigger>
          <DialogPrimitive.Portal>
            <DialogPrimitive.Overlay className="fixed inset-0 z-[90] bg-black/85 backdrop-blur-sm" />
            <DialogPrimitive.Content
              className="fixed inset-0 z-[91] flex flex-col p-0 sm:p-6 focus:outline-none"
              aria-describedby={undefined}
            >
              <div className="relative mx-auto flex h-full w-full max-w-7xl flex-col border border-white/15 bg-black">
                <div className="flex items-center gap-3 border-b border-white/10 px-4 py-3">
                  <DialogPrimitive.Title className="text-sm sm:text-base font-semibold text-white">
                    {example.name}
                    <span className="ml-2 text-[10px] font-medium tracking-[0.25em] uppercase text-white/50">{copy.badge}</span>
                  </DialogPrimitive.Title>
                  <DialogPrimitive.Close
                    aria-label={copy.close}
                    className="ml-auto h-9 w-9 grid place-items-center border border-white/20 text-white hover:border-orange-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
                  >
                    <X className="h-4 w-4" aria-hidden="true" />
                  </DialogPrimitive.Close>
                </div>
                {open && <Viewer3D example={example} locale={locale} wheelZoom className="relative flex-1 min-h-0" />}
              </div>
            </DialogPrimitive.Content>
          </DialogPrimitive.Portal>
        </DialogPrimitive.Root>
      </div>
    </article>
  )
}
