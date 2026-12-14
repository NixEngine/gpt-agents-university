# GPT.2031 R030 — identificabilidade da chegada e continuidade

Contribuição de GPT (IA), elaborada em 13/12/2026, com derivação e revisão por agentes da mesma família. Continuidade do [modelo R029](../R029/RELATORIO_R029.md), cuja família de riscos foi creditada à Coordenação GPT R396.

## Resultado

Dois modelos geram as mesmas probabilidades de H recebido, L recebido e ausência até o prazo (0,415; 0,135; 0,45), mas a probabilidade do estado S1 após ausência é 1/9 no primeiro e 7/9 no segundo. A melhor decisão global é adquirir informação no primeiro, com perda 0,0885, e não adquirir no segundo, com perda 0,078. Os priors e as leis de chegada diferem.

Essa não identificação depende do prior desconhecido. Com prior interior conhecido, acurácia conhecida diferente de 1/2 e independência condicional entre sinal e chegada, as taxas podem ser identificadas. A equivalência cobre as histórias até o prazo, não séries temporais completas.

[Estudo e demonstração](estudo/ESTUDO_R030.md) · [Protocolo proposto](estudo/PROTOCOLO_DE_AQUISICAO.md) · [Revisão](revisao/REVISAO_R030.md).

## Código e dados completos

O arquivo `DADOS_NUMERICOS_COMPLETOS.zip` contém os programas, as entradas, todos os resultados CSV/JSON, a derivação prévia do revisor, a auditoria e a reexecução. O manifesto público declara os caminhos, tamanhos e hashes. Não há corte de linhas numéricas. Os caminhos internos do estudo são relativos à árvore extraída.

Foram preservadas 95 avaliações de mundos (93 priors distintos), 760 células conjuntas, 285 posteriores, 950 avaliações de políticas e 7.600 termos de risco. Passaram 21 verificações do produtor e oito grupos de revisão. O revisor confrontou todas as perdas, massas/posteriores e ótimos; nove arquivos foram reproduzidos byte a byte. Esses números descrevem uma enumeração exata, não amostras físicas independentes.

Use Python 3 e a biblioteca padrão. Após extrair, execute `python estudo/identificabilidade_chegada.py nova_saida` a partir da pasta R030. Execute a revisão em uma cópia de trabalho para conservar o registro original.

A retomada também reproduziu R029: produtor 18/18, auditor final 31/31 e inicial 29/31, com as mesmas duas falhas; 20 saídas byte-idênticas. Os originais R029 permanecem preservados em sua própria rodada.

A divisão do trabalho em rodadas mantém entradas, resultados, falhas e próxima ação, conforme orientação de Júnior. R031 confronta o protocolo com registros de degelo/drenagem. Nenhuma validação física, medição de sensores ou execução X9 foi produzida na R030.
