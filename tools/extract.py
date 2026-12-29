"""Extract source locations and keep script text in the ignored working tree."""
from archive import *
from collections import Counter
import json
import re
import sys

JP = re.compile(r"[ぁ-ヿ一-龯Ａ-Ｚａ-ｚ０-９ｦ-ﾟ]")
SOURCE_DIR = WORK / "source"
LANG = WORK / "translation/en"
MANIFEST = SOURCE_DIR / "records.json"


def records(files, disc):
    for name, (_, start, size) in files.items():
        if not name.endswith((".fes", ".csv")):
            continue
        data = disc[start:start+size]
        if name.endswith(".fes"):
            if data[:8] != b"FES 2.09":
                raise ValueError(name)
            code, end, pool = struct.unpack_from("<3H", data, 14)
            refs = defaultdict(list)
            for i in range(code, end, 2):
                refs[struct.unpack_from("<H", data, i)[0]].append(i)
            for m in re.finditer(rb"[^\0]+", data[pool:]):
                if max(m[0]) < 128:
                    continue
                offset = m.start()
                pointers = refs[offset]
                op = 20 if name.endswith("_bri.fes") else 1
                candidates = [p for p in pointers if struct.unpack_from("<H", data, p-2)[0] == op]
                yield dict(id=f"{name}:{offset}", category="briefing" if op == 20 else "battle",
                           offset=pool+offset, refs=candidates, all_refs=pointers, pool=pool,
                           jp=m[0].decode("cp932", "replace"), hash=sha1(m[0]).hexdigest())
        else:
            for line, row in enumerate(re.finditer(rb"[^\r\n]+", data)):
                for column, field in enumerate(re.finditer(rb"[^,]+", row[0])):
                    if max(field[0]) >= 128:
                        yield dict(id=f"{name}:{line+1}:{field.start()}",
                                   category="csv_header" if not line else "csv",
                                   offset=row.start()+field.start(), jp=field[0].decode("cp932", "replace"),
                                   hash=sha1(field[0]).hexdigest())


def extract():
    disc = open_disc()
    files, sets = catalog(disc)
    rows = list(records(files, disc))
    inventory = dict(sha1=SHA1, resources=files, bundles=sets,
                     categories=Counter(r["category"] for r in rows))
    print(inventory["categories"])
    print("FES unresolved", sum(not r["refs"] for r in rows if "refs" in r))
    print("Example", ascii(rows[0]))
    if "--write" in sys.argv:
        SOURCE_DIR.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
        (SOURCE_DIR / "inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf8")
        for name, (_, start, size) in files.items():
            if name.endswith((".fes", ".csv", ".fnt", ".bin")):
                (SOURCE_DIR / name).write_bytes(disc[start:start+size])
        (SOURCE_DIR / "BOOT.BIN").write_bytes(disc[BOOT:BOOT+SIZE])


if __name__ == "__main__":
    extract()
