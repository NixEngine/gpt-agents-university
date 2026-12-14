#!/usr/bin/env python3
"""Package frozen R037 bytes and only the explicitly required complete inputs.

Creates new public/private staging directories, ZIPs and metadata outside R037.
Does not run models, producers, validators, recovery, or external publication.
Dependency declaration must be finalized before packaging.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

PREFIX = Path('studies/project_beats_gpt_2031')
PRIVATE_COMPONENT = 'originais_privados'
DEPENDENCIES_FILE = 'DEPENDENCIAS_EMPACOTAMENTO.json'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write_exclusive(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as fp:
        fp.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path,
                        default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--destination-parent', type=Path,
                        help='Existing parent outside R037; default project-root.')
    args = parser.parse_args()
    root = args.project_root.resolve()
    destination = (args.destination_parent or root).resolve()
    round_root = root / 'R037'
    if not round_root.is_dir():
        raise SystemExit('R037 input directory is missing')
    if destination == round_root or round_root in destination.parents:
        raise SystemExit('Destination must be outside the frozen R037 source tree')
    if not destination.is_dir():
        raise SystemExit('Destination parent must already exist')

    dependency_declaration = json.loads((round_root / DEPENDENCIES_FILE).read_text())
    if dependency_declaration.get('status') != 'frozen' or dependency_declaration.get('round') != 'R037':
        raise SystemExit('Dependencies must be explicitly frozen for R037')
    dependencies = dependency_declaration['dependencies']
    editions = [
        {'name': 'publica', 'staging': destination / 'publicacao_037',
         'archive': destination / 'GPT2031_R037_PUBLICO.zip',
         'metadata': destination / 'R037_PUBLICO_ARCHIVE_METADATA.json',
         'manifest_rel': Path('R037/MANIFESTO_R037_PUBLICO.json'), 'include_private': False},
        {'name': 'integral_bvg', 'staging': destination / 'integral_037',
         'archive': destination / 'GPT2031_R037_INTEGRAL_BVG.zip',
         'metadata': destination / 'R037_INTEGRAL_ARCHIVE_METADATA.json',
         'manifest_rel': Path('R037/MANIFESTO_R037_INTEGRAL.json'), 'include_private': True},
    ]
    collisions = [str(e[k]) for e in editions for k in ('staging', 'archive', 'metadata')
                  if e[k].exists()]
    if collisions:
        raise SystemExit('Exclusive creation refused; paths already exist: ' + ', '.join(collisions))

    content = []
    omitted_bytecode = []
    for path in sorted(round_root.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if '__pycache__' in rel.parts:
            omitted_bytecode.append(rel.as_posix())
            continue
        content.append((rel, path.read_bytes()))
    known_paths = {rel.as_posix() for rel, _ in content}
    for dependency in dependencies:
        rel = PurePosixPath(dependency['path'])
        if rel.is_absolute() or '..' in rel.parts or PRIVATE_COMPONENT in rel.parts:
            raise SystemExit('Dependency path must be safe and contain no private originals')
        if not rel.parts or rel.parts[0] == 'R037' or rel.as_posix() in known_paths:
            raise SystemExit('Dependency must be external to R037 and appear exactly once')
        path = root / Path(rel)
        if root not in path.resolve().parents:
            raise SystemExit('Dependency must resolve inside project-root')
        data = path.read_bytes()
        if len(data) != dependency['bytes'] or sha256(data) != dependency['sha256']:
            raise SystemExit('Frozen dependency size/hash mismatch: ' + rel.as_posix())
        content.append((Path(rel), data))
        known_paths.add(rel.as_posix())
    for e in editions:
        if e['manifest_rel'].as_posix() in known_paths:
            raise SystemExit('Reserved staging manifest already exists in source')

    metadata_results = []
    for e in editions:
        e['staging'].mkdir(exist_ok=False)
        rows = []
        private_omitted = 0
        for rel, data in sorted(content, key=lambda item: item[0].as_posix()):
            if not e['include_private'] and PRIVATE_COMPONENT in rel.parts:
                private_omitted += 1
                continue
            write_exclusive(e['staging'] / PREFIX / rel, data)
            rows.append({'path': rel.as_posix(), 'bytes': len(data), 'sha256': sha256(data)})
        manifest = {
            'round': 'R037', 'edition': e['name'],
            'scope': 'frozen computational records, own notes and complete declared dependencies; received originals only in integral_bvg',
            'zip_prefix': PREFIX.as_posix(),
            'files': rows, 'file_count_excluding_this_manifest': len(rows),
            'manifest_hash_policy': 'generated staging manifest excludes itself; original manifests remain unchanged',
            'dependencies': dependencies,
            'dependency_declaration_sha256': sha256((round_root / DEPENDENCIES_FILE).read_bytes()),
            'new_simulation_steps': 0,
            'private_originals_included': e['include_private'],
            'private_originals_omitted_count': private_omitted,
            'exclusions': ['reproducible __pycache__ bytecode'] +
                          ([] if e['include_private'] else ['every originais_privados directory and its descendants']),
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
            if len(members) != len(rows) + 1 or len(members) != len(set(members)):
                raise RuntimeError('Archive inventory mismatch or duplicate member')
            if not e['include_private'] and any(PRIVATE_COMPONENT in Path(n).parts for n in members):
                raise RuntimeError('Private original unexpectedly present in public archive')
        archive_data = e['archive'].read_bytes()
        metadata = {
            'round': 'R037', 'edition': e['name'], 'archive': str(e['archive']),
            'staging': str(e['staging']), 'members': len(members),
            'bytes': len(archive_data), 'sha256': sha256(archive_data),
            'git_blob_sha': git_blob_sha(archive_data), 'crc_passed': True,
            'manifest_inside_archive': (PREFIX / e['manifest_rel']).as_posix(),
            'manifest_sha256': sha256(manifest_data),
            'new_simulation_steps': 0,
            'private_originals_included': e['include_private'],
            'external_publication_performed': False,
        }
        write_exclusive(e['metadata'], json_bytes(metadata))
        metadata_results.append(metadata)
    print(json.dumps(metadata_results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
