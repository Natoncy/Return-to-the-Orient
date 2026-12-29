# -*- coding: utf-8 -*-
"""
.a7m island files and .a7t map files are RDA 2.2 archives: one block per file, zlib level 1, directory after the data.
Copied from Paradise in Chains (_dev/build.py rda_read / rda_bytes).
"""
import struct
import zlib

RDA_MAGIC = "Resource File V2.2".encode("utf-8")


def rda_read(path):
    """[(file name, bytes)] in archive order"""
    d = open(path, "rb").read()
    assert d.startswith(RDA_MAGIC), "not an RDA 2.2 archive: %s" % path
    off = struct.unpack_from("<Q", d, 784)[0]
    files = []
    while True:
        flags, count, dirsize, decomp, nxt = struct.unpack_from("<IIQQQ", d, off)
        assert flags == 1 and count == 1 and decomp == 560, "unexpected RDA block layout in %s" % path
        entry = zlib.decompress(d[off - dirsize:off])
        name = entry[:520].decode("utf-16-le").split("\0")[0]
        foff, comp, size = struct.unpack_from("<QQQ", entry, 520)
        data = zlib.decompress(d[foff:foff + comp])
        assert len(data) == size
        files.append((name, data))
        if nxt >= len(d):
            break
        off = nxt
    return files


def rda_bytes(files):
    """an RDA 2.2 archive of [(file name, bytes)]"""
    pos = 792
    blocks = []
    for name, data in files:
        comp = zlib.compress(data, 1)
        entry = name.encode("utf-16-le").ljust(520, b"\0") + struct.pack("<QQQQQ", pos, len(comp), len(data), 0, 0)
        cdir = zlib.compress(entry, 1)
        info_at = pos + len(comp) + len(cdir)
        blocks.append((comp, cdir, info_at))
        pos = info_at + 32
    out = RDA_MAGIC.ljust(784, b"\0") + struct.pack("<Q", blocks[0][2])
    for n, (comp, cdir, info_at) in enumerate(blocks):
        nxt = blocks[n + 1][2] if n + 1 < len(blocks) else pos
        out += comp + cdir + struct.pack("<IIQQQ", 1, 1, len(cdir), 560, nxt)
    return out
