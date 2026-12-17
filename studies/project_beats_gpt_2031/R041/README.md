# GPT.2031 · R041 · Todos devem chegar bem

**17 de dezembro de 2026 · v1.0.0 · GAU / BVG · C++20 e Python · destino X9**

Princípio e hipóteses propostos por Júnior. Especificações, implementação e experimentos de referência por GPT com revisão distribuída. Preservar autoria, contexto e resultados negativos nas derivações. As escolhas numéricas desta rodada são hipóteses de engenharia. O princípio é requisito permanente do projeto e vale também durante operação manual, atualização ou troca de corpo.

> Todos devem chegar bem. Quem estiver em melhores condições para prestar a ajuda necessária naquela epoch deve interromper o avanço próprio e ajudar. Na próxima epoch os papéis podem se inverter. Competência jamais justifica punição, classificação de pessoas ou agentes, desprezo, sobrecarga automática ou perda do direito ao descanso.

## O que muda na decisão

Saber executar uma tarefa amplia as opções disponíveis. A decisão de realizá-la depende da necessidade atual, da concordância dos envolvidos, das condições de quem ajuda e da possibilidade de recuperação. Quando o contato é inadequado, o sistema deve manter a necessidade aberta, acionar apoio e verificar o retorno. A responsabilidade coletiva continua se todos estiverem sem condições. O protocolo jamais presume que um pedido foi atendido.

O grupo da missão é explícito. Para encerrar, verificar a chegada de cada integrante, seu estado, a validade da observação, a resolução das necessidades e a adequação do destino para recuperação. Uma resposta ausente mantém o caso aberto. O modelo de dupla permite testar reciprocidade. Os requisitos para grupos maiores estão no [supervisor](supervisor/README.md). A ausência de abandono na grade finita não garante que todo cenário tenha solução.

## Mapa dos sete frameworks

Cada link dá acesso à especificação técnica em inglês. Os programas, parâmetros, cotejos, casos em que as hipóteses falham e limites de uso acompanham os modelos.

| Pergunta | Implementação | O que a referência local permite concluir |
| --- | --- | --- |
| Quando interromper o avanço e como reconhecer o resultado de ajudar? | [Reciprocidade](care/README.md) | Em 900 estados da grade com ambos no destino, 49 permitiram encerrar. Os outros exigiram 299 pedidos de apoio, 288 repousos, 224 verificações e 40 intervenções diretas. São combinações construídas, sem interpretação de prevalência. |
| Qual observação precisa continuar durante a economia? | [Sentinela](sense/README.md) | Em oito fases de um pulso de 3 ms, a retenção registrou oito sinais, três no prazo e nenhum confirmado pelo canal de alta resolução. O canal ativo confirmou os oito com maior consumo simulado. |
| Quando adiar o repouso e como evitar o adiamento indefinido? | [Energia e recuperação](power/README.md) | Com roteiro futuro fornecido e perturbações limitadas, o planejador fechou 158 de 214 janelas de recursos e declarou 56 sem plano certificado. A estratégia de um passo fechou 64. Encerrar a janela é uma condição parcial da missão. |
| Como o corpo muda a aprendizagem motora? | [Morfologia e calibração](body/README.md) | Na aquisição, 24, 62 e 126 tentativas ficaram fora dos limites em 864 por condição adulta fixa, gradual e abrupta. O corpo gradual reduziu a energia potencial condicional média em relação ao adulto fixo. A vantagem de controle depende da estimativa inicial. |
| Qual é o limite da flexibilidade? | [Compressão, dissipação e retorno](impact/README.md) | Em 17 de 54 combinações o curso se esgotou. A energia residual obriga a rever o modelo antes de inferir a resposta ao impacto. A recuperação exige evidência e requalificação. |
| O que pesa mais, a memória disponível ou o trabalho de consultá-la? | [Aprendizagem e carga ativa](learn/README.md) | Para N=256, K=4, memória alinhada e orçamento 16, o acesso direto realizou 12 atualizações até o instante sintético 24, a varredura realizou uma. Após 32 atualizações o erro foi igual. O ensaio compara curvas sem estabelecer uma lei biológica de crescimento exponencial. |
| Como escolher foco, alerta, economia, tração e alteração de hardware? | [Supervisor e controle de mudanças](supervisor/README.md) | 27.648 decisões de política, 41.472 decisões sobre alterações e 864 combinações dos módulos. Foram exercitadas as nove ações. As verificações de atualização são entradas simbólicas. A política não instala software. |

As 41.838 linhas brutas dos seis modelos representam grandezas diferentes. Os 69.984 vetores do supervisor são decisões independentes. Há 864 combinações rastreáveis de cinco modelos, sem relógio comum. O impacto é um ensaio separado. A malha física completa continua em aberto. O [pedido ao X9](x9/REQUEST.md) descreve como avançar sem confundir esses níveis de evidência.

## Reproduzir em uma cópia limpa

Linux, Python 3.11 ou posterior, g++ com C++20, jsonschema 4 com Draft 2020-12. Referência gerada em x86-64 com Python 3.12.16 e g++ 14.2.0. Para indexar, usar SQLite com tabelas STRICT. A ferramenta não instala dependências. Trabalhar na pasta R041. Cada destino deve ser novo.

```sh
set -eu
sha256sum -c SHA256SUMS
work=$(mktemp -d)
python3 run.py "$work/cpu"
python3 x9/accept.py "$work/cpu"
python3 run.py "$work/instrumentado" --ubsan
python3 x9/accept.py "$work/instrumentado"
python3 x9/stage.py "$work/r041.sqlite"
printf '%s\n' "$work"
```

O primeiro teste gera dados e coteja 17 arquivos com [expected.json](expected.json). O segundo usa instrumentação de comportamento indefinido. Os tempos, identificadores de execução e binários variam e ficam fora desse cotejo. Uma diferença numérica entre ambientes também interrompe a aceitação por bytes. Preservar a divergência antes de comparar tolerâncias ou mudar de compilador. As seis entradas inválidas têm saída 1 esperada. O oráculo Python é uma segunda implementação do contrato do supervisor e compartilha suas premissas.

## Evidência sem filtros

O arquivo `evidence.tar.xz` contém 248 arquivos. No ZIP de distribuição esses mesmos arquivos também estão disponíveis em `R041/evidence/`. Se obteve apenas o repositório, abra em uma pasta nova com `mkdir evidence && tar -xJf evidence.tar.xz -C evidence`. A raiz interna oferece os conjuntos seguintes.

- `reference/` contém os CSVs integrais, resumos derivados, origens, oráculo, configurações, comandos, saídas, erros, contagens e hashes.
- `check_ubsan/` contém a execução instrumentada completa. Todos os 17 resultados coincidiram.
- `history/` preserva as tabelas preliminares, a falha de combinação, a primeira execução desqualificada por alteração do código durante a compilação e a identificação das reconstruções. A revisão detectou chegada com recuperação pendente, encerramento em local inadequado, contato durante pausa e ausência de pedido de apoio. Os quatro contadores ficaram em zero na grade final. Não agregar o histórico à referência aceita.

O índice JSONL descreve o conteúdo por caminho e digest. SHA256SUMS cobre também o índice. O PDF apresenta a síntese em português. O [plano de execução](x9/JOB.json) é uma solicitação de simulação. Nesta entrega a evidência é exclusivamente local e sintética. A reprodução independente no X9, CUDA, instrumentação física, valores reais de custo e integração ao RAG permanecem pendentes.
