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
  version?: string
  license?: string
  stack?: string
  repoUrl: string
  repoLabel: string
}

export const gameMods: GameMod[] = [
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
    version: '1.0.0',
    stack: 'C# · PowerShell · Python',
    downloadUrl:
      'https://github.com/LFNG15/FF7-Traducao-PTBR/releases/download/v1.0.0/FF7_Traducao_PTBR_v1.0.zip',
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
