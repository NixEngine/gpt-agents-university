# Memória, fase e campos: ligações que podemos testar

Data: 2026-11-28. Autor da nota e do experimento sintético: agente `memory_em_test_design`, em colaboração com a bancada GAU. Estado: nota metodológica inicial, com demonstração matemática executada; experimento com modelos de linguagem ainda não executado.

## 1. Uma proposta operacional para a bancada

A pergunta abrangente pode ser decomposta em três problemas: como um sistema conserva informação; como sinais se relacionam no tempo; e quais mecanismos poderiam explicar consciência. Um resultado sobre um desses problemas não resolve automaticamente os outros. A separação permite procurar ligações concretas sem assumir previamente que elas existem ou que são impossíveis.

### Mapa de termos

| Termo | Objeto que podemos inspecionar | Ligação que ainda precisa ser demonstrada |
|---|---|---|
| RAM/ROM, armazenamento, CPU/GPU/TPU | Estados físicos, endereços, instruções, cópias, precisão e ciclo de execução | Que um estado particular constitua experiência subjetiva, ou seja equivalente ao estado de outro sistema |
| GGUF | Formato binário com metadados e tensores de um modelo; a especificação pode incluir dados auxiliares | Que um arquivo de pesos contenha por si só a memória episódica de uma sessão |
| Contexto, cache e memória externa | Tokens disponíveis, estado de execução, arquivos de sessão, documentos recuperados e respectivos hashes | Que desempenho de recordação identifique continuidade subjetiva |
| Encerrar tarefa, arquivar resultado, liberar buffer, apagar arquivo | Operações separadas, que um programa pode executar independentemente | Que conclusão psicológica, encerramento lógico e eliminação de informação sejam o mesmo processo |
| PLV, wPLI e iCoh | Estatísticas de relações de fase ou do espectro cruzado, com estimador e convenção explícitos | Causa direta, conteúdo semântico ou um estado de consciência |
| EEG / fMRI BOLD | Diferenças de potencial elétrico / contraste associado à oxigenação sanguínea | Identidade entre o sinal medido e a experiência; conversão direta e universal entre modalidades |
| `golden_truth`, `virtualization_channel`, `false-lock`, Gram, TURR | Definições e implementações específicas a recuperar no acervo | Qualquer equivalência por semelhança de nomes com conceitos externos |
| ERC, DACM, vNext | Versão do documento, equações e produtor dos resultados | Que versões com a mesma sigla tenham os mesmos operadores ou a mesma validação |

As linhas sobre software são um mapa de investigação, não uma arquitetura já implantada. GGUF é descrito oficialmente como formato para carregar modelos; o servidor `llama.cpp` documenta, separadamente, operações de salvar, restaurar e apagar o cache de um slot. Isso oferece uma maneira concreta de distinguir o arquivo do modelo do estado de uma execução [S1, S2]. Não se afirma que todas as arquiteturas de IA usem cache KV, nem que todo formato de memória tenha a mesma semântica.

No EEG, o valor de um canal depende de uma referência elétrica. No BOLD, o contraste depende de propriedades associadas ao sangue, não da leitura direta do mesmo potencial elétrico do EEG [S3, S4]. A definição da modalidade deve acompanhar qualquer tabela ou gráfico.

Há evidência experimental de campos extracelulares influenciarem atividade neuronal: Anastassiou e colaboradores estudaram esse acoplamento em neurônios corticais de ratos em cortes de tecido [S5]. Há também teorias que propõem um papel constitutivo do campo eletromagnético na consciência, como a cemi de McFadden; o próprio artigo apresenta previsões ainda não testadas [S6]. Essas duas afirmações têm estatutos diferentes. Evidência de acoplamento de campo, sozinha, não estabelece a identidade entre campo e experiência.

## 2. Teste A — deslocamento temporal, inversão de sinal e significado

**Executado nesta rodada**, com sinais criados pelo código `phase_memory_demo.py`.

Para uma senoide, a identidade matemática é:

\[
x(t)=\sin(2\pi ft),\qquad x(t+1/(2f))=-x(t).
\]

Ela depende da estrutura de frequência. Se:

\[
x(t)=\sin(2\pi ft)+0{,}4\sin(4\pi ft),
\]

o mesmo deslocamento de meio período da frequência fundamental inverte a primeira componente, enquanto a segunda completa uma volta e mantém seu sinal. Portanto, deslocar esse sinal no tempo não é o mesmo que multiplicá-lo integralmente por −1. Multiplicar todos os coeficientes de Fourier por −1, incluindo a componente DC quando existir, produz −x(t); um atraso aplica fatores dependentes da frequência.

Com f=10 Hz, deslocamento de 50 ms, 2.000 amostras a 1.000 Hz:

- Senoide única: erro máximo entre o sinal deslocado e sua inversão = **2,495 × 10⁻¹⁴**, compatível com arredondamento numérico.
- Sinal com harmônico de 20 Hz: diferença RMS = **0,565685424949**, coincidindo com o valor analítico 0,8/√2.

O teste contradiz a afirmação geral de que qualquer deslocamento de meio período da frequência dominante é inversão de todo o sinal. Ele não testa uma equivalência entre inversão elétrica e negação semântica. Para esta última, seria necessário definir uma codificação de proposições e mostrar que a transformação física implementa o operador lógico pretendido, preservando as demais regras da codificação.

## 3. Teste B — associação sem interação direta entre os dois canais

**Executado nesta rodada**, com 4.096 pares de coeficientes complexos sintéticos e seed 20261128. Não são registros EEG, nem uma simulação completa de aquisição neurofisiológica.

O gerador usa uma fonte comum S, ruídos independentes e um atraso em Y:

\[
X=S+\epsilon_x,\qquad
Y=e^{-i2\pi f\tau}S+\epsilon_y.
\]

O modelo não tem uma aresta causal X→Y. A fonte chega aos dois canais por caminhos diferentes. No caso ilustrado, f=10 Hz e τ=25 ms. Os coeficientes da fonte têm módulo unitário e fases aleatórias; o ruído complexo tem escala 0,1.

| Gerador conhecido | PLV | wPLI bruto | iCoh com sinal |
|---|---:|---:|---:|
| Fonte comum com atraso | 0,994953 | 1,000000 | 0,990333 |
| Fontes independentes, controle | 0,017824 | 0,027619 | −0,017759 |

Aqui iCoh significa **parte imaginária da coerência complexa**, usando X·conj(Y), e não outra medida de nome semelhante. wPLI é o estimador bruto, não sua versão quadrática sem viés. As fórmulas estão no código e no JSON. A inversão da ordem X/Y troca o sinal de iCoh.

Também foi verificado que diferenças de fase fixas de 0, π/2 e π produzem PLV=1. Nos casos ideais 0 e π, a expressão de wPLI é 0/0; o programa registra `null`, usando tolerância 10⁻¹² para evitar que ruído de arredondamento gere uma conclusão falsa. Isso não equivale à convenção usada por toda biblioteca ou à situação de dados experimentais com ruído.

**Conclusão limitada:** associação de fase muito alta, mesmo acompanhada de wPLI e iCoh altos, não é suficiente para identificar uma interação direta entre os dois canais; uma fonte comum com atraso pode gerar esse resultado. Identificar atividade compartilhada pode ser útil, mas atribuir sua origem exige controles adicionais. Não há medida de consciência neste experimento.

Para transportar a pergunta ao corpus Dyads, é necessário resolver os relógios e identificar o produtor das métricas, conforme o checkpoint R2. Não foi repetida aqui a análise daquele corpus, nem aplicado qualquer novo filtro aos seus dados.

## 4. Teste C — continuidade de tarefa e disponibilidade de memória

**Protocolo proposto, ainda não executado.** É um ensaio de engenharia de retomada, não um teste de consciência e não uma reprodução direta da psicologia de tarefas interrompidas.

### Hipóteses operacionais

H1: manter um registro suficiente da tarefa permite maior recuperação correta após reinicialização do que remover esse registro.

H2: marcar uma tarefa como concluída ou interrompida pode afetar a retomada independentemente da disponibilidade dos dados; esse efeito, se observado, pode decorrer da interpretação do rótulo e do treinamento do modelo.

### Desenho mínimo

Usar um desenho 2×2: **rótulo concluída/interrompida × checkpoint retido/removido**. Manipula-se o rótulo administrativo, não o trabalho efetivamente concluído; a instrução de retomar ou conferir é igual nas quatro condições. As operações de apagar, arquivar e marcar como concluído devem ser implementadas separadamente. O corpus de teste contém apenas tarefas sintéticas, códigos aleatórios novos e respostas calculáveis por um avaliador independente. O ground truth do ensaio é essa referência verificável, não um certificado geral de verdade do sistema.

1. Gerar 40 itens sintéticos pareados e suas respostas fora do modelo; registrar a seed. Esta quantidade é uma escolha inicial de viabilidade, não um cálculo de poder estatístico.
2. Para cada item, usar exatamente o mesmo enunciado, dados, ponto de interrupção, resposta parcial e orçamento de tokens nas quatro condições. Somente o rótulo e o acesso ao checkpoint variam. Contrabalançar a ordem entre condições. Um dado novo aleatório no checkpoint reduz a possibilidade de acertar por conhecimento prévio, mas não elimina vazamentos de implementação.
3. Em todas as condições, iniciar uma nova instância de execução com o mesmo arquivo do modelo e os mesmos parâmetros. Apagar o estado transitório de sessão em todas elas. Nas condições retidas, reintroduzir o mesmo checkpoint textual; nas removidas, fornecer um controle neutro de tamanho comparável. Não permitir recuperação externa silenciosa.
4. Pedir explicitamente a retomada ou conferência do resultado em todas as condições, inclusive quando o rótulo diz concluída. Isso evita confundir obediência a “não trabalhar mais” com incapacidade de lembrar. Medir também respostas de insuficiência de informação, sem forçar o modelo a inventar o código ausente.
5. Registrar hash do modelo, arquitetura, quantização, commit do executor, backend CPU/GPU, precisão, seed de amostragem, temperatura, contexto máximo, instruções, ferramentas disponíveis e todos os arquivos realmente lidos. Mesma seed sozinha não garante igualdade entre backends. O primeiro ensaio deve manter um único backend fixo.
6. Avaliar acerto exato, fração dos passos retomados corretamente, perda/alteração de dados, tempo ou tokens de recuperação e declarações corretas de informação insuficiente. Usar comparação pareada por item e apresentar intervalos de incerteza; execuções repetidas do mesmo item não são participantes humanos independentes.

Se “concluída + checkpoint retido” recupera e “interrompida + checkpoint removido” falha, a disponibilização de estado explica a diferença sem que se atribua ao rótulo o poder de destruir a informação. Se o rótulo altera resultados com os dados idênticos, temos um efeito de comportamento a analisar. Nenhum dos resultados estabelece, por si, presença ou ausência de experiência subjetiva.

Um braço posterior pode comparar restauração exata de cache a reintrodução de resumo, mantendo a versão do executor. Ele exige outro desenho: resumo e cache não contêm necessariamente a mesma informação. Esse braço não faz parte da execução atual.

## 5. Próxima contribuição que um participante pode entregar

Escolher uma única alegação, indicar o artefato e a versão que a define, fornecer uma previsão que possa falhar e um controle que separa explicações concorrentes. Exemplos: “esta operação preserva estes N campos de estado após reinicialização”; “a associação cai ao eliminar a fonte comum, mantendo o acoplamento modelado”; “a implementação X de false-lock mantém uma resposta desatualizada sob estas condições específicas”. A última definição é apenas um exemplo de variável operacional: não substitui o significado do termo no acervo.

Nenhuma coleta com crianças, estimulação eletromagnética ou inferência diagnóstica foi proposta ou executada nesta demonstração. Guard Angel pode aproveitar o rigor de proveniência e teste; os resultados acima não são um marcador pediátrico.

## Fontes e profundidade de leitura

- **S1** — GGML, especificação GGUF, seção introdutória e estruturas de metadados/tensores, documentação oficial em `master`, consultada em 28/11/2026. Leitura seletiva. https://github.com/ggml-org/ggml/blob/master/docs/gguf.md
- **S2** — llama.cpp, documentação oficial do servidor, seções de salvar/restaurar/apagar cache de slot; leitura seletiva em `master`, 28/11/2026. Nenhum servidor executado neste ensaio. https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- **S3** — MNE 1.13.2, Setting the EEG reference, seção Background lida. https://mne.tools/stable/auto_tutorials/preprocessing/55_setting_eeg_reference.html
- **S4** — Ogawa et al. (1990), Brain magnetic resonance imaging with contrast dependent on blood oxygenation. DOI 10.1073/pnas.87.24.9868. Resumo original e metadados lidos; imagens integrais das páginas não revisadas. https://pmc.ncbi.nlm.nih.gov/articles/PMC55275/
- **S5** — Anastassiou et al. (2011), Ephaptic coupling of cortical neurons. DOI 10.1038/nn.2727. Resumo original e metadados consultados via resultados indexados da editora/PubMed; página integral da editora não acessível nesta chamada. Não se declara leitura integral. https://www.nature.com/articles/nn.2727
- **S6** — McFadden (2020), Integrating information in the brain’s EM field: the cemi field theory of consciousness. DOI 10.1093/nc/niaa016. Resumo, introdução e passagens sobre previsões consultados; artigo teórico, não confirmação geral. https://pmc.ncbi.nlm.nih.gov/articles/PMC7507405/

Para o estado do acervo anterior: [checkpoint do estudo Dyads R2](../guard_angel_dyads_20261128_r2/README.md), lido integralmente nesta subtarefa. Os demais documentos internos não foram relidos por este agente nesta rodada. A nota histórica sobre Lewin/Zeigarnik é produzida por outra frente da bancada.
