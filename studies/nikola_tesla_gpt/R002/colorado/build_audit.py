"""Record completed reading and recalculate explicit historical estimates.

This script is bookkeeping, not a substitute for reading and not a simulation
of Tesla's apparatus. The page-coverage assertions document the assistant's
actual textual and visual reading in this turn.
"""

from pathlib import Path
import csv
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent.parent / "Tesla_R001/originais/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer.pdf"
SOURCE_HASH = "b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, content):
    (ROOT / name).write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n")


assert sha(SOURCE) == SOURCE_HASH, "The original source has changed."
extraction = json.loads((ROOT / "extraction_manifest.json").read_text())

page_notes = {
    29: ("34", ["1899-06-11 continuation", "1899-06-12", "1899-06-13 begins"],
         "Detector de carbono com fonte local, realimentação e reposição; película renovável; modulação por microfone."),
    30: ("35", ["1899-06-13 continuation", "1899-06-14 begins"],
         "Microfone altera ressonância; fonte de potência distinta do comando. Jato de gás proposto para modular arco."),
    31: ("36", ["1899-06-14 continuation", "1899-06-15"],
         "Modulação por jato; primeiros experimentos na estação; ligação de terra altera faiscamento. Não confundir símbolo de frequência com taxa de interrupção."),
    32: ("37", ["1899-06-16", "1899-06-17 begins"],
         "Resistências de terra e resposta do detector a 200 pés; condições elétricas mudam. Medidas e interpretação de caminho de propagação permanecem distintas."),
    33: ("38", ["1899-06-17 continuation", "1899-06-18 begins"],
         "Autoindutância e indutância mútua; primário muda de duas para uma espira. Bobina extra e suspeita de capacitância interna."),
    34: ("39", ["1899-06-18 continuation", "1899-06-19"],
         "Capacitor de 0,153 mfd por unidade explicitamente a verificar. Detector automático com mecanismo de interrupção/reposição."),
    35: (None, ["1899-06-19 facsimile"],
         "Fac-símile manuscrito da nota de 19 de junho, cotejado com a transcrição tipográfica da página anterior. Nem cada glifo foi transcrito independentemente, nem o OCR vazio foi contado como leitura textual."),
    36: ("41", ["1899-06-20 begins"],
         "Estimativas condicionais de energia por descarga, potência média, frequência de oscilação, capacitância terminal e número de espiras."),
    37: ("42", ["1899-06-20 continuation", "1899-06-21 begins"],
         "Capacitância distribuída reconhecida; inconsistência aritmética impressa no raio do disco. Orçamento de 26 HP e estimativa de tensão secundária."),
    38: ("43", ["1899-06-21 continuation", "1899-06-22 begins"],
         "Estimativa de corrente a partir de resistência de arco assumida; massa de fio e circuito auxiliar para prolongar oscilação."),
    39: ("44", ["1899-06-22 continuation", "1899-06-23 begins"],
         "Dois primários, ajuste sequencial e dependência da taxa de interrupções. Duas formas algebraicamente equivalentes da estimativa de indutância."),
    40: ("45", ["1899-06-23 continuation", "1899-06-24 begins"],
         "Sintonia muito estreita e rupturas dos capacitores relatadas. Relação (C/2)L = C1 L1 conferida visualmente. Início da hipótese de coluna gasosa condutora."),
    41: ("46", ["1899-06-24 continuation", "1899-06-25 begins"],
         "Coluna de gás sustentada por excitação auxiliar; hipótese de impedância muito baixa. Amplificação por atrito magnético com cilindro em rotação."),
    42: ("47", ["1899-06-25 continuation", "1899-06-26 complete"],
         "Conclusão do amplificador mecânico; separação de mistura gasosa por campo e canais concêntricos como proposta, sem desempenho medido."),
}

pages = []
for item in extraction["pages"]:
    n = item["pdf_page"]
    assert n in page_notes
    tp, ip = Path(item["text_path"]), Path(item["image_path"])
    assert sha(tp) == item["text_sha256"]
    assert sha(ip) == item["image_sha256"]
    printed, dates, note = page_notes[n]
    pages.append({
        "pdf_page": n,
        "printed_page_visible": printed,
        "printed_page_note": (
            "Unnumbered manuscript facsimile between printed pages 39 and 41."
            if n == 35 else None
        ),
        "dates_and_continuity": dates,
        "text_path": str(tp),
        "text_sha256": item["text_sha256"],
        "raw_text_lines_including_blanks_and_form_feed": item["text_lines"],
        "raw_text_bytes": item["text_bytes"],
        "textual_reading": (
            "No embedded text; visual facsimile plus adjacent typed transcription."
            if n == 35 else "Complete extracted text actually read in nontruncated blocks."
        ),
        "text_read_line_range": None if n == 35 else [1, item["text_lines"]],
        "image_path": str(ip),
        "image_sha256": item["image_sha256"],
        "visual_reading": (
            "Whole facsimile inspected and paired to PDF 34; not an independently certified glyph-by-glyph transcription."
            if n == 35 else "Whole page inspected; diagrams and central mathematics checked against the visible scan."
        ),
        "reading_note": note,
    })

coverage = {
    "schema": "tesla_r002.colorado_reading_coverage.v2",
    "source_path": str(SOURCE),
    "source_sha256": SOURCE_HASH,
    "source_bytes": SOURCE.stat().st_size,
    "planned_pdf_range": [29, 42],
    "allowed_extension_to": 44,
    "extension_used": False,
    "completed_pdf_range": [29, 42],
    "textual_pages_read": [n for n in range(29, 43) if n != 35],
    "visual_pages_read": list(range(29, 43)),
    "facsimile_with_paired_transcription_pdf_pages": [35],
    "raw_text_lines_read_including_blanks_and_form_feed": sum(
        p["raw_text_lines_including_blanks_and_form_feed"] for p in pages if p["pdf_page"] != 35
    ),
    "raw_text_lines_not_counted_as_reading": {
        "pdf_page_35": "One form-feed character only; not a line of readable text."
    },
    "coverage_assertion": (
        "Thirteen complete embedded-text pages and fourteen complete page images were actually read/inspected. "
        "The manuscript on PDF 35 was studied with its adjacent typed transcription, without claiming an independent transcription of every handwritten glyph."
    ),
    "context_only": {
        "pdf_page": 28,
        "scope": "Last 40 extracted lines consulted for June 11 continuity; not counted as a new full-page reading.",
        "path": str(ROOT / "raw/context_pdf_page_028_tail.txt"),
        "sha256": sha(ROOT / "raw/context_pdf_page_028_tail.txt"),
    },
    "pages": pages,
    "reading_order": [
        {"pdf_pages": [29, 30], "mode": "Complete extracted text and both full images."},
        {"pdf_pages": [31, 32], "mode": "Complete extracted text and both full images."},
        {"pdf_pages": [33, 34], "mode": "Complete extracted text and both full images."},
        {"pdf_pages": [35], "mode": "Whole manuscript image, compared with already-read PDF 34."},
        {"pdf_pages": [36, 37, 38], "mode": "Complete extracted text; full images subsequently inspected, PDF 36 inspected again for quantity audit."},
        {"pdf_pages": [39, 40], "mode": "Complete extracted text in one nontruncated block; both full images."},
        {"pdf_pages": [41, 42], "mode": "Complete extracted text in one nontruncated block; both full images."},
    ],
    "discarded_tool_output": (
        "One combined attempt to display PDF 37–38 and print PDF 39–42 was truncated by available context. "
        "It was not counted. Those images and texts were reissued in bounded calls and actually observed."
    ),
    "mathematical_visual_corrections": [
        {"pdf_page": 32, "verified_visible_content": "I = E / sqrt(R² + ω²L²); I = 34, E = 7, R = 0.015, ω = 716."},
        {"pdf_page": 33, "verified_visible_content": "Lp = 287000 cm; Ls = 0.0056 H = 5600000 cm. M = Ep/(ω Is) = 6×10^9/(716×10.7) = 783300 cm. The earlier mutual-inductance setup uses two primary turns; June 18 uses one primary turn, with M′ = 620000 cm. Reduction L − M²/N = L(1 − M²/(NL)) = L×0.64."},
        {"pdf_page": 34, "verified_visible_content": "Capacitor sections: 1 + 2₁ + 2₂ + 5 + 10 + 10 + 20 + 30 = 80. Value 0.153 mfd per unit explicitly marked for verification."},
        {"pdf_page": 36, "verified_visible_content": "0.174 mfd, 20000 V, energy per impulse numerically 34.8, but printed unit watts. Repetition 1600 per second gives 55680 watts. Primary period about 22 microseconds; reported n ≈ 45500 per second. Secondary L estimate 165×10^6 cm and terminal sphere radius 38 cm. Required Ls printed as 10/32 H = 312500000 cm."},
        {"pdf_page": 37, "verified_visible_content": "Disk relation visibly printed 2r/π = 67.3, r = 56 cm, an internal arithmetic inconsistency in this edition. Final equation reads 0.696 p1²/(2×10^6) = 12, not 10. Sphere-energy estimate prints about 753000 V."},
        {"pdf_page": 38, "verified_visible_content": "p1² = 10^9/29; p1 ≈ 6000 V. Arc resistance 4 ohms is assumed before initial-current estimate 1500 A. The auxiliary C1 is shunted across the primary-related branch."},
        {"pdf_page": 39, "verified_visible_content": "L = 4π N² S/l; S = πd²/4. Alternative L′ = Ω²/l, with Ω the total wire length ≈ 2300 cm. These formulae are algebraically equivalent for the same circular-coil idealization."},
        {"pdf_page": 40, "verified_visible_content": "(C/2)L = C1 L1; example L1 = L/4, C1 = 4(C/2). Secondary printed 36½ turns. 15×36/16 ≈ 34 jars is the indicated scaling."},
    ],
    "author_vs_editor": (
        "Dated main-text entries attributed to Tesla as presented in the edition. "
        "No 1978 commentary section was read or silently merged with those entries. "
        "A printed arithmetic inconsistency is not assigned to the autograph or to an editor without manuscript comparison."
    ),
    "historical_code_or_instructions_executed": False,
    "historical_experiments_reproduced": False,
    "modern_physical_experiments_run": False,
    "remote_writes": False,
    "original_pdf_modified": False,
    "next_pdf_page": 43,
    "last_completed_note": "1899-06-26",
}
write_json("coverage.json", coverage)

C = 0.174e-6
C_sphere = 38 / 9e11  # Historical approximation explicitly used in the printed estimate.
L_primary = 7e4 / 1e9
checks = {
    "schema": "tesla_r002.quantity_audit.v1",
    "status": "Modern arithmetic and dimensional reinterpretation of stated historical assumptions; not a physical experiment.",
    "units": {
        "mfd_in_this_passage": "microfarad",
        "inductance_cm_in_this_passage": "1 cm of electromagnetic inductance = 1e-9 H, consistent with the source's explicit H conversions",
        "capacitance_cm_historical_conversion": "The source uses C_F = C_cm/(9e11).",
        "horsepower_conversion": "750 W/HP is the historical round factor used in the passage, not an assertion of a modern exact unit."
    },
    "calculations": [
        {
            "id": "pulse_energy_20_june",
            "source_pdf_pages": [36],
            "assumptions": {"C_F": C, "V_V": 20000, "discharges_per_s": 1600},
            "equations": ["E_J = C V²/2", "P_W = E_J f_discharge"],
            "results": {"E_J": C * 20000**2 / 2, "P_W": C * 20000**2 / 2 * 1600,
                        "HP_using_750_W_per_HP": C * 20000**2 / 2 * 1600 / 750,
                        "E_J_at_10000_V": C * 10000**2 / 2},
            "source_status": "Conditional design estimate; not measured station output.",
            "unit_issue": "The source prints watts for energy per impulse. Preserve original text and attach energy unit J to its modern dimensional interpretation."
        },
        {
            "id": "primary_rf_frequency",
            "source_pdf_pages": [36],
            "assumptions": {"C_F": C, "L_H": L_primary},
            "result_f_Hz": 1/(2*math.pi*math.sqrt(L_primary*C)),
            "source_approximation_Hz": 45500,
            "distinction": "Resonant cycles per second are distinct from 1600 discharges per second."
        },
        {
            "id": "supply_budget_21_june",
            "source_pdf_pages": [37, 38],
            "assumptions": {"supply_HP": 26, "W_per_HP": 750, "discharges_per_s": 1600,
                            "rounded_energy_J_used_by_author": 12, "primary_capacitance_F": 0.696e-6},
            "results": {"supply_W": 26*750, "energy_per_discharge_J_before_losses": 26*750/1600,
                        "primary_voltage_for_12_J_V": math.sqrt(24/0.696e-6),
                        "source_rounded_primary_voltage_V": 6000},
            "limitation": "The source adds a supposition of excess input so that 12 J reaches the secondary. Losses are not measured. This is a different scenario from 20 kV on June 20."
        },
        {
            "id": "sphere_energy_voltage",
            "source_pdf_pages": [37],
            "assumptions": {"sphere_radius_cm": 38, "C_F": C_sphere, "stored_energy_J": 12},
            "results": {"V_V": math.sqrt(24/C_sphere), "source_rounded_V": 753000},
            "limitation": "Lumped isolated-sphere model, with internal/distributed capacitance neglected and energy transfer assumed, not measured."
        },
        {
            "id": "secondary_design_rounding",
            "source_pdf_pages": [36, 37],
            "results": {
                "L_H_for_45500_Hz_with_C38cm": 1/((2*math.pi*45500)**2*C_sphere),
                "source_L_H": 10/32,
                "C_cm_for_45000_Hz_with_L0p165H": 1/((2*math.pi*45000)**2*.165)*9e11,
                "source_C_cm": 67.3
            },
            "interpretation": "Recalculation of the explicitly idealized model differs from some printed approximate numbers. It does not establish the actual apparatus frequency."
        },
        {
            "id": "disk_radius_printed_inconsistency",
            "source_pdf_pages": [37],
            "visible_source_equation": "2r/π = 67.3; r = 56 cm.",
            "calculated_radius_cm_from_visible_equation": 67.3*math.pi/2,
            "visible_source_radius_cm": 56,
            "status": "Arithmetic inconsistency verified against scan. Its historical origin remains unassigned because the relevant autograph was not examined."
        },
        {
            "id": "mutual_inductance_configuration",
            "source_pdf_pages": [33],
            "reported_June17": {"M_inductance_cm": 783300, "primary_turns": 2},
            "reported_June18": {"M_inductance_cm": 620000, "primary_turns": 1},
            "conditional_normalization": {"June17_M_per_primary_turn_cm": 783300/2,
                                          "June18_M_per_primary_turn_cm": 620000},
            "limitation": "Per-turn normalization is conditional on approximately linear turn scaling; it is not a new measurement and does not remove changes in secondary geometry."
        },
        {
            "id": "nonindependent_inductance_formulae",
            "source_pdf_pages": [39, 40],
            "identity": "S = πd²/4 and wire_length = Nπd imply 4πN²S/l = wire_length²/l.",
            "conclusion": "The near equality of these two numerical estimates is not independent empirical corroboration.",
            "source_numbers": {"formula_1_inductance_cm": 115600, "formula_2_inductance_cm": 115700},
            "limitation": "Both share the same coil idealization. Finite length, pitch, wire thickness, parasitic capacitance and coupling need separate characterization."
        },
    ]
}
write_json("quantities_audit.json", checks)

checkpoint = {
    "schema": "tesla_r002.colorado_checkpoint.v1",
    "source_sha256": SOURCE_HASH,
    "completed_pdf_pages": [29, 42],
    "completed_dates": "Continuation of 11 June through completed note of 26 June 1899.",
    "facsimile_qualification": "PDF 35 visually inspected against typed PDF 34, not independently transcribed glyph by glyph.",
    "next_pdf_page": 43,
    "next_printed_page_expected_but_not_inspected": "48",
    "next_note_date": "Not established; next page was not read.",
    "open_original_author_threads": [
        "11 June detector: threshold, feedback and recovery not quantitatively validated.",
        "16–17 June ground-path interpretation: propagation mechanisms not isolated.",
        "18 June capacitor value explicitly remains to be verified in this excerpt.",
        "20 June distributed capacitance: acknowledged as unresolved in this estimate.",
        "22 June auxiliary resonant loop: follow-up requested by author.",
        "24 June excited gas column: follow-up requested by author.",
        "26 June gas separation: proposed apparatus and purity claim without measured results here."
    ],
    "next_passage_instruction": "Read PDF 43 onward sequentially without inferring dates or conclusions from indexes.",
    "remaining_this_assignment": [],
    "remote_persistence": "Not performed by this child agent; parent integrates and persists the completed local package."
}
write_json("checkpoint.json", checkpoint)

with (ROOT / "page_coverage.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["pdf_page", "printed_page_visible", "text_sha256", "image_sha256", "reading_mode", "dates"])
    writer.writeheader()
    for p in pages:
        writer.writerow({
            "pdf_page": p["pdf_page"],
            "printed_page_visible": p["printed_page_visible"] or "unnumbered facsimile",
            "text_sha256": p["text_sha256"],
            "image_sha256": p["image_sha256"],
            "reading_mode": "visual + paired transcription" if p["pdf_page"] == 35 else "complete text + whole page visual",
            "dates": "; ".join(p["dates_and_continuity"]),
        })

assembled = [
    "TESLA — COLORADO SPRINGS — R002",
    "PDF pages 29–42; typed text preserved from embedded extraction.",
    f"Original SHA-256: {SOURCE_HASH}",
    "Extraction is not a corrected critical edition. See coverage.json for actual reading and visual corrections.",
    "PDF 35 has no embedded text and must be read as the retained page image with the paired transcription on PDF 34.",
]
for p in pages:
    assembled.append(f"\n===== PDF {p['pdf_page']} | printed {p['printed_page_visible'] or 'unnumbered facsimile'} =====\n")
    if p["pdf_page"] == 35:
        assembled.append("[No embedded text. Whole manuscript image inspected; adjacent typed transcription used as comparator.]\n")
    else:
        assembled.append(Path(p["text_path"]).read_text())
(ROOT / "COLORADO_R002_TEXTO_PAGINADO.txt").write_text("\n".join(assembled))

print(json.dumps({
    "source_hash_verified": True,
    "text_pages_read": len(coverage["textual_pages_read"]),
    "whole_page_images_inspected": len(coverage["visual_pages_read"]),
    "paired_manuscript_facsimiles": 1,
    "raw_lines_in_text_pages": coverage["raw_text_lines_read_including_blanks_and_form_feed"],
    "next_pdf_page": checkpoint["next_pdf_page"],
    "quantity_audits": len(checks["calculations"])
}, ensure_ascii=False))
