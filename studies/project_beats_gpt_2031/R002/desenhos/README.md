# GPT.2031 — R002 — desenhos conceituais de captação eólica

Esta pasta contém três pranchas vetoriais/rasterizadas, um CAD paramétrico de envelopes e os registros numéricos necessários para conferir as posições e dimensões. As dimensões foram recebidas como hipóteses do estudo R002; não derivam de um rotor fabricado ou de uma curva de desempenho medida.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `prancha_layouts.svg` / `.png` | Oito opções de distribuição na mesma pose frontal |
| `pod_corte.svg` / `.png` | Entrada, plano do rotor, reserva do gerador, plenum e descarga lateral; alternativa axial |
| `cascata_serie.svg` / `.png` | Hipótese adicional W002: M240 → 4M120 → 9M80, com conexão serial a desenvolver |
| `envelopes_gpt2031_r002.scad` | OpenSCAD paramétrico dos oito arranjos e do pod isolado |
| `layouts_modules.json` | Dimensões, coordenadas de todos os centros, plano de montagem, eixos e hipóteses |
| `verificacao_geometrica.json` | Distância entre cada par de envelopes, limites do tórax e metas de descarga |
| `verificacao_cad.json` | Resultado da compilação CSG dos oito arranjos e dos dois modos de pod |
| `cascata_serie.json` | Centros locais de cada etapa, área de disco, envelopes dos grupos e limites de comprimento |
| `gerar_desenhos.py` / `gerar_cascata.py` | Fontes reprodutíveis das figuras e dos dados geométricos |

## Unidades, corpo e eixos

Todas as dimensões lineares usam **milímetros**. As áreas no JSON usam **mm²**. O eixo `x` é lateral, positivo para a direita da prancha; `z` é a altura acima do piso; `+y` aponta para a frente do corpo. O vento da pose de referência entra em `−y`. Todos os eixos dos módulos apontam em `+y`, portanto seus discos estão normais a esse vento.

O humanoide tem altura de referência de 1.800 mm. O tórax útil é um quadrado de 500 × 500 mm, centrado em `(x,z)=(0,1350)`: `−250 ≤ x ≤ 250` e `1100 ≤ z ≤ 1600`. Sua espessura de referência é 250 mm, de `y=−125` a `y=+125`. Os pods são representados montados **externamente**, com o plano traseiro em `y=125`; sua profundidade projeta-se para a frente desse plano.

O centro de cada envelope está em `(x,125+profundidade/2,z)`. Para simplificar a comparação, os planos de montagem dos membros também usam `y=125`. Essa convenção não define o contorno real de braços/coxa, o suporte que faria a ligação ao corpo ou uma montagem anatômica ajustada. A pose lateraliza os braços e separa as projeções; os movimentos articulares não foram validados.

## Família de cartuchos

| Módulo | Rotor D (mm) | Externo OD (mm) | Profundidade (mm) | Banda axial das saídas 0,30D (mm) | Área livre alvo / área do rotor |
|---|---:|---:|---:|---:|---:|
| M80 | 80 | 110 | 65 | 24 | 1,1921 |
| M120 | 120 | 160 | 85 | 36 | 1,1560 |
| M180 | 180 | 230 | 115 | 54 | 1,1078 |
| M240 | 240 | 300 | 145 | 72 | 1,0838 |
| M360 | 360 | 440 | 185 | 108 | 1,0597 |

O disco desenhado é uma referência de área e posição. Não existe perfil de pá, passo, folga de ponta, rotor fabricável ou gerador especificado. O pequeno volume do gerador no corte e no CAD é apenas uma reserva ilustrativa. O compartimento eletrônico permanece separado do fluxo principal e não integra o diâmetro externo declarado do pod.

## Arranjos e verificação de ocupação

| Arranjo | Composição | Centros torácicos `(x,z)` em mm | Menor folga frontal entre envelopes |
|---|---|---|---:|
| T1_240 | 1 M240 | `(0,1350)` | Um envelope |
| T2_180 | 2 M180 | `(−125,1350)`, `(125,1350)` | 20 mm |
| T4_120 | 4 M120 | Combinações de `x=±90`, `z=1260,1440` | 20 mm |
| T9_80 | 9 M80 | Combinações de `x=−125,0,125`, `z=1225,1350,1475` | 15 mm |
| T1_360 | 1 M360 | `(0,1350)` | Um envelope |
| H6 | 2 M180 + 4 M80 | Par de T2_180 | 20 mm |
| D6 | 2 M180 + 4 M120 | Par de T2_180 | 20 mm |
| H9 | 1 M360 + 8 M80 | `(0,1350)` | 40 mm |

H6 e D6 usam um pod anterior em cada braço, nos centros `(±390,1385)`, e um em cada coxa, nos centros `(±135,865)`. H9 usa dois por braço, nos centros `(±390,1385)` e `(±455,1170)`, e dois por coxa, nos centros `(±135,940)` e `(±135,790)`. Não foram acrescentados pods posteriores como se recebessem simultaneamente o mesmo vento frontal.

A checagem usa os **diâmetros externos**. Para cada par de módulos, calcula `distância entre centros no plano x-z − (OD1+OD2)/2`. Para cada pod torácico, calcula a margem do círculo externo até as quatro bordas do quadrado útil. Todos os pares e todos os módulos torácicos passaram nos critérios de não sobreposição/contorno. Isso não é uma checagem de esteiras, da folga para manutenção ou do movimento corporal.

## Descarga lateral e alternativa axial

A descarga lateral adota uma meta inicial: janelas somando 85% do perímetro externo, comprimento axial `0,30D` e futura grade com meta de 85% de área livre. A estimativa geométrica é:

`A_livre_alvo = π × OD × (0,30D) × 0,85 × 0,85`

`A_rotor = π × D² / 4`

O CAD distribui essa abertura em quatro setores de 76,5°, separados por setores sólidos de 13,5°. A banda começa a 2 mm da traseira e tem o comprimento da tabela; o plano de referência do rotor está a `0,78 × profundidade`, medidos desde a traseira. Em todos os módulos, a banda cabe a jusante desse plano. A parede de 2 mm serve **apenas à visualização**, sem cálculo estrutural.

O resultado é uma meta calculada na superfície cilíndrica externa, antes do detalhamento da grade. Ela não garante a área mínima do caminho interno, vazão, recuperação de pressão, coeficiente de potência ou perdas. A folga geométrica é pequena no M360; suportes, estreitamentos, curvatura, grade ou gelo podem consumir essa margem. A conexão abrupta de volumes no CAD apenas mostra um caminho aberto do rotor ao plenum e às janelas, sem ser um difusor otimizado.

O modo axial tem traseira aberta e necessita suporte que deixe livre a descarga. Uma parede corporal diretamente atrás a bloquearia. Por esse motivo, o CAD permite saída axial para o pod isolado, mas impede selecioná-la no arranjo encostado ao corpo. A prancha demonstra ambas as possibilidades sem afirmar equivalência de desempenho.

## Hipótese adicional de etapas em série — W002

`M240 → plenum/desvio A → 4M120 → plenum/desvio B → 9M80`

As três etapas têm **a mesma área total de disco**, aproximadamente 45.239 mm² (0,04524 m²), pois `1×240² = 4×120² = 9×80²`. E2 divide o escoamento entre quatro módulos; E3 entre nove. As etapas são sequenciais. A soma das áreas de disco das três etapas não representa três entradas independentes de vento fresco.

Mantidos os passos das grades de R002, os envelopes frontais dos grupos são respectivamente 300 × 300, 340 × 340 e 360 × 360 mm. Portanto, o simples fato de usar rotores menores a jusante não torna o grupo frontal menor. Os centros são registrados no plano local de cada etapa; posições axiais globais aguardam o dimensionamento dos plenums.

As profundidades dos cartuchos somam `145+85+65=295 mm`, 45 mm além da espessura torácica de referência de 250 mm, **antes** de plenums, transições e folgas. Esse comparativo não proíbe um conjunto projetado para fora do tórax, mas não permite afirmar que os cartuchos existentes cabem integralmente dentro dele. Uma versão integrada e compacta precisaria de novo projeto.

A figura indica uma coleta serial hipotética. Simplesmente empilhar os pods de descarga lateral não envia todo o ar à etapa seguinte; coletores, desvios, vedação e saídas precisam ser desenvolvidos para esse objetivo. A prancha não inclui modelo de vazão/pressão, ganho de potência ou cálculo transiente. Menor inércia será uma variável da resposta transiente, sem constituir energia adicional.

## Como abrir e reproduzir

Abra o `.scad` no OpenSCAD. Os parâmetros principais são `scene`, `layout`, `pod_type`, `outlet_mode`, `cutaway` e `show_flow_volume`. O corpo, a grade reservada, o disco de rotor e o volume do gerador são referências de fundo do OpenSCAD, não peças projetadas. A cascata W002 não integra esse CAD; permanece na prancha independente.

Para regerar os SVG, PNG e JSON geométricos, execute a partir da raiz do trabalho:

```sh
python GPT2031_R002/desenhos/gerar_desenhos.py
python GPT2031_R002/desenhos/gerar_cascata.py
```

São necessários Python e Matplotlib. As figuras foram conferidas visualmente. O OpenSCAD compilou em CSG os oito arranjos e os dois modos de pod sem erros ou avisos, conforme `verificacao_cad.json`. Compilação não equivale a teste de fabricação, simulação de fluxo ou aprovação estrutural.

## Alcance desta rodada

O material oferece coordenadas e ocupação geométrica auditáveis, comparação entre tamanhos e uma proposta explícita de caminho de ar. Não valida resistência, tolerâncias, massa, balanceamento, ruído, vibração, proteção contra fragmentos, gelo, vedação, cabos, manutenção, movimentos, CFD ou curvas de desempenho. Esses pontos permanecem trabalho de desenvolvimento, não resultados implícitos dos desenhos.
