import { ArrowLeft, Check, ChevronDown, Download, ExternalLink } from 'lucide-react'
import { AppLattice } from '@/components/downloads/AppLattice'
import { homePath } from '@/data/service-links'
import type { Locale } from '@/lib/i18n/translations'
import type { VisitorPlatform } from '@/lib/platform'
import type { AppDownload, ResolvedApp } from '@/lib/releases'

const PLATFORM_LABEL: Record<VisitorPlatform, string> = {
  windows: 'Windows',
  linux: 'Linux',
  android: 'Android',
  macos: 'macOS',
  ios: 'iOS',
}

const COPY = {
  pt: {
    back: 'Voltar para a home',
    title: 'Baixe os apps da Lumen',
    intro:
      'Programas que a gente faz e distribui de graça, com o código aberto. Nenhum pede cadastro na Lumen.',
    detected: (os: string) => `Você está no ${os}. O botão laranja marca a versão para o seu sistema.`,
    unsupported: (os: string) =>
      `Você está no ${os}, e ainda não temos apps para ele. As versões abaixo são para Windows, Linux e Android.`,
    appsNav: 'Apps',
    download: (os: string) => `Baixar para ${os}`,
    downloadBeta: (os: string) => `Baixar beta para ${os}`,
    version: 'Versão',
    fallback: 'Escolher o arquivo no GitHub',
    needs: 'Para usar',
    license: 'Licença',
    source: 'Código',
    files: 'Todos os arquivos e SHA-256',
    newTab: 'abre em nova aba',
    helpTitle: 'Se aparecer um aviso ao instalar',
    help: [
      {
        title: 'O Windows bloqueou o instalador',
        body: 'O SmartScreen avisa quando um programa ainda é pouco conhecido pela Microsoft. Se você baixou por esta página, clique em “Mais informações” e depois em “Executar assim mesmo”.',
      },
      {
        title: 'O Android pediu permissão',
        body: 'Nossos apps ficam fora da Play Store, então o Android pede para liberar a instalação pelo navegador, e o Play Protect pode mostrar um alerta. Se o APK não instalar em um celular antigo, procure o arquivo “universal” na lista do app.',
      },
      {
        title: 'O arquivo termina em .7z',
        body: 'É uma pasta compactada, sem instalador. Extraia com o Windows 11 ou com o 7-Zip e abra o programa que está dentro dela.',
      },
      {
        title: 'Quero conferir se o arquivo é o original',
        body: 'Compare o SHA-256 da lista do app com o do arquivo baixado. No PowerShell, o comando é Get-FileHash seguido do caminho do arquivo.',
      },
    ],
  },
  en: {
    back: 'Back to home',
    title: 'Download the Lumen apps',
    intro:
      'Programs we make and give away for free, with open source code. None of them asks for a Lumen account.',
    detected: (os: string) => `You are on ${os}. The orange button marks the version for your system.`,
    unsupported: (os: string) =>
      `You are on ${os}, and we have no apps for it yet. The versions below are for Windows, Linux and Android.`,
    appsNav: 'Apps',
    download: (os: string) => `Download for ${os}`,
    downloadBeta: (os: string) => `Download beta for ${os}`,
    version: 'Version',
    fallback: 'Choose the file on GitHub',
    needs: 'To use it',
    license: 'License',
    source: 'Source code',
    files: 'All files and SHA-256',
    newTab: 'opens in a new tab',
    helpTitle: 'If a warning shows up while installing',
    help: [
      {
        title: 'Windows blocked the installer',
        body: 'SmartScreen warns you when a program is still little known to Microsoft. If you downloaded it from this page, click “More info” and then “Run anyway”.',
      },
      {
        title: 'Android asked for permission',
        body: 'Our apps are not on the Play Store, so Android asks you to allow installs from the browser, and Play Protect may show an alert. If the APK does not install on an older phone, look for the “universal” file in the app’s list.',
      },
      {
        title: 'The file ends in .7z',
        body: 'It is a compressed folder with no installer. Extract it with Windows 11 or 7-Zip and open the program inside it.',
      },
      {
        title: 'I want to check the file is the original',
        body: 'Compare the SHA-256 in the app’s list with the one of the downloaded file. In PowerShell, the command is Get-FileHash followed by the file path.',
      },
    ],
  },
} as const

type Copy = (typeof COPY)[Locale]

const FOCUS = 'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400'
const INTL: Record<Locale, string> = { pt: 'pt-BR', en: 'en-US' }

function formatSize(bytes: number, locale: Locale): string {
  const mb = bytes / 1_000_000
  return `${mb.toLocaleString(INTL[locale], { maximumFractionDigits: mb < 100 ? 1 : 0 })} MB`
}

function DownloadButton({
  appName,
  download,
  highlighted,
  locale,
  copy,
}: {
  appName: string
  download: AppDownload
  highlighted: boolean
  locale: Locale
  copy: Copy
}) {
  const { file, version, beta } = download
  const os = PLATFORM_LABEL[download.platform]
  const Icon = file ? Download : ExternalLink
  return (
    <a
      href={download.url}
      {...(file ? {} : { target: '_blank', rel: 'noreferrer' })}
      className={`flex items-center gap-4 px-5 py-4 border transition-colors ${
        highlighted
          ? 'bg-orange-500 border-orange-500 text-black hover:bg-orange-400 hover:border-orange-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white'
          : `border-white/25 text-white hover:border-white/60 hover:bg-white/5 ${FOCUS}`
      }`}
    >
      <Icon aria-hidden="true" className="w-5 h-5 shrink-0" />
      <span className="min-w-0">
        <span className="block font-semibold">
          <span className="sr-only">{appName}: </span>
          {beta ? copy.downloadBeta(os) : copy.download(os)}
        </span>
        <span className={`block text-sm tabular-nums ${highlighted ? 'text-black/80' : 'text-white/65'}`}>
          {file ? (
            `${copy.version} ${version}, .${file.name.split('.').pop()?.toLowerCase()}, ${formatSize(file.size, locale)}`
          ) : (
            <>
              {copy.fallback}
              <span className="sr-only"> ({copy.newTab})</span>
            </>
          )}
        </span>
      </span>
    </a>
  )
}

function AppRow({
  app,
  visitor,
  locale,
  copy,
}: {
  app: ResolvedApp
  visitor: VisitorPlatform | null
  locale: Locale
  copy: Copy
}) {
  // A versão do sistema de quem visita vem primeiro.
  const downloads = [...app.downloads].sort(
    (a, b) => Number(b.platform === visitor) - Number(a.platform === visitor),
  )
  // Um link de código por repositório (o Sync publica tudo no mesmo).
  const sources = app.downloads.filter(
    (d, i, all) => all.findIndex((other) => other.repoUrl === d.repoUrl) === i,
  )

  return (
    <section
      id={app.slug}
      aria-labelledby={`${app.slug}-title`}
      className="scroll-mt-16 border-t border-white/15 py-12 sm:py-16 grid lg:grid-cols-[minmax(0,1fr)_24rem] gap-x-16 gap-y-8"
    >
      <div className="sm:grid sm:grid-cols-[6rem_minmax(0,1fr)] sm:gap-x-8">
        <img
          src={app.icon}
          alt=""
          width={96}
          height={96}
          loading="lazy"
          decoding="async"
          className="w-16 h-16 sm:w-24 sm:h-24 mb-5 sm:mb-0"
        />
        <div>
          {app.formerSlugs?.map((slug) => (
            <span key={slug} id={slug} aria-hidden="true" className="block scroll-mt-32" />
          ))}
          <h2 id={`${app.slug}-title`} className="text-3xl sm:text-4xl font-bold tracking-tight text-white">
            {app.name}
          </h2>
          <p className="mt-3 max-w-[55ch] text-base sm:text-lg text-white/80 leading-relaxed">
            {app.description[locale]}
          </p>
          {app.note && (
            <p className="mt-4 max-w-[55ch] border-l-2 border-white/30 pl-4 text-sm sm:text-base text-white/70 leading-relaxed">
              {app.note[locale]}
            </p>
          )}
          <ul className="mt-6 space-y-2.5">
            {app.features[locale].map((feature) => (
              <li key={feature} className="flex gap-3 text-sm sm:text-base text-white/80 leading-relaxed">
                <Check aria-hidden="true" className="mt-1 w-4 h-4 shrink-0 text-white/50" />
                {feature}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="min-w-0">
        <div className="space-y-3">
          {downloads.map((download) => (
            <DownloadButton
              key={download.platform}
              appName={app.name}
              download={download}
              highlighted={download.platform === visitor}
              locale={locale}
              copy={copy}
            />
          ))}
        </div>

        <dl className="mt-6 space-y-2 text-sm leading-relaxed text-white/65">
          <div>
            <dt className="inline text-white/90">{copy.needs}: </dt>
            <dd className="inline">{app.requirements[locale]}</dd>
          </div>
          <div>
            <dt className="inline text-white/90">{copy.license}: </dt>
            <dd className="inline">{app.license}</dd>
          </div>
          <div>
            <dt className="inline text-white/90">{copy.source}: </dt>
            <dd className="inline">
              {sources.map(({ repoUrl, platform }, i) => (
                <span key={repoUrl}>
                  {i > 0 && ', '}
                  <a
                    href={repoUrl}
                    target="_blank"
                    rel="noreferrer"
                    className={`underline underline-offset-4 hover:text-white transition-colors ${FOCUS}`}
                  >
                    {sources.length > 1 ? PLATFORM_LABEL[platform] : 'GitHub'}
                    <span className="sr-only">
                      {' '}
                      ({app.name}, {copy.newTab})
                    </span>
                  </a>
                </span>
              ))}
            </dd>
          </div>
        </dl>

        {app.files.length > 0 && (
          <details className="group mt-4 text-sm">
            <summary
              className={`inline-flex items-center gap-2 cursor-pointer list-none [&::-webkit-details-marker]:hidden py-1 text-white/80 hover:text-white transition-colors ${FOCUS}`}
            >
              <ChevronDown
                aria-hidden="true"
                className="w-4 h-4 transition-transform group-open:rotate-180 motion-reduce:transition-none"
              />
              {copy.files}
              <span className="sr-only"> ({app.name})</span>
            </summary>
            <ul className="mt-3 space-y-4">
              {app.files.map((file) => (
                <li key={file.url}>
                  <a
                    href={file.url}
                    className={`break-all text-white underline underline-offset-4 decoration-white/40 hover:decoration-white transition-colors ${FOCUS}`}
                  >
                    {file.name}
                  </a>{' '}
                  <span className="whitespace-nowrap tabular-nums text-white/65">
                    {formatSize(file.size, locale)}
                  </span>
                  {file.sha256 && (
                    <code className="mt-1 block break-all text-xs leading-relaxed text-white/60">
                      {file.sha256}
                    </code>
                  )}
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </section>
  )
}

export function DownloadsPageContent({
  locale,
  apps,
  visitor,
}: {
  locale: Locale
  apps: ResolvedApp[]
  visitor: VisitorPlatform | null
}) {
  const copy = COPY[locale]
  const supported = apps.some((app) => app.downloads.some((d) => d.platform === visitor))

  return (
    <div className="pt-28 pb-16 sm:pb-24">
      <div className="container mx-auto px-5 sm:px-6 max-w-6xl">
        <a
          href={homePath(locale)}
          className={`inline-flex items-center gap-2 text-sm text-white/65 hover:text-white transition-colors mb-8 ${FOCUS}`}
        >
          <ArrowLeft aria-hidden="true" className="w-4 h-4" />
          {copy.back}
        </a>

        <header className="mb-14 sm:mb-20 grid md:grid-cols-[minmax(0,1fr)_minmax(0,26rem)] gap-10 md:gap-16 items-center">
          <div>
            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold tracking-tight leading-[1.02] text-white text-balance">
              {copy.title}
            </h1>
            <p className="mt-6 max-w-[52ch] text-base sm:text-lg text-white/80 leading-relaxed">{copy.intro}</p>
            {visitor && (
              <p className="mt-4 max-w-[52ch] text-base text-white/65 leading-relaxed">
                {(supported ? copy.detected : copy.unsupported)(PLATFORM_LABEL[visitor])}
              </p>
            )}
          </div>
          <nav aria-label={copy.appsNav}>
            <AppLattice apps={apps.filter((app) => app.slug !== 'orbit')} linked className="w-full max-w-72 md:max-w-none mx-auto" />
          </nav>
        </header>

        {apps.map((app) => (
          <AppRow key={app.slug} app={app} visitor={visitor} locale={locale} copy={copy} />
        ))}

        <section aria-labelledby="install-help" className="border-t border-white/15 pt-12 sm:pt-16">
          <h2 id="install-help" className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
            {copy.helpTitle}
          </h2>
          <dl className="mt-8 grid md:grid-cols-2 gap-x-16 gap-y-8">
            {copy.help.map((item) => (
              <div key={item.title}>
                <dt className="font-semibold text-white">{item.title}</dt>
                <dd className="mt-2 max-w-[60ch] text-sm sm:text-base text-white/70 leading-relaxed">
                  {item.body}
                </dd>
              </div>
            ))}
          </dl>
        </section>
      </div>
    </div>
  )
}
