import type { Locale } from '@/lib/i18n/translations'

/**
 * Apps da Lumen Connection listados em /downloads. Textos baseados no README
 * de cada repositório. Versão, tamanho e links vêm das releases do GitHub
 * (src/lib/releases.ts): publicar uma release nova atualiza a página sozinha.
 */

export type AppPlatform = 'windows' | 'linux' | 'android'

type Localized<T> = Record<Locale, T>

export type AppBuild = {
  platform: AppPlatform
  /** Repositório em github.com/Lumen-Connection que publica esta versão. */
  repo: string
  /** Padrões do arquivo recomendado, do preferido para o menos preferido. */
  assets: RegExp[]
}

export type LumenApp = {
  slug: string
  name: string
  icon: string
  description: Localized<string>
  features: Localized<string[]>
  /** O que a pessoa precisa ter para o app funcionar. */
  requirements: Localized<string>
  license: string
  builds: AppBuild[]
}

/** Instalador primeiro; pacote compactado só quando não há instalador. */
const WINDOWS = [/setup.*\.exe$/i, /\.msi$/i, /\.exe$/i, /\.7z$/i, /\.zip$/i]
const LINUX = [/\.deb$/i, /\.appimage$/i]
/** arm64-v8a cobre praticamente todos os celulares atuais. */
const ANDROID = [/arm64-v8a.*\.apk$/i, /universal.*\.apk$/i, /\.apk$/i]

export const lumenApps: LumenApp[] = [
  {
    slug: 'lumen-stream',
    name: 'Lumen Stream',
    icon: '/images/apps/lumen-stream.webp',
    description: {
      pt: 'Cole um link, escolha o formato e o vídeo ou áudio vai para uma biblioteca no seu aparelho.',
      en: 'Paste a link, pick a format, and the video or audio goes into a library on your device.',
    },
    features: {
      pt: [
        'Baixa vídeo, áudio, legendas e playlists inteiras',
        'Retoma a fila de downloads de onde parou',
        'Não coleta dados: o histórico fica só com você',
      ],
      en: [
        'Downloads video, audio, subtitles and full playlists',
        'Picks the download queue up where it stopped',
        'Collects no data: your history stays with you',
      ],
    },
    requirements: {
      pt: 'no PC, Windows 10 ou mais recente e o Visual C++ 2015–2022 x64.',
      en: 'on PC, Windows 10 or later and Visual C++ 2015–2022 x64.',
    },
    license: 'AGPL-3.0',
    builds: [
      { platform: 'windows', repo: 'lumen-stream', assets: WINDOWS },
      { platform: 'android', repo: 'lumen-stream-mobile', assets: ANDROID },
    ],
  },
  {
    slug: 'lumen-music',
    name: 'Lumen Music',
    icon: '/images/apps/lumen-music.webp',
    description: {
      pt: 'Player para as músicas que estão no seu computador e no seu celular, com a mesma biblioteca nos dois.',
      en: 'A player for the music on your computer and your phone, with the same library on both.',
    },
    features: {
      pt: [
        'Sincroniza o celular com o PC pelo Wi-Fi de casa',
        'Importa playlists do Spotify e do YouTube',
        'Seis paletas de cor, em tema claro, escuro ou de alto contraste',
      ],
      en: [
        'Syncs your phone with your PC over home Wi-Fi',
        'Imports Spotify and YouTube playlists',
        'Six color palettes in light, dark or high contrast',
      ],
    },
    requirements: {
      pt: 'no PC, Windows 10 ou mais recente, de 64 bits.',
      en: 'on PC, 64-bit Windows 10 or later.',
    },
    license: 'AGPL-3.0 (Windows), GPL-3.0 (Android)',
    builds: [
      { platform: 'windows', repo: 'lumen-music', assets: WINDOWS },
      { platform: 'android', repo: 'lumen-music-mobile', assets: ANDROID },
    ],
  },
  {
    slug: 'lumen-sync',
    name: 'Lumen Sync',
    icon: '/images/apps/lumen-sync.svg',
    description: {
      pt: 'Mantém uma pasta igual em todos os seus aparelhos. O que entra em um aparece nos outros.',
      en: 'Keeps a folder identical on all your devices. What you add on one shows up on the others.',
    },
    features: {
      pt: [
        'Envia direto de um aparelho para o outro',
        'Criptografa os arquivos de ponta a ponta',
        'Funciona sem criar conta',
      ],
      en: [
        'Sends straight from one device to another',
        'Encrypts files end to end',
        'Works without creating an account',
      ],
    },
    requirements: {
      pt: 'Windows 10 ou mais recente, Linux de 64 bits (Debian, Ubuntu e derivados) ou Android 8 ou mais recente.',
      en: 'Windows 10 or later, 64-bit Linux (Debian, Ubuntu and derivatives) or Android 8 or later.',
    },
    license: 'AGPL-3.0',
    builds: [
      { platform: 'windows', repo: 'lumen-sync', assets: WINDOWS },
      { platform: 'linux', repo: 'lumen-sync', assets: LINUX },
      { platform: 'android', repo: 'lumen-sync', assets: ANDROID },
    ],
  },
  {
    slug: 'lumen-chat',
    name: 'Lumen Chat',
    icon: '/images/apps/lumen-chat.webp',
    description: {
      pt: 'Converse com modelos da OpenAI, do Google, da Anthropic e de outras empresas em uma janela só.',
      en: 'Chat with models from OpenAI, Google, Anthropic and others in a single window.',
    },
    features: {
      pt: [
        'Troca de modelo sem trocar de app',
        'Aceita anexos na conversa',
        'Guarda sua chave no cofre de credenciais do sistema',
      ],
      en: [
        'Switches models without switching apps',
        'Takes attachments in the conversation',
        'Keeps your key in the system credential vault',
      ],
    },
    requirements: {
      pt: 'Windows 10 ou mais recente, Visual C++ 2015–2022 x64 e uma chave de API da OpenRouter.',
      en: 'Windows 10 or later, Visual C++ 2015–2022 x64 and an OpenRouter API key.',
    },
    license: 'AGPL-3.0',
    builds: [{ platform: 'windows', repo: 'lumenchat', assets: WINDOWS }],
  },
  {
    slug: 'orbit',
    name: 'Orbit',
    icon: '/images/apps/orbit.webp',
    description: {
      pt: 'Reúne um chat de IA e um ambiente de programação com agentes. Ainda em teste: espere falhas.',
      en: 'Brings together an AI chat and a coding environment with agents. Still in testing: expect bugs.',
    },
    features: {
      pt: ['Modo Chat, com busca na web', 'Modo Coder, com vários agentes trabalhando no código'],
      en: ['Chat Mode, with web search', 'Coder Mode, with several agents working on the code'],
    },
    requirements: {
      pt: 'Windows 11, Visual C++ 2015–2022 x64 e uma chave de API da OpenRouter, da Anthropic ou da OpenAI.',
      en: 'Windows 11, Visual C++ 2015–2022 x64 and an OpenRouter, Anthropic or OpenAI API key.',
    },
    license: 'AGPL-3.0',
    builds: [{ platform: 'windows', repo: 'Orbit', assets: WINDOWS }],
  },
]
