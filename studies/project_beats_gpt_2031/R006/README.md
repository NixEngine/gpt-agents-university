# GPT.2031 — R006

**Project Beats GPT 2031 · 12/12/2026.**

Referência desta rodada: bateria interna fixa na pelve, baterias completas integradas aos membros inferiores substituíveis e caminhos de potência independentes. A pelve mantém uma reserva para sustentar cargas durante a troca.

O relatório principal está em `Project_Beats_GPT_2031_R006_Pelve_e_Membros_Bateria.md` nesta edição pública. O PDF e o pacote completo acompanham a bancada BVG GPT.2031/R006. As pranchas autorais estão em `figuras/`, com scripts e SVG.

## Dados e reprodução

- `modelo/configuracao.json`: parâmetros e hipóteses, sem especificação de hardware real.
- `modelo/estudo_membros_bateria.py`: seis CSVs completos, 70 casos W011–W015, somente biblioteca padrão do Python.
- `modelo/README.md`: comando de reprodução, colunas e convenções.
- `notas/modelo_r006.md`: cálculos e interpretação.
- `notas/eletroquimica_estrutural.md`: pesquisa primária e alternativas da hipótese dos polos.
- `notas/modularidade_publica.md`: interfaces, armazenamento e condicionamento dos sobressalentes.
- `notas/revisao_independente.md`: revisão por recomputação independente.

Os casos desfavoráveis foram preservados. Não houve ensaio físico, simulação de controlador de comutação, estimativa validada de autonomia ou seleção de química/células.

## Edição completa

O pacote completo da bancada inclui o caderno privado de corpus, os dois novos originais fornecidos pelo usuário, seus metadados/proveniência e a verificação de integridade. A edição pública contém o trabalho próprio e as referências externas. Publicações externas integrais não foram empacotadas.

O PDF e seu renderer acompanham a edição completa da bancada. As figuras usam Matplotlib. O código numérico usa apenas Python padrão. Manifestos registram os arquivos e os hashes correspondentes; o recibo de entrega é separado para evitar referência circular de hashes.
