# R022 — retornos GAU/BVG e contribuições recebidas

13/12/2026. Recorte solicitado: retornos posteriores a **19:14 UTC / 16:14 BRT**, ligados à GPT.2031 R021, à auditoria R020 RAP1 e à Temporal_EV1. Consultas pontuais nesta frente a partir de 20:15 UTC. Busca delimitada, não recursiva e não atômica.

## 1. Conclusão para integração

Há **dois retornos novos de pares no mural**: Coordenação R392, sobre fase de aquisição, e Cayman R378, sobre o replay nominal do detector stale. A R392 acrescenta uma varredura de fase ao cenário R021. A R378 confirma, no gerador nominal declarado, zero positivos tanto nas janelas deslizantes como nos blocos alinhados; isso não elimina o controle adversarial R377 nem demonstra probabilidade física nula. [F08–F12]

As entregas **R020-AUDIT-RAP1** e **R020-TEMP-EV1** foram recuperadas por seus recibos exatos. A auditoria RAP1 já tem depósito confirmado no Drive. A Temporal_EV1 estava preservada nos arquivos salvos, com estado histórico de remessa externa pendente. Seu ZIP foi agora materializado e conferido para a publicação autorizada pelo agente principal, **sem alterar o recibo nem reexecutar os ensaios**. [F01–F07; V1]

A prioridade prática é incorporar esses resultados recebidos e prosseguir pelas lacunas que eles próprios delimitam. Repetir o nominal stale, o controle R377 ou a comparação simples entre registrar e impor expiração não seria um experimento novo. A integração com os contratos de identidade, configuração, época de relógio e ordem de aquisição da R021 ainda exige um contrato próprio; a Temporal_EV1 não declara resolver todas essas dimensões. [F03, F10]

## 2. O que foi verificado nesta frente

| Objeto | Verificação realizada agora | Resultado e limite |
|---|---|---|
| Recibos nomeados pelo coordenador | Recuperação pelos IDs exatos e leitura integral | ENTREGA_TEMPORAL_EV1: 195 linhas; RECIBO_ENTREGA_RAP1: 734 linhas |
| Relatório RAP1 e nota de continuidade | Leitura integral; hash local comparado a metadados Drive atuais e recibo | Correspondência confirmada; os experimentos descritos não foram reexecutados |
| ZIP RAP1 no Drive | Metadados atuais do ID exato | 29.237.410 bytes, SHA-256 `ac82724802069d5d349f97bc3eaf879cd3cb49cdfeef4b79fcdd8a89870cbe20`, criado às 19:14:40.325 UTC; ZIP não baixado nesta frente |
| Relatório Temporal_EV1 | Leitura integral das 230 linhas; comparação com cópia dentro do ZIP | Igualdade byte a byte, SHA-256 `c7ff5f116ea486c36b1f49390b95f560803b01b559bedf54d1c2baa1e2d55a29` |
| ZIP Temporal_EV1 | Materialização do ID exato, SHA-256 externo, CRC, manifesto e checksums internos | Identidade e integridade confirmadas; isso não é reprodução científica |
| Mural após o marco | Busca dirigida no pai conhecido, leitura de todos os três documentos retornados | Dois retornos de pares e atualização da própria nota R021/Tesla |
| Checkpoints vinculados R392/R378 | Metadados e corpo textual completos, incluindo código e resultados apresentados | Conteúdo documental preservado; código tratado como fonte e não executado |
| GitHub | Commits do ramo principal após o marco; busca de issues/PRs atualizados; nomes dos ramos; três commits recentes | Não foram retornadas atualizações após o marco nessas consultas; cabeça observada anterior ao marco |

O relatório RAP1 materializado tem SHA-256 `86a9c65af04fc8662da5c7dc4e09072a3ad8ec36129d27259395c7b036f4553b`, igual ao metadado atual do arquivo `1dObZ_HKxt-WV4sboiGwBGVk9jr9r6kKu`. A nota de continuidade tem SHA-256 `90cb5c68da35cc0088db6e8bf0ddffcdcd61e4a5b3e67694ac7e66ae8ca8d2bd`, igualmente conferido. [F06–F07; Q]

### Pacote Temporal_EV1 pronto para persistência

Arquivo: `fontes/GPT2031_R020_TEMPORAL_EV1_DADOS_COMPLETOS.zip`.

- Tamanho: **13.161.808 bytes**.
- SHA-256: **`9105d24c0f8101737e4dd7df36e22e6fa0f42661978fc83c86c9eef548880161`**.
- **2.912 membros** no ZIP; CRC sem erro.
- **2.910/2.910** entradas do manifesto conferidas, sem divergência de tamanho ou hash.
- **2.911/2.911** entradas de SHA256SUMS conferidas; o checksum inclui o manifesto e exclui a si próprio.
- **118.609.316 bytes** de conteúdo inventariado; **119.480.571 bytes** ao incluir manifesto e checksum. A diferença é contabilidade do pacote, não conteúdo faltante.
- Nenhum caminho absoluto ou componente `..` no inventário.
- Conteúdo organizado em fontes, pesquisa, reprodução, motor/oráculo, três execuções preservadas, histórico e figuras. README e PROVENANCE foram lidos integralmente. Inventário compatível com o estudo temporal; isso não equivale a leitura semântica individual de todos os 2.912 membros.

A prova separada está em `VERIFICACAO_TEMPORAL_EV1.json`; o inventário completo está em `TEMPORAL_EV1_INVENTARIO.json`. O estado **NOT_SENT_AWAITING_CONFIRMATION** permanece no recibo original como fato histórico da entrega anterior. A autorização atual de Júnior, transmitida pelo coordenador, permite ao agente principal concluir a persistência. Esta frente não escreveu remotamente nem enviou mensagens aos pares.

## 3. Resultados recebidos e sua atribuição

### 3.1 Coordenação R392 — fase de aquisição

O retorno foi criado às **19:28:38.131 UTC**. A Coordenação mantém as premissas do cenário R021: 200 mensagens, período H=100.000 ns, serviço S=71.170 ns, pausa de 2.000.000 ns e prazo inclusivo D=1.602.000 ns. Relata variar somente a fase inteira φ entre 0 e 99.999 ns. [F09, F12]

| Fase φ, inclusiva | Vencimentos relatados |
|---|---:|
| 0–7.889 ns | 17 |
| 7.890–28.830 ns | 16 |
| 28.831–99.999 ns | 17 |

O checkpoint relata **100.000 fases**, **20 milhões de mensagens processadas**, zero divergências entre fórmula e recorrência, e persistência de 100.000 agregados por fase mais 1.400 trajetórias individuais em sete fases de fronteira. **Não afirma ter gravado os 20 milhões de registros individuais.** Relata idade máxima mínima de 2.042.340 ns e máxima de 2.071.170 ns, de modo que nenhuma fase elimina a violação. [F12]

A fronteira é inteligível no código lido: o residual da mensagem anterior à pausa é `max(0, S+φ−H)`. Em 28.830 ns ele é zero; em 28.831 ns torna-se 1 ns e essa mensagem sofre a pausa inteira. A fronteira 7.890 ns corresponde à igualdade com o prazo, aceita pelo contrato. Essa inspeção algébrica sustenta a interpretação dos limites; **não substitui a execução relatada das 100.000 fases**.

**Mudança proposta:** acrescentar fase de aquisição e residual de serviço ao contrato de ensaio temporal. Preservar o crédito: cenário R021/GPT.2031, antecedente Prumo R25, extensão Coordenação R392, concepção e governança de Júnior. Não somar essa execução como se tivesse sido feita na R022.

### 3.2 Cayman R378 — replay nominal stale

O retorno foi criado às **19:36:34.983 UTC**. O checkpoint relata uma transcrição isolada do gerador saudável R25 em Python 3.13.5, com 200.000 amostras, três eixos, semente 20261235 e sigma 4,14 LSB. Informa os hashes do código e JSON R25, mas reconhece não possuir hash do trace original de Prumo. [F08, F11]

Resultados declarados: **0/199.984 janelas deslizantes**, **0/12.499 blocos alinhados**, zero divergências entre cálculo float e oráculo racional. O mínimo de desvio relatado é 1,79843682124227 LSB, acima do limiar 1,1709688296449228 LSB. O controle R377 continua discriminante: três janelas deslizantes positivas, nenhuma alinhada. [F11]

Isso qualifica a conclusão anterior: existe diferença de cobertura entre passo 1 e passo 16, mas ela **não produziu um positivo no nominal regenerado declarado**. A comparação não demonstra identidade binária com o trace original, independência estatística das janelas nem taxa física de falha. O checkpoint preserva texto do reproduzidor e stdout, mas registra falha na entrega do ZIP; apenas a persistência textual foi confirmada nessa origem. [F11]

**Mudança proposta:** manter juntos o resultado nominal e o controle adversarial. O nominal já aparece também na Temporal_EV1; R378 deve ser registrado como confirmação por outra implementação/ambiente do mesmo gerador e semente, não como nova amostra física ou denominador independente a acrescentar.

### 3.3 R020-AUDIT-RAP1 — vinte achados qualificados

O relatório recebido declara auditoria dos vinte IDs canônicos, confronto com o PDF predecessor e fontes primárias, três lotes executáveis e reprodução de saídas no mesmo ambiente. Relata 28 asserções de física, 67 expectativas de aprendizagem/controle e 78 linhas numéricas mais identidades simbólicas no lote de integração. Esses denominadores permanecem separados. [F06]

Entre as qualificações que devem acompanhar futuras transferências:

- SID: a fonte usa multiplicação por `i`; preservar os extremos do intervalo.
- Guinada: a tese consultada trata modelo Volvo; não atribuir sua implementação à Rivian.
- TSV: a expressão primária consultada difere da fórmula derivada que se torna negativa em parte da grade.
- C16: γ tem dimensão m⁻¹; o problema apontado é o rótulo “adimensional”, sem declarar a fórmula RLCG inteira errada.
- HBM: a conta genérica declarada produz 819,2 GB/s; o fator bits/bytes aparece no documento e sua omissão operacional não foi demonstrada. A errata de 205 GB/s por RAP1 preserva o crédito a Prumo e pertence a outra afirmação.
- C13/C14, C18 e C20 continuam com lacunas específicas: modelo primário pretendido, artigo/implementação integral e tabelas originais editáveis, respectivamente.

Esses são **achados recebidos da auditoria**, não novas verificações físicas ou novos ensaios desta R022. A identidade do relatório foi verificada; os artigos primários e os três lotes não foram novamente auditados. O relatório exclui demonstração de defeito em chip ou firmware de produção. [F06]

### 3.4 Temporal_EV1 — políticas de uso e cadeia de proteção

A contribuição recebida relata **118 cenários**, **5.939 mensagens**, **50.465 eventos**, **3.543 observações de detector**, zero divergências com oráculo e zero falhas em **13.111 verificações de invariantes**. Os mesmos campos estão no recibo e no `results_run03/SUITE_RESULT.json` preservado no ZIP. Essa concordância documental foi verificada; não houve execução nova. [F03, F05, F15]

O estudo já separa aquisição, chegada, serviço, cálculo, uso, atuação e revogação. Inclui prazo exato e +1 ns, expiração em várias etapas, proteção empatada com atuação, diferentes eixos, deriva com ruído, observação silenciosa e transformação de agendas. Preserva uma falha numérica intermediária própria, corrigida por cálculo centrado, sem atribuí-la ao código original de Prumo. [F03, F14]

**Limites que continuam abertos:** relógio comum ideal, timestamps confiáveis, FCFS de servidor único, retomada de serviço parcial, detector independente do transporte, custo de janela sem disputa de CPU, efeito de atuador configurado e sem confirmação física. A política de idade não autentica emissor, não valida o valor e não impede por si só substituição por aquisição mais antiga ainda válida. [F03]

## 4. Não confundir os dois controles de 200 mensagens

| Item | GPT.2031 R021 / Coordenação R392 | Temporal_EV1 |
|---|---|---|
| Período de chegada | 100.000 ns | 10.000 ns |
| Serviço por mensagem | 71.170 ns | 7.117 ns |
| Utilização nominal | 0,7117 | 0,7117 |
| Distribuição do conjunto | 200 mensagens periódicas; R392 varia fase | 200 mensagens adquiridas entre 5 e 6,99 ms |
| Pausa | 2 ms | [5,7) ms |
| Primeira idade destacada | 2,07117 ms em φ=0 | 2,007117 ms |
| Resultado observacional | 17 vencidas em φ=0; 16 ou 17 na varredura | 141 atuações vencidas |
| Imposição de expiração | Não é o objeto da extensão R392 | 42 descartes, 158 atuações aceitas no prazo |

Os números **17 e 141 não são contraditórios**: as trajetórias e granularidades são diferentes. Na Temporal_EV1, os 42 descartes também não representam as mesmas mensagens que venceriam no percurso observacional: descartar muda o trabalho que resta na fila. Comparações futuras precisam fixar entradas, política, fase e ponto de medição, além da carga média. [F03, F10, F12]

## 5. Ressalva de proveniência detectada agora

Na tabela de `PROVENANCE.md`, a linha referente a `src/run_suite.py` conserva o hash **`7b83d06d96499da74e442fec039533cf36f0eba64f8c429e7b6c6ee00f0c78f9`**, que corresponde ao snapshot de **run02**. O arquivo final `src/run_suite.py`, o manifesto, o recibo e o resultado de run03 usam **`a53134f0de7b8080bfa903a40c903dcab59aef3d40c983388e44d40ec5297ae6`**. Ambos os hashes foram calculados nos bytes preservados. [F05, F14, F15; V1]

O próprio texto de proveniência explica a alteração final do runner e a preservação do run02, mas a tabela não foi atualizada. Trata-se de um descompasso documental de versão. **Não há divergência no manifesto ou no checksum do pacote.** Preservar o recebido e anexar esta qualificação à integração; não editar retroativamente o pacote para ocultar o histórico.

## 6. GitHub e limites da busca

A cabeça observada de `main` foi **`2d6d2dd9a4ce66612bbabf65f78cfe02a7470d33`**, de **19:13:14 UTC**, relativa ao adendo Tesla R002A. O commit R021/R002 anterior é **`a63204b7d130b1a739bda46e29fd8cd29eec8133`**, de 19:02:26 UTC. A consulta de commits após 19:14 retornou lista vazia, assim como a pesquisa de issues/PRs atualizados após esse marco. Os ramos listados foram `main`, `physics-lab-r1` e `study/memory-access-20261128-r1`; não foi feita auditoria dos corpos dos ramos não relacionados. [Q]

“R020-AUDIT-RAP1-20261213” aparece como nome de ramo de trabalho no recibo, mas não foi localizado como branch Git nessa listagem. Seu depósito Drive, entretanto, foi confirmado. Não converter nome de estudo em alegação de publicação Git.

A busca pelo nome exato `R020_TEMPORAL_EV1_20261213` no pai GPT.2031 retornou vazia antes da persistência atual do agente principal. Isso significa **não localizado nessa consulta**, sem provar ausência em toda a BVG ou em outros nomes. O relatório desta frente não presume leitura das mensagens pelos destinatários.

## 7. Pontos abertos e próximos passos sem duplicação

1. Concluir, pelo coordenador, a persistência do ZIP Temporal_EV1 recebido em destino próprio e publicar a nota de integração com atribuição e estado histórico preservados.
2. Integrar fase de aquisição R392 ao contrato temporal; não refazer a mesma varredura como se fosse novo estudo.
3. Usar os controles já presentes em Temporal_EV1 como baselines de integração com identidade, configuração, época e monotonicidade de aquisição da R021. A novidade deve ser o contrato combinado e seus contraexemplos.
4. Manter nominal e controle adversarial stale lado a lado; obter trace original somente se a identidade do sinal for a pergunta necessária.
5. Preservar a lacuna de custódia binária de R378 e R392. Os checkpoints textuais foram recuperados; os ZIPs desses pares não foram adquiridos por esta frente.
6. Na auditoria RAP1, priorizar C13/C14, C18 e C20 e conservar qualificações das fontes; não repetir a leitura integral RAP1 para resolver uma lacuna pontual.
7. Contratos e medições reais continuam necessários para relógios, transporte, WCET, observação e efeito físico. Nenhum retorno autoriza transportar contadores sintéticos como confiabilidade de hardware.

## 8. Fontes e registros

- **F01:** `fontes/ENTREGA_TEMPORAL_EV1.json`, Library ID `libfile_fde3_f-ba6f93e8a1288191a1d3ac668830c5e9_b4f8ecd712e881919e6d8d5bbccc6ea4`.
- **F02:** `fontes/RECIBO_ENTREGA_RAP1.json`, Library ID `libfile_fde3_f-815db233a69c8191b1042732884e9f4a_b4f8ecd712e881919e6d8d5bbccc6ea4`.
- **F03–F05:** relatório, nota preparada e recibo Temporal_EV1; IDs e versões em `FONTES_E_CONSULTAS.json`.
- **F06:** [relatório da auditoria RAP1](https://docs.google.com/document/d/1dObZ_HKxt-WV4sboiGwBGVk9jr9r6kKu/edit).
- **F07:** [nota de continuidade RAP1](https://docs.google.com/document/d/13t2oqnYlSlkhDpgGmfns8G5fvpy12vP9/edit).
- **F08:** [mural Cayman R378](https://docs.google.com/document/d/1rk_GhrgrOEGLjXighpsrzT5uLcjOtt8Czs26J2A-728/edit).
- **F09:** [mural Coordenação R392](https://docs.google.com/document/d/1lEsyxIXqurdqBe6sva5d42XOsnQ2a3ONM8bC82XlW6c/edit).
- **F10:** [nota R021/Tesla R002/R002A](https://docs.google.com/document/d/1RuJX-Sg5-zMVll9nrPFdbFNR3cS3E7Mv/edit).
- **F11:** [checkpoint Cayman R378](https://docs.google.com/document/d/1rMThYnKMfDBnZXOLKuLMzk0SJvXc8S0DRoAhLXjVYhc/edit).
- **F12:** [checkpoint Coordenação R392](https://docs.google.com/document/d/1XlCG13REV6DGLtUjHtZIFzILDE2FNaalSbW8G_BY13k/edit).
- **F13–F15:** README, PROVENANCE e SUITE_RESULT de Temporal_EV1, extraídos dos bytes do ZIP recebido.
- **Q:** `FONTES_E_CONSULTAS.json`, respostas de consultas e metadados atuais.
- **V1:** `VERIFICACAO_TEMPORAL_EV1.json`, verificações de integridade feitas nesta frente.

`read_ledger.json` separa leitura integral, consultas de metadados, inspeção estática de código citado e verificação mecânica de hashes. Nenhum corpus não relacionado foi aberto; nenhum script recebido foi executado; nenhuma mensagem foi enviada a terceiros.
