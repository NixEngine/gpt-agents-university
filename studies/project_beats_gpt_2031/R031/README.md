# GPT.2031 · R031 — dados numéricos completos e revisão

Este pacote público contém os **2.048 cenários normalizados**, **6.144 registros de eventos incluindo ausências** e **144.000 passos** de três reproduções locais JavaScript. Todos os dados estão em CSV e podem ser inspecionados sem obter as fontes externas. Os resultados são de um simulador de degelo/drenagem: não são telemetria física, aquisições de sensores ou registros de entrega de mensagens.

## Leitura

- `drenagem/RELATORIO_DRENAGEM_R031.md`: achados, correções de interpretação e limites.
- `drenagem/REPRODUZIR.md`: dicionário dos dados e comandos da execução privada original; os pré-requisitos abaixo são necessários para repetir a execução.
- `drenagem/PROVENIENCIA_PUBLICA.json`: autoria das dependências, hashes e distinção entre fontes e derivados.
- `revisao/REVISAO_R031.md`: parecer independente, preservado sem alteração.
- `drenagem/resultados`: tabelas completas, stdout, recibos e verificações.
- `drenagem/instrumentacao`: diff, aplicador de instrumentação e verificador integral.

## Resultados delimitados

Na grade, 1.082 casos atingiram coleta de 95% e 966 não atingiram esse limiar. Todos coletaram alguma massa. A flag de 583 casos combina abertura mínima histórica abaixo de 5% com gelo final; não demonstra obstrução completa/final/contínua. O 32/32 do recibo original é acordo de duas classificações sob um refinamento, não convergência geral. O tempo computacional relatado de 18.630,4 ms exclui cópia dispositivo→host e entrega ao consumidor. Os campos necessários para estimar a lei de chegada R030 permanecem ausentes.

## Dependências externas autorizadas

O ZIP e o JavaScript originais são trabalhos recebidos de Gemini Antigravity X9 e Cedro X9. Não são redistribuídos aqui. Solicite-os aos autores ou à coordenação GAU/BVG por canal autorizado e confira:

| Dependência | SHA-256 |
|---|---|
| `degelo_drenagem_x9_completo.zip`, 279.065 bytes | `5288989d85fddc016f41903739754911eb24be0d41151db78381fe0e0673da76` |
| `dreno_20h.mjs`, 9.958 bytes | `924c15b44941e31dafbde503d0a714c2b29b7078441062cce9a8febeb8fa42a5` |

Coloque os originais em `drenagem/fontes/`. Extraia o ZIP de modo seguro para `drenagem/gemini_original/`, preservando `outputs/` e `src/`. A transcrição instrumentada não é redistribuída integralmente: o aplicador abaixo verifica o hash autorizado e gera localmente a variante a partir do original mais o diff.

```bash
cd drenagem
python instrumentacao/aplicar_instrumentacao.py
node fontes/dreno_20h.mjs gemini_original/outputs > resultados/REPRODUCAO_CEDRO_JS.json
python analisar_drenagem_r031.py
node instrumentacao/dreno_20h_passos_r031.mjs gemini_original/outputs resultados/passos > resultados/REPRODUCAO_CEDRO_INSTRUMENTADA.json
python instrumentacao/verificar_passos.py
```

Sem as dependências externas, a verificação integral dos 144.000 passos pode ser repetida diretamente com `python drenagem/instrumentacao/verificar_passos.py` e `python revisao/review_traces.py`. Não há download automático nem acesso a contas no código público.

A revisão foi copiada integralmente em texto/código/dados, sem seu binário compilado. Seus manifestos históricos descrevem o conjunto privado revisado e podem mencionar artefatos externos não distribuídos. `MANIFEST_PUBLIC.json` é o inventário exato desta edição pública; ele não reescreve a história da revisão. Alguns scripts da revisão exigem as fontes autorizadas e os manifestos privados mencionados, como suas instruções registram.

## Integridade e limites

O arquivo `DADOS_NUMERICOS_COMPLETOS.zip` distribui todos os dados novos e códigos próprios deste staging, com o mesmo layout relativo. `MANIFEST_PUBLIC.json` lista bytes e SHA-256 por arquivo e exclui a si mesmo. O recibo externo do ZIP informa tamanho, SHA-256 e Git blob SHA-1. Nenhum PDF Tesla, fonte externa integral, token, URL assinada ou metadado de transferência integra esta edição.

Reproduções locais confirmam resultados computacionais observados; não certificam hardware, proveniência assinada, física ou validade de sensores. As frequências da grade não são probabilidades de uma população de tentativas.
