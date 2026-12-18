import type { AppPlatform, LumenApp } from '@/data/apps'

const ORG_URL = 'https://github.com/Lumen-Connection'
const API_URL = 'https://api.github.com/repos/Lumen-Connection'

export type GithubAsset = {
  name: string
  browser_download_url: string
  size: number
  digest?: string | null
}

export type GithubRelease = {
  tag_name: string
  draft: boolean
  prerelease: boolean
  assets: GithubAsset[]
}

export type AppFile = { name: string; url: string; size: number; sha256: string | null }

export type AppDownload = {
  platform: AppPlatform
  repoUrl: string
  /** Link direto do arquivo, ou a página de releases quando o GitHub não respondeu. */
  url: string
  /** null = não deu para consultar a release; a página mostra só o link. */
  file: AppFile | null
  version: string | null
  beta: boolean
}

export type ResolvedApp = LumenApp & {
  downloads: AppDownload[]
  /** Todos os arquivos das releases atuais do app, inclusive os recomendados. */
  files: AppFile[]
}

/** A release estável mais recente; sem nenhuma, a prévia mais recente. */
export function pickRelease(releases: GithubRelease[]): GithubRelease | null {
  const published = releases.filter((r) => !r.draft && r.assets.length > 0)
  return published.find((r) => !r.prerelease) ?? published[0] ?? null
}

/** Primeiro arquivo que casa com o padrão de maior preferência. */
export function pickAsset<T extends { name: string }>(assets: T[], patterns: RegExp[]): T | null {
  for (const pattern of patterns) {
    const match = assets.find((a) => pattern.test(a.name))
    if (match) return match
  }
  return null
}

function toFile(asset: GithubAsset): AppFile {
  return {
    name: asset.name,
    url: asset.browser_download_url,
    size: asset.size,
    sha256: asset.digest?.match(/^sha256:([a-f0-9]{64})$/i)?.[1] ?? null,
  }
}

export function resolveApp(
  app: LumenApp,
  releases: Record<string, GithubRelease | null>,
): ResolvedApp {
  const downloads = app.builds.map((build): AppDownload => {
    const repoUrl = `${ORG_URL}/${build.repo}`
    const release = releases[build.repo]
    const asset = release ? pickAsset(release.assets, build.assets) : null
    if (!release || !asset) {
      return {
        platform: build.platform,
        repoUrl,
        url: `${repoUrl}/releases`,
        file: null,
        version: null,
        beta: false,
      }
    }
    return {
      platform: build.platform,
      repoUrl,
      url: asset.browser_download_url,
      file: toFile(asset),
      // "v1.0.0-beta" vira "1.0.0": o botão já diz que é beta.
      version: release.tag_name.replace(/^v/i, '').replace(/-beta$/i, ''),
      beta: release.prerelease,
    }
  })

  const repos = [...new Set(app.builds.map((b) => b.repo))]
  const files = repos.flatMap((repo) =>
    (releases[repo]?.assets ?? []).filter((a) => !/sha256sums/i.test(a.name)).map(toFile),
  )

  return { ...app, downloads, files }
}

async function fetchRelease(repo: string): Promise<GithubRelease | null> {
  const headers: Record<string, string> = {
    Accept: 'application/vnd.github+json',
    'User-Agent': 'lumen-connection-site',
  }
  if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`

  try {
    // As 5 mais recentes bastam para achar uma estável (ou a prévia, se não houver).
    const res = await fetch(`${API_URL}/${repo}/releases?per_page=5`, {
      headers,
      signal: AbortSignal.timeout(5000),
      // 10 min: uma release nova aparece logo. São 5 repositórios, ou 30 consultas
      // por hora, dentro das 60 que a API permite sem GITHUB_TOKEN.
      next: { revalidate: 600 },
    })
    if (!res.ok) return null
    return pickRelease((await res.json()) as GithubRelease[])
  } catch {
    return null
  }
}

/** Apps com os downloads da release atual de cada repositório. Nunca lança. */
export async function resolveApps(apps: LumenApp[]): Promise<ResolvedApp[]> {
  const repos = [...new Set(apps.flatMap((app) => app.builds.map((b) => b.repo)))]
  const entries = await Promise.all(
    repos.map(async (repo) => [repo, await fetchRelease(repo)] as const),
  )
  const releases = Object.fromEntries(entries)
  return apps.map((app) => resolveApp(app, releases))
}
