# GPT.2031 R020 — leitura do trecho final do mapa de afirmações RAP1

## Escopo e cobertura

Foi lido sequencialmente o intervalo **2501–3728** de `claim_map_v0.633.1.md`, em **10 blocos sem truncamento**, totalizando **1228 linhas**. O agente responsável por este trecho é `/root/rap1_registries_r020`; as linhas 1–2500 ficaram atribuídas a `/root/rap1_claimmaps_r020`, cujo ledger independente deve ser combinado antes de declarar a cobertura integral colegiada.

Fonte recuperada: `recovery/GPT2031_R019/rap1/1BUCnxaL790PcRqYkgDLLxfhZfYP_AYmJ.raw.txt`. O arquivo possui 856953 bytes e 3728 linhas; seu SHA-256, verificado novamente após a leitura, é `b059c8f3ec120b1c63da955ffc96d53018cbebd47d68f5be7a548417ebb5afbc`.

O ledger `coverage.json` registra os dez intervalos, notas por bloco e a verificação de continuidade. Esta leitura alcança o texto do mapa. Não transforma referências do mapa em fontes originais lidas, nem resultados históricos ali descritos em experimentos executados nesta rodada. Nenhuma instrução ou código embutido foi executado.

## Achados úteis para GPT.2031

Os achados abaixo são **conteúdo atribuído ao mapa**, seguido de propostas de refinamento. A auditoria de cada fonte primária continua dependendo de seu próprio arquivo, identidade e leitura.

| Trecho lido | Limite identificado no mapa | Refinamento proposto |
|---|---|---|
| 2501–2750 | Histórias localmente consistentes e assinaturas podem coexistir com visões divergentes; a substituição da âncora de confiança pode preservar a autoconsistência. | Vincular cada verificação à identidade da âncora, ao período observado e ao domínio consultado. Uma resposta vazia só demonstra ausência dentro de um universo explicitamente fixado. |
| 2501–2625 | Rejeitar um resultado após uma chamada dependente não equivale a impedir que a chamada ocorra; blocos alinhados não cobrem automaticamente todas as janelas deslizantes. | Registrar a ordem efetiva dos eventos e distinguir prevenção, detecção e compensação. Certificados incrementais devem declarar sobreposição, limites e escopo exato. |
| 2626–3000 | Recibo, efeito remoto e observação do sistema de arquivos são diferentes; contagens, rótulos e imagens podem coincidir sem identificar a mesma população. | Separar solicitação, aceite, execução, efeito observado e verificação posterior. Preservar o universo de objetos e a procedência de cada representação. |
| 2751–3000 | A contagem de miniaturas foi corrigida em duas etapas: capacidade da grade não era ocupação; 95 passou a 92 e depois a 91. | Preservar as correções e sua ordem. O estado mais recente deve apontar a justificativa da revisão sem apagar a afirmação anterior. |
| 3001–3250 | PNGs podem ter pixels iguais e bytes diferentes; hashes de DER e PEM pertencem a domínios distintos; prefixos curtos coincidentes não substituem hash completo. | Declarar qual identidade está sendo comparada: bytes, representação normalizada, pixels, estrutura ou interpretação. A igualdade em um nível não deve ser promovida aos demais. |
| 3001–3250 | Poucos vetores corretos não validam desempenho; contadores corretos não garantem que um resultado satisfaz o alvo; títulos de sucesso podem contrariar dados internos. | Vincular resultados a precondições, cobertura de casos e pós-condições observáveis. Medidas de velocidade, validade e quantidade devem ter evidências próprias. |
| 3251–3500 | Textos ficcionais, personificações e sínteses posteriores aparecem junto a obras originais; ressalvas tardias mudam a interpretação das passagens iniciais. | Registrar autoria, gênero, data, edição, mediação e grau de leitura. Ler o fechamento e os apêndices antes de consolidar a interpretação. |
| 3501–3625 | Uma simulação descrita no mapa preserva norma, mas retorna sucesso incondicionalmente; uma soma cíclica de fases é identicamente nula. | Antes de usar um teste como evidência, exigir demonstração de que ele falha para algum contraexemplo relevante. Uma identidade matemática pode validar a implementação da identidade sem discriminar a hipótese física. |
| 3626–3728 | Logs, matrizes, manifestos e sidecars da mesma execução podem repetir a mesma alegação; os fontes aprovados finais continuam ausentes em casos específicos. | Contar execuções e origens independentes, não o número de documentos derivados. Vincular o resultado ao hash do produtor realmente disponível. |

## Limites específicos das alegações experimentais

No trecho 3626–3728, o mapa descreve uma tabela RHO com 400 registros e 100 por rótulo, sem EEG bruto, canais, sessões ou locais. A presença de `PAF_true` constante por classe requer cautela na interpretação das classificações. A acurácia de 379/400, a AUC e o teste de permutação descritos não têm o mesmo significado e não demonstram, por si, generalização para uma população externa. O mapa não permite inferir fraude; permite limitar o que a tabela sustenta.

O mesmo trecho preserva a diferença entre resultados históricos que falharam e execuções posteriores aprovadas. Uma falha de teste Qt localiza uma expectativa, mas não revela a alteração final de 53 bytes quando o arquivo aprovado está ausente. Capturas iguais antes e depois tampouco demonstram que não houve gravações transitórias. Essas limitações devem permanecer explícitas em qualquer síntese da bancada.

No trecho 3501–3625, o mapa relata problemas em `tesla_simulations.py`: retorno de sucesso incondicional, velocidade construída a partir de uma frequência de entrada e fechamento cíclico de fases que força o indicador a um valor constante. Esses são achados registrados no mapa, não uma inspeção ou execução direta desse script por este agente. Uma futura auditoria deve recuperar a fonte e construir controles capazes de distinguir os resultados esperados dos contraexemplos.

## Pistas para o caderno de Nikola Tesla

O mapa oferece caminhos de pesquisa, sem substituir a leitura dos originais:

- **CM25036/CM25037, linhas 3486–3487, referência SR10855:** discussão atribuída a Tesla em 1899 sobre registro exato, perdas por radiação e análise do circuito inteiro. Pode orientar uma comparação com os conceitos atuais de balanço de energia, medição e identificação de sistema. O original ainda precisa ser confirmado pelo leitor responsável pelo caderno.
- **SR10868/SR10869:** referências de patentes relacionadas a gerador e turbina. A publicação de uma patente documenta uma proposta e suas reivindicações; o próprio mapa distingue isso de desempenho medido.
- O texto de 1909 sobre Marte aparece no mapa com distinção entre crença e demonstração e com quatro cópias da mesma identidade. As cópias não constituem quatro testemunhos independentes.
- O diário de Colorado Springs é tratado como fonte primária mediada por edição, com possibilidade de erros. A autoria histórica não transforma automaticamente toda interpretação em conhecimento físico confirmado hoje.
- Digitalização, hash, número de páginas, OCR parcial e leitura semântica têm coberturas diferentes. O mapa preserva casos de fac-símiles de 593 páginas obtidos e identificados, mas não lidos semanticamente de forma integral. Uma página de encaminhamento do Internet Archive também não equivale ao livro.
- Antologias e textos posteriores intitulados como revelações ou diários perdidos precisam conservar autoria e mediação próprias. Diálogos de IA, persona e extrapolações de consciência são dados do acervo, não testemunho original de Tesla.

## Contagem sem inflação

Esta contribuição acrescenta **1228 linhas diretamente lidas do mapa nesta rodada**. Ela não soma automaticamente as versões anteriores do mesmo mapa e não declara o conteúdo de seus alvos como lido.

A prova separada dos registros em `NOTA_REGISTROS_R020.md` usa outra categoria: **14974 ocorrências de linhas nas duas versões antigas cobertas por identidade exata com intervalos já lidos em R019**. Foram **857 linhas diretamente relidas dos registros em R020**, sem novo conteúdo único. Essas três medidas devem permanecer separadas: leitura atual do mapa, releitura atual dos registros e transferência de cobertura por identidade comprovada.

## Estado final

O trecho atribuído a este agente está concluído. Restam, fora deste escopo, a união com o ledger do leitor das linhas 1–2500, a leitura dos originais selecionados para o caderno Tesla e qualquer reprodução experimental que o projeto decida realizar. Não houve gravação remota por este agente.
