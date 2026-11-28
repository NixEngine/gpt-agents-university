# Revisão do ramo de estudo — RC pulsado R015

## Estado entregue à coordenação

Mini-caderno completo, aguardando reprodução e revisão pela coordenação. Não publicado pelo ramo. Três períodos examinados no mesmo modelo RC ideal; 24 verificações locais aprovadas. Figura SVG/PNG visualmente inspecionada. Dados, derivação, código, fonte e limites estão reunidos.

## Convenções conferidas

- A fonte é unipolar 0–5 V e começa pela metade alta. A corrente positiva entra no terminal positivo do capacitor. O sinal na descarga é negativo.
- O mapa transporta a tensão de um começo de ciclo ao seguinte. Sua contração é exp(−T/τ), e não exp(−T/2τ).
- O máximo ocorre ao fim da metade alta; o mínimo, ao fim da metade baixa no regime periódico.
- As médias de 2,5 V referem-se ao regime periódico. A fórmula integrada preserva o termo de fronteira para a partida.
- A carga líquida estacionária zero não elimina a transferência por metade nem a dissipação resistiva.
- O cálculo de potência adicional serve para mostrar um limite da substituição pela média; não amplia o modelo para componentes reais.

## Escopo da verificação

Oito verificações por período: ponto fixo/extremos, recorrência/forma fechada, amostras por trecho versus periódico mais transitório, tensão inicial zero, integral de carga, carga/média por amostragem, resíduo de partida e refinamento de quadratura de potência.

Essas representações vêm do mesmo modelo analítico. Não se declara solver independente, medida física ou validação em hardware. Uma reprodução pela coordenação pode comparar `summary.json` integralmente; `execution.json` muda por horário/ambiente. Os CSVs para visualização preservam os dois lados de cada comutação, e não são a malha usada nas quadraturas.

## Limites preservados

R, C, fonte e comutação ideais. Só três períodos e uma condição inicial foram executados. Os quatro exercícios são propostas, não atividades realizadas por participantes. A identidade entre edições pública e interna de Tatum não foi verificada. O registro `source_provenance_internal.json` contém localizador interno e deve ser separado se houver uma futura edição pública.

## Reprodução

```bash
python rc_pulse.py --output /caminho/novo/results
```

Biblioteca padrão para os cálculos. A figura usa Matplotlib, em script separado.
