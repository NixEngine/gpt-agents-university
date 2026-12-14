#!/usr/bin/env python3
"""Finite local SQLite contract checks; no embeddings model, GPU or network."""
from pathlib import Path
import argparse,datetime,hashlib,json,math,os,sqlite3,struct,sys
ROOT=Path(__file__).resolve().parent
def h(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);a=ap.parse_args();out=ROOT/a.output
 out.mkdir(exist_ok=False);(out/'objects').mkdir();trace=(out/'sql_trace.log').open('w')
 db=sqlite3.connect(out/'corpus.sqlite');db.set_trace_callback(lambda s:trace.write(s+'\n'))
 db.execute('PRAGMA foreign_keys=ON');db.execute('PRAGMA journal_mode=WAL');db.executescript((ROOT/'sqlite_schema.sql').read_text())
 report={'schema':'R038.sqlite-test.v1','started_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sqlite_version':sqlite3.sqlite_version,'python':sys.version,'x9_execution':False,'embedding_model_executed':False,'postgres_executed':False,'gpu_executed':False,'cases':[]}
 def check(name,fn):
  try:detail=fn();passed=True;error=None
  except Exception as e:detail=None;passed=False;error={'type':type(e).__name__,'message':str(e)}
  row={'id':name,'passed':passed,'detail':detail,'error':error};report['cases'].append(row);print(json.dumps(row,ensure_ascii=False))
 def eq(actual,expected):
  assert actual==expected,(actual,expected)
  return {'actual':actual,'expected':expected}
 def rejects(fn,exc=sqlite3.IntegrityError):
  db.execute('SAVEPOINT negative_case')
  try:
   fn()
  except exc as e:
   db.execute('ROLLBACK TO negative_case');db.execute('RELEASE negative_case')
   return {'expected_exception':type(e).__name__,'message':str(e)}
  else:
   db.execute('ROLLBACK TO negative_case');db.execute('RELEASE negative_case');raise AssertionError('Expected rejection absent')
 def artifact(data,declared=None):
  digest=h(data)
  if declared is not None and declared!=digest:raise ValueError('artifact digest mismatch')
  uri='objects/'+digest+'.bin';existing=db.execute('SELECT byte_length,storage_uri FROM artifact WHERE sha256=?',(digest,)).fetchone()
  if existing:
   assert existing==(len(data),uri)
   assert (out/uri).read_bytes()==data
  else:
   (out/uri).write_bytes(data);db.execute('INSERT INTO artifact VALUES(?,?,?,?,?)',(digest,len(data),'application/octet-stream',uri,'2026-12-14T06:00:00Z'))
  return digest
 raw=artifact(b'alpha beta\n');raw2=artifact(b'alpha beta gamma\n')
 db.executemany('INSERT INTO source VALUES(?,?,?,?)',[('doc-a','fixture://a','GPT.2031','public'),('doc-b','fixture://b','GPT.2031','integral_only')])
 db.executemany('INSERT INTO revision VALUES(?,?,?,?,?,?)',[('a1','doc-a',1,raw,None,'2026-12-14T06:00:00Z'),('b1','doc-b',1,raw,None,'2026-12-14T06:00:00Z')])
 db.execute('INSERT INTO active_revision VALUES(?,?)',('doc-a','a1'))
 db.execute('INSERT INTO extraction VALUES(?,?,?,?,?,?,?)',('ext-a1','a1',raw,h(b'plain_utf8_v1'),'complete',1,1))
 db.execute('INSERT INTO extraction VALUES(?,?,?,?,?,?,?)',('ext-b1','b1',raw,h(b'plain_utf8_v1'),'complete',1,1))
 chunk=b'alpha';cid=h(chunk);db.execute('INSERT INTO chunk VALUES(?,?,?)',(cid,chunk.decode(),len(chunk)))
 db.execute('INSERT INTO occurrence VALUES(?,?,?,?,?,?,?)',('occ-a','ext-a1',cid,0,5,1,'{}'))
 db.execute('INSERT INTO occurrence VALUES(?,?,?,?,?,?,?)',('occ-b','ext-b1',cid,0,5,1,'{}'))
 profiles=[]
 for rev in ['fixture-v1','fixture-v2']:
  conf={'model_id':'synthetic:test_only','model_revision':rev,'weights_sha256':h(rev.encode()),'preprocessing_sha256':h(b'fixture-no-transform'),'dimensions':3,'dtype':'float32-le','normalization':'none','distance':'l2','purpose':'test_fixture'}
  pid=h(canonical(conf));profiles.append(pid);db.execute('INSERT INTO embedding_profile VALUES(?,?,?,?,?,?,?,?,?,?,?)',(pid,conf['model_id'],rev,conf['weights_sha256'],conf['preprocessing_sha256'],3,'float32-le','none','l2','test_fixture',canonical(conf).decode()))
 def embed(pid,values):
  if any(type(x) not in (int,float) or not math.isfinite(x) for x in values):raise ValueError('embedding must contain finite numbers')
  b=struct.pack('<'+'f'*len(values),*values)
  if not all(math.isfinite(x) for x in struct.unpack('<'+'f'*len(values),b)):raise ValueError('float32 conversion non-finite')
  db.execute('INSERT INTO embedding VALUES(?,?,?,?,?)',(pid,cid,len(values),b,h(b)))
 embed(profiles[0],[0.,1.,2.]);embed(profiles[1],[0.,1.,2.])
 db.commit()
 check('S01_schema',lambda:eq(db.execute('SELECT version FROM schema_version').fetchone()[0],'R038.corpus.v1'))
 check('S02_foreign_keys',lambda:eq(db.execute('PRAGMA foreign_keys').fetchone()[0],1))
 check('S03_idempotent_artifact',lambda:eq((artifact(b'alpha beta\n'),db.execute('SELECT count(*) FROM artifact').fetchone()[0]),(raw,2)))
 check('S04_wrong_declared_hash',lambda:rejects(lambda:artifact(b'altered',raw),ValueError))
 check('S05_distinct_origins_same_bytes',lambda:eq(db.execute('SELECT count(*),count(DISTINCT raw_sha256) FROM revision').fetchone(),(2,1)))
 check('S06_occurrences_not_content_count',lambda:eq((db.execute('SELECT count(*) FROM occurrence').fetchone()[0],db.execute('SELECT count(*) FROM chunk').fetchone()[0]),(2,1)))
 check('S07_bad_occurrence_span',lambda:rejects(lambda:db.execute('INSERT INTO occurrence VALUES(?,?,?,?,?,?,?)',('bad-span','ext-a1',cid,0,4,1,'{}'))))
 check('S08_missing_chunk',lambda:rejects(lambda:db.execute('INSERT INTO occurrence VALUES(?,?,?,?,?,?,?)',('missing','ext-a1','0'*64,0,5,1,'{}'))))
 def revision_keep():
  db.execute('INSERT INTO revision VALUES(?,?,?,?,?,?)',('a2','doc-a',2,raw2,'a1','2026-12-14T06:01:00Z'));db.execute('UPDATE active_revision SET revision_id=? WHERE source_id=?',('a2','doc-a'))
  return eq((db.execute('SELECT count(*) FROM revision WHERE source_id=?',('doc-a',)).fetchone()[0],db.execute('SELECT revision_id FROM active_revision WHERE source_id=?',('doc-a',)).fetchone()[0]),(2,'a2'))
 check('S09_revisions_retained',revision_keep)
 check('S10_cross_source_active_pointer',lambda:rejects(lambda:db.execute('UPDATE active_revision SET revision_id=? WHERE source_id=?',('b1','doc-a'))))
 check('S11_cross_source_parent',lambda:rejects(lambda:db.execute('INSERT INTO revision VALUES(?,?,?,?,?,?)',('a3','doc-a',3,raw2,'b1','2026-12-14T06:02:00Z'))))
 check('S12_same_dimension_different_profiles',lambda:eq(db.execute('SELECT count(*),count(DISTINCT profile_id) FROM embedding WHERE chunk_sha256=?',(cid,)).fetchone(),(2,2)))
 check('S13_profile_immutable',lambda:rejects(lambda:db.execute('UPDATE embedding_profile SET dimensions=4 WHERE profile_id=?',(profiles[0],))))
 def bad_embedding(dim,data):
  fresh=b'fresh';freshid=h(fresh)
  db.execute('INSERT INTO chunk VALUES(?,?,?)',(freshid,fresh.decode(),len(fresh)))
  db.execute('INSERT INTO embedding VALUES(?,?,?,?,?)',(profiles[0],freshid,dim,data,h(data)))
 check('S14_dimension_mismatch',lambda:rejects(lambda:bad_embedding(4,b'\0'*16)))
 check('S15_vector_byte_length',lambda:rejects(lambda:bad_embedding(3,b'\0'*8)))
 check('S16_nonfinite_embedding',lambda:rejects(lambda:embed(profiles[0],[0.,float('nan'),2.]),ValueError))
 def observation(oid,state,value):db.execute('INSERT INTO observation VALUES(?,?,?,?,?,?,?,?,?)',(oid,'run-fixture','epoch-fixture','consumption','byte',state,value,'direct' if state=='present' else 'none',raw))
 def obs_zero():
  observation('zero','present',0.);observation('missing','absent',None)
  return eq(db.execute('SELECT observation_id,value_state,value_real FROM observation ORDER BY observation_id').fetchall(),[('missing','absent',None),('zero','present',0.0)])
 check('S17_zero_and_absent',obs_zero)
 check('S18_absent_with_value',lambda:rejects(lambda:observation('bad-absent','absent',1.)))
 check('S19_present_without_value',lambda:rejects(lambda:observation('bad-present','present',None)))
 check('S20_infinite_measurement',lambda:rejects(lambda:observation('bad-inf','present',float('inf'))))
 check('S21_revision_immutable',lambda:rejects(lambda:db.execute('UPDATE revision SET raw_sha256=? WHERE revision_id=?',(raw2,'a1'))))
 def rollback_unit():
  db.execute('SAVEPOINT atomic_batch')
  try:
   db.execute('INSERT INTO source VALUES(?,?,?,?)',('rollback-only','fixture://rollback','GPT.2031','public'))
   db.execute('INSERT INTO revision VALUES(?,?,?,?,?,?)',('invalid','no-source',1,raw,None,'2026-12-14T06:00:00Z'))
  except sqlite3.IntegrityError as e:
   db.execute('ROLLBACK TO atomic_batch');db.execute('RELEASE atomic_batch')
   return {'rows_after_rollback':eq(db.execute('SELECT count(*) FROM source WHERE source_id=?',('rollback-only',)).fetchone()[0],0),'expected_exception':str(e)}
  raise AssertionError('Expected atomic batch failure absent')
 check('S22_atomic_batch_rollback',rollback_unit)
 db.commit()
 check('S23_integrity',lambda:eq((db.execute('PRAGMA integrity_check').fetchone()[0],db.execute('PRAGMA foreign_key_check').fetchall()),('ok',[])))
 report['passed']=sum(c['passed'] for c in report['cases']);report['total']=len(report['cases']);report['finished_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 db.execute('PRAGMA wal_checkpoint(TRUNCATE)');db.close();trace.close()
 (out/'RESULTS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 return 0 if report['passed']==report['total'] else 1
if __name__=='__main__':sys.exit(main())
