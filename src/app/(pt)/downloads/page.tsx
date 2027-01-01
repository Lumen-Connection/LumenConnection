import type { Metadata } from 'next'
import { headers } from 'next/headers'
import { Footer } from '@/components/Footer'
import { DownloadsPageContent } from '@/components/downloads/DownloadsPageContent'
import { ServiceHeader } from '@/components/services/ServiceHeader'
import { lumenApps } from '@/data/apps'
import { homePath } from '@/data/service-links'
import { detectPlatform } from '@/lib/platform'
import { resolveApps } from '@/lib/releases'
import { JsonLd, breadcrumbLd, softwareListLd } from '@/lib/seo/jsonld'

export const metadata: Metadata = {
  title: 'Downloads',
  description:
    'Baixe de graça os apps da Lumen Connection: Volumen (o antigo Lumen Stream, agora com o Lumen Music), Lumen Sync, Lumen Chat, Zum e Orbit. Código aberto, para Windows, Linux e Android.',
  alternates: {
    canonical: '/downloads',
    languages: {
      'pt-BR': '/downloads',
      'en-US': '/en/downloads',
      'x-default': '/downloads',
    },
  },
}

export default async function DownloadsPage() {
  const [apps, requestHeaders] = await Promise.all([resolveApps(lumenApps), headers()])
  const visitor = detectPlatform(requestHeaders.get('user-agent'))

  return (
    <>
      <ServiceHeader />
      <div className="min-h-screen bg-black text-white overflow-x-hidden">
        <main id="main-content" tabIndex={-1}>
          <DownloadsPageContent locale="pt" apps={apps} visitor={visitor} />
        </main>
        <Footer />
      </div>
      <JsonLd data={softwareListLd(apps, 'pt')} />
      <JsonLd
        data={breadcrumbLd([
          { name: 'Início', url: homePath('pt') },
          { name: 'Downloads', url: '/downloads' },
        ])}
      />
    </>
  )
}
