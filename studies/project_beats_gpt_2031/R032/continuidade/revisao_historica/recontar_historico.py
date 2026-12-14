#!/usr/bin/env python3
"""Leitura independente de registros selecionados; nenhum código do pacote é executado."""
from pathlib import Path
from collections import Counter
import hashlib, json

ROOT=Path('/workspace/scratch/55d54173ee99/gpt2031/R032')
SOURCE=ROOT/'fontes/udp_r010_recebido'
OUT=ROOT/'continuidade/revisao_historica'

def keypaths(x,prefix=''):
    if isinstance(x,dict):
        for k,v in x.items():
            path=prefix+'.'+k if prefix else k
            yield path
            yield from keypaths(v,path)
    elif isinstance(x,list):
        for v in x:yield from keypaths(v,prefix+'[]')

def main():
    names=['emitter.jsonl','receiver.jsonl','proxy.jsonl','configuracao.json','resumo_transporte.json','processos.json']
    docs={}
    for name in names:
        raw=(SOURCE/name).read_text()
        docs[name]=[json.loads(s) for s in raw.splitlines() if s.strip()] if name.endswith('.jsonl') else json.loads(raw)
    receipt=ROOT/'fontes/RECIBO_GEMINI_R010_R011.md'
    receipt_text=receipt.read_text()
    session=docs['configuracao.json']['session']
    sent=[x for x in docs['emitter.jsonl'] if x.get('event')=='sent']
    rx=[x for x in docs['receiver.jsonl'] if x.get('event')=='received_and_evaluated']
    proxy=docs['proxy.jsonl']
    first={}
    for x in sorted(rx,key=lambda x:(x['mono_ns'],x['record'])):
        first.setdefault(x['message']['sequence'],x)
    sent_ids={x['message']['sequence'] for x in sent}
    cats={'no_prazo':[],'tardia':[],'incompativel':[]}
    for seq,x in sorted(first.items()):
        m=x['message']
        if m.get('clock_domain')!=session or m.get('session')!=session:k='incompativel'
        elif x['mono_ns']<=m['expires_mono_ns']:k='no_prazo'
        else:k='tardia'
        cats[k].append(seq)
    absent=sorted(sent_ids-set(first))
    drops=[x for x in proxy if x.get('event')=='drop_injected']
    forwarded=[x for x in proxy if x.get('event')=='forwarded']
    paths=sorted({p for doc in docs.values() for p in keypaths(doc)})
    explicit_keys=[p for p in paths if any(term in p.rsplit('.',1)[-1].lower() for term in ['started','cancel','ground_truth','groundtruth','state_reference','state_ref','valid_state','binary_reference'])]
    files=[SOURCE/n for n in names]+[receipt]
    result={
      'scope':'Leitura programática de três JSONL, três JSONs e um recibo; não se declara leitura dos325membros do ZIP.',
      'zip_sha256_in_receipt':'d8eba9566fedc61d66ded0a3699854fdc5d4426a51483c8a4e91a4489dc40428',
      'zip_rehashed_in_this_review':False,'source_code_or_model_executed':False,
      'inputs':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
      'jsonl_event_counts':{n:dict(Counter(x.get('event') for x in docs[n])) for n in names[:3]},
      'counts':{'emitter_sent':len(sent),'emitter_unique_sequence':len(sent_ids),'receiver_records':len(rx),'receiver_unique_sequence':len(first),'receiver_duplicates_beyond_first':len(rx)-len(first),'proxy_drop_records':len(drops),'proxy_drop_unique_sequence':len({x['sequence'] for x in drops}),'proxy_forwarded':len(forwarded),'proxy_duplicate_forwards':sum(bool(x.get('duplicate')) for x in forwarded),'first_received_compatible_on_time':len(cats['no_prazo']),'first_received_compatible_late':len(cats['tardia']),'first_received_incompatible':len(cats['incompativel']),'sent_without_receipt':len(absent)},
      'method':{'first_receipt':'Menor mono_ns por message.sequence; desempate record.','compatible':'message.clock_domain == configuracao.session E message.session == configuracao.session','on_time':'receiver.mono_ns <= message.expires_mono_ns, somente após compatibilidade','exclusions':'Prazo não implica validade semântica ou física; não reexecuta políticas.'},
      'sequence_categories':{**cats,'ausente':absent},
      'incompatible_details':[{'sequence':q,'session':first[q]['message'].get('session'),'clock_domain':first[q]['message'].get('clock_domain')} for q in cats['incompativel']],
      'reconciliation':{'sent_partition':len(cats['no_prazo'])+len(cats['tardia'])+len(cats['incompativel'])+len(absent)==len(sent_ids),'received_partition':len(first)+(len(rx)-len(first))==len(rx),'absent_equal_proxy_drop_sequences':set(absent)=={x['sequence'] for x in drops},'no_unsent_received_sequences':set(first)<=sent_ids},
      'provenance_discrepancy':{'config_machine':docs['configuracao.json'].get('machine'),'summary_X9_measured':docs['resumo_transporte.json'].get('X9_measured'),'summary_model_inference_executed':docs['resumo_transporte.json'].get('model_inference_executed'),'receipt_attributes_execution_to_X9':True,'receipt_UDP_counts_text_present':'800' in receipt_text and '745' in receipt_text,'interpretation':'O recibo externo atribui execução à X9, enquanto os metadados internos selecionados mantêm executor_not_X9 e X9_measured=false. Registra-se divergência de proveniência; não se conclui causa, fraude, qual máquina executou, nem se o campo ficou desatualizado.'},
      'missing_requested_instrumentation':{'explicit_pre_send_started_or_cancel_or_binary_reference_key_matches':explicit_keys,'packet_message_key_union':sorted({k for x in sent+rx for k in x['message']}),'assessment':'Não há nos registros selecionados campo explícito de início/cancelamento pré-envio nem referência binária independente de estado válido. conditions e semantic_violations são avaliações internas registradas e não substituem essa referência independente. O ciclo de vida narrativo do recibo não preenche timestamps por tarefa ou pacote. Ausência neste recorte não prova ausência no pacote inteiro.'}
    }
    OUT.mkdir(parents=True,exist_ok=True)
    dest=OUT/'RECONTAGEM_INDEPENDENTE.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result['counts'],ensure_ascii=False,indent=2))
    print('Campos explícitos encontrados:',explicit_keys)

if __name__=='__main__':main()
