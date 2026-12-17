import { test, describe } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { lumenApps } from '../../src/data/apps.ts'
import { detectPlatform } from '../../src/lib/platform.ts'
import { pickAsset, pickRelease, resolveApp, type GithubRelease } from '../../src/lib/releases.ts'

const release = (tag: string, names: string[], extra: Partial<GithubRelease> = {}): GithubRelease => ({
  tag_name: tag,
  draft: false,
  prerelease: false,
  assets: names.map((name) => ({ name, browser_download_url: `https://example.test/${name}`, size: 1_000_000 })),
  ...extra,
})

const app = (slug: string) => lumenApps.find((a) => a.slug === slug)!
const APKS = ['app-armeabi-v7a-release.apk', 'app-universal-release.apk', 'app-x86_64-release.apk', 'app-arm64-v8a-release.apk']

describe('pickRelease', () => {
  test('prefers the latest stable over a newer prerelease and ignores drafts', () => {
    const picked = pickRelease([
      release('v3.0.0', ['a.exe'], { draft: true }),
      release('v2.0.0-beta', ['a.exe'], { prerelease: true }),
      release('v1.0.0', ['a.exe']),
    ])
    assert.equal(picked?.tag_name, 'v1.0.0')
  })

  test('falls back to the prerelease when there is no stable', () => {
    assert.equal(pickRelease([release('v1.0.0-beta', ['a.7z'], { prerelease: true })])?.tag_name, 'v1.0.0-beta')
  })

  test('skips releases without files', () => {
    assert.equal(pickRelease([release('v2', []), release('v1', ['a.exe'])])?.tag_name, 'v1')
    assert.equal(pickRelease([]), null)
  })
})

describe('resolveApp with the file names each repo publishes', () => {
  test('Windows gets the installer and Android gets arm64', () => {
    const resolved = resolveApp(app('volumen'), {
      'lumen-stream': release('v1.2.0', ['lumen-stream-windows.zip', 'LumenStream-Setup-1.2.0.exe', 'SHA256SUMS.txt']),
      'lumen-stream-mobile': release('v0.3.0', [...APKS, 'SHA256SUMS.txt']),
    })
    assert.deepEqual(
      resolved.downloads.map((d) => [d.platform, d.file?.name, d.version]),
      [
        ['windows', 'LumenStream-Setup-1.2.0.exe', '1.2.0'],
        ['android', 'app-arm64-v8a-release.apk', '0.3.0'],
      ],
    )
    assert.equal(resolved.files.length, 6, 'checksum files stay out of the list')
  })

  test('Volumen 2.0 offers its own installer, not the copy kept for 1.x updates', () => {
    const [windows] = resolveApp(app('volumen'), {
      'lumen-stream': release('v2.0.0', [
        'lumen-stream-windows.zip',
        'LumenStream-Setup-2.0.0.exe',
        'SHA256SUMS.txt',
        'Volumen-Setup-2.0.0.exe',
      ]),
    }).downloads
    assert.equal(windows.file?.name, 'Volumen-Setup-2.0.0.exe')
    assert.equal(windows.version, '2.0.0')
  })

  test('one repo can serve three platforms', () => {
    const resolved = resolveApp(app('lumen-sync'), {
      'lumen-sync': release('v1.0.1', ['composeApp-release.apk', 'lumen-sync_1.0.1-1_amd64.deb', 'Lumen.Sync-1.0.1.msi']),
    })
    assert.deepEqual(
      resolved.downloads.map((d) => d.file?.name),
      ['Lumen.Sync-1.0.1.msi', 'lumen-sync_1.0.1-1_amd64.deb', 'composeApp-release.apk'],
    )
    assert.equal(resolved.files.length, 3)
  })

  test('marks a prerelease as beta', () => {
    const [download] = resolveApp(app('orbit'), {
      Orbit: release('v1.0.0-beta', ['Orbit.7z'], { prerelease: true }),
    }).downloads
    assert.equal(download.beta, true)
    assert.equal(download.version, '1.0.0')
  })

  test('without release data, links to the releases page', () => {
    const resolved = resolveApp(app('lumen-chat'), {})
    assert.equal(resolved.downloads[0].url, 'https://github.com/Lumen-Connection/lumenchat/releases')
    assert.equal(resolved.downloads[0].file, null)
    assert.deepEqual(resolved.files, [])
  })

  test('pickAsset follows pattern order, not file order', () => {
    assert.equal(pickAsset([{ name: 'a.zip' }, { name: 'a.exe' }], [/\.exe$/, /\.zip$/])?.name, 'a.exe')
    assert.equal(pickAsset([{ name: 'a.txt' }], [/\.exe$/]), null)
  })
})

describe('detectPlatform', () => {
  const cases: [string | null, string | null][] = [
    ['Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', 'windows'],
    ['Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36', 'android'],
    ['Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', 'linux'],
    ['Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)', 'ios'],
    ['Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 'macos'],
    [null, null],
  ]
  for (const [ua, expected] of cases) {
    test(`${ua} → ${expected}`, () => assert.equal(detectPlatform(ua), expected))
  }
})

describe('lumenApps', () => {
  test('slugs, including former ones, are unique and icons exist', () => {
    const slugs = lumenApps.flatMap((a) => [a.slug, ...(a.formerSlugs ?? [])])
    assert.equal(new Set(slugs).size, slugs.length)
    for (const a of lumenApps) assert.ok(existsSync(`public${a.icon}`), a.icon)
  })
})
