# R024 — observadores assíncronos: requisitos anteriores à execução

Data: 13 de dezembro de 2026. Continuação do modelo sintético R023, sem atribuição a animais, sensores físicos, Gödel ou existência extraterrestre.

1. Enumerar os 16 estados iniciais X=(a,b,c,d), com bits binários. O alvo de todas as inferências é o estado na época inteira t=2. Não estimar probabilidades a partir dessas contagens.
2. Usar uma dinâmica declarada F(a,b,c,d)=(1−a,1−b,c,d), e um controle estacionário. Conservar as três épocas t=0,1,2 em cada trajetória.
3. No cenário assíncrono principal, A mede a em t=0, B mede b em t=1, C mede c em t=2. Todos os registros chegam em t=2. Aquisição e chegada serão campos distintos. d não é observado.
4. Comparar a leitura ingênua de todos os valores como se fossem adquiridos em t=2 com a reconstrução por dinâmica conhecida e tempos corretos. Conservar conjuntos completos de estados finais compatíveis, não apenas uma estimativa pontual.
5. Uma regra baseada apenas na idade de aquisição, com prazo 0 ou 1 época, deve ser avaliada separadamente da propagação temporal. Exibir tanto informação antiga utilizável sob o modelo quanto dado recente que não se torna atual por satisfazer um prazo.
6. Quando o tempo de B é conhecido apenas como {0,1}, formar a união das possibilidades. Confrontar com um carimbo incorreto que afirma t=0 quando a aquisição real foi t=1.
7. Quando a dinâmica é incerta, declarar exatamente a família considerada: (i) estacionária ou inversão de a,b em ambos os passos; (ii) qualquer máscara de inversão de a,b em cada passo, 16 sequências. Isso não representa todos os mundos ou todas as dinâmicas físicas possíveis.
8. Para uma referência invertida em B, comparar transformação conhecida, transformação errada e referência desconhecida {direta,invertida}. Incluir um registro B adquirido em t=2 para mostrar que frescor não resolve referência.
9. Preservar a verdade quando as hipóteses admitidas incluem o processo gerador. Não exigir preservação quando uma regra usa um carimbo ou referência falsos; registrar explicitamente a exclusão da verdade.
10. Conservar todos os casos e todas as avaliações de hipóteses, inclusive as incompatíveis, em CSV e JSONL. Resultados, hashes, premissas, falhas de execução e correções devem ficar disponíveis ao revisor independente.
11. Não modificar R023. Não introduzir atuação, sockets, relógio físico ou aprendizado estatístico. Congelar o código produtor antes da revisão.
