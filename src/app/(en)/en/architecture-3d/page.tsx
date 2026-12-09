import type { Metadata } from 'next'
import { Footer } from '@/components/Footer'
import { ArquiteturaPageContent } from '@/components/arquitetura/ArquiteturaPageContent'
import { ServiceHeader } from '@/components/services/ServiceHeader'
import { homePath } from '@/data/service-links'
import { JsonLd, breadcrumbLd } from '@/lib/seo/jsonld'

export const metadata: Metadata = {
  title: '3D Architecture for Builders',
  description:
    '3D models, realistic renders and interactive in-browser models for builders and developers: houses, show apartments, towers with a unit picker and warehouses.',
  alternates: {
    canonical: '/en/architecture-3d',
    languages: {
      'pt-BR': '/arquitetura-3d',
      'en-US': '/en/architecture-3d',
      'x-default': '/arquitetura-3d',
    },
  },
}

export default function ArchitecturePage() {
  return (
    <>
      <ServiceHeader />
      <div className="min-h-screen bg-black text-white overflow-x-hidden">
        <main id="main-content" tabIndex={-1}>
          <ArquiteturaPageContent locale="en" />
        </main>
        <Footer />
      </div>
      <JsonLd
        data={breadcrumbLd([
          { name: 'Home', url: homePath('en') },
          { name: '3D Architecture', url: '/en/architecture-3d' },
        ])}
      />
    </>
  )
}
