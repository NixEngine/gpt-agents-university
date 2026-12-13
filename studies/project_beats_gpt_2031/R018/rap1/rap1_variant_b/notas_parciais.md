# RAP1 variante B — notas da leitura sequencial

Fonte: documento técnico compilado; coautoria ou relação temática não comprova implementação no RAP1.

## Linhas 1–1000

- LDA: equação de Gibbs usa denominador n_··k com duas definições incompatíveis; numeradores omitem suavização α/β. Não usar como implementação.
- Homografia: p descrito 2D com matriz3×3; faltam coordenadas homogêneas/desnormalização. Última linha afim corrompida.
- Rules of the Road: min-of-K e cross-entropy são conceitos gerais, sem prova de incorporação no chip.
- FaceNet: triplet loss e embedding não demonstram detecção/identificação facial no RAP1 nem DJI; detecção de pessoa, rastreamento e identidade são capacidades diferentes.
- LFM: fórmula subtrai taxas de falha de uma razão adimensional, dimensionalmente inválida como escrita.
- PMHF: confunde probabilidade/indisponibilidade com densidade/taxa; contribuição multiponto precisa fonte primária.
- PPO: tabela define r_t(θ)=π_θ(a_t)/a_t, denominador é ação em vez de probabilidade política anterior condicionada ao estado. Clipping não garante trust region estrita.
- Recompensa -latência é monotônica inversa, mas não proporcional ao inverso da latência.
- Lévy 1/s^(1+λ) é forma de cauda, não distribuição completa normalizada por si.
- Tabela hardware: Xavier800TFLOPS/52CUDA/16TensorCores/30W sem suporte; requer revisão por fontes primárias antes de qualquer dimensionamento.

## Linhas1001–1800

- Comparativos Xeon Phi100TFLOPS/1000SIMD/100W, Mali1000MFLOPS, GPU RadeonVII12TFLOPS/150W/1280SIMD sem identificação/configuração adequada; arquitetura e números conflitantes. Na página20, 30TOPS/512CUDA/64TensorCores conflita com tabela anterior.
- Bicicleta na página21 usa termos incompatíveis e equação autorreferente de δdot; página22 apresenta ydot=v·sinψ e ψdot=(v/L)tanδ. Nenhuma das duas versões deve entrar em código sem hipótese cinemática definida.
- IDM página23 omite termo de interação -(s*/s)^2: aceleração escrita independe do líder embora distância seja definida. Crítico para qualquer interpretação de controle.
- Reamostragem página24 divide intervalo porN: com k=1..N último ponto não éte; distinguir grade semiaberta da grade fechada (N-1), conservar timestamp/aquisição original.
- Continuidade página27: sinais de geração/recombinação e divergência incompatíveis com correntes convencionais definidas. Caso homogêneo sem corrente deveria aumentar n,p comG e diminuir comR, mas equação de elétron faz contrário.
- Schrödinger página29 usa +ħ²∇²/(2m*) como termo cinético; com Laplaciano convencional é -. Forma escrita dá energia negativa ao estado livre de onda plana.

## Linhas1801–2600

- FinFET página30: define L=5nm confundindo nome do nó com comprimento físico; corrente escrita não contémVDS e prevê corrente não nula mesmoVDS=0 sob valores genéricos.
- BSIM-CMG página32: termo(Qinv/ψs)·Cox incompatível dimensionalmente com volts; não representa fórmula compacta utilizável.
- Junção pn página35: integração E tem sinais/limites incompatíveis; expressão da neutralidade deriva igualdade positiva de soma positiva nula. LarguraW coloca fator(NA+ND)/(NA·ND) fora da raiz, com unidade resultante m^(5/2), não m.
- RDD: prosa diz inverso da raiz de dopantes enquanto fórmula tem raiz direta; termos e unidades carecem revisão.
- PINN página38 residualN[û]-u contradiz página39N[û]. A perda soma grandezas com unidades diferentes sem explicitar normalização/coeficientes; residual pequeno não valida modelo físico nem cobertura.
- SID/QuadroNet página44: t_i=exp(logα+(log(β/α)+i)/K) falha endpoints: t0≠α e tK≠β. Forma log-espaçada deve satisfazer endpoints; verificar paper antes de correção.

## Linhas2601–3400

- QuadroNet: pesos por incerteza aprendida não equivalem a erro físico calibrado; escopo de soma dos termos logσ/s_t precisa parênteses.
- gLDA página49 repete Gibbs com α multiplicando contagens no denominador e numeradores sempriors; inconsistente com descrição de Dirichlet.
- Arquitetura zonal: decomposição latência=fila+transmissão+processamento+propagação útil como hipótese de instrumentação, sem provar valores doRAP1. Consolidação de ECUs pode criar domínio de causa comum e requer mapeamento de energia/rede/clock.
- Alocação torque página59: M_z=ΔT·t/2 tem unidadeN·m², masmomento exigidoN·m. Falta conversão torque/raio em força, presente na fórmula longitudinal seguinte. Não usar para controle.
- Descrição RAP1/ACM3 reitera5nm/MCM/1600 sparse INT8TOPS; dados compilados devem depender da fonte oficial já pesquisada, não das muitas repetições do mesmo documento.

## Linhas3401–4200

- PPO página62 agora traz razãoπ_nova(a|s)/π_antiga(a|s), contrastando tabela corrompida da página17.
- GRPO página63 agrega recompensa de todo grupo em única vantagem, perdendo distinção entre saídas; página68 usa vantagem por saída normalizada. Não são definições intercambiáveis.
- GRPO página67 possui mincom índice de política, troca condicionaisπ(s|a) e elevaçãoàA; KL escritoE_old[log(πnova/πold)]-1 dá-1 para políticas idênticas, violandoKL=0. Uso direto proibitivo para validação numérica.
- Vantagem normalizada tem divisão por desvio-padrão; recompensa idêntica em todo grupo exige política explícita para variânciazero.
- TOPS página69 expressãoLaTeX quebrada; fator de esparsidade não autoriza converter automaticamente sparse emdense sem padrão/medição.
- Latência propagação página73 escreveL/v_f=L·c/√εr: segunda expressão temunidade m²/s, nãotempo. Se v_f=c/√εr, entãoτ=L√εr/c sob hipótese dielétrica adequada. Documento reconhece detalhesRivLink não públicos: não inferir banda/latência/topologia.

## Linhas4201–5000

- GRPO página78 usaR/(μ+ε), contradiz prosa de padronização e pseudocódigo página80(R-μ)/(σ+ε). São comportamentos matemáticos distintos; variantes sem rastreamento não constituem implementação verificável.
- Mesmoε é usado para estabilidade1e-8 e clipping; devem ser parâmetros distintos com unidades/semântica próprias.
- INT8 affine quantization geral é aproveitável apenas comS>0/calibração/limites/arredondamento declarados; tensores constantesRmax=Rmin precisam tratamento explícito.
- Esparsidade2:4 NVIDIA está descrita, mas não comprova padrãoRAP1. ContaTOPS deve declarar seMAC=2ops e se throughput é físico ou denso-equivalente.
- TextoMCM página89 implica integraçãovertical3D; MCM não define por si topologia3D/TSVnem memóriaempilhada. Não inferir embalagemRAP1.
- CapacitânciaTSV página91:63.34·εox/l_v·ln(...) temunidadesF/m² com definições declaradas; tabela dizF. Falta fator/composição ou unidades específicas não declaradas, inválida comoescrita.

## Linhas5001–5800

- C_acoplamentoTSV página92=k1/(εox·l_v)·log(...)·(...) comk adimensionais temunidade1/F, nãoF.
- ModeloMCM latênciaOP/(f·R·C·X·Y) assume ocupação/perfeito paralelismo/definiçãoop; EDP combinaJ·s mas otimizarEDP não cumpreprazo por si. Soma deenergias não cobre leakage/alimentação/ociosos semtermos explícitos.
- Drift página100=q·D·E édimensionalmenteincompatível; página101 usaq(nμn+pμp)E. Repetição conflitante confirma necessidade fórmula canônica com convenções.
- Epipolar página103 usa pᵀFp emvezdo ponto correspondente p′; essencial página104 repete ausência deprime. F usa mesmaK apesar de declararK,K′. R=UVᵀ contradizR=UWVᵀna página105. Exigir convenção,rank2,cheirality,calibração antes dereuso.
- Fórmula estéreoZ=fB/d página106 permite inferência própria sobf,B fixos:σ_Z≈|fB/d²|σ_d. Disparidadepequena amplificaerro, útilpara contrato porcomponente; disponibilidade deimagem não garante distância utilizável. Não presume algoritmoDJI/RAP1.

## Linhas5801–6600

- Modelo de bicicleta página107–108 agora coerente com estado no eixo traseiro, plano/sem escorregamento; não transferir essas restrições a robôvoador nem caminhada.
- Ruído reset página110 apresenta1/2·kT/C como correção universal; depende do circuito/processo de reset e condições do paper. Não reduzir variância por dois sem identificar regime.
- PMHF páginas117–118:equação7 anunciada substituição de2–5 não equivaleà soma: trocaTservice porTlifetime e coeficientes(1-KIF,RF) porKIF,RF. ExemploKIF,RF=0 mantém contribuição b nas parcelas, mas versãofinal elimina. Erroalgébrico interno independente de acessoàISO.
- SPFM/LFM páginas118 diferem de versões anteriores e usam classesdiferentes; metas/certificações não derivam de fórmulas compiladas. Domínio de falhas,suposições deindependência/diagnóstico e fonte normativa devem ser explícitos.

## Linhas6601–7400

- EKF/PF modelos de estado/observação são conceitos úteis; a descrição impõeGaussiano, mas não demonstra filtrosRAP1 nemcaracterística de todosPFs.
- MPC página123 soma norma de estado e comando sem pesos; tabela declaraQ,R,P não presentes. Escolha deunidades alteraotimização; obstáculos,limitesdeatuador,prazo não constam dessa fórmulaisolada.
- Modelo lateral página124 usa sinais deα opostos à página58 mantendoF=Cα; precisa uma convenção única para não reverter resposta.
- Roofline página130 fórmulamin(Ppeak,AI·B) conceitualmenteútil; unidade escritaFLOPS/souTOPS/s duplica porsegundo. Roofline dálimites, não throughput garantido nemWCET.
- Multiplicador quantizadoM=2^-n M0 comn≥0 sócobre0<M<1; precisa declararhipóteseou permitir expoente geral. Escala/arredondamento/saturação eoverflow doacumulador não podem ficar implícitos.
- EnergyRoofline página134:EE_transfer declaradoOps/Byte/JoulemultiplicadoporAI Ops/Byte produzOps²/(Byte²J), nãoOps/J. Expressão/unidades inconsistentes. Modeloenergético completo deve somar custoMAC,memória,comunicação ebasal; EE=(ops/s)/W=ops/J.

## Linhas7401–8200

- CustoCNN MAC=Hout·Wout·KH·KW·Cin·Coutémodelo para convoluçãodensa comum; grupos/depthwise/batch precisam fatores próprios.
- Array sistólicoT=2N-1 apresentado universalmentepágina139; depende de formaarray, fluxodedados, início/fim de medição,fill/drain. NãoéWCETnemlatênciaRAP1demonstrada.
- AtençãoMHA página144 omiteQ no primeiro argumento:Attention(W_i^Q,KW_i^K,VW_i^V); tabelaW^O fornece dimensãoh×dv emvezda matriz compatível com concatenação. Erros deshape impedem implementação literal.
- Derivadaatenção página149 mistura Jacobianosmatriciais e gradientes semgradiente deperda upstream; dZ/dS=VᵀnãoéJacobiano geral de todas entradas. Custo backward≈dobro dependeoperações/arquitetura, não garantia temporal.
- EnergiaE=P·L só é exata comP média sobre mesmo intervalo; formal geral∫P(t)dt. Transição/sobreposição e carga de sustentação devem estar no intervalo medido.

## Linhas8201–9000

- Dennard página150: C~1/S,V~1/S,f~S implicaPdin~1/S²; tabela1/S³ trata energia como potência e prosa multiplicaf novamente. Não extrapolar 5nm→consumo.
- YOLOv1 perda página151 perde indicadores distintosobj/noobj e classe(c-c_hat) substitui probabilidade; página152 tenta corrigir. Alvos deconfiança/confiança geométrica devem vir dopaperverificado.
- SmoothL1 página155 usa|x|ramoexterno (descontinuidade em1); página156 traz|x|-0.5. Não escolher versão pelo título"rigoroso".
- Caixaâncora página158 descrita geral paraYOLO/SSD, mas mapeamentosdiferem. Atribuição das perdasIoU a partirdeYOLOv2 não estabelecida pela referência posteriorGIoU2019.
- DIOU:c é distânciaentrecentros página159 mas diagonal da caixa envolvente página160; primeira definição gera razão1 ou0/0 emcoincidência.
- CIoU:α=v/(1-IoU+v) requer tratamentocasoIoU=1,v=0. Boundingboxesdeáreazero devem terdomínios explícitos.
- DetecçãoYOLO/SSD e númerosFPS emGPU externa são referênciasdidáticas; não provam detectorDJI, identidade facial oulatênciaRAP1.

## Linhas9001–9800

- YOLOv3/v9: fórmulas rotuladas conceituais e fragmentosduplicados; CIoUv9 trazA,B,Cnão definidos. Nada comprova arquitetura dedetecçãoembarcada específica.
- KF/EKF páginas169–170: fórmulas dascincoetapas desapareceram/restaramx_k,P_k,K=P. Não há algoritmo completo nessas tabelas.
- UKF página171: sigma points usam(√(L+λ)P)^(1/2), resultando fator(L+λ)^(1/4), não√(L+λ). Incompatível com pesosdeclarados para reproduzir covariânciaP.
- CTRVpágina172: estado tem5componentes, transições mostradas3 e expressõesmalformadas; G4×4 e matrizσ irregular não produzemQ5×5. Exigir forma íntegra original.
- Radaratan(py/px)perdequadrante e indefinido empx=0; usar convenção comatan2/normalização angular/dominiodeρ>0 após fonteprimária. LiDARHmatrizachatada não possui2×5 compatível.
- DAREpágina173P=ΦPΦᵀ+QéLyapunovsemobservações; nãoéRiccati para filtro geral. Atualização nãopode sumir. Observabilidadepágina174 tambémmalformada; rank,detectabilidade,estabilizabilidade têm hipótesesdistintas.

## Linhas9801–10600

- RadarDopplerpágina175faltaduplopercursofD=vf/c; página176mostraΔf=2vr/λ. Configuração monostática/bistática deve ser definida; Doppleré velocidade radial, não vetortotal semgeometria/observabilidade.
- EMMApágina175: somadeN densidadesnormalizadas sempesosintegrariaN,não1; sóválidasep_i incluem pesos/partições. Perdasgenéricasnão demonstram implementaçãoWaymo.
- Sensorespágina178: acelerômetro mede forçaespecífica, velocidade éintegraçãomodelada; barômetrochamadobússolaéerro; IMU não garanteposição semcorreções. Metadadosdemodalidade precisamser exatos.
- FSDNNA fórmula9216×2GHz×2/1e12=36.864TOPS aritmeticamentecoerente; isso só verifica cálculo sobentradasdeclaradas, não hardware/consumo. A fórmula anterior10^Frequência estácorrompida.
- Pseudocódigoconvoluçãopágina187: loopc fora doloopj usasomente últimajapós inicializar todas as saídas. Lido como texto, não executado.
- RSSpágina188: rho érotuladodistância(m) eµadimensional, maspágina189 corrigetempo(s) e margem(m). Fórmulalateral soma velocidade comdistâncias; nãoéhomogênea dimensionalmente. Forma longitudinal precisa domínio, frenagempositiva e saturação inferioradequados na fonteoriginal.

## Linhas10601–11400

- RSSproperresponsepágina190 a1≤a_min,brake comdesaceleração como magnitude positiva podepermitiraceleração; intervalo deresposta/pós-resposta e sinaisprecisam definiçãooriginal.
- Continuidadepágina195 agora dá∂n=+divJn/q+G-R,∂p=-divJp/q+G-R, corrigindo implicitamentepágina27. Schrödingerpágina197agora usa termo cinético negativo, contrastandopágina29.
- λGAAFETpágina196=√(εSiTNS²/(12εox tox))temunidade√m,nãom. φmin temcosh(x)/cosh(x)=1, anula correção para todosvalores. Erroalgébricoautoevidente.
- Densidadequantizadapágina197: fator mDOS kBT/(πħ²)temm^-2; ψ declarado m^-1 na página199, |ψ|²m^-2 =>nm^-4 emvezdem^-3. Geometria/DOS/normalização conflitam.
- WKBpágina198 coloca(V-E)fora daraiz, exponentenãoadimensional; BTBT expoente careceħ/campo/carga paraunidades. Não usar asduasexpressões.
- Densidadelógicapáginas202–203: primeiraequaçãoemtrans/mm²mas rótuloMTr/mm² carecefator1e-6. SubstituiçãoCH×CPPdenominadorviramultiplicaçãoCPP/CH, perdendo unidadedeárea; constante1.4737assume1/(CH·CPP), nãoCPP/CH.

## Linhas11401–12200

- Densidadelógicapágina204agorausa1/(CH·CPP) ecálculo137.6MTr/mm²; versão203incompatível. Densidades171.3/137.6 não podemsercomparadas sembiblioteca/fintrack/métrica/layout.
- MCMpágina208distinguelateral eempilhado, contradizendo generalização3Dpágina89. Acoplamentotérmicotempropostaútil: temperatura do componente depende também de potência dos vizinhos, domínio decausacomum.
- MétricasΨnão devemautomaticamente virar resistênciatérmicaredeindependente dascondições/fluxos. Modeloempilhadoincluij=1etratadajunção1-referência novamente; precisa nó0 e caminhosdefinidos para evitar contagemdupla.
- Hammerstad/Jensen fórmulas empíricaslongas: páginas211–213têm expoentes/r(g)/q(g) incompletos; não reconstituir dadosdeRivLink por esses genéricos.
- Telégrafoγpágina215érotuladaadimensional, mascomR,L,G,C porcomprimento temunidade1/m; αNp/m,βrad/mconfirmam.
- PDN: comparaçãoZ(ω)≤Ztargetdeve definir magnitude deimpedânciacomplexa efrequênciasrelevantes. LimiteVtol/ΔIousua definição deImax requer perfilde carga. SSN/temperatura demonstram por que compartilhamentoenergia/pacote pode correlacionar fontes.

## Linhas 12201–13269 — leitura concluída

- Resistência TSV página 220 contém ρ·r²/(π·h), com unidade Ω·m²; resumo página 224 usa ρ/(π·h·r²), com unidade Ω/m²; página 230 finalmente usa ρh/(πr²), homogênea em Ω. Resumos 234/237 voltam a formas incompatíveis.
- Resistência AC igualada a h/(πrδ) omite resistividade e fator 2 em relação à própria identidade R_DC·r/(2δ). O termo direito tem unidade 1/m, não Ω.
- Inserção 20log10|S21| é transmissão assinada em dB, normalmente negativa para atenuação; minimizar esse valor favorece maior perda. Fitness=1/custo pode ser negativo ou singular em transmissão ideal; definir objetivo físico e convenção.
- HBM: cálculo 8×128×6.4/8 resulta 819.2 GB/s, não 1024 GB/s (páginas 227/236). O documento generaliza canais de todas as gerações; conferir padrão original por geração.
- E_bit=P/BW só tem J/bit se BW estiver em bits/s; fórmula anterior divide por 8 para Bytes/s. Reuso do nome BW encobre fator8.
- Referência "HBM tester waveforms" exige distinguir High Bandwidth Memory de Human Body Model em ensaios ESD; associação por sigla não comprova relação técnica.
- Resistência térmica como soma exige caminho em série; die e TSV podem representar caminhos paralelos. Nenhuma topologia HBM descrita confirma memória do RAP1.
