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
  /** Slugs de nomes anteriores, mantidos como âncoras na página. */
  formerSlugs?: string[]
  description: Localized<string>
  /** Aviso curto sobre o app, como uma troca de nome. */
  note?: Localized<string>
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
    slug: 'volumen',
    // Âncoras antigas (#lumen-stream, #lumen-music) continuam levando a ele.
    formerSlugs: ['lumen-stream', 'lumen-music'],
    name: 'Volumen',
    icon: '/images/apps/volumen.svg',
    description: {
      pt: 'Baixe, organize e ouça. Vídeos, músicas e playlists num app só, no computador e no celular.',
      en: 'Download, organize and listen. Videos, music and playlists in one app, on your computer and your phone.',
    },
    note: {
      pt: 'É o novo nome do Lumen Stream, agora com tudo o que o Lumen Music fazia. No computador, ele traz a biblioteca, as playlists e as curtidas do Lumen Music na primeira vez que abre.',
      en: 'It is the new name of Lumen Stream, now with everything Lumen Music did. On your computer, it brings over your Lumen Music library, playlists and likes the first time it opens.',
    },
    features: {
      pt: [
        'Baixa vídeo, áudio, legendas e playlists de qualquer site que o yt-dlp aceita',
        'Toca suas músicas com playlists, fila e player em tela cheia',
        'Sincroniza o celular com o computador pela sua rede Wi-Fi',
        '48 temas, claros e escuros, e a cor de destaque que você quiser',
      ],
      en: [
        'Downloads video, audio, subtitles and playlists from any site yt-dlp supports',
        'Plays your music with playlists, a queue and a full-screen player',
        'Syncs your phone with your computer over your own Wi-Fi',
        '48 themes, light and dark, and any accent colour you like',
      ],
    },
    requirements: {
      pt: 'no PC, Windows 10 ou mais recente e o Visual C++ 2015–2022 x64; no celular, Android 8 ou mais recente.',
      en: 'on PC, Windows 10 or later and Visual C++ 2015–2022 x64; on your phone, Android 8 or later.',
    },
    license: 'AGPL-3.0',
    // Os repositórios mantiveram o nome antigo para as atualizações não quebrarem.
    builds: [
      // A release também traz LumenStream-Setup, cópia que só a atualização da 1.x procura.
      { platform: 'windows', repo: 'lumen-stream', assets: [/^volumen-setup.*\.exe$/i, ...WINDOWS] },
      { platform: 'android', repo: 'lumen-stream-mobile', assets: ANDROID },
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
    slug: 'zum',
    name: 'Zum',
    icon: '/images/apps/zum.svg',
    description: {
      pt: 'Leia HQ, mangá e livro no celular sem precisar dar zoom. Um quadro por vez, com a letra grande.',
      en: 'Read comics, manga and books on your phone without zooming. One panel at a time, in large type.',
    },
    features: {
      pt: [
        'Divide a página em quadros e mostra cada um na tela inteira',
        'Amplia o balão que você tocar e traduz do inglês sem internet',
        'Acha sozinho os CBZ, CBR, PDF e EPUB do celular e junta os volumes da mesma série',
        'Não pede conta e não envia seus arquivos',
      ],
      en: [
        'Splits the page into panels and shows each one full screen',
        'Enlarges the speech bubble you tap and translates English into Portuguese offline',
        'Finds the CBZ, CBR, PDF and EPUB files on your phone and groups volumes of the same series',
        'Asks for no account and never sends your files',
      ],
    },
    requirements: {
      pt: 'Android 8 ou mais recente. Para traduzir, prefira um celular com mais de 4 GB de memória.',
      en: 'Android 8 or later. To translate, prefer a phone with more than 4 GB of memory.',
    },
    license: 'AGPL-3.0',
    builds: [{ platform: 'android', repo: 'zum', assets: ANDROID }],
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
