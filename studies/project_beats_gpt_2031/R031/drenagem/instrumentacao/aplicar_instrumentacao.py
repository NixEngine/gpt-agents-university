"""Apply our passive-instrumentation diff to an authorized Cedro dependency.

Requires Python 3 and the POSIX `patch` utility. No network access is used.
The full externally authored JavaScript is deliberately not distributed here.
"""
from pathlib import Path
import hashlib, subprocess, argparse

parser=argparse.ArgumentParser()
parser.add_argument('--base',type=Path,default=Path(__file__).resolve().parents[1])
args=parser.parse_args()
base=args.base.resolve()
original=base/'fontes/dreno_20h.mjs'
patchfile=base/'instrumentacao/INSTRUMENTACAO.diff'
variant=base/'instrumentacao/dreno_20h_passos_r031.mjs'
expected='924c15b44941e31dafbde503d0a714c2b29b7078441062cce9a8febeb8fa42a5'
expected_variant='524c7bb04aef9aab903c297c844481221ac84d0c83188a320e2093ee44e03ae0'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not original.is_file():
    raise SystemExit('Obtain the authorized Cedro source and place it at '+str(original))
if digest(original)!=expected:
    raise SystemExit('Original source hash mismatch; no patch applied.')
if variant.exists():
    if digest(variant)!=expected_variant:
        raise SystemExit('Existing variant differs; preserve it before applying this patch.')
    print('Expected instrumented variant already present.')
else:
    subprocess.run(['patch','--batch','--forward','--output',str(variant),str(original),str(patchfile)],check=True)
    if digest(variant)!=expected_variant:
        raise SystemExit('Unexpected instrumented hash; do not use this variant.')
    print('Instrumented variant generated and SHA-256 verified.')
(base/'resultados/passos').mkdir(parents=True,exist_ok=True)
