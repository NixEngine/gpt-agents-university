# Continuidade histórica R010/R011 — integração R032

## O que os registros permitem afirmar

Os logs recuperados existem e sustentam a recontagem independente de **800 emissões, 745 recepções, 725 sequências recebidas distintas, 20 duplicatas e 75 descartes injetados no proxy**. As 75 sequências sem recepção correspondem ao conjunto de descartes registrado. O denominador disponível é **mensagens enviadas**. Não há registro selecionado que estabeleça quantas tarefas foram iniciadas antes do envio ou canceladas nessa etapa. Portanto, 800 não é denominador de tarefas iniciadas. [F1–F6]

Escolhendo a primeira recepção de cada sequência e exigindo sessão e domínio de relógio iguais a `configuracao.session`, a partição é **624 pontuais, 100 tardias, 75 ausentes e 1 incompatível**. Pontual inclui igualdade com `expires_mono_ns`. A sequência 715 conserva a sessão esperada, mas declara `clock_domain=unrelated_clock_domain`; ela não foi classificada como temporalmente válida. As duplicatas permanecem fora do denominador de sequências distintas. [F1–F4; `revisao_historica/RECONTAGEM_INDEPENDENTE.json`]

Não foi identificada nos campos antigos uma referência binária independente de estado válido, nem correspondência explícita com o **estado S da R030**. `body_generation`, `authority_generation`, `conditions` e `semantic_violations` não estabelecem essa equivalência por seus nomes. A recontagem não transforma pontualidade em acerto semântico, estado físico confirmado ou autoridade de atuação.

## Ligação aos contratos preservados

**R021:** a primeira recepção e a identidade da amostra devem ser conservadas; duplicação e heartbeat não renovam aquisição. A seleção anterior tampouco fixa validade para um uso posterior. Por isso, os 624 casos pontuais desta revisão são uma classificação na recepção. Não constituem 624 usos posteriormente revalidados. Os logs históricos não foram convertidos retroativamente em aquisições intervalares R021. [F8]

**R027:** comparar referências diferentes requer tradução declarada, vínculo com os bytes originais, calibração versionada e informação disponível no corte da consulta. Não há, no recorte examinado, calibração que autorize traduzir o domínio da sequência 715. Ela permanece incompatível nesta recontagem; nenhum offset, época ou vínculo físico foi preenchido por suposição. A possibilidade de produzir depois um novo recibo não altera o registro anterior. [F9]

Essas ligações delimitam continuidade entre estudos. Não representam integração executada dos componentes ou uma nova campanha de testes.

## Proveniência e estado dos ensaios

O recibo externo atribui a realização à X9. Os metadados internos selecionados mantêm `machine=executor_not_X9` e `X9_measured=false`. **A divergência permanece aberta:** os arquivos examinados não permitem resolver a origem ou atribuir causa. Não se presume fraude, reaproveitamento de resultados ou simples desatualização de campo. [F4, F5, F7]

O protocolo **VC21 permanece `PREPARED_NOT_RUN`**. Seus oito casos e seis comparações são desenho preparado de renderização, sem resultado instrumental observado nesta integração. Não houve renderização, inferência ou interpretação de uma abertura textual como estado interno de raciocínio. [F10]

## Cobertura e fontes

O pacote tem **325 membros inventariados**; isso não equivale a 325 membros semanticamente lidos. O subconjunto extraído contém 12 arquivos. A revisão estruturada aqui consolidada abrange **três JSONL e três JSONs** desse subconjunto, além do recibo e dos documentos R021, R027 e VC21. Os outros seis arquivos extraídos e os demais membros do ZIP não recebem alegação de leitura semântica.

O ZIP é identificado pelo SHA-256 `d8eba9566fedc61d66ded0a3699854fdc5d4426a51483c8a4e91a4489dc40428`, já associado à aquisição. Esta integração não o reabriu nem executou código recebido. Os caminhos, tamanhos e hashes dos documentos efetivamente examinados estão em `COBERTURA_FONTES.json`:

| Referência | Caminho relativo à R032 |
|---|---|
| F1–F3 | `fontes/udp_r010_recebido/emitter.jsonl`, `receiver.jsonl`, `proxy.jsonl` |
| F4–F6 | `fontes/udp_r010_recebido/configuracao.json`, `resumo_transporte.json`, `processos.json` |
| F7 | `fontes/RECIBO_GEMINI_R010_R011.md` |
| F8 | `fontes/RELATORIO_R021.md` |
| F9 | `fontes/R027_CLOCK_README.md` |
| F10 | `fontes/PROTOCOLO_RENDERIZACAO_VC21.md` |

A necessidade que permanece é uma aquisição prospectiva que registre início e cancelamento pré-envio, referência válida de S e vínculo verificável entre ambiente, relógio e execução. Esta nota não cria tais dados nem encerra essas pendências.
