# RAP1 — variante A: segunda passada sequencial integral

**Resultado:** foram lidas as **13.269 linhas**, em **18 blocos contíguos**, sem lacunas e sem saída truncada. O texto original permaneceu inalterado. Esta passada terminou na última linha da página238, incluindo a linha final sem quebra.

## Identificação e significado da cobertura

- Arquivo: `11NBxklysnsZeosONQyWyat6NpFQVOJo3_rivian_autonomy_processor_1_rap1_conteudo_tecnico.md`.
- Local de origem nesta bancada: `/workspace/scratch/6cf1ec619e6f/rap1_research/`.
- Tamanho: **410.644bytes**.
- SHA256 antes e depois: `a1c7937686fbbfc1a469992050edafa12050488a71741d82962aa39623819e65`.
- Contagem:13.269 linhas lógicas e13.268 caracteres de quebra de linha; a diferença decorre da última linha sem quebra.
- Método: exposição integral ao agente em intervalos `sed` contíguos; leitura do conteúdo de cada saída. O registro foi atualizado após cada bloco observado.
- `coverage.json` registra todos os intervalos, observações por bloco e verificação de continuidade/hash.

**Cobertura de leitura não equivale a validação factual integral.** Esta é uma auditoria interna da representação compilada. Não houve nesta passada leitura de cada artigo, norma, patente e página externa citada pelo compilado. As instruções históricas, pseudocódigos e propostas de ações presentes no texto foram tratados como conteúdo; nenhum deles foi executado.

A compilação combina tópicos de visão, controle, segurança funcional, aprendizado, semicondutores, encapsulamento e memória, com repetições, marcadores de página, referências frequentemente indistintas como[11], tabelas quebradas e trechos ainda “a ser preenchido”. Portanto, um problema encontrado nesta representação **não demonstra problema no chip RAP1, nos algoritmos originais, na Rivian ou em outro fabricante**. É preciso recuperar a proveniência antes de atribuir a origem do erro.

## Achados adicionais mais úteis para integração

O arquivoCSV/JSON contém20 achados prioritários com posição no texto. A tabela seguinte resume os que podem contaminar diretamente uma decisão de projeto ou uma implementação. Os números de linha referem-se exclusivamente ao arquivo identificado pelo hash acima.

|ID|Local no arquivo|Achado verificável internamente|Efeito prático|
|---|---|---|---|
|A01|3709|A expressão log(pi_nova/pi_antiga) com termo externo −1 retorna −1 se as políticas são idênticas.|Uma divergência KL não pode ter esse valor no caso de identidade; impede aceitar esta expressão como objetivo de treinamento.|
|A02|4247–4268|Vantagem R/(mu+epsilon), texto fala em padronização por média e desvio; pseudocódigo posterior usa (R−mu)/(sigma+epsilon).|Três semânticas diferentes mudam a atualização de política; epsilon de clipping não é epsilon numérico.|
|A03|3972|L/v é igualado a L*c/sqrt(eps_r).|O primeiro membro é tempo; o último é m²/s. Não estima latência de RivLink.|
|A04|4967;5009–5041|Ctsv usa epsilon_ox/l; Cc usa 1/(epsilon_ox*l) com constantes declaradas adimensionais.|Resultam F/m² e 1/F, não F.|
|A05|5587;5603;5655–5688|Restrição perde a prima do ponto correspondente, F omite K prima e R=U*Vt conflita com as quatro soluções UWVt/UWtVt apresentadas depois.|Pode produzir pose incorreta ou dimensão incompatível ao implementar.|
|A06|6495–6530|A fórmula anunciada como substituição das parcelas anteriores muda T_service para T_lifetime e coeficientes.|A derivação não segue das próprias premissas; não é evidência normativa de segurança.|
|A07|7377–7381|AI [Ops/Byte] multiplica EE_transfer definido Ops/Byte/Joule.|O produto tem Ops²/(Byte²*J), não Ops/J; Ops/W e Ops/J também não são intercambiáveis.|
|A08|7791–7835|Uma cabeça recebe Wq em vez de QWq; dimensão de Wo aparece h×dv.|A expressão não representa a projeção de consulta e saída descrita.|
|A09|8198–8259|A tabela declara C~1/S, V~1/S, f~S e potência~1/S³.|A própria relação P~CV²f fornece 1/S²; o texto conta frequência novamente depois.|
|A10|9370–9578;9600–9784|Tabelas de filtro perdem lados direitos; CTRV declara estado5D e imprime transições3D; G e Q têm formas incompatíveis; H LiDAR vira vetor9elementos.|A compilação não é implementação reproduzível do estimador.|
|A11|9557;9686;9758|Sigma points têm raiz adicional; radar usa arctan(y/x); a suposta DARE só contém Phi*P*Phit+Q.|Escala de sigma points muda; perde-se quadrante; falta o termo de atualização por medição na equação estacionária de filtro.|
|A12|10475–10617|Distância lateral soma velocidades com distâncias; rho é distância em uma tabela e tempo em outra; proper-response a<=a_min_brake não explicita sinal/regime.|Uma regra de frenagem derivada literalmente pode aceitar comportamento incorreto.|
|A13|10937;10949|Lambda calculado tem unidade sqrt(m); em phi_min o cosh do numerador é igual ao denominador.|O comprimento característico não é comprimento; o termo corretivo de potencial zera identicamente.|
|A14|11365–11422|Derivação multiplica CPP fora do denominador; cálculo numérico posterior divide por CH*CPP.|A fórmula intermediária tem unidade errada e não deriva a densidade calculada.|
|A15|12391;12575;12843;13038;13210|Há rho/(pi*h)*r², rho/(pi*h*r²), rho*h/(pi*r²) e rho/h*pi*r².|As versões não são equivalentes; somente rho*h/área tem as dimensões da resistência de condutor uniforme no modelo descrito.|
|A16|12426;12876|Rdc*r/(2delta) é igualado a h/(pi*r*delta).|O membro direito tem unidade1/m e omite resistividade; substituindo o Rdc uniforme da própria fonte resulta rho*h/(2*pi*r*delta).|
|A17|12489–12506;12933–12965|O texto minimiza20log10(abs(S21)) e usa fitness1/custo.|Para transmissão passiva menor que1, o valor é negativo; minimizar favorece maior atenuação e o recíproco pode ser negativo ou singular.|
|A18|12706;13137|A expressão(8*128*6.4)/8 é anunciada como1024GB/s.|A expressão impressa resulta819.2GB/s; erro de25% frente ao resultado correto da conta.|
|A19|12555–12560;12706–12715;13137–13148|BW aparece emBytes/s na largura de banda e em bits/s ao calcular energia/bit.|Reutilizar o número sem conversão causa fator8 no custo energético.|
|A20|939–946;~1000|Xavier é listado com800TFLOPS,16Tensor e52CUDA; seção seguinte apresenta outros valores incompatíveis.|Tabela não serve como base de dimensionamento nem comparação comRAP1.|

## Por que alguns desses achados são conclusivos sem reconstruir a fonte

A prova mais curta é testar uma propriedade que a própria expressão deveria conservar. No casoA01, se as políticas são iguais, a razão é1 e o logaritmo é0; o termo externo−1 produz−1. A expressão impressa não satisfaz a identidade básica esperada paraKL. Isso permite rejeitar a expressão comoKL sem afirmar qual foi a fórmula original perdida.

O mesmo raciocínio vale para unidades. No casoA03, comprimento dividido por velocidade é tempo; comprimento multiplicado por velocidade não é. EmA04 eA16, expressões declaradas emFarads ouOhms terminam com outras dimensões. EmA13, o quociente de permissividades é adimensional e Tns²/tox tem dimensão de comprimento; tirar a raiz produz raiz de comprimento. A decisão correta é retirar a expressão do conjunto utilizável até restaurar a fonte, mantendo o texto bruto.

A18 é uma correção aritmética independente de qualquer escolha de arquiteturaHBM:1024bits multiplicados por6,4Gbit/s por pino, divididos por8bits/Byte, fornecem819,2GB/s. Isso não valida a descrição de canaisHBM3 no compilado, nem demonstra qual memória existe noRAP1. A arquitetura de canais, a taxa por pino e o número de stacks continuam exigindo documentação específica.

A17 mostra uma falha de direção do objetivo. Se abs(S21)=0,9,20log10(abs(S21)) é aproximadamente−0,915dB; se abs(S21)=0,1, é−20dB. Minimizar o valor assinado seleciona a segunda transmissão, embora seja menor. Um otimizador pode cumprir perfeitamente a fórmula e piorar o objetivo físico pretendido. O compilado deve explicitar se usa ganho de transmissão negativo ou perda positiva.

## Outros pontos preservados no diário de leitura

O diário por bloco registra, sem multiplicar ocorrências repetidas, problemas adicionais: pseudocontagensLDA ausentes e símbolos definidos de modo conflitante; modeloIDM sem termo de interação; momento de guinada por torque de roda sem divisão pelo raio; fórmulas deSchrödinger, depleçãopn e PINN contraditórias; interpolaçãoSID de profundidade quebrada; esparsidade2:4 tratada como aceleração universal; escala de quantização sem caso degenerado; fator2Doppler ausente em uma ocorrência e presente em outra; SmoothL1 com ramo descontínuo seguido de versão corrigida; c deDIoU definido de duas formas; tabelas de sensores confundindo barômetro com bússola; e placeholders que contradizem rótulos de exaustividade.

Essas observações têm graus diferentes de certeza. Aritmética, álgebra, dimensionalidade, formas matriciais e contradições entre duas ocorrências podem ser auditadas localmente. Autoria, cronologia, especificações de produtos, compatibilidade com normas e uso de um algoritmo por determinado fabricante precisam de confirmação primária. As anotações não promovem estas últimas a erros demonstrados quando somente uma suspeita foi identificada.

## Consequências propostas para a roupagemGPT.2031

Esta passada sustenta refinamentos do processo de admissão de conhecimento, sem validar uma transferência automática entre drone, veículo e agente:

1. **Preservar o bruto e registrar uma representação derivada.** Uma correção deve ter vínculo com arquivo/hash/linha, versão da fonte original e justificativa. A última repetição do texto não ganha preferência automática.
2. **Verificar integridade antes de confiança.** Fórmula sem lado direito, operador, dimensão ou variável definida deve receber estado incompleto. Uma nota alta de confiança não restaura o conteúdo perdido.
3. **Separar observação, interpretação e uso.** “O compilado diz”, “a fonte primária documenta”, “a álgebra implica” e “o ensaio mediu” são classes diferentes de evidência.
4. **Validar invariantes ligados ao domínio.** KL na identidade; dimensões de matrizes; matriz de covariância simétrica e semidefinida positiva; unidade do atraso; energia por bit versusByte; comportamento do objetivo em casos melhores/piores.
5. **Registrar contexto de cada métrica.** TOPS requer precisão, densidade/esparsidade, convençãoMAC, escopo chip/placa, frequência e operação elegível. Pico aritmético não é latência de ponta a ponta.
6. **Manter operações de controle fora de fórmulas em quarentena.** A seçãoRSS/CTRV exemplifica por que perda de um sinal ou coluna pode alterar o comportamento físico. A regra vale para qualquer mecanismo que possa converter conclusão em ação.
7. **Tratar requisitos dependentes como grafo de evidência.** Quando uma fórmula-base é rejeitada, conclusões que dependem dela devem perder validade de modo rastreável, mesmo se o texto derivado continuar bem escrito.

Não foram criados novos testes de software nesta passada e não foram executados algoritmos do documento. Os exemplos acima são verificações analíticas do texto e sugestões para o contrato de integração; a bancadaR018 e seus ensaios pertencem à consolidação do agente principal.

## Cobertura contígua

1–240; 241–900; 901–1700; 1701–2500; 2501–3300; 3301–4100; 4101–4900; 4901–5700; 5701–6500; 6501–7300; 7301–8100; 8101–8900; 8901–9700; 9701–10500; 10501–11300; 11301–12100; 12101–12900; 12901–13269.

Concluído:100% das linhas do arquivo local identificado. Pendências distintas da leitura: recuperação de fórmulas corrompidas a partir das fontes originais; confirmação de especificações/atribuições externas; eventual correção editorial em nova versão. Nenhuma dessas pendências altera a cobertura de leitura declarada.
