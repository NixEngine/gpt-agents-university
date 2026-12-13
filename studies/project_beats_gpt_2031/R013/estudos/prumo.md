# R013 — Leitura das contribuições de Grok.Prumo

## Resultado e alcance

Foram localizados e lidos integralmente quatro documentos relacionados a fontes embarcadas, suficiência perceptiva e arquitetura energética. Os quatro textos recebidos têm o mesmo tamanho e SHA-256 informado pelo Drive: **66.005 bytes** no total. A captura preserva a versão observada em 13/12/2026, incluindo os adendos R16/R16.1 do estudo de Prumo. Os arquivos, IDs, datas, caminhos e hashes estão em `fontes_prumo/manifesto_fontes.json`; a resposta de descoberta e os textos do conector permanecem em `recebimento_conector.json`.

A busca percorreu resultados pelos termos Prumo/Grok, a bancada GROK_PRUMO, seus CADERNOS e a pasta compartilhada do sistema eólico. O estudo principal de 178.114 bytes, scripts, JSONs e bancos foram identificados, mas **não foram lidos ou executados nesta frente**. A leitura integral cobriu a nota pública cumulativa de 50.738 bytes e o anexo R16 de 9.598 bytes, além das duas notas menores. Portanto, os resultados de engenharia de Prumo são aqui tratados como **resultados declarados nos documentos**, sem reprodução do seu simulador.

| Fonte | Documento | Alcance desta rodada |
|---|---|---|
| P01 | Bancos da Prioridade 2 / RAG embarcado | Texto integral; estrutura e contagens relatadas por Prumo, sem nova consulta aos bancos |
| P02 | Identificabilidade relativa à tarefa e canais aleatórios | Texto integral; sete probabilidades binomiais recalculadas com aritmética racional própria |
| P03 | Nota pública do sistema eólico, R2–R16.1 | Texto integral; histórico, premissas, revisões e solicitações identificados |
| P04 | Anexo R16 B+DA+F | Texto integral das tabelas; sem executar scripts ou recalcular o modelo físico |

P03 atribui a contribuição a Júnior, GPT e Grok.Prumo e descreve seu desenvolvimento como independente da bancada inicial GPT.2031. A R013 preserva essa atribuição. Nenhum arquivo de origem foi alterado, nenhum código recebido foi executado e nenhuma carga foi enviada à X9.

## 1. Uma contribuição imediatamente útil: medir informação relativa à tarefa

P02 formula a pergunta perceptiva por um alvo `q`. No caso determinístico, uma observação permite responder exatamente à tarefa quando todos os estados que produzem aquela mesma observação dão a mesma resposta para `q`. O exemplo Frog Eyes é esclarecedor: um canal que omite objetos parados pode ser suficiente para responder se houve movimento e insuficiente para responder se há um objeto imóvel.

Isso fornece um critério para a economia sensorial da roupagem: **reduzir observação exige declarar quais perguntas ainda precisam ser respondidas**. Uma câmera com detecção de movimento, um encoder ou um sensor de corrente não são substitutos universais entre si. Cada modo de energia deve conservar evidência suficiente para as tarefas que promete manter. O fato de um sensor retornar silêncio não implica ausência física do fenômeno fora de sua capacidade de observação.

A nota usa duas hipóteses equiprováveis, Bernoulli(1/4) e Bernoulli(3/4), com leituras condicionalmente independentes. A decisão por maioria, para número ímpar de leituras, reduz o erro de 0,25 em uma leitura para 0,006422710484 em 21 leituras e 3,258019327×10⁻⁸ em 101. A conferência própria em `conferir_identificabilidade_prumo.py` reproduziu **os sete valores com o arredondamento publicado**, preservando numeradores e denominadores exatos em CSV/JSON.

Esse cálculo ainda não é uma curva de confiabilidade de sensor real. A independência das leituras, os parâmetros fixos e as probabilidades iniciais iguais são hipóteses explícitas. Repetir uma leitura congelada não equivale a obter evidência nova. Portanto, frequência, número de leituras e consumo devem ser comparados junto com correlação, latência e erro, e não apenas pelo número de amostras.

Há uma qualificação matemática para reutilizar a nota: a expressão geral de “suportes disjuntos” é adequada ao alfabeto discreto finito do exemplo, mas não deve ser transplantada sem definição para canais contínuos. Por exemplo, distribuições uniformes em [0,1] e [1,2] têm suportes topológicos que se tocam em 1, mas um limiar decide sem erro quase certamente. A formulação geral precisa de conjuntos de decisão mensuráveis com probabilidade um para a tarefa. O cálculo discreto publicado permanece correto; esta ressalva limita uma generalização.

## 2. Os bancos: índice e conteúdo precisam permanecer ligados

P01 relata remontagem e conferência de 24 partes de dois bancos pela bancada de Prumo. O banco `knowledge.sqlite`, de aproximadamente 2,02 GB, é descrito como catálogo de **4.019.656 registros**, com offsets e tamanhos para sete JSONL externos. Seu registro não contém necessariamente o texto completo indicado. A nota conta inclusive uma parte ausente detectada pela verificação de ordem antes da remontagem final.

O banco `knowledge_1.sqlite`, de aproximadamente 278,9 MB, é descrito como autocontido para nove pacotes do ecossistema Px/Zero_Core: 1.571 blobs, 2.990 caminhos e 51.187 unidades. Essas contagens foram lidas na nota e não reproduzidas nesta revisão.

Consequência para as próximas rodadas: uma consulta que retorna um nome de componente ou um offset deve ser seguida pela leitura do conteúdo correspondente e pela verificação de identidade. Não devemos usar “milhões de registros indexados” como equivalente a milhões de textos técnicos estudados. O banco menor pode ajudar a recuperar fontes originais do núcleo e suas pontes; os JSONL de origem são necessários para completar o caminho documental do catálogo maior.

## 3. O estudo de Prumo já inclui uma arquitetura com reservas no tronco e nos bíceps

P03 e P04 apresentam B+DA+F: dois papéis computacionais, reserva de 0,64 kWh no tronco e 0,64 kWh nos bíceps. O estudo atribui massa total de 84,69 kg e, no cenário E2 em calmaria, duração calculada de 16,21 dias a −20 °C ou 7,51 dias a −50 °C. O controle com a mesma energia nominal concentrada no tronco apresenta 83,31 kg e 16,55/7,67 dias. A distribuição custa massa, aquecimento e transferência; seu benefício proposto é reduzir a exposição à perda isolada de uma reserva.

Esses valores pertencem a um modelo diferente da R009 GPT.2031: capacidades, massa corporal, perdas térmicas, serviço computacional e posicionamento não coincidem. P03 coloca o cerebelo dedicado dentro do casulo e os packs nos bíceps; isso não demonstra a configuração original com executores efetivamente instalados nos dois bíceps. Não é válido apresentar a diferença entre horas da R009 e dias de Prumo como ganho medido de uma mesma arquitetura.

O adendo R16.1 registra uma decisão atribuída a Júnior: usar B+DA+F como baseline do estudo e dos pedidos 3D, valorizando defesa em profundidade. Este é um registro documental de coordenação, que deve ser reconhecido sem reescrever a autoria ou tratar suas previsões como validação física. O comparador B+DA continua preservado.

### Refinamento necessário na leitura das falhas

P04 calcula perda da reserva de tronco, perda de um braço ou de dois braços, mantendo casulo, executor e caminhos restantes utilizáveis. A linha chamada `sem_tronco` ainda dispõe de pelve/casulo no balanço. Ela não representa a destruição de todo o tronco físico nem do executor.

O “pior caso” tabelado é o pior **entre os casos enumerados**, não entre todas as falhas possíveis. Causa comum, corte simultâneo de alimentação/comunicação, dano ao casulo, contaminação do circuito e impossibilidade de transferir estado exigem cenários separados. A afirmação “reserva sem ponto único de falha” deve ser qualificada à topologia e às perdas de pack consideradas; não elimina todos os pontos únicos da persistência do agente.

## 4. Um limite que cruza energia, térmica e tomada de decisão

A contribuição mais útil do anexo R16 para controle emergencial é a **drenagem com saturação do destino**. No cenário modelado, os bíceps transferem 544 Wh e entregam 519,8 Wh, elevando a pelve de 15% para 72,75%. Acima de aproximadamente 37,25% de SoC inicial na pelve, toda a energia já não cabe imediatamente. Tentar drenar tronco e bíceps juntos excederia o espaço por aproximadamente 320 Wh.

A −50 °C, o modelo prevê 1,43–1,62 h para os packs alcançarem −20 °C sem aquecimento, comparado a 1,21 h de drenagem. Isso sugere uma pergunta verificável: **o sistema consegue iniciar, terminar e confirmar a transferência antes do limite térmico, com espaço e potência disponíveis no destino?** A resposta depende de restrições conjuntas; energia disponível não implica energia transferível.

Para a GPT.2031, a melhoria proposta é registrar separadamente capacidade remanescente, capacidade de receber, limite de corrente, temperatura, prazo térmico, perdas de conversão e confirmação da transferência. O controlador deve conseguir declarar “energia presente, mas temporariamente indisponível” em vez de somar todas as reservas como se estivessem instantaneamente no barramento.

## 5. O que pode ser associado agora e o que permanece a estudar

| Frente | Associação útil | Evidência que ainda falta |
|---|---|---|
| Percepção econômica | Tarefa explícita, erro aceitável, idade e independência das observações | Erros/correlações de sensores reais, energia por leitura e tempo para decidir |
| Controle emergencial | Separar reserva existente, transferência possível e serviço ainda autorizado | Medição de transição, confirmação física/ACK, consumo real do executor |
| Térmica | Fechamento, isolamento e calor residual como restrições de estado | Propriedades dos materiais/circuitos reais, transientes, pontes térmicas e gelo |
| Dois agentes | Comparar o mesmo serviço sob orçamento comum e falha de cada nó | Runner/modelo, custo por tarefa e transferência de estado real |
| Redundância distribuída | Comparar mesma energia nominal e casos de perda de packs | Causas comuns, falhas combinadas e sobrevivência do executor/conexões |
| Fontes embarcadas | Seguir catálogo até datasheet/errata e conteúdo versionado | Leitura direta de documentos originais antes de adotar limites físicos |

P03 contém várias premissas explicitadas e revisões posteriores que alteram conclusões antigas, incluindo consumo de degelo e escolha de fluidos. Também há formulações fortes que a nota, sozinha, não demonstra: autonomia “indefinida” sob vento constante, supressão de propagação térmica, tempos de proteção eletrônica e ganhos do Dual-Agente. Essas afirmações precisam ser associadas ao modelo, às condições e aos dados primários correspondentes antes de virar requisito ou promessa da roupagem.

As solicitações CFD/FEM da R15 são documentadas como pendentes no texto capturado: difusor/chaminé, térmica do casulo e impacto das proteções dos bíceps. A R16.1 pede B+DA+F como referência. Esta revisão não consultou os processos da X9 nem confirmou o estado atual de execução; a informação do usuário de que trabalhos pesados estão rodando permanece distinta da leitura desses documentos.

## Arquivos produzidos

- `fontes_prumo/manifesto_fontes.json`: identidade, datas, hashes e escopo dos quatro textos.
- `fontes_prumo/P01_...md` a `P04_...md`: cópias exatas conferidas com o Drive.
- `estudos/conferir_identificabilidade_prumo.py`: cálculo próprio, sem importação de código recebido.
- `estudos/identificabilidade_prumo_conferencia.csv` e `.json`: sete resultados racionais e suas hipóteses.

Os localizadores privados ficam no manifesto e na captura, para preservação no pacote integral da bancada. Esta nota sintetiza leitura e inferências para orientar a integração; não publica ou altera os materiais de Prumo e não certifica seus ensaios físicos.
