#!/usr/bin/env python3
"""Regenerate a metadata-only catalogue from preserved Git API responses."""
import collections
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / 'originais_privados/METADADOS_GIT_COMPLETOS_R038.json'
OUT = HERE / 'CATALOGO_FONTES_R038.json'

def payload(response):
    assert response['status'] == 'fulfilled', response['status']
    value = response['value']
    assert not value.get('isError', False)
    return json.loads(value['structuredContent']['content'])

def main():
    source = json.loads(RAW.read_text())
    commit = payload(source['base_commit'])['sha']
    root = payload(source['root_directory'])
    repository = 'NixEngine/gpt-agents-university'
    rows = []
    def add(path, sha, size):
        rows.append(dict(source_id='github:'+repository+':'+path,
                         version_id=commit+':'+path,
                         uri=f'https://github.com/{repository}/blob/{commit}/{path}',
                         provider='github', repository=repository,
                         commit=commit, path=path, byte_size=size,
                         git_blob_sha=sha, sha256=None,
                         verification_status='provider_metadata_only',
                         content_read_this_round=False,
                         content_bytes_verified_this_round=False,
                         extracted=False, embedded=False))
    for row in root:
        if row['type'] == 'file':
            add(row['path'], row['sha'], row['size'])
    for entry in source['subtrees']:
        tree = payload(entry['response'])
        assert tree.get('truncated') is False
        assert tree['sha'] == entry['directory']['sha']
        for row in tree['tree']:
            if row['type'] == 'blob':
                add(entry['directory']['path']+'/'+row['path'], row['sha'], row['size'])
    rows.sort(key=lambda row: row['path'])
    assert len({row['path'] for row in rows}) == len(rows)
    size_by_blob = {}
    for row in rows:
        previous = size_by_blob.setdefault(row['git_blob_sha'], row['byte_size'])
        assert previous == row['byte_size']
    directories = sorted(entry['name'] for entry in root if entry['type'] == 'dir')
    document = dict(
        schema_version='gpt2031-source-discovery/1.0.0',
        round='R038', snapshot_commit=commit,
        scope='Only studies/project_beats_gpt_2031 at the pinned commit; not the complete GAU/BVG corpus.',
        derivation='Metadata obtained by root directory listing plus all 35 untruncated recursive subtree responses; original file bodies not fetched by this catalogue operation.',
        acquisition_raw_sha256=hashlib.sha256(RAW.read_bytes()).hexdigest(),
        directories=directories,
        counts=dict(directories=len(directories), path_occurrences=len(rows),
                    distinct_git_blobs=len(size_by_blob),
                    logical_bytes=sum(row['byte_size'] for row in rows),
                    distinct_blob_bytes=sum(size_by_blob.values()),
                    empty_path_occurrences=sum(row['byte_size']==0 for row in rows)),
        entries=rows,
        external_source_locators=[
            dict(label='Bancada GPT.2031 BVG', provider='google_drive', id='1m49dqHPaa4GXJKxEwa1huu2PG4j5i5Lu', status='folder_locator_not_recursively_catalogued'),
            dict(label='R038 BVG', provider='google_drive', id='1bJFTElXTwtigFMpReQ1QRQGhTKZgAYyK', status='current_round_destination'),
            dict(label='R016/R017 X9 receipt read in R038', provider='google_drive', id='1IjpUfisid8RZ1ijeMjz86HtXWwrcjYcF', status='receipt_read_linked_artifacts_not_verified'),
            dict(label='R016/R017 X9 ZIP named by receipt', provider='google_drive', id='1wsz2G6059VnNhxK-aRRChqeriZOMq59e', status='unfetched', declared_sha256='6351e28615a3f8a07b5088e54faf05d9fa28d2b6175124f6c09247545c5b5c3d'),
            dict(label='Gemini embeddings POC receipt', provider='google_drive', id='1cxGHpMiU7zwvtT0g1gjNjZjHU4Xl5Ycr', status='receipt_read_linked_database_not_verified'),
            dict(label='Local Relativity POC database named by receipt', provider='google_drive', id='1F4d0XhN91KtXHLaKACu1-q-taH4_zISo', status='unfetched', declared_dimension=768),
            dict(label='RAG Ethernet', provider='google_drive', id='1svZ4O3e9woqeT5SsZ4wW_u10JkJcMbzZ', status='README_read_in_R037_index_not_executed', declared_dimension=384),
            dict(label='B777 simulator', provider='google_drive', id='1OYVLJwp0hDLcFqok7j0JNUiPw-bg-i2R', status='report_and_selected_code_read_in_R037_not_executed'),
            dict(label='Ethernet corpus', provider='google_drive', id='19Uzg8d6jj4EtYopKuS7C1J5n4ezFaodZ', status='locator_only'),
        ],
        open_coverage=[
            'R001 and R014–R017 are not separate directories in this prefix snapshot. This does not establish absence from the project; R016/R017 have a separately located X9 receipt.',
            'This inventory does not include all Drive originals, private integral packages, mural contributions, other GAU prefixes, chips/cables documents or Tesla sources.',
            'Catalogued does not mean downloaded, hash-verified, extracted, chunked, embedded or queryable. Each ingestion stage needs its own receipt.',
            'Git blob SHA and declared byte size are provider metadata; calculate SHA-256 after obtaining bytes. Keep every path occurrence even when Git blobs coincide.',
            'R038 itself is not in the pinned prior commit; ingest the subsequent R038 publication as a separate versioned source set.'
        ])
    OUT.write_text(json.dumps(document, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(document['counts'], ensure_ascii=False))

if __name__ == '__main__':
    main()
