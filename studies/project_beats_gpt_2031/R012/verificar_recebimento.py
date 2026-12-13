#!/usr/bin/env python3
"""Read-only archive integrity review; no received program is executed."""
from pathlib import Path
import hashlib,json,zipfile
R=Path(__file__).resolve().parent
P=R/'recebido'
published=json.loads((P/'MANIFESTO_PUBLICADO_SHA256.json').read_text())
raw=json.loads((P/'MANIFESTO_LOCAL_BRUTO_SHA256.json').read_text())
archive=P/'Retorno_X9_Gemini_Completo.zip'
checks=[]
with zipfile.ZipFile(archive) as z:
 names=set(z.namelist());declared={r['member'] for r in published['zip_members']}
 for row in published['zip_members']:
  b=z.read(row['member']);checks.append({'member':row['member'],'size_matches':len(b)==row['bytes'],'hash_matches':hashlib.sha256(b).hexdigest()==row['sha256']})
 prefix='GPT2031-X9-R009-20261213/'
 raw_comparison=[]
 for row in raw['files']:
  name=prefix+row['path'];b=z.read(name) if name in names else None
  raw_comparison.append({'path':row['path'],'present_in_published_zip':b is not None,'same_bytes_as_declared_raw':hashlib.sha256(b).hexdigest()==row['sha256'] if b is not None else None,'raw_bytes':row['bytes'],'published_bytes':len(b) if b is not None else None})
 extra=sorted(names-{prefix+r['path'] for r in raw['files']})
 out={'status':'PASS' if names==declared and all(x['size_matches'] and x['hash_matches'] for x in checks) else 'FAIL','published_members':len(names),'declared_published_members':published['zip_member_count'],'unlisted_members':sorted(names-declared),'missing_members':sorted(declared-names),'published_checks':checks,'raw_local_manifest_count':raw['file_count'],'raw_comparison':raw_comparison,'extra_members_after_raw_manifest':extra,'byte_identity_to_raw_count':sum(x['same_bytes_as_declared_raw'] is True for x in raw_comparison),'changed_since_raw_manifest_count':sum(x['same_bytes_as_declared_raw'] is False for x in raw_comparison),'received_archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'source_authenticity_limit':'Hashes verify received bytes against the supplied published manifest. Original pre-redaction bytes and independent physical-host attestation are not provided.','redaction_declared_by_operator':'Absolute path prefixes replaced by neutral tokens; records/timestamps reported preserved.'}
 (R/'VERIFICACAO_RECEBIMENTO.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k not in ['published_checks','raw_comparison']},ensure_ascii=False,indent=2))
 print(json.dumps({'changed_paths':[x['path'] for x in raw_comparison if x['same_bytes_as_declared_raw'] is False]},ensure_ascii=False))
 if out['status']!='PASS':raise SystemExit(1)
