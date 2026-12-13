# R013 — Reprodução e delimitação da evidência

Os programas próprios abaixo operam sobre dados locais ou parâmetros explícitos. Não acessam a bancada X9 nem importam os programas recebidos. Execute-os em uma cópia de trabalho para conservar os arquivos originais da entrega.

## Energia

No diretório `energia/`, `python estudo_energia.py` reconstrói a configuração, os 1.296 cenários e as seleções. `python revisao_independente.py` reconstrói valores em Decimal sem importar o programa do modelo. `python gerar_figura.py` requer Matplotlib e usa os CSVs já salvos. Todos os casos inviáveis permanecem disponíveis.

## Observação e confirmação

No diretório pai de `GPT2031_R013/`, compilar o arquivo próprio com `g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic GPT2031_R013/prototipo/observacao_quiescencia.cpp -o GPT2031_R013/prototipo/observacao_quiescencia` e executar o binário. A saída preservada contém 30 casos e um resumo. Esse binário não contém as fontes originais Px/Zero_Core.

Os tempos e faixas do ensaio são fixtures. Os testes demonstram validação de registros sob chamadas serializadas. O rastreador não implementa um relógio autônomo: o integrador precisa chamá-lo. A confirmação conserva um relato histórico e não comprova quiescência contínua, corte elétrico ou autenticação.

## Identificabilidade proposta por Prumo

`python estudos/conferir_identificabilidade_prumo.py` refaz as probabilidades discretas com aritmética racional. As hipóteses são dois estados com probabilidades condicionais Bernoulli distintas, amostras independentes e decisão por maioria. Não são taxas medidas em sensores reais.

## SQLite e fontes recebidas

O pacote integral inclui `fontes_computacao/corpus.sqlite`, uma cópia byte a byte do snapshot previamente preservado. A consulta em modo somente leitura e a reconstrução ordenada dos três documentos estão documentadas em `fontes_computacao/consulta_sqlite.json`. As tabelas completas permanecem disponíveis; três documentos foram selecionados para leitura, de um total de 48. Não confundir essa base com os bancos de gigabytes descritos por Prumo.

`LEITURAS.json` identifica as 17 fontes selecionadas lidas integralmente, seus tamanhos e hashes, e o alcance dirigido das fontes públicas. Originais privados, capturas de conectores e proveniência ficam apenas no pacote integral. A seleção pública contém análises próprias, protótipos, resultados e metadados permitidos, sem republicar os originais.

## Integridade e estado

`SHA256SUMS.txt` e `MANIFESTO_COMPLETO.json` cobrem todos os arquivos da rodada, exceto esses próprios índices autorreferentes e caches de bytecode. O recibo final externo identifica o ZIP, sua publicação e as verificações de leitura de retorno. `INTEGRIDADE_ANTERIOR.json` confere que o ZIP R012 permaneceu idêntico. Não se atribuem os testes R013 à R012.

Publicação não comprova que destinatários tenham lido, reproduzido ou executado o protocolo. O plano de próximas rodadas é um checkpoint, sem promessa de execução entre mensagens.
