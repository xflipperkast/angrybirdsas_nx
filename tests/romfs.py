"""Check the actual runtime shipped inside the launcher, including its RomFS."""
from pathlib import Path
import lzma
from struct import unpack_from


def check_runtime(outer, resources=None):
    assets = unpack_from('<I', outer, 24)[0]
    romfs = assets + unpack_from('<Q', outer, assets+40)[0]
    start = outer.index(b'\xfd7zXZ\x00', romfs)
    worker = lzma.LZMADecompressor().decompress(outer[start:])
    assert worker[16:20] == b'NRO0'
    offset = unpack_from('<I', worker, 24)[0]
    assert worker[offset:offset+4] == b'ASET', 'cached runtime lacks ASET (RomFS cannot mount)'
    pos, length = unpack_from('<QQ', worker, offset+40)
    fs = worker[offset+pos:offset+pos+length]
    assert len(fs) == length and length > 80
    header, _, _, dirs, _, _, _, files, _, data = unpack_from('<10Q', fs)
    assert header == 80
    def visit(directory, prefix):
        _, _, child, item = unpack_from('<4I', fs, dirs+directory)
        while child != 0xffffffff:
            entry = dirs+child
            _, child_next, _, _, _, size = unpack_from('<6I', fs, entry)
            name = fs[entry+24:entry+24+size].decode()
            visit(child, prefix+name+'/')
            child = child_next
        while item != 0xffffffff:
            entry = files+item
            _, item, at, size, _, n = unpack_from('<IIQQII', fs, entry)
            name = prefix+fs[entry+32:entry+32+n].decode()
            content = fs[data+at:data+at+size]
            assert len(content) == size
            if resources:
                assert (resources/name).read_bytes() == content, name
            found.add(name)
    found = set()
    visit(0, '')
    assert {'system/fonts/DroidSans.ttf','native_forms/runtime.mjs'} <= found
    if resources:
        assert found == {x.relative_to(resources).as_posix() for x in resources.rglob('*') if x.is_file()}
    print('Runtime RomFS verified', len(found), 'files, worker bytes', len(worker))
    return worker


if __name__ == '__main__':
    check_runtime(Path('dist/sdmc/switch/angrybirdas_nx/angrybirdas_nx.nro').read_bytes())
