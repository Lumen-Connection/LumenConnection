# Briefing — página de Arquitetura 3D

## Objetivo

Criar uma página própria da Lumen Connection para captar construtoras, incorporadoras e arquitetos interessados em modelagem 3D. A página deve:

- reunir em um só lugar exemplos de casas, apartamentos, prédios e construções comerciais;
- servir de link direto para mandar durante a captação;
- mostrar que, além de renders e vídeos, a Lumen faz o site do empreendimento com o modelo 3D explorável no navegador (Three.js).

## Rotas

| Idioma | Endereço |
| --- | --- |
| Português | `/arquitetura-3d` |
| Inglês | `/en/architecture-3d` |

Entram no sitemap, com metadados e imagem de compartilhamento próprios.

**Acesso:** um bloco de destaque dentro da categoria **Modelagem 3D** do portfólio, no mesmo formato do "Também fazemos mods". Não entra no menu principal.

## Público

Construtoras, incorporadoras, imobiliárias e arquitetos, a maioria vendo pelo celular a partir de um link do WhatsApp.

## Conteúdo

1. **Abertura:** título e chamada curta, com o modelo 3D interativo já visível. O visitante gira e aproxima uma casa ali mesmo, e isso já serve de prova do serviço.
2. **Exemplos demonstrativos:** quatro projetos fictícios criados pela Lumen, cada um com nome próprio e um selo discreto de **"Projeto demonstrativo"**:
   - casa térrea ou sobrado, com fachada, jardim e interior;
   - apartamento decorado, com planta humanizada e interior;
   - prédio residencial, com área de lazer;
   - comercial ou galpão.

   Cada exemplo tem imagens (render e planta) e uma visualização 3D ou tour.
3. **Serviços:**
   - renders e plantas humanizadas;
   - vídeo e tour 3D;
   - site 3D interativo em Three.js;
   - tour com escolha de unidade: o visitante clica no prédio e vê andar, planta e disponibilidade. O exemplo do prédio residencial demonstra isso.
4. **Destaque do site em Three.js:** explica o que o construtor ganha com um site em que o cliente explora a obra antes de ela existir. Usa o próprio modelo da página como demonstração.
5. **Como funciona:** etapas do trabalho, do envio da planta à entrega.
6. **Orçamento**, sem preços na página:
   - formulário com tipo de obra, metragem, serviços desejados, prazo e nome;
   - ao enviar, monta a mensagem e abre o WhatsApp (83) 99961-4629, sem servidor nem chave;
   - botões diretos de WhatsApp e de e-mail (contato@lumenconnection.com).

## Visual

O mesmo do site (fundo escuro, laranja da Lumen, tipografia atual), porém mais arejado. Os renders claros ficam em destaque, no clima de apresentação de lançamento imobiliário.

## Requisitos técnicos

- **Modelo 3D:** Three.js carregado só nessa página e só quando o visitante chega até ele, sem pesar o resto do site.
  - No celular, é preciso ter versão leve e imagem estática de reserva.
  - Também precisa funcionar com a CSP atual (nonce, `strict-dynamic`).
- **Modelos dos exemplos:** criados para a página e leves (glTF/GLB comprimido). Os renders estáticos saem das mesmas cenas.
- **Acessibilidade:** controles por teclado, texto alternativo e respeito a `prefers-reduced-motion`.
- **Desempenho:** a página não pode derrubar a nota atual de Lighthouse nem a do MDN Observatory.
- **Entrega:** commits só em nome de LFNG15, PR para revisão, e merge só com confirmação.
