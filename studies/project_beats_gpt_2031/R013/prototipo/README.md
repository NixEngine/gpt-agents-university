# R013 — Protótipo isolado de observação térmica e ACK

**Estado:** proposta própria, compilada e executada localmente; **30 verificações, zero falhas**. Não foi integrada ao Px, Zero_Core, modelo LLM ou hardware. Nenhum fonte recebido foi incluído, importado, compilado ou executado. O protótipo não emite comandos para processos, rede ou dispositivos.

O código implementa dois componentes pequenos e independentes. A observação térmica conserva Celsius em `double` com sinal e presença explícita, exige unidade, finitude, faixa de medição, idade e geração. Uma leitura válida não concede autorização para operar. A faixa −100 a +150 °C e a idade de 100 ns são fixtures de teste; não são uma especificação de funcionamento de chips, baterias ou sensores.

O rastreador de pausa acompanha trabalhador, geração e transição. A expiração é examinada **antes** de aceitar qualquer ACK. O contrato desta proposta exige recepção estritamente anterior ao prazo: na igualdade, o timeout já trava. Na mesma instância, os métodos explícitos não limpam o latch, reiniciam o controlador ou promovem autoridade. Essa propriedade não impede o chamador de substituir o objeto por cópia, atribuição ou reconstrução. A confirmação lógica do worker exige relato de admissão fechada, zero operações em voo e tempos consistentes; isso não autentica o emissor nem comprova isolamento físico.

O estado `confirmed` conserva o registro de um relato aceito; não comprova que a quiescência continua no presente. Enquanto o rastreador aguarda, a expiração só é observada por `poll()` ou `accept()`: consultar apenas `state()` não atualiza o prazo. A integração deve fornecer chamadas com cadência definida e evidência adicional quando precisar afirmar isolamento ou quiescência contínua.

O teste de ACK atrasado sem `poll()` na fronteira demonstra a propriedade desejada no **código novo**: a próxima chamada examina a expiração antes de considerar a mensagem. Não reproduz experimentalmente o possível caso encontrado em `survival_v04.hpp`; essa análise do original continua estática em `estudos/ack_trace_estatico.json`.

## Execução preservada

Compilador: `g++ (Debian 14.2.0-19) 14.2.0`. Comando:

```bash
g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic GPT2031_R013/prototipo/observacao_quiescencia.cpp -o GPT2031_R013/prototipo/observacao_quiescencia
GPT2031_R013/prototipo/observacao_quiescencia
```

Compilação e execução retornaram código 0. `build.stdout`, `build.stderr` e `run.stderr` estão preservados; não houve saída de diagnóstico. `resultados.jsonl` é o stdout completo, com os 30 resultados e o resumo. `execucao.json` contém comandos, versão do compilador, plataforma, códigos de saída e hashes. O tempo de processo registrado é apenas uma observação desta execução curta; não é benchmark de inferência nem energia.

`vetores.json` documenta as entradas e saídas esperadas embutidas no C++; todos os IDs e campos esperados foram conciliados com o stdout. Os tokens `NaN` e `±Infinity` são representados como strings nesse JSON para manter o arquivo válido. O executável não carrega esse JSON.

## Cobertura finita

São 15 casos de observação: −40 °C, zero presente, ausência, NaN, ±Inf, idade vencida e sua fronteira, observação futura, geração incorreta, unidade Kelvin sem conversão implícita, fora de faixa e ambas as fronteiras da faixa.

Os 15 casos de ACK cobrem confirmação no prazo, atraso sem polling na fronteira, igualdade do prazo, trabalhador/geração/transição incorretos, ausência, ACK posterior a latch, timestamp futuro ou anterior à solicitação, operação em voo, admissão ainda aberta, regressão de relógio, retenção de confirmação já concluída e operação que termina depois do ACK declarado.

A cobertura não é uma prova de sistema concorrente. O protótipo assume chamadas serializadas e uma origem de tempo e identidade fornecida pelo integrador. Antes de integração real, ainda precisam ser definidos identidade por vida do trabalhador, transporte, autenticação, produtor de evidência, cadência de polling, política para falha do próprio observador e ensaio de instrumentos. Não há escalonador, coletor físico, ligação ao BMS ou controle térmico neste código.
