"""Contraprova delimitada da recuperação R034: data=[] não deve escapar."""
import datetime
import hashlib
import json
import sys
import traceback
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'R034/adaptador'))
from recuperar import recover

source = HERE / 'fixtures/N11_config_data_list.jsonl'
raw = source.read_bytes()
output = HERE / 'baseline_recovery_data_list'
with mock.patch('subprocess.Popen', side_effect=AssertionError('effect forbidden')) as popen, mock.patch('os.kill', side_effect=AssertionError('effect forbidden')) as kill:
    error = None
    returned = None
    try:
        returned = recover(source, output)
    except Exception as exc:
        error = {'type': type(exc).__name__, 'message': str(exc), 'traceback': traceback.format_exc()}
    report = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'source_sha256': hashlib.sha256(raw).hexdigest(), 'source_unchanged': source.read_bytes() == raw,
              'exception_escaped_recovery': error, 'returned_report': returned,
              'output_files': sorted(p.name for p in output.iterdir()) if output.exists() else [],
              'effect_calls': {'popen': popen.call_count, 'kill': kill.call_count},
              'recovery_source_sha256': hashlib.sha256((ROOT / 'R034/adaptador/recuperar.py').read_bytes()).hexdigest()}
with (HERE / 'RECUPERACAO_R034_ERRO_ESTRUTURAL.json').open('x') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'escaped': error['type'] if error else None, 'source_unchanged': report['source_unchanged'], 'output_files': report['output_files']}))
