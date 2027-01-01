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
    'Download the Lumen Connection apps for free: Volumen (formerly Lumen Stream, now with Lumen Music), Lumen Sync, Lumen Chat, Zum and Orbit. Open source, for Windows, Linux and Android.',
  alternates: {
    canonical: '/en/downloads',
    languages: {
      'pt-BR': '/downloads',
      'en-US': '/en/downloads',
      'x-default': '/downloads',
    },
  },
}

export default async function EnglishDownloadsPage() {
  const [apps, requestHeaders] = await Promise.all([resolveApps(lumenApps), headers()])
  const visitor = detectPlatform(requestHeaders.get('user-agent'))

  return (
    <>
      <ServiceHeader />
      <div className="min-h-screen bg-black text-white overflow-x-hidden">
        <main id="main-content" tabIndex={-1}>
          <DownloadsPageContent locale="en" apps={apps} visitor={visitor} />
        </main>
        <Footer />
      </div>
      <JsonLd data={softwareListLd(apps, 'en')} />
      <JsonLd
        data={breadcrumbLd([
          { name: 'Home', url: homePath('en') },
          { name: 'Downloads', url: '/en/downloads' },
        ])}
      />
    </>
  )
}
