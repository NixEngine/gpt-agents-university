# Reprodução da revisão R033

Com `../adaptador` completo e as três séries R031 preservadas nos caminhos registrados, execute a partir desta pasta:

```bash
python revisar_integracao_r033.py
```

O script não inicia processo filho, não executa o driver e não reexecuta o modelo. Ele lê os registros arquivados para construir fixtures de fronteira e confronta o run já preservado. Produz `PROBES_INTEGRACAO.json` e `RECONTAGEM_INTEGRAL.json`.

Os CSVs fonte são dependências R031 identificadas por hash no plano do produtor. Mantendo as pastas R031 e R033 sob a mesma raiz da bancada, o caminho relativo é resolvido automaticamente. Uma distribuição que contenha somente R033 precisa obter as fontes autorizadas antes de repetir essa revisão.

`historico_revisor` contém tentativas anteriores incorretas do próprio revisor, preservadas como história; não são scripts recomendados. `REVISAO_R033.md` explica a fixture incompleta e o caminho errado, sem atribuí-los a falhas do produtor.

Preserve a edição recebida antes de reproduzir: o script substitui os dois JSONs de resultado e um hash de código mais recente aparecerá nos novos recibos. Reproduzir esses checks não equivale a executar outro run nem validar física ou autenticidade externa.
