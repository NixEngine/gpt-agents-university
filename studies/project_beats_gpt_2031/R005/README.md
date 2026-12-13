# Project Beats GPT 2031 - R005

## Fluidos especializados e imersão

Referência de arquitetura: circuito dielétrico curto junto da eletrônica, trocador sem mistura de massa e circuito de distribuição térmica com ramais para bateria, superfície/dreno e colmeia. Um terceiro circuito aquoso é variante a comparar. As referências comerciais são dados de cálculo; não uma seleção de hardware.

O relatório principal está em **Project_Beats_GPT_2031_R005_Multifluidos_e_Imersao.md** nesta edição pública. O caderno PDF e o pacote completo estão na bancada BVG GPT.2031/R005. As três pranchas principais estão em `figuras/`, com scripts e SVG.

## Estudos executados

| Modelo | Alcance | Arquivos |
|---|---|---|
| W007 | 36 casos de vazão e perda de pressão; três resultados fora do domínio preservados com campos vazios | `modelo/W007_hidraulica_completa.csv` |
| W008 | 15 casos de trocador e controle do sentido térmico | `modelo/W008_trocador_completo.csv` |
| W009 | 8 cenários de 4 h, passos 10/5 s; 16 séries, 34.576 registros integrais | `modelo/W009_S*_dt*s.csv` |
| W010 | 8 casos de expansão a massa constante por densidades tabuladas | `modelo_expansao/resultados_completos_w010.csv` |

W007 usa propriedades comerciais em temperaturas específicas. W009 usa capacidades e condutâncias hipotéticas; os dois não formam uma simulação acoplada de pressão, viscosidade e calor. A rede não contém gelo, química de bateria, CFD ou temperatura de junção de chips.

## Reprodução

Com Python 3 e sua biblioteca padrão, executar da pasta R005:

1. `python modelo/estudo_multifluidos.py`
2. `python modelo_expansao/calcular_w010.py`

`modelo/configuracao.json` é a entrada completa. `modelo/criar_configuracao.py` documenta sua composição a partir das fontes, mas não precisa ser executado para reproduzir resultados. Gráficos usam Matplotlib/Numpy. O PDF e seu renderer acompanham a edição completa da bancada BVG; os scripts de cálculo e das figuras estão nesta edição pública.

`REPRODUCAO_R005.json` registra a reprodução byte a byte de 20 saídas W007-W009. `notas/revisao_independente.md` registra contas alternativas por Darcy-Weisbach, LMTD e balanço de energia. Essas verificações conferem a formulação numérica, sem validar fisicamente a roupagem.

## Preservação e versões

O pacote completo da rodada conserva todas as 16 séries temporais, configurações, código, cadernos, figuras e fontes privadas novas do corpus, com manifesto SHA256. Originais de fontes públicas são cache de consulta; o pacote contém seus dados factuais extraídos, metadados e URLs.

Na edição pública da GAU, as 16 séries integrais também estão em `modelo/W009_series_completas.zip`; descompactá-las na pasta `modelo/` restaura os mesmos CSVs. Os originais privados e o caderno de proveniência privado permanecem na bancada BVG. O manifesto público não expõe seus identificadores. As figuras no Markdown público usam SVG. A edição privada acompanha o renderer e o PDF.

R001-R004 não foram reescritas. Os 109 arquivos registrados nos manifestos locais de R003/R004 são conferidos antes da entrega desta rodada.
