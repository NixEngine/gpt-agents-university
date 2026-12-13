"""Recalcula aritmética das PDF94–100; não simula nem executa código histórico."""
from pathlib import Path
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / "Tesla_R001/originais/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer.pdf"

def frequency(inductance_h, capacity_f):
    return 1 / (2 * math.pi * math.sqrt(inductance_h * capacity_f))

length_cm = 4120 * 35
radius_cm = 0.13
checks = [
    {
        "id": "A01", "pdf_pages": [94, 95],
        "kind": "conditional_LC_arithmetic",
        "inputs": {"jars_per_bank": 88, "jar_uF": 0.0035, "banks_in_series": 2, "primary_uH": 75},
        "capacity_uF": 88 * 0.0035 / 2,
        "recomputed_frequency_Hz": frequency(75e-6, 0.154e-6),
        "edition_frequency_Hz": 46730,
        "note": "Concordância aproximada. A própria edição exclui a reação do secundário nesta conta; não é frequência medida."
    },
    {
        "id": "A02", "pdf_pages": [96, 97],
        "kind": "conditional_LC_arithmetic",
        "inputs": {"primary_uH_in_visible_formula": 70, "jar_uF": 0.003, "jars_without_ball": 9, "jars_with_ball": 23, "banks_in_series": 2},
        "without_ball_capacity_uF": 9 * 0.003 / 2,
        "with_ball_capacity_uF": 23 * 0.003 / 2,
        "without_ball_frequency_Hz": frequency(70e-6, 0.0135e-6),
        "with_ball_frequency_Hz": frequency(70e-6, 0.0345e-6),
        "edition_frequencies_Hz": [164000, 102460],
        "frequency_ratio_no_ball_to_ball": math.sqrt(23 / 9),
        "note": "Os parâmetros visíveis são 70 µH e 0,003 µF por jarro, diferentes de 75 µH e 0,0035 µF da página anterior. Não foram harmonizados."
    },
    {
        "id": "A03", "pdf_pages": [98, 99],
        "kind": "range_extrapolation_under_assumed_inverse_square_voltage",
        "inputs": {"reference_distance_feet": 60, "estimated_voltage_V": 10000, "assumed_receiver_threshold_V": 0.0001},
        "range_feet": 60 * math.sqrt(10000 / 0.0001),
        "range_miles": 60 * math.sqrt(10000 / 0.0001) / 5280,
        "edition_range_miles_approx": 114,
        "note": "Aritmética consistente com a hipótese expressa. Não documenta recepção a 114 milhas nem estabelece a lei espacial para essa montagem."
    },
    {
        "id": "A04", "pdf_pages": [99],
        "kind": "cylinder_formula_substitution_audit",
        "wire_surface_cm2": math.pi * 0.26 * length_cm,
        "surface_coefficient_before_pi": 0.26 * length_cm,
        "edition_rounded_surface_coefficient": 37500,
        "length_total_cm": length_cm,
        "edition_first_numerator_turns_visible": 25,
        "edition_following_numerator_turns": 35,
        "capacity_cm_with_total_numerator_and_single_turn_logarithm": length_cm / (2 * math.log(4120 / radius_cm)),
        "edition_capacity_cm": 6965,
        "capacity_cm_using_same_total_length_in_both_places": length_cm / (2 * math.log(length_cm / radius_cm)),
        "note": "A fórmula impressa é l/(2 ln(l/r)); a cadeia seguinte alterna 25/35 e usa 4120 no logaritmo, mas 4120×35 no numerador. O segundo recálculo mantém um único l. Nenhum dos recálculos valida o cilindro ideal como modelo da bobina real."
    },
    {
        "id": "A05", "pdf_pages": [99],
        "kind": "equivalent_height_arithmetic_only",
        "inputs": {"length_cm": length_cm, "radius_cm": radius_cm, "measured_capacity_as_reported_cm": 3600},
        "ln_2d_over_r_from_printed_equation": length_cm / (2 * 3600),
        "edition_ln_2d_over_r": 20.3,
        "dimensionless_2d_over_r": math.exp(length_cm / (2 * 3600)),
        "d_m_from_equation_with_listed_inputs": radius_cm * math.exp(length_cm / (2 * 3600)) / 200,
        "d_m_if_ln_20_3_retained": radius_cm * math.exp(20.3) / 200,
        "d_m_if_edition_ratio_67000000_retained": radius_cm * 67000000 / 200,
        "edition_d_m": 44550,
        "note": "Inconsistências de divisão, logaritmo e conversão. 2d/r é adimensional. Esta altura é inversão de uma aproximação para fio/plano, não distância física medida nem solução demonstrada para a bobina."
    },
    {
        "id": "A06", "pdf_pages": [100],
        "kind": "equal_surface_geometry",
        "sphere_radius_and_capacity_historical_cm": math.sqrt(37500 / 4),
        "disk_radius_cm": math.sqrt(37500 / 2),
        "disk_capacity_historical_cm": 2 * math.sqrt(37500 / 2) / math.pi,
        "small_sphere_count": 37500 / (4 * radius_cm ** 2),
        "sum_of_isolated_small_sphere_capacities_cm": 37500 / (4 * radius_cm ** 2) * radius_cm,
        "note": "Valores geométricos concordam com a edição. A soma das pequenas esferas assume explicitamente ausência de blindagem/interação mútua; não é capacidade equivalente demonstrada de um conjunto compacto ou de hidrogênio."
    },
    {
        "id": "A07", "pdf_pages": [100],
        "kind": "ratio_order_audit",
        "inputs": {"twoL_over_thick_diameter": 10, "twoL_over_thin_diameter": 1000},
        "capacity_thick_over_thin": math.log(1000) / math.log(10),
        "displayed_reciprocal_order_ratio": (1 / (2.3 * 3)) / (1 / (2.3 * 1)),
        "note": "O texto final afirma corretamente 3:1 para grosso:fino sob a aproximação. A sequência de recíprocos imediatamente anterior aparece na ordem oposta (1:3). Preservada como inconsistência de apresentação da edição."
    }
]
payload = {
    "study": "Tesla R007",
    "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "method": "Recalculo independente em Python stdlib, unidades e hipóteses explícitas; sem simulação de aparelhos ou experimento físico.",
    "checks_count": len(checks),
    "checks": checks,
    "limits": ["Não identifica em que estágio editorial surgiram diferenças.", "Concordância aritmética não valida hipótese física.", "Termo histórico cm pode representar capacitância em unidades eletrostáticas ou indutância em unidades eletromagnéticas; os significados são mantidos por contexto."]
}
(ROOT / "quantities_audit.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"checks": len(checks), "output": str(ROOT / 'quantities_audit.json')}, ensure_ascii=False))
