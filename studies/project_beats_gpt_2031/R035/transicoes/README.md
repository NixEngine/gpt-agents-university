# R035 — perfil explícito de transições locais

Esta pasta é autossuficiente: inclui o diário completo R034 usado como positivo e a cadeia de três módulos vendorizados, com hashes/origem. Não precisa de CSV, rede, produtor, GPU ou modelo. Nenhum comando abaixo executa os efeitos descritos pelos registros.

## Resultado e leitura

Leia RELATORIO_R035.md, CONTRATO_R035.md e ADENDO_ESCOPO.md. RESULTADOS.json contém a comparação finita: quatro positivos e12 negativos. O validador R034 aceita11 negativos e deixa escapar AttributeError no12º; o perfil novo rejeita os12 e aceita os quatro positivos, preservando todos os bytes.

O contraexemplo mínimo está em fixtures/N01_minimal_premature_finalization.jsonl e seus dois julgamentos em julgamentos/N01_minimal_premature_finalization/. Ele tem somente config, started e uma finalização fabricada. Não é execução real ou alteração do histórico original.

## Inspecionar um arquivo sem efeitos

```bash
python validator.py inputs/R034_LEDGER_ORIGINAL.jsonl --output-dir inspecao_nova
```

O diretório deve não existir. São emitidos JULGAMENTO.json, PREFIXO_VERIFICADO.jsonl e TAIL_PRESERVADO.bin. O código de saída0 significa que a CLI gerou os artefatos, **inclusive se accepted=false**. A validade deve ser lida em `accepted` e `failure`; esta CLI não é um gate automático de aprovação por exitcode.

`inspect_bytes(raw: bytes)` é a entrada para bytes não confiáveis. `validate_event(event, history)` pressupõe que history seja um prefixo já aceito pelo mesmo perfil. A inspeção para no primeiro problema e conserva o restante; não tenta corrigir ou executar o conteúdo.

## Reproduzir a matriz finita

```bash
python fixtures.py
python julgar.py
```

Os comandos regeneram fixtures e julgamentos derivados a partir do original incluído. Para conservar a edição recebida antes de comparar hashes, execute numa cópia da pasta. Não há fuzz amplo. Prefixos, stdout/stderr e julgamentos antigos/novos são preservados por caso. NOVO.stdout.txt é a serialização do julgamento emitida pelo harness; o validador puro retorna um objeto, sem executar efeitos.

## Fronteiras

Finalização é local ao ID da tentativa. Horizon é corte de conhecimento e não fechamento. Dados podem chegar pelos pipes depois de process_exited e antes do fechamento. Este perfil não contém marcador EOF de stderr, não valida integralmente todos os payloads e não estabelece autenticação, completude global, atualidade física ou autorização para repetir efeitos.

Os legados R033 request_written, termination_requested, cancelled e producer_error são explicitamente unsupported_kind neste perfil R034-compatible. Não se declara que seus protocolos originais sejam inválidos. Uma retificação posterior explícita está fora da gramática atual; seu dado deve ser preservado, não apagado.

## Organização

- inputs/: 84 eventos originais R034, intactos.
- vendor/: R034 lifecycle, R033 adapter e R032 ledger intactos.
- ORIGENS.json e PRE_REGISTRO.json: identidade das dependências e compromisso anterior aos fixtures.
- fixtures/ e MATRIZ.json: todas as entradas transformadas e descrições.
- julgamentos/: resultado antigo, resultado novo, saídas do harness, prefixo e tail por entrada.
- historico/validator_v1_legacy.py: implementação inicial com a falha de admissão de legados, preservada.
- PROVENIENCIA.json e MANIFESTO_SHA256.json: vínculo final entre código, dados e resultados.
