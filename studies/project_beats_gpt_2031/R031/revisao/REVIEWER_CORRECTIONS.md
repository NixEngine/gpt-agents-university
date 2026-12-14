# Correções do próprio revisor

A primeira execução de `review_normalization.py` apresentou duas falhas do verificador, preservadas em `AUDIT_NORMALIZATION_FIRST_ATTEMPT.json`.

1. `Counter(imap)` interpreta os valores de um dicionário como contagens; o critério pretendido era uma ocorrência por chave. A expressão foi corrigida para `Counter(imap.keys())`.
2. A coluna normalizada reúne campos de entrada e saída numericamente iguais, mas com grafias distintas (por exemplo, `5.0` e `5`). Exigir simultaneamente identidade textual com ambas as representações era impossível. A verificação atual exige igualdade decimal exata com ambos os originais e identidade textual com a saída selecionada pelo produtor. As 4.608 diferenças de grafia da entrada estão quantificadas no JSON final; os dois CSVs originais continuam preservados.

Não se alteraram arquivos do produtor para satisfazer essas verificações. O resultado final é 14/14 grupos aprovados; nenhuma dessas correções transforma o conjunto em evidência física ou de entrega de mensagens.
