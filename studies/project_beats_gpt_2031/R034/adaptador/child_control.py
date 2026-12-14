"""Controlled child behaviours; stdin/read acknowledgements are explicit."""
import base64,json,os,runpy,signal,sys,time
from pathlib import Path
mode=sys.argv[1]
if mode=='normal':runpy.run_path(str(Path(__file__).parent/'vendor/r033_producer_child.py'),run_name='__main__')
elif mode=='closed_stdin':
    os.close(0);sys.stderr.write('STDIN_CLOSED\n');sys.stderr.flush();time.sleep(60)
elif mode=='prefix_then_closed':
    prefix=sys.stdin.buffer.read(64);os.close(0)
    sys.stderr.write('PREFIX_ACK '+base64.b64encode(prefix).decode()+'\n');sys.stderr.flush();time.sleep(60)
else:
    if mode=='ignore_term':signal.signal(signal.SIGTERM,signal.SIG_IGN)
    sys.stderr.write('READY_NO_STDIN_READ\n');sys.stderr.flush();time.sleep(60)
