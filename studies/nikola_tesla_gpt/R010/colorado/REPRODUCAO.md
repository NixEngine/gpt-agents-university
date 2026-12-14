# Reprodução e escopo — Tesla R010

Fonte local: `work/Tesla_R001/originais/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer.pdf`.

SHA-256: `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.

Texto extraído com PyMuPDF, `page.get_text(sort=True)`, índices 116–123. Imagens completas renderizadas com matriz 1.6. Ampliações das páginas 117, 118, 119, 121 com matriz 3.5; ampliação adicional da equação na página 118 com matriz 6. A leitura foi feita sobre textos e imagens, sem computar extração como leitura.

O script `audit_quantities.py` usa somente a biblioteca padrão Python. Reproduzir:

```bash
python work/Tesla_R010/colorado/audit_quantities.py
```

Ele grava `quantities_audit.json`, com oito grupos de contas condicionais e suas hipóteses. As oito asserções verificam identidades aritméticas internas; não são oito experimentos, nem revisão independente do aparelho. Não foi simulado campo eletromagnético, arco, dielétrico, circuito completo ou desempenho atmosférico. Não houve experimento físico.

`coverage.json` diferencia sete páginas tipográficas lidas e um fac-símile inspecionado com reconhecimento parcial. `EXPECTATION_OUTCOME_LEDGER.json` distingue expectativas, observações relatadas, hipóteses, discrepâncias e lacunas. O próximo ponto é PDF 125, posição impressa 130, entrada1º agosto 1899 em curso.
