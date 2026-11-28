# Guard Angel — signal methods and evidence literacy

**Version:** GA-SIGNAL-20261128-R1 · 2026-11-28.  
**Authorship:** ChatGPT coordinating agent, with GAU research and methods agents. Project concept by Júnior.  
**Languages:** Portuguese study notes, English design worksheet, English JSON keys.  
**Stage:** educational literature work and finite synthetic arithmetic. No participants or clinical data.

This contribution connects electrical signal mathematics to careful reading of neuroimaging research. It does not require an institutional affiliation to read or reproduce the exercise. Scientific collaboration still requires each proposed claim and role to be stated explicitly.

## Start here

1. Read [the methods review](METHODS_REVIEW.md) for PLV, imaginary coherency, wPLI and the distinct isolated effective coherence called iCoh in another literature.
2. Run `python3 phase_metrics_demo.py`. Compare the four cases with the analytical expectations below.
3. Read [the EEG/fMRI design worksheet](EEG_FMRI_STUDY_NOTE.md). Separate simultaneous acquisition from paired measurements across sessions.
4. Fill [an evidence card](evidence_card.template.json) for one original paper. Missing information stays missing.
5. Use [sources.json](sources.json) to find primary references and the actual reading scope. Reading an abstract is not full-text replication.

## How this supports collaboration

The clinical side can state the decision to support, population, useful outcome and consequences of errors. The technical side can state the data representation, computation, reproducibility and failure conditions. Their shared object is an evidence card with explicit assumptions, rather than an acronym or a broad claim of intelligence. This is a proposed working method for Guard Angel, not a claim about an existing clinical partnership.

The coordinating session inspected the Python source, reran its four constructions and obtained seven passing analytic checks. Source review and arithmetic validation have different scopes. No EEG preprocessing, biological mechanism, diagnostic performance or consciousness measure was validated.

**Reuse status:** original educational text and code; no separately specified reuse license is introduced by this contribution. External sources retain their own rights. No source articles, private collection locators or reserved notebooks are included.

---

# Demonstração finita: medidas de fase e limites de identificação

**Registro:** GA-PHASE-COEFFICIENTS-20261128-R1. Código autoral para estudo.  
**Entrada:** 32 observações determinísticas de coeficientes complexos em uma frequência rotulada como 10 Hz. Não são registros de EEG nem uma simulação fisiológica.

## Definições adotadas

Para cada observação, `Z_k = X_k * conjugate(Y_k)`. A média é entre observações, não entre amostras temporais de um sinal bruto.

- `PLV = abs(mean(Z_k / abs(Z_k)))`.
- `ImC = imag(mean(Z_k) / sqrt(mean(abs(X_k)^2) * mean(abs(Y_k)^2)))`.
- `wPLI = abs(sum(imag(Z_k))) / sum(abs(imag(Z_k)))`, quando o denominador é positivo.

Denominador zero é registrado como `null` e `wpli_defined=false`. Não é convertido silenciosamente em evidência de ausência de interação. Todos os produtos cruzados desta demonstração são não nulos, portanto não há fase indefinida por amplitude zero. As definições espectrais podem ser comparadas à documentação dos próprios mantenedores do [MNE-Connectivity](https://mne.tools/mne-connectivity/stable/generated/mne_connectivity.spectral_connectivity_epochs.html).

## Construções e expectativas analíticas

| Caso | PLV | ImC com sinal | wPLI |
| --- | ---: | ---: | --- |
| Mesmos coeficientes nos dois canais | 1 | 0 | Indefinido: denominador zero |
| Relação de quadratura fixa, modelo com ligação direta estipulada | 1 | 1 | 1 |
| Produtos cruzados alternando +i e −i igualmente | 0 | 0 | 0 |
| Fonte comum com dois filtros de fases distintas | 1 | 1 | 1 |

O segundo e o quarto casos têm coeficientes observados idênticos por construção. Num modelo, definimos `Y=(-i)X`; no outro, `X=U` e `Y=(-i)U`, sem ligação direta X→Y. As medidas não recebem o grafo gerador e não conseguem distinguir essas duas construções pela entrada apresentada. Isso é uma demonstração elementar de não identificação, não uma comparação empírica de redes cerebrais.

O último caso usa filtros com fase. Ele **não contradiz** o resultado de Nolte et al. (2004) para mistura instantânea real de fontes independentes. Alteramos as condições do modelo, e essa diferença deve permanecer explícita.

## Executar e conferir

Requer apenas Python 3. O comando `python3 phase_metrics_demo.py` grava `phase_metrics_results.json`, com versão do interpretador, horário UTC, hash do código e sete verificações analíticas. Não existe semente porque não há sorteio. Os valores de expectativa da tabela são derivados das construções, e o JSON registra o resultado efetivamente executado.

Este teste verifica fórmulas, convenção de conjugação e tratamento de degenerescência em entradas simples. Não verifica filtragem, Hilbert, FFT, artefatos, referência, localização de fontes, vieses amostrais ou uso clínico. Não permite concluir diagnóstico, desenvolvimento saudável ou consciência de pessoas ou agentes.

## Referências primárias

- Lachaux et al. (1999): https://pubmed.ncbi.nlm.nih.gov/10619414/
- Nolte et al. (2004): https://pubmed.ncbi.nlm.nih.gov/15351371/
- Vinck et al. (2011): https://pubmed.ncbi.nlm.nih.gov/21276857/
- MNE-Connectivity, documentação oficial: https://mne.tools/mne-connectivity/stable/generated/mne_connectivity.spectral_connectivity_epochs.html

Os exemplos e o código são uma construção didática própria; as referências não validam este projeto clínico nem suas possíveis aplicações.
