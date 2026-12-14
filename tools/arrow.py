"""Rasterize the vector at 2x and embed premultiplied RGBA for linear sampling."""
import ctypes as c
from pathlib import Path
import sys

lib = c.CDLL("libgdk_pixbuf-2.0.so.0")
def bind(name, result, *args):
    fn = getattr(lib, "gdk_pixbuf_" + name)
    fn.restype, fn.argtypes = result, args
    return fn

ptr = c.c_void_p
load = bind("new_from_file", ptr, c.c_char_p, ptr)
image = load(b"source/arrow.svg", None)
if not image:
    raise SystemExit("Install librsvg's GdkPixbuf SVG loader")
for key, value in (("width",96), ("height",96), ("n_channels",4), ("rowstride",384)):
    assert bind("get_"+key, c.c_int, ptr)(image) == value
pixels = bytearray(c.string_at(bind("get_pixels",ptr,ptr)(image),96*96*4))
for i in range(0,len(pixels),4):
    for j in range(i,i+3):
        pixels[j] = (pixels[j]*pixels[i+3]+127)//255
Path(sys.argv[1],"arrow.h").write_text("static const unsigned char arrow[] = {"+
    ",".join(map(str,pixels))+"};\n")
