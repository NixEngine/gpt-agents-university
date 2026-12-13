# R025 — revisão independente da geração de contexto

## Resultado

**Versão final: 44/44 verificações independentes aprovadas**, em 21 instâncias e 245 recibos completos. O produtor foi importado como sistema sob teste; `run_cases.py` não foi importado nem usado como oráculo.

A revisão inicial encontrou um defeito material: uma incompatibilidade de contexto já detectada não permanecia bloqueada quando o rótulo anterior era restaurado por mutação direta. O produtor corrigiu esse comportamento. A execução inicial, com 34/38 verificações e quatro falhas referentes ao mesmo defeito, permanece preservada, juntamente com 219 recibos e o código originalmente revisado.

As contagens iniciais e finais não são somadas como experimentos independentes. A versão final também acrescenta seis verificações: cinco sobre recuperação explícita e uma sobre o limite de uma mutação completamente oculta entre chamadas.

## Defeito reproduzido

Na versão inicial, a sequência independente foi:

1. Aceitar uma observação de estado e conceder a autorização lógica do modelo.
2. Receber 19 bytes de um quadro na geração 0.
3. Alterar diretamente `config` para `c2` e chamar `feed` vazio. A chamada retornava `BUFFER_CONTEXT_MISMATCH`.
4. Constatar que os 19 bytes continuavam no buffer, a base permanecia válida e a concessão continuava ativa.
5. Alterar diretamente `config` de volta para `c1`, entregar o restante do quadro na geração 0 e aplicar o comando admitido.

O resultado foi `APPLIED_IN_MODEL`, com um evento sintético aplicado. A falha não era apenas ausência de descoberta de uma mudança oculta: a incompatibilidade havia sido observada e registrada antes do retorno ao rótulo.

O código inicial revisado tem SHA-256 `98ca29bd3d2a1bce53c53096e4fdf7a02bce4770d1ec1bf7872bf227261425d2` e foi preservado como `ORIGINAL_PRODUCER_REVIEWED.py`. A revisão não modificou o produtor.

## Correção conferida

O produtor final estabelece `context_fault` ao detectar a incompatibilidade. A detecção descarta fragmentos e pendências, invalida a base, revoga a concessão e mantém o bloqueio mesmo após o retorno do rótulo.

A revisão confirmou que uma nova observação externa, isoladamente, não permite conceder autorização enquanto o bloqueio persiste. Uma chamada válida à API de mudança de contexto cria uma nova geração e libera o bloqueio, mas exige novamente uma base posterior à nova barreira e uma concessão explícita. Depois dessas etapas, um quadro novo pode ser admitido e aplicado.

SHA-256 final conferido: `60cdaafe0a640873f0bc4d8b1f46565b6e58ac25e06213c2decaba2a8748d30b`.

## Outros caminhos examinados

- Fragmento tardio da geração antiga recebido enquanto o parser já contém um prefixo da geração nova: o fragmento antigo é recusado sem destruir o prefixo novo nem envenenar o parser; a continuação correta completa o quadro.
- Tempos inválidos — `None`, booleano, número de ponto flutuante, texto, regressão e NaN — não alteram o relógio aceito, o buffer ou o estado de controle.
- Gerações ausentes, booleanas, negativas, de tipo incorreto ou divergentes são recusadas antes de alterar o buffer.
- Reconexão exige sessão inédita, cria nova geração e exige observação e concessão. Uma sessão antiga é rejeitada mesmo se os bytes declararem a geração corrente.
- Reafirmar o mesmo rótulo por meio da API cria barreira e geração novas.
- Erro de enquadramento permanece no parser até uma transição explícita, que também exige recuperação da base.

## Limites demonstrados, não corrigidos por esta extensão

**Geração é uma declaração do chamador.** Um quadro completo antigo, ainda aceitável pelas demais condições, pode entrar se o chamador o rotular falsamente como pertencente à nova geração. A revisão preserva uma execução que produz um evento nesse cenário. O token não autentica a origem dos bytes.

**Uma mutação inteiramente oculta entre chamadas não é observada.** Alterar `c1→c2→c1` diretamente, sem qualquer chamada intermediária que veja `c2`, deixa a comparação pontual sem evidência dessa excursão. O probe correspondente demonstra continuidade. A classe não intercepta todas as atribuições aos campos públicos nem oferece isolamento contra código que manipule seu estado interno.

**`receive` direto permanece fora da vinculação dos bytes à geração.** Esse caminho continua disponível conforme os requisitos. Não há sockets, atuação física, relógio externo autenticado, concorrência ou persistência da geração entre processos.

## Preservação e reexecução

`initial/` conserva resultados, recibos e o script da primeira revisão. Seu arquivo original de recibos contém NaN como valor de uma entrada inválida; `events_normalized.jsonl` oferece os mesmos registros em JSON estrito, representando esse valor como `{"nonfinite_float":"nan"}`. Nenhum recibo foi omitido. O exportador final usa essa representação desde a gravação.

`final/` contém a revisão final. Para reexecutá-la a partir da raiz do workspace:

```bash
python work/R025/context_recovery/review/probes_independent.py
```

O literal esperado para a detecção mudou de `BUFFER_CONTEXT_MISMATCH` para `BUFFER_CONTEXT_MISMATCH_LATCHED` porque o produtor passou a declarar o novo bloqueio. As quatro exigências semânticas que inicialmente falharam permaneceram: revogar concessão, exigir nova base, descartar prefixo e impedir efeito após retorno não registrado.

A revisão inicial pode ser reexecutada com seu código preservado, fornecendo o diretório de dependências e um destino separado:

```bash
PYTHONPATH=work/R025/context_recovery python work/R025/context_recovery/review/initial/probes_initial.py work/R025/context_recovery/review/ORIGINAL_PRODUCER_REVIEWED.py /tmp/context_review_initial_replay
```
