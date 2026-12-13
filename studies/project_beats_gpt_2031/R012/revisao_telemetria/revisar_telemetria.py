#!/usr/bin/env python3
"""Read-only review of received X9 records; never import/execute received code."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
RECEIVED = ROOT.parent / "recebido"
BASE = RECEIVED / "extraido/GPT2031-X9-R009-20261213"
CASES = ["01_telemetria_inicial_20s", "02_telemetria_udp", "05_telemetria_modo_reduzido"]
FIELDS = ["index", "uuid", "name", "driver_version", "temperature.gpu", "power.draw", "power.limit", "utilization.gpu", "memory.used", "memory.total", "clocks.current.sm"]
UNITS = {"temperature.gpu": "degC", "power.draw": "W", "power.limit": "W", "utilization.gpu": "%", "memory.used": "MiB", "memory.total": "MiB", "clocks.current.sm": "MHz"}
sources = {}


def text(path):
    data = path.read_bytes()
    sources[str(path.relative_to(RECEIVED))] = hashlib.sha256(data).hexdigest()
    return data.decode("utf-8")


def js(path):
    return json.loads(text(path))


def jsonl(path):
    return [json.loads(line) for line in text(path).splitlines() if line.strip()]


def dump(name, value):
    (ROOT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def counters(raw):
    row = next(line for line in raw.splitlines() if line.startswith("cpu "))
    values = [int(x) for x in row.split()[1:9]]
    return sum(values), values[3] + values[4]


def main():
    operator = js(RECEIVED / "INVENTARIO_FISICO_E_LIMITES_X9_R009.json")
    text(RECEIVED / "README_OPERADOR_X9_GEMINI_R009.md")
    metrics, errors, reviews, identities, mismatches = [], [], [], [], []
    for case in CASES:
        folder = BASE / case
        cfg, inv, summary = js(folder / "configuracao.json"), js(folder / "inventario.json"), js(folder / "resumo.json")
        samples, events = jsonl(folder / "amostras.jsonl"), jsonl(folder / "eventos.jsonl")
        metadata = {s["path"]: s for s in inv["sensors"]}
        raw_inventory = {r["path"]: r for r in inv["raw"]}
        for r in inv["raw"]:
            if r["error"]:
                errors.append({"case": case, "sample_index": None, "source": "inventory", "path": r["path"], "error": r["error"]})
        cpuinfo = raw_inventory["/proc/cpuinfo"]["raw"]
        names = sorted({line.split(":", 1)[1].strip() for line in cpuinfo.splitlines() if line.startswith("model name")})
        proc_count = sum(line.startswith("processor") for line in cpuinfo.splitlines())
        memtotal = int(next(line.split()[1] for line in raw_inventory["/proc/meminfo"]["raw"].splitlines() if line.startswith("MemTotal:")))
        xml = ET.fromstring(text(folder / "gpu/inventory.stdout"))
        xml_gpus = [{"name": g.findtext("product_name"), "uuid": g.findtext("uuid"),
                     "vram_total_reported": g.findtext("./fb_memory_usage/total"),
                     "display_active": g.findtext("display_active"),
                     "enumerated_process_entries": len(g.findall("./processes/process_info"))}
                    for g in xml.findall("gpu")]
        identities.append({"case": case, "operator_machine_label": cfg["label"],
                           "physical_name_attested_by_operator_only": True,
                           "kernel": inv["platform"]["release"], "arch": inv["platform"]["machine"],
                           "os_cpu_count": inv["cpu_count_os"], "proc_logical_cpu_records": proc_count,
                           "cpu_model_names": names, "affinity": inv["affinity"],
                           "mem_total_kib": memtotal, "mem_total_gib": memtotal / 1024**2,
                           "nvidia_driver_xml": xml.findtext("driver_version"), "cuda_version_xml": xml.findtext("cuda_version"), "gpus_xml": xml_gpus})
        previous = None
        for sample in samples:
            index, stamp = sample["index"], sample["utc"]

            def add(component, metric, value, unit, status, raw, error=None, source_path=None):
                metrics.append({"case": case, "sample_index": index, "utc": stamp,
                                "elapsed_s": sample["elapsed_s"], "component": component,
                                "metric": metric, "value": value, "unit": unit, "status": status,
                                "raw": raw, "error": error, "source_path": source_path})

            cur = counters(sample["proc_stat"]["raw"])
            expected = None
            if previous is not None:
                total, idle = cur[0] - previous[0], cur[1] - previous[1]
                if total > 0 and 0 <= idle <= total:
                    expected = 100 * (total - idle) / total
            actual = sample["cpu_utilization_percent"]
            if (expected is None) != (actual is None) or (expected is not None and abs(expected - actual) > 1e-10):
                mismatches.append([case, index, "cpu_percent", expected, actual])
            previous = cur
            add("CPU aggregate exposed by /proc", "cpu_utilization", actual, "%", "first_sample_null" if actual is None and index == 0 else "ok" if actual is not None else "unavailable", None, source_path="/proc/stat")
            for r in sample["sensors"]:
                meta, parsed = metadata[r["path"]], r["parsed"]
                label = meta["label_record"]
                if meta["source"] == "hwmon":
                    component = label["driver"]["raw"].strip() + ":" + (label["label"]["raw"] or r["path"]).strip()
                else:
                    component = meta["source"] + ":" + str(label["raw"]).strip()
                expected_value = None if r["raw"] is None else float(r["raw"].strip()) * meta["scale"]
                if parsed["unit"] != meta["unit"] or (expected_value is None) != (parsed["value"] is None) or (expected_value is not None and abs(expected_value - parsed["value"]) > 1e-10):
                    mismatches.append([case, index, r["path"], "sensor_conversion"])
                add(component, "temperature" if meta["unit"] == "degC" else "energy_counter", parsed["value"], parsed["unit"], parsed["status"], r["raw"], r["error"], r["path"])
                if r["error"]:
                    errors.append({"case": case, "sample_index": index, "source": "sensor", "path": r["path"], "error": r["error"]})
            query = sample["gpu_query"]
            raw_gpu = list(csv.reader(io.StringIO(text(folder / query["stdout_file"])), skipinitialspace=True))
            if len(raw_gpu) != len(sample["gpu"]):
                mismatches.append([case, index, "gpu_row_count"])
            for raw, gpu in zip(raw_gpu, sample["gpu"]):
                if len(raw) != len(FIELDS) or [x.strip() for x in raw] != [x.strip() for x in gpu["raw_csv_fields"]]:
                    mismatches.append([case, index, "gpu_raw_fields"])
                values = dict(zip(FIELDS, raw))
                for key, unit in UNITS.items():
                    parsed = gpu["metrics"][key]
                    expected_value = float(values[key])
                    if parsed["unit"] != unit or parsed["status"] != "ok" or expected_value != parsed["value"] or not math.isfinite(expected_value):
                        mismatches.append([case, index, "gpu_metric", key])
                    add("GPU " + gpu["identity"]["index"], key, parsed["value"], unit, parsed["status"], parsed["raw"], source_path=query["stdout_file"])
        stderr_nonempty = []
        for path in sorted((folder / "gpu").glob("*.stderr")):
            raw = text(path)
            if raw.strip():
                stderr_nonempty.append(str(path.relative_to(folder)))
        for name in ["hook.stdout", "hook.stderr"]:
            if (folder / name).exists():
                raw = text(folder / name)
                if name.endswith("stderr") and raw.strip():
                    stderr_nonempty.append(name)
        query_events = [e for e in events if e["kind"] == "read_only_query"]
        reviews.append({"case": case, "declared_duration_s": cfg["duration"], "samples_reported": summary["samples"],
                        "samples_read": len(samples), "sample_index_contiguous": [s["index"] for s in samples] == list(range(len(samples))),
                        "timestamps_strictly_increasing": all(a["mono_ns"] < b["mono_ns"] for a, b in zip(samples, samples[1:])),
                        "elapsed_collection_and_cleanup_s": summary["elapsed_collection_and_cleanup_s"],
                        "first_utc": samples[0]["utc"], "last_utc": samples[-1]["utc"],
                        "first_to_last_sample_s": (samples[-1]["mono_ns"] - samples[0]["mono_ns"]) / 1e9,
                        "interval_s": cfg["interval"], "sensors_per_sample": sorted({len(s["sensors"]) for s in samples}),
                        "gpu_records_per_sample": sorted({len(s["gpu"]) for s in samples}),
                        "query_events": len(query_events), "queries_successful": sum(e.get("exit_code") == 0 for e in query_events),
                        "samples_gpu_successful": sum(s["gpu_query_success"] for s in samples),
                        "stderr_nonempty": stderr_nonempty, "collector_reason": summary["reason"],
                        "collector_error": summary["error"], "collector_exit_code": summary["collector_exit_code"],
                        "hook": summary["hook"], "hook_argv": cfg["hook_argv"],
                        "resource_self": summary["resource_self"],
                        "resource_waited_children_including_query_tools": summary["resource_waited_children_including_query_tools"]})
    groups = {}
    for r in metrics:
        groups.setdefault((r["case"], r["component"], r["metric"], r["unit"], r["source_path"] if r["component"].startswith(("coretemp", "nvme", "thermal", "powercap")) else None), []).append(r)
    stats = []
    for (case, component, metric, unit, source), rows in groups.items():
        values = [r["value"] for r in rows if r["value"] is not None and math.isfinite(r["value"])]
        stats.append({"case": case, "component": component, "metric": metric, "unit": unit,
                      "source_path": source, "n": len(rows), "valid": len(values),
                      "null": sum(r["value"] is None for r in rows), "zero": sum(v == 0 for v in values),
                      "min": min(values) if values else None, "median": statistics.median(values) if values else None,
                      "max": max(values) if values else None, "aggregation": "unweighted descriptive statistics of recorded samples"})
    source_intact = all(hashlib.sha256((RECEIVED / path).read_bytes()).hexdigest() == digest for path, digest in sources.items())
    checks = {"all_sample_counts_match": all(r["samples_reported"] == r["samples_read"] for r in reviews),
              "all_sample_indices_contiguous": all(r["sample_index_contiguous"] for r in reviews),
              "all_sample_timestamps_increasing": all(r["timestamps_strictly_increasing"] for r in reviews),
              "twenty_sensors_and_two_gpus_each_sample": all(r["sensors_per_sample"] == [20] and r["gpu_records_per_sample"] == [2] for r in reviews),
              "cpu_sensor_and_gpu_raw_parsing_match": len(mismatches) == 0,
              "all_gpu_queries_exit_zero": all(r["query_events"] == r["queries_successful"] and r["samples_gpu_successful"] == r["samples_read"] for r in reviews),
              "all_collectors_completed_without_error": all(r["collector_error"] is None and r["collector_exit_code"] == 0 and r["collector_reason"] == "duration_complete" for r in reviews),
              "all_metric_numbers_finite": all(r["value"] is None or math.isfinite(r["value"]) for r in metrics),
              "received_files_read_unchanged": source_intact}
    assert all(checks.values()), checks
    write_csv("metricas_todas_amostras.csv", metrics); write_csv("estatisticas_por_fonte.csv", stats)
    write_csv("erros_leitura.csv", errors)
    dump("revisao.json", {"scope": "Read-only independent parsing of received files, no received script executed and no new experiment.",
                          "samples": sum(r["samples_read"] for r in reviews), "metric_rows": len(metrics),
                          "numeric_values": sum(r["value"] is not None for r in metrics),
                          "null_values": sum(r["value"] is None for r in metrics),
                          "zero_values": sum(r["value"] == 0 for r in metrics if r["value"] is not None),
                          "source_statistics": len(stats), "read_errors": len(errors),
                          "checks": checks, "mismatches": mismatches, "cases": reviews, "identity_evidence": identities,
                          "llm_session_report": operator["step4_local_llm_runner_check"],
                          "llm_report_scope": "Reported unavailable in this operator session; not a global inventory or contradiction of earlier X9 runs.",
                          "total_machine_energy_measured": False, "inference_benchmark_completed": False})
    dump("fontes_lidas_sha256.json", [{"received_relative_path": path, "sha256": digest} for path, digest in sorted(sources.items())])
    print(json.dumps({"samples": sum(r["samples_read"] for r in reviews), "metric_rows": len(metrics), "statistics": len(stats), "checks": checks}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
