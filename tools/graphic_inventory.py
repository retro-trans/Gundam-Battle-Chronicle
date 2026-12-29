"""Index every loose GIM in the original disc and preview unresolved graphics."""
from collections import Counter
import json
import struct
from PIL import Image, ImageDraw
from archive import WORK, catalog, open_disc, word
from graphics import decode


def preview(data):
    fmt, order, width, height, bits = struct.unpack_from("<5H", data, 68)
    if order == 1 and fmt in (4, 5):
        return decode(data)
    offset = 64+word(data, 92)
    if order == 0 and fmt in (4, 5):
        pitch = ((width*bits+127)//128)*16
        pixels = data[offset:offset+pitch*height]
        if bits == 4:
            pixels = bytes(n for b in pixels for n in (b & 15, b >> 4))
            pitch *= 2
        image = Image.frombytes("P", (pitch, height), pixels)
        palette = 128+word(data, 56)
        image.putpalette(data[palette:palette+4*(1<<bits)], "RGBA")
        return image.crop((0, 0, width, height)).convert("RGBA")
    if (fmt,order,bits) == (3,1,32) and width%4 == height%8 == 0:
        pixels = bytearray(width*height*4)
        for y in range(0, height, 8):
            for x in range(0, width*4, 16):
                for row in range(y, y+8):
                    pos = row*width*4+x
                    pixels[pos:pos+16] = data[offset:offset+16]
                    offset += 16
        return Image.frombytes("RGBA", (width, height), bytes(pixels))
    raise ValueError("Unsupported GIM layout")


def main():
    output = WORK / "ui" / "inventory"
    output.mkdir(exist_ok=True)
    translated = {row["id"] for p in (WORK/"translation/en").glob("*.en.json")
                  for row in json.loads(p.read_text("utf8"))}
    rows = []
    index = 0
    with open_disc() as source:
        files, _ = catalog(source)
        for name, (_,start,size) in sorted(files.items()):
            if not name.endswith(".gim"):
                continue
            data = source[start:start+size]
            fmt, order, width, height, _ = struct.unpack_from("<5H",data,68)
            row = dict(id=name, width=width, height=height, format=fmt, order=order)
            if name in translated:
                row["status"] = "translated"
            else:
                cell = index%240
                if cell == 0:
                    page = Image.new("RGB",(1440, 1480),"#333942")
                    draw = ImageDraw.Draw(page)
                x,y = cell%12*120, cell//12*74
                image = preview(data)
                image.thumbnail((116, 57))
                page.paste(image,(x,y),image)
                draw.text((x,y+57),name[:-4],fill="white")
                row.update(status="original", page=1+index//240, x=x, y=y)
                index += 1
                if cell == 239:
                    page.save(output/f"page-{row['page']:02}.png")
            rows.append(row)
    if index%240:
        page.save(output/f"page-{index//240+1:02}.png")
    (output/"index.json").write_text(json.dumps(rows,indent=2)+"\n","ascii")
    print(Counter(row["status"] for row in rows))


if __name__ == "__main__":
    main()
