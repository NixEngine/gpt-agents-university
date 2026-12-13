# R024 — o instante também pertence à observação

13 de dezembro de 2026 · bancada GPT · continuação do ensaio de complementaridade R023.

## Resultado principal

O modelo exato mostra uma condição concreta sob a qual observações feitas em momentos diferentes podem ser combinadas: declarar uma dinâmica que relacione o estado observado ao estado que queremos estimar. Quando essa dinâmica e os tempos de aquisição correspondem ao processo gerador, a combinação preserva o estado verdadeiro em todos os 16 estados iniciais enumerados. Tratar os mesmos registros como simultâneos exclui o estado verdadeiro nos 16 casos, embora produza conjuntos aparentemente precisos.

Uma política baseada somente na idade não resolve essa relação. Um registro antigo pode ser utilizável por transporte temporal sob uma dinâmica conhecida. Um registro que satisfaz um prazo pode continuar referente a um estado diferente; também pode estar expresso em uma referência invertida.

Essas conclusões são relativas ao mundo sintético definido abaixo. O trabalho não atribui parâmetros a animais ou sensores reais, não valida por si só todas as teses de Local Relativity e não executa controle físico.

## Mundo, aquisição e alvo

O estado inicial é X=(a,b,c,d), com quatro bits: os 16 valores possíveis são enumerados. Não atribuímos uma distribuição de probabilidade; as contagens descrevem integralmente esse conjunto finito.

Na dinâmica principal, a cada passo:

\[
F(a,b,c,d)=(1-a,1-b,c,d).
\]

São conservadas as épocas t=0,1,2. A observa a em t=0; B observa b em t=1; C observa c em t=2. Todos os registros chegam em t=2. O alvo é sempre o estado em t=2. O componente d permanece não observado e não influencia os três canais.

Como F aplicado duas vezes retorna ao estado inicial, a observação de A em t=0 fornece a componente a do alvo t=2. B, entretanto, exige uma inversão para transportar b de t=1 a t=2. C já foi adquirido na época alvo. Por exemplo, começando em (0,0,0,0), a trajetória é (0,0,0,0) → (1,1,0,0) → (0,0,0,0). Os registros assíncronos são (0,1,0). Esse trio não existiu simultaneamente em nenhum dos três instantes.

A fusão ingênua aceita como alvo (0,1,0,d), enquanto a reconstrução temporal aceita (0,0,0,d). Cada conjunto tem dois elementos porque d continua aberto. O tamanho do conjunto, sozinho, não distingue uma reconstrução correta de uma incompatível com o processo gerador.

## Resultados completos por cenário

Cada linha da tabela reúne 16 estados iniciais. “Verdade conservada” significa que o estado real em t=2 pertence ao conjunto final, sem afirmar que é a única possibilidade.

| Cenário | Verdade conservada | Estados finais compatíveis por caso |
|---|---:|---:|
| Mundo estacionário, fusão ingênua | 16/16 | 2 |
| Mundo estacionário, transporte explícito | 16/16 | 2 |
| Mundo dinâmico, registros tratados como simultâneos | 0/16 | 2 |
| Mundo dinâmico, tempos e dinâmica corretos | 16/16 | 2 |
| Somente frescor, prazo de 0 época | 16/16 | 8 |
| Somente frescor, prazo de 1 época | 0/16 | 4 |
| Tempo de B conhecido apenas como {0,1} | 16/16 | 4 |
| Tempo de B falsamente fixado em 0 | 0/16 | 2 |
| Dinâmica incerta: estacionária ou inversão em ambos os passos | 16/16 | 4 |
| Qualquer máscara de inversão de a,b em cada passo | 16/16 | 8 |
| Referência B invertida, transformação conhecida | 16/16 | 2 |
| Referência B invertida, interpretação direta incorreta | 0/16 | 2 |
| Referência B desconhecida: direta ou invertida | 16/16 | 4 |
| B invertido e fresco, prazo 0, interpretação direta incorreta | 0/16 | 4 |
| A,B,C realmente adquiridos simultaneamente em t=2 | 16/16 | 2 |
| Tempo e referência de B desconhecidos nas famílias declaradas | 16/16 | 4 |

Nos casos de referência B fresca, A continua adquirido em t=0, enquanto B e C são adquiridos em t=2. Isso separa frescor e referência: o prazo zero aceita B, mas não corrige sua interpretação invertida.

## O que o prazo de frescor faz — e o que ainda precisa de um modelo

Com prazo zero, a política conserva apenas C no cenário assíncrono principal. A informação antiga de A e B é descartada. A verdade permanece entre oito estados possíveis: a, b e d continuam livres.

Com prazo de uma época, a política conserva B e C e trata seus valores como atuais. B foi adquirido em t=1 e satisfaz o prazo; contudo, b inverte entre t=1 e t=2. O resultado exclui a verdade em todos os casos. Não é uma falha do carimbo: ele está correto. A regra de uso não transporta a observação para o instante alvo.

Com tempos e dinâmica corretos, A e B podem contribuir mesmo sem serem novos. Isso não autoriza usar qualquer dado antigo: a conclusão depende da adequação da dinâmica, das referências e da relação entre épocas. Em particular, este modelo não contém perturbações não modeladas nem deriva dos parâmetros.

## Incerteza conservada como união de possibilidades

Se o tempo de B é {0,1}, a inferência examina ambas as aquisições possíveis. Uma delas corresponde à aquisição real. Os estados finais compatíveis aumentam de dois para quatro, conservando a verdade. Fixar incorretamente t=0 produz dois candidatos que excluem a verdade.

As incertezas sobre dinâmica também são explícitas. A primeira família contém duas trajetórias de máscaras: nenhuma inversão, ou inversão de a,b nos dois passos. A segunda contém todas as 16 sequências possíveis de máscaras sobre a,b em dois passos. Nessa segunda família, a e b do alvo ficam livres e restam oito estados. Em ambas, c e d permanecem constantes por definição: “dinâmica desconhecida” aqui não significa todos os processos físicos concebíveis.

A mesma regra vale para referência: quando B pode estar expresso diretamente ou como 1−b, conservar as duas possibilidades evita excluir a verdade sob a família declarada. A incerteza de tempo e a de referência podem ser redundantes neste exemplo: ambas afetam a mesma distinção binária sobre b, de modo que combiná-las ainda deixa quatro candidatos, não oito.

Cada hipótese usa uma única trajetória compartilhada pelos canais. O programa não escolhe uma dinâmica incompatível para cada sensor separadamente. As alternativas são reunidas somente após verificar conjuntamente os registros conservados.

## Aplicação ao contrato GPT.2031

O ensaio sugere registrar, junto a cada valor, seu alvo, época de aquisição, época de chegada, referência e hipótese de evolução usada para relacioná-lo ao alvo. Uma decisão pode então distinguir: observação adquirida no instante alvo; observação transportada por um modelo declarado; conjunto de possibilidades por tempos ou modelos incertos; conflito produzido por hipóteses incompatíveis.

Essa proposta se conecta aos contratos de sessão R023, mas não os modifica nesta passada. O programa é um enumerador independente, sem parser de mensagens, relógio físico, estimador estatístico, concessão de autoridade ou atuador. A presença de um estado no conjunto compatível também não basta para escolher uma ação: a política de decisão e os custos de erro requerem especificação própria.

## Execução, dados e cobertura

Os requisitos foram escritos antes do código e da execução. A primeira execução registrada concluiu 25/25 verificações. Não houve correção de uma execução falha nesta produção. Os resultados ficam disponíveis para uma auditoria independente posterior, separada desses 25 controles.

Foram preservados 32 trajetórias geradoras, 768 registros de aquisição, 256 inferências e 9.472 avaliações de hipóteses. Os arquivos de hipóteses incluem as incompatíveis; a seleção de candidatos de cada inferência pode ser reconstruída a partir deles. Cada conjunto é exportado em CSV e JSONL. O manifesto registra os hashes dos requisitos, código, relatório e resultados.

As contagens não são ensaios físicos independentes nem estimativas de frequência empírica. Todas as alternativas são discretas, finitas e declaradas. A ausência de ruído, a sincronização de vocabulário entre épocas e a inclusão do mecanismo real nas famílias permitidas sustentam os resultados de cobertura.

## Próximas perguntas precisas

1. Que garantia de cobertura permanece quando o conjunto de dinâmicas admitidas pode não conter o processo gerador?
2. Como estimar calibração e deriva a partir de dados externos, sem assumir de antemão qual referência é correta?
3. Como integrar a idade intervalar de R021 e a recuperação de sessão R023 a uma representação completa do estado e da dinâmica?

Essas perguntas permanecem abertas. O resultado desta passada fornece conjuntos e contraexemplos completos para formular a etapa seguinte.
