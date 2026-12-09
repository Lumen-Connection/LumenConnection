'use client'

import { useState, type FormEvent } from 'react'
import { Mail, MessageCircle } from 'lucide-react'
import { buildArchQuoteMessage } from '@/lib/arquitetura-quote'
import { CONTACT, buildMailtoUrl, buildWhatsAppUrl } from '@/lib/contact'
import type { Locale } from '@/lib/i18n/translations'

const COPY = {
  pt: {
    name: 'Seu nome',
    company: 'Empresa (opcional)',
    city: 'Cidade da obra',
    type: 'Tipo de obra',
    types: ['Casa / sobrado', 'Apartamento / lançamento', 'Prédio residencial', 'Comercial / galpão', 'Outro'],
    size: 'Metragem ou nº de andares',
    sizePh: 'Ex.: 180 m², 12 andares',
    services: 'O que você precisa',
    serviceList: ['Renders e plantas humanizadas', 'Vídeo e tour 3D', 'Site 3D interativo', 'Tour com escolha de unidade'],
    deadline: 'Prazo',
    deadlines: ['Até 30 dias', '1 a 3 meses', 'Mais de 3 meses', 'Ainda não sei'],
    notes: 'Conte mais (opcional)',
    notesPh: 'Fase da obra, se já tem planta, onde vai usar as imagens…',
    submit: 'Enviar pelo WhatsApp',
    email: 'Enviar por e-mail',
    required: 'Preencha seu nome e o tipo de obra.',
    subject: 'Orçamento de modelagem 3D',
    privacy: 'Os dados só saem do seu navegador quando você envia a mensagem no WhatsApp ou no e-mail.',
  },
  en: {
    name: 'Your name',
    company: 'Company (optional)',
    city: 'Project city',
    type: 'Project type',
    types: ['House', 'Apartment / launch', 'Residential tower', 'Commercial / warehouse', 'Other'],
    size: 'Size or number of floors',
    sizePh: 'E.g. 180 m², 12 floors',
    services: 'What you need',
    serviceList: ['Renders and rendered floor plans', '3D video and tour', 'Interactive 3D website', 'Tour with unit selection'],
    deadline: 'Timeline',
    deadlines: ['Within 30 days', '1 to 3 months', 'More than 3 months', 'Not sure yet'],
    notes: 'Tell us more (optional)',
    notesPh: 'Project stage, whether you have plans, where the images will be used…',
    submit: 'Send via WhatsApp',
    email: 'Send by email',
    required: 'Please fill in your name and the project type.',
    subject: '3D modeling quote',
    privacy: 'Your data only leaves your browser when you send the message on WhatsApp or by email.',
  },
} as const

const field =
  'w-full bg-white/[0.03] border border-white/20 px-3 py-2.5 text-sm text-white placeholder:text-white/35 focus-visible:outline-none focus-visible:border-orange-500 focus-visible:ring-1 focus-visible:ring-orange-500'
const label = 'block text-[11px] font-medium tracking-[0.18em] uppercase text-white/60 mb-1.5'

/** Formulário de orçamento: monta a mensagem e abre o WhatsApp ou o e-mail. */
export function QuoteForm({ locale }: { locale: Locale }) {
  const copy = COPY[locale]
  const [error, setError] = useState(false)

  const read = (form: HTMLFormElement) => {
    const d = new FormData(form)
    const name = String(d.get('name') ?? '').trim()
    const projectType = String(d.get('projectType') ?? '')
    if (!name || !projectType) return null
    return buildArchQuoteMessage(
      {
        name,
        company: String(d.get('company') ?? ''),
        city: String(d.get('city') ?? ''),
        projectType,
        size: String(d.get('size') ?? ''),
        services: d.getAll('services').map(String),
        deadline: String(d.get('deadline') ?? ''),
        notes: String(d.get('notes') ?? ''),
      },
      locale,
    )
  }

  const send = (form: HTMLFormElement, via: 'whatsapp' | 'email') => {
    const msg = read(form)
    if (!msg) {
      setError(true)
      form.reportValidity()
      return
    }
    setError(false)
    if (via === 'whatsapp') window.open(buildWhatsAppUrl(msg), '_blank', 'noopener,noreferrer')
    else window.location.href = buildMailtoUrl(copy.subject, msg)
  }

  const onSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    send(e.currentTarget, 'whatsapp')
  }

  return (
    <form onSubmit={onSubmit} noValidate className="grid gap-5 sm:grid-cols-2">
      <div>
        <label htmlFor="q-name" className={label}>{copy.name} *</label>
        <input id="q-name" name="name" required autoComplete="name" maxLength={80} className={field} />
      </div>
      <div>
        <label htmlFor="q-company" className={label}>{copy.company}</label>
        <input id="q-company" name="company" autoComplete="organization" maxLength={80} className={field} />
      </div>
      <div>
        <label htmlFor="q-type" className={label}>{copy.type} *</label>
        <select id="q-type" name="projectType" required defaultValue="" className={field}>
          <option value="" disabled className="bg-black">—</option>
          {copy.types.map((t) => (
            <option key={t} value={t} className="bg-black">{t}</option>
          ))}
        </select>
      </div>
      <div>
        <label htmlFor="q-size" className={label}>{copy.size}</label>
        <input id="q-size" name="size" maxLength={40} placeholder={copy.sizePh} className={field} />
      </div>
      <div>
        <label htmlFor="q-city" className={label}>{copy.city}</label>
        <input id="q-city" name="city" autoComplete="address-level2" maxLength={60} className={field} />
      </div>
      <div>
        <label htmlFor="q-deadline" className={label}>{copy.deadline}</label>
        <select id="q-deadline" name="deadline" defaultValue="" className={field}>
          <option value="" className="bg-black">—</option>
          {copy.deadlines.map((t) => (
            <option key={t} value={t} className="bg-black">{t}</option>
          ))}
        </select>
      </div>
      <fieldset className="sm:col-span-2">
        <legend className={label}>{copy.services}</legend>
        <div className="grid gap-2 sm:grid-cols-2">
          {copy.serviceList.map((s) => (
            <label key={s} className="flex items-center gap-3 border border-white/15 px-3 py-2.5 text-sm text-white/85 cursor-pointer hover:border-white/35 has-[:checked]:border-orange-500 has-[:checked]:bg-orange-500/10">
              <input type="checkbox" name="services" value={s} className="h-4 w-4 accent-orange-500" />
              {s}
            </label>
          ))}
        </div>
      </fieldset>
      <div className="sm:col-span-2">
        <label htmlFor="q-notes" className={label}>{copy.notes}</label>
        <textarea id="q-notes" name="notes" rows={4} maxLength={600} placeholder={copy.notesPh} className={field} />
      </div>
      {error && (
        <p role="alert" className="sm:col-span-2 text-sm text-orange-300">{copy.required}</p>
      )}
      <div className="sm:col-span-2 flex flex-wrap items-center gap-3">
        <button
          type="submit"
          className="inline-flex items-center gap-2 h-12 px-6 bg-orange-500 text-black text-xs font-semibold tracking-[0.2em] uppercase hover:bg-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
        >
          <MessageCircle className="h-4 w-4" aria-hidden="true" />
          {copy.submit}
        </button>
        <button
          type="button"
          onClick={(e) => send(e.currentTarget.form as HTMLFormElement, 'email')}
          className="inline-flex items-center gap-2 h-12 px-5 border border-white/30 text-white text-xs font-semibold tracking-[0.2em] uppercase hover:border-orange-500 hover:text-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
        >
          <Mail className="h-4 w-4" aria-hidden="true" />
          {copy.email}
        </button>
        <span className="text-xs text-white/45">{CONTACT.phoneDisplay} · {CONTACT.email}</span>
      </div>
      <p className="sm:col-span-2 text-xs text-white/40">{copy.privacy}</p>
    </form>
  )
}
