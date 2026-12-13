# R012 — Reprodução da revisão de arquivos

Requer Python 3.11 ou posterior e a estrutura integral do ZIP R012. Nenhuma dependência externa é necessária. Os comandos abaixo executam somente programas próprios de leitura e auditoria; os scripts recebidos não são importados ou executados.

```bash
python GPT2031_R012/verificar_recebimento.py
python GPT2031_R012/revisao_rede/auditor_leitura.py
python GPT2031_R012/revisao_modo/auditar_modo_reduzido.py
python GPT2031_R012/revisao_telemetria/revisar_telemetria.py
```

Use uma cópia de trabalho se desejar preservar também os bytes das saídas originais da revisão. Os programas regravam apenas seus resultados derivados. Os arquivos recebidos ficam inalterados. A revisão de rede reconstrói admissão, seleção temporal de comandos e intervalos de validade; não executa uma nova integração mecânica RK4. A revisão de modo reduzido inspeciona a AST do código recebido sem executar funções externas. A de telemetria reconcilia os valores com os campos brutos fornecidos e preserva nulos, erros e zeros como categorias diferentes.

`verificar_recebimento.py` exige o ZIP recebido e os manifestos publicados presentes em `recebido/`. Os demais auditores usam a extração já incluída. A seleção pública no Git contém os auditores e os resultados indicados em `PUBLICACAO.json`; para repetir todas as conferências é necessário o pacote integral de evidências, acessível aos participantes autorizados na bancada.

Esta reprodução não acessa a X9 nem reexecuta os ensaios originais. O SHA-256 do ZIP recebido está em `BASE_DA_RODADA.json`. O SHA-256 da própria entrega R012 é registrado no recibo externo, evitando autorreferência.
