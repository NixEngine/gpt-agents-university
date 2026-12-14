# R032 — adendo de validação, após o ensaio único

O contrato inicial, o código usado no run001 e os dados brutos são preservados. A versão corrente da biblioteca foi corrigida após probes determinísticos separados. Não houve reexecução UDP nem escolha de uma execução mais favorável.

1. Stamp escalar aceito tem exatamente `ns`, `clock_id` e `epoch_id`; IDs vazios, campos extras de incerteza, épocas diferentes e deadline intervalar são recusados. A função de classificação de intervalo aceita dois stamps escalares e conserva indeterminação quando cruza o prazo. Não há calibração cruzada nesta implementação; esta restrição é compatível com a política do contrato R027 informado pela coordenação.
2. Estado categórico deve ser inteiro 0/1 ou null, com referência não futura em relação ao registro. Sua validade declarada pode estender-se no futuro; isso não significa que o sistema a verificou empiricamente. No ensaio, é uma declaração do desenho sintético.
3. Observação anterior ao request é recusada. `decision.cutoff_time` deve ser o deadline imutável de started, e `horizon.cutoff_time` deve ser seu horizonte. `used_time` não pode anteceder o corte.
4. `send_begin` delimita a intenção antes de persistir o registro e chamar sendto. A persistência/fsync fica dentro do intervalo intenção→retorno. Portanto, não é um timestamp do kernel nem um limite estreito exclusivamente da chamada sendto.
5. `receipt_time` é observado após recvfrom. `recorded_time` é o instante em que o evento do consumidor é construído e ingressa no ledger; os snapshots usam esse instante como `known_at`, além do carimbo da observação. A durabilidade por fsync ocorre depois desse carimbo, antes de o append retornar. Não se afirma que recorded_time seja o instante exato de conclusão do fsync.
6. A ação da decisão é emissão local de uma classificação/snapshot, com consumo lógico dos registros admitidos. Não há atuador físico. O dado geração no payload é uma alegação serializada do produtor controlado, confrontada com o evento generated; não ganha autenticidade por estar dentro da mensagem.

Defeitos iniciais demonstrados pelo produtor: referência futura aceita, geração anterior ao pedido aceita e rótulo 0.0 aceito como estado 0. Os 33/36 controles iniciais e o fonte v1 estão em `historico`. Revisão independente apontou ainda IDs vazios/incerteza ignorada e vínculos insuficientes de cutoff/uso; os controles foram ampliados. A versão atual passou 40/40 verificações, incluindo replay de 24 snapshots do mesmo bruto. Grupos se sobrepõem e não representam 40 experimentos físicos independentes.

### Correção final de referências mutáveis

A coordenação apontou um risco adicional e a revisão o demonstrou: na versão v2, o dicionário entregue a append, o evento retornado e a lista pública de eventos expunham referências à história interna. Alterar ordinariamente um desses objetos depois do append podia mudar o snapshot em memória, enquanto o arquivo durável permanecia inalterado. Os três contraexemplos estão na revisão; a biblioteca v2, seus controles e o manifesto anterior foram preservados em `historico`.

A versão final copia os dados por serialização JSON canônica na entrada e no retorno; o histórico usa uma lista interna e a propriedade pública devolve cópia defensiva. A revisão dirigida confirmou as três fronteiras: estado original mantido na memória e no replay. O mesmo bruto conservou seus 81 eventos e 24 snapshots, sem nova execução UDP. Trata-se de proteção contra mutações ordinárias por referências compartilhadas; não é isolamento contra quem deliberadamente altera atributos internos ou arquivos.

SHA-256 da biblioteca final: `851fab2f00ea3108b9d031d0320289b80a4f007674a36ba418aee4f4e35d940d`.
