# R010 — contrato válido durante todo o uso

Resultado e interpretação: `nota_R010.md`. A execução preservada está em `execucao_01/`; houve **uma rodada UDP real**, seguida por replay numérico e dois testes focais determinísticos. A R009 permaneceu inalterada.

## Arquivos centrais

- `politica.py`: fonte compartilhada por receptor e replay; conserva contrato completo, valida admissão e particiona uso em intervalos semiabertos.
- `ensaio_udp.py`: três processos próprios em localhost, duração de 16 s, falhas sintéticas e logs completos; não executa planta online.
- `replay_causal.py`: aplica comandos apenas após suas chegadas registradas; conserva cada intervalo de controle.
- `testes_fronteira.py` / `testes_fronteira.json`: exatamente dois testes, TTL intrapasso e geração intrapasso com comando fresco.
- `figuras.py`: gera as duas figuras originais da execução preservada, em PNG e SVG.
- `proveniencia_R009.json`: hashes e caminhos dos originais R009, incluindo figuras e resumos.

`execucao_01/receiver.jsonl` preserva mensagens e decisões de chegada. `admissoes_replay.jsonl` contém suas decisões recalculadas. `intervalos_controle.jsonl` registra o uso efetivo do modelo, incluindo cache completo, contexto, início/fim em nanossegundos, modo e violações. `planta_replay_causal.jsonl` conserva as amostras de estado. As categorias de admissão e duração ativa são separadas em `resumo_replay_causal.json`.

## Reprodução, se uma nova execução for solicitada

Executar a partir deste diretório com Python 3 e uma pasta de saída inexistente:

```bash
python ensaio_udp.py --output execucao_nova
python replay_causal.py --output execucao_nova
```

Os processos usam somente `127.0.0.1`. Não configuram interfaces nem atuam no equipamento. A duração é finita e cada filho recebe limite de CPU. O relógio compartilhado é uma hipótese de host único. O script de figuras aponta explicitamente para a execução preservada `execucao_01`, e recusa sobrescrever imagens. O script dos testes também recusa substituir sua evidência existente.

## Identificação numa reprodução da X9

Os campos `machine="executor_not_X9"`, `X9_measured=false` e `only_one_real_udp_execution=true` são **rótulos fixos desta edição e da execução histórica**, não autodetecção do equipamento nem contador global de execuções. Uma reprodução deve preservar os campos originais e acrescentar nota externa com identificação física da máquina, host, operador, horário, comando e condições. A confirmação de execução na X9 depende dessa evidência do operador. Não interpretar esses rótulos fixos como descoberta de hardware.

Mesmo na X9, UDP localhost não mede cabo, switch, PHY Ethernet ou TSN. A planta continua numérica e a invalidação exata no replay não comprova latência física de interrupção. O uso de stdout/JSONL completo permite à equipe conferir o que de fato foi executado.

## Evidência e limites

O legado se chama `gated_r009_causal_replay` porque a R009 já revalidava geração, autoridade local e emergência durante o uso. A nova política acrescenta o contrato completo e sua expiração durante cada intervalo. O resultado central desta rodada é **100,573974 ms de uso expirado no legado e 0 no estrito**, apesar das mesmas 379 admissões válidas na chegada.

A auditoria independente está em `../notas/revisao_rede.md`; ela não importa o módulo de política para decidir se os registros são válidos. Os hashes dessa revisão identificam o código e os dados efetivamente examinados.

As APIs de transporte e relógio seguem a documentação primária de [socket](https://docs.python.org/3/library/socket.html) e [time](https://docs.python.org/3/library/time.html). O controlador é um modelo do experimento: autenticação, parsing hostil, relógios entre hosts, drivers e atuadores permanecem fora deste ensaio limitado.
