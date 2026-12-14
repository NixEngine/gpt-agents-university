"""Pack existing R033 evidence and the three complete archived input series.

No model, producer or review is executed by this packaging script.
"""
import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--project-root', type=Path, default=Path(__file__).resolve().parent.parent)
parser.add_argument('--output-root', type=Path, required=True)
args = parser.parse_args()
root = args.project_root.resolve()
output = args.output_root.resolve()
output.mkdir(parents=True, exist_ok=False)
prefix = Path('studies/project_beats_gpt_2031')
sources = []
for path in sorted((root / 'R033').rglob('*')):
    if path.is_file() and '__pycache__' not in path.parts and path.name != 'MANIFESTO_R033.json':
        sources.append((path, path.relative_to(root)))
for case_id in (32, 1749, 1560):
    rel = Path(f'R031/drenagem/resultados/passos/case_{case_id}_steps.csv')
    sources.append((root / rel, rel))
rows = []
for source, rel in sources:
    data = source.read_bytes()
    target = output / prefix / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    rows.append({'path': rel.as_posix(), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
manifest = {
    'round': 'R033', 'scope': 'complete computational acquisition evidence and complete archived CSV dependencies',
    'files': rows, 'file_count_excluding_this_manifest': len(rows),
    'input_simulation_steps': 144000, 'new_simulation_steps': 0,
    'exclusions': ['reproducible __pycache__ bytecode only'],
    'manifest_hash_policy': 'this manifest is not recursively included in its own file list',
    'zip_topology': 'studies/project_beats_gpt_2031/{R033,R031}; source-root is their common parent',
}
manifest_data = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
(root / 'R033/MANIFESTO_R033.json').write_bytes(manifest_data)
(output / prefix / 'R033/MANIFESTO_R033.json').write_bytes(manifest_data)
archive = output.parent / 'GPT2031_R033_DADOS_COMPLETOS.zip'
with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for path in sorted(output.rglob('*')):
        if path.is_file():
            z.write(path, path.relative_to(output).as_posix())
with zipfile.ZipFile(archive) as z:
    bad = z.testzip()
    if bad:
        raise RuntimeError(f'Archive CRC failure: {bad}')
    member_count = len(z.infolist())
data = archive.read_bytes()
metadata = {'path': str(archive), 'bytes': len(data), 'members': member_count,
            'sha256': hashlib.sha256(data).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest(),
            'manifest': str(root / 'R033/MANIFESTO_R033.json'), 'crc_passed': True}
(output.parent / 'R033_ARCHIVE_METADATA.json').write_text(json.dumps(metadata, indent=2) + '\n')
print(json.dumps(metadata))
