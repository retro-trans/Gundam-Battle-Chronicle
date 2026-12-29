"""Trace a source ID to the bytes used by the game."""
import argparse
import json
import struct
from archive import EBOOT, WORK, catalog, open_disc, word
from build import TARGET
from extract import LANG, MANIFEST
from renderer import ELF_BIAS, POOLS

parser = argparse.ArgumentParser()
parser.add_argument("id")
parser.add_argument("--image", type=type(TARGET), default=TARGET)
args = parser.parse_args()
key = args.id
name = key.split(":")[0]
translations = {}
for file in LANG.glob("*.en.json"):
    for row in json.loads(file.read_text("utf8")):
        translations[row["id"]] = row["en"]
print("ID",key,"English",ascii(translations.get(key)))
with open_disc(args.image) as image:
    files, sets = catalog(image)
    if name == "BOOT":
        rows = json.loads((WORK/"source/boot.json").read_text("utf8"))
        pos = int(key.split(":")[1], 16)
        if any(a<=pos<b for a,b in POOLS):
            row = next(r for r in rows if r["id"]==key)
            pos = word(image,EBOOT+row["refs"][0])+ELF_BIAS
        start = EBOOT+pos
    elif name.endswith(".gim"):
        _,start,length = files[name]
        print("ISO offset",hex(start),"bytes",length,"width/height",struct.unpack_from("<HH",image,start+72))
        raise SystemExit
    else:
        rows = json.loads(MANIFEST.read_text("utf8"))
        row = next(r for r in rows if r["id"]==key)
        _,pos,length = files[name]
        if name.endswith(".csv"):
            line = int(key.split(":")[1])
            data = image[pos:pos+length].splitlines()[line-1]
            print("CSV display name",ascii(data.split(b",")[2].decode("cp932")))
            raise SystemExit
        ref = (row["refs"] or row["all_refs"])[0]
        start = pos+row["pool"]+struct.unpack_from("<H",image,pos+ref)[0]
        print("FES operand",hex(ref),"string pool",hex(row["pool"]))
    value = image[start:image.find(b"\0",start)].decode("cp932")
    print("ISO offset",hex(start),"rendered source",ascii(value))
    if key in translations and value != translations[key]:
        raise ValueError("Unexpected bytes")
