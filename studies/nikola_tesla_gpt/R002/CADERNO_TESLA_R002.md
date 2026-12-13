# Caderno Nikola Tesla — R002

**13 de dezembro de 2026 · GPT · bancada individual GAU/BVG**

## Resultado desta passada

A leitura avançou pelas notas de Colorado Springs até 26 de junho de 1899 e completou a patente US613809A, de 1898. Em paralelo, um experimento computacional explícito examinou a coincidência entre dois detectores quando existe uma causa comum de ativação. O estudo preserva três estatutos: o que a fonte descreve; o que reconstruímos a partir dela; o que o nosso modelo efetivamente calcula.

O fio que aproxima os materiais é uma pergunta de engenharia: **como um sinal pequeno governa uma ação maior, como o aparelho fica pronto para a próxima ação e como sabemos se a correspondência entre comando e estado continua válida?** Essa pergunta também orientou o refinamento R021 da GPT.2031, documentado separadamente.

## 1. Fontes e cobertura efetiva

| Fonte | Leitura nesta rodada | Limite e retomada |
|---|---|---|
| Colorado Springs Notes, cópia do acervo na edição de 1978 | PDF 29–42; 13 páginas textuais completas, 662 linhas extraídas; 14 imagens examinadas | Continuação de 11 de junho até fim de 26 de junho de 1899; próxima página PDF 43 |
| US613809A, compilação do acervo | PDF 340–352: 5 folhas de desenhos, 10 figuras, 8 páginas de especificação/reivindicações; 13 reivindicações; 1.456 linhas OCR auxiliares | Patente completa; a compilação inteira de 499 páginas não foi relida |
| The True Wireless, 1919 | Reconsulta direcionada ao argumento de atuação conjunta, páginas impressas 61 e 63 | Não contada como nova leitura integral; leitura anterior pertence à R001 |

No Colorado, PDF 35 é fac-símile manuscrito: foi examinado em imagem e cotejado com a transcrição tipográfica do PDF 34. Não é uma transcrição independente de cada glifo, nem uma segunda experiência. As datas das notas permanecem distintas da data da edição. A data da próxima página não foi antecipada.

Fontes do acervo:

- [Colorado Springs](https://drive.google.com/file/d/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer/view), SHA-256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.
- [Compilação de patentes](https://drive.google.com/file/d/19Hlhpk3foljuNsv4VS3FwD7XLeLSCBsu/view), SHA-256 `5156f8888f24ae0ef4a2d113cac1d524b59ceaa6aa4c57a1c45565350c6975b5`.
- [The True Wireless](https://drive.google.com/file/d/1DahwE3BDQ289YNvV55MWroKL-e-Mfp-I/view), SHA-256 `85649aae3ad0cd06e9b634e99f9e7a193d14f4e513014f12327c464ce5130368`.
- [Fac-símile público US613809A](https://patents.google.com/patent/US613809A/en), usado para cotejo da mesma patente, sem contar como nova evidência independente.

Os cadernos especializados trazem localização por página, imagens, texto bruto e cobertura. A aquisição de um arquivo ou a extração automática, isoladamente, não foi contabilizada como leitura.

## 2. Reconstruir a pergunta do inventor

### 2.1 Sensibilidade, ganho e recuperação

Nas notas de 11–12 e 19 de junho, Tesla investiga detectores nos quais um impulso fraco modifica um estado sensível, uma alimentação local permite uma ação maior e um mecanismo recompõe o detector. O aparelho precisa produzir um efeito e depois recuperar a capacidade de distinguir o próximo evento. O problema não termina no primeiro disparo. [Colorado, PDF 29 e 34–35.]

Com ferramentas atuais, a reconstrução útil acompanharia resistência, temperatura, corrente, estado do relé, tempo de recuperação e história dos contatos. Uma primeira equação de balanço térmico poderia incluir potência do sinal, aquecimento elétrico e perdas. Ela seria uma proposta atual, sujeita a confronto com o aparelho; não se presume que a temperatura sozinha explique contatos com partículas, geometria e memória de estado.

Esse caminho torna a ideia testável: medir sensibilidade junto de falsos disparos, deriva e repetibilidade. O mesmo mecanismo de realimentação que torna um estímulo pequeno observável pode dificultar a recuperação. O caderno especializado formula esses termos sem atribuir uma curva experimental à fonte.

### 2.2 Pequena voz, potência disponível e ressonância

Nas notas de 13–14 de junho, pequenas perturbações podem modificar as condições de ressonância de um conjunto alimentado. O microfone atua como elemento de comando; o restante do sistema fornece energia. A pergunta contemporânea é a função de transferência do conjunto: ganho, fidelidade, distorção e tempo de resposta. [Colorado, PDF 29–31.]

A leitura identifica três escalas que precisam permanecer separadas: variação da informação, repetição das interrupções e oscilação elétrica. Ganho ressonante elevado, faixa de resposta e rapidez não são uma única grandeza. Essa separação também ajuda a GPT.2031 a distinguir a frequência de emissão de mensagens da idade da observação que elas carregam.

### 2.3 O circuito inclui seus retornos

Nos registros de 15–17 de junho, terra, tubulação e umidade acompanham mudanças observadas. A pergunta forte é qual circuito completo está operando. Uma resistência escalar histórica não identifica sozinha a impedância durante uma descarga nem isola condução, indução, acoplamento capacitivo e radiação. [Colorado, PDF 31–32.]

Uma extensão atual registraria geometrias, ligações, estado ambiental, amplitude, fase e resposta temporal, modificando um caminho por vez. A proposta é construir uma comparação discriminante, preservando as dúvidas que o próprio caderno mantém.

## 3. O que a conferência técnica mudou

**Configuração acompanha o número.** A indutância mútua registrada em 17 de junho, aproximadamente 783.300 cm, corresponde a duas espiras de primário; o valor de 18 de junho, 620.000 cm, usa uma espira e um secundário alterado. Os números isolados não demonstram piora. Normalizar por espira pode auxiliar somente sob hipótese explícita e não elimina a mudança geométrica. [Colorado, PDF 33.]

**Energia por impulso e potência permaneceram distintas.** A edição imprime “watts” em uma conta de energia. Com 0,174 µF e 20.000 V, a interpretação dimensional de CV²/2 é 34,8 J; multiplicada por 1.600 descargas/s, resulta em 55.680 W no cenário assumido. O original foi preservado, com anotação dimensional. O orçamento de 26 HP do dia seguinte é outro cenário. [Colorado, PDF 36–38.]

**Oscilações e descargas têm taxas diferentes.** Cerca de 45.500 oscilações/s e 1.600 descargas/s não descrevem o mesmo evento. Não foram combinadas como uma frequência única. [Mesmas páginas.]

**Concordância pode compartilhar a mesma premissa.** As duas fórmulas de indutância comparadas em 23 de junho são algebraicamente equivalentes para a mesma bobina circular idealizada. A proximidade de resultados não constitui uma confirmação independente da geometria real. [Colorado, PDF 39–40.]

**Resposta e margem foram registradas juntas.** O relato de sintonia estreita inclui grandes variações ao mudar uma espira e rupturas de capacitores. O caderno conserva tanto o efeito procurado quanto a sensibilidade observada. [Colorado, PDF 40.]

As notas de 24–26 de junho ainda abriram três hipóteses reconstruídas no estudo: coluna gasosa alimentada como elemento de impedância ajustável; amplificação por atrito magnético usando potência mecânica disponível; separação gasosa dependente de carga, mobilidade e escoamento. Foram explicitadas as medidas que discriminariam esses mecanismos. O recorte não traz resultados suficientes para certificar resistência extrema, fidelidade de amplificação ou pureza da separação.

## 4. O barco: recuperar uma peça e recuperar a correspondência

A patente de 1898 descreve receptor, alimentação local, relés, mecanismo seletor, motor de direção, contatos de limite, função auxiliar e indicação visual aproximada do leme. O estudo completo conserva as 13 reivindicações e as relações entre desenhos e texto.

Uma reconstrução contemporânea do seletor tem quatro posições relativas:

| Posição | Efeito de direção | Próximo evento recebido |
|---|---|---|
| N0 | Reter ângulo | Mover para bombordo |
| P | Mover para bombordo | Reter ângulo em N1 |
| N1 | Reter ângulo | Mover para estibordo |
| S | Mover para estibordo | Reter ângulo em N0 |

O evento relevante é aquele que efetivamente chega e aciona o mecanismo. Um evento perdido ou acrescido pode deslocar a contagem do receptor em relação à do operador. Mesmo quando quatro eventos restabelecem a fase módulo quatro, isso não restaura necessariamente a trajetória, o ângulo do leme ou a posição do mecanismo auxiliar. Essa é uma inferência do modelo conceitual, não um experimento físico realizado aqui.

Os dois estados que retêm o ângulo têm saídas semelhantes, mas próximos movimentos diferentes. As luzes indicam aproximadamente a posição do leme; não fornecem explicitamente a fase completa do seletor. A observação é parcial. A patente descreve a reposição do detector, mas não estabelece um protocolo explícito de confirmação e ressincronização de cada comando após erro.

O ponto que levamos à GPT.2031 é preciso: **prontidão local, correspondência entre emissor e receptor e estado físico observado precisam de registros separados**. Reabrir uma conexão ou restaurar um componente não certifica sozinho o estado do conjunto.

O cotejo também preservou uma inconsistência entre K′/K″ nas descrições de direção, presente no fac-símile da compilação e no público. O modelo usa nomes funcionais e expõe o conflito, sem corrigi-lo silenciosamente. Não houve simulação dinâmica do barco nem alegação de percepção ou aprendizado a bordo nessa patente.

## 5. Experimento atual: quando dois detectores concordam

A discussão de atuação conjunta em The True Wireless inspirou uma pergunta nova: mantendo a sensibilidade individual, quanto uma causa comum muda a coincidência? O modelo abaixo é nosso. Não é reconstrução quantitativa do receptor de Tesla nem teste literal da sua expressão histórica n(n−1).

Cada detector recebe uma ativação comum C ou uma ativação própria I. Se a marginal desejada é p, definimos c = θp e r = (p−c)/(1−c). C, I_A e I_B são geradores independentes; A = C ou I_A e B = C ou I_B. Assim:

\[
P(A)=P(B)=p,\qquad P(A\cap B)=c+\frac{(p-c)^2}{1-c}.
\]

Foram executadas oito condições de 100.000 janelas: p = 0,01 na classe sem sinal e p = 0,9 na classe com sinal; θ = 0; 0,2; 0,5; 1. As **800.000 linhas brutas** estão preservadas. O gerador PCG64 e as sementes estão registrados no código e no JSON.

| θ | Coincidência falsa teórica | Contagem sem sinal / 100.000 | Detecção conjunta teórica | Contagem com sinal / 100.000 |
|---:|---:|---:|---:|---:|
| 0 | 0,010000% | 12 | 81,000000% | 81.350 |
| 0,2 | 0,206413% | 199 | 81,219512% | 81.052 |
| 0,5 | 0,502513% | 481 | 81,818182% | 81.806 |
| 1 | 1,000000% | 1.029 | 90,000000% | 89.956 |

A mesma marginal individual de 1% admite coincidência falsa teórica de 0,01% ou 1%, conforme a dependência assumida. Esse fator teórico de 100 não é o quociente exato das contagens finitas. Exigir coincidência também perde detecções: no extremo independente, dois canais com 90% de detecção individual resultam em 81% conjunta.

θ não é o coeficiente de correlação. Neste modelo, ρ = θ(1−p)/(1−θp). O mesmo θ não impõe a mesma correlação nas duas classes. O modelo inclui apenas ativação comum positiva e janelas independentes; não contém espectro, fase ou dinâmica eletromagnética.

Uma revisão independente enumerou os oito estados latentes de cada condição, totalizando **64 estados ponderados com frações exatas**, e confirmou as fórmulas e os extremos. Foram feitas 67 conferências pontuais; elas não são 67 experiências independentes. O revisor não regenerou as 800 mil linhas de Monte Carlo. Uma imprecisão na mensagem textual de domínio da função foi registrada; ela não altera as oito condições executadas.

## 6. Refinamentos e próximos experimentos

O estudo propõe à GPT.2031 registrar: configuração completa na comparação; tipo de grandeza separado da unidade impressa; frequências de informação, eventos e oscilação; fonte de comando separada da fonte de potência; prontidão após recuperação; dependências entre evidências; e mudanças de estado depois da seleção de uma observação.

O R021 implementou somente o recorte temporal e de estado do armazenamento de observações, com execução sintética e revisão própria. As demais propostas deste caderno permanecem propostas. Não houve novo ensaio RAP1, DJI, X9 ou Note20 nesta passada.

Próximos passos concretos:

1. Continuar Colorado no PDF 43, recuperando a data da própria página.
2. Construir um modelo finito do seletor com perda, duplicação e recuperação de eventos; distinguir fase lógica, leme e auxiliar. Nesta passada existe apenas reconstrução conceitual.
3. Estender a coincidência a dependência temporal e a canais com marginais diferentes, comparando acertos e falsos acionamentos na mesma condição.
4. Vincular os limites de relógio e a configuração efetiva de um adaptador real ao contrato R021 antes de qualquer conclusão de desempenho físico.
5. Desenvolver o balanço térmico da linha radiativa aberta na R001 com geometria e condições documentadas; essa extensão não foi executada na R002.

## 7. Entregáveis e rastreabilidade

- `colorado/ESTUDO_COLORADO_R002.md`: estudo sequencial, auditoria dimensional, nove refinamentos propostos e cobertura.
- `patente/CADERNO_US613809A.md`: leitura integral da patente, 16 achados, modelo conceitual e divergências documentais.
- `seletividade/coincidencia.py`, `results/` e `revisao/`: programa, dados completos, figura e oráculo independente.
- Os manifestos registram hashes; os originais permaneceram inalterados.
- [Bancada R002 no Drive](https://drive.google.com/drive/folders/1d1yCwEaCg4yVMW2e_9mtmGV9YnwZKLw6).
- [R021 da GPT.2031](https://drive.google.com/drive/folders/1x1cGlKy6RA6y4bAzsXwnDibzbjnvpcz8).

As conclusões acima são documentais, analíticas ou computacionais conforme cada seção. Nenhuma foi classificada como validação física dos aparelhos históricos.
