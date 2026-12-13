# R020 — duas versões antigas já estavam contidas no registro lido

## Resultado

A cobertura anterior precisava de uma correção documental. Os arquivos `source_registry_v0.630.1.md` e `source_registry_v0.632.1.md` não trazem conteúdo ausente da versão `source_registry_v0.633.1.md` lida integralmente na R019. A comparação atual verificou todos os bytes, todas as linhas e os limites de arquivo: as duas versões antigas são prefixos exatos da versão maior.

| Arquivo | Bytes | Linhas | Intervalo idêntico na v0.633.1 | Estatuto em R020 |
|---|---:|---:|---|---|
| source_registry_v0.630.1.md | 1.418.314 | 7.414 | 1–7.414 | Cobertura transferida da leitura R019 mediante equivalência integral |
| source_registry_v0.632.1.md | 1.444.004 | 7.560 | 1–7.560 | Cobertura transferida da leitura R019 mediante equivalência integral |
| source_registry_v0.633.1.md | 1.462.812 | 7.662 | 1–7.662 | Leitura sequencial integral registrada na R019; 37 blocos contíguos |

Os metadados atuais do Drive confirmaram os três tamanhos e os três SHA-256 do pacote recuperado. O verificador atual recalculou os hashes locais, validou o hash do ledger anterior contra seu manifesto e conferiu os 37 intervalos sem lacuna. O ledger R019 termina em 7.662 e vincula a leitura ao SHA-256 `a2abe84777b243f9db5d75d525f0abb08474ec044e2b5a789afec28ee8961b1b`.

A transição 0.630.1 → 0.632.1 acrescenta 25.690 bytes e 146 linhas (7.415–7.560). A transição 0.632.1 → 0.633.1 acrescenta 18.808 bytes e 102 linhas (7.561–7.662). Nenhum byte antigo é alterado e nenhuma linha antiga é removida. Os dois acréscimos já integram o intervalo lido na R019.

Portanto, **14.974 linhas de ocorrências antigas saem da categoria “conteúdo ainda não coberto”, mas o número de novas linhas semânticas desta correção é zero**. São duas ocorrências de versões cumulativas; não são duas confirmações independentes nem duas releituras integrais executadas nesta rodada.

## Releitura direta efetivamente feita em R020

Antes e durante a verificação da relação cumulativa, esta frente releu diretamente as linhas **1–707 da v0.630.1**, em quatro blocos completos, e as linhas **7.411–7.560 da v0.632.1**, em um bloco completo. São 857 linhas diretamente exibidas e inspecionadas nesta frente, todas de conteúdo anteriormente coberto na R019. Esses intervalos permanecem separados em `coverage.json`; não foram expandidos artificialmente para declarar nova releitura integral. A leitura da parte intermediária dos arquivos antigos fica representada pela transferência verificável, e não por uma falsa declaração de inspeção atual.

## Achados úteis da releitura dirigida

1. **Um valor utilizável não herda o estatuto de uma calibração que falhou.** Nas linhas 255–259, o registro descreve uma rotina que retorna `None` e conserva 224 ps como padrão, embora o relatório chame esse valor de calibrado. A aplicação sugerida à GPT.2031 é preservar separadamente valor, origem, tentativa de calibração, retorno e validade. Trata-se de caso histórico narrado pelo índice; a rotina não foi reexecutada aqui.

2. **Identificar a família produtora é diferente de atribuir uma execução específica.** Nas linhas 193–214, o registro relaciona um relatório 4.0 a código cuja formatação e resultados determinísticos coincidem, mas preserva a ausência de semente e a falta de vínculo com uma execução específica. O contrato de proveniência deve distinguir `producer_candidate`, compatibilidade determinística e recibo de execução.

3. **Um teste aprovado não demonstra sozinho a causa da mudança.** Nas linhas 7.479–7.560, o registro recupera logs de 99/100 e 100/100 e os bytes do teste falho, mas mantém ausentes os 53 bytes que distinguem o teste final. A recuperação dos produtores permite analisar os registros; não autoriza escolher entre correção, mudança de ambiente, clarificação ou relaxamento do teste. Nenhum C++, Qt ou instalador foi executado nesta frente.

4. **Mudança de posição documental preserva o passado.** O trecho 7.416–7.469 integra o ramo v0.415.0 como ramo recuperado e mantém os limites de um classificador RHO sobre uma tabela cuja `PAF_true` é constante por rótulo. A recuperação documental não transforma a tabela em EEG bruto ou biomarcador validado. Isso é compatível com registrar revisão de uma conclusão sem afirmar que a evidência posterior já existia no instante da decisão anterior.

5. **O índice não substitui o material primário de Tesla.** As linhas 119 e 126–138 descrevem `tesla_revelacao_final.txt.txt` como resposta de IA, dentro de uma família dialogal. Sua existência no registro não a torna escrita de Tesla. O caderno dedicado deve localizar e ler os objetos primários que tiverem autoria e edição estabelecidas.

## Evidência e limites

`PREFIX_COVERAGE_PROOF.json` registra os hashes, os mapeamentos, os acréscimos e o vínculo ao ledger R019. `verify_prefix_coverage.py` reproduz somente essas verificações binárias e estruturais. `drive_metadata_current.json` guarda os metadados atuais usados. As cópias do ledger e manifesto R019 estão em `prior_reading_evidence/` para conferir a proveniência da transferência.

Nenhuma obra, arquivo, programa ou URL enumerado pelos registros foi promovido a fonte lida nesta frente. Não se efetuou validação física do RAP1, medição de hardware, reprodução das execuções históricas ou nova investigação externa das alegações narradas. A alteração é de cobertura documental e precisão do ponto de retomada.
