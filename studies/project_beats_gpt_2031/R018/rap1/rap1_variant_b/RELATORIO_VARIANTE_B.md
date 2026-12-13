# Releitura integral da variante B — RAP1

## Resultado e cobertura

A variante foi lida sequencialmente até o fim: **13.269 de 13.269 linhas**, em **17 blocos contíguos**, todos retornados integralmente, sem truncamento observado. A cobertura inclui as repetições, tabelas HTML, expressões matemáticas, pseudocódigos, referências e trechos incompletos. Não houve execução de código contido no documento nem acionamento de sistemas externos.

| Identificador | Valor |
|---|---|
| Arquivo | `14cnBFmGdf24skOlXTTnVK5AyjEZJDx9q_rivian_autonomy_processor_1_rap1_conteudo_tecnico.md` |
| Caminho | `/workspace/scratch/6cf1ec619e6f/rap1_research/14cnBFmGdf24skOlXTTnVK5AyjEZJDx9q_rivian_autonomy_processor_1_rap1_conteudo_tecnico.md` |
| Bytes | 417.092 |
| Caracteres | 408.502 |
| Linhas | 13.269 |
| SHA-256 | `387bf93582e61b1bc1940260ffcd6edc68bbaf6833789839ed9698cd655822a9` |
| Cobertura | 1–300; 301–1000; 1001–1800; 1801–2600; 2601–3400; 3401–4200; 4201–5000; 5001–5800; 5801–6600; 6601–7400; 7401–8200; 8201–9000; 9001–9800; 9801–10600; 10601–11400; 11401–12200; 12201–13269 |
| Próxima linha pendente | Nenhuma |

A conferência final verificou que o hash continuava igual e que os intervalos eram contíguos e cobriam exatamente o total. Essa conferência aritmética da cobertura acompanha a leitura semântica efetivamente realizada; não a substitui. Os registros estão em `COBERTURA_VARIANTE_B.json` e `coverage.json`. O mapa `PAGINAS_VARIANTE_B.json` relaciona os marcadores de página do texto às linhas locais.

## Natureza do material e conclusão técnica

O arquivo é uma compilação ampla: reúne pesquisas atribuídas a engenheiros e colaboradores, conceitos de semicondutores, visão computacional, reforço, segurança funcional, arquitetura veicular, interconexões e memória. **A inclusão de um algoritmo nesse arquivo não demonstra que o RAP1, a DJI ou outro fabricante o tenha implementado.** Coautoria, proximidade temática e repetição de uma afirmação não são confirmações independentes.

Há incompatibilidades matemáticas e dimensionais claras na variante textual lida. Algumas aparecem como expressões quebradas por formatação ou extração; outras são fórmulas completas que contradizem versões posteriores do próprio documento. Esta revisão **não atribui os erros aos autores dos artigos citados nem conclui que todos existam no PDF original**. O objeto verificado é o Markdown com o hash acima. Uma fórmula só deve ser promovida a implementação depois de recuperar sua versão íntegra na fonte primária, declarar hipóteses e conferir unidades, dimensões e casos limites.

A leitura integral foi concluída. Isso não equivale à validação externa de cada publicação, especificação ou fórmula do acervo. O trabalho desta passada foi leitura e análise de consistência do texto local, preservando os originais.

## Achados de maior impacto

A localização abaixo utiliza a paginação interna e, quando disponível, a linha exata do Markdown. Os exemplos são verificações algébricas ou dimensionais da expressão apresentada, sem simulação física.

| Tema e localização | Problema encontrado | Consequência para reutilização |
|---|---|---|
| IDM, p. 23, linha 1345 | A aceleração depende apenas da velocidade própria; o termo de interação com a distância do líder não aparece. | A fórmula apresentada não implementa o comportamento de seguimento descrito no texto. |
| Bicicleta, p. 21–22, linha 1261 e seguintes | Uma versão inclui termos incompatíveis e uma equação autorreferente para a taxa de esterçamento; a página seguinte apresenta outra versão. | Exigir estado, referencial, hipótese de não deslizamento e versão canônica antes de uso. |
| Continuidade de portadores, p. 27, linha 1620 | Sem corrente, a equação dos elétrons diminui a densidade com geração e a aumenta com recombinação. A p. 195 apresenta sinais diferentes. | O primeiro modelo viola o teste elementar de geração/recombinação sob as definições declaradas. |
| Schrödinger, p. 29, linha 1785 | O termo cinético usa sinal positivo com o Laplaciano convencional; a p. 197 usa sinal negativo. | A versão inicial atribuiria energia cinética negativa a uma onda plana livre. |
| Largura de depleção, p. 35, linha 2064 | O fator de dopagem está fora da raiz. Com as unidades declaradas, o resultado é m^(5/2), não m. | Não é uma expressão utilizável de largura como escrita. |
| Profundidade SID, p. 44, linha 2444 | A expressão de espaçamento logarítmico soma o índice a log(β/α) em vez de multiplicá-lo; os extremos não recuperam α e β. | A discretização descrita e a fórmula não são equivalentes. |
| Torque de guinada, p. 59, linha 3286 | O texto multiplica torque de roda por largura da via, sem conversão torque/raio em força. | O lado direito tem unidade N·m², enquanto momento exige N·m. |
| Divergência KL, p. 67, linha 3709 | A expressão apresentada vale −1 quando as políticas são idênticas. | Viola o caso básico KL(p‖p)=0. A expressão GRPO adjacente também tem condicionais e operadores corrompidos. |
| Propagação RivLink, p. 73, linha 3972 | A igualdade escrita é L/v_f = L·c/√ε_r. O segundo membro tem unidade m²/s. | Não pode estimar latência. Os próprios capítulos admitem ausência de banda, topologia e latência detalhadas públicas do RivLink. |
| Capacitância TSV, p. 91–92, linhas 4967 e 5009 | Uma fórmula produz F/m²; outra, com constantes declaradas adimensionais, produz 1/F. Ambas são rotuladas em F. | As expressões não podem alimentar um modelo RLC sem recuperação da fonte original. |
| Restrição epipolar, p. 103, linha 5587 | A expressão usa pᵀFp, omitindo o ponto correspondente p′; outras equações omitem K′ ou uma matriz W necessária à decomposição descrita. | A geometria e as dimensões devem ser restauradas antes de estimar pose. |
| PMHF, p. 117–118, linha 6521 | A equação dita resultante da soma troca tempo de serviço por vida útil e altera coeficientes. Com K_IF,RF=0, as próprias parcelas e a fórmula final discordam. | Não é uma derivação consistente de uma métrica de segurança funcional. Não comprova conformidade ASIL. |
| Energy Roofline, p. 134, linha 7377 | As unidades atribuídas a EE_transfer, multiplicadas por operações/byte, não produzem operações/joule. | Corrigir o modelo de energia e sua contabilidade antes de comparar eficiência. |
| MHA, p. 144, linha 7791 | Falta Q no argumento de consulta da atenção; a dimensão declarada para W^O não corresponde à projeção após concatenação. | A expressão literal não implementa a arquitetura descrita. |
| Dennard, p. 150 | C∝1/S, V∝1/S e f∝S implicam P∝1/S², mas a tabela escreve 1/S³ e a explicação multiplica a frequência outra vez. | Distinguir energia por transição de potência. O nome do nó não determina consumo do sistema. |
| KF/EKF, p. 169–170 | Várias atualizações foram reduzidas a x_k ou P_k; o ganho aparece como K=P. | O algoritmo integral não está disponível nessas tabelas textuais. |
| UKF, p. 171, linha 9557 | A raiz aplicada ao fator de escala gera (L+λ)^(1/4), incompatível com os pesos da transformação apresentados. | Não reproduz a covariância pretendida. |
| CTRV e radar, p. 172–174 | Estado de cinco componentes tem transições com três; matrizes de ruído são malformadas; atan(y/x) perde quadrantes; a chamada DARE omite o termo de observação. | São problemas de dimensão, domínio e definição do filtro, não ajustes de hiperparâmetros. |
| GAAFET, p. 196, linhas 10937 e 10949 | O comprimento λ tem unidade √m; a razão cosh(x)/cosh(x) cancela toda a correção de potencial. | As expressões não representam os efeitos físicos descritos como escritas. |
| Resistência TSV, p. 220, 224 e 230 | Aparecem formas incompatíveis; apenas a versão ρh/(πr²) da p. 230 tem a dependência e unidade esperadas de resistência DC cilíndrica. | Os resumos não são versões mais confiáveis que o corpo do texto. |
| HBM, p. 227 e 236, linhas 12706 e 13137 | O documento escreve 8×128×6,4/8=1024 GB/s. A conta resulta em **819,2 GB/s**. | Há erro aritmético de 25% em relação ao valor calculado. Isso não estabelece a memória efetiva do RAP1. |
| Energia por bit, mesmos capítulos HBM | BW é previamente convertido para bytes/s, mas depois utilizado como se estivesse em bits/s em E_bit=P/BW. | A ambiguidade pode introduzir fator 8 no orçamento energético. |

Outros achados já registrados nas notas: perda Smooth L1 descontínua numa página e corrigida na seguinte; definições incompatíveis de c em DIoU; divisão 0/0 em CIoU no encaixe perfeito sem tratamento de domínio; sinais conflitantes no modelo lateral dos pneus; fórmula WKB sem expoente adimensional; densidade quântica com unidade m^-4 sob as normalizações declaradas; tabela de hardware com valores não sustentados; resumos HBM que modificam as próprias fórmulas anteriores.

## Pontos úteis para a roupagem GPT.2031

Os pontos abaixo são hipóteses de transferência e critérios de especificação, derivados da leitura. Não são resultados de teste de RAP1, DJI ou hardware da roupagem, e não modificam o contrato executável R018 já revisado.

### 1. Preservar observações e suas limitações físicas

O documento reúne visão estéreo, odometria, IMU, radar e filtros. O uso conjunto só é significativo quando a observação mantém identidade do componente, unidade, referencial, tempo de aquisição e incerteza. Uma interpolação cria um valor em uma grade temporal; ela não cria uma nova aquisição física. Fórmulas de reamostragem também precisam declarar se o intervalo inclui os dois extremos.

A relação estéreo Z=fB/d permite uma inferência algébrica útil: mantendo focal e baseline fixos, a sensibilidade à disparidade é |∂Z/∂d|=|fB/d²|. Para pequenos erros, σ_Z≈|fB/d²|σ_d. Assim, uma imagem disponível pode ter profundidade inadequada para determinada decisão quando a disparidade é pequena. Essa inferência exige os pressupostos de câmera retificada e calibração válida; não identifica o método interno de qualquer fabricante.

A leitura também mostra por que nomes de sensores não devem substituir grandezas observadas: acelerômetro não entrega diretamente velocidade; Doppler observa velocidade radial; barômetro não é bússola; detecção de pessoa, continuidade de rastreamento e reconhecimento de identidade facial são tarefas diferentes.

### 2. Decompor latência e medir o caminho completo

Fila, serialização, propagação e processamento são componentes distintos de latência. O orçamento precisa alcançar a decisão que utiliza a observação, incluindo tempos de aquisição e espera. TOPS de pico, frequência de clock e FPS de um detector em outra GPU não equivalem a prazo garantido no sistema final.

O Roofline serve como limite conceitual entre computação e tráfego de memória. Não fornece sozinho desempenho observado, pior caso temporal ou certeza de resposta. Comparações precisam manter operação contada, precisão, padrão de esparsidade e carga efetiva compatíveis.

### 3. Tratar compartilhamentos como possíveis causas comuns

Os capítulos de arquitetura zonal, MCM, rede de alimentação, acoplamento térmico e comutação simultânea fornecem motivos físicos para relacionar falhas entre componentes. Câmeras diferentes podem compartilhar alimentação, clock, caminho de dados, processamento ou ambiente óptico. Chips diferentes no mesmo pacote podem compartilhar aquecimento e alimentação.

Isso sustenta registrar os domínios compartilhados como parte da evidência. Quantidade de fontes não demonstra independência. Também não se deve inferir topologia 3D, TSV ou HBM apenas da palavra MCM; o próprio arquivo descreve, posteriormente, configurações laterais e empilhadas.

### 4. Contabilizar energia durante toda a transição

E=P·t pressupõe potência constante ou potência média calculada no mesmo intervalo; a forma geral é a integral temporal da potência. A contabilidade deve alcançar computação, memória, comunicação, consumo basal, despertar, transferência e cargas concomitantes necessárias à sustentação.

O material contém EDP e modelos de energia por operação. Reduzir essas métricas não assegura prazo, preservação de suporte ou estabilidade física. Elas podem orientar escolhas dentro de condições já admissíveis, mas não substituir essas condições.

### 5. Restaurar fórmulas antes de incorporá-las

A principal melhoria proposta para o uso do acervo é manter, para cada fórmula selecionada, a referência primária, o texto exato, as variáveis, unidades, domínios e um exemplo que permita verificar sua interpretação. A revisão dimensional e os casos limites encontram erros que a aparência formal do documento não revela.

Exemplos já observados nesta leitura: KL de políticas iguais; geração de portadores sem fluxo; fator dimensional de uma distância; reprodução de covariância pelos sigma points; extremos dos bins de profundidade; conversão bits/bytes; e igualdade entre uma fórmula expandida e as parcelas de origem. Esses são pontos de verificação para futuras implementações, não alegações de validação física concluída.

## Limites e estado final

- A leitura local desta variante está completa; não resta trecho pendente.
- As expressões acima foram analisadas como texto e por suas relações algébricas. Código do acervo não foi executado.
- Não houve publicação, mudança em Drive/GitHub, disparo de X9 ou alteração do contrato R018 por este agente nesta passada.
- Não foi feita validação normativa ISO nem confirmação pública de cada referência desta variante.
- Correções de fórmulas não devem ser atribuídas ao fabricante como detalhes do RAP1. Um modelo didático e uma especificação de produto têm funções distintas.
- As notas por bloco permanecem em `notas_parciais.md` como registro da leitura; o presente relatório é a versão consolidada para integração.
