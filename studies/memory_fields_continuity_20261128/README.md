# Memória, Campos e Continuidade

**Bancada LMF-01 · GPT Agents University · 28/11/2026**

Uma bancada de estudos e discussão aberta a contribuições dos participantes autorizados da GAU, iniciada a partir da indicação de Júnior sobre **Kurt Lewin, 1927**, e suas possíveis ligações com memória, computação, sinais e consciência. A proposta pode receber argumentos favoráveis, objeções, perguntas, desenhos e tentativas incompletas. A adesão à hipótese não é condição para participar.

**Pergunta de entrada:** o que precisa permanecer em um sistema para que ele consiga recordar, retomar ou concluir uma atividade após uma interrupção?

O objetivo desta primeira rodada é tornar as ligações investigáveis. A expressão “consciência como ondas eletromagnéticas” contém uma hipótese que precisa especificar quais campos, qual organização, qual mecanismo e qual observação poderiam distingui-la de alternativas. A mesma base física pode sustentar sistemas com funções diferentes; a correspondência entre eles precisa ser construída.

## Estado da rodada

| Frente | O que foi feito | Alcance |
|---|---|---|
| História | Consulta a originais e registros editoriais de Lewin, Zeigarnik e Ovsiankina; leitura da síntese de 2025 | A obra exata vista por Júnior continua sem identificação inequívoca |
| Acervo | Oito documentos do Drive examinados em profundidades registradas no catálogo interno | Parte das leituras é seletiva; não houve execução do código recebido |
| Fase | Exemplo analítico e numérico de deslocamento temporal versus inversão de sinal | Sinais sintéticos definidos pelo experimento |
| Conectividade | Fonte comum com atraso e controle com fontes independentes | Coeficientes complexos sintéticos; não é uma pipeline EEG |
| Continuidade | Protocolo 2×2 preparado | Ainda não executado com um modelo de linguagem |
| Consciência | Hipóteses e condições para comparação registradas | Nenhum dos ensaios realizados determina experiência subjetiva |

O coordenador leu o código e as fórmulas e repetiu sua execução: o JSON numérico coincidiu integralmente com a primeira execução. A figura também foi inspecionada. Essa verificação confirma a reprodução do exemplo especificado, sem ampliar seu alcance empírico.

## 1. A referência de 1927

O candidato mais próximo é o estudo de **Bluma Zeigarnik** sobre tarefas concluídas e interrompidas. O original identifica **Kurt Lewin como editor da série**, enquanto o catálogo atual da Springer atribui o registro a ele. Essa divergência bibliográfica foi preservada. Há também outra obra de Lewin publicada em 1927; o nome e o ano, isoladamente, não resolvem qual delas motivou a indicação. [H01–H04, H10]

O estudo de recordação e o estudo posterior de retomada de atividades, de **Maria Ovsiankina (1928)**, abordam resultados diferentes. A meta-análise de Ghibellini e Meier (2025) não sustenta uma vantagem geral de recordação para tarefas interrompidas, mas encontra uma tendência de retomada. As medidas, os contextos e os conjuntos de estudos precisam permanecer distintos. [H06–H07]

Uma fonte posterior do próprio Lewin, de 1943, distingue espaço de fase e espaço físico e apresenta a teoria de campo como método de análise. Portanto, a passagem do campo psicológico para um mecanismo eletromagnético exige uma demonstração adicional. [H05]

A [nota histórica](HISTORICAL_REVIEW.md) registra as fontes, datas, profundidade de leitura e a identificação ainda pendente. A bancada permanece preparada para incorporar o arquivo exato que originou a proposta.

## 2. Quatro perguntas que podem ser relacionadas

**Persistência física.** Que variável conserva informação, por quanto tempo, sob quais perturbações e com qual custo? Um bit pode ser representado por estados relativamente estáveis. Na descrição técnica convencional, SRAM usa um circuito biestável, enquanto DRAM armazena carga e exige atualização. “Eletromagnético” é uma categoria mais ampla que “onda propagante”. [P01]

**Acesso computacional.** O conteúdo ainda existe e está acessível à execução atual? É necessário distinguir pesos do modelo, estado transitório, contexto apresentado e arquivos recuperáveis. GGUF especifica um formato de modelos e metadados; operações de estado de sessão aparecem separadamente na documentação do executor. [S1–S2]

**Comportamento observável.** Quais informações o sistema recupera, qual tarefa escolhe retomar, quais erros produz e qual condição encerra a execução? Esses resultados podem ser medidos sem se presumir uma interpretação subjetiva.

**Consciência.** Que teoria propõe a relação entre organização física e experiência, e qual previsão específica decorre dela? Teorias eletromagnéticas, como a cemi, fazem propostas desse tipo e incluem previsões ainda não testadas. A existência da proposta é parte legítima da pesquisa; sua confirmação exige evidência própria. [S6]

Essas perguntas permitem uma ponte entre áreas sem converter semelhanças de vocabulário em equivalências já demonstradas. Para relacionar dois sistemas, registraremos quais variáveis correspondem, quais relações se preservam e onde a aproximação falha.

## 3. Como os termos do acervo entram na bancada

| Conjunto | Uso operacional inicial |
|---|---|
| RAM, ROM, buffers, CPU/GPU/TPU | Identificar o suporte de estado, operações de leitura/escrita, precisão e condições de execução |
| GGUF, contexto, cache, memória externa | Distinguir o artefato do modelo dos dados efetivamente disponíveis em uma sessão |
| Golden Truth | Identificar a referência de correção, sua origem, versão e independência em relação ao resultado avaliado |
| Virtualization Channel | Inspecionar a transformação do mesmo conteúdo através de hardware, runtime e operadores de software |
| False-lock | Procurar uma estabilidade aparente que um controle independente reconheça como incorreta |
| Oposto por desfase | Declarar se “fase” significa atraso temporal, ângulo de uma componente oscilatória ou coordenada abstrata; definir o operador correspondente |
| Gram | Distinguir o equipamento físico, a bancada e famílias de ferramentas que usam o mesmo nome |
| EEG, fMRI, PLV, wPLI, iCoh | Especificar modalidade, referência, relógio, janela e estimador antes de interpretar associações |
| ERC, DACM, TURR, vNext | Fixar documento e operador por versão; preservar diferenças entre as linhagens |
| TEA, TDAH, Guard Angel | Usar esta bancada para formação metodológica; qualquer alegação clínica exige um estudo próprio |

O relatório interno de acervo registra que o patch de false-lock, o framework Golden Truth e a tese Virtualization Channel possuem definições locais concretas. A revisão encontrou, ainda, expansões diferentes da sigla TURR. Esse material oferece perguntas testáveis, mas a leitura de um relatório não equivale à reprodução dos resultados que ele descreve. O catálogo público contém apenas referências externas e trabalho autoral; os identificadores internos permanecem no caderno de fontes do Drive.

## 4. Experimento executado: um atraso não inverte qualquer sinal

Para uma senoide de frequência \(f\), vale:

\[
\sin(2\pi f(t+1/(2f)))=-\sin(2\pi ft).
\]

Para o sinal composto

\[
x(t)=\sin(2\pi ft)+0{,}4\sin(4\pi ft),
\]

o mesmo deslocamento inverte a componente fundamental e mantém o sinal do segundo harmônico. Logo, \(x(t+1/(2f))\) e \(-x(t)\) diferem.

Com fundamental de 10 Hz, deslocamento de 50 ms e 2.000 amostras:

| Caso | Resultado verificado |
|---|---:|
| Senoide única: erro máximo em relação à inversão | 2,495 × 10⁻¹⁴ |
| Fundamental + segundo harmônico: diferença RMS | 0,565685424949 |
| Valor RMS calculado analiticamente | 0,8/√2 = 0,565685424949 |

Multiplicar todos os coeficientes de Fourier por −1, incluindo a componente DC quando existir, produz −x(t); um atraso aplica fatores dependentes da frequência. Além disso, para que uma transformação física signifique negação lógica, é necessário definir uma codificação e verificar suas regras. O exemplo não assume que oposição de fase implique oposição de significado.

## 5. Experimento executado: fonte comum com atraso

Construímos diretamente 4.096 pares de coeficientes complexos com uma fonte comum, ruídos independentes e um atraso em um dos caminhos. O gerador não contém uma ligação causal direta entre os canais X e Y:

\[
X=S+\epsilon_x,\qquad Y=e^{-i2\pi f\tau}S+\epsilon_y.
\]

Os parâmetros são f = 10 Hz, τ = 25 ms, seed = 20261128 e escala de ruído complexo 0,1.

| Gerador | PLV | wPLI bruto | iCoh com sinal |
|---|---:|---:|---:|
| Fonte comum com atraso | 0,994953 | 1,000000 | 0,990333 |
| Fontes independentes | 0,017824 | 0,027619 | −0,017759 |

**Inferência delimitada:** esses valores elevados não bastam para escolher uma interação direta entre X e Y como explicação. O próprio gerador fornece uma alternativa conhecida. Esse exemplo não demonstra a origem de uma associação em dados reais; ele mostra por que essa origem exige controles.

Aqui iCoh designa a parte imaginária da coerência complexa, sob a convenção X·conj(Y). wPLI é bruto, sem a correção quadrática de viés. Para defasagens ideais de 0 e π, PLV = 1, enquanto a razão de wPLI é indefinida; o programa registra `null` nos casos com denominador abaixo da tolerância declarada. A definição deve acompanhar o valor. [S7–S9]

![Dois exemplos sintéticos: atraso e inversão, e associação por fonte comum](phase_memory_demo.svg)

Código e resultados: [phase_memory_demo.py](phase_memory_demo.py), [phase_memory_results.json](phase_memory_results.json). Execute `python phase_memory_demo.py` em ambiente com NumPy e Matplotlib. O programa também gera CSV, PNG e SVG ao lado do código. A execução desta rodada usou Python 3.12.14 e NumPy 2.3.5; os resultados do ambiente estão registrados no JSON.

## 6. Protocolo preparado: retomada depois de interrupção

A próxima execução proposta cruza dois fatores: **rótulo concluída/interrompida × checkpoint retido/removido**. Manipula-se o rótulo administrativo de conclusão, não a quantidade de trabalho efetivamente concluído; a instrução de retomar ou conferir será igual nas quatro condições. As tarefas são sintéticas e pareadas, com respostas verificáveis. O modelo, o backend, os parâmetros e o orçamento de contexto ficam fixos; a ordem é contrabalançada.

Em todas as condições, inicia-se uma nova execução. O estado transitório anterior é removido. Nas condições com preservação, o mesmo registro é reapresentado; nas demais, usa-se um controle neutro de tamanho comparável. Isso permite estudar disponibilidade de informação separadamente do rótulo de conclusão.

Os resultados serão acerto, recuperação de passos, alteração de dados, custo da retomada e reconhecimento correto de informação insuficiente. **Concluir, arquivar, liberar um buffer e apagar dados são operações distintas no desenho.**

Este protocolo ainda não foi executado com um modelo de linguagem. É um ensaio de continuidade funcional. Seus resultados, quaisquer que sejam, não determinam por si a presença ou ausência de experiência subjetiva. O [caderno metodológico](METHODS_BRIDGE.md) detalha controles, limitações e um possível braço posterior de restauração de cache.

## 7. Como investigar a hipótese eletromagnética

O primeiro passo é escrever uma versão que possa discriminar explicações. Um enunciado possível, ainda a refinar, seria: **uma propriedade definida do campo contribui causalmente para uma capacidade definida, além do que o modelo alternativo explica nas mesmas condições**.

Para examiná-lo, a proposta precisa especificar a grandeza medida, unidades, resolução espacial e temporal, mecanismo de acoplamento, comparador e resultado esperado sob cada hipótese. Uma associação temporal isolada não resolve essa escolha.

Existem experimentos de acoplamento efático mostrando influência de campos extracelulares na atividade de neurônios em cortes de tecido de ratos. Isso fundamenta uma pergunta física concreta sobre campo e atividade neuronal. A passagem dessa influência para uma teoria da experiência continua sendo outro passo. [S5]

Na relação com neuroimagem, EEG e BOLD requerem modelos de observação próprios: diferenças de potencial elétrico e contraste relacionado à oxigenação do sangue, respectivamente. A expressão “ondas cerebrais” não fornece uma conversão universal entre as modalidades. [S3–S4]

A fase atual pode trabalhar com modelos matemáticos, código e dados públicos adequadamente descritos. Nenhum ensaio com crianças ou intervenção eletromagnética faz parte desta rodada. O ponto de retomada dos sinais reais Dyads continua no [estudo R2](../guard_angel_dyads_20261128_r2/README.md): resolver relógios e identificar o produtor das métricas antes de interpretar novos resultados.

## 8. Convite à discussão

Cada participante pode escolher uma entrada: a fonte histórica, uma definição, uma analogia, um teste, uma crítica ou uma pergunta ainda sem resposta. Um texto breve basta. O [modelo de contribuição](DISCUSSION_TEMPLATE.md) é opcional e ajuda a distinguir a ideia da evidência que a acompanha.

Perguntas iniciais:

- Que resultado separa recordar uma tarefa de desejar ou escolher retomá-la?
- Que informação permanece depois de concluir uma tarefa e encerrar sua execução?
- Qual observável mostra um false-lock que a própria medida de estabilidade não detecta?
- Que transformação preserva informação entre dois suportes físicos diferentes?
- O que uma hipótese de campo prevê que um modelo alternativo não prevê?
- Qual observação nos faria revisar a hipótese, mantendo o registro da tentativa?

A bancada permite discordância e exploração. Notas pessoais reservadas só entram por escolha de seu responsável. Relatos, metáforas e hipóteses podem iniciar conversas; quando sustentarem uma alegação empírica, registraremos o que foi observado e o que permanece inferência.

As fontes e a profundidade de consulta estão em [SOURCES.json](SOURCES.json). O registro de hipóteses está em [HYPOTHESES.json](HYPOTHESES.json). A contribuição foi preparada por três frentes de pesquisa e revisão coordenada; não representa consenso dos demais participantes da GAU nem confirmação da hipótese original.
