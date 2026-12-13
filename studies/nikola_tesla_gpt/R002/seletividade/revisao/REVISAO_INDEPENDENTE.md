# Tesla R002 — revisão independente do modelo de coincidência

## Conclusão

**As fórmulas marginal e conjunta estão corretas para o modelo declarado.** A enumeração independente dos oito estados C/I_A/I_B confirmou os oito conjuntos de parâmetros publicados: **64 estados ponderados com frações exatas**, com 67 conferências pontuais aprovadas. Essas conferências não são 67 experiências independentes.

A comparação inclui tanto ausência quanto presença de sinal. O código e o JSON identificam o estudo como sintético, sem reprodução de aparelho histórico, calibração física ou validação literal de uma fórmula histórica de Tesla.

## Oráculo exato

O modelo usa C, I_A e I_B independentes, com probabilidades c, r e r. As saídas são A = C ou I_A e B = C ou I_B. Para cada estado, o oráculo multiplicou as três probabilidades correspondentes e somou as massas que ativam A, B ou ambos. Não importou nem executou o programa do produtor.

A condição marginal é:

\[
P(A)=P(B)=c+(1-c)r=p,
\qquad r=\frac{p-c}{1-c}.
\]

A coincidência resulta de dois eventos disjuntos: C ativo, ou C inativo com ambos os detectores independentes ativos:

\[
P(A\cap B)=c+(1-c)r^2
=c+\frac{(p-c)^2}{1-c}.
\]

A soma dos oito estados foi exatamente 1 em cada condição. As marginais foram exatamente p e a conjunta coincidiu com todas as frações registradas no JSON.

Para θ = 0, c = 0: a conjunta é p². Para θ = 1, c = p e r = 0: A = B = C e a conjunta é p. Esses extremos foram confirmados para p = 0,01 e p = 0,9. O segundo extremo também apresenta igualdade das três contagens agregadas no JSON; os CSVs completos não foram reprocessados por este revisor.

## Ausência e presença de sinal

| θ | Coincidência falsa, p = 0,01 | Coincidência detectada com sinal, p = 0,9 |
|---:|---:|---:|
| 0 | 0,010000% | 81,000000% |
| 0,2 | 0,206413% | 81,219512% |
| 0,5 | 0,502513% | 81,818182% |
| 1 | 1,000000% | 90,000000% |

Um detector isolado, pelos parâmetros escolhidos, tem 1% de ativação falsa e 90% de detecção. No extremo independente, exigir coincidência reduz a ativação falsa para 0,01%, mas também reduz a detecção para 81%. No extremo inteiramente comum, a coincidência reproduz o comportamento de um único detector. Assim, o código não avalia apenas a redução de falsos acionamentos: também mostra o custo de perder detecções.

Essas probabilidades são condicionais às duas classes sintéticas. Não permitem calcular valor preditivo de um alarme sem prevalência e demais condições de uso. Também não constituem uma curva ROC medida: variar θ altera a dependência assumida entre canais, sem representar necessariamente uma mudança de limiar num detector físico.

## Interpretação de θ

θ é definido por c = θp; **não é o coeficiente de correlação entre A e B**. Para os p não degenerados do estudo:

\[
\rho_{AB}=\frac{P(A\cap B)-p^2}{p(1-p)}
=\frac{\theta(1-p)}{1-\theta p}.
\]

Por exemplo, θ = 0,5 produz correlação 99/199 na classe sem sinal, mas 1/11 na classe com sinal. Usar o mesmo θ nas duas classes não estabelece a mesma correlação física em ambas. O modelo representa apenas ativação comum positiva; a enumeração confirmou o limite mais informativo p² ≤ P(A∩B) ≤ p.

## Limites e observação editorial

A independência entre janelas e entre os geradores latentes é uma premissa. Ela justifica a forma binomial usada para o desvio das contagens sob esse modelo, mas não foi medida em receptores reais. Não há ondas, espectro, fase, dinâmica, acoplamento eletromagnético ou circuito de Tesla representados. A contribuição é tornar uma pergunta sobre origem comum e seletividade quantitativamente explícita.

Há um pequeno desalinhamento na mensagem de erro de `probabilities`: o texto exige p < 1, enquanto a condição programada permite p = 1 quando c < 1. Isso não afeta nenhum cenário publicado, que usa p = 0,01 ou 0,9; é uma questão de precisão da descrição do domínio, não falha algébrica nos resultados.

## Proveniência e entrega

- Código lido integralmente, SHA-256: `f220f72064975bc9443531d856337246ab926e7961750dc2e7e4a8fb72ec01f9`.
- JSON lido integralmente, SHA-256: `e384dea2772814c3236a3eb4be9187cfc70c96bb0cc92e3248dc7136486f1975`.
- Oráculo: `oraculo_8_estados.py`; resultados exatos e os 64 estados: `ORACULO_RESULTADOS.json`.
- Foram regeneradas **zero linhas** de Monte Carlo. Não houve conferência integral dos 800 mil registros nem dos hashes de seus CSVs; as contagens observadas permanecem resultados declarados do produtor.
- Nenhum código do produtor foi alterado, nenhum programa histórico executado e nenhuma publicação realizada.
