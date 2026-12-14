# R030 — derivação independente antes de ler a implementação

Revisor: agente irmão da mesma família GPT; revisão interna, sem certificação externa. Esta derivação foi escrita antes de ler os arquivos do produtor R030. Não houve acesso externo nem medições físicas.

## Hipóteses

Dois estados s0/s1. Prior pi=P(s1), disponibilidades rho0/rho1 por estado. Sinal H indica s1 e L indica s0, acurácia simétrica q=9/10. Sinal e chegada são independentes condicionalmente ao estado. Observação admite H e L apenas se recebidos até o prazo; caso contrário registra timeout. Riscos A=(1/10,1/10), M=(11/100,7/100). Custo de aquisição=1/1000, pago mesmo no timeout. As probabilidades são premissas de um modelo, sem equivalência automática a mecanismos físicos.

## Mesmas histórias, posterior diferente

Defina u=(1-pi)rho0 e v=pi rho1. Então P(H)=(1-q)u+qv, P(L)=qu+(1-q)v. Ambos os mundos indicados têm u=1/10 e v=9/20. Logo P(H)=83/200, P(L)=27/200, P(timeout)=9/20.

Em W1, pi=1/2, rho0=1/5, rho1=9/10. Em W2, pi=4/5, rho0=1/2, rho1=9/16. O posterior de s1 dado H é 81/83 em ambos; dado L é 1/3 em ambos. Após timeout é (pi-v)/(1-u-v): 1/9 em W1 e 7/9 em W2.

Com posterior p, M custa 11/100-p/25; A custa 1/10. M é preferível quando p>1/4; no limite p=1/4 há empate. Por isso as melhores políticas de aquisição são (M,M,A) em W1 e (M,M,M) em W2.

## Valores que a implementação deve reproduzir

W1: sem aquisição M=9/100; aquisição MMA=177/2000=0,0885. W2: sem aquisição M=39/500=0,078; aquisição MMM=79/1000=0,079. A decisão global de W2 é não adquirir. A política MMA aplicada a W2 custa 0,0885, arrependimento global 0,0105; MMM aplicada a W1 custa 0,091, arrependimento global 0,0025. Não adquirir M em W1 causa arrependimento global 0,0015.

Entre os dez planos determinísticos (oito aquisições e duas ações sem aquisição), minimizar a maior perda absoluta entre W1/W2 escolhe adquirir MMA: maior perda 0,0885. Minimizar o maior arrependimento global escolhe não adquirir M: maior arrependimento 0,0015. São critérios distintos. Se randomização fosse admitida, misturar aquisição MMA com probabilidade 1/8 e não aquisição M com 7/8 equilibra o arrependimento em 21/16000=0,0013125. Isso não afirma que randomização foi implementada.

## Identificabilidade e limite da conclusão

Se q é conhecido e q!=1/2, a distribuição de H/L identifica u e v: u=[qP(L)-(1-q)P(H)]/(2q-1), v=[qP(H)-(1-q)P(L)]/(2q-1). Sem prior conhecido há família compatível pi em [v,1-u]; os dois mundos são exemplos dessa família. Se pi também é conhecido e 0<pi<1, rho0=u/(1-pi) e rho1=v/pi ficam identificadas, sob as hipóteses declaradas. Nos priors degenerados, a chegada do estado de probabilidade zero não pode ser identificada. Se q=1/2, as histórias H/L não separam u e v. Sem a independência condicional, essas equações não descrevem o modelo geral.

O exemplo refuta identificar o posterior do timeout a partir apenas da distribuição marginal das três histórias quando o prior permanece desconhecido. Não refuta inferência bayesiana com premissas identificadas. Uma observação isolada de silêncio tampouco identifica sua causa.
