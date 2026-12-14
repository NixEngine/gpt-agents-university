"""Read one archived CSV record. Does not execute a numerical simulation."""
import base64,csv,hashlib,json,os,sys,time,uuid
from pathlib import Path

def emit(value):
    sys.stdout.buffer.write(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n');sys.stdout.buffer.flush()

def main():
    request=json.loads(sys.stdin.buffer.read());mode=request['mode']
    if mode=='error':
        sys.stderr.write('CONTROLLED_PRODUCER_ERROR before source read\n');return 7
    if mode=='empty':return 0
    if mode=='malformed':
        sys.stdout.buffer.write(b'{"controlled_malformed":\n');sys.stdout.buffer.flush();return 0
    if mode in {'cancel','silent'}:
        sys.stderr.write('CONTROLLED_'+mode.upper()+'_WAIT\n');sys.stderr.flush();time.sleep(60);return 0
    if mode=='delay':time.sleep(request['controlled_delay_s'])
    path=Path(request['source_path']);raw=path.read_bytes();source_hash=hashlib.sha256(raw).hexdigest()
    if source_hash!=request['expected_source_sha256']:raise ValueError('source hash mismatch')
    lines=raw.splitlines(keepends=True);header=next(csv.reader([lines[0].decode()]))
    selected=None
    for rowbytes in lines[1:]:
        row=dict(zip(header,next(csv.reader([rowbytes.decode()]))))
        if int(row['case_id'])==request['case_id'] and int(row['k'])==request['k']:
            selected=(row,rowbytes);break
    if selected is None:raise ValueError('record not found')
    row,rowbytes=selected
    claim={'ns':time.monotonic_ns(),'clock_id':'python.monotonic_ns.producer_child','epoch_id':str(uuid.uuid4())}
    emit({'schema':'R033.archived-record.v1','attempt_id':request['attempt_id'],'packet_id':request['attempt_id']+'-R1',
          'case_id':request['case_id'],'k':request['k'],'source_sha256':source_hash,
          'raw_row_base64':base64.b64encode(rowbytes).decode(),'row_sha256':hashlib.sha256(rowbytes).hexdigest(),
          'record':row,'signal':{'name':'outlet_increment_kg','value':row['outlet_increment_kg'],'unit':'kg_per_archived_step'},
          'packet_creation_claim':claim,'producer_pid_claim':os.getpid(),
          'scope':'immutable_simulation_record','physical_current_state':None,'fresh_physical_observation':'not_demonstrated'})
    return 0

if __name__=='__main__':sys.exit(main())
