# R026 — requisitos anteriores à implementação

Modelo sintético próprio, motivado pela proposta de Júnior sobre observadores e tempos-alvo. Nenhum custo, frequência ou capacidade representa organismo, instrumento físico ou população real.

1. Mundo com quatro bits R,P,Q,E, 16 mundos enumerados. A=P∧Q é um precursor; Y=R∧A∧E é o desfecho desfavorável na época-alvo 4. E é uma inovação que se torna disponível na época 3, antes do desfecho.
2. Emissões nas épocas 0,1,2,3. Disponibilidade: nenhum registro em 0; R em 1; A em 2; E em 3 somente no protocolo com sensor da inovação. O outro protocolo mantém E não observado.
3. Cada emissão usa um snapshot imutável contendo somente registros já disponíveis. A função de previsão não recebe o mundo verdadeiro nem seu desfecho. O resultado observado é criado e pontuado depois das emissões. Previsões antigas não são atualizadas com notícias posteriores.
4. Dois modos: probabilístico, com distribuição uniforme declarada sobre os 16 mundos e atualização exata; e somente possibilidades, sem probabilidades, entropia ou Brier atribuídos ao conjunto.
5. Enumerar todos os candidatos compatíveis e rejeitados. Produzir conjunto de possibilidades para o mesmo Y na época 4, distinguindo-o da distribuição preditiva quando esta existir.
6. Preservar um histórico sintético completo do regime R=0, com frequência de Y=1 igual a zero. Mostrar que o regime futuro R=1 admite Y=1 e tem probabilidade condicional 1/8 sob o modelo uniforme declarado. Não estimar essa probabilidade a partir da frequência passada.
7. Comparar a incerteza esperada por emissão e trajetórias individuais: alguma notícia pode aumentar a entropia no ramo observado, embora a média condicional diminua; inovação não observada pode manter ambiguidade até o horizonte próximo.
8. Brier somente para previsões probabilísticas, calculado com frações racionais e resultado posterior. Preservar todos os erros e todos os casos, sem seleção por sucesso.
9. Se incluída ação para Y=0, registrá-la como intervenção causal do(A=0) na época 3, sob a equação estrutural explícita. Manter resultados contrafactuais separados de previsões observacionais e não inferir eficácia física.
10. Custos não medidos. Contagem de avaliações de candidatos é apenas contagem de operações deste enumerador; não estabelecer lei universal entre custo e horizonte. Código, estudo, dados completos e manifesto serão preservados sem publicação remota.
