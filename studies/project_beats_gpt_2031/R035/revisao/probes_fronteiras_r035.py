"""Probes novos dirigidos: evento legado e inspeção que retém primeiro erro."""
import copy
import datetime
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from unittest import mock
from gerar_matriz import chain, canonical

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRODUCER = ROOT / 'R035/transicoes'
sys.path.insert(0, str(PRODUCER))

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

old_path = PRODUCER / 'historico/validator_v1_legacy.py'
new_path = PRODUCER / 'validator.py'
old_raw, new_raw = old_path.read_bytes(), new_path.read_bytes()
assert sha(old_raw) == 'db914a6487a86c8ef30fb4a75bdd065e5d3aeff68ed20a9cf3356ca83e31def4'
assert sha(new_raw) == '2beb3d36b9a89c0adfad3366ffffc4e310ec12809a430fc60861ca48b1a88726'
(HERE / 'historico/validator_pre_correcao_legado.py').write_bytes(old_raw)
old = load('old_reviewed', old_path)
new = load('new_reviewed', new_path)
events = [json.loads(line) for line in (ROOT / 'R034/adaptador/run_001/ledger.jsonl').read_bytes().splitlines()]
legacy = copy.deepcopy(events[:5])
legacy[-1]['kind'] = 'request_written'
legacy[-1]['data'].pop('write_id')
legacy[-1]['data'].pop('offset')
legacy = chain(legacy)
raw = b''.join(canonical(e) + b'\n' for e in legacy)
(HERE / 'fixtures/D01_legacy_write_without_intent.jsonl').write_bytes(raw)
checks = []
recoveries = []
def check(name, ok, detail):
    checks.append({'name': name, 'passed': bool(ok), 'detail': detail})

with mock.patch('subprocess.Popen', side_effect=AssertionError('effect forbidden')) as popen, mock.patch('os.kill', side_effect=AssertionError('effect forbidden')) as kill:
    old_result = old.inspect_bytes(raw)
    new_result = new.inspect_bytes(raw)
    check('legacy_hole_demonstrated', old_result['accepted'] and old.state(legacy, 'S01')['writes'] == {}, old_result)
    check('legacy_rejected_after_correction', not new_result['accepted'] and new_result['failure']['code'] == 'unsupported_kind', new_result)
    for name, expected_prefix, expected_accept in [('N11_config_data_list', 0, False), ('N03_stdout_after_finalization', 12, False), ('P03_write_pending', 5, True)]:
        f = HERE / 'fixtures' / (name + '.jsonl')
        data = f.read_bytes()
        result = new.inspect_bytes(data)
        cut = result['verified_prefix_bytes']
        out = HERE / 'inspecoes' / name
        out.mkdir(parents=True, exist_ok=False)
        (out / 'PREFIXO_VERIFICADO.jsonl').write_bytes(data[:cut])
        (out / 'TAIL_PRESERVADO.bin').write_bytes(data[cut:])
        (out / 'JULGAMENTO.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
        exact_cut = sum(len(line) for line in data.splitlines(keepends=True)[:expected_prefix])
        check(name + '_prefix_and_verdict', result['verified_events'] == expected_prefix and result['accepted'] is expected_accept and cut == exact_cut, result)
        check(name + '_complete_partition_and_unknowns', f.read_bytes() == data and (out / 'PREFIXO_VERIFICADO.jsonl').read_bytes() + (out / 'TAIL_PRESERVADO.bin').read_bytes() == data and result['tail_sha256'] == sha(data[cut:]) and result['global_campaign_completion'] == 'not_established_by_this_profile' and result['physical_current_state'] is None and result['effect_authorized_or_executed'] is False, {'source_sha256': sha(data), 'bytes': len(data), 'prefix_bytes': cut, 'tail_bytes': len(data) - cut})
        recoveries.append(result)
    check('no_effect_calls', popen.call_count == 0 and kill.call_count == 0, {'popen': popen.call_count, 'kill': kill.call_count})
report = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'purpose': 'directed_followup_to_code_inspection_not_preselected_matrix',
          'old_validator_sha256': sha(old_raw), 'new_validator_sha256': sha(new_raw),
          'legacy_fixture_sha256': sha(raw), 'checks': checks,
          'passed': sum(c['passed'] for c in checks), 'total': len(checks),
          'module_sources_unchanged': old_path.read_bytes() == old_raw and new_path.read_bytes() == new_raw}
with (HERE / 'PROBES_FRONTEIRAS_R035.json').open('x') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'passed': report['passed'], 'total': report['total'], 'failures': [c for c in checks if not c['passed']]}))
