# R019 — releitura integral do índice de fontes v0.633.1

## Resultado e alcance

Foi concluída a leitura literal, sequencial e integral das **7.662 linhas** do arquivo local `1LAxG6iZ0qKjNvy-audsts3iS57mPbD4S.raw.txt`, em **37 intervalos contíguos**, sem lacunas. O arquivo conserva **1.462.812 bytes** e SHA-256 **`a2abe84777b243f9db5d75d525f0abb08474ec044e2b5a789afec28ee8961b1b`**, iguais aos valores anteriores à leitura. A cobertura estruturada e as notas por intervalo estão em `coverage.json`; a lista tabular está em `coverage_intervals.csv`.

Esta passada cobre **o índice cumulativo fornecido**, que reúne documentos de diversas famílias do acervo. Não equivale à leitura das obras, dos arquivos, dos programas, dos pacotes ou das páginas externas que o índice enumera. A leitura integral do documento técnico RAP1, realizada na rodada anterior, possui registro próprio em `rap1_variant_a/` e não foi recontada aqui.

As expressões “executamos”, “reproduzido”, “nesta rodada” e equivalentes presentes no índice continuam atribuídas às execuções históricas narradas pelo documento. Nesta passada, nenhuma instrução embutida foi executada; nenhum circuito, controlador, simulação, API, build ou publicação descritos foi operado. As verificações atuais restringem-se à cobertura contígua, à identidade do arquivo lido e ao formato do metadado pontual indicado abaixo.

## Achado direto adicional de integridade documental

Na **linha 7.649**, a entrada **SR-11000**, referente a `recovery_manifest_v0.422.0.json`, apresenta como SHA-256 a cadeia:

`a6f6d305875d43be39b966ef2d8cb4e26c37e1344644ef4040032274ae7`

Ela contém **59 caracteres hexadecimais**, enquanto a representação hexadecimal completa de SHA-256 exige 64. O índice não a marca como abreviada. Portanto, essa célula não serve como digest completo verificável. O achado não demonstra corrupção do documento citado nem permite reconstruir os cinco caracteres faltantes. A ação adequada é recuperar os bytes desse produtor e recalcular o hash, preservando a declaração original e acrescentando a correção com proveniência. Não foi feita essa recuperação nesta frente.

## Achados que refinam o contrato R019

As linhas abaixo são localizadores da leitura do índice. Quando o conteúdo relata um teste histórico, a conclusão permanece uma interpretação documental; não é reprodução independente nesta passada.

| Relação observada no índice | Localização da leitura | Consequência proposta para R019 |
|---|---|---|
| Repetições, recibos, snapshots e novas serializações podem conservar a mesma observação subjacente. | 3.078–3.615; 6.367–6.529 | Manter separadamente identidade de observação, evento de transporte, sessão e epoch de seleção. Receber novamente não renova frescor da captura. |
| Cancelar uma espera local não desfaz necessariamente um efeito remoto já produzido; presença, autoria, entrega e efeito têm estados próprios. | 3.836–4.266 | Após resposta perdida, preservar estado desconhecido e reconciliar antes de repetir qualquer futura operação externa. A FSM sintética não deve sugerir que cancelamento local reverteu o mundo. |
| Recusar uma saída depois de uma chamada dependente é diferente de impedir essa chamada. O texto também discute checagem tardia após importação. | 5.008–5.411 | Conferir escopo, epoch, ordem temporal e validade antes da transição que depende deles. Estados de erro posteriores não apagam eventos anteriores. |
| Um verificador pode aprovar domínio vazio ou uma única entrada sem testar a pergunta que pretendia responder. | 5.008–5.411 | O teste deve especificar externamente o objeto esperado e o evento adversarial. Um tracker ID repetido não pode ser seu próprio oráculo de identidade. |
| Saída degradada que conserva um limite pode deixar de prestar o serviço de seguimento esperado. | 4.633–4.819 | Separar continuidade de rastreio, disponibilidade de observação, limitação de saída e autoridade. Um estado conservador não significa “alvo acompanhado”. |
| Significados de símbolos e hashes podem mudar entre versões ou representações; alguns aparentes conflitos são resolvidos ao identificar o domínio correto. | 3.078–3.615; 4.460–4.632; 6.530–6.724 | Exigir versão semântica, componente, câmera/stream, referencial e domínio do identificador. Não inferir equivalência apenas pela mesma string. |
| Uma imagem foi descrita como reproduzida pixel a pixel, mas com bytes diferentes por metadados de software. | 6.171–6.366 | Definir qual igualdade está sendo testada: bytes, pixels, geometria, associação temporal ou objeto. Nenhuma delas, isoladamente, concede identidade pessoal ou autorização. |
| GUI e monitores podem misturar estado persistido, cálculo atual e entrada de teste. Um rótulo de sucesso pode corresponder apenas ao retorno de um ramo. | 6.171–6.529 | Exibir origem e estado de observação de forma explícita. Separar solicitação, confirmação recebida, estado reportado e observação fresca. |
| Classificações podem surgir por correspondência lexical indevida; o índice relata `DH` dentro de um nome e `PoW` dentro de `power`. | 6.530–6.724 | A coincidência de um identificador ou rótulo não deve autorizar reassociação. Testar colisão, reutilização de ID e múltiplos candidatos com objeto-oráculo separado. |
| Certas reproduções históricas verificam tautologias ou consequências dos próprios parâmetros. O código de fases cíclicas soma diferenças que se cancelam. | 7.256–7.446 | Incluir casos que possam refutar a continuidade: objeto B com ID reaproveitado, observação antiga após nova seleção, câmera trocada e perda com candidato visualmente semelhante. Teste verde precisa de hipótese discriminante. |
| Versões maiores preservam afirmações anteriores e acrescentam cautela, correção ou qualificação ao final. | 6.725–7.097 | Correções devem acrescentar novo estado/proveniência sem reescrever retroativamente o que estava disponível na seleção anterior. Recuperação de condição não restaura automaticamente autorização antiga. |
| O último trecho recupera logs e diagnósticos, mas continua sem os 53 bytes que distinguem um teste C++ falho de sua versão aprovada. | 7.447–7.662 | Estado aprovado e causa da aprovação são alegações distintas. A FSM pode registrar resultado conhecido sem inventar a explicação ou a identidade ausente. |

Essas consequências são propostas de engenharia para a roupagem GPT.2031. Não constituem características atribuídas aos produtos DJI. As evidências oficiais de tracking DJI permanecem no relatório `DJI_R019_perda_reassociacao_relatorio.md` e no registro de 18 fontes do diretório pai.

## Cobertura, proveniência e correções que devem permanecer visíveis

O índice faz distinções úteis entre ocorrência, identidade binária, identidade textual, fonte intelectual e confirmação independente. ZIPs reempacotados, relatórios derivados e cópias em provedores diferentes podem acrescentar proveniência sem acrescentar uma observação independente. Em sentido inverso, bytes diferentes não provam independência conceitual: podem ser duas serializações ou versões do mesmo conteúdo.

Nas seções v0.626–v0.630, o próprio índice registra leitura **seletiva** e OCR **amostral** de livros e dossiês longos. Assim, a expressão “todos os membros têm identidade documental” e a diferença binária zerada de um contêiner não autorizam afirmar que todas as páginas foram lidas. Esta distinção é preservada no relatório e no registro de cobertura atual.

O material também contém mudanças de estatuto entre hipótese, ficção, proposta de implementação, resultado esperado, relato de execução e resultado observado. Formalismo, autoridade nominal, fonte hospedada em domínio institucional e selo de aprovação não eliminam a necessidade de preservar essas categorias. O conteúdo instrucional de personas e protocolos citado pelo índice foi tratado como dado do acervo.

Várias lacunas são posteriormente fechadas por novas ocorrências ou correções. Isso não torna falsa a observação anterior de ausência localizada; demonstra que a cobertura era limitada. Para R019, a analogia útil é temporal: conhecimento posterior pode corrigir a interpretação, mas não deve ser apresentado como se já sustentasse uma decisão passada.

## Encerramento desta frente

Não há intervalo pendente deste arquivo. O ledger cobre `[1, 7662]` sem sobreposição ou lacuna. O documento permaneceu inalterado; foram acrescentados apenas o relatório, os registros de cobertura, os achados derivados e o manifesto desta frente. A pesquisa DJI R019 já estava concluída antes desta releitura.

O próximo trabalho concreto sugerido por esta leitura é corrigir, mediante bytes primários, o metadado SHA-256 de SR-11000 e manter a separação entre **continuidade observada**, **candidato de reassociação** e **nova autorização de seleção** na integração da FSM. A recuperação desse produtor e a revisão do código ficam fora desta alocação.
