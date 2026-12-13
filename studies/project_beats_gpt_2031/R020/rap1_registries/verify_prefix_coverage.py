"""Verify content equivalence; never claim this computation is semantic reading."""
from pathlib import Path
import hashlib
import json

BASE = Path('/workspace/scratch/6cf1ec619e6f/recovery/GPT2031_R019/rap1')
OUT = Path(__file__).resolve().parent
VERSIONS = [
    ('0.630.1', '1lVQk8-mYLXDgOHMMBzC3HdgveaR0LVcP', 'aee28a234bd83f528932b19fc2d6e6dc15352cb8bd5f0beaf4fa270daf825a64'),
    ('0.632.1', '1BCgu_kArHARmHFYY1SPn6ZITWgn8mMHk', 'd7dab38350ec08ab375f110c648f05eef0484cd2c71fd223365b33dd3c18c99b'),
    ('0.633.1', '1LAxG6iZ0qKjNvy-audsts3iS57mPbD4S', 'a2abe84777b243f9db5d75d525f0abb08474ec044e2b5a789afec28ee8961b1b'),
]
digest = lambda b: hashlib.sha256(b).hexdigest()
meta = {x['id']:x for x in json.loads((OUT/'drive_metadata_current.json').read_text())}
records = []
data = []
for version, file_id, expected in VERSIONS:
    raw = (BASE/(file_id+'.raw.txt')).read_bytes()
    assert digest(raw) == expected
    assert meta[file_id]['sha256_checksum'] == expected
    assert int(meta[file_id]['size']) == len(raw)
    data.append(raw)
    records.append({'version':version,'file_id':file_id,'bytes':len(raw),
                    'lines':len(raw.decode('utf-8').splitlines()),'sha256':expected,
                    'current_drive_sha256_matches':True,'current_drive_size_matches':True})

prior = BASE/'registry_reading'
manifest = json.loads((prior/'manifest_reading.json').read_text())
ledger_bytes = (prior/'coverage.json').read_bytes()
coverage = json.loads(ledger_bytes)
expected_ledger_sha = next(x['sha256'] for x in manifest['artifacts'] if x['path']=='coverage.json')
assert digest(ledger_bytes)==expected_ledger_sha
assert coverage['source_sha256_after_reading']==records[-1]['sha256']
assert coverage['sha256']==records[-1]['sha256']
assert coverage['complete'] is True and coverage['status']=='completed_integral_sequential_reading'
ranges=coverage['observed_ranges']
assert len(ranges)==manifest['read_blocks']==37
nextline=1
for first,last in ranges:
    assert first==nextline and first<=last
    nextline=last+1
assert nextline-1==coverage['lines']==records[-1]['lines']==7662
mapping=[]
for i in (0,1):
    old=data[i];new=data[-1]
    assert new[:len(old)]==old
    old_lines=old.decode('utf-8').splitlines()
    new_lines=new.decode('utf-8').splitlines()
    assert new_lines[:len(old_lines)]==old_lines
    assert old.endswith(b'\n')
    mapping.append({'version':records[i]['version'],'target_file_id':records[i]['file_id'],
       'target_lines':[1,len(old_lines)],'source_file_id':records[-1]['file_id'],
       'source_lines':[1,len(old_lines)],'byte_interval_zero_based_half_open':[0,len(old)],
       'exact_full_byte_prefix':True,'all_mapped_lines_identical':True,
       'coverage_basis':'R019 sequential read ledger + R020 exact binary/line equivalence',
       'new_semantic_lines_read_in_R020_by_this_transfer':0})
assert data[1].startswith(data[0])
deltas=[]
for i,j in ((0,1),(1,2)):
    suffix=data[j][len(data[i]):]
    assert data[j].startswith(data[i])
    deltas.append({'from':records[i]['version'],'to':records[j]['version'],
       'changed_old_bytes':0,'deleted_old_lines':0,'added_bytes':len(suffix),
       'added_lines':len(suffix.decode('utf-8').splitlines()),
       'new_line_interval':[records[i]['lines']+1,records[j]['lines']],
       'suffix_sha256':digest(suffix),
       'already_covered_by_R019_latest_registry_reading':True})
proof={'scope':'Coverage correction only; no reading/execution of sources indexed by these registries.',
       'versions':records,'prior_ledger':{'path':'R019/rap1/registry_reading/coverage.json',
          'sha256':digest(ledger_bytes),'contiguous_intervals':ranges,'line_count':7662,
          'read_blocks':37,'status':coverage['status']},
       'mapping':mapping,'deltas':deltas,
       'older_document_occurrence_lines_covered':14974,
       'new_unique_content_lines_added_by_coverage_transfer':0,
       'new_full_re_reading_of_older_documents_claimed':False,
       'indexed_sources_read_or_executed_in_R020':False}
(OUT/'PREFIX_COVERAGE_PROOF.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'verified':True,'covered_occurrence_lines':14974,
 'new_unique_content_lines':0,'prior_read_intervals':37,'deltas':deltas},ensure_ascii=False,indent=2))
