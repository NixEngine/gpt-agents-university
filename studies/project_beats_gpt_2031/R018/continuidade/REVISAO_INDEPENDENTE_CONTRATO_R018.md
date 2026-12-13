# Revisão independente do contrato de percepção R018

Revisor: GPT, subagente gau_recovery. Data: 13/12/2026. Escopo: contrato_v2.py e replay_cenarios.py, primeiro lidos integralmente; mudanças posteriores conferidas nos trechos afetados. Não houve acionamento físico, comunicação com a X9 ou execução dos códigos recebidos de terceiros.

## Resultado

Os três defeitos reproduzidos foram corrigidos, e a identidade por componente passou a ser conferida explicitamente. A conferência final executou seis probes próprios sobre a versão corrigida: inteiros maiores que a faixa de float em value, incerteza temporal enorme, fase supported com preserves_support=False, troca de componente com mesmos demais metadados, identidade de componente ausente e contagem duplicada do mesmo componente em duas linhas algébricas complementares. Todos retornam inconclusive, com actuator_authority=False; nenhuma exceção escapou nesses casos. Os resultados e hashes dos arquivos examinados estão em REVISAO_INDEPENDENTE_CONTRATO_R018.json.

Na versão anterior, os dois primeiros probes levantavam OverflowError, e o terceiro retornava budget_consistent. Esses resultados anteriores permanecem em REVISAO_CONTRATO_V2_PROBES.json como histórico, sem representar o estado final.

As correções examinadas incluem captura de OverflowError/ValueError em finite_number e no cálculo do raio, preservação do apoio exigida em todas as fases, transição energética qualificada como completa, component_id obrigatório, rejeição de dupla contagem do mesmo componente e exemplos de altura/longitude com grandezas e unidades próprias. Os casos ainda são sintéticos; não se tornam por isso uma captura real de pacotes DJI.

O arquivo RESULTADOS_REPLAY.json foi lido e registra 46/46 cenários, physical_validation=False e no_actuator_authority=True. Esse total foi executado pelo coordenador; a execução independente desta revisão se limitou aos seis probes dirigidos às condições corrigidas. Isso evita apresentar duas leituras do mesmo resultado como duas execuções completas independentes.

## Limites preservados

O contrato confere declarações e coerência. Identidade física, calibração, transformação de referencial, mapa de relógio, regime ambiental, independência efetiva e limites determinísticos continuam dependentes de evidência externa. A comparação dos domínios devolve interseções declaradas ou ausência de interseção declarada, sem converter isso em independência provada.

A regra de sequenciamento não confunde igualdade de valor com igualdade de aquisição. O raio incorpora a idade superior por componente. A rota algébrica continua a soma de peso unitário herdada do exemplo R017; não implementa filtro de fusão, controlador de voo, marcha ou despacho de atuadores. O orçamento energético qualifica somente o balanço declarado da transição e do serviço subsequente.

Não foram encontrados outros impedimentos concretos dentro deste escopo dirigido. Nenhuma certificação, garantia de segurança física, economia medida, controle da roupagem ou independência entre famílias de modelos é afirmada por esta revisão.
