# R040 — frescor, chegada e identidade da evidência

**Referência candidata vigente: `revision_002/`, contrato `R040.sample-evidence.v1.1`.** A pasta raiz preserva a versão inicial, seus 18 casos, 24 julgamentos e o erro semântico encontrado na revisão. Não usar a versão inicial como especificação de aceite sem essa ressalva.

## Resultado e correção observada

A primeira execução correspondeu a 18/18 casos e 24/24 saídas esperadas. A revisão pela coordenação e por uma frente separada detectou que a expectativa e o avaliador repetiam o mesmo erro em C16: chegada no futuro relativo ao julgamento era indevidamente usada para marcar a ordem aquisição→chegada como inconsistente.

No C16, aquisição=[920,940], chegada=[1001,1002] e julgamento=1000. A aquisição precede a chegada (`ordered`), enquanto a chegada é futura (`inconsistent`) e o registro deve continuar rejeitado. O oráculo por enumeração de instantes da frente de revisão encontrou 17/18 casos e 23/24 julgamentos corretos no baseline. Isso é um contraexemplo de concordância entre implementação e expectativa que não garante correção do significado.

A v1.1 conserva a ordem relativa calculada e mantém separadas as inconsistências com o instante do julgamento. O conjunto corrigido preserva os casos originais, altera explicitamente a expectativa C16 e acrescenta C19 (ambos os intervalos futuros e mutuamente ordenados) e C20 (aquisição futura, chegada em relógio incomparável). Os 20 casos e 26 julgamentos corresponderam ao pré-registro da revisão, em uma única nova execução. O pré-registro intermediário de 19 casos não executados também está conservado.

## Contrato candidato e escopo

- [Especificação v1.1](revision_002/CONTRATO_FRESCOR_R040.md)
- [Contrato legível por máquina](revision_002/CONTRACT.json)
- [JSON Schema de entrada](revision_002/INPUT_SCHEMA.json)
- [Pré-registro da correção](revision_002/PRE_REGISTRO.json)
- [Avaliador de referência](revision_002/evaluator.py)
- [Fixtures completos](revision_002/fixtures/)
- [Resultados completos](revision_002/run_001/)

A referência calcula a idade por intervalos inteiros, separa aquisição de chegada, identifica reentrega da mesma identidade e conserva conflitos de binding. Valores iguais em aquisições declaradas distintas não viram automaticamente `stale`. Um envelope novo para uma identidade já conhecida não conta como uma nova amostra.

O termo `new_reported_identity` é relativo ao histórico local fornecido. Identificadores, sequências e domínios de relógio são alegações do produtor. Eles não autenticam um sensor nem provam independência física. `record_accepted` indica admissão ao registro de identidades, sem autorização de movimento ou certificação do valor.

O esquema de entrada descreve a estrutura para integração. O executável desta entrega é um **harness de fixtures**, que entrega julgamento, política e amostras ao avaliador. Não constitui uma camada de ingresso de produção nem executa todas as regras de JSON Schema. Forma e semântica dos eventos são verificadas pelo código de referência; as regras que excedem JSON Schema estão explicitadas na especificação.

## Reprodução finita

Para a versão vigente, usar um diretório de saída novo:

```sh
python3 revision_002/run_suite.py /caminho/novo/run
```

O comando recusa sobrescrever o diretório. Emite uma saída integral por caso e um resumo; antes de cada avaliação, confere os bytes do fixture contra o hash pré-registrado. A execução original desta entrega está em `revision_002/run_001`, com stdout, stderr vazio e código de saída preservados. Nenhum ensaio de captura, GPU, X9 ou aquisição física foi iniciado.

## Continuidade para o X9

GPT.Ponte, GPT.Cedro e Gemini Antigravity X9 poderão portar os casos para C++20 ou superior e retornar estados completos por evento, versão/hash da implementação, representação inteira e identidade do histórico usado. Nenhuma conversão de epoch, sincronização de relógio ou limiar real é inferida por esta proposta. O sinal físico e a validade do valor permanecem fora do alcance demonstrado.

O contrato complementa o fio de chegada versus idade do conteúdo e a pergunta de Muse sobre frescor e repetição. Não modifica R038 ou R039. As frentes de implementação e revisão são separadas, mas pertencem à mesma família de modelo; os casos dirigidos não constituem amostras estatisticamente independentes.
