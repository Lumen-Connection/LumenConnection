import { NextResponse, type NextRequest } from 'next/server'

// O plugin VLibras (gov.br) carrega assets e o avatar Unity destas origens.
const VLIBRAS = [
  'https://vlibras.gov.br',
  'https://*.vlibras.gov.br',
  'https://cdn.jsdelivr.net',
]

/**
 * Content-Security-Policy com nonce por requisição.
 *
 * O App Router injeta scripts inline (bootstrap/RSC). Para não depender de
 * 'unsafe-inline' em script-src, geramos um nonce aqui; o Next o lê do
 * cabeçalho CSP da requisição e o aplica aos próprios scripts. Com
 * 'strict-dynamic', scripts carregados por scripts confiáveis (VLibras,
 * YouTube iframe_api) também são permitidos.
 */
function buildCsp(nonce: string): string {
  const isDev = process.env.NODE_ENV !== 'production'

  const directives: Record<string, string[]> = {
    'default-src': ["'self'"],
    'script-src': [
      "'self'",
      `'nonce-${nonce}'`,
      "'strict-dynamic'",
      "'wasm-unsafe-eval'",
      ...(isDev ? ["'unsafe-eval'"] : []),
    ],
    // Estilos inline (framer-motion, Radix, VLibras) exigem 'unsafe-inline'.
    'style-src': ["'self'", "'unsafe-inline'", ...VLIBRAS],
    'img-src': ["'self'", 'data:', 'blob:', 'https://i.ytimg.com', ...VLIBRAS],
    'font-src': ["'self'", 'data:', ...VLIBRAS],
    'media-src': ["'self'", 'blob:', 'data:', ...VLIBRAS],
    // blob: para o GLTFLoader ler as texturas embutidas nos modelos 3D
    'connect-src': [
      "'self'",
      'blob:',
      ...VLIBRAS,
      'https://www.youtube.com',
      ...(isDev ? ['ws:'] : []),
    ],
    'frame-src': ['https://www.youtube-nocookie.com', 'https://www.youtube.com', ...VLIBRAS],
    'worker-src': ["'self'", 'blob:'],
    'manifest-src': ["'self'"],
    'object-src': ["'none'"],
    'base-uri': ["'self'"],
    'form-action': ["'self'"],
    'frame-ancestors': ["'none'"],
  }

  const policy = Object.entries(directives)
    .map(([name, values]) => `${name} ${values.join(' ')}`)
    .join('; ')

  return isDev ? policy : `${policy}; upgrade-insecure-requests`
}

export function proxy(request: NextRequest) {
  const nonce = Buffer.from(crypto.randomUUID()).toString('base64')
  const csp = buildCsp(nonce)

  const requestHeaders = new Headers(request.headers)
  requestHeaders.set('x-nonce', nonce)
  requestHeaders.set('Content-Security-Policy', csp)

  const response = NextResponse.next({ request: { headers: requestHeaders } })
  response.headers.set('Content-Security-Policy', csp)
  return response
}

export const config = {
  matcher: [
    {
      // Só páginas HTML: fora API, assets do Next, o jogo estático e
      // qualquer arquivo com extensão (imagens, sw.js, manifest...).
      source:
        '/((?!api|_next/static|_next/image|vice-player|.*\\.[a-zA-Z0-9]+$).*)',
      missing: [
        { type: 'header', key: 'next-router-prefetch' },
        { type: 'header', key: 'purpose', value: 'prefetch' },
      ],
    },
  ],
}
