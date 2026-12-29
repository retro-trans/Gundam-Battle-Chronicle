"""Build and verify the English work in progress from the original image."""
from archive import *
from extract import LANG, records
from graphics import label, decode, indexed8
from portraits import compose
from cards import card
from PIL import Image
from renderer import make_prx, relocate_strings, latin_font, POOLS
import credits
import json
import sys

VERSION = "0.1.27"
TARGET = WORK / "output" / f"GBC-en-{VERSION}.iso"


def translated_script(data, changes):
    result = bytearray(data)
    for row in changes:
        offset = row["offset"]
        old = data[offset:data.index(0, offset)]
        if sha1(old).hexdigest() != row["hash"]:
            raise ValueError(row["id"])
        encoded = row["en"].encode("ascii")
        if encoded.count(b"\n") != old.count(b"\n") or b"\0" in encoded:
            raise ValueError(row["id"])
        refs = row["refs"] or row["all_refs"]
        if len(refs) != 1 or (not row["refs"] and data[refs[0]-4:refs[0]] != b"\x80\0\0\0"):
            raise ValueError(f"Ambiguous reference {row['id']}")
        pos = len(result) - row["pool"]
        if pos+len(encoded) >= 65536:
            raise ValueError(f"FES offset overflow {row['id']}")
        struct.pack_into("<H", result, refs[0], pos)
        result.extend(encoded+b"\0")
        if result[row["pool"]+pos:].split(b"\0")[0] != encoded:
            raise ValueError(row["id"])
    return bytes(result)


def translated_graphic(data, row, disc, files, changes):
    if row["id"] == "gpsp3_font_em.fnt":
        return latin_font(data)
    style = row.get("style")
    text = row["en"]
    if isinstance(style, dict) and "suit" in style:
        _, pos, length = files[style["suit"]]
        suit = decode(disc[pos:pos+length])
        return indexed8(data, compose(decode(data), suit, text, style["outline"]))
    if isinstance(style, dict) and "preview" in style:
        name = style["preview"]
        if name not in changes:
            raise ValueError(f"Missing card for {row['id']}")
        thumbnail = decode(changes[name]).resize(decode(data).size, Image.Resampling.LANCZOS)
        return indexed8(data, thumbnail)
    if style == "card":
        return indexed8(data, card(decode(data), text, row["id"].split(".")[0]))
    return label(data, text, style)


def translated_csv(data, changes):
    result = bytearray(data)
    for row in sorted(changes, key=lambda r:r["offset"], reverse=True):
        start = row["offset"]
        end = data.index(b",", start)
        if sha1(data[start:end]).hexdigest() != row["hash"] or data[start-1] != 44:
            raise ValueError(row["id"])
        value = row["en"].encode("ascii")
        if len(value)>30 or any(c in value for c in b",\0\n\r"):
            raise ValueError(row["id"])
        result[start:end] = value
    return bytes(result)


def repack(bundle, changes, original):
    result = bytearray(bundle[:word(bundle, 36)])
    count = 0
    for record, path, pos, size, packed in entries(bundle):
        name = path.rsplit("/", 1)[-1]
        chunk = bundle[pos:pos+packed]
        if name in changes:
            raw = unpack(chunk)
            if raw[:len(original[name])] != original[name]:
                raise ValueError(path)
            replaced = changes[name]+raw[len(original[name]):]
            chunk = pack(replaced)
            size = len(replaced)
            count += 1
        struct.pack_into("<3I", result, record+4, len(result), size, len(chunk))
        result.extend(chunk)
        result.extend(bytes(-len(result) % 16))
    return bytes(result), count


def build():
    disc = open_disc()
    files, sets = catalog(disc)
    scripts = {r["id"]:r for r in records(files, disc)}
    boot = bytearray(disc[BOOT:BOOT+SIZE])
    executable_count = 0
    pooled = {}
    seen = set()
    groups = defaultdict(list)
    movie = None
    for path in LANG.glob("*.en.json"):
        for row in json.loads(path.read_text("utf8")):
            if row["id"] in seen:
                raise ValueError(f"Duplicate translation {row['id']}")
            seen.add(row["id"])
            name = row["id"].split(":")[0]
            if name == "m_ed.pmf":
                movie = row
                continue
            if name == "BOOT":
                offset = int(row["id"].split(":")[1], 16)
                old = boot[offset:boot.index(0, offset)]
                data = row["en"].encode("ascii")
                if sha1(old).hexdigest() != row["hash"]:
                    raise ValueError(row["id"])
                if old.count(b"\n") != data.count(b"\n") or old.count(b"%s") != data.count(b"%s"):
                    raise ValueError(row["id"])
                if any(begin<=offset<end for begin,end in POOLS):
                    pooled[offset] = data
                else:
                    end = offset + len(old) + 1
                    padded = align(end, 4)
                    if any(boot[end:padded]):
                        padded = end
                    if offset + len(data) >= padded:
                        raise ValueError(row["id"])
                    boot[offset:padded] = data.ljust(padded-offset, b"\0")
                executable_count += 1
                continue
            if name.endswith((".fes",".csv")):
                source = scripts[row["id"]]
                if source["hash"] != row["hash"]:
                    raise ValueError(row["id"])
                row = dict(source, en=row["en"])
            groups[name].append(row)
    original, changes, patches = {}, {}, {}
    relocate_strings(boot, pooled)
    prx = make_prx(boot)
    if len(prx) > 3234320:
        raise ValueError("Executable overflow")
    patches[EBOOT] = prx.ljust(3234320, b"\0")
    if movie:
        source = disc[credits.OFFSET:credits.OFFSET+credits.LENGTH]
        if sha1(source).hexdigest() != movie["hash"]:
            raise ValueError("Unexpected credits source")
        if "--write" in sys.argv:
            patches[credits.OFFSET] = credits.render(source, movie["en"])
    free = GUNDAM+239353856
    bundle_tail = align(FILESET+209728096,2048)
    # Build full-size cards before deriving their thumbnails.
    for name, group in sorted(groups.items(), key=lambda item: item[0].startswith("v_iwa")):
        record, pos, size = files[name]
        data = original[name] = disc[pos:pos+size]
        if name.endswith(".fes"):
            new = translated_script(data, group)
        elif name.endswith(".csv"):
            new = translated_csv(data, group)
        else:
            if "hash" in group[0] and sha1(data).hexdigest() != group[0]["hash"]:
                raise ValueError(name)
            new = translated_graphic(data, group[0], disc, files, changes)
        changes[name] = new
        if len(new) > align(size, 2048):
            pos = free
            free += align(len(new), 2048)
            for ptr in (INDEX+record+12, GUNDAM+record-32+12):
                patches[ptr] = struct.pack("<I",pos-GUNDAM)
        patches[pos] = new
        for ptr in (INDEX+record+16, GUNDAM+record-32+16):
            if word(disc, ptr) != size:
                raise ValueError(name)
            patches[ptr] = struct.pack("<I", len(new))
    copies = 0
    bundle_positions = set()
    for name, (record, pos, size) in sets.items():
        bundle = disc[pos:pos+size]
        if not any(path.rsplit("/",1)[-1] in changes for _,path,*_ in entries(bundle)):
            continue
        new, count = repack(bundle, changes, original)
        internal = disc.find(struct.pack("<II",pos-FILESET,size), FILESET+0x1780, FILESET+0x8b5c)
        if internal < 0:
            raise ValueError(name)
        if len(new) > align(size, 2048):
            pos = bundle_tail
            bundle_tail += align(len(new), 2048)
            for ptr in (INDEX+0x415c0+record+8, internal):
                patches[ptr] = struct.pack("<I",pos-FILESET)
        copies += count
        bundle_positions.add(pos)
        patches[pos] = new
        for ptr in (INDEX+0x415c0+record+12, internal+4):
            if word(disc, ptr) != size:
                raise ValueError(name)
            patches[ptr] = struct.pack("<I",len(new))
    # Extend both archives and move the following ISO extents as a unit.
    new_gundam = max(GUNDAM, bundle_tail)
    new_index = new_gundam + max(INDEX-GUNDAM, free-GUNDAM)
    total = new_index + len(disc)-INDEX
    def dual(value):
        return struct.pack("<I",value)+struct.pack(">I",value)
    patches[16*2048+80] = dual(total//2048)
    patches[25*2048+148+10] = dual(bundle_tail-FILESET)
    patches[25*2048+206+2] = dual(new_gundam//2048)
    patches[25*2048+206+10] = dual(free-GUNDAM)
    patches[25*2048+264+2] = dual(new_index//2048)
    print("ISO growth", total-len(disc))
    count = sum(map(len, groups.values())) + executable_count + int(movie is not None)
    print(f"{count} records, {len(changes)} archive files, {copies} bundled copies")
    print("Examples", list(groups)[:4])
    if "--write" not in sys.argv:
        return
    temp = TARGET.with_suffix(".tmp")
    with temp.open("wb") as output:
        output.write(disc[:GUNDAM])
        output.seek(new_gundam)
        output.write(disc[GUNDAM:INDEX])
        output.seek(new_index)
        output.write(disc[INDEX:])
    baseline = open_disc(temp)
    patches = {(pos+new_index-INDEX if INDEX<=pos<INDEX+478600 and len(data)==4
                else pos+new_gundam-GUNDAM if GUNDAM<=pos<free and pos not in bundle_positions
                else pos):data for pos,data in patches.items()}
    with open_disc(temp, True) as output:
        for pos, data in patches.items():
            output[pos:pos+len(data)] = data
        output.flush()
    with open_disc(temp) as output:
        new_files, new_sets = catalog(output)
        for name, data in changes.items():
            _, pos, length = new_files[name]
            if output[pos:pos+length] != data:
                raise ValueError(name)
        for name, (_,pos,length) in new_sets.items():
            if pos not in patches:
                continue
            bundle = output[pos:pos+length]
            for _, path, offset, size, packed in entries(bundle):
                key = path.rsplit("/",1)[-1]
                if key in changes:
                    data = unpack(bundle[offset:offset+packed])
                    if len(data) != size or not data.startswith(changes[key]):
                        raise ValueError(path)
        end = 0
        for pos, data in sorted(patches.items()):
            if pos < end or output[end:pos] != baseline[end:pos]:
                raise ValueError("Unrelated change")
            end = pos+len(data)
        if output[end:] != baseline[end:]:
            raise ValueError("Unrelated change")
        print("SHA1", sha1(output).hexdigest())
    baseline.close()
    temp.replace(TARGET)


if __name__ == "__main__":
    build()
