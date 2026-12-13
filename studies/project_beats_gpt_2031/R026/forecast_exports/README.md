# R026 — exportação de previsões com contexto

Esta pasta exporta **256 previsões já existentes** de `../temporal_forecasts/results/forecasts_all.jsonl`. Não cria novas previsões, não reexecuta o modelo e não acrescenta 256 experimentos à contagem da rodada. O produtor congelado e seus resultados permaneceram inalterados.

Cada envelope de `forecast_envelopes_all.jsonl` conserva:

- O registro original completo como objeto JSON.
- A linha JSONL original em UTF-8, incluindo sua terminação, para reconstrução exata dos bytes.
- ID original, número da linha, hash da linha e hash do arquivo completo de origem.
- Hash do snapshot, reconferido pelo conteúdo.
- Identificação e versão da definição estrutural `Y = R AND (P AND Q) AND E`, incluindo alvo e disponibilidade dos registros.
- Hashes do código e dos requisitos congelados que sustentam essa definição.
- Definição e hash do prior uniforme de 16 mundos, **somente nas 128 previsões probabilísticas**.
- `prior=null` nas **128 previsões que declaram apenas possibilidades**.
- Hash próprio do envelope.

Os identificadores de modelo e prior, com versão 1, são identificações acrescentadas por esta camada de exportação ao modelo já congelado. Não afirmam que esses campos estivessem presentes nos registros originais, nem indicam uma nova versão preditiva. As definições são preservadas integralmente em cada envelope e também em arquivos separados.

## Convenção de hashes

Os hashes de definição e de envelope usam SHA-256 sobre JSON UTF-8 com chaves ordenadas, separadores compactos, `ensure_ascii=false` e valores não finitos proibidos. O hash do envelope exclui apenas o campo `envelope_sha256`. Os hashes de linhas e arquivos originais usam os bytes exatos, sem recanonicalização.

Essa diferença permite conferir tanto a identidade binária do registro original quanto a integridade do contexto acrescentado. A linha original pode ser reconstruída por `original_jsonl_utf8.encode('utf-8')`.

## Validação

A execução passou **10/10 verificações de exportação**: 256 IDs únicos, igualdade dos bytes e conteúdos originais, hashes de registros e snapshots, definição estrutural, prior dos registros probabilísticos, ausência de prior nos registros por possibilidades, hashes dos envelopes e conservação do arquivo fonte.

Essas verificações pertencem à exportação e permanecem separadas dos 17 grupos do produtor e da revisão independente do modelo. Hashes conferem identidade e integridade dos conteúdos; não demonstram que as hipóteses do modelo correspondam ao mundo físico.

## Tempo e procedência

O envelope conserva as épocas declaradas de emissão, aquisição e alvo presentes na previsão. **Ele não autentica o carimbo temporal**: não prova que o arquivo existia no instante declarado, não fornece assinatura de um instrumento e não é testemunho externo de disponibilidade. Continua necessário distinguir a consistência lógica do snapshot de uma comprovação independente de quando a informação foi adquirida.

Para reproduzir a exportação a partir da raiz do workspace:

```bash
python work/R026/forecast_exports/export_forecasts.py
```

O script recusa fontes cujo código ou requisitos não correspondam aos hashes congelados. Ele somente lê os produtores e seus resultados; toda escrita fica nesta pasta. `RESULTS.json` conserva as verificações e os hashes principais. `MANIFEST.json` cobre os arquivos desta entrega, excluindo a si próprio.
