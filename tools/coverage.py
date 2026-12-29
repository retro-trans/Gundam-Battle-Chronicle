"""Count source rows and verify the strings selected by the rebuilt pointers."""
import json
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path
from archive import BOOT, EBOOT, SIZE, SHA1, WORK, catalog, open_disc, word
from extract import LANG, records
from build import TARGET
from build import translated_graphic
import credits
from renderer import ELF_BIAS, POOLS, CAVE, DRAW, MEASURE

RETAINED = {
    "ma_180.fes:32745": "Voice cue identifier",
    "デモヨウ": "Cutscene label",
    "デモ": "Cutscene label",
    "未使用": "Unused unit",
    "カゲムシャ": "Scripted decoy",
    "カメラヨウ": "Camera object",
}


def source_boot(data):
    refs = defaultdict(list)
    for p in range(0x2e91b8, 0x30bb40, 8):
        address, kind = struct.unpack_from("<II",data,p)
        if kind == 2:
            ref = address+ELF_BIAS
            refs[word(data,ref)+ELF_BIAS].append(ref)
    for m in re.finditer(rb"[^\x00]+",data[0x192520:0x2211c0]):
        raw = m[0]
        if max(raw)<128 or any(c<32 and c not in (9,10,13) for c in raw):
            continue
        try:
            text = raw.decode("cp932")
        except UnicodeError:
            continue
        if not re.search("[ぁ-ヿ一-龯Ａ-Ｚａ-ｚ０-９]",text):
            continue
        start = 0x192520+m.start()
        yield {"id": f"BOOT:{start:x}", "offset":start,"refs":refs[start],"jp":text}


def main():
    with open_disc() as source, open_disc(TARGET) as target:
        files, sets = catalog(source)
        rebuilt, _ = catalog(target)
        source_rows = list(records(files,source))
        code = source[BOOT:BOOT+SIZE]
        program = target[EBOOT:EBOOT+3234320]
        boot_rows = list(source_boot(code))
        expected = {}
        graphics = {}
        for path in LANG.glob("*.en.json"):
            for row in json.loads(path.read_text("utf8")):
                if row["id"] in expected:
                    raise ValueError(row["id"])
                expected[row["id"]] = row["en"]
                if row["id"].endswith((".gim", ".fnt")):
                    graphics[row["id"]] = row
        counts = Counter()
        pending = []
        by_route = defaultdict(Counter)
        retained = []
        for row in source_rows:
            key = row["id"]
            category = row["category"]
            if category == "csv_header":
                counts["csv_header"]+=1
                continue
            if key not in expected:
                reason = RETAINED.get(key) or RETAINED.get(row["jp"])
                if not reason:
                    pending.append(key)
                else:
                    retained.append((key, reason))
                continue
            counts[category]+=1
            by_route[key[:2]][category]+=1
            if "pool" in row:
                name=key.split(":")[0]
                _,pos,length=rebuilt[name]
                data=target[pos:pos+length]
                ref=(row["refs"] or row["all_refs"])[0]
                addr=row["pool"]+struct.unpack_from("<H",data,ref)[0]
                if addr>=length or data[addr:data.index(0,addr)]!=expected[key].encode():
                    raise ValueError(key)
        for name, (_,pos,length) in files.items():
            if name.endswith(".csv"):
                _,p,l=rebuilt[name]
                original=source[pos:pos+length].splitlines()
                translated=target[p:p+l].splitlines()
                if len(original)!=len(translated):
                    raise ValueError(name)
                for i,(a,b) in enumerate(zip(original,translated),1):
                    old,new=a.split(b","),b.split(b",")
                    if len(old)!=len(new):
                        raise ValueError(name)
                    for j,(x,y) in enumerate(zip(old,new)):
                        key=f"{name}:{i}:{sum(len(v)+1 for v in old[:j])}"
                        if y!=(expected[key].encode() if key in expected else x):
                            raise ValueError(key)
        checked_graphics = {}
        for key, row in sorted(graphics.items(), key=lambda item: item[0].startswith("v_iwa")):
            _, pos, length = files[key]
            data = source[pos:pos+length]
            _, offset, size = rebuilt[key]
            actual = target[offset:offset+size]
            if actual != translated_graphic(data, row, source, files, checked_graphics):
                raise ValueError(f"Graphic mismatch {key}")
            checked_graphics[key] = actual
        for key,value in expected.items():
            if key.startswith("BOOT:"):
                start=int(key.split(":")[1],16)
                locations=[start]
                if any(a<=start<b for a,b in POOLS):
                    refs=next(r["refs"] for r in boot_rows if r["offset"]==start)
                    locations=[word(program,p)+ELF_BIAS for p in refs]
                if not locations or any(program[p:program.index(0,p)]!=value.encode() for p in locations):
                    raise ValueError(key)
                counts["boot"]+=1
            elif key.endswith(".gim"):
                counts["textures"]+=1
            elif key.endswith(".fnt"):
                counts["fonts"]+=1
            elif key == "m_ed.pmf":
                movie = target[credits.OFFSET:credits.OFFSET+credits.LENGTH]
                if movie != credits.MOVIE.read_bytes():
                    raise ValueError("Credits mismatch")
                counts["movie"] += 1
        for row in boot_rows:
            # Some messages follow a numeric field with no intervening NUL.
            end = code.index(0, row["offset"])
            if row["offset"] == 0x20ef2c and word(code, row["offset"])+ELF_BIAS == 0x20ec5c:
                retained.append((row["id"], "Pointer to DEFAULT_PARAM in the map table"))
                continue
            if 0x218c0c <= row["offset"] <= 0x218f24 or row["offset"] in (0x1fc014, 0x20b554):
                retained.append((row["id"], "Keyboard or character lookup table"))
                continue
            if row["id"] not in expected and not any(
                    f"BOOT:{pos:x}" in expected for pos in range(row["offset"]+1, end)):
                pending.append(row["id"])
        for name in files:
            if name.endswith(".gim") and name not in expected:
                if name == "vpe_yuu.gim":
                    retained.append((name, "Pilot Viewer artwork without a quotation"))
                    continue
                pending.append(name)
        print("Verified",counts)
        print("Retained",len(retained),"pending",len(pending),"BOOT candidates",len(boot_rows))
        print("By route",dict(by_route))
        print("First pending",pending[:5])
        if "--write" in __import__("sys").argv:
            report={"source":SHA1,"build":TARGET.name,"verified":counts,"routes":by_route,
                    "retained":retained,"pending":pending,"boot_candidates":len(boot_rows)}
            (WORK/"source/coverage.json").write_text(json.dumps(report,indent=2),encoding="utf8")
            (WORK/"source/boot.json").write_text(json.dumps(boot_rows,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
