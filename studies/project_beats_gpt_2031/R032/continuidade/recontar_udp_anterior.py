"""Reconta arquivos recebidos; não executa o código ou o modelo histórico."""
from pathlib import Path
import argparse
import base64
import collections
import csv
import hashlib
import json


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=Path(__file__).resolve().parents[1] / 'fontes' / 'udp_r010_recebido')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent / 'resultados')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    source, out = args.source, args.out
    config = json.loads((source / 'configuracao.json').read_text())
    received_summary = json.loads((source / 'resumo_transporte.json').read_text())
    processes = json.loads((source / 'processos.json').read_text())
    logs = {name: read_jsonl(source / (name + '.jsonl')) for name in ['emitter', 'proxy', 'receiver']}
    sent_rows = [row for row in logs['emitter'] if row['event'] == 'sent']
    sent = {row['message']['sequence']: row for row in sent_rows}
    assert len(sent) == len(sent_rows), 'Sequências emitidas duplicadas exigem outra regra de junção.'
    receptions = collections.defaultdict(list)
    for row in logs['receiver']:
        if row['event'] == 'received_and_evaluated':
            receptions[row['message']['sequence']].append(row)
    assert not set(receptions) - set(sent), 'Há recepção sem emissão correlacionada.'
    raw_consistency = {}
    for name, rows in logs.items():
        relevant = [row for row in rows if 'message' in row]
        raw_consistency[name] = {
            'rows_with_message': len(relevant),
            'raw_payload_matches_parsed_message': all(json.loads(base64.b64decode(row['raw_base64'], validate=True)) == row['message'] for row in relevant) if relevant else None,
            'scope': 'Somente linhas que têm campo message; n=0 é não aplicável, não um teste de bytes do proxy.',
        }
    drops = {row['sequence'] for row in logs['proxy'] if row['event'] == 'drop_injected'}
    counts, table = collections.Counter(), []
    for seq, emission in sorted(sent.items()):
        packet = emission['message']
        group = sorted(receptions.get(seq, []), key=lambda row: row['mono_ns'])
        same_domain = packet['session'] == config['session'] and packet['clock_domain'] == config['session']
        receipt = group[0]['mono_ns'] if group else None
        if not group:
            status = 'no_reception_observed'
        elif not same_domain:
            status = 'clock_or_session_mismatch'
        else:
            status = 'within_declared_deadline' if receipt <= packet['expires_mono_ns'] else 'late'
        counts[status] += 1
        table.append({
            'sequence': seq,
            'emitter_event': emission['event'],
            'emission_recorded_ns': emission['mono_ns'],
            'issued_mono_ns': packet['issued_mono_ns'],
            'expires_mono_ns': packet['expires_mono_ns'],
            'first_receipt_mono_ns': receipt,
            'receptions_including_duplicates': len(group),
            'declared_clock_and_session_compatible': same_domain,
            'first_receipt_status': status,
            'drop_injected_recorded': seq in drops,
            'source_packet_sha256': hashlib.sha256(base64.b64decode(emission['raw_base64'], validate=True)).hexdigest(),
            'R030_reference_state': None,
            'R030_reference_state_reason': 'Não existe equivalência declarada entre a configuração de controle R010 e o estado binário R030.',
        })
    files = ['emitter.jsonl', 'proxy.jsonl', 'receiver.jsonl', 'configuracao.json', 'resumo_transporte.json', 'processos.json']
    report = {
        'scope': 'Leitura programática integral de três JSONL e três JSON selecionados do pacote recebido; sem executar fontes.',
        'source_counts': {name: {'rows': len(rows), 'events': dict(collections.Counter(row['event'] for row in rows)), 'top_level_keys': dict(collections.Counter(key for row in rows for key in row))} for name, rows in logs.items()},
        'sent_events': len(sent_rows),
        'sent_sequence_complete_0_through_799': set(sent) == set(range(800)),
        'receiver_events': sum(map(len, receptions.values())),
        'unique_received_sequences': len(receptions),
        'duplicate_receptions_beyond_first': sum(len(group) - 1 for group in receptions.values()),
        'first_receipt_counts': dict(counts),
        'missing_receptions_match_deliberate_drop_ids': set(sent) - set(receptions) == drops,
        'raw_consistency': raw_consistency,
        'declared_machine': config['machine'],
        'received_summary_X9_measured': received_summary['X9_measured'],
        'declared_process_exit_codes': [row['exitcode'] for row in processes['children']],
        'interpretation': 'Classificação condicional ao relógio/sessão declarados; não é autenticação retrospectiva do host nem estimativa física/populacional.',
        'denominator_limitation': 'Eventos sent, sem started durável pré-envio neste log. Não reclassificados como todas as solicitações iniciadas.',
        'state_limitation': 'Sem estado de referência binário R030 válido por solicitação; todos permanecem desconhecidos para esse protocolo.',
        'files': [{'name': name, 'bytes': (source / name).stat().st_size, 'sha256': hashlib.sha256((source / name).read_bytes()).hexdigest()} for name in files],
    }
    (out / 'RECONTAGEM_HISTORICA.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    (out / 'EMISSOES_E_PRIMEIRA_RECEPCAO.json').write_text(json.dumps(table, ensure_ascii=False, indent=2) + '\n')
    with (out / 'EMISSOES_E_PRIMEIRA_RECEPCAO.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    print(json.dumps({key: report[key] for key in ['sent_events', 'receiver_events', 'unique_received_sequences', 'duplicate_receptions_beyond_first', 'first_receipt_counts', 'missing_receptions_match_deliberate_drop_ids', 'raw_consistency']}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
