# E001 — Orçamento térmico estacionário com recuperação de calor

**Projeto:** Project Beats GPT 2031  
**Bancada:** GPT.2031  
**Rodada:** R001  
**Natureza:** primeiro estudo computacional, paramétrico e hipotético.

## Pergunta e resultado

Quanto aquecimento adicional de uma bateria pode ser evitado, em regime estacionário, se parte do calor da eletrônica for entregue a ela?

No caso ilustrativo, a bateria perde **120 W** para um ambiente a −40 °C. A recuperação de **100 W** da eletrônica reduz o aquecimento adicional necessário de **120 W para 20 W**, uma redução de **83,33% nessa parcela térmica**. Todos os parâmetros são hipotéticos. O resultado é uma consequência do balanço adotado, sem especificação ou validação de hardware.

O cálculo compara o mesmo compartimento e a mesma potência eletrônica, com e sem transferência de calor à bateria. A eletrônica já operante é uma premissa. A disponibilidade de energia para ligá-la ou iniciar o circuito não foi calculada.

## Modelo e unidades

Cada combinação é um estado independente. Não há evolução temporal, massa térmica, aquecimento inicial, carga/descarga eletroquímica ou previsão de autonomia.

\[
\Delta T=T_{alvo}-T_{amb}\geq0
\]

\[
\dot Q_{perda}=UA\,\Delta T
\]

\[
\dot Q_{potencial}=fP_{eletronica},\qquad
\dot Q_{recuperado}=\min(\dot Q_{potencial},\dot Q_{perda})
\]

\[
\dot Q_{aquec,sem}=\dot Q_{perda},\qquad
\dot Q_{aquec,com}=\max(0,\dot Q_{perda}-\dot Q_{recuperado})
\]

\[
\dot Q_{evitado}=\dot Q_{aquec,sem}-\dot Q_{aquec,com}=\dot Q_{recuperado}
\]

As grandezas `Q_*` do CSV representam **potência térmica em watts**, indicada aqui por um ponto sobre Q. Não são energia em joules ou watt-hora. A diferença entre temperaturas em °C tem o mesmo valor numérico da diferença em kelvins.

`UA` é uma condutância térmica agregada, constante em cada caso, em W/K. A bateria é tratada como um compartimento uniforme já mantido na temperatura-alvo. Seu calor próprio é desprezado. A dependência de `UA` com vento, geometria, radiação ou temperatura não é resolvida.

`P_eletronica` é uma potência elétrica hipotética, assumida integralmente dissipada em calor na fronteira definida. `f`, entre 0 e 1, representa a fração potencialmente transferível à bateria antes de limitar pela demanda. Admite-se que a temperatura da fonte e o circuito permitam essa transferência. Não se calculam temperaturas da fonte, trocadores, vazão ou perdas de pressão. `f=1` serve como limite ideal da varredura.

O calor da eletrônica não destinado à bateria permanece contabilizado como `P_eletronica − Q_recuperado`. Seu destino externo não é modelado. O estudo não calcula potência elétrica líquida poupada: isso exigiria a eficiência do aquecedor auxiliar e os consumos do circuito térmico. **Recuperação de calor não representa geração elétrica.**

## Parâmetros hipotéticos da varredura

| Parâmetro | Valores | Unidade |
|---|---|---|
| Temperatura-alvo | 20 | °C |
| Temperatura ambiente | −60, −40, −20, 0, 10, 20 | °C |
| Condutância `UA` | 0,5; 1; 2; 4 | W/K |
| Potência da eletrônica | 0; 50; 100; 200; 400 | W |
| Fração recuperável `f` | 0; 0,25; 0,50; 0,75; 1 | adimensional |

São **600 combinações**, integralmente registradas em `varredura.csv`. Os valores foram escolhidos para expor dependências e limites do modelo; não foram extraídos de um equipamento, de medições antárticas ou das fontes biológicas/aeronáuticas. A temperatura-alvo não é uma recomendação para qualquer química de bateria.

## Caso ilustrativo e saturação

Com `T_amb=−40 °C`, `T_alvo=20 °C`, `UA=2 W/K` e `P_eletronica=200 W`, a demanda é `2 × 60 = 120 W`.

| Fração recuperável | Calor entregue à bateria | Aquecimento adicional | Calor eletrônico fora da bateria |
|---:|---:|---:|---:|
| 0 | 0 W | 120 W | 200 W |
| 0,25 | 50 W | 70 W | 150 W |
| 0,50 | 100 W | 20 W | 100 W |
| 0,75 | 120 W | 0 W | 80 W |
| 1 | 120 W | 0 W | 80 W |

A saturação ocorre quando `f × P_eletronica ≥ UA × ΔT`. Depois desse ponto, aumentar a recuperação potencial não reduz mais o aquecimento adicional dessa bateria. O excedente continua exigindo destino em um modelo térmico mais amplo. Se a demanda for nula, a fração percentual evitada é indefinida; o CSV a registra como campo vazio e o JSON como `null`.

## Reproduzir

O cálculo e suas verificações usam apenas a biblioteca padrão do Python 3:

```bash
python estudo_e001.py
```

Executar na pasta deste estudo gera `varredura.csv`, `verificacoes.json` e `caso_ilustrativo.json`. O script também pode ser chamado por caminho absoluto; os padrões são resolvidos relativamente ao próprio arquivo. `--parametros` e `--saida` permitem selecionar outra configuração e outra pasta. O caso ilustrativo permanece explicitamente fixado nos valores acima.

O gráfico é uma etapa opcional, separada, que requer Matplotlib e lê o CSV já calculado:

```bash
python grafico_e001.py
```

## Verificação realizada

Foram conferidos os casos `f=0`, potência eletrônica nula, diferença de temperatura nula, saturação pela demanda e rejeição de frações fora de `[0,1]`. Em todas as 600 linhas, foram verificados os limites de recuperação, o aquecimento não negativo e o fechamento dos balanços da bateria e da contabilidade do calor eletrônico. O maior resíduo observado foi **0 W**, com tolerância absoluta de `1e−10 W`.

Essas verificações estabelecem a consistência numérica desta formulação. Não avaliam fabricação, controle dinâmico, eficiência real, partida, vida útil ou desempenho de uma bateria.

## Arquivos desta rodada

| Arquivo | Conteúdo |
|---|---|
| `parametros.json` | Valores e identidade do estudo |
| `estudo_e001.py` | Modelo, varredura e verificações; biblioteca padrão |
| `varredura.csv` | Todas as 600 combinações e resultados |
| `verificacoes.json` | Resultado das verificações numéricas |
| `caso_ilustrativo.json` | Resultado completo do exemplo de 120 W → 20 W |
| `grafico_e001.py` | Visualização opcional com Matplotlib |
| `orcamento_termico.png` | Gráfico regenerável pelo script opcional; não incluído nesta edição textual |
| `fontes_termo.md` | Nota conceitual e referências públicas |

As referências apoiam o contexto conceitual; nenhum parâmetro do E001 é apresentado como derivado delas.

## Dicionário do CSV

| Coluna | Unidade | Significado |
|---|---|---|
| `T_amb_C` | °C | Temperatura ambiente |
| `T_alvo_C` | °C | Temperatura mantida na bateria |
| `delta_T_K` | K | Diferença alvo menos ambiente |
| `UA_W_por_K` | W/K | Condutância agregada do compartimento |
| `P_eletronica_W` | W | Potência hipotética assumida como calor eletrônico |
| `f_recuperavel` | 1 | Fração potencialmente recuperável |
| `Q_perda_bateria_W` | W | Perda térmica a repor |
| `Q_potencial_recuperavel_W` | W | `f × P_eletronica`, antes de limitar pela demanda |
| `Q_recuperado_bateria_W` | W | Calor efetivamente destinado à bateria no modelo |
| `Q_aquec_sem_recuperacao_W` | W | Aquecimento adicional sem recuperação |
| `Q_aquec_com_recuperacao_W` | W | Aquecimento adicional com recuperação |
| `Q_aquec_evitado_W` | W | Redução da potência de aquecimento adicional |
| `fracao_aquecimento_evitado` | 1 | Redução dividida pela demanda; vazio se demanda nula |
| `Q_eletronica_fora_bateria_W` | W | Calor da eletrônica não destinado à bateria |
| `residuo_balanco_bateria_W` | W | Recuperação + aquecimento adicional − perda |
