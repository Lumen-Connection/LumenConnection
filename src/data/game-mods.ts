/**
 * Mods de jogos listados em /mods. Textos baseados no README de cada
 * repositório — mantenha versão e requisitos em dia com a release.
 */
export type GameMod = {
  id: string
  title: string
  /** Jogo base e a plataforma de mods em que ele roda. */
  game: string
  platform: string
  description: string
  description_en?: string
  image: string
  features: { pt: string[]; en: string[] }
  requirements: { pt: string[]; en: string[] }
  /** Título da lista de destaques; o padrão fala de "raid" (Crashsite). */
  featuresTitle?: { pt: string; en: string }
  /** Download direto (ex.: asset da release); vira o botão principal. */
  downloadUrl?: string
  downloadSize?: string
  /** Aviso curto abaixo do botão (ex.: conteúdo extra baixado pelo instalador). */
  downloadNote?: { pt: string; en: string }
  version?: string
  license?: string
  stack?: string
  repoUrl: string
  repoLabel: string
}

export const gameMods: GameMod[] = [
  {
    id: 'ff7-lumen-edition',
    title: 'Final Fantasy VII: Lumen Edition',
    game: 'Final Fantasy VII',
    platform: 'Steam',
    description:
      'Pack de um clique para o Final Fantasy VII da Steam, uma alternativa ao 7th Heaven com a praticidade em primeiro lugar: um instalador só aplica a tradução PT-BR, o motor gráfico FFNx, uma fonte nova com acentos, cenários e texturas em HD, os 101 vídeos em HD e os personagens 3D do NiNoStyle. O botão Jogar da Steam continua abrindo o jogo original; a Lumen Edition abre por um atalho próprio.',
    description_en:
      "A one-click pack for Final Fantasy VII on Steam, an alternative to 7th Heaven that puts convenience first: a single installer applies the Brazilian Portuguese translation, the FFNx engine, a new font with accents, HD backgrounds and textures, all 101 videos in HD and the NiNoStyle 3D characters. Steam's Play button still opens the original game; the Lumen Edition starts from its own shortcut.",
    image: '/images/mods/ff7-lumen-edition.webp',
    featuresTitle: { pt: 'O que vem no pack', en: 'What is in the pack' },
    features: {
      pt: [
        'Tradução PT-BR completa, a mesma do mod de tradução.',
        'FFNx 1.25.2: widescreen e 60 FPS opcionais, janela ou tela cheia.',
        'Fonte nova com todos os acentos do português.',
        'Cenários e texturas ampliados em 4x com Real-ESRGAN.',
        '101 vídeos ampliados em 2x, conferidos quadro a quadro.',
        'Personagens 3D do NiNoStyle, baixados pelo instalador: sem conta e sem escolher pasta.',
        'Desinstalador que devolve tudo como era e mantém os saves.',
      ],
      en: [
        'The full Brazilian Portuguese translation, the same as the translation mod.',
        'FFNx 1.25.2: optional widescreen and 60 FPS, windowed or fullscreen.',
        'A new font with every Portuguese accent.',
        'Backgrounds and textures upscaled 4x with Real-ESRGAN.',
        'All 101 videos upscaled 2x, checked frame by frame.',
        'NiNoStyle 3D characters, downloaded by the installer: no account, no folder to pick.',
        'An uninstaller that puts everything back and keeps your saves.',
      ],
    },
    requirements: {
      pt: [
        'Final Fantasy VII da Steam (relançamento 2026) instalado, com os arquivos originais.',
        'Cerca de 14 GB livres: o instalador baixa 10,7 GB de conteúdo HD e cerca de 0,4 GB de personagens 3D, e confere cada parte por SHA-256. Quem já tem a 0.1.1 não baixa o conteúdo HD de novo.',
        'Feche o jogo, extraia o .zip e dê dois cliques em INSTALAR.bat. Jogue pelo atalho "FINAL FANTASY VII Lumen Edition".',
        'Para remover, rode DESINSTALAR.bat.',
      ],
      en: [
        'Final Fantasy VII on Steam (2026 re-release) installed, with the original files.',
        'About 14 GB free: the installer downloads 10.7 GB of HD content and about 0.4 GB of 3D characters, and checks each part with SHA-256. If you already have 0.1.1, the HD content is not downloaded again.',
        'Close the game, extract the .zip and double-click INSTALAR.bat. Play from the "FINAL FANTASY VII Lumen Edition" shortcut.',
        'To remove it, run DESINSTALAR.bat.',
      ],
    },
    version: '0.1.2',
    stack: 'PowerShell · Python · FFNx · Real-ESRGAN',
    downloadUrl:
      'https://github.com/LFNG15/FF7-Lumen-Edition/releases/download/v0.1.2/FF7_Lumen_Edition_v0.1.2.zip',
    downloadSize: '28 MB',
    downloadNote: {
      pt: '+ 11,1 GB baixados pelo instalador. Projeto de fãs, gratuito, sem afiliação com a Square Enix: o conteúdo HD é derivado dos arquivos do jogo e só funciona sobre uma cópia original. Personagens 3D: Ninostyle + Tsunamix + Shiniboy (Nexus Mods).',
      en: '+ 11.1 GB fetched by the installer. A free fan project, not affiliated with Square Enix: the HD content is derived from the game files and only works on top of an original copy. 3D characters: Ninostyle + Tsunamix + Shiniboy (Nexus Mods).',
    },
    repoUrl: 'https://github.com/LFNG15/FF7-Lumen-Edition',
    repoLabel: 'LFNG15/FF7-Lumen-Edition',
  },
  {
    id: 'ff7-traducao-ptbr',
    title: 'Tradução PT-BR',
    game: 'Final Fantasy VII',
    platform: 'Steam',
    description:
      'Tradução completa do Final Fantasy VII da Steam para o português do Brasil: diálogos, menus, itens, batalhas e mapa-múndi. O pacote não traz arquivos do jogo: o instalador aplica um patch de cerca de 1 MB nos arquivos originais da sua instalação.',
    description_en:
      'A full Brazilian Portuguese translation of Final Fantasy VII on Steam: dialogue, menus, items, battles and the world map. The package ships no game files: the installer applies a patch of about 1 MB to the original files of your own install.',
    image: '/images/mods/ff7-traducao-ptbr-steam.webp',
    featuresTitle: { pt: 'O que está traduzido', en: 'What is translated' },
    features: {
      pt: [
        '12.431 falas em todos os cenários: cidades, história, tutoriais e menus de escolha.',
        'Menus do jogo: Itens, Magia, Matéria, Equipar, Status, Config. e Salvar.',
        'Nomes e descrições de itens, magias, matérias, armas e acessórios.',
        'Batalha: nomes de inimigos, ataques e mensagens.',
        'Todas as mensagens do mapa-múndi.',
        'Nomes de personagens e lugares mantidos: Cloud, Tifa, Midgar, Junon…',
      ],
      en: [
        '12,431 lines across every scene: towns, story, tutorials and choice menus.',
        'Game menus: Items, Magic, Materia, Equip, Status, Config and Save.',
        'Names and descriptions of items, spells, materia, weapons and accessories.',
        'Battle: enemy names, attacks and messages.',
        'Every world map message.',
        'Character and place names kept as-is: Cloud, Tifa, Midgar, Junon…',
      ],
    },
    requirements: {
      pt: [
        'Final Fantasy VII da Steam instalado, com os arquivos originais.',
        'Feche o jogo, extraia o .zip e dê dois cliques em INSTALAR.bat: ele acha o jogo pela Steam e guarda um backup dos originais.',
        'No launcher do jogo, deixe o idioma em ENGLISH: o texto em inglês foi substituído pelo português.',
        'Para voltar ao inglês, rode DESINSTALAR.bat ou use "Verificar integridade dos arquivos" na Steam.',
      ],
      en: [
        'Final Fantasy VII on Steam installed, with the original files.',
        'Close the game, extract the .zip and double-click INSTALAR.bat: it finds the game through Steam and backs up the originals.',
        'In the game launcher, keep the language set to ENGLISH: the English text was replaced with Portuguese.',
        'To go back to English, run DESINSTALAR.bat or use "Verify integrity of game files" on Steam.',
      ],
    },
    version: '1.0.1',
    stack: 'C# · PowerShell · Python',
    downloadUrl:
      'https://github.com/LFNG15/FF7-Traducao-PTBR/releases/download/v1.0.1/FF7_Traducao_PTBR_v1.0.1.zip',
    downloadSize: '1 MB',
    repoUrl: 'https://github.com/LFNG15/FF7-Traducao-PTBR',
    repoLabel: 'LFNG15/FF7-Traducao-PTBR',
  },
  {
    id: 'crashsite',
    title: 'Crashsite',
    game: 'Escape from Tarkov',
    platform: 'SPT 4.1.6',
    description:
      'Uma localização hardcore de sobrevivência para o SPT, inspirada em The Division: Survival. É uma raid separada e selecionável em Customs: noite permanente, loot abundante, todos os doze chefes e uma toxina incurável que tira vida aos poucos.',
    description_en:
      'A hardcore survival location for SPT, inspired by The Division: Survival. It is a separate, selectable raid into Customs: permanent night, abundant loot, all twelve bosses and an incurable toxin that steadily drains your health.',
    image: '/images/mods/crashsite.webp',
    features: {
      pt: [
        'Exige PMC nível 21 para entrar.',
        'Sempre 01:00 — a noite nunca acaba.',
        'Os doze chefes regulares e suas escoltas chegam até os oito minutos de raid.',
        'Loot denso e portas destrancadas: nenhuma chave é necessária.',
        'Toxina permanente: cura e imunidade ajudam, antídotos não.',
        'Sem equipamento inicial: só a faca, uma M9 emprestada e o container seguro.',
      ],
      en: [
        'PMC level 21 required to infil.',
        'Always 01:00 — the night never ends.',
        'All twelve regular bosses and their escorts arrive by the eight-minute mark.',
        'Dense loot and unlocked doors: no keys required.',
        'Permanent toxin: healing and immunity help, antidotes do not.',
        'No starting equipment: just your knife, a loaner M9 and your secure container.',
      ],
    },
    requirements: {
      pt: [
        'SPT 4.1.6 instalado.',
        'Extraia o pacote da release na raiz da instalação do SPT: o plugin do cliente vai para BepInEx/plugins e o mod do servidor para SPT_Runtime/user/mods.',
        'O Fika ainda não é suportado.',
      ],
      en: [
        'SPT 4.1.6 installed.',
        'Extract the release package into your SPT installation root: the client plugin goes to BepInEx/plugins and the server mod to SPT_Runtime/user/mods.',
        'Fika is not supported yet.',
      ],
    },
    version: '1.0.0',
    license: 'AGPL-3.0',
    stack: 'C# · BepInEx',
    repoUrl: 'https://github.com/Decade-GitHub/crashsite',
    repoLabel: 'Decade-GitHub/crashsite',
  },
]
