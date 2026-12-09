/**
 * Monta a mensagem de orçamento da página de Arquitetura 3D. O formulário
 * não tem servidor: a mensagem vai para o WhatsApp (ou e-mail) da Lumen.
 */
export type ArchQuote = {
  name: string
  company?: string
  city?: string
  projectType: string
  size?: string
  services: string[]
  deadline?: string
  notes?: string
}

const LABELS = {
  pt: {
    hello: 'Olá, Lumen! Quero um orçamento de modelagem 3D.',
    name: 'Nome',
    company: 'Empresa',
    city: 'Cidade',
    projectType: 'Tipo de obra',
    size: 'Metragem',
    services: 'Serviços',
    deadline: 'Prazo',
    notes: 'Detalhes',
  },
  en: {
    hello: 'Hi, Lumen! I would like a quote for 3D modeling.',
    name: 'Name',
    company: 'Company',
    city: 'City',
    projectType: 'Project type',
    size: 'Size',
    services: 'Services',
    deadline: 'Timeline',
    notes: 'Details',
  },
} as const

/** limita cada campo para a URL do WhatsApp não estourar */
function clean(value: string | undefined, max: number): string {
  return (value ?? '').replace(/\s+/g, ' ').trim().slice(0, max)
}

export function buildArchQuoteMessage(q: ArchQuote, locale: 'pt' | 'en' = 'pt'): string {
  const L = LABELS[locale]
  const lines: string[] = [L.hello, '']
  const add = (label: string, value: string) => {
    if (value) lines.push(`${label}: ${value}`)
  }
  add(L.name, clean(q.name, 80))
  add(L.company, clean(q.company, 80))
  add(L.city, clean(q.city, 60))
  add(L.projectType, clean(q.projectType, 60))
  add(L.size, clean(q.size, 40))
  add(L.services, q.services.map((s) => clean(s, 60)).filter(Boolean).join(', '))
  add(L.deadline, clean(q.deadline, 40))
  const notes = (q.notes ?? '').trim().slice(0, 600)
  if (notes) lines.push('', `${L.notes}: ${notes}`)
  return lines.join('\n')
}
