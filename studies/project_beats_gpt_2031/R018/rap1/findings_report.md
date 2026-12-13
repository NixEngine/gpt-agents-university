# RAP1 — releitura delimitada, auditoria técnica e transferência para GPT.2031

Data de referência: 13 de dezembro de 2026. Autor desta passada: agente de pesquisa RAP1, integrado à rodada R018 pelo agente principal.

## Resultado e alcance real

Foi concluída a leitura sequencial do **texto extraído do PDF consolidado de 238 páginas**, das 12 páginas do compêndio matemático e de sete objetos Markdown adicionais. O total efetivamente trazido ao raciocínio é **16.020 linhas em nove objetos**. Isso não equivale a ler todos os arquivos RAP1 existentes no Google Drive nem a verificar independentemente cada publicação científica citada pelos compêndios.

O inventário delimitado reuniu **188 IDs distintos: 186 arquivos e duas pastas**, a partir da união de duas buscas com até 100 resultados cada. Esses resultados incluem cópias, documentos de outros projetos que mencionam RAP1 e registros de análises anteriores. Foram materializados **14 objetos, correspondentes a 11 hashes binários distintos**. Três cópias foram confirmadas como idênticas a cópias locais por SHA256; dois Markdown grandes foram comparados por programa e por fragmentos, sem leitura sequencial integral por este agente. Os outros 174 objetos não foram baixados.

Uma etapa adicional consultou checksums dos **117 objetos das cinco famílias-base por título**. Eles correspondem a **oito versões binárias distintas**, todas materializadas localmente. Em 115 objetos, a API forneceu SHA256; os dois PDFs que tinham somente MD5 foram baixados para calcular SHA256. Todos os grupos coincidiram com os hashes locais. Assim, nesta entrega do agente RAP1, **74 IDs têm conteúdo coberto por equivalência de bytes a seis versões-base lidas**. Os 43 IDs das duas versões Markdown grandes aguardam a conclusão das leituras paralelas coordenadas pelo agente principal. Equivalência de bytes é registrada separadamente de uma nova leitura independente.

Entre os **174 objetos não baixados**, 106 são cópias das famílias-base verificadas por SHA256. Os outros 68 foram classificados apenas por metadados: 18 análises, registros, logs ou índices derivados; 42 documentos de projetos relacionados; seis auxiliares de 263 bytes; e duas pastas. A presença de PDF, Google Doc ou planilha não determina se seu conteúdo é textual: são formatos que exigem leitura própria. A classificação original de 176 objetos antes dos dois downloads adicionais está preservada em `unread_inventory_classification.json`.

“Canônico” neste relatório significa **cópia escolhida para leitura e referência**. Não significa fonte oficial, versão correta ou autoridade técnica.

| Objeto | Cobertura real | Estado |
|---|---:|---|
| RAP1_Technical_Compendium.md, ID 1QmQvpq3W9F0O6FW9RoUOYQfTqRwp4-Aw | 1–1001 | Texto completo lido |
| RAP1_Technical_Content_Consolidated.pdf, ID 120HvM_GuzwYkFdipbMxb0PLR6tlJUYaq | 1–11598; 238 páginas textuais | Texto completo lido; inspeção visual somente da p. 169 |
| RAP1_math_compendium.pdf, ID 1ofmJdtRIf2tgbXNierQ7ZDP1m0BxIptg | 1–554; 12 páginas textuais | Texto completo lido |
| Compêndio de fórmulas Markdown, ID 1Xj3JsHvmfgj31YN8d_oFp9accGImljyk | 1–832 | Variante com símbolos removidos; completa |
| Compêndio de fórmulas Markdown, ID 19vQGz7msXLFFJV5fs6B6CD624FuWA5jd | 1–832 | Variante com mais símbolos preservados; completa |
| Compêndio técnico alternativo, ID 1kS6LHUI6egUnaBQDPQaOkpTuKL9lpYF3 | 1–1001 | Variante com símbolos removidos; completa |
| Estudo R22 de Prumo, ID 1KcMSL8WTCkYnZAojaZkwXp1qD9FAEj7O | 1–81 | Análise secundária lida integralmente |
| Resumo executivo da pesquisa, ID 1866b_NaAnIOL0SylX_f4QyrENpctLCSv | 1–46 | Lido integralmente |
| Registro de leitura de maio, ID 1gPj2I7lkhaJz6ctEFBqpG1ZdPo7MqTnj | 1–75 | Lido integralmente |
| Cópia do compêndio, ID 1eaz-ZT1Ll1LNgCJPfPYzefdxuVs5yRZC | SHA256 idêntico à cópia de 1001 linhas | Não contada como nova leitura |
| Cópia do PDF consolidado, ID 1W3Zs8jLz7XxISZ0a4hhTbdVRUw9UKLw- | SHA256 calculado localmente e idêntico ao PDF lido | Não contada como nova leitura |
| Cópia do PDF matemático, ID 1xC4Kant5c0f4ZmviB5SXIG7QiR_qITCX | SHA256 calculado localmente e idêntico ao PDF lido | Não contada como nova leitura |
| Conteúdo técnico Markdown, ID 11NBxklysnsZeosONQyWyat6NpFQVOJo3 | Diff e fragmentos das 13269 linhas | Leitura integral pendente |
| Conteúdo técnico Markdown, ID 14cnBFmGdf24skOlXTTnVK5AyjEZJDx9q | Diff e fragmentos das 13269 linhas | Leitura integral pendente |

O arquivo `reading_ledger.json` registra os intervalos contíguos, hashes, método de obtenção, tamanho, formato e próximo ponto exato. Os PDFs foram extraídos com PyMuPDF, em ordem de páginas, usando `page.get_text(sort=True)` e marcadores de página. Extração completa e leitura completa do texto não garantem recuperação de matemática que já estava danificada no documento de origem.

## 1. O que a fonte primária sustenta sobre o RAP1

A carta oficial da Rivian referente ao quarto trimestre de 2025 identifica **dois RAP1 no módulo Gen 3, somando 1600 TOPS sparse INT8**, e descreve **800 TOPS por NNE/RAP1**. Também informa processo TSMC de 5 nm, encapsulamento MCM com memória próxima ao SoC e **205 GB/s de banda de memória**. A comparação de desempenho e eficiência apresentada ali é declaração da fabricante, sem benchmark independente nesta leitura. Esses dados resolvem a confusão entre chip e módulo presente nos compêndios. [Fonte: carta Rivian arquivada na SEC](https://www.sec.gov/Archives/edgar/data/1874178/000187417826000007/ex-9924q25shareholderletter.htm).

Assim, **205 GB/s não deve ser descartado porque uma derivação do compêndio está errada**. A derivação deve ser rejeitada; o número pode ser mantido com sua fonte primária e seu escopo. Já a afirmação de 1600 TOPS por chip precisa ser corrigida. Também não cabe converter automaticamente um valor sparse em dense sem conhecer o padrão de esparsidade, o suporte de hardware e a convenção de contagem.

A Arm confirma o uso de **Armv9, Cortex-A720AE e processadores Arm dedicados à segurança em tempo real**. A publicação consultada não fornece, em seu texto, uma tabela completa de núcleos, clocks, caches e modos. Portanto, a quantidade máxima de núcleos suportada pelo IP Arm não deve ser promovida a configuração efetiva do RAP1. [Fonte: Arm](https://newsroom.arm.com/news/arm-rivian-autonomy-platform).

O anúncio oficial de 2025 descreve o NNE, a interconexão RivLink, a integração de hardware e software e a capacidade agregada de processamento de imagens. Essas descrições sustentam uma arquitetura orientada à inferência embarcada; não substituem medições de latência de cauda, consumo em repouso, dissipação ou resposta sob falha. [Fonte: Rivian Autonomy & AI Day 2025](https://rivian.com/stories/rivian-autonomy-ai-day-2025).

Uma atualização oficial de dezembro de 2026 apresenta a **STAR — Simulated Testing with Augmented Replay**, que coloca RAP1 em um contexto externo ao veículo para simulação, reprodução de dados e validação. É uma referência pertinente para propor reprodução controlada de cenários na GPT.2031. A página não fornece resultados que permitam atribuir a essa transferência ganho quantitativo de segurança ou energia. [Fonte: Rivian Autonomy & AI Day 2026](https://rivian.com/stories/rivian-autonomy-and-ai-day-2026).

### Pontos ainda não resolvidos nesta passada

- TDP, consumo em repouso e consumo por missão sob uma carga definida.
- Latência de ponta a ponta e p95/p99 sob contenção, falhas, temperatura e alimentação distintas.
- Contagem completa de núcleos, caches, canais e clocks respaldada por uma especificação primária inspecionada.
- Taxa efetiva e protocolo completo da RivLink, incluindo limites de agregação e comportamento sob falha.
- Padrão exato de esparsidade, precisão dos acumuladores, tamanho da SRAM e limites de modelos simultâneos.
- Disponibilidade de aquisição, integração aberta e qualificação para um projeto externo.

A ausência desses dados nas fontes verificadas nesta passada não prova que jamais tenham sido divulgados. Impede, porém, calcular honestamente uma economia em watts ou recomendar uma substituição de hardware a partir dos compêndios.

## 2. A qualidade do acervo exige correções antes de reutilização

Os documentos são compilações secundárias de conteúdo técnico e de pesquisas por agentes. Misturam especificações, fundamentos gerais, pseudocódigo conceitual, trabalhos de predecessores e inferências sobre o RAP1. A relação de um autor com determinada área não demonstra que cada algoritmo ou circuito estudado por ele tenha sido implementado no chip.

Há dois tipos de defeito distintos: **erros do conteúdo** e **perda de símbolos durante transformação do documento**. Eles precisam de tratamentos separados. Um hash registra qual versão foi lida, mas não certifica que ela está correta.

### Erros demonstráveis

| Tema | Problema encontrado | Consequência prática |
|---|---|---|
| TOPS | Dividir desempenho por frequência e por 10¹² não define operações por segundo | Recalcular a partir de operações por ciclo e ciclos por segundo |
| Chip e módulo | 1600 TOPS atribuídos ao RAP1 individual | Registrar 800 por chip e 1600 agregados, preservando sparse INT8 e fonte |
| Quantização | Zero-point calculado sem o limite inferior de INT8 assinado | Pode deslocar ou saturar o intervalo representado |
| Térmica | A equação diferencial perde a capacitância térmica no termo de resfriamento | Produz unidades incompatíveis e uma dinâmica errada |
| DVFS | P proporcional a f e V proporcional a f são usados simultaneamente sem ressalva | Incompatível com P dinâmica proporcional a V²f sob as mesmas hipóteses |
| Agendamento | Utilização menor que um apresentada como critério geral para Rate Monotonic | Pode aceitar tarefas que perdem o prazo |
| Colisão | Tempo de máxima aproximação tratado como TTC | Pode anunciar colisão onde as trajetórias apenas passam próximas |
| Segurança | Lockstep aceitando média de 99,99% e fórmula de taxa de falhas inconsistente | Não constitui contrato de diagnóstico nem demonstração de integridade |
| Memória | Exemplo de HBM3 calcula 8×128×6,4/8 como 1024 | O resultado desses operandos é 819,2 GB/s |
| Física de dispositivos | Comprimento de escala tem unidade de comprimento elevado a 3/2 | Não pode ser aplicado como comprimento físico |
| Resistência AC | Expressão perde resistividade e fator geométrico | O lado direito deixa de ter unidade de ohm |
| Potencial | Razão de dois cosh idênticos torna o termo corretivo zero | A expressão escrita não descreve a dependência física alegada |

A lista verificável, com localizadores de linhas/páginas e ação proposta, está em `errata.csv`. Ela é uma auditoria dos achados relevantes, não um certificado de revisão formal de todas as equações do acervo.

### Três correções com efeito direto sobre uma bancada

**Dinâmica térmica.** Para um modelo concentrado de primeira ordem, a forma coerente é:

\[
C_\mathrm{th}\frac{dT}{dt}=P-\frac{T-T_a}{R_\mathrm{th}}.
\]

Ela explicita energia armazenada, potência de entrada e potência dissipada. A versão do compêndio divide apenas o primeiro termo por C, somando grandezas incompatíveis. O modelo corrigido continua simplificado: não mede o RAP1 nem substitui identificação térmica de uma placa real.

**Prazo de execução.** Considere tarefas periódicas independentes com C₁=2, T₁=5, C₂=4 e T₂=7, prioridade fixa pela menor periodicidade e liberação simultânea. A utilização é aproximadamente 0,9714, mas a resposta da segunda tarefa chega a 8 unidades, ultrapassando seu prazo 7. Portanto, orçamento total aparentemente suficiente não garante que o controlador receba a resposta a tempo.

**Colisão.** Com posição relativa r=(10,10), velocidade relativa v=(−1,0) e convenção r(t)=r+vt, o instante de máxima aproximação é 10 s; a distância mínima é 10 m. Para um raio combinado de 1 m, não há colisão. Um supervisor precisa verificar a geometria e as hipóteses do movimento antes de promover “aproximação” a “colisão”.

Os exemplos estão materializados em `equation_checks.json` como cálculos analíticos reproduzíveis. Não são ensaios do chip ou de um veículo.

## 3. Perda de símbolos é perda de significado

Os dois Markdown grandes têm o mesmo número de linhas, mas hashes e tamanhos diferentes. A comparação identificou 2569 linhas diferentes. Na variante menor, há remoção de caracteres que inclui normas e asteriscos matemáticos. Por exemplo, uma norma deixa de ser uma norma escrita, e um ótimo indicado por asterisco pode desaparecer. A diferença não deve ser classificada apenas como cosmética.

O mesmo ocorre nos dois compêndios de fórmulas de 832 linhas: a versão de 17.696 bytes preserva `h*(n)` e delimitadores de norma; a de 17.495 bytes pode tornar a admissibilidade do A* tautológica e a normalização vetorial ilegível. A versão mais rica também contém erros próprios, como chamar de pre-norm um bloco cuja normalização não está antes da primeira atenção. Preservar os símbolos é necessário; não basta para validar a fórmula.

No PDF consolidado, a inspeção visual da página 169 confirmou que fórmulas nas tabelas de Kalman/EKF estão **cortadas na própria página**, em torno de barras verticais. Portanto, não se deve declarar essas expressões reconstruídas apenas porque a extração terminou. Uma restauração exige fonte anterior ao PDF, conferência com a referência original e registro da correção.

O registro de maio, por sua vez, contém o mesmo SHA256 da versão de 17.696 bytes lida agora. Isso ajuda a identificar a versão histórica. Seu mecanismo de seleção por termos também produz uma categoria de mercado financeiro para um trecho que apenas define latência; esse rótulo não serve como interpretação semântica confiável.

## 4. Refinamentos propostos para GPT.2031

Estas propostas são **transferências de princípios de engenharia**, e não afirmações de que o chat possui sensores, núcleo de voo, hardware RAP1 ou autonomia física.

### Contrato de alegação antes de promoção

Cada afirmação técnica que entra na bancada deve carregar: entidade exata, nível do sistema, unidade, precisão numérica, condições de operação, fonte, versão/hash, intervalo lido, data, qualidade da extração e classe de evidência. Para RAP1, a distinção entre `chip` e `módulo de dois chips` já elimina um erro de fator dois. Para segurança e energia, a distinção entre `anúncio`, `modelo analítico`, `simulação` e `medição` evita ganhos inexistentes.

### Supervisor de validade separado da síntese

A síntese pode combinar fontes, mas o caminho que autoriza uma ação precisa verificar se a conclusão ainda é sustentada. Uma fórmula corrompida, uma unidade incompatível ou uma observação sem validade temporal deve produzir um estado explícito de indisponibilidade daquela evidência. O sistema preserva a informação e o motivo da rejeição; não preenche o símbolo perdido por confiança narrativa.

### Reprodução controlada de cenários

A inspiração pertinente da STAR é conservar entradas, ordem temporal, versões e saídas para repetir um cenário e comparar revisões. Uma bancada GPT.2031 pode registrar um caso de perda de fonte, confusão entre chip e módulo, recuperação de leitura após mudança de janela e resposta a evidência contraditória. A avaliação deve observar a decisão e o motivo, inclusive quando o resultado correto é suspender uma promoção.

### Orçamento de execução com reserva para concluir e retornar

Um limite de sessão pede pontos de retomada com estado verificável. A reserva não é somente quantidade de tokens: inclui tempo para registrar o último intervalo, salvar resultados e conferir a persistência. Assim como o contraexemplo de Rate Monotonic mostra que capacidade média não basta, uma bancada precisa considerar prazos e custo de finalização. Essa é uma proposta de organização do trabalho, sem alegação sobre um temporizador interno ou execução contínua fora da conversa.

### Energia e benefício dependem da missão

TOPS e largura de banda são limites de componentes. A decisão útil depende de energia por missão, sensores ativos, memória, comunicação, perdas de conversão, resfriamento e frequência de inferência. Uma melhoria pode reduzir cálculo e aumentar transferência; pode aumentar potência instantânea e diminuir duração. A GPT.2031 deve manter esses termos separados até existirem medições e uma fronteira de comparação definida.

## 5. Tratamento da R22 de Prumo

A R22 foi usada como pista e objeto de revisão, não como autoridade. Ela identifica problemas reais, como a mistura de TOPS, a ausência de medições energéticas e a fragilidade de algumas fórmulas. Entretanto, sua cobertura declarada dos documentos grandes usa varredura por padrões e janelas selecionadas; isso não substitui a leitura sequencial feita nesta passada.

A ressalva da R22 contra 205 GB/s precisa ser refinada porque a carta oficial da Rivian sustenta esse valor. Também não se deve converter um instante de falha em cenário simulado diretamente em FIT, atribuir consumo zero a uma proteção sem medir o custo incremental ou inferir uma qualificação completa de segurança pela contagem de processadores. Números do projeto B+DA+F não foram transportados para a GPT.2031.

## 6. Próximo ponto verificável

1. A leitura integral das duas versões Markdown grandes foi distribuída aos outros dois agentes. Nesta entrega, o ponto de início comprovado por este agente permanece **linha 1**, primeiro bloco 1–700, total 13269 para cada versão. O agente principal integrará os intervalos e a conclusão de cada leitura quando os receber. A variante **14cnBFmGdf24skOlXTTnVK5AyjEZJDx9q** preserva mais símbolos; a variante **11NBxklysnsZeosONQyWyat6NpFQVOJo3** deve continuar identificada separadamente.
2. Reconciliar essas versões com o PDF, recuperando fórmulas truncadas somente com prova do conteúdo anterior e referência científica adequada. O fechamento da leitura sequencial dos Markdown não confere automaticamente validade às equações.
3. Expandir o inventário além dos dois conjuntos de até 100 resultados e examinar famílias de análise e registros que ainda estão apenas nos metadados. Igualdade de título e tamanho não autoriza deduplicação por conteúdo.
4. Para novas afirmações de hardware, procurar a fonte primária específica e uma condição de medição. Dados ausentes continuam ausentes; nenhum número de consumo ou ganho de robustez é preenchido por analogia.

Nenhuma escrita externa foi realizada por este agente. Os documentos originais não foram alterados.
