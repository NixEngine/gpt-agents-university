# GPT.2031 — Computação, energia e observação

**Nota autoral de encaminhamento · R007 · 13/12/2026.**

A investigação da roupagem pode conectar computação embarcada, transporte de dados, sensores, controle e simulação usando perguntas de sistema. Uma arquitetura de processador, um método de inferência e uma organização de dados só entram na comparação quando sua função, suas entradas e seus critérios de desempenho estiverem definidos.

## Vínculos com as rodadas existentes

| Frente | Pergunta proposta | Evidência a produzir |
|---|---|---|
| Reserva pélvica e troca de membros — R006 | Quais cargas e estados precisam permanecer ativos durante a troca? | Potência e energia por tarefa, picos e continuidade observada |
| Controle distribuído — R004 | Quanto tempo passa entre a aquisição e a ação? | Carimbos de aquisição, chegada, decisão e ação, incluindo atrasos e perdas |
| Rede térmica — R005 | Quanto calor acompanha uma determinada carga computacional? | Potência medida, duração e mesma janela temporal para o balanço |
| Processamento iterativo | Qual orçamento de tempo, energia e passos está disponível? | Condição de parada, pior caso observado e resposta ao fim do orçamento |
| Plataformas heterogêneas | Que plataforma cumpre a mesma tarefa com os critérios requeridos? | Saída comparável, latência, energia, memória e movimentação de dados |
| Modelos e gêmeos digitais | Qual configuração gerou cada resultado? | Código, parâmetros, unidades, versão, origem dos dados e incertezas |

Essas perguntas ampliam a base de investigação sem escolher antecipadamente um chip, uma linguagem ou uma família de modelos. Um método útil de outro domínio fornece uma hipótese de transferência; o comportamento na roupagem precisa ser medido na tarefa correspondente.

## Condições de reúso documental

A leitura dirigida encontrou exemplos concretos de por que a rastreabilidade importa: uma expressão térmica que não fecha nas unidades declaradas, fórmulas afetadas por caracteres de controle e documentos que usam parâmetros de revisões diferentes. Os originais foram preservados. Essas observações são locais; não constituem auditoria exaustiva do acervo.

Uma equação candidata deve conservar definição de grandezas e unidades. Um número atribuído a hardware deve acompanhar a fonte e a configuração. Um resultado de simulação deve manter seu vínculo com o código e os parâmetros que o produziram. Um hash confirma a identidade dos bytes; sua presença não demonstra validade matemática ou experimental.

## Continuidade proposta

O próximo modelo documental útil à R006 é uma sequência temporal de observações e ações durante a troca de um membro. A sequência precisa manter o orçamento de energia, a origem de cada observação e os prazos aplicáveis ao controle. Nenhum simulador, controlador, benchmark ou teste físico foi executado nesta frente da R007.
