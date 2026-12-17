import { useRef, useState, useEffect, useCallback, memo } from 'react'
import { createPortal } from 'react-dom'
import Image from 'next/image'
import { m, AnimatePresence, useScroll, useTransform, useMotionTemplate } from 'framer-motion'
import { ArrowRight, ArrowLeft, ExternalLink, Download, Code2, Images, ZoomIn, History, Play } from 'lucide-react'
import { categories, categoryTranslationKey, sectionProjects as projects, ProjectItem } from '@/app/portfolioData'
import { CornerBrackets, SectionLabel } from '@/components/ui/corner-brackets'
import dynamic from 'next/dynamic'
import { hasMedia, isVideoSource } from '@/lib/media'
import { LazyVideo } from '@/components/media/LazyVideo'
import { DownloadsTeaser } from '@/components/downloads/DownloadsTeaser'
import { ModsTeaser } from '@/components/mods/ModsTeaser'
import { ArchitectureTeaser } from '@/components/arquitetura/ArchitectureTeaser'
import { sanitizeUrl } from '@/lib/url'

const DesktopOnlyModal = dynamic(
  () => import('@/components/DesktopOnlyModal').then((mod) => mod.DesktopOnlyModal),
  { ssr: false },
)
const GalleryModal = dynamic(
  () => import('@/components/GalleryModal').then((mod) => mod.GalleryModal),
  { ssr: false },
)
const TimelineModal = dynamic(
  () => import('@/components/TimelineModal').then((mod) => mod.TimelineModal),
  { ssr: false },
)
const VideoModal = dynamic(
  () => import('@/components/VideoModal').then((mod) => mod.VideoModal),
  { ssr: false },
)
import { useTranslation } from '@/lib/i18n/LocaleContext'
import { tField } from '@/lib/i18n/tField'
import type { TranslationKey } from '@/lib/i18n/translations'

function isMobileDevice(): boolean {
  if (typeof navigator === 'undefined') return false
  const ua = navigator.userAgent
  const iPadOS = navigator.platform === 'MacIntel' && (navigator as unknown as { maxTouchPoints?: number }).maxTouchPoints! > 1
  return /Android|iPhone|iPod|iPad|webOS|BlackBerry|IEMobile|Opera Mini/i.test(ua) || iPadOS
}

const DEFAULT_BANNER = '/videos/banners/video-banner.webm'

/**
 * Na aba "Todos" de um serviço, uma subcategoria com muitos itens (ex.: os
 * Shorts do Next Station) mostra só os primeiros e um card "ver todos" que
 * abre o filtro dela, para não lotar a grade.
 */
const ALL_VIEW_GROUP_LIMIT = 2

type GridEntry =
  | { kind: 'item'; item: ProjectItem }
  | { kind: 'more'; subcategory: string; hidden: number; total: number; preview: string }

const MoreItemsCard = memo(function MoreItemsCard({ label, hidden, total, preview, color, index, onClick }: {
  label: string
  hidden: number
  total: number
  preview: string
  color: string
  index: number
  onClick: () => void
}) {
  const { t } = useTranslation()
  return (
    <m.button
      type="button"
      onClick={onClick}
      className="relative overflow-hidden group h-[240px] sm:h-[260px] md:h-[280px] w-full border border-dashed border-white/20 hover:border-white/40 transition-colors text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.5, delay: index * 0.08 }}
      aria-label={`${t('projects.seeAll')} · ${label} (${total})`}
    >
      {hasMedia(preview) && !isVideoSource(preview) && (
        <Image
          src={preview}
          alt=""
          aria-hidden="true"
          fill
          sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
          className="object-cover opacity-25 blur-[2px] transition-all duration-500 group-hover:opacity-35 group-hover:scale-105"
        />
      )}
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/70 to-black/40" />
      <div className="relative z-10 h-full flex flex-col items-center justify-center text-center p-5">
        <span className="text-5xl sm:text-6xl font-bold leading-none tracking-tight" style={{ color }}>
          +{hidden}
        </span>
        <span className="mt-2 text-[10px] font-medium tracking-[0.25em] uppercase text-white/70">
          {t('projects.moreIn')} {label}
        </span>
        <span className="relative mt-5 inline-flex items-center gap-1.5 px-3 py-1.5 border border-white/20 text-white text-[10px] font-semibold tracking-[0.18em] uppercase group-hover:bg-white group-hover:text-black transition-colors">
          <CornerBrackets />
          {t('projects.seeAll')} · {total}
          <ArrowRight aria-hidden="true" className="w-3 h-3 transition-transform group-hover:translate-x-1" />
        </span>
      </div>
    </m.button>
  )
})

const ProjectCard = memo(function ProjectCard({ project, index, onSaibaMais }: {
  project: typeof projects[0]
  index: number
  onSaibaMais: () => void
}) {
  const { t, locale } = useTranslation()
  const title = tField(project, 'title', locale)
  const description = tField(project, 'description', locale)
  const category = tField(project, 'category', locale)
  const hasValidBanner = hasMedia(project.bannerImage) && !project.bannerImage.startsWith('/api/placeholder')
  const mediaSrc = hasValidBanner ? project.bannerImage : project.image
  const bannerIsVideo = isVideoSource(mediaSrc)

  return (
    <m.div
      className="relative overflow-hidden cursor-pointer group h-[300px] sm:h-[340px] md:h-[380px] w-full border border-white/10 hover:border-white/25 transition-colors"
      initial={{ opacity: 0, y: 50 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
    >
      {bannerIsVideo ? (
        <LazyVideo
          aria-label={`Demonstração visual de ${project.title}`}
          className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          src={mediaSrc}
        />
      ) : (
        <Image
          src={mediaSrc}
          alt={project.title}
          fill
          sizes="(max-width: 768px) 50vw, (max-width: 1024px) 33vw, 25vw"
          className="object-cover transition-transform duration-500 group-hover:scale-105"
        />
      )}
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/60 to-transparent opacity-85 group-hover:opacity-95 transition-opacity" />
      <div className="relative z-10 h-full flex flex-col justify-end p-5">
        <div className="mb-3 flex items-center gap-2">
          <span className="h-px w-6" style={{ backgroundColor: project.color }} />
          <span
            className="text-[10px] font-medium tracking-[0.25em] uppercase"
            style={{ color: project.color }}
          >
            {category}
          </span>
        </div>
        <div className="mb-4">
          <h3 className="text-lg font-semibold mb-1.5 leading-tight tracking-tight text-white">
            {title}
          </h3>
          <p className="text-white/90 text-xs line-clamp-2 leading-relaxed">
            {description}
          </p>
        </div>
        <m.button
          type="button"
          className="relative w-full py-2.5 border border-white/20 text-xs font-medium tracking-wide flex items-center justify-center gap-2 text-white group-hover:bg-white group-hover:text-black group-hover:border-white transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
          whileTap={{ scale: 0.98 }}
          onClick={onSaibaMais}
          aria-label={`${t('item.learnMoreAria')} ${title}`}
        >
          <CornerBrackets />
          {t('item.learnMore')} <ArrowRight aria-hidden="true" className="w-3 h-3 transition-transform group-hover:translate-x-1" />
        </m.button>
      </div>
    </m.div>
  )
})

const ItemCard = memo(function ItemCard({ item, index }: { item: ProjectItem; index: number }) {
  const { t, locale } = useTranslation()
  const itemTitle = tField(item, 'title', locale)
  const itemDescription = tField(item, 'description', locale)
  const itemHasMedia = hasMedia(item.image)
  const isVideo = isVideoSource(item.image)
  const isContain = item.imageFit === 'contain'
  const [showDesktopWarn, setShowDesktopWarn] = useState(false)
  const [showGallery, setShowGallery] = useState(false)
  const [showTimeline, setShowTimeline] = useState(false)
  const [showVideo, setShowVideo] = useState(false)

  const hasGallery = !!(item.gallery && item.gallery.length > 0)
  const hasTimeline = !!(item.timeline && item.timeline.length > 0)
  const hasVideo = hasMedia(item.videoUrl)
  const interactive = hasGallery || hasTimeline || hasVideo

  const openOverlay = () => {
    if (hasVideo) setShowVideo(true)
    else if (hasTimeline) setShowTimeline(true)
    else if (hasGallery) setShowGallery(true)
  }

  const handleDownloadClick = (e: React.MouseEvent<HTMLAnchorElement>) => {
    if (item.desktopOnly && isMobileDevice()) {
      e.preventDefault()
      setShowDesktopWarn(true)
    }
  }

  const handleCardClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!interactive) return
    const target = e.target as HTMLElement
    if (target.closest('a, button')) return
    openOverlay()
  }

  const handleCardKey = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if (!interactive) return
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      openOverlay()
    }
  }

  return (
    <>
    <m.div
      className={`relative overflow-hidden group h-[240px] sm:h-[260px] md:h-[280px] w-full border border-white/10 hover:border-white/25 transition-colors ${interactive ? 'cursor-pointer' : ''}`}
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.5, delay: index * 0.08 }}
      onClick={handleCardClick}
      onKeyDown={handleCardKey}
      role={interactive ? 'button' : undefined}
      tabIndex={interactive ? 0 : undefined}
      aria-haspopup={interactive ? 'dialog' : undefined}
      aria-label={
        hasVideo
          ? `${t('item.watchAria')} ${itemTitle}`
          : hasTimeline
          ? `${t('item.openTimelineAria')} ${itemTitle}`
          : hasGallery
            ? `${t('item.openGalleryAria')} ${itemTitle}`
            : undefined
      }
    >
      {itemHasMedia && (
        isVideo ? (
          <LazyVideo
            src={item.image}
            poster={item.poster}
            aria-label={`Demonstração visual de ${itemTitle}`}
            className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          />
        ) : (
          <Image
            src={item.image}
            alt={itemTitle}
            fill
            sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
            className={`transition-transform duration-500 ${
              isContain ? 'object-contain p-6 group-hover:scale-[1.02]' : 'object-cover group-hover:scale-105'
            }`}
          />
        )
      )}
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/50 to-transparent" />
      <div className={`relative z-10 h-full flex flex-col p-5 ${itemHasMedia ? 'justify-end' : 'justify-center items-center text-center'}`}>
        <h4 className="text-white font-semibold mb-1.5 leading-tight tracking-tight">{itemTitle}</h4>
        <p className="text-white/60 text-xs line-clamp-2 mb-3 leading-relaxed">{itemDescription}</p>
        {item.downloadUrl ? (
          <div className="flex flex-wrap items-center gap-2">
            <a
              href={sanitizeUrl(item.downloadUrl)}
              target="_blank"
              rel="noopener noreferrer"
              download
              onClick={handleDownloadClick}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-orange-500 hover:bg-orange-400 text-black text-[10px] font-semibold tracking-[0.18em] uppercase transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
              aria-label={`${t('item.downloadAria')} ${itemTitle}`}
            >
              <Download aria-hidden="true" className="w-3.5 h-3.5" />
              {t('item.download')}
            </a>
            {item.url && (
              <a
                href={sanitizeUrl(item.url)}
                target="_blank"
                rel="noopener noreferrer"
                className="relative inline-flex items-center gap-1.5 px-3 py-1.5 border border-white/15 text-white/85 hover:text-white hover:border-white/35 text-[10px] font-medium tracking-[0.18em] uppercase transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
                aria-label={`${t('item.openSourceAria')} ${itemTitle}`}
              >
                <CornerBrackets />
                <Code2 aria-hidden="true" className="w-3.5 h-3.5" />
                {t('item.openSource')}
              </a>
            )}
          </div>
        ) : hasVideo ? (
          <button
            type="button"
            onClick={(e) => { e.stopPropagation(); setShowVideo(true) }}
            className="relative inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 max-w-full bg-orange-500 hover:bg-orange-400 text-black text-[9px] sm:text-[10px] font-semibold tracking-[0.12em] sm:tracking-[0.18em] uppercase whitespace-nowrap transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
            aria-haspopup="dialog"
            aria-label={`${t('item.watchAria')} ${itemTitle}`}
          >
            <Play aria-hidden="true" className="w-3.5 h-3.5 shrink-0 fill-current" />
            {t('item.watch')}
          </button>
        ) : item.url ? (
          <a
            href={sanitizeUrl(item.url)}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-[10px] font-medium tracking-[0.2em] uppercase text-orange-400 hover:text-orange-300 transition-colors"
          >
            {t('item.viewProject')} <ExternalLink aria-hidden="true" className="w-3 h-3" />
          </a>
        ) : hasTimeline ? (
          <button
            type="button"
            onClick={(e) => { e.stopPropagation(); setShowTimeline(true) }}
            className="relative inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 max-w-full bg-orange-500 hover:bg-orange-400 text-black text-[9px] sm:text-[10px] font-semibold tracking-[0.12em] sm:tracking-[0.18em] uppercase whitespace-nowrap transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
            aria-haspopup="dialog"
            aria-label={`${t('item.openTimelineAria')} ${itemTitle}`}
          >
            <History aria-hidden="true" className="w-3.5 h-3.5 shrink-0" />
            <span className="sm:hidden">{t('item.viewTimelineShort')}</span>
            <span className="hidden sm:inline">{t('item.viewTimeline')} · {item.timeline!.length}</span>
          </button>
        ) : hasGallery ? (
          item.gallery!.length === 1 ? (
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); setShowGallery(true) }}
              className="relative inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 max-w-full bg-orange-500 hover:bg-orange-400 text-black text-[9px] sm:text-[10px] font-semibold tracking-[0.12em] sm:tracking-[0.18em] uppercase whitespace-nowrap transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
              aria-haspopup="dialog"
              aria-label={`${t('item.enlargeAria')} ${itemTitle}`}
            >
              <ZoomIn aria-hidden="true" className="w-3.5 h-3.5 shrink-0" />
              {t('item.enlarge')}
            </button>
          ) : (
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); setShowGallery(true) }}
              className="relative inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 max-w-full bg-orange-500 hover:bg-orange-400 text-black text-[9px] sm:text-[10px] font-semibold tracking-[0.12em] sm:tracking-[0.18em] uppercase whitespace-nowrap transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
              aria-haspopup="dialog"
              aria-label={`${t('item.openGalleryAria')} ${itemTitle}`}
            >
              <Images aria-hidden="true" className="w-3.5 h-3.5 shrink-0" />
              <span className="sm:hidden">{t('item.viewGalleryShort')} · {item.gallery!.length}</span>
              <span className="hidden sm:inline">{t('item.viewGalleryLong')} · {item.gallery!.length} {t('item.pages')}</span>
            </button>
          )
        ) : null}
      </div>
    </m.div>
    {showDesktopWarn && (
      <DesktopOnlyModal item={item} onClose={() => setShowDesktopWarn(false)} />
    )}
    {showGallery && hasGallery && (
      <GalleryModal
        images={item.gallery!}
        title={itemTitle}
        description={itemDescription}
        onClose={() => setShowGallery(false)}
      />
    )}
    {showTimeline && hasTimeline && (
      <TimelineModal
        steps={item.timeline!}
        title={itemTitle}
        description={itemDescription}
        onClose={() => setShowTimeline(false)}
      />
    )}
    {showVideo && hasVideo && (
      <VideoModal
        src={item.videoUrl!}
        poster={item.poster}
        title={itemTitle}
        description={itemDescription}
        onClose={() => setShowVideo(false)}
      />
    )}
    </>
  )
})

export function ProjectsSection({ pendingCategory, viewAllTrigger }: { pendingCategory?: string | null; viewAllTrigger?: number }) {
  const { t, locale } = useTranslation()
  const translateCategory = (cat: string) => {
    const key = categoryTranslationKey[cat]
    return key ? t(key as TranslationKey) : cat
  }
  const [activeCategory, setActiveCategory] = useState('Todos')
  const [activeSubcategory, setActiveSubcategory] = useState('Todos')
  const [mounted, setMounted] = useState(false)
  useEffect(() => { setMounted(true) }, [])
  const bannerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (pendingCategory) { setActiveCategory(pendingCategory); setActiveSubcategory('Todos') }
  }, [pendingCategory])

  useEffect(() => {
    if (viewAllTrigger && viewAllTrigger > 0) { setActiveCategory('Todos'); setActiveSubcategory('Todos') }
  }, [viewAllTrigger])

  const { scrollYProgress: bannerScrollProgress } = useScroll({ target: bannerRef, offset: ['start start', 'end start'] })
  const bannerDimming = useTransform(bannerScrollProgress, [0, 0.6], [0, 1])
  const bannerBlurAmount = useTransform(bannerScrollProgress, [0, 0.5], [0, 16])
  const bannerBlur = useMotionTemplate`blur(${bannerBlurAmount}px)`

  const isDetailView = activeCategory !== 'Todos'
  const activeProject = projects.find((p) => p.category === activeCategory)

  const subcategoryLabel = (sub: string): string => {
    if (sub === 'Todos') return t('projects.categoryAll')
    if (locale !== 'en') return sub
    const item = activeProject?.items.find((i) => i.subcategory === sub && i.subcategory_en)
    return item?.subcategory_en ?? sub
  }
  const subcategories = activeProject
    ? ['Todos', ...Array.from(new Set(activeProject.items.flatMap((i) => [
        ...(i.subcategory ? [i.subcategory] : []),
        ...(i.tags ?? []),
      ])))]
    : []
  const hasSubcategories = subcategories.length > 1

  const visibleItems = activeProject
    ? activeSubcategory === 'Todos'
      ? activeProject.items
      : activeProject.items.filter((i) => i.subcategory === activeSubcategory || i.tags?.includes(activeSubcategory))
    : []

  const groupSizes = new Map<string, number>()
  for (const item of visibleItems) {
    if (item.subcategory) groupSizes.set(item.subcategory, (groupSizes.get(item.subcategory) ?? 0) + 1)
  }
  const shownPerGroup = new Map<string, number>()
  const gridEntries: GridEntry[] = []
  for (const item of visibleItems) {
    const sub = item.subcategory
    const total = sub ? groupSizes.get(sub) ?? 0 : 0
    // Só agrupa quando o card "ver todos" esconde ao menos 2 itens
    if (activeSubcategory !== 'Todos' || !sub || total <= ALL_VIEW_GROUP_LIMIT + 1) {
      gridEntries.push({ kind: 'item', item })
      continue
    }
    const shown = (shownPerGroup.get(sub) ?? 0) + 1
    shownPerGroup.set(sub, shown)
    if (shown <= ALL_VIEW_GROUP_LIMIT) gridEntries.push({ kind: 'item', item })
    else if (shown === ALL_VIEW_GROUP_LIMIT + 1) {
      gridEntries.push({ kind: 'more', subcategory: sub, hidden: total - ALL_VIEW_GROUP_LIMIT, total, preview: item.image })
    }
  }

  const bannerIsVideo = DEFAULT_BANNER.endsWith('.webm') || DEFAULT_BANNER.endsWith('.mp4')

  const handleSaibaMais = useCallback((category: string) => {
    setActiveCategory(category)
    setActiveSubcategory('Todos')
    if (typeof window !== 'undefined') {
      requestAnimationFrame(() => {
        document.getElementById('projects-content')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      })
    }
  }, [])

  const handleBackToAll = useCallback(() => {
    setActiveCategory('Todos')
    setActiveSubcategory('Todos')
    if (typeof window !== 'undefined') {
      requestAnimationFrame(() => {
        document.getElementById('projects-content')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      })
    }
  }, [])

  return (
    <>
      <section id="projects" ref={bannerRef} className="relative h-screen overflow-hidden">
        <div className="absolute inset-0 z-0 overflow-hidden">
          <m.div className="absolute inset-0 scale-110" style={{ filter: bannerBlur }}>
            {bannerIsVideo ? (
              <LazyVideo
                aria-hidden
                className="absolute inset-0 w-full h-full object-cover"
                src={DEFAULT_BANNER}
                poster="/videos/posters/video-banner.webp"
              />
            ) : (
              <div
                className="absolute inset-0 bg-cover bg-center"
                style={{ backgroundImage: `url(${DEFAULT_BANNER})` }}
              />
            )}
          </m.div>
          <div className="absolute inset-0 bg-gradient-to-b from-[#000000]/75 via-[#000000]/50 to-[#000000]" />
        </div>
        <m.div className="absolute inset-0 bg-[#000000] z-[1]" style={{ opacity: bannerDimming }} />
        <div className="relative z-10 h-full w-full flex flex-col justify-end items-center px-5 sm:px-6 pb-14 sm:pb-20">
          <m.div
            className="flex flex-col items-center text-center max-w-3xl"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <SectionLabel color="#f97316" className="mb-4 sm:mb-5">{t('section.portfolio')}</SectionLabel>
            <h2 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold mb-4 sm:mb-5 leading-[1.05] tracking-tight text-white">
              {t('projects.banner.title.part1')} <span style={{ color: '#f97316' }}>{t('projects.banner.title.highlight')}</span>
            </h2>
            <p className="text-white/90 text-sm sm:text-base md:text-lg max-w-2xl mx-auto leading-relaxed">
              {t('projects.banner.body')}
            </p>
          </m.div>
        </div>
      </section>

      <section id="projects-content" aria-labelledby="projects-heading" className="pt-10 pb-16 sm:pt-12 sm:pb-20 md:pt-14 md:pb-24 relative bg-black">
        <h2 id="projects-heading" className="sr-only">{t('section.servicesAndProjects')}</h2>
        <div className="sr-only" aria-live="polite" aria-atomic="true">
          {isDetailView
            ? `${t('projects.live.showingCategory')}: ${translateCategory(activeCategory)}${activeSubcategory !== 'Todos' ? `, ${t('projects.live.showingSubcategory')}: ${activeSubcategory}` : ''}. ${visibleItems.length} ${t('projects.live.items')}.`
            : `${t('projects.live.showingAll')} ${projects.length} ${t('projects.live.categories')}.`}
        </div>
        <div className="flex justify-center mb-6 sm:mb-8">
          <SectionLabel color="#f97316">{t('section.services')}</SectionLabel>
        </div>
        <div className="container mx-auto px-5 sm:px-6">
          <m.div
            className="relative mb-8 sm:mb-12 -mx-5 sm:mx-0"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="sm:hidden pointer-events-none absolute inset-y-0 left-0 w-6 bg-gradient-to-r from-black to-transparent z-10" aria-hidden />
            <div className="sm:hidden pointer-events-none absolute inset-y-0 right-0 w-6 bg-gradient-to-l from-black to-transparent z-10" aria-hidden />
            <div
              className="flex sm:flex-wrap sm:justify-center gap-2 overflow-x-auto sm:overflow-visible snap-x snap-mandatory px-5 sm:px-0 pb-1 sm:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden"
              role="tablist"
              aria-label={t('section.filterByCategory')}
            >
              {categories.map((category) => {
                const active = activeCategory === category
                return (
                  <m.button
                    key={category}
                    role="tab"
                    aria-selected={active}
                    className={`relative shrink-0 snap-start px-4 sm:px-5 py-2 text-[10px] sm:text-xs font-medium tracking-[0.12em] uppercase whitespace-nowrap transition-all duration-300 ${
                      active
                        ? 'bg-white text-black'
                        : 'border border-white/15 text-white/80 hover:border-white/35 hover:text-white hover:bg-white/5'
                    }`}
                    onClick={() => { setActiveCategory(category); setActiveSubcategory('Todos') }}
                    whileTap={{ scale: 0.97 }}
                  >
                    {!active && <CornerBrackets />}
                    {translateCategory(category)}
                  </m.button>
                )
              })}
            </div>
          </m.div>
          <AnimatePresence mode="wait">
            {isDetailView && activeProject ? (
              <m.div
                key={`detail-${activeCategory}`}
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -24 }}
                transition={{ duration: 0.35 }}
              >
                <div className="mb-6 max-w-6xl mx-auto">
                  <div className="hidden sm:flex items-center gap-4">
                    <m.button
                      onClick={handleBackToAll}
                      className="flex items-center gap-2 text-[11px] tracking-[0.2em] uppercase text-white/80 hover:text-white transition-colors"
                      whileHover={{ x: -3 }}
                    >
                      <ArrowLeft className="w-3.5 h-3.5" />
                      {t('section.allServices')}
                    </m.button>
                    <span className="text-white/15">|</span>
                    <div className="flex items-center gap-2">
                      <span className="h-px w-6" style={{ backgroundColor: activeProject.color }} />
                      <span
                        className="text-[11px] font-medium tracking-[0.2em] uppercase"
                        style={{ color: activeProject.color }}
                      >
                        {tField(activeProject, 'title', locale)}
                      </span>
                    </div>
                  </div>

                  <div className="sm:hidden flex flex-col gap-3">
                    <m.button
                      onClick={handleBackToAll}
                      className="relative w-full min-h-[48px] flex items-center justify-center gap-2 px-5 py-3 border border-white/30 bg-white/5 text-white text-xs font-semibold tracking-[0.2em] uppercase active:bg-white/10 transition-colors"
                      whileTap={{ scale: 0.98 }}
                      aria-label={t('section.backToAll')}
                    >
                      <CornerBrackets />
                      <ArrowLeft className="w-4 h-4" />
                      {t('section.allServices')}
                    </m.button>
                    <div className="flex items-center gap-2">
                      <span className="h-px w-6" style={{ backgroundColor: activeProject.color }} />
                      <span
                        className="text-[11px] font-medium tracking-[0.2em] uppercase"
                        style={{ color: activeProject.color }}
                      >
                        {tField(activeProject, 'title', locale)}
                      </span>
                    </div>
                  </div>
                </div>
                {hasSubcategories && (
                  <div className="relative max-w-6xl mx-auto mb-8 -mx-5 sm:mx-auto">
                    <div className="sm:hidden pointer-events-none absolute inset-y-0 left-0 w-6 bg-gradient-to-r from-black to-transparent z-10" aria-hidden />
                    <div className="sm:hidden pointer-events-none absolute inset-y-0 right-0 w-6 bg-gradient-to-l from-black to-transparent z-10" aria-hidden />
                    <div
                      className="flex sm:flex-wrap gap-2 overflow-x-auto sm:overflow-visible snap-x snap-mandatory px-5 sm:px-0 pb-1 sm:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden"
                      role="tablist"
                      aria-label={t('section.filterBySubcategory')}
                    >
                      {subcategories.map((sub) => {
                        const active = activeSubcategory === sub
                        return (
                          <m.button
                            key={sub}
                            role="tab"
                            aria-selected={active}
                            className={`relative shrink-0 snap-start px-4 py-1.5 text-[10px] font-medium tracking-[0.18em] uppercase whitespace-nowrap transition-all duration-300 ${
                              active
                                ? 'text-black'
                                : 'border border-white/15 text-white/80 hover:border-white/35 hover:text-white hover:bg-white/5'
                            }`}
                            style={active ? { backgroundColor: activeProject.color } : {}}
                            onClick={() => setActiveSubcategory(sub)}
                            whileTap={{ scale: 0.97 }}
                          >
                            {!active && <CornerBrackets />}
                            {subcategoryLabel(sub)}
                          </m.button>
                        )
                      })}
                    </div>
                  </div>
                )}
                <AnimatePresence mode="wait">
                  <m.div
                    key={activeSubcategory}
                    initial={{ opacity: 0, y: 16 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -16 }}
                    transition={{ duration: 0.25 }}
                    className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 max-w-6xl mx-auto"
                  >
                    {gridEntries.map((entry, index) =>
                      entry.kind === 'item' ? (
                        <ItemCard key={entry.item.id} item={entry.item} index={index} />
                      ) : (
                        <MoreItemsCard
                          key={`more-${entry.subcategory}`}
                          label={subcategoryLabel(entry.subcategory)}
                          hidden={entry.hidden}
                          total={entry.total}
                          preview={entry.preview}
                          color={activeProject.color}
                          index={index}
                          onClick={() => {
                            setActiveSubcategory(entry.subcategory)
                            requestAnimationFrame(() => {
                              document.getElementById('projects-content')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
                            })
                          }}
                        />
                      ),
                    )}
                  </m.div>
                </AnimatePresence>
                {activeCategory === 'Modelagem 3D' && <ArchitectureTeaser />}
              </m.div>
            ) : (
              <m.div
                key="overview"
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -24 }}
                transition={{ duration: 0.35 }}
              >
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 max-w-6xl mx-auto">
                  {projects.map((project, index) => (
                    <ProjectCard
                      key={project.id}
                      project={project}
                      index={index}
                      onSaibaMais={() => handleSaibaMais(project.category)}
                    />
                  ))}
                </div>
              </m.div>
            )}
          </AnimatePresence>
          <DownloadsTeaser />
          <ModsTeaser />
        </div>

        {mounted && createPortal(
          <AnimatePresence>
            {isDetailView && (
              <m.div
                key="mobile-floating-back-wrapper"
                className="sm:hidden fixed bottom-5 left-5 z-[55]"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                transition={{ duration: 0.25 }}
              >
                <button
                  type="button"
                  data-a11y-filter="true"
                  onClick={handleBackToAll}
                  className="flex items-center gap-2 px-4 py-3 bg-white text-black text-xs font-semibold tracking-[0.2em] uppercase shadow-lg shadow-black/40 active:scale-[0.96] transition-transform focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
                  aria-label={t('section.backToAll')}
                >
                  <ArrowLeft aria-hidden="true" className="w-4 h-4" />
                  Voltar
                </button>
              </m.div>
            )}
          </AnimatePresence>,
          document.body,
        )}
      </section>
    </>
  )
}