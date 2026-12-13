#!/usr/bin/env python3
"""Reproduz as 48 linhas do adendo 06 sem executar a grade completa de W002.

Usa apenas a biblioteca padrao. Seleciona 36 linhas da grade existente,
calcula oito comparacoes de carga e quatro limites hipoteticos usando a
mesma funcao calculate de W002. Nao altera configuracao nem resultados.

Verificar o CSV publicado, sem escrever arquivos:
    python gerar_adaptacao_fluxo.py

Gravar uma copia e verificar igualdade byte a byte com o CSV publicado:
    python gerar_adaptacao_fluxo.py --output /tmp/adaptacao_regenerada.csv

As hipoteses e a derivacao L_otimo=2*K_passivo estao documentadas em
06_adaptacao_fluxo.md. Nao ha modelo dinamico ou parametro de inercia.
"""

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import math
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
NUMERIC_FIELDS = (
    "wind_reference_speed_m_s",
    "density_kg_m3",
    "C_drive_assumed",
    "K_loss_per_stage",
    "K_work_base",
    "K_work_total_referred_to_inlet",
    "Q_common_m3_s",
    "total_shaft_power_W",
    "electrical_gross_W",
    "auxiliary_budget_W",
    "electrical_net_W",
)
CONFIGURATIONS = {"S2", "S3", "C1_Ksum2", "C1_Ksum3"}


def compact(row, origin, note, original_case_id=""):
    return {
        "origin": origin,
        "original_case_id": original_case_id,
        "configuration": row["configuration"],
        **{field: float(row[field]) for field in NUMERIC_FIELDS},
        "note": note,
    }


def generate_rows():
    cfg = json.loads((HERE / "configuracao_w002.json").read_text(encoding="utf-8"))
    spec = importlib.util.spec_from_file_location(
        "modelo_w002_adendo", HERE / "estudo_cascata_w002.py"
    )
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    rows = []

    # Somente leitura: as 36 linhas conservam a ordem e os IDs da grade.
    with (HERE / "varredura_cascata_completa.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        for row in csv.DictReader(source):
            if (
                row["configuration"] in CONFIGURATIONS
                and float(row["wind_reference_speed_m_s"]) == 10.0
                and float(row["density_kg_m3"]) == 1.225
                and float(row["C_drive_assumed"]) == 0.6
            ):
                rows.append(compact(
                    row,
                    "existing_W002_grid",
                    "Selected existing row; no new full-grid execution",
                    row["case_id"],
                ))

    # Areas agregadas iguais: L = soma(K_work), K_passivo = entrada + saida
    # + n*K_loss. A expressao reduzida tem maximo em L = 2*K_passivo.
    # O controle unico recebe a mesma carga total da cascata correspondente.
    for n, cascade, control in ((2, "S2", "C1_Ksum2"), (3, "S3", "C1_Ksum3")):
        for k_loss in (0.5, 0.1):
            k_passive = cfg["K_entry"] + cfg["K_exit_unrecovered"] + n * k_loss
            k_work_base = 2 * k_passive / n
            note = (
                f"Cascade optimum L=2Kpassive for {cascade}; "
                "matched-load single-stage control is not necessarily its own optimum"
            )
            for name in (cascade, control):
                row, _ = model.calculate(
                    name, cfg, 10.0, 1.225, 0.6, k_loss, k_work_base
                )
                rows.append(compact(row, "analytic_loading_comparison", note))

    # Limite separado: somente perdas adicionais de estagio e auxiliares
    # zerados. Entrada/saida e rendimento permanecem os de W002.
    limit_cfg = copy.deepcopy(cfg)
    limit_cfg["supervisor_budget_W"] = 0.0
    limit_cfg["module_control_budgets_W"] = {
        module: 0.0 for module in limit_cfg["module_control_budgets_W"]
    }
    limit_note = (
        "Kentry+Kexit=2 and eta=.70 retained; "
        "only additional stage loss and auxiliaries set to zero"
    )
    for cascade, control in (("S2", "C1_Ksum2"), ("S3", "C1_Ksum3")):
        pair = []
        for name in (cascade, control):
            row, _ = model.calculate(name, limit_cfg, 10.0, 1.225, 0.6, 0.0, 1.0)
            pair.append(row)
            rows.append(compact(row, "zero_stage_loss_zero_aux_limit", limit_note))
        for field in ("Q_common_m3_s", "total_shaft_power_W", "electrical_net_W"):
            if not math.isclose(pair[0][field], pair[1][field], rel_tol=0, abs_tol=1e-12):
                raise AssertionError(f"Limite nao coincide: {cascade}/{control}, {field}")

    expected = {
        "existing_W002_grid": 36,
        "analytic_loading_comparison": 8,
        "zero_stage_loss_zero_aux_limit": 4,
    }
    if dict(Counter(row["origin"] for row in rows)) != expected:
        raise AssertionError("Selecao inesperada: verificar entradas e configuracao")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Copia opcional do CSV regenerado")
    parser.add_argument(
        "--reference", type=Path,
        default=HERE / "adaptacao_fluxo_selecao.csv",
        help="CSV existente para verificacao byte a byte",
    )
    args = parser.parse_args()
    rows = generate_rows()
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payload = stream.getvalue().encode("utf-8")
    if payload != args.reference.read_bytes():
        raise SystemExit("FALHA: o CSV regenerado difere da referencia; nada foi sobrescrito.")
    if args.output:
        if args.output.resolve() == args.reference.resolve():
            raise SystemExit("Use outro caminho de saida para preservar o CSV de referencia.")
        args.output.write_bytes(payload)
    print(json.dumps({
        "rows": len(rows),
        "origins": dict(Counter(row["origin"] for row in rows)),
        "byte_identical_to_reference": True,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "output": str(args.output) if args.output else None,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
