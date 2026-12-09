import type { Metadata } from 'next'
import { Footer } from '@/components/Footer'
import { ArquiteturaPageContent } from '@/components/arquitetura/ArquiteturaPageContent'
import { ServiceHeader } from '@/components/services/ServiceHeader'
import { homePath } from '@/data/service-links'
import { JsonLd, breadcrumbLd } from '@/lib/seo/jsonld'

export const metadata: Metadata = {
  title: 'Arquitetura 3D para construtoras',
  description:
    'Maquetes 3D, renders realistas e modelos interativos no navegador para construtoras e incorporadoras: casas, apartamentos decorados, prédios com escolha de unidade e galpões.',
  alternates: {
    canonical: '/arquitetura-3d',
    languages: {
      'pt-BR': '/arquitetura-3d',
      'en-US': '/en/architecture-3d',
      'x-default': '/arquitetura-3d',
    },
  },
}

export default function ArquiteturaPage() {
  return (
    <>
      <ServiceHeader />
      <div className="min-h-screen bg-black text-white overflow-x-hidden">
        <main id="main-content" tabIndex={-1}>
          <ArquiteturaPageContent locale="pt" />
        </main>
        <Footer />
      </div>
      <JsonLd
        data={breadcrumbLd([
          { name: 'Início', url: homePath('pt') },
          { name: 'Arquitetura 3D', url: '/arquitetura-3d' },
        ])}
      />
    </>
  )
}
