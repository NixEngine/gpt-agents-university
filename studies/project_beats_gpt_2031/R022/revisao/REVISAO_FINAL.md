# R022 — revisão independente do comando e da recuperação

## Resultado

**Dois defeitos concretos foram encontrados e corrigidos. O mesmo harness independente registrou 22/24 verificações no snapshot inicial e 24/24 na versão corrigida.** Os sete grupos A01–A07 foram examinados dentro do escopo sintético declarado. O modelo continua sem interface de dispositivo, execução física, autenticação da concessão, controlador de fallback ou validação histórica.

A versão revista e aprovada neste escopo tem SHA-256 `bc484391bbac8dba6926f3e6a22c8c183a19454b6886defc75a0400452b73fb2`. A aprovação se refere aos invariantes e limites descritos aqui; não certifica a integração que ainda não existe. Os requisitos `REQUIREMENTS.md` foram escritos antes de abrir a implementação e conservam SHA-256 `0649066b5db63e01084ec862eaab19a270df8cf8f96523df8dabbf875088a000`.

## 1. Prefixo válido perdido quando um quadro posterior falha

Na versão inicial, `Framer.feed` acumulava comandos válidos em uma lista local. Se um quadro posterior na mesma chamada tivesse comprimento zero, a função lançava `ValueError` e perdia o prefixo já reconhecido. Entregar os mesmos bytes em duas chamadas permitia obter o primeiro comando antes da falha.

| Mesmo fluxo de bytes | Quadro válido entregue inicialmente |
|---|---:|
| `feed(quadro_válido + comprimento_zero)` | 0 |
| `feed(quadro_válido)` e depois `feed(comprimento_zero)` | 1 |

Isso tornava a disponibilidade do prefixo válido dependente da divisão arbitrária da leitura. Não era uma falha de TCP; era uma diferença observável da API do parser sintético.

A correção introduz `FramingError.completed_frames`, uma tupla com os comandos completos anteriores à falha. O parser permanece em falha até reset explícito. O cliente que consome esse campo agora obtém um comando nos dois particionamentos. O harness também verificou que um fluxo válido dividido byte a byte preserva os mesmos dois comandos do bloco único.

**Limite da correção:** o cliente precisa tratar explicitamente `completed_frames`; capturar e ignorar a exceção volta a descartar esse prefixo por decisão do cliente. Não existe adapter/socket integrado que já faça esse tratamento em uma aplicação externa. A exceção preserva informação; não aplica comandos nem observa seu efeito.

## 2. Retorno a uma época de sessão antiga reativava pendência

Na versão inicial, `reconnect` exigia apenas que o nome da próxima sessão fosse diferente do atual. O caminho link1 → link2 → link1 era aceito. Como a pendência antiga de link1 continuava no armazenamento, uma concessão nova permitia aplicá-la depois do retorno ao mesmo rótulo.

O contraexemplo mínimo foi:

1. Receber e admitir seq=0 em link1, t=1.
2. Desconectar em t=2; conectar link2 em t=3.
3. Desconectar em t=4; conectar novamente link1 em t=5.
4. Conceder autorização lógica em t=6; aplicar a pendência antiga em t=7.

Resultado inicial: `APPLIED_IN_MODEL`, com uma transição de fase. A mensagem ainda estava dentro do prazo, portanto o defeito não era envelhecimento: era reutilização da identidade de uma sessão aposentada.

A correção conserva `used_sessions` e rejeita qualquer nome já usado naquela instância. O mesmo contraexemplo agora impede a reconexão a link1, mantém link2 como sessão corrente e não aplica o comando antigo. A rejeição não cria uma concessão.

**Limite da correção:** o histórico está em memória na instância sintética. Persistência através de reinício, geração global de épocas, autenticação e continuidade entre processos exigiriam contrato próprio. `source_epoch`, `session_epoch`, `reference_epoch` e configuração continuam entradas cujo significado deve ser mantido pela integração.

## 3. Demais oráculos confirmados

| Grupo | Evidência independente e alcance |
|---|---|
| A01 — perda | Três eventos pretendidos e dois aceitos deixam operador em S e receptor em N1; o próximo evento comum conserva o deslocamento. A contagem analítica de máscaras alinhadas módulo quatro é 1 + 70 + 1 = 72 entre 256. |
| A02 — duplicata/enquadramento | Duas conversões sem proteção avançam duas fases; a mesma identidade admitida duas vezes no modo protegido aplica uma vez e conserva o primeiro recebimento. Partições byte a byte mantêm os quadros completos. |
| A03 — validade no uso | Prazo de 1.602.000 ns é aceito no empate e rejeitado 1 ns depois. Sequência 100 não rejuvenesce aquisição nem aceita referência antiga. Mudança de referência e conflito após admissão são detectados no uso. Relógio desconhecido não admite. Sequência booleana não contamina o registro válido. |
| A04 — observação/fase | N0 e N1 têm saída imediata igual; o próximo evento e tick produzem −1 e +1. Dwell [2,1,1,1] retorna N0 com r=−1 e exposição −7, preservando a história [−1,−2,−2,−1,−1]. |
| A05 — reconexão | Pendência da sessão anterior é rejeitada. Comando fresco da nova sessão continua sem aplicação quando falta concessão. Reutilização da sessão antiga agora é rejeitada. |
| A06 — dependência comum | As seis linhas publicadas correspondem ao oráculo booleano caminho disponível ∧ recursos compartilhados disponíveis. Perder um caminho preserva o outro; perder relógio ou potência compartilhados impede os dois no escopo declarado. |
| A07 — fallback | Entradas frescas recebem somente `INPUTS_QUALIFIED_ONLY`. Referência de época diferente ou estado posteriormente em conflito impedem a qualificação. O resultado não cria lei de controle nem autoridade física. |

A convenção do implementador é P=−1 e S=+1, inversa à convenção ilustrativa dos requisitos. A saturação usa [−4,+4], em vez de [−8,+8]. Os oráculos foram mapeados explicitamente para essa convenção e não atingem a saturação; sua conclusão permanece a mesma. Exposição é soma discreta de posições sintéticas, não distância, rumo ou trajetória física.

Igualdade da observação instantânea entre os dois neutros não foi promovida a prova de indistinguibilidade sob qualquer história: o próprio próximo evento discrimina os estados. Restaurar fase ou ângulo também não apaga automaticamente o histórico do acumulador.

## 4. Fronteiras de integração que permanecem

O parser e a reconexão são objetos separados. Não foi implementada uma rotina que associe automaticamente cada buffer a uma época de sessão ou que descarte restos ao reconectar. A defesa contra mistura de sessões requer esse adapter e uma política explícita. O presente estudo sustenta o parser e o controlador nos seus contratos locais; não uma pilha Ethernet completa.

A06 é uma tabela independente de dependências declaradas. Seus resultados não desligam automaticamente o controlador de comandos ou invalidam relógios no armazenamento. A ponte entre essas peças permanece proposta. Não há estimativa de independência estatística ou probabilidade física de falha.

A07 verifica pré-condições de entradas. Não calcula direção, equilíbrio, estabilização, parada ou retorno. Esse recorte é coerente com o resultado `controller_not_implemented`; não deve ser apresentado como um fallback funcional completo.

O requisito de sequência contígua bloqueia eventos após lacuna; a recuperação dessa lacuna permanece não implementada. A fase esperada é comparada com o estado interno sintético, sem estabelecer que um observador real conheceria a fase física. Concessão lógica é entrada externa, e todos os recibos continuam com `hardware_authority=false`.

O código R021 incorporado é byte a byte a versão previamente revista, SHA-256 `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93`. Sua qualificação temporal é condicional aos limites de relógio e à identidade fornecidos. A composição atual é sequencial e não demonstra uma transação atômica entre verificação e atuação concorrente.

## 5. Evidência, versões e contagens

| Etapa | SHA-256 do código | Verificações independentes |
|---|---|---:|
| Snapshot inicial preservado | `9173d29c8b6dc514778ff0710381287619c2af7b803708d696e136f4f69f72e9` | 22/24; duas falhas |
| Snapshot corrigido preservado | `bc484391bbac8dba6926f3e6a22c8c183a19454b6886defc75a0400452b73fb2` | 24/24 |

As saídas próprias do produtor — 29 verificações iniciais e 32 após correção — foram preservadas separadamente. Não foram somadas às 24 como novos cenários independentes. As 2.048 linhas de traço, 256 máscaras e 423 cortes de framing são dados do produtor, não milhares de ensaios físicos.

O harness independente foi executado uma vez sobre cada snapshot completo, com a mesma entrada e as mesmas expectativas. Os dois probes mínimos usados antes da correção para localizar as falhas não constituem campanha adicional. Não se regeneraram as campanhas R021/R002 nem se executou código histórico.

Arquivos principais: `REQUIREMENTS.md`, `probes_independentes.py`, `RESULTADOS_INICIAIS.json`, `RESULTADOS_CORRIGIDOS.json`, snapshots inicial/corrigido, cópia exata do módulo R021 e saídas do produtor. `MANIFEST_REVISAO.json` registra tamanhos e hashes. Nenhuma implementação do produtor foi editada pelo revisor; nenhuma escrita remota foi realizada.
