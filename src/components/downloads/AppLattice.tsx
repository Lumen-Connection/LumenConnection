import type { LumenApp } from '@/data/apps'

/** Topo, esquerda, direita e base: quatro losangos que se encaixam em um maior. */
const SLOTS = ['left-1/4 top-0', 'left-0 top-1/4', 'left-1/2 top-1/4', 'left-1/4 top-1/2']
const DIAMOND = { clipPath: 'polygon(50% 0, 100% 50%, 50% 100%, 0 50%)' }

/** Ícones que não têm o losango da marca (círculo, símbolo solto) entram menores. */
const iconWidth = (icon: string) => (icon.endsWith('.svg') ? 'w-[54%]' : 'w-[88%]')

/**
 * Os ícones dos apps usam o losango partido da marca; juntos, formam o
 * mesmo losango em escala maior. Uma posição sem app fica só com o contorno
 * do losango. Com `linked`, cada ícone leva ao seu app.
 */
export function AppLattice({
  apps,
  linked = false,
  className = '',
}: {
  apps: Pick<LumenApp, 'slug' | 'name' | 'icon'>[]
  linked?: boolean
  className?: string
}) {
  return (
    <div className={`relative aspect-square ${className}`}>
      {SLOTS.map((position, i) => {
        const slot = `absolute ${position} w-1/2 h-1/2 flex items-center justify-center`
        const app = apps[i]
        if (!app) {
          return (
            <div key={position} aria-hidden="true" className={slot}>
              <div className="w-[56%] aspect-square rotate-45 border border-white/20" />
            </div>
          )
        }
        const icon = (
          <img
            src={app.icon}
            alt=""
            width={512}
            height={512}
            decoding="async"
            className={`${iconWidth(app.icon)} h-auto`}
          />
        )
        return linked ? (
          <a
            key={app.slug}
            href={`#${app.slug}`}
            aria-label={app.name}
            title={app.name}
            style={DIAMOND}
            className={`${slot} transition-colors hover:bg-white/10 focus-visible:outline-none focus-visible:bg-white/25`}
          >
            {icon}
          </a>
        ) : (
          <div key={app.slug} aria-hidden="true" className={slot}>
            {icon}
          </div>
        )
      })}
    </div>
  )
}
