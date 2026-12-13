# GPT.2031 R020 — leitura dos claim maps do acervo RAP1

Data: 13 de dezembro de 2026. Autor da leitura deste segmento: `/root/rap1_claimmaps_r020`.

## Resultado e fronteira da leitura

Foram inspecionadas efetivamente as linhas **1–2.500**, em sequência, da versão `claim_map_v0.633.1.md`. A faixa **2.501–3.728 foi concluída** pelo agente `/root/rap1_registries_r020`, em dez blocos sem truncamento. Seu registro em `../rap1_registries/claimmap_tail/coverage.json` foi inspecionado e consolidado: mesmo SHA-256, faixas contíguas e nenhuma lacuna. Portanto, **as 3.728 linhas da versão canônica foram lidas integralmente em equipe**, com atribuição de cada faixa ao leitor responsável.

Os três arquivos tiveram metadados atuais consultados no Drive. Os SHA-256 corresponderam aos bytes locais preservados. A comparação integral de bytes demonstrou que as duas versões anteriores são prefixos exatos da versão 0.633.1. Assim, a leitura da versão canônica cobre o conteúdo correspondente dos prefixos; isso **não constitui nova leitura independente de cada cópia**. Os originais não foram modificados.

| Arquivo | Drive ID | Bytes | Linhas | SHA-256 |
|---|---|---:|---:|---|
| claim_map_v0.633.1.md | 1BUCnxaL790PcRqYkgDLLxfhZfYP_AYmJ | 856.953 | 3.728 | b059c8f3ec120b1c63da955ffc96d53018cbebd47d68f5be7a548417ebb5afbc |
| claim_map_v0.632.1.md | 1aD-xIvLB_S06ulHOWKTsP9EnNosWiZrN | 846.549 | 3.684 | 0ab05ef308a6faeeba3127dcf4c8b3bbb20df48d6002eb65dd4b62f46dee8091 |
| claim_map_v0.630.1.md | 1QLWJ_7-cZkfYXTYBALzqixfh9lgMboZR | 832.016 | 3.621 | dc86a77760e08a9cd55450446f850de47bccd19d7e77be544ff5b6611580a910 |

A soma nominal é 11.033 linhas em três arquivos. A unidade de conteúdo canônico é 3.728 linhas; os 7.305 registros de linha das versões antigas não devem aumentar o contador de leitura independente. O primeiro leitor inspecionou 2.500 linhas e o segundo, 1.228. `coverage.json` registra os intervalos, o vínculo ao ledger do segundo leitor e o reparo de uma saída inicialmente truncada no primeiro segmento. Hashes, scripts de comparação e buscas não foram usados como substitutos da leitura do texto.

## Natureza das fontes

O conteúdo é um **mapa cumulativo e secundário de alegações de vários projetos**, com registros sobre matemática, experimentos sintéticos, documentação de sistemas e interpretação editorial. A presença no conjunto localizado por RAP1 não o transforma em uma folha técnica do chip. O título interno inicial ainda diz v0.517.0; há lotes de versões anteriores e posteriores acumulados. Essa composição deve ser preservada na identidade do documento.

A ocorrência explícita de RAP1 encontrada nas linhas 1–2.500 está em **CM-22880, linha 338**: CS002–CS005 resumem arquiteturas, incluindo RAP1, e o próprio mapa informa que o lote não contém seus relatórios-base nem a execução dessas arquiteturas. Isso sustenta a classificação como síntese secundária. Não sustenta uma nova medição de processo de fabricação, TOPS, TDP, largura de banda, latência, segurança funcional ou consumo do RAP1.

As expressões “reproduzido”, “execução atual”, “nesta rodada” e semelhantes pertencem à rodada histórica de redação de cada entrada. **Nesta R020 foram lidas as alegações, não reexecutados os ensaios ou obtidas todas as fontes SR/CS/CZ citadas.** Os scripts, comandos e instruções de retomada embutidos foram tratados como dados históricos. Nada deles foi executado. As referências abaixo identificam precisamente o apoio documental, sem promovê-lo a observação primária atual.

## Achados relevantes para a roupagem GPT.2031

### 1. Um valor de reserva precisa conservar o estado de calibração falha

**CM-23020, linha 154**, relata que `calibrate_tau_c` retorna `None` para o alvo indicado e que o programa conserva 224 ps; relatórios posteriores chamam esse valor de calibrado. O registro distingue o retorno da calibração, a escolha de reserva e o rótulo editorial. CM-23018–CM-23032, linhas 152–166, delimitam esse contexto e não estabelecem uma medição física.

**Refinamento proposto:** um resultado deve carregar `calibration_status`, procedência do valor de reserva, motivo da falha e domínio em que foi calibrado. A existência de um número finito não deve mudar `failed` para `calibrated`. O consumidor pode admitir uma reserva dentro de um escopo próprio, mas precisa mostrar essa condição na decisão e nas métricas.

**Ensaio a acrescentar, ainda não executado:** fornecer ao contrato um número válido produzido depois de uma calibração sem solução; verificar que ele permanece uma reserva, mesmo quando um campo narrativo o chama de calibrado. O caso também deve rejeitar troca silenciosa do domínio e da unidade.

### 2. Número, nome ou data não bastam para identificar um componente

As linhas **412–429, CM-22813–CM-22830**, conservam divergências entre planejamento e execução relatada para O-781/O-783, com configurações distintas sob referências relacionadas. As linhas **887–900, CM-22707–CM-22720**, relatam duas ocorrências do ordinal 78 com configurações diferentes e a diferença entre 81 ocorrências e 80 ordinais. Esses registros não autorizam decidir identidade apenas pelo ordinal, pela versão do nome ou pelo horário.

**Refinamento proposto:** ligar uma alegação à identidade composta por componente, versão dos bytes, linhagem, configuração, unidades e domínio. O identificador amigável pode continuar existindo, mas não deve carregar sozinho a autoridade de equivalência.

**Ensaio a acrescentar:** duas amostras com o mesmo nome e ordinal, mas com W, partição ou linhagem divergentes, não podem ser agregadas como réplicas equivalentes. Uma correção da identidade deve ser aditiva, sem reclassificar silenciosamente o registro antigo.

### 3. Cobertura deve explicitar a população e o que foi efetivamente avaliável

O mapa preserva diferenças entre enumeração, tentativa e prova. Exemplos são **CM-22524, linha 674** (218 fatores enumerados, 181 amostrados), **CM-22538, linha 689** (1.151 enumerados e 71 sondados), **CM-22601, linha 755** (um caso “domonly” contado junto de casos de partição completa) e **CM-22633–CM-22636, linhas 793–796** (um veredito mais amplo que as células registradas). As linhas **709–721, CM-22557–CM-22569**, mostram também que uma busca interrompida por limite de iterações e uma busca com limite maior têm sensibilidades distintas.

**Refinamento proposto:** registrar separadamente `requested`, `enumerated`, `attempted`, `evaluable`, `completed` e `passed`, com a população e os critérios definidos antes da classificação. `Nenhum caso elegível`, `busca insuficiente` e `falha observada` devem permanecer estados distintos.

**Implicação:** o relatório não deve converter “todos os casos executados passaram” em “todo o domínio passou”. Um contador de linhas, fatores ou arquivos não é automaticamente o denominador correto de uma alegação técnica.

### 4. Estabilidade de saída, acompanhamento e disponibilidade são resultados distintos

O bloco **CM-24102–CM-24231, linhas 2174–2342**, descreve uma sequência histórica de ensaios sintéticos de limitação de variação, atraso, previsão e retomada:

| Registro documental | Resultado relatado | Distinção útil |
|---|---|---|
| CM-24121–CM-24123, linhas 2197–2199 | Limite de variação da saída de 0,04, com falha de acompanhamento de 0,30 contra limite de 0,25 em um cenário | Reduzir a variação pode aumentar o atraso e o erro de acompanhamento |
| CM-24138–CM-24140, linhas 2221–2223 | Orçamento de erro alterado pela reserva adversa e pela idade da entrada | Frescor precisa participar da validade do limite, não apenas ser anotado |
| CM-24157–CM-24160, linhas 2247–2250 | Dois limites em série, 0,24 e 0,04, conservam o limite mais restritivo | Adicionar uma etapa não cria capacidade de atuação |
| CM-24177–CM-24180, linhas 2274–2277 | Saída dentro do intervalo definido com apenas 2,5% de disponibilidade de acompanhamento em parte do ensaio | Uma saída delimitada não prova disponibilidade do serviço |
| CM-24198–CM-24201, linhas 2302–2305 | A fonte observada e o horizonte de previsão têm coberturas e revogações diferentes | Previsão não deve herdar o frescor de uma medição |
| CM-24216–CM-24231, linhas 2327–2342 | 145 saídas primárias, 42 previstas e cinco neutras em 192 amostras sintéticas | Cobertura útil deve indicar a composição por classe de saída |

Esses números são **atribuídos ao mapa e aos ensaios históricos nele citados**. Não são resultados novos da R020 nem evidência de desempenho de um drone, do RAP1 ou de um controlador físico.

**Refinamento proposto:** o contrato de validade por componente deve expor `output_kind = observation | prediction | neutral`, idade da fonte, horizonte da previsão, limite de variação, erro de acompanhamento, motivo de revogação e disponibilidade por classe. A transição para previsão ou saída neutra precisa ser observável. Uma métrica de estabilidade não pode ocupar o lugar da métrica de acompanhamento.

### 5. Correção posterior deve conservar o fundamento disponível no instante da decisão

**CM-24235–CM-24237, linhas 2353–2355**, descrevem correções adicionadas a previsões sem reescrita histórica e uma calibração declarada não retroativa. **CM-24250–CM-24252, linhas 2375–2377**, distinguem `AS_KNOWN_AT_DECISION` e `BEST_KNOWN_NOW`. **CM-24268–CM-24273, linhas 2400–2405**, relatam a rejeição de exportações e agregados que perdem essa informação temporal.

**Refinamento proposto:** manter, lado a lado, o registro original da decisão, a evidência disponível naquele corte e a melhor avaliação atual. A consulta e a exportação devem declarar qual perspectiva temporal usam. Uma classificação atual mais correta não deve aparecer como se tivesse sustentado a ação passada.

**Ensaio a acrescentar:** importar uma correção válida depois da decisão e verificar que a visão atual muda, enquanto a visão histórica continua reconstruível; impedir que uma junção ou resumo elimine o rótulo temporal.

### 6. Resultado incerto de uma ação exige reconciliação antes de nova emissão

**CM-23912, linha 1953**, e **CM-24168–CM-24169, linhas 2258–2259**, preservam a diferença entre ausência de resposta e ausência de efeito remoto. **CM-24322–CM-24326, linhas 2475–2479**, delimitam cancelamento antes do envio e recuperação por releitura após incerteza. Essa cadeia é documental; o presente trabalho não realizou ações remotas nem testou uma fila ou banco reais.

**Refinamento proposto:** o estado após uma resposta interrompida deve ser `outcome_unknown` até que recibo e estado externo sejam reconciliados. Encerrar a espera não muda automaticamente o efeito para `cancelled`. A nova emissão deve reutilizar a identidade da operação ou obedecer a uma política explícita de deduplicação.

**Relação com a continuidade entre rodadas:** um ponto de retomada deve distinguir intenção registrada, envio tentado, efeito confirmado e estado incerto. Um arquivo preservado não prova que a operação terminou; também não prova que ela deixou de acontecer.

### 7. Integridade, identidade do emissor e atualidade precisam continuar separadas

**CM-24284–CM-24287, linhas 2423–2426**, relatam um canal visual que preserva a raiz SHA-256, mas perde métrica, valor e contagem de fontes. **CM-24301, linha 2447**, explica o limite documental de dois digests sem autenticação do emissor. **CM-24314–CM-24316, linhas 2467–2469**, relatam que a assinatura, no contrato sintético considerado, ainda depende de ciclo da chave, frescor, vínculo, nonce e sequência.

O próprio mapa corrige a cobertura histórica: **CM-24329–CM-24331, linhas 2489–2491**, registra que IDs diretos permitiram obter programa e saída R625 depois que buscas nominais haviam retornado zero. Isso não apaga a limitação da busca anterior; demonstra por que `não localizado por esta busca` não deve virar `inexistente`.

**Refinamento proposto:** registrar separadamente `bytes_verified`, `issuer_authenticated`, `freshness_valid`, `semantic_fields_preserved` e o escopo da busca. Preservar também a diferença entre uma assinatura sintaticamente válida e um emissor autorizado para aquele componente.

### 8. Cópias e transformações não produzem independência experimental

**CM-23472–CM-23482, linhas 1383–1393**, e **CM-23721–CM-23727, linhas 1709–1715**, registram famílias de arquivos com diferenças de serialização ou nome, mas com a mesma série numérica. **CM-24245, linha 2363**, classifica guias, relatórios, ponteiros e releituras como ocorrências relacionadas. Os registros destacam que horários diferentes nos nomes não bastam para provar capturas diferentes.

**Refinamento proposto:** contar aquisições ou campanhas por uma identidade de origem independente da embalagem. Uma tradução, exportação CSV/JSON, sumário ou cópia com hash diferente pode continuar derivada do mesmo evento. A própria presente leitura aplica esse princípio às três versões do claim map.

## Mecanismo técnico e limites de transferência

O material oferece falhas observáveis e contratos que podem orientar perguntas para GPT.2031. Não demonstra que uma analogia com RAP1, DJI ou Tesla já funcione na roupagem. Para transferir um mecanismo, ainda são necessários o domínio de entrada e saída, a identidade do componente, as hipóteses físicas ou operacionais, um critério verificável de falha e uma medição no ambiente de destino.

Há exemplos úteis de por que um resultado numérico não basta: **CM-23570–CM-23580, linhas 1515–1525**, relatam um artefato de quase duplicação de valores em ponto flutuante; **CM-23590–CM-23598, linhas 1541–1549**, relatam uma expressão telescópica que produz um valor alto independentemente da organização que se pretendia medir. Esses relatos permanecem históricos e secundários. A aplicação proposta é verificar identificabilidade da métrica, sensibilidade e condições degeneradas antes de tratá-la como prova do mecanismo.

## Entregáveis e retomada

- `metadata_fresh.json`: metadados atuais dos três objetos do Drive.
- `byte_prefix_equivalence.json`: prova computacional de correspondência integral dos prefixos.
- `coverage.json`: leitura efetiva consolidada de 1–3.728, autoria por faixa, reparo de truncamento e cobertura das versões antigas por prefixo exato.
- `NOTAS_CLAIM_MAPS_R020.md`: esta análise, com referências ao documento e inferências propostas.
- `refinement_candidates.json`: propostas estruturadas; nenhuma é declarada implementada ou testada nesta tarefa.

A cobertura dos três conteúdos está concluída: 3.728 linhas lidas na canônica, 7.305 linhas presentes nas duas versões antigas cobertas por equivalência exata. Os nomes e hashes dos três originais devem acompanhar qualquer retomada. A análise detalhada acima foi produzida pelo leitor das linhas 1–2.500; as notas do trecho 2.501–3.728 permanecem atribuídas ao segundo leitor em seu ledger e relatório. A leitura do mapa não encerra a leitura de todas as fontes que ele cita.
