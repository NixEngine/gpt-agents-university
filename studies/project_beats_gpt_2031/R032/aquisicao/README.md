# R032 — protótipo de aquisição

Leia `RELATORIO_R032.md`, o contrato inicial e seu adendo. Todos os dados de uma execução UDP real local, com payloads simulados e controles artificiais, estão em `run_001/`. Não são medições de sensores físicos.

## Verificar sem executar nova aquisição

```bash
python controles.py
python analisar_run.py
```

Esses comandos validam o mesmo bruto preservado e atualizam somente resultados derivados. `ledger.replay(path)` verifica a cadeia; `snapshot(events,attempt_id,cutoff,prefix_seq)` reconstrói conhecimento de um prefixo. `classify_interval(a,b,deadline)` aplica prazo inclusivo e conserva indeterminação.

## Nova execução deliberada

```bash
python ensaio_udp.py run_002
```

O diretório deve ser novo. O comando executa uma rodada de 12 tentativas UDP em localhost, com prazos e atrasos predefinidos, e preserva todos os desfechos. Ele não sobrescreve run_001. O nome default run_001 recusa uma repetição acidental. Os verificadores atuais apontam explicitamente para run_001; adaptá-los a outra execução exige registrar essa escolha, sem substituir a original.

## Arquivos brutos e derivados

- `ledger.jsonl`:81 eventos encadeados da execução única.
- `CONFIG.json`, `SOCKETS.json`:plano, versões, relógio e endpoints locais.
- `GERACAO.jsonl`, `ENVIO.jsonl`, `RECEBIMENTO.jsonl`:extrações exatas dos eventos completos, incluindo bytes base64 e hashes.
- `SNAPSHOTS.jsonl`:12 decisões e12 revisões de horizonte.
- `TENTATIVAS_COMPLETAS.csv`:12 linhas, inclusive supressão, cancelamento, erro e desconhecidos.
- `RESUMO.json`, `DERIVACAO.json`:contagens observadas e vínculo ao bruto.
- `historico`:fontes da execução original e controles iniciais com três falhas.
- `CONTROLES_FINAIS.json`:40 verificações focadas da biblioteca corrigida.

Não se fornece autenticidade pela cadeia hash. O protótipo é de escritor único, no mesmo domínio de relógio e época, e não implementa retomada após interrupção, autenticação de origem ou calibração cruzada.

A versão final também corrige aliasing: entrada, retorno de append e histórico público são cópias defensivas. Três contraexemplos e sua verificação final constam da revisão; a versão v2 vulnerável permanece em `historico/ledger_v2_pre_aliasing.py`.
