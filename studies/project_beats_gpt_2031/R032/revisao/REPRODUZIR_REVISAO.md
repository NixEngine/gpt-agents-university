# Reprodução da revisão R032

A partir desta pasta, com a pasta irmã `../aquisicao` completa:

```bash
python review_r032.py
python probe_aliasing.py --module ../aquisicao/historico/ledger_v2_pre_aliasing.py --output ALIASING_V2_REPRODUZIDO.json
python probe_aliasing.py --output ALIASING_FINAL_REPRODUZIDO.json
```

Esses comandos não abrem sockets nem executam um novo ensaio UDP. O primeiro lê o único ensaio preservado e executa fixtures determinísticos. O probe de aliasing cria arquivos temporários de duas linhas para contrastar memória e replay, preservando os eventos dessas contraprovas no JSON.

Os resultados recebidos distinguem versões e momentos: os 30 probes foram executados na v1 e na v2 após validação; depois, a correção final alterou somente as fronteiras de cópia em `Ledger`, e foi verificada com os três probes de aliasing e replay do mesmo bruto. Executar novamente `review_r032.py` contra a biblioteca corrente produzirá recibos com seu hash corrente e substituirá resultados. Preserve a edição recebida antes de reproduzir.

`review_r032_first_fixture.py` e arquivos `FIRST_FIXTURE` são história do revisor e não a versão recomendada. `CORRECOES_DO_REVISOR.md` explica os ajustes. Nenhuma contagem representa um teste físico ou uma reexecução da GPU X9.
