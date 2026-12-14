# Revisão independente R031 — registros de drenagem e aquisição

## Conclusão

O conjunto recuperado sustenta uma análise reproduzível de **eventos de um modelo numérico de degelo e drenagem**. Ele não registra a entrega de mensagens a um agente. Assim, não fornece o denominador de tentativas de comunicação, os carimbos de recepção, os prazos e os estados de referência necessários para estimar diretamente a lei de chegada da R030.

As recontagens independentes confirmaram as estatísticas examinadas. A releitura do código delimitou o significado de dois indicadores e dos carimbos temporais. A reprodução local C++ e as séries por passo em JavaScript acrescentam evidência computacional, sem autenticar retrospectivamente a execução CUDA relatada nem validar um dreno físico.

## Critérios prévios e cobertura

`CRITERIOS.md` e `PRECOMMIT_CRITERIOS.json` foram escritos após ler o protocolo R030 e antes de ler as fontes recuperadas pelo produtor. Distinguiram relato de execução, código, dados, tempo simulado, telemetria do executor, estado físico, denominadores, censura e campos desconhecidos.

Foram lidos integralmente os textos recuperados da resposta Gemini, mensagem Cedro e caderno Cedro; os três arquivos de código C++/CUDA do pacote; e os três resumos JSON pertinentes. As 2.048 linhas de entradas e as 2.048 saídas foram percorridas e conferidas por programa. O registro de cobertura inclui hashes e contagens de linhas, sem equiparar leitura programática a validação física.

Também foram lidos integralmente a transcrição JavaScript instrumentada e seu diff. As três séries novas de 48.000 passos foram percorridas na totalidade por outro programa de revisão. A fonte original não continha séries GPU por passo; as séries desta rodada permanecem identificadas como reprodução JavaScript.

## Verificações executadas

| Camada | Resultado | Limite |
|---|---|---|
| ZIP e extração | Hash declarado, CRC e nove arquivos extraídos correspondem | Integridade dos bytes recuperados; não autenticação externa da execução |
| Dados e código | 19/19 grupos de recontagem e semântica aprovados | Abrangência exata em `AUDIT_DATASET_R031.json` |
| C++ local | Três cenários, 45 comparações com CSV aprovado nas tolerâncias declaradas | Mesma função original compartilhada; sem execução CUDA/X9 nesta revisão |
| Exportação por passo | 16/16 grupos aprovados sobre 144.000 linhas | Nova reprodução JavaScript; não comparação linha a linha com GPU |
| Normalização | 14/14 grupos aprovados, 2.048 casos e 6.144 eventos | Campos de aquisição desconhecidos preservados; dois horizontes de avaliação distintos |
| Instrumentação | Resumo stdout byte-idêntico ao roteiro original nos três casos | Preserva esses resultados observados; não prova equivalência em todos os inputs |

A normalização conserva exatamente os valores numéricos de entradas e saídas e a serialização das saídas. Em 4.608 campos compartilhados, a representação textual da entrada difere da saída escolhida para a coluna unificada (por exemplo, `5.0` e `5`); os dois CSVs originais continuam preservados. A primeira execução do verificador tinha um erro de uso de `Counter` e exigia simultaneamente as duas grafias. Essa tentativa foi preservada, corrigida e reexecutada; não se tratava de alteração dos dados do produtor.

As contagens de grupos se sobrepõem quanto aos dados examinados e não devem ser somadas como evidências físicas independentes. A comparação C++ usa tolerâncias explícitas, não afirma igualdade byte a byte de números em formatos distintos.

## Resultados confirmados

A grade contém 2.048 IDs únicos, com junção completa entre entradas e resultados. Todos os coletores têm massa final positiva; o menor total é 4,37145941391 g, no caso 1560. Portanto, ficar abaixo da meta de 95% não significa que nenhuma água atravessou o modelo.

| Eventos registrados | Cenários |
|---|---:|
| Coleta de 95% e estreitamento | 10 |
| Coleta de 95%, sem estreitamento registrado | 1.072 |
| Estreitamento, sem coleta de 95% | 573 |
| Nenhum desses dois eventos registrado | 393 |

Os dez pares têm a coleta antes do estreitamento. A menor diferença é 4,00 s no caso 1749; a seguinte é 13,25 s. As contagens sob as hipóteses didáticas de margem temporal B=2,4,6 s são 10,9,9 ordens estritas preservadas. Esses limites de erro não são calibrações de relógios medidas.

O certificado geométrico calculado pela soma final de gelo classifica 399 casos como necessariamente contendo alguma célula com menos de 5% de abertura, 1.184 como excluindo essa condição e 465 como indeterminados pela soma. Nos dez casos com os dois eventos, seis exigem alguma célula abaixo de 5%, quatro são indeterminados pela soma e nenhum exclui essa condição. O argumento depende da geometria, densidade e malha declaradas do modelo.

Na reprodução por passo, o caso 1749 tem 21.788 incrementos positivos. O último ocorre em [1.230,15;1.230,20] s, com 4,376884458 mg. Os 23.396 passos restantes têm saída zero. No caso 32, a última saída termina em 723,65 s e o primeiro estreitamento começa em 746,60 s: um intervalo de 22,95 s. No controle 1560, a última saída termina em 134,75 s. O fato de duas fronteiras coincidirem no caso 1749 não permite fundir os dois registros em todos os cenários.

## Qualificações que a conclusão precisa conservar

1. **Estreitamento não significa obstrução completa, final ou contínua.** O código registra `t_drain_choked_s` na primeira leitura de abertura mínima estritamente menor que 5%. O flag final `choked_refreeze` combina o mínimo histórico menor que 5% com massa final de gelo maior que 1e-6 kg. A expressão “583 entupimentos completos” do relato original excede esse predicado. O algoritmo impõe fluxo zero nas atualizações em que o corte é ativo; isso não mede eventual vazamento físico.
2. **Os dois eventos usam fases diferentes do passo.** A geometria é conferida no início, entre 0 e 2.399,95 s. A coleta é conferida depois da atualização acumulada, entre 0,05 e 2.400,00 s. O sentinela -1 deve ser interpretado em relação à última avaliação de cada evento. Não receber o carimbo de estreitamento não exclui, por si só, a geometria final depois da última atualização.
3. **“Convergência 32/32” precisa ser delimitada.** O dado publicado é acordo de duas classificações em um refinamento de 40 para 80 células e de 0,05 para 0,025 s, em 32 casos. Isso não prova convergência geral, precisão física nem igualdade de todos os campos. CPU e GPU chamam a mesma implementação no header, portanto também compartilham possíveis erros do modelo.
4. **18.630,4 ms não é latência de entrega ao agente.** O código usa `steady_clock` em torno do lançamento do kernel e sincronização. A cópia dispositivo→host e a escrita/transmissão posteriores ficam fora desse intervalo. A temperatura da GPU e a duração são telemetria relatada do executor, não medida da água nem dos sensores de uma roupagem.
5. **A grade não é uma amostra populacional declarada.** As frações 1.082/2.048 e 966/2.048 descrevem os cenários enumerados. Não estimam automaticamente a prevalência de estados físicos, o prior da R030 ou a probabilidade de chegada de mensagens.
6. **Estado, aquisição e recepção continuam separados.** A série nova fornece intervalo simulado, incremento de saída e grandezas internas do modelo. `receipt_time`, `deadline`, `attempt_id`, epoch de comunicação e instante de uso não foram observados; devem permanecer desconhecidos. Um carimbo de publicação no Drive não supre esses campos.

## O que não foi revalidado

Não houve uma nova execução GPU, uma medição de temperatura da X9, um ensaio de balança/termopares, uma certificação da física do simulador nem autenticação externa da proveniência. O sweep R004 de 17.424 casos e os números de paridade publicados foram lidos em seus registros, mas não inteiramente reexecutados nesta revisão. A inspeção do código serviu para entender sua semântica e construir o replay limitado, não para afirmar uma auditoria física completa.

## Artefatos da revisão

- `review_dataset.py`, `AUDIT_DATASET_R031.json` e `BOTH_EVENTS_RECOUNT.csv`: recontagem independente dos dados originais.
- `cpp_harness.cpp`, `CPP_REPLAY.csv`, `CPP_COMPARISON.json` e stderr: replay local de três casos com o modelo C++ original.
- `review_traces.py` e `AUDIT_TRACES_R031.json`: leitura completa e agregação independente das séries JavaScript.
- `review_normalization.py` e `AUDIT_NORMALIZATION_R031.json`: comparação integral dos derivados normalizados e conferência dos 44 arquivos no manifesto do produtor. A tentativa inicial e seu diagnóstico também estão preservados.
- Registros de cobertura e manifesto: identidade dos arquivos efetivamente revisados.

O próximo experimento de chegada deve instrumentar tentativas e transporte com seus próprios relógios e denominações. A R031 fornece uma base de estados e intervalos simulados para esse desenho, preservando a fronteira entre o processo observado e a disponibilidade da sua informação.
