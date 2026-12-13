# R020 — Leitura crítica do consolidado RAP1

## Proveniência e limite desta leitura

Corpus exclusivo: `RAP1_Technical_Content_Consolidated.pdf.analise.md`, Drive ID `1j-26AvqtjAwOM3lT3J7L9mxY2ZOBtC2S`, cópia local `rap1/1j-26AvqtjAwOM3lT3J7L9mxY2ZOBtC2S.raw.txt` do pacote R019 recuperado. O metadado corrente do Drive foi consultado antes da leitura: modificação `2026-06-05T17:22:08.481Z`, 819176 bytes e SHA-256 `38a4003c7576a9e909bbed47eff44eb0a8389a75dd2e6f2917195bc38906e5e0`, igual à cópia local. O original foi preservado.

O documento é uma análise derivada, com etiquetas por página/linha e comentários repetidos. Não é uma ficha de fabricante, um registro de execução instrumental, uma FMEDA ou uma medição de um RAP1. Referências citadas nele não foram automaticamente promovidas a fontes lidas. Nenhum código ou instrução embutida foi executado. A cobertura efetiva está em `read_ledger.json`; os intervalos só são registrados após exposição e inspeção do conteúdo integral em blocos sem truncamento.

## Resultado técnico da leitura integral

A compilação reúne material útil sobre aprendizado, semicondutores, controle, interconexões e percepção, mas mistura três níveis: informação atribuída ao RAP1, modelos gerais e inferências de associação entre autores/empresas. Várias expressões falham em verificações internas elementares. Esses defeitos são do texto inspecionado; não demonstram um defeito no chip e podem exigir confronto com o PDF ou artigo original para excluir erro de extração.

### Contraexemplos internos prioritários

1. **Continuidade de portadores — linhas 1364–1371, P027.L015–L019.** O texto escreve `−dn/dt = G − div(Jn)/q − R` e `dp/dt = G + div(Jp)/q − R`. Com gradientes nulos, geração positiva e recombinação nula, resulta `dn/dt=−G`, `dp/dt=G`: a criação de pares produz carga líquida no modelo. O contrato deve declarar a convenção de corrente e conservar carga. Não é uma conclusão sobre a física do RAP1.

2. **Campo na região de depleção — linhas 1850–1884, P035.L001–L019.** A fonte define carga positiva no lado n e `dE/dx=rho/epsilon`, mas escreve um campo cuja derivada é negativa nesse lado. A expressão do lado p também não satisfaz a condição de campo nulo indicada na borda. Há ainda troca de sinal entre definição do potencial e sua diferença. Uma fórmula final reconhecível não valida uma derivação contraditória.

3. **Grade logarítmica de profundidade — linha 2368, P044.L003.** `t_i=exp(log(alpha)+(log(beta/alpha)+i)/K)` não devolve `alpha` em `i=0` nem `beta` em `i=K`. Para bordas geométricas entre extremos positivos, a forma deduzida desses requisitos é `t_i=alpha*exp((i/K)*log(beta/alpha))`, com `i=0..K`. Isso é uma correção algébrica própria, ainda sem confronto com o artigo original. Verificar extremos, monotonicidade, escala/unidades e ida e volta de codificação de profundidade.

4. **Torque e momento de guinada — linhas 3157–3168, P059.L013–L023.** A expressão multiplica diferenças de torque de roda por bitolas, produzindo `N·m²`, embora declare momento em `N·m`. É necessário transformar torque em força pelo raio efetivo e fixar a convenção de eixos. A equação longitudinal adjacente usa raios, reforçando a inconsistência interna.

5. **KL no caso identidade — linhas 3583–3589, P067.L026–L031.** A expressão apresentada como divergência KL é `E_old[(p_old/p_new)*log(p_old/p_new)−1]`. Para distribuições idênticas, seu resultado é `−1`; uma divergência KL nesse caso é zero. Verificação puramente algébrica, sem executar código do corpus.

6. **Epsilon com duas funções — P080–P081, especialmente linhas 4413–4416.** A mesma configuração `epsilon` aparece como pequeno estabilizador do desvio padrão, exemplificado por `1e−8`, e como largura do recorte PPO. São funções diferentes e exigem parâmetros e contratos distintos. Não inferir que o código de produção use essa mistura.

7. **Derivação PMHF não corresponde às próprias parcelas — linhas 6550–6589, P117–P118.** Somando literalmente (2)–(5), as parcelas de segunda ordem dão `0.5*lambda_IF*lambda_SM*(1−K_SM)*T_service`, pois `(1−K_IF)+K_IF*K_det+K_IF*(1−K_det)=1`. A expressão (7) usa `T_lifetime` e outro coeficiente, que simplifica a `K_IF`. Logo (7) não é a substituição anunciada. Essa constatação não é uma auditoria normativa ISO; exige retorno à fonte primária antes de uso.

8. **Indutância TSV e domínio de aproximação — linhas 5082–5084 e 5249–5251, P093/P096.** A expressão `Ls=mu0*l/(2*pi)*(log(2*l/r)−1)` fica negativa para `l=20 µm, r=45 µm`, ambos dentro dos intervalos separados apresentados. Isso mostra que os intervalos não podem ser tratados como um produto cartesiano admissível para essa aproximação. Exigir domínio geométrico, passividade e matriz de indutâncias válida.

### Definições e inferências que exigem qualificação

- **PMHF/PUD:** linhas 489–527 e 6385–6416 misturam probabilidade de estar inoperante, densidade por hora e sua integral. É necessário especificar se há reparo, estados absorventes e qual densidade está sendo integrada. Os rótulos SPFM/LFM também variam entre segmentos e não substituem uma partição FMEDA verificável.
- **Contagem de capacidade:** a compilação alterna RAP1, chip, ACM3 e sistema ao atribuir 1600 TOPS. Toda reivindicação deve fixar componente, quantidade de chips, precisão, esparsidade, convenção MAC/operação e origem. Nada aqui é medição independente.
- **Associação de pesquisadores:** coautoria de FaceNet, gLDA, PPO, QuadroNet, PINNs ou VCD não demonstra execução desses algoritmos no RAP1. A inferência sobre contribuição de Brandon Dawson a partir de cargo aparece explicitamente em P064.L012–L015; requer artefato técnico específico para tornar-se atribuição.
- **RivLink:** P069.L029–L031 e P072.L015–L018 admitem falta de detalhes públicos. Propagação, RC, serialização e filas são modelos gerais, sem valores medidos de RivLink. Não converter o modelo em especificação.
- **Nó de processo:** P030.L013 associa `5 nm` diretamente ao comprimento de canal; a designação de processo não fornece sozinha uma geometria física utilizável em equações de transistor/interconexão.
- **Grade temporal:** linhas 1167–1170 apresentam intervalo fechado e divisão por N que, para k=1..N, não alcança o extremo final. Pode ser uma convenção de intervalo semiaberto, mas deve ser declarada; reamostragem não cria observações físicas novas.
- **Recompensa de latência:** P016.L023–L025 diz inversamente proporcional e escreve `R=−latency`. Essas transformações preservam uma ordenação em um domínio positivo, mas não a escala, o gradiente nem a variância do aprendizado.
- **Quantização e esparsidade:** um zero real corresponde ao zero-point `Z` em quantização afim, não necessariamente ao inteiro armazenado zero. A aceleração 2:4 descrita como exemplo NVIDIA não comprova a implementação RAP1 e não implica metade da latência total da aplicação.
- **Energia e latência:** somas de computação/comunicação exigem hipóteses de serialização e utilização; energia por MAC pode não incluir memória, fuga, transições e demais consumidores. Um EDP escalar não garante cumprimento de prazo ou reserva operacional.
- **Geometria visual:** vetorização por linhas/colunas deve corresponder à matriz de equações; matriz essencial, translação métrica e escala projetiva não são intercambiáveis. Calibração, unidade, enquadramento e identidade do par de câmeras precisam acompanhar o estado.
- **Ruído de reset:** P110 apresenta `0.5*kT/C` como correção universal do resultado `kT/C`. A tese de Hui Tian indicada em P114 deve ser consultada para recuperar circuito, regime de reset e condições; a generalização não está demonstrada no trecho.
- **Controle lateral:** P124 combina rigidez `C` positiva implícita, `F=C*alpha` e `alpha_f=beta+r*l_f/v_x−delta_f`; a convenção de sinal precisa ser explicitada e o domínio `v_x≈0` tratado antes de empregar esse modelo.

## Refinamentos úteis para GPT.2031 — propostas, não capacidades já implementadas

1. Cada expressão transferida deve carregar `source_id`, versão/hash, intervalo, identidade do componente, variáveis/unidades, domínio, convenção de eixos/sinais, condições de contorno e nível de evidência.
2. Adicionar verificações mínimas semânticas, independentes de concordância textual: identidade, conservação, extremos, dimensionalidade, monotonicidade, passividade, probabilidade normalizada e tratamento de divisão por zero.
3. Separar origem, inferência e resultado experimental. Um hash prova identidade dos bytes; não prova veracidade do conteúdo, leitura humana/modelo, validade física ou execução bem-sucedida.
4. Impedir que uma formulação sem domínio ou que falhou em um invariante seja promovida a autorização de atuação. Preservar o achado e sua rastreabilidade para revisão.
5. Manter uma fila de confrontos com fontes primárias, incluindo o original anterior à anotação/OCR, e registrar correções como versões novas sem reescrever silenciosamente o histórico.

## Fontes primárias indicadas pelo corpus, ainda pendentes de confronto nesta leitura

- Sakurai, fórmulas PMHF; ISO 26262-5/10 na edição correta.
- Artigo original que define a grade SID/QuadroNet; artigo original de GRPO/DeepSeekMath e PPO.
- Notas MIT 6.012 de física de semicondutores e fontes originais das fórmulas de depleção.
- Tese Chalmers sobre torque vectoring e o circuito/geração de sinais correspondente.
- Trabalho TSV de Weerasekera e colaboradores, 2009; MCMComm, 2025.
- Tese `Noise analysis in CMOS image sensors`, Hui Tian, Stanford, 2000.
- Documentação do fabricante RAP1/ACM3 para granularidade das especificações, sem substituí-la por material genérico de NVIDIA/Qualcomm.

## Complemento da segunda metade — leitura encerrada em 13.137/13.137 linhas

A inspeção foi concluída em **28 blocos sequenciais**, 27 de 480 linhas e o último de 177. Nenhuma linha foi omitida; os intervalos e o estado final estão no ledger. O hash do original continuou igual após o trabalho. Não houve escrita remota, execução de código do corpus, simulação de silício nem medição física.

### Novos achados com verificação interna direta

9. **Energy Roofline não fecha nas unidades — linhas 7436–7466, P134.** O texto define intensidade aritmética em operações/byte e `EE_transfer` em operações/byte/joule, mas multiplica ambos para compará-los com eficiência em operações/joule. O produto tem unidade operações²/(byte²·joule). Para o produto pretendido ter unidade operações/joule, o fator de transferência precisaria ter unidade byte/joule. Além disso, operações/watt e operações/joule não são equivalentes sem taxa temporal. O teto deve ser apresentado como limite sob hipóteses específicas; energia de computação e transferência, quando ambas incorridas, não desaparece ao tomar um mínimo.

10. **Escala de Dennard conta frequência duas vezes — linhas 8264–8294, P150.** A própria tabela fornece `C -> C/S`, `V -> V/S`, `f -> S*f`. Substituição em `P ∝ C*V²*f` dá `P -> P/S²`, mas a tabela rotula potência por transistor como `1/S³` e, no passo seguinte, multiplica novamente por frequência. `1/S³` corresponderia à energia capacitiva por comutação nesse modelo ideal. A distinção entre potência e energia corrige a inconsistência sem inferir comportamento de um processo moderno real.

11. **Função angular do radar perde quadrante — linhas 9500–9505, P172.L034–L038.** A fórmula usa `arctan(p_y/p_x)`. As posições `(1,1)` e `(−1,−1)` dão a mesma razão e o mesmo ângulo, embora sejam direções opostas; em `p_x=0` há divisão por zero. Um contrato de azimute precisa de quadrante, convenção de `atan2`, embrulho angular e tratamento do alcance nulo. A fórmula de Doppler radial também divide pelo alcance.

12. **Distribuição de ruído tem forma incompatível — linhas 9477–9489, P172.L014–L024.** A fonte chama `G` de matriz, mas a define como soma de dois vetores de cinco entradas já multiplicados por ruídos escalares. Depois usa `G * diag(sigma_a², sigma_yaw²) * G^T`, que requer matriz 5×2. É necessário distinguir a matriz que distribui o ruído do vetor de ruído realizado. A falta pode ser de extração; não completar silenciosamente.

13. **A própria compilação contradiz sua continuidade anterior — linhas 10761–10770, P195.L001–L008.** Aqui aparecem `dn/dt=div(Jn)/q−(Rn−Gn)` e `dp/dt=−div(Jp)/q−(Rp−Gp)`, consistentes com a criação homogênea de pares e diferentes das expressões em P027. Isso permite registrar um conflito interno explícito, sem votar por frequência de repetição nem afirmar uma validação do RAP1.

14. **Comprimento característico GAAFET tem unidade errada — linhas 10814–10818, P196.L008–L011, com unidades em 10988–10997.** A expressão é `lambda=sqrt[(epsilon_Si*T_NS²/(12*epsilon_ox))*t_ox]`. A razão de permissividades é adimensional; sob a raiz resta comprimento³. O resultado é `m^(3/2)`, embora `lambda` seja definido em metros. Não há uma correção única recuperável somente dessa expressão.

15. **Potencial mínimo GAAFET contém uma identidade que apaga o efeito — linhas 10824–10829, P196.L017–L021.** A razão entre cossenos hiperbólicos possui o mesmo argumento no numerador e denominador. Para argumentos finitos, ela vale 1 e o fator `(1−razão)` vale zero. Assim, a expressão inteira reduz-se a `phi_min=phi_s`, independentemente de dopagem, espessura e comprimento. É um sinal concreto para retornar ao original; não uma nova lei física.

16. **Densidade quântica não fecha com a normalização declarada — linhas 10865–10869 e 11019–11022, P197/P199.** Com a função de onda de duas coordenadas declarada em `m⁻¹`, seu módulo quadrático tem unidade `m⁻²`. O prefator `m_DOS*kT/hbar²` também tem unidade `m⁻²`, produzindo `m⁻⁴`, enquanto `n` é concentração `m⁻³`. A dimensionalidade livre/confinada e a densidade de estados precisam ser reconciliadas na fonte.

17. **Constante de propagação com unidade contraditória — linhas 11842 e 11847–11878, P215.** A expressão do telégrafo usa R, L, G, C por metro e decompõe `gamma=alpha+j*beta`; alpha é Np/m e beta rad/m. Portanto gamma é por metro, mas a tabela o chama de adimensional. Essa distinção importa ao formar o fator de propagação com distância.

18. **Resistência AC perde resistividade e fator 2 — linhas 12123 e 12165, P220–221; repetido em 12630/12674.** O texto escreve `R_DC=rho*h/(pi*r²)` e depois `R_AC≈R_DC*r/(2*delta)=h/(pi*r*delta)`. A substituição algébrica resulta em `rho*h/(2*pi*r*delta)`. A última expressão impressa tem unidade `1/m`, não ohm. Vale apenas dentro do regime aproximado de efeito pelicular que a própria fonte declara; fora dele não há autorização para extrapolar.

19. **Objetivo de perda de inserção aponta na direção errada — linhas 12235–12264 e 12450, P223/P226.** A compilação busca o menor custo e define custo `20*log10(|S21|)`. Para uma transmissão de magnitude 1, o custo é 0; para magnitude 0,1, é −20 dB. Minimizar esse custo prefere a transmissão mais atenuada. O fitness `1/custo` também fica singular em 0 e pode ser negativo para seleção tipo roleta. É necessário escolher explicitamente entre maximizar transmissão em dB ou minimizar perda positiva, com domínio e tratamento dos limites.

20. **Exemplo HBM tem erro aritmético e mudança de unidade — linhas 12502–12511, P227.L006–L013; repetido em 12979–12988, P236.** A operação impressa `8*128*6,4/8` resulta em **819,2 GB/s**, não 1024 GB/s. Na continuação, `BW_Total` muda de bytes/s para bits/s para calcular energia por bit; a conversão precisa ser explícita. Trata-se da avaliação dos números do exemplo, não de uma medição de largura de banda RAP1 ou HBM.

### Limitações adicionais que a cobertura completa tornou visíveis

- **Leitura completa não significa extração completa.** P169 e P170 listam as cinco equações de KF/EKF, mas várias terminam em fragmentos como `P_{k` ou `xhat_{k`; P171 tem perdas semelhantes em sigma points e covariâncias. P228.L012 e P235.L017–L018 ainda dizem que seções serão preenchidas. Isso é uma lacuna do próprio corpus, apesar de toda linha existente ter sido lida.
- **Versões de quantização:** P132 restringe `M=2^(−n)*M0` a `n>=0` e `M0∈[0,5,1)`, o que cobre somente `0<M<1`. A definição anterior `M=S1*S2/S3` não impõe essa restrição. Declarar domínio ou permitir expoente de outro sinal. Arredondamento, saturação e largura do acumulador também precisam de contrato antes de transformar uma igualdade ideal em inteiro implementável.
- **Formas de tensores:** Q/K/V de uma cabeça e entradas da atenção multi-head usam o mesmo nome com dimensões diferentes em P143–144. O gradiente da atenção em P149 alterna tensor e matriz sem explicitar contrações; a Jacobiana softmax por linha precisa distinguir derivada na mesma linha e em linhas independentes. Não copiar a notação diretamente para código.
- **Tempo de um array sistólico:** `2N−1` em P139 não é latência universal para qualquer multiplicação NxN. O próprio segmento P185 inclui utilização e latência de pipeline/E/S. Registrar qual saída fica pronta, tamanho do array, forma das matrizes, carregamento/drenagem e definição de um ciclo.
- **Modelos de detecção são históricos e específicos.** O bloco YOLO/SSD mistura versões e apresenta inferências sobre perdas. A passagem P158.L035–L036 sobre perdas IoU desde YOLOv2 necessita confronto com cada publicação. Os FPS de P162 referem-se a um hardware e versão relatados, não ao RAP1, DJI ou GPT.2031. Pontuação de caixa, identidade de pessoa, estabilidade de acompanhamento e probabilidade de ação segura são grandezas diferentes.
- **RSS exige fonte primária e sinais definidos.** A fórmula de resposta em P190.L002 usa `a1<=a_min,brake` com desaceleração descrita como magnitude positiva antes; isso admite aceleração positiva e não garante frenagem. O intervalo de reação, o período posterior e a distância não negativa precisam ser recuperados do artigo RSS original. Uma inequação genérica não autoriza atuação física.
- **Fontes de hardware concorrente:** Waymo, Tesla FSD/HW3 e EyeQ são corpora de comparação. Os dados relativos à empresa Tesla não integram o caderno de fontes originais de Nikola Tesla. A descrição genérica de EMMA em P176–179 precisa ser comparada com arXiv:2410.23262 antes de atribuir a ela uma função de perda específica.
- **HBM precisa de geração e significado de sigla.** A afirmação conjunta de oito canais de 128 bits para HBM1/2/2E/3 em P226 precisa de confronto com documentação por geração. A referência `HBM tester waveforms, equivalent circuits, and socket capacitance` em P218.L017 deve ser conferida quanto ao significado de HBM; pode tratar de Human Body Model em ESD, não de High Bandwidth Memory. Essa é uma suspeita bibliográfica, ainda não verificada.
- **Térmica e interconexão:** a topologia das resistências em P209 e P222 precisa distinguir caminhos em série, paralelos, dissipação por camada e referência térmica. A soma de resistências não vale para qualquer empilhamento. Comparação de impedância complexa em P216 requer magnitude/espectro definido. As aproximações microstrip/TSV e `cosh^(-1)` exigem domínio e convenção inequívoca de função inversa ou recíproca.
- **Métrica de densidade:** 171,3 MTr/mm² e 137,6 MTr/mm² aparecem em contextos diferentes; não é legítimo tratá-las como medida homogênea sem conhecer biblioteca de células, mistura lógica/memória, métricas e origem. A densidade de células de um processo não fornece a contagem de transistores de um RAP1.

## O que foi de fato acrescentado nesta passada

Foi concluída a leitura integral de uma versão de conteúdo antes pendente, com identificação de conflitos, erros algébricos/dimensionais e lacunas de extração verificáveis no próprio arquivo. **Não surgiu evidência instrumental nova do RAP1.** O avanço útil para a roupagem é um conjunto concreto de condições de admissibilidade e de casos que invalidam uma transferência de fórmula antes de seu uso.

Os próximos confrontos devem recuperar os originais dos achados que afetariam controle, estado, energia ou confiabilidade. A prioridade sugerida é: continuidade/Poisson; grade de profundidade e observação angular; torque/RSS; PMHF; GRPO/KL; contabilidade de operações, bytes, energia e latência. Depois, retornar aos modelos físicos mais específicos de TSV/GAAFET com sua geometria, regime e fontes primárias.
