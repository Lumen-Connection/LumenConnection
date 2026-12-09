import { ArrowLeft, ArrowRight, Check, Clapperboard, Globe, ImageIcon, LayoutGrid } from 'lucide-react'
import { CornerBrackets, SectionLabel } from '@/components/ui/corner-brackets'
import { ARCH_EXAMPLES } from '@/data/arquitetura-3d'
import { homePath } from '@/data/service-links'
import type { Locale } from '@/lib/i18n/translations'
import { ArchHero } from './ArchHero'
import { ExampleCard } from './ExampleCard'
import { QuoteForm } from './QuoteForm'

const COPY = {
  pt: {
    back: 'Voltar para a home',
    eyebrow: 'Arquitetura 3D',
    title: 'Mostre a obra antes do primeiro tijolo.',
    intro:
      'Renders, plantas humanizadas, tours em vídeo e sites com o modelo 3D que o cliente explora no navegador. Para construtoras, incorporadoras, imobiliárias e arquitetos que querem vender na planta com mais clareza.',
    ctaQuote: 'Pedir orçamento',
    ctaExamples: 'Ver exemplos',
    webEyebrow: 'Site 3D em Three.js',
    webTitle: 'O modelo acima roda no navegador. O seu empreendimento também pode.',
    webBody:
      'Este visualizador foi feito em Three.js, a mesma tecnologia que usamos nos sites de empreendimentos. O cliente gira a fachada, entra na sala, vê a planta e escolhe a unidade pelo celular, sem instalar nada.',
    webPoints: [
      'Abre no celular e no computador, sem aplicativo',
      'Leve: o 3D só carrega quando o visitante chega até ele',
      'Contato direto pelo WhatsApp e tabela de unidades no próprio modelo',
      'Usa os mesmos modelos dos renders e vídeos, sem retrabalho',
    ],
    webCta: 'Ver a escolha de unidade no Residencial Mirante',
    examplesEyebrow: 'Exemplos',
    examplesTitle: 'Exemplos demonstrativos',
    examplesIntro:
      'Quatro projetos fictícios criados pela Lumen Connection para mostrar o que entregamos. Todas as imagens saem do mesmo modelo que você abre em 3D.',
    examplesNote: 'Projetos demonstrativos, sem cliente real. Nomes e números são ilustrativos.',
    servicesEyebrow: 'Serviços',
    servicesTitle: 'Do render ao site do empreendimento',
    services: [
      {
        icon: 'image',
        title: 'Renders e plantas humanizadas',
        body: 'Imagens de fachada, áreas comuns e interiores, e plantas mobiliadas para folder, anúncio, stand de vendas e redes sociais.',
      },
      {
        icon: 'video',
        title: 'Vídeo e tour 3D',
        body: 'Animações de câmera pela obra, do voo sobre o terreno ao passeio pelos ambientes, para lançamento, redes e apresentações.',
      },
      {
        icon: 'web',
        title: 'Site 3D interativo',
        body: 'Site do empreendimento com o modelo em Three.js: o cliente gira, entra e explora no navegador, com contato direto pelo WhatsApp.',
      },
      {
        icon: 'units',
        title: 'Tour com escolha de unidade',
        body: 'O prédio vira o mapa de vendas: o cliente clica no andar e vê as unidades, a tipologia, a área e o que está disponível.',
      },
    ],
    stepsEyebrow: 'Como funciona',
    stepsTitle: 'Quatro etapas, do arquivo à entrega',
    steps: [
      { title: 'Você envia', body: 'Plantas, cortes e fachadas em PDF ou DWG, ou só um esboço com referências.' },
      { title: 'A gente modela', body: 'A obra em 3D, com materiais, paisagismo, mobiliário e entorno.' },
      { title: 'Você revisa', body: 'Rodadas de ajuste até ficar do jeito que vai ser vendido.' },
      { title: 'Entregamos', body: 'Imagens, vídeos e, se quiser, o site 3D publicado.' },
    ],
    quoteEyebrow: 'Orçamento',
    quoteTitle: 'Conte sobre a sua obra',
    quoteIntro:
      'Cada projeto tem um tamanho, então o orçamento é feito sob medida. Preencha o formulário: ele monta a mensagem e abre o WhatsApp da Lumen.',
  },
  en: {
    back: 'Back to home',
    eyebrow: 'Architectural 3D',
    title: 'Show the building before the first brick.',
    intro:
      'Renders, rendered floor plans, video tours and websites with a 3D model your clients explore in the browser. For builders, developers, real estate agencies and architects who want to sell off-plan with more clarity.',
    ctaQuote: 'Request a quote',
    ctaExamples: 'See examples',
    webEyebrow: '3D website in Three.js',
    webTitle: 'The model above runs in the browser. Your development can too.',
    webBody:
      'This viewer was built with Three.js, the same technology we use for development websites. Clients orbit the facade, step into the living room, check the floor plan and pick a unit on their phone, with nothing to install.',
    webPoints: [
      'Works on phones and computers, no app needed',
      'Lightweight: the 3D only loads when the visitor reaches it',
      'Direct WhatsApp contact and a unit table inside the model',
      'Reuses the same models as the renders and videos',
    ],
    webCta: 'Try unit selection at Residencial Mirante',
    examplesEyebrow: 'Examples',
    examplesTitle: 'Demo projects',
    examplesIntro:
      'Four fictional projects created by Lumen Connection to show what we deliver. Every image comes from the same model you can open in 3D.',
    examplesNote: 'Demo projects with no real client. Names and figures are illustrative.',
    servicesEyebrow: 'Services',
    servicesTitle: 'From renders to the development website',
    services: [
      {
        icon: 'image',
        title: 'Renders and rendered floor plans',
        body: 'Images of facades, common areas and interiors, plus furnished floor plans for brochures, ads, sales stands and social media.',
      },
      {
        icon: 'video',
        title: '3D video and tour',
        body: 'Camera animations through the project, from a flyover of the site to a walk through the rooms, for launches, social media and pitches.',
      },
      {
        icon: 'web',
        title: 'Interactive 3D website',
        body: 'A development website with the model in Three.js: clients orbit, step inside and explore in the browser, with direct WhatsApp contact.',
      },
      {
        icon: 'units',
        title: 'Tour with unit selection',
        body: 'The tower becomes the sales map: clients click a floor and see its units, layouts, areas and availability.',
      },
    ],
    stepsEyebrow: 'How it works',
    stepsTitle: 'Four steps, from files to delivery',
    steps: [
      { title: 'You send', body: 'Plans, sections and elevations in PDF or DWG, or just a sketch with references.' },
      { title: 'We model', body: 'The project in 3D, with materials, landscaping, furniture and surroundings.' },
      { title: 'You review', body: 'Rounds of changes until it looks the way it will be sold.' },
      { title: 'We deliver', body: 'Images, videos and, if you want, the 3D website online.' },
    ],
    quoteEyebrow: 'Quote',
    quoteTitle: 'Tell us about your project',
    quoteIntro:
      'Every project is a different size, so each quote is tailored. Fill in the form: it writes the message and opens Lumen’s WhatsApp.',
  },
} as const

const ICONS = { image: ImageIcon, video: Clapperboard, web: Globe, units: LayoutGrid } as const

export function ArquiteturaPageContent({ locale }: { locale: Locale }) {
  const copy = COPY[locale]
  const [casa] = ARCH_EXAMPLES

  return (
    <div className="pt-28 sm:pt-32 pb-24">
      {/* Abertura */}
      <section className="px-4 sm:px-6">
        <div className="max-w-7xl mx-auto">
          <a
            href={homePath(locale)}
            className="inline-flex items-center gap-2 text-xs tracking-[0.2em] uppercase text-white/55 hover:text-white transition-colors mb-8"
          >
            <ArrowLeft className="w-3.5 h-3.5" aria-hidden="true" />
            {copy.back}
          </a>
          <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] lg:items-end mb-8 sm:mb-10">
            <div>
              <SectionLabel color="#f97316" className="mb-5">{copy.eyebrow}</SectionLabel>
              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-white leading-[1.05]">{copy.title}</h1>
            </div>
            <div>
              <p className="text-base sm:text-lg text-white/70 leading-relaxed">{copy.intro}</p>
              <div className="mt-6 flex flex-wrap gap-3">
                <a
                  href="#orcamento"
                  className="inline-flex items-center gap-2 h-12 px-6 bg-orange-500 text-black text-xs font-semibold tracking-[0.2em] uppercase hover:bg-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
                >
                  {copy.ctaQuote}
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </a>
                <a
                  href="#exemplos"
                  className="inline-flex items-center gap-2 h-12 px-6 border border-white/30 text-white text-xs font-semibold tracking-[0.2em] uppercase hover:border-orange-500 hover:text-orange-400 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
                >
                  {copy.ctaExamples}
                </a>
              </div>
            </div>
          </div>
          <ArchHero example={casa} locale={locale} />
        </div>
      </section>

      {/* Destaque do site em Three.js */}
      <section className="px-4 sm:px-6 mt-16 sm:mt-24">
        <div className="relative max-w-7xl mx-auto grid gap-8 lg:grid-cols-2 border border-white/15 bg-white/[0.02] p-6 sm:p-10">
          <CornerBrackets color="rgba(249,115,22,0.6)" size={12} inset={-6} />
          <div>
            <p className="text-[10px] font-medium tracking-[0.3em] uppercase text-orange-500 mb-3">{copy.webEyebrow}</p>
            <h2 className="text-2xl sm:text-3xl font-bold tracking-tight text-white mb-4">{copy.webTitle}</h2>
            <p className="text-sm sm:text-base text-white/70 leading-relaxed">{copy.webBody}</p>
          </div>
          <div className="flex flex-col justify-center">
            <ul className="space-y-3">
              {copy.webPoints.map((p) => (
                <li key={p} className="flex items-start gap-3 text-sm sm:text-base text-white/85">
                  <Check className="mt-0.5 h-5 w-5 shrink-0 text-orange-500" aria-hidden="true" />
                  {p}
                </li>
              ))}
            </ul>
            <a
              href="#predio"
              className="mt-6 inline-flex items-center gap-2 text-xs font-medium tracking-[0.2em] uppercase text-white hover:text-orange-400 transition-colors"
            >
              {copy.webCta}
              <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
            </a>
          </div>
        </div>
      </section>

      {/* Exemplos */}
      <section id="exemplos" className="px-4 sm:px-6 mt-20 sm:mt-28 scroll-mt-24">
        <div className="max-w-7xl mx-auto">
          <SectionLabel className="mb-5">{copy.examplesEyebrow}</SectionLabel>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-white mb-4">{copy.examplesTitle}</h2>
          <p className="max-w-3xl text-sm sm:text-base text-white/70 leading-relaxed mb-10">{copy.examplesIntro}</p>
          <div className="grid gap-10 lg:grid-cols-2">
            {ARCH_EXAMPLES.map((ex) => (
              <div key={ex.id} id={ex.id} className="scroll-mt-24 flex">
                <ExampleCard example={ex} locale={locale} />
              </div>
            ))}
          </div>
          <p className="mt-8 text-xs text-white/45">{copy.examplesNote}</p>
        </div>
      </section>

      {/* Serviços */}
      <section className="px-4 sm:px-6 mt-20 sm:mt-28">
        <div className="max-w-7xl mx-auto">
          <SectionLabel className="mb-5">{copy.servicesEyebrow}</SectionLabel>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-white mb-10">{copy.servicesTitle}</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {copy.services.map((s) => {
              const Icon = ICONS[s.icon]
              return (
                <div key={s.title} className="border border-white/15 bg-white/[0.02] p-6">
                  <Icon className="h-6 w-6 text-orange-500 mb-4" aria-hidden="true" />
                  <h3 className="text-lg font-semibold text-white mb-2">{s.title}</h3>
                  <p className="text-sm text-white/65 leading-relaxed">{s.body}</p>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Como funciona */}
      <section className="px-4 sm:px-6 mt-20 sm:mt-28">
        <div className="max-w-7xl mx-auto">
          <SectionLabel className="mb-5">{copy.stepsEyebrow}</SectionLabel>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-white mb-10">{copy.stepsTitle}</h2>
          <ol className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {copy.steps.map((s, i) => (
              <li key={s.title} className="border-t border-white/20 pt-5">
                <span className="block text-4xl font-bold text-orange-500/90 mb-3 tabular-nums">{String(i + 1).padStart(2, '0')}</span>
                <h3 className="text-lg font-semibold text-white mb-1.5">{s.title}</h3>
                <p className="text-sm text-white/65 leading-relaxed">{s.body}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Orçamento */}
      <section id="orcamento" className="px-4 sm:px-6 mt-20 sm:mt-28 scroll-mt-24">
        <div className="relative max-w-4xl mx-auto border border-white/15 bg-white/[0.02] p-6 sm:p-10">
          <CornerBrackets color="rgba(255,255,255,0.38)" size={12} inset={-6} />
          <p className="text-[10px] font-medium tracking-[0.3em] uppercase text-orange-500 mb-3">{copy.quoteEyebrow}</p>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-white mb-3">{copy.quoteTitle}</h2>
          <p className="text-sm sm:text-base text-white/70 leading-relaxed mb-8">{copy.quoteIntro}</p>
          <QuoteForm locale={locale} />
        </div>
      </section>
    </div>
  )
}
