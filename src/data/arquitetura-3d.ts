/**
 * Exemplos da página de Arquitetura 3D. Todos são projetos demonstrativos,
 * criados pela Lumen Connection, sem cliente real. As imagens são renders
 * em Cycles dos modelos feitos no Blender (tools/arquitetura-3d), os mesmos
 * que o visitante explora em 3D na página.
 */
export type ArchSceneId = 'casa' | 'apartamento' | 'predio' | 'galpao'

type L = { pt: string; en: string }

export type ArchExample = {
  id: ArchSceneId
  name: string
  type: L
  description: L
  specs: L[]
  /** renders: o primeiro é a capa */
  images: { src: string; /** versão com textos em inglês */ srcEn?: string; alt: L }[]
  /** nome de cada vista da cena, na ordem das vistas em scenes/*.ts */
  views: L[]
  /** índice da vista de planta (câmera de cima), quando houver */
  plantaView?: number
  /** o prédio tem escolha de unidade por andar */
  unitPicker?: boolean
}

const img = (file: string) => `/images/arquitetura-3d/${file}.webp`

export const imageSrc = (im: ArchExample['images'][number], locale: 'pt' | 'en') => (locale === 'en' && im.srcEn) || im.src

export const ARCH_EXAMPLES: ArchExample[] = [
  {
    id: 'casa',
    name: 'Casa Jacarandá',
    type: { pt: 'Casa / sobrado', en: 'House' },
    description: {
      pt: 'Sobrado contemporâneo com a área social aberta para o quintal e a piscina, volume superior em balanço revestido de madeira e garagem com pérgola.',
      en: 'A contemporary two-storey house with the living area opening onto the garden and pool, a wood-clad cantilevered upper floor and a carport with a pergola.',
    },
    specs: [
      { pt: '270 m² construídos', en: '270 m² built area' },
      { pt: '2 pavimentos', en: '2 floors' },
      { pt: 'Lote de 26 × 27 m', en: '26 × 27 m lot' },
    ],
    images: [
      { src: img('casa-quintal'), alt: { pt: 'Casa Jacarandá vista do quintal, com piscina e deck', en: 'Casa Jacarandá seen from the garden, with pool and deck' } },
      { src: img('casa-fachada'), alt: { pt: 'Fachada da Casa Jacarandá para a rua, com garagem', en: 'Street facade of Casa Jacarandá, with the carport' } },
      { src: img('casa-interior'), alt: { pt: 'Sala integrada da Casa Jacarandá, com vista para a piscina', en: 'Open-plan living room of Casa Jacarandá, looking out to the pool' } },
      { src: img('casa-deck'), alt: { pt: 'Deck da Casa Jacarandá junto ao pano de vidro', en: 'Deck of Casa Jacarandá next to the glass wall' } },
    ],
    views: [
      { pt: 'Quintal', en: 'Garden' },
      { pt: 'Deck', en: 'Deck' },
      { pt: 'Fachada', en: 'Facade' },
      { pt: 'Vista aérea', en: 'Aerial' },
      { pt: 'Interior', en: 'Interior' },
    ],
  },
  {
    id: 'apartamento',
    name: 'Apartamento Brisa',
    type: { pt: 'Apartamento decorado', en: 'Show apartment' },
    description: {
      pt: 'Apartamento-modelo de lançamento com 2 quartos, sendo 1 suíte, sala integrada à cozinha e varanda gourmet. Mobiliado e visto de cima como planta humanizada.',
      en: 'A launch show apartment with 2 bedrooms (1 en suite), a living room open to the kitchen and a balcony with a barbecue. Furnished and shown from above as a rendered floor plan.',
    },
    specs: [
      { pt: '79 m² de área interna', en: '79 m² interior area' },
      { pt: '2 quartos (1 suíte)', en: '2 bedrooms (1 en suite)' },
      { pt: 'Varanda gourmet de 12 m²', en: '12 m² balcony with barbecue' },
    ],
    images: [
      { src: img('apartamento-planta'), srcEn: img('apartamento-planta-en'), alt: { pt: 'Planta humanizada do Apartamento Brisa, com os ambientes e as áreas', en: 'Rendered floor plan of Apartamento Brisa, with rooms and areas' } },
      { src: img('apartamento-maquete'), alt: { pt: 'Apartamento Brisa em maquete 3D sem forro, mobiliado', en: 'Apartamento Brisa as a furnished 3D cutaway model' } },
      { src: img('apartamento-sala'), alt: { pt: 'Sala e varanda do Apartamento Brisa vistas da cozinha', en: 'Living room and balcony of Apartamento Brisa seen from the kitchen' } },
      { src: img('apartamento-quartos'), alt: { pt: 'Quartos e banheiros do Apartamento Brisa em perspectiva', en: 'Bedrooms and bathrooms of Apartamento Brisa in perspective' } },
    ],
    views: [
      { pt: 'Maquete', en: 'Cutaway' },
      { pt: 'Planta', en: 'Floor plan' },
      { pt: 'Sala', en: 'Living room' },
      { pt: 'Quartos', en: 'Bedrooms' },
    ],
    plantaView: 1,
  },
  {
    id: 'predio',
    name: 'Residencial Mirante',
    type: { pt: 'Prédio residencial', en: 'Residential tower' },
    description: {
      pt: 'Torre de 13 andares sobre pilotis, com piscina, espaço gourmet e playground. No 3D, clique em um andar para ver as unidades, a tipologia e a disponibilidade.',
      en: 'A 13-storey tower on pilotis with a pool, barbecue area and playground. In 3D, click a floor to see its units, layouts and availability.',
    },
    specs: [
      { pt: '13 andares-tipo', en: '13 typical floors' },
      { pt: '4 unidades por andar', en: '4 units per floor' },
      { pt: 'Escolha de unidade no 3D', en: 'Unit selection in 3D' },
    ],
    images: [
      { src: img('predio-torre'), alt: { pt: 'Residencial Mirante com a torre e a área de lazer', en: 'Residencial Mirante with the tower and the leisure area' } },
      { src: img('predio-andar'), alt: { pt: 'Residencial Mirante com um andar destacado para escolher a unidade', en: 'Residencial Mirante with one floor highlighted to pick a unit' } },
      { src: img('predio-lazer'), alt: { pt: 'Área de lazer do Residencial Mirante, com piscina e espaço gourmet', en: 'Leisure area of Residencial Mirante, with pool and barbecue area' } },
      { src: img('predio-rua'), alt: { pt: 'Residencial Mirante visto da calçada', en: 'Residencial Mirante seen from the sidewalk' } },
    ],
    views: [
      { pt: 'Torre', en: 'Tower' },
      { pt: 'Da rua', en: 'From the street' },
      { pt: 'Lazer', en: 'Leisure' },
      { pt: 'Fundos', en: 'Rear' },
    ],
    unitPicker: true,
  },
  {
    id: 'galpao',
    name: 'Centro Logístico Litoral',
    type: { pt: 'Comercial / galpão', en: 'Commercial / warehouse' },
    description: {
      pt: 'Galpão logístico com 8 docas, pátio de manobra, bloco de escritórios em dois pavimentos, portaria e estacionamento.',
      en: 'A logistics warehouse with 8 loading docks, a truck yard, a two-storey office block, a gatehouse and parking.',
    },
    specs: [
      { pt: '2.400 m² de armazém', en: '2,400 m² warehouse' },
      { pt: '12 m de pé-direito', en: '12 m clear height' },
      { pt: '8 docas', en: '8 loading docks' },
    ],
    images: [
      { src: img('galpao-geral'), alt: { pt: 'Centro Logístico Litoral visto do alto, com docas e escritórios', en: 'Centro Logístico Litoral from above, with docks and offices' } },
      { src: img('galpao-docas'), alt: { pt: 'Docas do Centro Logístico Litoral com caminhões', en: 'Loading docks of Centro Logístico Litoral with trucks' } },
      { src: img('galpao-escritorio'), alt: { pt: 'Bloco de escritórios do Centro Logístico Litoral', en: 'Office block of Centro Logístico Litoral' } },
      { src: img('galpao-implantacao'), alt: { pt: 'Implantação do Centro Logístico Litoral vista de cima', en: 'Site plan of Centro Logístico Litoral seen from above' } },
    ],
    views: [
      { pt: 'Geral', en: 'Overview' },
      { pt: 'Escritório', en: 'Offices' },
      { pt: 'Docas', en: 'Docks' },
      { pt: 'Implantação', en: 'Site plan' },
    ],
  },
]

export const ARCH_PATH = { pt: '/arquitetura-3d', en: '/en/architecture-3d' } as const
