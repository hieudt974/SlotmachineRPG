"""Unpacks a WOFF 1.0 file (zlib tables) into a plain TTF. python woff2ttf.py in.woff out.ttf"""
import struct, sys, zlib
b = open(sys.argv[1], "rb").read()
flavor, _, num = struct.unpack(">4sIH", b[4:8] + b[8:14])
tabs = []
for i in range(num):
    tag, off, comp, orig, chk = struct.unpack(">4sIIII", b[44 + i * 20:64 + i * 20])
    d = b[off:off + comp]; tabs.append((tag, zlib.decompress(d) if comp != orig else d, chk))
n = 1; e = 0
while n * 2 <= num: n *= 2; e += 1
out = flavor + struct.pack(">HHHH", num, n * 16, e, num * 16 - n * 16); pos = 12 + 16 * num; body = b""
for tag, d, chk in tabs:
    out += struct.pack(">4sIII", tag, chk, pos + len(body), len(d)); body += d + b"\0" * (-len(d) % 4)
open(sys.argv[2], "wb").write(out + body)
