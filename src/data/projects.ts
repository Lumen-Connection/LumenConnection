import {
  BrainCircuit,
  Code2,
  Smartphone,
  Heart,
  Video,
  Palette,
  Box,
  Sparkles,
  Zap,
} from 'lucide-react'
import type { Project, ProjectItem, TimelineStep } from './types'

const STATS_PT = 'Projetos concluídos'
const STATS_EN = 'Projects completed'
const COMING_SOON_PT = 'Em breve'
const COMING_SOON_EN = 'Coming soon'

/** Ferramentas usadas nos vídeos do Farejador IA e do Natal do Queridas Compras. */
const CRAFT_TOOLS = ['FilmCraft', 'EffectCraft']

export const projects: Project[] = [
  {
    id: 9,
    title: 'Lumen Connection',
    category: 'Estúdio',
    category_en: 'Studio',
    description:
      'O elo vital entre engenharia digital e estética visual. Da luz que ilumina ideias ao conceitos que conecta mundos.',
    description_en:
      'The vital link between digital engineering and visual aesthetics. From the spark of an idea to the concepts that connect worlds.',
    subtitle: 'Engenharia de Software · Produção Digital de Alta Fidelidade',
    subtitle_en: 'Software Engineering · High-Fidelity Digital Production',
    stats: '',
    color: '#e8c84a',
    gradient: 'from-yellow-400/40 to-transparent',
    icon: Zap,
    image: '/images/hero/lumen-bg.webp',
    bannerImage: '/images/hero/lumen-bg.webp',
    showInHero: true,
    heroOnly: true,
    ctaLabel: 'Conheça o Estúdio',
    ctaLabel_en: 'Meet the Studio',
    ctaHref: '#about',
    items: [],
  },
  {
    id: 1,
    title: 'Desenvolvimento Web',
    title_en: 'Web Development',
    category: 'Desenvolvimento Web',
    category_en: 'Web Development',
    description:
      'Trabalhamos com linguagens e frameworks como JavaScript, React, Python, Java, C#, Next.js, Tailwind, HTML, CSS, e muito mais',
    description_en:
      'We work with languages and frameworks like JavaScript, React, Python, Java, C#, Next.js, Tailwind, HTML, CSS, and much more',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#f97316',
    gradient: 'from-orange-500/40 to-transparent',
    icon: Code2,
    image:
      '/images/stock/programming-background-with-person-working-with-codes-computer-scaled-1.webp',
    bannerImage: '/images/covers/web-development.jpeg',
    items: [
      {
        id: 1,
        title: 'Queridas Compras',
        description:
          'Site de vitrine online desenvolvido em Next.js para diversas lojas regionais de João Pessoa, PB',
        description_en:
          'Online showcase site built in Next.js connecting regional shops in João Pessoa, PB',
        image: '/success-cases/queridas-compras.webp',
        url: 'https://queridascompras.com.br/',
        subcategory: 'Next.js',
      },
      {
        id: 2,
        title: 'MariDicas',
        description:
          'Plataforma de Economia Inteligente desenvolvida em Next.js, com ofertas curadas da Amazon e dicas de compra',
        description_en:
          'Smart-savings platform built in Next.js, featuring curated Amazon deals and shopping tips',
        image: '/success-cases/MariDicas.jpg',
        url: 'https://maridicas.com.br/',
        subcategory: 'Next.js',
      },
      {
        id: 3,
        title: 'QC Promo',
        description:
          'Site de curadoria de ofertas desenvolvido em Next.js, com achados escolhidos a dedo na Amazon, Mercado Livre, Shopee e Cobasi, vitrines por loja e categoria, filtros por perfil de compra e o assistente Farejador IA',
        description_en:
          'Deal-curation site built in Next.js, with hand-picked finds from Amazon, Mercado Livre, Shopee and Cobasi, store and category showcases, shopper-profile filters and the Farejador AI assistant',
        image: '/images/projects/web/qcpromo.webp',
        url: 'https://qcpromo.com.br/',
        subcategory: 'Next.js',
      },
      {
        id: 4,
        title: COMING_SOON_PT,
        title_en: COMING_SOON_EN,
        description: COMING_SOON_PT,
        description_en: COMING_SOON_EN,
        image: '/',
      },
    ],
  },
  {
    id: 2,
    title: 'Desenvolvimento de Software',
    title_en: 'Software Development',
    category: 'Desenvolvimento de Software',
    category_en: 'Software Development',
    description: 'Desenvolvimento nativo com Rust, C++, WinUI e Razor',
    description_en: 'Native development with Rust, C++, WinUI and Razor',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#eab308',
    gradient: 'from-yellow-500/40 to-transparent',
    icon: Code2,
    image: '/images/stock/photo-1484417894907-623942c8ee29.webp',
    bannerImage: '/images/covers/software-development.jpeg',
    items: [
      {
        id: 1,
        title: 'Volumen',
        description:
          'Baixe, organize e ouça: vídeos, músicas e playlists num app só, no computador e no celular. No Windows é nativo em Rust, com download de qualquer site que o yt-dlp aceita, biblioteca, player e 48 temas; no Android, em Kotlin. Os dois se sincronizam pelo seu Wi-Fi, sem conta e sem rastreamento',
        description_en:
          'Download, organize and listen: videos, music and playlists in one app, on your computer and your phone. On Windows it is native Rust, downloading from any site yt-dlp supports, with a library, a player and 48 themes; on Android it is Kotlin. The two sync over your own Wi-Fi, with no account and no tracking',
        url: 'https://github.com/Lumen-Connection/lumen-stream',
        downloadUrl: '/api/download/volumen',
        image: '/images/projects/software/volumen-inicio.webp',
        subcategory: 'Rust',
        tags: ['Kotlin'],
      },
      {
        id: 2,
        title: 'Lumen Chat',
        description:
          'Cliente de chat com IA leve e nativo para Windows desenvolvido em Rust, se conecta ao OpenRouter para acesso a inúmeros modelos de linguagem através de uma interface única e limpa, com armazenamento seguro de chaves de API via Windows Credential Manager',
        description_en:
          'Lightweight native Windows AI chat client built in Rust. Connects to OpenRouter for access to a wide range of language models through a single, clean interface, with API keys stored securely in the Windows Credential Manager',
        url: 'https://github.com/Lumen-Connection/lumenchat',
        downloadUrl: '/api/download/lumen-chat',
        image: '/images/projects/software/LumenChat-Banner.webp',
        imageFit: 'contain',
        desktopOnly: true,
        subcategory: 'Rust',
      },
    ],
  },
  {
    id: 10,
    title: 'Inteligência Artificial',
    title_en: 'Artificial Intelligence',
    category: 'Inteligência Artificial',
    category_en: 'Artificial Intelligence',
    description:
      'Assistentes de IA integrados a sites e sistemas, que conversam com o usuário e consultam os dados do próprio negócio',
    description_en:
      'AI assistants built into websites and systems, chatting with users and querying the business’s own data',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#a855f7',
    gradient: 'from-purple-500/40 to-transparent',
    icon: BrainCircuit,
    image: '/images/projects/ai/farejador-cover.webp',
    bannerImage: '/images/projects/ai/farejador-cover.webp',
    showInHero: false,
    items: [
      {
        id: 1,
        title: 'Farejador IA — QC Promo',
        description:
          'Assistente de compras com IA dentro do QC Promo: a pessoa descreve o que procura em linguagem natural ("tênis de corrida até R$150") e o Farejador, com OpenAI e Algolia, consulta o catálogo do site para indicar produtos e encontrar os preços mais baixos',
        description_en:
          'AI shopping assistant inside QC Promo: shoppers describe what they want in plain language ("running shoes under R$150") and the Farejador, powered by OpenAI and Algolia, queries the site’s catalog to recommend products and sniff out the lowest prices',
        image: '/images/projects/ai/farejador-cover.webp',
        url: 'https://qcpromo.com.br/',
        subcategory: 'Assistente de compras',
        subcategory_en: 'Shopping assistant',
      },
    ],
  },
  {
    id: 3,
    title: 'Desenvolvimento Mobile',
    title_en: 'Mobile Development',
    category: 'Desenvolvimento Mobile',
    category_en: 'Mobile Development',
    description: 'Criação rápida usando frameworks como Flutter, React Native e Kotlin',
    description_en: 'Fast development with frameworks like Flutter, React Native and Kotlin',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#22c55e',
    gradient: 'from-green-500/40 to-transparent',
    icon: Smartphone,
    image: '/images/stock/02-desenvolvimento-mobile.webp',
    bannerImage: '/images/covers/mobile-development.jpeg',
    items: [
      {
        id: 1,
        title: COMING_SOON_PT,
        title_en: COMING_SOON_EN,
        description: COMING_SOON_PT,
        description_en: COMING_SOON_EN,
        image: '/',
      },
    ],
  },
  {
    id: 4,
    title: 'Edição de Vídeo e Mídia Social',
    title_en: 'Video Editing & Social Media',
    category: 'Edição de Vídeo e Mídia Social',
    category_en: 'Video Editing & Social Media',
    description:
      'Edição profissional de vídeos com Adobe Premiere Pro, After Effects, FilmCraft, EffectCraft e Blender — incluindo conteúdo para YouTube, Shorts, reels, stories e outras mídias sociais',
    description_en:
      'Professional video editing with Adobe Premiere Pro, After Effects, FilmCraft, EffectCraft and Blender — including YouTube content, Shorts, Reels, stories and other social formats',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#3b82f6',
    gradient: 'from-blue-500/40 to-transparent',
    icon: Video,
    image: '/images/stock/photo-1614963326505-843868e1d83a.webp',
    bannerImage: '/images/covers/video-editor.jpeg',
    items: [
      {
        id: 1,
        title: '"CRIEI UMA ANIMAÇÃO DE HOMEM-ARANHA: UM NOVO DIA NO BLENDER 3D"',
        title_en: '"I MADE A SPIDER-MAN: BRAND NEW DAY ANIMATION IN BLENDER 3D"',
        description:
          'O vídeo do canal Universo Nerdístico Studios foi realizado através do Adobe Premiere Pro, com um estilo de edição altamente dinâmico',
        description_en:
          'Video produced for the Universo Nerdístico Studios channel, edited in Adobe Premiere Pro with a highly dynamic style',
        image: '/images/projects/video-editing/video-edicao.webp',
        url: 'https://www.youtube.com/watch?v=7WwPkAa9kZQ',
        subcategory: 'Adobe Premiere Pro',
      },
      {
        id: 2,
        title: 'DylannArts - Adesivos Copa do Mundo 2026',
        title_en: 'DylannArts — 2026 World Cup Stickers',
        description: 'Edição de vídeo comercial do DylannArts',
        description_en: 'Commercial video edit for DylannArts',
        image: '/videos/projects/adesivos-copa-mundo-fifa.webm',
        poster: '/videos/posters/adesivos-copa-mundo-fifa.webp',
        url: 'https://www.instagram.com/reel/DXnNKkkEY_6/?igsh=cm5xMTlkdjdrcnZ4',
        subcategory: 'Adobe After Effects',
      },
      {
        id: 3,
        title: 'Farejador IA — Vídeo promocional',
        title_en: 'Farejador AI — Promo video',
        description:
          'Vídeo vertical de lançamento do Farejador IA, o assistente de compras do QC Promo, produzido com FilmCraft e EffectCraft',
        description_en:
          'Vertical launch video for Farejador AI, the QC Promo shopping assistant, produced with FilmCraft and EffectCraft',
        image: '/images/projects/video-editing/farejador-ia.webp',
        poster: '/videos/posters/farejador-ia.webp',
        videoUrl: '/videos/projects/farejador-ia.webm',
        subcategory: 'FilmCraft',
        tags: CRAFT_TOOLS,
      },
      {
        id: 12,
        title: 'Queridas Compras — O ponto de partida',
        title_en: 'Queridas Compras — The Starting Point',
        description:
          'Filme de 20 segundos em motion graphics para o Queridas Compras: um círculo que não sai do lugar vira xícara, moeda, relógio, bússola e planeta, no ritmo da trilha, até revelar a marca',
        description_en:
          '20-second motion graphics film for Queridas Compras: a circle that never leaves its place becomes a cup, a coin, a watch, a compass and a planet, in time with the soundtrack, until it reveals the brand',
        image: '/images/projects/video-editing/ponto-de-partida.webp',
        poster: '/videos/posters/ponto-de-partida.webp',
        videoUrl: '/videos/projects/ponto-de-partida.webm',
        subcategory: 'Motion Graphics',
      },
      {
        id: 14,
        title: 'Farisco — Comercial',
        title_en: 'Farisco — Commercial',
        description:
          'Comercial vertical do Farisco, o assistente de compras do Queridas Compras: o cachorro da marca segue uma bolinha vermelha entre produtos flutuantes até encontrar a oferta. Cenas em Blender e títulos em EffectCraft',
        description_en:
          'Vertical commercial for Farisco, the Queridas Compras shopping assistant: the brand’s dog follows a red ball through floating products until it finds the deal. Scenes in Blender and titles in EffectCraft',
        image: '/images/projects/3d/farisco.webp',
        poster: '/videos/posters/farisco.webp',
        videoUrl: '/videos/projects/farisco.webm',
        subcategory: 'Motion Graphics',
        tags: ['EffectCraft'],
      },
      {
        id: 13,
        title: 'Feliz Natal — Queridas Compras',
        title_en: 'Merry Christmas — Queridas Compras',
        description:
          'Animação vertical de Natal para as redes do Queridas Compras, com vela, pinheiro e presentes em textura de papel recortado, produzida com FilmCraft e EffectCraft',
        description_en:
          'Vertical Christmas animation for Queridas Compras social media, with a candle, a pine tree and gifts in a cut-paper texture, produced with FilmCraft and EffectCraft',
        image: '/images/projects/video-editing/feliz-natal-queridas-compras.webp',
        poster: '/videos/posters/feliz-natal-queridas-compras.webp',
        videoUrl: '/videos/projects/feliz-natal-queridas-compras.webm',
        subcategory: 'Motion Graphics',
        tags: CRAFT_TOOLS,
      },
    ],
  },
  {
    id: 5,
    title: 'Design Gráfico, Branding e Identidade Visual',
    title_en: 'Graphic Design, Branding & Visual Identity',
    category: 'Design Gráfico, Branding e Identidade Visual',
    category_en: 'Graphic Design, Branding & Visual Identity',
    description:
      'Design de logos, banners, cartões de visitas e outros materiais gráficos para empresas e indivíduos',
    description_en:
      'Logos, banners, business cards and other graphic materials for businesses and individuals',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#a855f7',
    gradient: 'from-purple-500/40 to-transparent',
    icon: Heart,
    image: '/images/stock/photo-1506097425191-7ad538b29cef.webp',
    bannerImage: '/images/covers/design.jpeg',
    items: [
      {
        id: 1,
        title: 'DemoDisc — Retro Gaming Tipsheet',
        description:
          'Revista digital colaborativa de jogos retrô. Leitores escrevem os artigos, votam em rankings ao vivo e debatem em polls, embalados na estética chunky-neon dos magazines de games de 1997 — Bungee, halftone, CRT scanlines, starbursts e tipografia de banca de jornal',
        description_en:
          'Community-driven retro gaming magazine. Readers write the articles, vote on live rankings and argue in the polls — wrapped in the chunky, neon, starburst-stamped energy of a 1997 newsstand cover.',
        image: '/images/projects/design/DemoDisc/DemoDiscHome.png',
        gallery: [
          '/images/projects/design/DemoDisc/DemoDiscHome.png',
          '/images/projects/design/DemoDisc/DemoDiscHome2.png',
          '/images/projects/design/DemoDisc/DemoDiscHome3.png',
          '/images/projects/design/DemoDisc/DemoDiscHomeFooter.png',
          '/images/projects/design/DemoDisc/DemoDiscRankings.png',
          '/images/projects/design/DemoDisc/DemoDiscRankings2.png',
          '/images/projects/design/DemoDisc/DemoDiscPolls.png',
          '/images/projects/design/DemoDisc/DemoDiscPolls2.png',
          '/images/projects/design/DemoDisc/DemoDiscPolls3.png',
        ],
        subcategory: 'Web Design',
        subcategory_en: 'Web Design',
      },
      {
        id: 2,
        title: 'Logo Queridas Compras (QC) Motion Design',
        title_en: 'Queridas Compras (QC) Logo — Motion Design',
        description: 'Feito em Adobe After Effects',
        description_en: 'Crafted in Adobe After Effects',
        image: '/images/projects/design/logo-qc-motion-design.webm',
        subcategory: 'Motion Graphics/Design',
        subcategory_en: 'Motion Graphics/Design',
      },
      {
        id: 3,
        title: 'Volumen — Identidade Visual',
        title_en: 'Volumen — Visual Identity',
        description:
          'Marca do Volumen, o app que juntou o Lumen Stream e o Lumen Music. O nome guarda Lumen inteiro e, em latim, quer dizer rolo, as voltas de uma serpente. O símbolo é uma cobra inspirada no Boitatá, enrolada no que é seu, em turquesa sobre preto, com letreiro próprio e peças para loja, GitHub e redes.',
        description_en:
          'Brand for Volumen, the app that merged Lumen Stream and Lumen Music. The name holds the whole of Lumen and, in Latin, means a scroll, the coils of a snake. The symbol is a snake inspired by the Boitatá, coiled around what is yours, in turquoise on black, with its own lettering and pieces for the store, GitHub and social media.',
        image: '/images/projects/branding/volumen/volumen-capa.webp',
        imageFit: 'contain',
        gallery: [
          '/images/projects/branding/volumen/volumen-capa.webp',
          '/images/projects/branding/volumen/volumen-novo-nome.webp',
          '/images/projects/branding/volumen/volumen-muda-de-pele.webp',
          '/images/projects/branding/volumen/volumen-story.webp',
          '/images/projects/branding/volumen/volumen-loja.webp',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 5,
        title: 'Logo DemoDisc',
        description: 'Identidade visual do logo da revista digital DemoDisc',
        description_en: 'Visual identity for the DemoDisc digital magazine logo',
        image: '/images/projects/branding/DemoDisc/demodisc-logo.png',
        imageFit: 'contain',
        gallery: [
          '/images/projects/branding/DemoDisc/demodisc-logo.png',
          '/images/projects/branding/DemoDisc/demodisc-logo-transparent.png',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 7,
        title: 'Altlab — Identidade Visual',
        title_en: 'Altlab — Visual Identity',
        description:
          'Kit de marca da Altlab, curadoria de moda alternativa para qualquer corpo e gênero. Logotipo ALTL∀B desenhado à mão, com o A invertido como monograma, paleta preto e osso, algarismos próprios para os preços, área de proteção, usos incorretos, templates de post e destaques para as redes.',
        description_en:
          'Brand kit for Altlab, an alternative fashion curation for every body and gender. A hand-drawn ALTL∀B wordmark with the inverted A as its monogram, a black-and-bone palette, custom numerals for prices, clear space, misuse rules, post templates and social highlights.',
        image: '/images/projects/branding/Altlab/altlab-capa.webp',
        gallery: [
          '/images/projects/branding/Altlab/altlab-capa.webp',
          '/images/projects/branding/Altlab/altlab-construcao.webp',
          '/images/projects/branding/Altlab/altlab-paleta.webp',
          '/images/projects/branding/Altlab/altlab-algarismos.webp',
          '/images/projects/branding/Altlab/altlab-protecao.webp',
          '/images/projects/branding/Altlab/altlab-usos-incorretos.webp',
          '/images/projects/branding/Altlab/altlab-templates.webp',
          '/images/projects/branding/Altlab/altlab-redes.webp',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 8,
        title: 'Achadinho — Identidade Visual',
        title_en: 'Achadinho — Visual Identity',
        description:
          'Marca de um grupo de ofertas no WhatsApp: etiqueta com "a!" como símbolo, nome em Fraunces itálico, paleta coral, vinho, pêssego e creme, e o modelo da imagem de oferta, preenchido automaticamente com foto, preço e desconto.',
        description_en:
          'Brand for a WhatsApp deals group: a price tag with "a!" as its symbol, the name set in Fraunces italic, a coral, wine, peach and cream palette, and the deal image template, filled in automatically with photo, price and discount.',
        image: '/images/projects/branding/Achadinho/achadinho-capa.webp',
        gallery: [
          '/images/projects/branding/Achadinho/achadinho-capa.webp',
          '/images/projects/branding/Achadinho/achadinho-avatar.webp',
          '/images/projects/branding/Achadinho/achadinho-cores-tipografia.webp',
          '/images/projects/branding/Achadinho/achadinho-modelo-oferta.webp',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 9,
        title: 'Aromas Brasil — Identidade Visual',
        title_en: 'Aromas Brasil — Visual Identity',
        description:
          'Logo e banners da Aromas Brasil, loja de perfumaria brasileira no Queridas Compras. No nome, a barriga do "a" virou uma folha, e a letra sozinha serve de símbolo. Verde-mata, vinho, creme e barro vestem os banners da loja e da home, a abertura do Instagram e o convite do grupo no WhatsApp.',
        description_en:
          'Logo and banners for Aromas Brasil, a Brazilian perfumery shop on Queridas Compras. In the name, the bowl of the "a" became a leaf, and that letter also works alone as the symbol. Forest green, wine, cream and clay dress the shop and home banners, the Instagram opener and the WhatsApp group invite.',
        image: '/images/projects/branding/AromasBrasil/aromas-brasil-capa.webp',
        gallery: [
          '/images/projects/branding/AromasBrasil/aromas-brasil-capa.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-avatar.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-banner-loja.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-home-celular.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-instagram.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-whatsapp.webp',
          '/images/projects/branding/AromasBrasil/aromas-brasil-banner-botanico.webp',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 10,
        title: 'BR Moda — Identidade Visual',
        title_en: 'BR Moda — Visual Identity',
        description:
          'Logo e banners da BR Moda, loja de moda para a família toda no Queridas Compras. O "M" do nome virou a lapela de um paletó. Preto, creme e ocre vestem o banner da loja, o carrossel da home, o post do Instagram e o status do WhatsApp.',
        description_en:
          'Logo and banners for BR Moda, a fashion shop for the whole family on Queridas Compras. The "M" in the name became the lapels of a jacket. Black, cream and ochre dress the shop banner, the home carousel, the Instagram post and the WhatsApp status.',
        image: '/images/projects/branding/BRModa/br-moda-capa.webp',
        gallery: [
          '/images/projects/branding/BRModa/br-moda-capa.webp',
          '/images/projects/branding/BRModa/br-moda-avatar.webp',
          '/images/projects/branding/BRModa/br-moda-logo-claro.webp',
          '/images/projects/branding/BRModa/br-moda-banner-loja.webp',
          '/images/projects/branding/BRModa/br-moda-carrossel.webp',
          '/images/projects/branding/BRModa/br-moda-instagram.webp',
          '/images/projects/branding/BRModa/br-moda-whatsapp.webp',
        ],
        subcategory: 'Branding',
        subcategory_en: 'Branding',
      },
      {
        id: 11,
        title: 'Post de Natal — Queridas Compras',
        title_en: 'Christmas Post — Queridas Compras',
        description:
          'Arte de Natal do Queridas Compras para feed e story: vela, pinheiro e presentes em textura de papel recortado sobre o vermelho da marca, com letreiro em pincel',
        description_en:
          'Queridas Compras Christmas artwork for feed and story: a candle, a pine tree and gifts in a cut-paper texture over the brand red, with brush lettering',
        image: '/images/projects/design/NatalQueridasCompras/feliz-natal-capa.webp',
        gallery: [
          '/images/projects/design/NatalQueridasCompras/feliz-natal-feed.webp',
          '/images/projects/design/NatalQueridasCompras/feliz-natal-story.webp',
        ],
        subcategory: 'Mídia Social',
        subcategory_en: 'Social Media',
      },
    ],
  },
  {
    id: 6,
    title: 'Posters',
    title_en: 'Posters',
    category: 'Posters',
    category_en: 'Posters',
    description:
      'Criação de posters artísticos e ilustrações digitais com identidade visual marcante',
    description_en: 'Artistic posters and digital illustrations with a strong visual identity',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#f43f5e',
    gradient: 'from-rose-500/40 to-transparent',
    icon: Palette,
    image: '/',
    bannerImage: '/images/covers/posters.jpeg',
    showInHero: false,
    items: [
      {
        id: 1,
        title: '"Um Novo Dia"',
        title_en: '"Brand New Day"',
        description: 'Homem-Aranha Inspirado em The Amazing Spider-Man N° 345 vs Boomerang',
        description_en: 'Spider-Man inspired by The Amazing Spider-Man #345 vs Boomerang',
        image: '/images/projects/posters/homem-aranha-amazing-345.png',
        imageOrientation: 'portrait',
        url: 'https://www.instagram.com/p/DWKfZoNlGZJ/',
        subcategory: 'Homem-Aranha',
        subcategory_en: 'Spider-Man',
      },
      {
        id: 2,
        title: 'Poster feito por Gabriel Dias',
        title_en: 'Poster by Gabriel Dias',
        description: 'SPIDER-MAN: Brand New Day',
        description_en: 'SPIDER-MAN: Brand New Day',
        image: '/images/projects/posters/spider-man-brand-new-day.png',
        imageOrientation: 'portrait',
        url: 'https://www.instagram.com/p/DNHN7y3tMFn/',
        subcategory: 'Homem-Aranha',
        subcategory_en: 'Spider-Man',
      },
      {
        id: 3,
        title: '"Recomeço"',
        title_en: '"Fresh Start"',
        description: 'Homem-Aranha: Um Novo Dia - 30 de julho 🎬',
        description_en: 'Spider-Man: Brand New Day — July 30 🎬',
        image: '/images/projects/posters/recomeco.jpeg',
        imageOrientation: 'portrait',
        url: 'https://www.instagram.com/p/DWVBuLqlD6y/?igsh=MW11YTgzdHVqYTNkcA==',
        subcategory: 'Homem-Aranha',
        subcategory_en: 'Spider-Man',
      },
    ],
  },
  {
    id: 7,
    title: 'Modelagem 3D',
    title_en: '3D Modeling',
    category: 'Modelagem 3D',
    category_en: '3D Modeling',
    description:
      'Modelagem, texturização e renderização 3D com Blender, incluindo personagens, cenários e objetos',
    description_en:
      '3D modeling, texturing and rendering with Blender — including characters, environments and objects',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#06b6d4',
    gradient: 'from-cyan-500/40 to-transparent',
    icon: Box,
    image: '/images/stock/pexels-cottonbro-7504746-1170x700.webp',
    bannerImage: '/images/covers/blender-3d.jpeg',
    showInHero: true,
    items: [
      {
        id: 4,
        title: 'Farisco — Comercial 3D',
        title_en: 'Farisco — 3D Commercial',
        description:
          'Comercial vertical do Farisco, o assistente de compras do Queridas Compras: o cachorro da marca segue uma bolinha vermelha entre produtos flutuantes até encontrar a oferta. Cenas em Blender e títulos em EffectCraft',
        description_en:
          'Vertical commercial for Farisco, the Queridas Compras shopping assistant: the brand’s dog follows a red ball through floating products until it finds the deal. Scenes in Blender and titles in EffectCraft',
        image: '/images/projects/3d/farisco.webp',
        poster: '/videos/posters/farisco.webp',
        videoUrl: '/videos/projects/farisco.webm',
        subcategory: 'Blender',
      },
      {
        id: 1,
        title: 'Ferrari Comercial Trailer',
        title_en: 'Ferrari Commercial Trailer',
        description: 'Modelagem, animação e renderização 3D desenvolvido em Blender',
        description_en: '3D modeling, animation and rendering built in Blender',
        image: '/videos/banners/ferrari-comercial-trailer.webm',
        poster: '/videos/posters/ferrari-comercial-trailer.webp',
        subcategory: 'Blender',
      },
      {
        id: 2,
        title: 'Intro Lumen Connection',
        description:
          'Vinheta oficial da Lumen Connection: feixes de luz atravessam a névoa até revelar a marca. Modelagem, iluminação volumétrica e animação em Blender',
        description_en:
          'The official Lumen Connection ident: beams of light cut through the fog to reveal the brand. Modeling, volumetric lighting and animation in Blender',
        image: '/videos/projects/lumen-intro-alt2.webm',
        poster: '/videos/posters/lumen-intro-alt2.webp',
        videoUrl: '/videos/projects/lumen-intro-alt2.webm',
        subcategory: 'Blender',
      },
      {
        id: 3,
        title: 'Intro Lumen Connection — Versão espacial',
        title_en: 'Lumen Connection Intro — Space version',
        description:
          'Versão alternativa da vinheta: o losango da marca surge refletido em um cenário espacial antes do logotipo. Modelagem, animação e renderização em Blender',
        description_en:
          'Alternate version of the ident: the brand diamond rises, mirrored, in a space scene before the wordmark. Modeling, animation and rendering in Blender',
        image: '/videos/projects/lumen-intro.webm',
        poster: '/videos/posters/lumen-intro.webp',
        videoUrl: '/videos/projects/lumen-intro.webm',
        subcategory: 'Blender',
      },
    ],
  },
  {
    id: 8,
    title: 'Edição de VFX',
    title_en: 'VFX Editing',
    category: 'Edição de VFX',
    category_en: 'VFX Editing',
    description:
      'Criação de efeitos visuais com After Effects, Blender e outras ferramentas profissionais de VFX',
    description_en:
      'Visual effects with After Effects, Blender and other professional VFX tools',
    stats: STATS_PT,
    stats_en: STATS_EN,
    color: '#f59e0b',
    gradient: 'from-amber-500/40 to-transparent',
    icon: Sparkles,
    image: '/images/stock/video_editing-1-scaled.webp',
    bannerImage: '/images/covers/vfx.jpeg',
    showInHero: true,
    items: [
      {
        id: 1,
        title: COMING_SOON_PT,
        title_en: COMING_SOON_EN,
        description: COMING_SOON_PT,
        description_en: COMING_SOON_EN,
        image: '/',
      },
    ],
  },
]

export const heroProjects: Project[] = projects.filter((p) => p.showInHero !== false)
export const sectionProjects: Project[] = projects.filter((p) => !p.heroOnly)

export type { Project, ProjectItem, TimelineStep }
