#!/usr/bin/env python3
"""Package frozen R034 evidence in separate public and private editions.

Reads existing bytes only. Does not run a study, model, producer, review, or upload.
Archives, metadata, and staging directories are created exclusively outside R034.
"""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


PREFIX = Path('studies/project_beats_gpt_2031')
CASE_REL = Path('R031/drenagem/resultados/passos/case_32_steps.csv')
CASE_BYTES = 8797281
CASE_SHA256 = '456c648f776d9fef8f4dddbb7a37a36683a125ed3d9df4b6ecbda045a027dae1'
PRIVATE_COMPONENT = 'originais_privados'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def write_exclusive(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as fp:
        fp.write(data)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--destination-parent', type=Path,
                        help='Parent for publicacao_034, integral_034, ZIPs, and metadata; default project-root.')
    args = parser.parse_args()
    root = args.project_root.resolve()
    destination = (args.destination_parent or root).resolve()
    round_root = root / 'R034'
    if not round_root.is_dir():
        raise SystemExit('R034 input directory is missing')
    if destination == round_root or round_root in destination.parents:
        raise SystemExit('Destination must remain outside the frozen R034 input tree')
    if not destination.is_dir():
        raise SystemExit('Destination parent must already exist')

    editions = [
        {'name': 'publica', 'staging': destination / 'publicacao_034',
         'archive': destination / 'GPT2031_R034_PUBLICO.zip',
         'metadata': destination / 'R034_PUBLICO_ARCHIVE_METADATA.json',
         'manifest_rel': Path('R034/MANIFESTO_R034_PUBLICO.json'), 'include_private': False},
        {'name': 'integral_bvg', 'staging': destination / 'integral_034',
         'archive': destination / 'GPT2031_R034_INTEGRAL_BVG.zip',
         'metadata': destination / 'R034_INTEGRAL_ARCHIVE_METADATA.json',
         'manifest_rel': Path('R034/MANIFESTO_R034_INTEGRAL.json'), 'include_private': True},
    ]
    destinations = [e[k] for e in editions for k in ('staging', 'archive', 'metadata')]
    collisions = [str(p) for p in destinations if p.exists()]
    if collisions:
        raise SystemExit('Exclusive creation refused; paths already exist: ' + ', '.join(collisions))

    inputs = []
    omitted_bytecode = []
    for path in sorted(round_root.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if '__pycache__' in rel.parts:
            omitted_bytecode.append(rel.as_posix())
            continue
        inputs.append((path, rel))
    inputs.append((root / CASE_REL, CASE_REL))
    for e in editions:
        if any(rel == e['manifest_rel'] for _, rel in inputs):
            raise SystemExit('Reserved staging manifest path already exists in source: ' + str(e['manifest_rel']))

    # This exact dependency is a complete archived simulation result, not a new execution.
    dependency = (root / CASE_REL).read_bytes()
    if len(dependency) != CASE_BYTES or sha256(dependency) != CASE_SHA256:
        raise SystemExit('The complete case_32 dependency does not match its frozen size/hash')

    # Read every input once so both editions receive the same frozen bytes.
    content = []
    for path, rel in inputs:
        data = dependency if rel == CASE_REL else path.read_bytes()
        content.append((rel, data))

    metadata_results = []
    for e in editions:
        e['staging'].mkdir(exist_ok=False)
        rows = []
        private_omitted = 0
        for rel, data in content:
            if not e['include_private'] and PRIVATE_COMPONENT in rel.parts:
                private_omitted += 1
                continue
            target = e['staging'] / PREFIX / rel
            write_exclusive(target, data)
            rows.append({'path': rel.as_posix(), 'bytes': len(data), 'sha256': sha256(data)})

        manifest = {
            'round': 'R034', 'edition': e['name'],
            'scope': 'existing computational evidence, full archived case_32 dependency, and own notes; private received originals only in integral_bvg',
            'zip_topology': 'studies/project_beats_gpt_2031/{R034,R031}; source-root is their common parent',
            'files': rows, 'file_count_excluding_this_manifest': len(rows),
            'manifest_hash_policy': 'this generated staging manifest is not recursively included in its own list',
            'input_simulation_steps': 48000, 'new_simulation_steps': 0,
            'dependency': {'path': CASE_REL.as_posix(), 'bytes': CASE_BYTES, 'sha256': CASE_SHA256},
            'private_originals_included': e['include_private'],
            'private_originals_omitted_count': private_omitted,
            'exclusions': ['reproducible __pycache__ bytecode'] +
                          ([] if e['include_private'] else ['every directory component named originais_privados, including all its descendants']),
            'bytecode_files_omitted_count': len(omitted_bytecode),
            'studies_executed_by_packager': False, 'external_publication_performed': False,
        }
        manifest_data = json_bytes(manifest)
        write_exclusive(e['staging'] / PREFIX / e['manifest_rel'], manifest_data)
        with zipfile.ZipFile(e['archive'], 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path in sorted(e['staging'].rglob('*')):
                if path.is_file():
                    archive.write(path, path.relative_to(e['staging']).as_posix())
        with zipfile.ZipFile(e['archive']) as archive:
            bad = archive.testzip()
            if bad:
                raise RuntimeError('Archive CRC mismatch: ' + bad)
            members = archive.namelist()
            if not e['include_private'] and any(PRIVATE_COMPONENT in Path(n).parts for n in members):
                raise RuntimeError('Private original unexpectedly present in public archive')
            if len(members) != len(rows) + 1:
                raise RuntimeError('Archive inventory does not match manifest plus manifest file')
        archive_data = e['archive'].read_bytes()
        metadata = {
            'round': 'R034', 'edition': e['name'], 'archive': str(e['archive']),
            'staging': str(e['staging']), 'members': len(members),
            'bytes': len(archive_data), 'sha256': sha256(archive_data),
            'git_blob_sha': git_blob_sha(archive_data), 'crc_passed': True,
            'manifest_inside_archive': (PREFIX / e['manifest_rel']).as_posix(),
            'manifest_sha256': sha256(manifest_data),
            'input_simulation_steps': 48000, 'new_simulation_steps': 0,
            'private_originals_included': e['include_private'],
            'external_publication_performed': False,
        }
        write_exclusive(e['metadata'], json_bytes(metadata))
        metadata_results.append(metadata)
    print(json.dumps(metadata_results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
