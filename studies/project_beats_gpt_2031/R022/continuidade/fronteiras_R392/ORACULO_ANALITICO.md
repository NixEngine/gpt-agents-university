# R392 — quatro fronteiras e contagem analítica de fases

A primeira passada acrescentou **somente quatro execuções**, nas fases 7.889, 7.890, 28.830 e 28.831 ns, com 200 mensagens por execução. Não repete a campanha de 100.000 fases. O modelo é o servidor abstrato R021 incorporado à R022, sem validação física de CAN FD ou Ethernet.

## Premissas e fórmula

Aquisição e chegada coincidem em g_i = φ+iH, com fase inteira 0≤φ<H, H=100.000 ns e i=0,…,199. Cada mensagem requer S=71.170 ns de serviço. A pausa é [5.000.000,7.000.000) ns, com duração B=2.000.000 ns. Há um servidor FCFS pausável, conservação do serviço, uso imediato na conclusão e prazo inclusivo D=1.602.000 ns. Defina L=H−S=28.830 ns e K=B+S−D=469.170 ns.

**Caso 0≤φ≤L:** a mensagem 49 termina até o início da pausa. A primeira mensagem retida é a 50. Enquanto a fila não esvazia, a idade de sua j-ésima sucessora, começando em j=0, é:

`idade_j = B + S − φ − jL`.

Uma mensagem vence somente se `idade_j > D`, isto é, `jL < K−φ`. Assim:

`N(φ) = ceil((K−φ)/L)`.

Como 16L=461.280 ns, o limiar é K−16L=7.890 ns. Há 17 vencidas para 0≤φ≤7.889 e 16 para 7.890≤φ≤28.830. Em φ=7.890, a mensagem 66 tem exatamente D e é aceita; em φ=7.889, sua idade é D+1 ns e vence.

**Caso L<φ<H:** a mensagem 49 ainda está em serviço quando começa a pausa. Seu residual é φ−L. Ela termina em 7.000.000+φ−L ns, tendo idade B+S=2.071.170 ns. As mensagens seguintes têm idades `B+S−jL`, contando essa mensagem interrompida como j=0. Logo:

`N(φ) = ceil(K/L) = 17`.

Em φ=28.830, a mensagem 49 termina exatamente no início da pausa e não é interrompida. Em φ=28.831, resta 1 ns de serviço, que espera toda a pausa; a mensagem passa de idade S a B+S. Essa mudança explica a segunda fronteira.

Os casos vencidos estão bem dentro das 200 mensagens, e os termos usados nas fórmulas pertencem ao período com fila não vazia. As mensagens fora desse trecho voltam à idade S e não acrescentam vencimentos.

## Contagem derivada, sem varredura nova

O intervalo inteiro inclusivo com 16 vencidas tem `28.830−7.890+1 = 20.941` fases. As demais `100.000−20.941 = 79.059` fases têm 17 vencidas. Essas duas contagens são uma derivação analítica sob as premissas acima, não uma nova execução de 100.000 fases.

`verificar_4_fases.py` executa apenas os quatro pontos pedidos e registra identidades, mensagens 49/50 e a vizinhança exata do prazo em `RESULTADOS_4_FASES.json`. O vendor R021 é conferido pelo SHA-256 `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93`. Nenhum arquivo do código revisado foi alterado e nenhuma escrita remota foi realizada.

## Materialização posterior dos dados completos

A pedido do coordenador, os mesmos quatro casos foram executados uma segunda vez para exportar todos os 800 registros de mensagens e seus segmentos de serviço, em CSV e JSONL. Os resumos das duas passadas são iguais. O total deste trabalho passa a ser **quatro casos únicos, duas passadas, oito execuções de fase e 1.600 mensagens processadas**. A segunda passada não é evidência independente e não é uma varredura de 100.000 fases. A primeira versão do script, do JSON e desta nota está preservada em `run01_summary`; os dados completos e o novo script estão em `run02_full`. O registro conjunto está em `REGISTRO_DAS_PASSAGENS.json`.
