export type VisitorPlatform = 'windows' | 'linux' | 'android' | 'macos' | 'ios'

/** Sistema de quem visita, pelo User-Agent. Android vem antes: o UA dele também diz "Linux". */
export function detectPlatform(userAgent: string | null | undefined): VisitorPlatform | null {
  const ua = (userAgent ?? '').toLowerCase()
  if (ua.includes('android')) return 'android'
  if (/iphone|ipad|ipod/.test(ua)) return 'ios'
  if (ua.includes('windows')) return 'windows'
  if (ua.includes('macintosh')) return 'macos'
  if (ua.includes('linux')) return 'linux'
  return null
}
