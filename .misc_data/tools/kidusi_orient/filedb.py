# -*- coding: utf-8 -*-
"""
Minimal reader / writer for Anno 1800 FileDB documents (the format of the vanilla island files: rd3d.data,
gamedata.data, .a7minfo, .tmc meshes, the inner document of .ctt height pages and the documents nested in gamedata's
AreaManagerData). Versions 1, 2 and 3; a document is written back in the version it was read in.

Version 1: a stream of tokens, then a name dictionary, then the dictionary's offset (int32).
  token: int16 id   0 = close the current tag, 1..0x7FFF = open a tag, 0x8000.. = a value (attrib):
                    varint byte count + the bytes
  dictionary: varint count, (name \\0, int16 id) * count for the tags, the same again for the attribs
Versions 2 and 3 (newer vanilla islands, e.g. colony01_d_06 / _d_15; decoded from the vanilla files):
  token: int32 byte count, int32 id (same ids as v1); an attrib's bytes follow, zero padded to 8 bytes.
         No close token for the root: the tokens end when the dictionary starts.
  dictionary, per table (tags, then attribs): int32 count, int16 id * count, name \\0 * count, zero padded to 8 bytes
  v3 only: int32 0, int32 node count (tags + attribs) + 1
  trailer: int32 tag table offset, int32 attrib table offset, int32 8 (block size), int32 -2 (v2) / -3 (v3)

Values stay raw bytes; callers decode them (see the helpers at the end). write(read(x)) == x for the vanilla files
(checked by islands.py), so nothing is lost.
"""
import struct

NONE = "None"                             # name of list entries (tag id 1, attrib id 0x8000)


class Node:
    __slots__ = ("name", "children", "value")

    def __init__(self, name, children=None, value=None):
        self.name = name
        self.children = children          # list for a tag, None for an attrib
        self.value = value                # bytes for an attrib

    @property
    def is_tag(self):
        return self.children is not None

    def __repr__(self):
        return "<%s %s>" % (self.name, "%d children" % len(self.children) if self.is_tag else "%d bytes" % len(self.value))

    # --- navigation ---------------------------------------------------------------------------------------
    def all(self, name):
        return [c for c in self.children if c.name == name]

    def first(self, name):
        for c in self.children:
            if c.name == name:
                return c
        return None

    def path(self, path):
        """first node along a/b/c, or None"""
        n = self
        for part in path.split("/"):
            n = n.first(part) if n is not None and n.is_tag else None
        return n

    def walk(self, prefix=""):
        """(path, node) for every node below, depth first"""
        for c in self.children:
            p = prefix + "/" + c.name
            yield p, c
            if c.is_tag:
                yield from c.walk(p)


class Doc(Node):
    """the root (implicit 'Content' tag) plus the id tables of the file it came from"""

    def __init__(self, children, tags, attribs, version=1):
        super().__init__("Content", children)
        self.tags = tags                  # [(name, id)] in dictionary order
        self.attribs = attribs
        self.version = version            # 1, 2 or 3: write() keeps it


def _varint(data, pos):
    shift = value = 0
    while True:
        b = data[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if b < 0x80:
            return value, pos
        shift += 7


def _put_varint(out, value):
    while True:
        b = value & 0x7F
        value >>= 7
        if value:
            out.append(b | 0x80)
        else:
            out.append(b)
            return


MAGIC = {2: b"\x08\0\0\0\xfe\xff\xff\xff", 3: b"\x08\0\0\0\xfd\xff\xff\xff"}     # block size 8, -version


def version(data):
    for v, m in MAGIC.items():
        if len(data) >= 16 and data[-8:] == m:
            return v
    return 1


def _pad8(n):
    return (n + 7) // 8 * 8


def _read_v2(data, ver):
    tag_at, attrib_at = struct.unpack_from("<II", data, len(data) - 16)

    def table(pos):
        count = struct.unpack_from("<I", data, pos)[0]
        ids = struct.unpack_from("<%dH" % count, data, pos + 4)
        pos += 4 + 2 * count
        names = []
        for _ in range(count):
            end = data.index(b"\0", pos)
            names.append(data[pos:end].decode("utf-8"))
            pos = end + 1
        return list(zip(names, ids))
    tags, attribs = table(tag_at), table(attrib_at)
    names = {1: NONE, 0x8000: NONE}
    names.update({i: n for n, i in tags + attribs})
    root = []
    stack = [root]
    pos = 0
    root_close = False
    while pos < tag_at:
        size, tid = struct.unpack_from("<iI", data, pos)
        pos += 8
        if tid == 0:
            stack.pop()
            if not stack:                 # a close for the root: only as the last token
                if pos != tag_at:
                    raise ValueError("FileDB v%d: tokens after the root's close" % ver)
                root_close = True
                stack = [root]
        elif tid >= 0x8000:
            stack[-1].append(Node(names[tid], value=bytes(data[pos:pos + size])))
            pos += _pad8(size)
        else:
            n = Node(names[tid], [])
            stack[-1].append(n)
            stack.append(n.children)
    assert pos == tag_at and len(stack) == 1, "FileDB v%d: document not closed" % ver
    doc = Doc(root, tags, attribs, ver)
    doc.root_close = root_close
    return doc


def read(data):
    ver = version(data)
    if ver != 1:
        return _read_v2(data, ver)
    dict_at = struct.unpack_from("<I", data, len(data) - 4)[0]
    pos = dict_at
    tables = []
    for _ in range(2):
        count, pos = _varint(data, pos)
        table = []
        for _ in range(count):
            end = data.index(b"\0", pos)
            name = data[pos:end].decode("utf-8")
            table.append((name, struct.unpack_from("<H", data, end + 1)[0]))
            pos = end + 3
        tables.append(table)
    assert pos == len(data) - 4, "unexpected FileDB dictionary layout"
    names = {1: NONE, 0x8000: NONE}       # list entries, not in the dictionary
    names.update({i: n for n, i in tables[0] + tables[1]})
    root = []
    stack = [root]
    pos = 0
    while pos < dict_at:
        tid = struct.unpack_from("<H", data, pos)[0]
        pos += 2
        if tid == 0:
            stack.pop()
            if not stack:                 # the root's close ends the document
                if pos != dict_at:
                    raise ValueError("FileDB: tokens after the root's close")
                stack = [root, None]
        elif tid >= 0x8000:
            size, pos = _varint(data, pos)
            stack[-1].append(Node(names[tid], value=bytes(data[pos:pos + size])))
            pos += size
        else:
            n = Node(names[tid], [])
            stack[-1].append(n)
            stack.append(n.children)
    assert pos == dict_at and stack[-1] is None, "FileDB: document not closed"
    return Doc(root, tables[0], tables[1])


def write(doc):
    tags = list(doc.tags)
    attribs = list(doc.attribs)
    tid = {NONE: 1}
    tid.update({n: i for n, i in tags})
    aid = {NONE: 0x8000}
    aid.update({n: i for n, i in attribs})

    def ensure(node):
        if node.is_tag:
            if node.name not in tid:
                i = max([i for _, i in tags] + [1]) + 1
                tags.append((node.name, i))
                tid[node.name] = i
            for c in node.children:
                ensure(c)
        elif node.name not in aid:
            i = max([i for _, i in attribs] + [0x8000]) + 1
            attribs.append((node.name, i))
            aid[node.name] = i
    for c in doc.children:
        ensure(c)
    if getattr(doc, "version", 1) != 1:
        return _write_v2(doc, tags, attribs, tid, aid)
    out = bytearray()

    def emit(node):
        if node.is_tag:
            out.extend(struct.pack("<H", tid[node.name]))
            for c in node.children:
                emit(c)
            out.extend(b"\0\0")
        else:
            out.extend(struct.pack("<H", aid[node.name]))
            _put_varint(out, len(node.value))
            out.extend(node.value)
    for c in doc.children:
        emit(c)
    out.extend(b"\0\0")                   # closes the root
    dict_at = len(out)
    for table in (tags, attribs):
        _put_varint(out, len(table))
        for name, i in table:
            out.extend(name.encode("utf-8") + b"\0" + struct.pack("<H", i))
    out.extend(struct.pack("<I", dict_at))
    return bytes(out)


def _write_v2(doc, tags, attribs, tid, aid):
    out = bytearray()
    count = [0]

    def emit(node):
        count[0] += 1
        if node.is_tag:
            out.extend(struct.pack("<iI", 0, tid[node.name]))
            for c in node.children:
                emit(c)
            out.extend(b"\0" * 8)
        else:
            out.extend(struct.pack("<iI", len(node.value), aid[node.name]))
            out.extend(node.value + b"\0" * (_pad8(len(node.value)) - len(node.value)))
    for c in doc.children:
        emit(c)
    if getattr(doc, "root_close", False):
        out.extend(b"\0" * 8)
    offsets = []
    for table in (tags, attribs):
        offsets.append(len(out))
        out.extend(struct.pack("<I", len(table)))
        out.extend(struct.pack("<%dH" % len(table), *[i for _, i in table]))
        for name, _ in table:
            out.extend(name.encode("utf-8") + b"\0")
        out.extend(b"\0" * (_pad8(len(out)) - len(out)))
    if doc.version == 3:
        out.extend(struct.pack("<ii", 0, count[0] + 1))
    out.extend(struct.pack("<II", *offsets))
    out.extend(MAGIC[doc.version])
    return bytes(out)


# --- value helpers -----------------------------------------------------------------------------------------
def unpack(node, fmt):
    """all values of a node as a list ('h' int16, 'H' uint16, 'i' int32, 'I', 'q', 'f', 'B', 'b')"""
    size = struct.calcsize("<" + fmt)
    return list(struct.unpack("<%d%s" % (len(node.value) // size, fmt), node.value))


def pack(node, fmt, values):
    node.value = struct.pack("<%d%s" % (len(values), fmt), *values)


def scalar(node, fmt):
    return struct.unpack("<" + fmt, node.value)[0]


def set_scalar(node, fmt, value):
    node.value = struct.pack("<" + fmt, value)


def text16(node):
    return node.value.decode("utf-16-le")


def attrib(name, value):
    return Node(name, value=value)
