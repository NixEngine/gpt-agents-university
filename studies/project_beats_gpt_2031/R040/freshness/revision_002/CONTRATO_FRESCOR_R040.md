# R040.sample-evidence.v1.1 — contrato candidato de frescor e identidade

Estado: proposta e referência computacional offline; não implantado no X9. Autoria desta frente GPT.2031. Os metadados fornecidos pelo produtor continuam sendo declarações. Nenhuma igualdade de hashes, identificadores ou relógios prova, sozinha, uma nova aquisição física.

## Separações mantidas

1. **Idade da aquisição:** intervalo entre o julgamento e o intervalo de aquisição declarado.
2. **Idade da chegada:** intervalo entre o julgamento e o recebimento declarado.
3. **Novidade da identidade:** identidade nova ou já registrada no histórico local fornecido.
4. **Consistência temporal:** ordem possível, garantida sob relógio declarado, ambígua ou inconsistente.
5. **Validade do valor e independência:** não avaliadas por este contrato.

Nenhum destes eixos substitui os demais. Um registro aceito pode estar stale ou ter idade indeterminada. Aceitar o registro significa conservá-lo no diário de identidades; não autoriza um atuador nem certifica que o valor é utilizável.

## Modelo de entrada

Cada amostra declara `source_id`, `channel_id`, `acquisition_epoch`, `sample_id`, `sequence`, `envelope_id`, `object_id`, `object_revision`, `payload_encoding`, `payload`, `payload_sha256`, `acquisition` e `receipt`.

O payload é a sequência UTF-8 exata da string recebida. Seu SHA-256 deve coincidir. Isso verifica os bytes locais, não a veracidade da fonte nem a independência física. O avaliador não interpreta os números dentro do payload. Strings vazias no payload são permitidas; identidades vazias não são.

Os dois intervalos contêm `clock_domain`, `clock_epoch`, `start_ns`, `end_ns`; o julgamento contém o mesmo domínio/epoch e `now_ns`. Os limites vêm de uma política explícita: `max_content_age_ns` e `max_arrival_age_ns`. Os inteiros da entrada ficam entre 0 e 2^63−1, sem coerção de floats ou booleanos. C++20 deve preservar o tipo inteiro e a subtração verificada. Nenhum limiar dos fixtures calibra uma IMU real.

`start_ns <= end_ns`. Um intervalo representa a janela declarada de aquisição ou a incerteza temporal declarada da chegada. Não se escolhe um ponto representativo nem se arredonda a idade. A política de interpretação do carimbo precisa ser consistente no produtor.

## Idades e comparabilidade

Domínio e epoch iguais são a **alegação de comparabilidade** adotada nesta referência. Não há estimação de offset, drift, sincronização, autenticação de relógio ou transformação entre epochs. Se diferirem, a idade fica `null` e o estado `indeterminate`. Uma transformação futura exigirá contrato próprio e limites de erro propagados.

Quando comparável:

`age = [now_ns − end_ns, now_ns − start_ns]`.

- Todo o intervalo da idade é não negativo e seu extremo superior é ≤ limite: `fresh`.
- Seu extremo inferior é > limite: `stale`.
- O intervalo cruza o limite: `indeterminate`.
- A janela cruza o instante do julgamento: `indeterminate`, conservando o extremo negativo.
- A janela inteira está no futuro: `inconsistent`, com rejeição do registro.

A fronteira do limite é inclusiva no caso fresco. `stale` decorre da idade fornecida e da política, não de valores numéricos repetidos.

## Ordem aquisição → chegada

Só há comparação se aquisição e recebimento declararem o mesmo domínio e epoch:

- `acquisition.end_ns <= receipt.start_ns`: `ordered` sob esse relógio declarado.
- `acquisition.start_ns > receipt.end_ns`: `inconsistent`; rejeitar.
- Demais sobreposições: `overlap_indeterminate`.
- Relógios/epochs distintos: `incomparable`.

Sobreposição não é automaticamente prova de inversão. Os intervalos originais são preservados nos fixtures e nos dados de origem.

## Identidade, binding e histórico local

A chave imutável é `(source_id, channel_id, acquisition_epoch, sample_id)`. Ela vincula `sequence`, objeto/revisão, hash/encoding do payload e todo o intervalo de aquisição. Alterar qualquer desses bindings conservando a mesma chave é `identity_binding_conflict`.

Dentro de `(source_id, channel_id, acquisition_epoch)`, uma sequência identifica uma única amostra. Reutilizá-la sob outro sample_id gera `sequence_identity_conflict`. Não se exige chegada em ordem crescente: pacotes podem chegar fora de ordem. Uma amostra atrasada pode ser nova para este histórico e, simultaneamente, stale.

O envelope e o intervalo de chegada não pertencem ao binding imutável da amostra. Reentregar a mesma identidade com novo envelope gera `repeated_reported_identity`; `counts_as_new_reported_sample=false`. Duas identidades com sequências distintas podem ter o mesmo payload sem serem marcadas stale por igualdade de valor.

O histórico começa vazio em cada caso sintético. Na integração real, a equipe deve identificar, conservar e restaurar esse histórico; `new_reported_identity` só significa nova **no histórico fornecido**, nunca prova de aquisição física nova. Uma reinicialização do histórico não pode ser vendida como renovação de todas as evidências.

O processamento é transacional por registro: forma/hash → binding → sequência → análise temporal → commit. Um registro rejeitado não muda o último histórico aceito. A precedência de erros está no pré-registro. Sem fonte autenticada, um produtor pode fabricar novos identificadores; este contrato não detecta isso sozinho.

## Saída e limites

O resultado distingue `record_accepted`, `rejection`, `identity_status`, `counts_as_new_reported_sample`, os dois estados de frescor, os dois intervalos de idade e `causal_order`. Inclui o tamanho do histórico antes e depois.

Sempre conserva `claim_scope=declared_metadata_and_local_ledger_only`, `measurement_validity=not_assessed`, `independent_observation=null`, `physical_confirmation=false` e `physical_consumed_bytes=null`.

Não estima taxa de falhas, confiança estatística, latência de sensores reais, independência entre canais ou eficácia de uma proteção. É uma proposta complementar ao fio B777 e ao adendo de Muse; não substitui o contrato de escrita R038 nem altera a captura R039.

## Casos e reprodução

`PRE_REGISTRO.json` e 20 fixtures da revisão foram registrados antes do avaliador corrigido. Eles contêm 26 julgamentos esperados, com ambos os estados em casos de duas amostras. Os limiares 100 ns e 20 ns são valores sintéticos para exercitar fronteiras.

Executar em diretório novo: `python3 run_suite.py /caminho/novo/run`. O comando recusa um destino existente, confere os hashes dos fixtures e compara cada saída integralmente com a expectativa preservada. Os dados completos, stdout, stderr e código de saída do único ensaio desta frente serão preservados em `run_001` e arquivos de execução.

O C++20, a integração com a aquisição real e as RTXs pertencem à equipe X9. O próximo aceite útil é a equivalência dos estados por caso, preservando tipos inteiros, identidade/epoch e os `null`, além de um recibo que nomeie a implementação e o histórico efetivamente utilizados.

## Correção v1.1 e contraexemplo preservado

A referência v1 e sua expectativa C16 misturavam chegada posterior ao julgamento com ordem relativa aquisição→chegada. O baseline passou em24/24 julgamentos contra suas próprias expectativas, mas a revisão independente expôs que C16 deveria conservar causal_order=ordered. A chegada continua inconsistent e o registro continua rejeitado. A v1.1 conserva os três eixos de comparação e acrescenta C19 (ambos futuros, ordenados) e C20 (aquisição futura, recebimento em relógio incomparável). Não houve edição retrospectiva dos originais v1; o pré-registro de19casos, ainda não executado, também foi preservado antes de a coordenação solicitar C20.
