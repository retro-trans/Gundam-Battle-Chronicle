"""ULJS-00122 PRX hooks for proportional Latin text and width measurement."""
import struct
import re
from collections import defaultdict
from archive import put, word

CAVE = 0x1d37a4
ELF_BIAS = 0xc0
DRAW = 0xbd760
MEASURE = 0xbd2ac
REL = 0x255120
SECTION = 0x3152f8
POOLS = [(0x1931e4, 0x196a9c), (0x197000, 0x19a78c), (0x19a78c, 0x1a3b9c),
         (0x1cd228, 0x1cfee0)]


def relocate_strings(code, replacements):
    """Rebuild the pointer-only string banks within their original extents."""
    pointers = defaultdict(list)
    for pos in range(0x2e91b8, 0x30bb40, 8):
        address, kind = struct.unpack_from("<II", code, pos)
        if kind == 2:
            ref = address + ELF_BIAS
            pointers[word(code,ref)+ELF_BIAS].append(ref)
    for begin, end in POOLS:
        result = bytearray()
        for match in re.finditer(rb"[^\0]+", code[begin:end]):
            start = begin + match.start()
            if start not in pointers:
                raise ValueError(f"Unreferenced pool entry {start:x}")
            for ref in pointers[start]:
                put(code, ref, begin+len(result)-ELF_BIAS)
            result.extend(replacements.get(start, match[0])+b"\0")
        if len(result)>end-begin:
            raise ValueError(f"Pool overflow {begin:x}")
        code[begin:end] = result.ljust(end-begin,b"\0")


def jump(target):
    return 0x08000000 | ((target-ELF_BIAS) >> 2)


def war_record_layout(code):
    # Use the unused tail of the last string pool, checked after relocation.
    # The two existing JAL relocations now target this shared wrapper.
    layout = 0x1cfe40
    draw_name = 0xbe954
    words = [
        0x00801021,              # v0 = name pointer
        0x00001821,              # v1 = byte count
        0x904c0000,              # read the next byte
        0x11800003,              # stop at the terminator
        0x24420001,              # advance the pointer
        0x1000fffc,              # loop
        0x24630001,              # increment count
        0x2407000b,              # default width 11
        0x2408000c,              # height 12
        0x2c620012,              # names shorter than 18 bytes fit at full width
        0x14400008,              # skip division, including for empty names
        0,
        0x240200af,              # 175 / length for longer names
        0x0043001b,              # divu v0, v1
        0x00003812,              # mflo a3
        0x28e20004,              # minimum width 4
        0x10400002,
        0,
        0x24070004,
        jump(draw_name),         # tail call with original stack arguments
        0,
    ]
    if any(code[layout:layout+4*len(words)]):
        raise ValueError("Occupied War Record layout space")
    struct.pack_into("<21I", code, layout, *words)
    for site in (0x156ad8, 0x156b38):
        if word(code, site) != (0x0c000000 | (jump(draw_name) & 0x03ffffff)):
            raise ValueError("Unexpected War Record call")
        put(code, site, 0x0c000000 | (jump(layout) & 0x03ffffff))

    # Score, minutes and seconds in the normal, empty and alternate rows.
    for sites, old_x, x in (
        ((0x156c04, 0x156e14, 0x157048), 0x112, 0x110),
        ((0x156c90, 0x156e48, 0x1570e0), 0x128, 0x124),
        ((0x156cc4, 0x156e7c, 0x157110), 0x134, 0x132),
    ):
        for pos in sites:
            if (word(code, pos), word(code, pos+8), word(code, pos+12)) != (
                    0x24a50000 + old_x, 0x24070007, 0x2408000f):
                raise ValueError(f"Unexpected War Record column at {pos:x}")
            put(code, pos, 0x24a50000 + x)
            put(code, pos+8, 0x2407000a)
            put(code, pos+12, 0x2408000c)
    return [layout + 19*4]


def switch_font(code):
    # Only switch entirely ASCII strings. Leave mixed and Japanese strings on font 0.
    # The original font 1 has a 10-pixel cell and its own 96-entry trim table.
    hooks = war_record_layout(code)
    for i, entry in enumerate((DRAW, MEASURE)):
        cave = CAVE + 76*i
        # Both callers pass the font index separately from the cell size.
        # Draw reads the index from caller sp+4, measure passes it in a2.
        select = 0x8fa30004 if entry == DRAW else 0x00c01821
        set_font = 0xafa30004 if entry == DRAW else 0x00603021
        words = [
            0x1080000d,                  # no string
            select,                      # load font index
            0x1460000b,                  # leave other fonts alone
            0x00801821,                  # move v1,a0
            0x80620000,                  # lb v0,0(v1)
            0x04400008,                  # bltz v0,restore
            0x24630001,                  # addiu v1,v1,1
            0x1440fffc,                  # bnez v0,loop
            0,
            0x24030001,                  # li v1,1
            set_font,
            0, 0, 0,
            word(code, entry),
            word(code, entry+4),
            jump(entry+8),
            0,
        ]
        if any(code[cave:cave+72]):
            raise ValueError("Occupied font hook")
        struct.pack_into("<18I", code, cave, *words)
        put(code, entry, jump(cave))
        put(code, entry+4, 0)
        hooks.extend([entry, cave+64])
    # PSP PRX type 4 is a relocated 26-bit jump. Both targets are in segment 0.
    extra = b"".join(struct.pack("<II", offset-ELF_BIAS, 4) for offset in hooks)
    end = REL + word(code, SECTION+4*40+20)
    code[end:end] = extra
    table = SECTION + len(extra)
    put(code, 32, table)
    for i in range(37):
        header = table+i*40
        offset = word(code,header+16)
        if offset >= end:
            put(code,header+16,offset+len(extra))
    put(code, table+4*40+20, end-REL+len(extra))
    return code


def latin_font(data):
    """Correct the 10-pixel Latin atlas, preserving the other glyph in each byte."""
    if len(data) != 2400:
        raise ValueError("Unexpected Latin atlas dimensions")
    output = bytearray(data)
    glyphs = {
        "!": ("0003100000", "0003100000", "0003100000", "0003100000",
              "0003100000", "0000000000", "0003100000"),
        "?": ("0003331000", "0031003100", "0000003100", "0000031000",
              "0000310000", "0000000000", "0000310000"),
        "V": ("0031003100", "0031003100", "0031003100", "0031003100",
              "0003131000", "0003131000", "0000310000"),
    }
    glyphs["v"] = glyphs["V"]
    for char, rows in glyphs.items():
        index = ord(char) - 32
        for y, row in enumerate(rows, 2):
            for x, value in enumerate(row):
                pos = index//32 * 800 + y*80 + index%32//2 * 5 + x//2
                shift = (x%2)*4 + (index%2)*2
                output[pos] = (output[pos] & ~(3 << shift)) | (int(value) << shift)
    return bytes(output)


def make_prx(original):
    code = bytearray(original)
    if code[:4] != b"\x7fELF" or word(code, 32) != SECTION:
        raise ValueError("Unsupported PRX")
    # The Latin font stores left and right side bearings as pairs of words.
    for char, margins in (("!", (2, 2)), ("?", (0, 1))):
        pos = 0x24c338 + (ord(char)-32)*8
        if word(code, pos) or word(code, pos+4):
            raise ValueError("Unexpected punctuation bearings")
        struct.pack_into("<II", code, pos, *margins)
    return bytes(switch_font(code))
