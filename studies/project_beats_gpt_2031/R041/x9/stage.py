"""Build a private, offline staging database without touching an existing RAG."""
from pathlib import Path
import hashlib,json,sqlite3,sys
root=Path(__file__).resolve().parents[1]
db=Path(sys.argv[1]);db.touch(exist_ok=False)
with sqlite3.connect(db) as c:
    c.execute('PRAGMA foreign_keys=ON')
    c.executescript('''
    CREATE TABLE artifact(sha256 TEXT PRIMARY KEY, payload BLOB NOT NULL) STRICT;
    CREATE TABLE occurrence(path TEXT PRIMARY KEY, sha256 TEXT REFERENCES artifact NOT NULL, kind TEXT NOT NULL) STRICT;
    CREATE TABLE section(path TEXT REFERENCES occurrence NOT NULL, ordinal INTEGER NOT NULL,
        start_byte INTEGER NOT NULL, end_byte INTEGER NOT NULL, sha256 TEXT NOT NULL, text TEXT NOT NULL, PRIMARY KEY(path,ordinal)) STRICT;
    ''')
    for line in (root/'INDEX.jsonl').read_text().splitlines():
        entry=json.loads(line);p=entry['path'];f=(root/p).resolve()
        if not f.is_relative_to(root):raise ValueError('foreign path')
        b=f.read_bytes();h=hashlib.sha256(b).hexdigest()
        if len(b)!=entry['bytes'] or h!=entry['sha256']:raise ValueError('drift '+p)
        c.execute('INSERT OR IGNORE INTO artifact VALUES(?,?)',(h,b))
        c.execute('INSERT INTO occurrence VALUES(?,?,?)',(p,h,entry['kind']))
        if f.suffix!='.md':continue
        starts=[0]+[i+1 for i,v in enumerate(b) if v==10 and b[i+1:i+4]==b'## ']+[len(b)]
        for n,(a,z) in enumerate(zip(starts,starts[1:])):
            t=b[a:z];c.execute('INSERT INTO section VALUES(?,?,?,?,?,?)',(p,n,a,z,hashlib.sha256(t).hexdigest(),t.decode()))
    for (p,b) in c.execute('SELECT path,payload FROM occurrence JOIN artifact USING(sha256) WHERE path LIKE "%.md"'):
        restored=''.join(t for t, in c.execute('SELECT text FROM section WHERE path=? ORDER BY ordinal',(p,))).encode()
        if restored!=b:raise ValueError('section reassembly '+p)
    if c.execute('PRAGMA integrity_check').fetchone()!=('ok',):raise ValueError('sqlite integrity')
    print({t:c.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['artifact','occurrence','section']})
