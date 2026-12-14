from pathlib import Path
from struct import unpack_from
import hashlib, sys, zipfile
from romfs import check_runtime

work = Path(sys.argv[1])
dist = Path('dist')
path = dist/'sdmc/switch/angrybirdas_nx/angrybirdas_nx.nro'
outer = path.read_bytes()
worker = (work/'worker.nro').read_bytes()
assert check_runtime(outer, work/'romfs') == worker
for data, name in [(outer,'loader'), (worker,'worker')]:
    elf = (dist/'debug'/f'{name}.elf').read_bytes()
    assert elf[:5] == b'\x7fELF\x02' and unpack_from('<H',elf,18)[0] == 183
    assert data[16:20] == b'NRO0' and data[64:84] != bytes(20) and data[64:84] in elf
    assert b'sdmc:/switch/angrybirdas_nx' in data
    assert b'sdmc:/switch/apk64' not in data and b'sdmc:/switch/allstars_nx' not in data
    print(name, 'ELF', hashlib.sha256(elf).hexdigest())
assert b'sdmc:/switch/angrybirdas_nx/runtime/apps' in worker
assert b'Direct launch source=' in worker and b'host-text-base=' in worker
aset = unpack_from('<I',outer,24)[0]
assert outer[aset:aset+4] == b'ASET'
icon, size, nacp, length, romfs, total = unpack_from('<6Q',outer,aset+8)
assert outer[aset+icon:aset+icon+size] == Path('icon.jpg').read_bytes()
meta = outer[aset+nacp:aset+nacp+length]
assert meta.startswith(b'Angry Birds All Stars\0') and meta[0x3060:].startswith(b'0.2.1\0')
assert (work/'packed/runtime.xz').read_bytes() in outer[aset+romfs:aset+romfs+total]
assert hashlib.sha256(worker).digest() in outer
assert len(outer) < 37887982
with zipfile.ZipFile(dist/'angrybirdas_nx.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(path,path.relative_to(dist/'sdmc'))
with zipfile.ZipFile(dist/'angrybirdas_nx.zip') as z:
    assert z.read('switch/angrybirdas_nx/angrybirdas_nx.nro') == outer
print('NRO',len(outer),hashlib.sha256(outer).hexdigest())
