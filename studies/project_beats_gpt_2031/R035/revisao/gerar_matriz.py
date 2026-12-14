"""Fixtures independentes; apenas transforma bytes arquivados, sem efeitos."""
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'R034/adaptador/run_001/ledger.jsonl'
EXPECTED_SOURCE = 'c805f6c015b9d45a2a7785f5047036b5730e74c76ca73c6a5f0bcd5b803d4535'

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()

def sha(value):
    return hashlib.sha256(value).hexdigest()

def chain(events):
    out = copy.deepcopy(events)
    previous = '0' * 64
    for i, e in enumerate(out):
        e['seq'] = i
        e['prev_hash'] = previous
        e.pop('hash', None)
        e['hash'] = sha(canonical(e))
        previous = e['hash']
    return out

def append_at_next(events, template, aid=None):
    out = copy.deepcopy(events)
    e = copy.deepcopy(template)
    if aid is not None:
        e['attempt_id'] = aid
    stamp = copy.deepcopy(out[-1]['recorded_time'])
    stamp['ns'] += 1
    e['recorded_time'] = stamp
    if isinstance(e['data'], dict):
        for k in ('observation_time', 'receipt_time'):
            if k in e['data']:
                e['data'][k] = copy.deepcopy(stamp)
    out.append(e)
    return out

def main():
    raw = SOURCE.read_bytes()
    assert sha(raw) == EXPECTED_SOURCE
    events = [json.loads(line) for line in raw.splitlines()]
    out = HERE / 'fixtures'
    out.mkdir(exist_ok=True)
    cases = []
    def add(name, records, valid, oracle):
        data = b''.join(canonical(e) + b'\n' for e in chain(records))
        (out / (name + '.jsonl')).write_bytes(data)
        cases.append({'case_id': name, 'expected_valid': valid, 'oracle': oracle,
                      'synthetic': name != 'P01_original_integral', 'file': 'fixtures/' + name + '.jsonl',
                      'events': len(records), 'sha256': sha(data)})
    add('P01_original_integral', events, True, '84 eventos arquivados; nenhuma nova execução')
    add('P02_started_only', events[:2], True, 'Início durável sem resultado continua prefixo admissível')
    add('P03_write_pending', events[:5], True, 'Intenção de escrita sem resultado não é efeito ausente')
    add('P04_horizon_without_finalization', events[:11], True, 'Horizon não encerra a tentativa')
    after_exit = append_at_next(events[:6], events[8]) + copy.deepcopy(events[6:8])
    add('P05_buffered_after_process_exit', after_exit, True, 'stdout/received podem ser observados depois de process_exited e antes de finalização')
    add('N01_premature_finalization', append_at_next(events[:2], events[11]), False, 'Finalização exige os antecedentes declarados')
    add('N02_duplicate_finalization', append_at_next(events[:12], events[11]), False, 'Tentativa já finalizada não pode finalizar novamente')
    add('N03_stdout_after_finalization', append_at_next(events[:12], events[6]), False, 'Finalização é terminal para os eventos da mesma tentativa')
    failed = append_at_next(events[:3], events[14], 'S01')
    add('N04_spawn_error_then_success', append_at_next(failed, events[3]), False, 'Erro e sucesso da mesma criação não são resultados compatíveis')
    add('N05_duplicate_spawn_intent', append_at_next(events[:3], events[2]), False, 'Uma única criação no perfil atual da tentativa')
    add('N06_write_without_process', append_at_next(failed, events[4]), False, 'Intenção de criação falhada não fornece processo para escrita')
    add('N07_duplicate_write_result', append_at_next(events[:6], events[5]), False, 'Resultado de W1 não pode ser contado duas vezes')
    add('N08_orphan_write_result', append_at_next(events[:4], events[5]), False, 'Resultado exige intenção da operação correspondente')
    foreign = copy.deepcopy(events[:3]); foreign[-1]['recorded_time']['epoch_id'] = 'foreign-review-epoch'
    add('N09_foreign_epoch', foreign, False, 'Época incompatível não pode ser silenciosamente identificada')
    wrong_run = copy.deepcopy(events[:2]); wrong_run[-1]['data']['run_id'] = 'foreign-review-run'
    add('N10_foreign_run', wrong_run, False, 'Início precisa pertencer à execução configurada')
    malformed = copy.deepcopy(events[:1]); malformed[0]['data'] = []
    add('N11_config_data_list', malformed, False, 'JSON válido não equivale a evento estruturalmente válido; erro deve ficar contido')
    bad_hash = copy.deepcopy(events[:2]); bad_hash[-1]['hash'] = '0' * 64
    name = 'N12_hash_corrupted'
    data = b''.join(canonical(e) + b'\n' for e in bad_hash)
    (out / (name + '.jsonl')).write_bytes(data)
    cases.append({'case_id': name, 'expected_valid': False, 'oracle': 'Controle de integridade: cadeia não pode aceitar hash inválido',
                  'synthetic': True, 'file': 'fixtures/' + name + '.jsonl', 'events': 2, 'sha256': sha(data)})
    index = {'source_sha256': EXPECTED_SOURCE, 'effects_executed': 0,
             'canonical_hash_implementation': 'independent_stdlib', 'cases': cases}
    (HERE / 'MATRIZ_INDEPENDENTE.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'fixtures': len(cases), 'positive': sum(c['expected_valid'] for c in cases), 'source_unchanged': sha(SOURCE.read_bytes()) == EXPECTED_SOURCE}))

if __name__ == '__main__':
    main()
