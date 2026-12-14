"""Oráculo independente de aceitação; não executa efeitos de nenhum diário."""
import argparse
import datetime
import hashlib
import importlib
import importlib.util
import json
import sys
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=['baseline', 'new'], required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--module-snapshot')
    args = p.parse_args()
    if args.phase == 'baseline':
        module_dir = ROOT / 'R034/adaptador'
        module_name, function_name = 'lifecycle', 'validate_lifecycle'
    else:
        module_dir = ROOT / 'R035/transicoes'
        module_name, function_name = 'validator', 'validate_event'
    sys.path.insert(0, str(module_dir))
    if args.module_snapshot:
        spec = importlib.util.spec_from_file_location('reviewed_snapshot', HERE / args.module_snapshot)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        module = importlib.import_module(module_name)
    validate = getattr(module, function_name)
    source = Path(module.__file__)
    source_bytes = source.read_bytes()
    index = json.loads((HERE / 'MATRIZ_INDEPENDENTE.json').read_text())
    results = []
    with mock.patch('subprocess.Popen', side_effect=AssertionError('effect forbidden')) as popen, mock.patch('os.kill', side_effect=AssertionError('effect forbidden')) as kill:
        for case in index['cases']:
            f = HERE / case['file']
            raw = f.read_bytes()
            assert sha(raw) == case['sha256']
            history = []
            error = None
            try:
                for line in raw.splitlines(keepends=True):
                    if not line.endswith(b'\n'):
                        raise ValueError('truncated line in fixture')
                    event = json.loads(line)
                    validate(event, history)
                    history.append(event)
            except Exception as exc:
                error = {'type': type(exc).__name__, 'message': str(exc),
                         'is_value_error': isinstance(exc, ValueError)}
            accepted = error is None
            results.append({'case_id': case['case_id'], 'expected_valid': case['expected_valid'],
                            'accepted': accepted, 'matches_oracle': accepted == case['expected_valid'],
                            'verified_prefix_events': len(history), 'exception': error,
                            'fixture_sha256': sha(raw), 'input_unchanged': f.read_bytes() == raw})
        calls = {'subprocess_popen': popen.call_count, 'os_kill': kill.call_count}
    report = {'phase': args.phase, 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'module_path': str(source.relative_to(ROOT)), 'module_sha256': sha(source_bytes),
              'cases': results, 'matches': sum(r['matches_oracle'] for r in results), 'total': len(results),
              'effects_guard_calls': calls, 'executed_diary_effects': 0,
              'module_unchanged': source.read_bytes() == source_bytes,
              'r034_original_unchanged': sha((ROOT / 'R034/adaptador/run_001/ledger.jsonl').read_bytes()) == index['source_sha256']}
    output = HERE / args.output
    with output.open('x') as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'phase': args.phase, 'matches': report['matches'], 'total': report['total'],
                      'exceptions': {r['case_id']: r['exception'] for r in results if not r['matches_oracle'] or (r['exception'] and not r['exception']['is_value_error'])},
                      'module_sha256': report['module_sha256']}))

if __name__ == '__main__':
    main()
