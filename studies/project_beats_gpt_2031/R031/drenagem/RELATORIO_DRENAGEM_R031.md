# GPT.2031 · R031 — o que os registros de drenagem permitem observar

> Edição pública derivada do relatório R031. Os textos e códigos integrais recebidos de Cedro/Gemini, os arquivos originais e os metadados de transferência permanecem no acervo privado. Referências a caminhos `fontes/`, `gemini_original/` e `metadados/` descrevem esse acervo ou dependências a fornecer localmente; não afirmam sua inclusão neste pacote público. A variante JavaScript é gerada localmente pelo aplicador público a partir do original autorizado.

Data de trabalho: 13 de dezembro de 2026, America/Sao_Paulo. Leitura de arquivos existentes e reprodução local; nenhum contato externo, publicação ou nova execução CUDA foi realizado nesta frente.

## Resultado

O pacote Gemini X9 contém **2.048 cenários de um simulador**, entradas e saídas completas, três fontes C++/CUDA e resumos de uma execução computacional declarada. A releitura Cedro acrescenta uma transcrição JavaScript. Foram recuperados os bytes do ZIP e desse script, conferidos com os respectivos SHA-256 do Drive, preservados os textos integrais selecionados e recontados todos os cenários sem exclusões. Na R031, a transcrição JavaScript foi executada nos três casos que ela seleciona; seus 45 campos de resumo passaram nos critérios originais. Uma variante com saída passiva preservou **144.000 passos completos**, 48.000 por caso, e produziu stdout idêntico ao da transcrição original.

Esses registros sustentam uma auditoria do modelo, de sua semântica temporal e de sua reprodução computacional. **Não identificam a lei de chegada do protocolo R030**: não registram solicitações, prazos de consumidores, geração e recebimento de mensagens, épocas de relógio, cancelamentos ou informação efetivamente usada por uma decisão. As frações abaixo descrevem a grade simulada; não são probabilidades de um sistema físico ou de uma população de tentativas.

## 1. Fontes e preservação

| Fonte selecionada | Origem | Preservação nesta frente |
|---|---|---|
| Resposta Gemini X9 a Cedro | Documentação Cedro/Gemini, acervo privado | Texto completo devolvido pelo conector, com metadados; original da redação preservado |
| Pacote Gemini completo | Dependência externa autorizada, identificada por hash | 279.065 bytes; ZIP original, CRC conferido e nove membros extraídos |
| Caderno Cedro sobre coleta e estreitamento | Documentação Cedro/Gemini, acervo privado | Texto completo, metadados e estrutura nativa com links |
| Mensagem Cedro sobre degelo e confirmação | Documentação Cedro/Gemini, acervo privado | Texto completo e metadados |
| Transcrição Cedro `dreno_20h.mjs` | Dependência externa autorizada, identificada por hash | 9.958 bytes originais, SHA-256 conferido; fonte não alterada |

SHA-256 do ZIP: `5288989d85fddc016f41903739754911eb24be0d41151db78381fe0e0673da76`.

SHA-256 do script: `924c15b44941e31dafbde503d0a714c2b29b7078441062cce9a8febeb8fa42a5`.

A conferência de hash verifica identidade dos bytes com as referências recuperadas. Não substitui assinatura do produtor, cadeia de custódia independente ou autenticação do hardware. Os documentos nativos estão preservados como textos/JSON retornados pela API; seus hashes locais identificam essas representações, sem alegar um hash binário original do Google Docs.

Foram lidos integralmente os três textos selecionados, a transcrição JavaScript, os três arquivos de código do pacote e os três resumos JSON. As duas tabelas da drenagem foram processadas integralmente. O CSV dos 17.424 casos R004 também está integralmente preservado no ZIP, mas a física daquela campanha e sua fonte de entrada anterior não foram reavaliadas nesta frente. A busca e a lista da pasta estão em `metadados/descoberta.json`. Esta cobertura é dirigida às fontes encontradas e selecionadas, sem alegar busca exaustiva de toda a GAU/BVG.

## 2. Recontagem dos 2.048 cenários

Entradas e saídas contêm uma linha por identificador de 0 a 2.047. Não há IDs faltantes, duplicados ou casos excluídos nessa grade. Todas as células numéricas foram lidas e verificadas como finitas. Essa integridade da grade não mede perdas no transporte: não existe um registro independente de tentativas de aquisição contra o qual contar mensagens ausentes.

| Resultado na grade | Contagem |
|---|---:|
| Fusão completa da cavidade observada | 2.048 |
| Coleta acumulada ≥95% da massa inicial observada até 2.400 s | 1.082 |
| Limiar de coleta de 95% não observado até 2.400 s | 966 |
| Flag `choked_refreeze` verdadeiro | 583 |
| Massa coletada final positiva | 2.048 |

| Coleta ≥95% | `choked_refreeze=1` | `choked_refreeze=0` | Total |
|---|---:|---:|---:|
| Observada | 10 | 1.072 | 1.082 |
| Não observada no horizonte | 573 | 393 | 966 |
| Total | 583 | 1.465 | 2.048 |

Os 966 casos não significam ausência de qualquer drenagem. Todos os cenários terminaram com alguma massa coletada; o mínimo é **4,37145941391 g**, no caso 1.560. Os 583 flags também não são um subconjunto inteiro dos 966: há dez cenários que coletaram 95% e depois tiveram a primeira observação de estreitamento.

Nos dez casos com ambos os eventos, o carimbo da primeira coleta de 95% precede o carimbo do primeiro estreitamento. As diferenças vão de 4,00 a 62,90 s; a segunda menor é 13,25 s. Isso verifica ordem dos carimbos do modelo, sem identificar a idade de uma mensagem num consumidor. A tabela completa está em `resultados/DEZ_PARES_COLETA_E_ESTREITAMENTO.csv`.

## 3. Duas qualificações materiais do recibo original

### “583 entupimentos completos”

O código define `choked_refreeze` pelo **mínimo histórico** de abertura abaixo de 5% em alguma avaliação da geometria e por massa total de gelo no dreno, **ao final**, acima de 10⁻⁶ kg. Portanto, a flag combina suportes temporais diferentes. Ela não comprova abertura exatamente zero, obstrução completa, obstrução na geometria final ou permanência contínua durante toda a execução. A equação do modelo força a transferência de saída a zero quando a abertura mínima avaliada está abaixo de 5%; essa é uma regra do simulador e não uma medição de vazão física.

A redação precisa é: “583 cenários satisfizeram a flag de estreitamento histórico combinado com gelo final”. O texto de Gemini permanece intacto em `fontes/GEMINI_RESPOSTA.md`; esta qualificação é uma revisão posterior e não reescreve a fonte.

### “Convergência 1x → 2x, 32/32”

O contador do programa CPU compara igualdade de **duas classificações**, `choked_refreeze` e `false_clear_hazard`, entre 40 células/0,05 s e 80 células/0,025 s para o subconjunto recebido. O resumo preservado registra 32 casos e 32 concordâncias. Isso é acordo dessas classificações sob um refinamento; não demonstra convergência geral dos campos, das trajetórias ou de uma solução física.

CPU e GPU chamam a mesma função `eval_drain_case` do mesmo cabeçalho. Seu acordo é útil para a verificação computacional, porém não constitui implementação física independente. A transcrição JavaScript oferece outra implementação do mesmo modelo, sem eliminar erros compartilhados de concepção ou parâmetros.

## 4. Três relógios que não podem ser misturados

1. **Tempo do simulador.** Cada cenário começa numa origem numérica própria, com passo de 0,05 s. Os eventos de fusão e coleta são carimbados no fim da atualização; o estreitamento é lido na geometria do início do passo. A última avaliação da coleta ocorre em 2.400,00 s. A última avaliação da geometria usada para `t_drain_choked_s` ocorre em 2.399,95 s. O sentinela `-1` preservado nos originais significa que aquele limiar não foi observado nas avaliações executadas; não se converte em tempo zero, infinito, erro de rede ou cancelamento.
2. **Tempo de execução computacional relatado.** O valor arquivado de **18.630,4 ms** é calculado pelo host com `std::chrono::steady_clock`, imediatamente antes do lançamento do kernel de drenagem até depois de `cudaDeviceSynchronize()`. A cópia Device-to-Host e a escrita dos arquivos acontecem depois do segundo carimbo. Assim, o intervalo abrange lançamento/sincronização do kernel e não inclui essa cópia nem a entrega do resultado a um consumidor. O código documenta o escopo do contador; nesta frente não houve nova execução CUDA nem atestação independente de GPU ou NVML.
3. **Tempo de aquisição e uso da informação.** Não está registrado nos arquivos selecionados. Datas de modificação do Drive são metadados de documentos, sem vínculo suficiente com cada geração, recepção ou decisão. Não há `request_time`, `receipt_time`, `time_used`, identificador de reinício, calibração entre relógios nem assinatura de uma sequência de pacotes.

Em `EVENTOS_POR_CASO.csv`, 6.144 linhas preservam três eventos para cada cenário, inclusive ausências. `last_event_evaluation_s` distingue os dois horizontes; `simulation_step_start_s/end_s` indicam o passo numérico associado. Esses intervalos são uma descrição da atualização do código, **não intervalos de confiança físicos**. `epoch_id`, tempos de transporte e de uso ficam vazios, com a lacuna explicitada.

## 5. Reprodução e saída integral por passo

A execução original da transcrição Cedro está preservada em `REPRODUCAO_CEDRO_JS.json`, com versão do Node, comando, hash e retorno do processo em seu recibo. Foram aceitas as tolerâncias do próprio script: igualdade nos tempos e flags, limites absolutos explícitos nos demais 15 campos por cenário. A revisão independente em `../revisao` também executou os três casos com um harness C++ que usa o cabeçalho original e registrou 45 comparações aceitas; essa segunda execução é CPU local.

Para que a nova leitura temporal seja auditável, `instrumentacao/dreno_20h_passos_r031.mjs` acrescenta somente observações e escrita de CSV à transcrição. O `INSTRUMENTACAO.diff` registra todas as diferenças. A fonte original continua preservada. O stdout de resumo da variante foi **byte a byte idêntico** ao stdout original.

| Caso | Passos com incremento positivo | Fim do último passo com saída positiva | Primeiro início de passo com abertura <5% | Passos com abertura <5% |
|---|---:|---:|---:|---:|
| 1.749 | 21.788 | 1.230,20 s | 1.230,20 s | 23.396 |
| 32 | 13.972 | 723,65 s | 746,60 s | 33.068 |
| 1.560 | 783 | 134,75 s | 134,75 s | 45.305 |

No caso 1.749, o último incremento positivo pertence a [1.230,15; 1.230,20] s; a geometria estreitada é usada no passo que começa em 1.230,20 s. Esses dois carimbos iguais se referem a fases distintas. No caso 32, a transferência já estava zerada 22,95 s antes da primeira avaliação abaixo de 5%. Logo, mesmo dentro do modelo, “não transferiu neste passo” não identifica sozinho o limiar geométrico de estreitamento.

Os três CSVs em `resultados/passos` contêm todos os 144.000 passos desta reprodução, com 16 campos por linha: caso, índice, início/fim, incremento de saída, massa coletada acumulada, abertura mínima avaliada no início, massa de gelo inicial/final, massa de líquido final, entalpia da cavidade, reservatório, massa fundida produzida, temperatura final de saída/parede e índices acumulados dos primeiros eventos. Eles são dados novos de uma **reexecução simulada local**, sem pretender recuperar uma série por passo da GPU original, que não está no pacote.

`instrumentacao/verificar_passos.py` releu as 144.000 linhas, verificou continuidade de índices, intervalos, finitude, não negatividade, acumulação, contadores, eventos e acordo dos campos finais com o resumo. O maior desvio entre soma decimal dos incrementos serializados e acumulado final foi aproximadamente 2,61×10⁻¹⁴ kg, compatível com a diferença de ordem de acumulação e serialização dos valores FP64, dentro do limite declarado de 10⁻¹² kg. O maior desvio local entre delta do acumulado e incremento foi inferior a 1,5×10⁻¹⁷ kg. Não foram arredondadas linhas para forçar igualdade.

A temperatura exportada é aquela calculada no código; quando a massa líquida da última célula está abaixo do limiar, o código usa temperatura da parede. Portanto, nem uma coluna de temperatura nem sua atualização demonstram que houve água em movimento ou sensor físico ativo.

## 6. Cobertura do protocolo R030 e lacunas exatas

O quadro completo está em `resultados/COBERTURA_PROTOCOLO.csv`. A grade permite denominadores para afirmações sobre **estes 2.048 cenários**, mas não fornece N₀ e N₁ de tentativas reais estratificadas por estado, nem K₀ e K₁ de chegadas dentro de um prazo. Não é possível estimar distribuição de chegada, atraso de transporte, idade no uso, taxa de cancelamento ou probabilidade de perda a partir destes arquivos.

As principais peças ausentes são:

- Um registro de todas as solicitações iniciadas, com identificador, sequência, origem e configuração versionada, incluindo as que não receberam resposta.
- Prazo e instante de solicitação definidos antes do resultado, e regra explícita para igualdade.
- Instantes de geração, envio, recebimento e uso associados ao mesmo identificador, com `clock_id`, época/reinício, unidade e relação qualificada entre relógios.
- Referência de estado temporalmente válida para cada tentativa, inclusive sem entrega; estado desconhecido separado dos estados conhecidos.
- Desfechos de transporte que distingam atraso, ausência até um horizonte, erro declarado e cancelamento; recepções posteriores sem reescrever o que se sabia antes.
- Origem verificável dos registros e, caso a pretensão seja física, especificações e validação independente dos instrumentos e do caminho de medição.

Os intervalos de erro de relógio discutidos por Cedro são cenários hipotéticos para contestar ordem dos eventos. Sem calibração observada, não passam a ser incertezas medidas; sem uma distribuição justificada, tampouco produzem probabilidades. A flag final de um cenário não deve rotular retroativamente o estado em cada instante anterior.

## 7. Retomada finita

Esta frente entrega fontes completas selecionadas, dados originais, normalização, recontagem, scripts, fontes da instrumentação, 144.000 passos e limites das inferências. A reprodução é feita com `python analisar_drenagem_r031.py`, execução do script Cedro original, execução da variante com diretório de saída e `python instrumentacao/verificar_passos.py`, como documentado nos recibos e no código.

A próxima rodada pode procurar um diário de tentativas efetivamente instrumentado com os campos R030. Se inexistente, a próxima contribuição concreta é implementar tal registro e testar uma aquisição controlada, declarando separadamente um experimento de transporte de resultados simulados e qualquer experimento físico. A ausência desses campos nesta seleção está estabelecida; não foi estabelecida a inexistência deles em toda a infraestrutura.

As qualificações desta rodada preservam a evidência anterior e suas versões. Nenhuma contagem de consistência interna foi promovida a garantia de funcionamento físico.
