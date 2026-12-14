#!/usr/bin/env python3
"""One bounded in-memory control for a static-review concern. No project DB opened.
Expectation fixed in source before execution: default recursive_triggers=0 lets
INSERT OR REPLACE bypass a DELETE trigger while direct UPDATE is rejected.
This probes a documented design boundary, not the 23-case producer suite.
"""
import json,sqlite3,datetime
db=sqlite3.connect(':memory:'); trace=[];db.set_trace_callback(trace.append)
db.executescript("""CREATE TABLE x(id TEXT PRIMARY KEY, value TEXT) STRICT;
CREATE TRIGGER no_up BEFORE UPDATE ON x BEGIN SELECT RAISE(ABORT,'immutable'); END;
CREATE TRIGGER no_del BEFORE DELETE ON x BEGIN SELECT RAISE(ABORT,'immutable'); END;
INSERT INTO x VALUES('a','old');""")
recursive=db.execute('PRAGMA recursive_triggers').fetchone()[0]
try:
 db.execute("UPDATE x SET value='changed' WHERE id='a'");update_error=None
except sqlite3.IntegrityError as e: update_error=str(e)
db.execute("INSERT OR REPLACE INTO x VALUES('a','replaced')")
state=db.execute('SELECT * FROM x').fetchall()
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sqlite_version':sqlite3.sqlite_version,'real_project_db_opened':False,'producer_suite_reexecuted':False,'recursive_triggers':recursive,'update_error':update_error,'state_after_replace':state,'expected':{'recursive_triggers':0,'update_error':'immutable','state_after_replace':[['a','replaced']]},'confirmed_boundary':recursive==0 and update_error=='immutable' and state==[('a','replaced')],'trace':trace}
print(json.dumps(out,indent=2));db.close()
