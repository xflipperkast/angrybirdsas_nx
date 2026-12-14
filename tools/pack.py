from pathlib import Path
import hashlib, sys, subprocess, lzma

work = Path(sys.argv[1])
data = (work/'worker.nro').read_bytes()
assert data[16:20] == b'NRO0' and len(data) < 128*1024*1024
payload = subprocess.check_output(['xz','-c','-T1','--arm64','--lzma2=preset=9e,dict=32MiB'], input=data)
assert lzma.decompress(payload) == data
(work/'packed/runtime.xz').write_bytes(payload)
digest = ','.join(map(str,hashlib.sha256(data).digest()))
(work/'runtime_metadata.h').write_text(f'#define RUNTIME_SIZE {len(data)}ULL\nstatic const unsigned char RUNTIME_SHA256[32] = {{{digest}}};\n')
print('Runtime bytes',len(data),'compressed',len(payload))
