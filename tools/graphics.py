"""Indexed, swizzled PSP GIM labels."""
from PIL import Image, ImageDraw, ImageFont
from archive import align, word
import struct


def decode(data):
    fmt, order, width, height, bits = struct.unpack_from("<5H", data, 68)
    if (fmt, order, bits) not in [(5,1,8), (4,1,4)]:
        raise ValueError("Expected swizzled indexed GIM")
    pitch = align(width*bits//8 if bits == 8 else (width+1)//2, 16)
    rows = align(height, 8)
    palette = 64 + word(data, 56) + 64
    colors = data[palette:palette+4*(1<<bits)]
    pixels = bytearray(pitch*rows)
    pos = 64 + word(data, 92)
    for y in range(0, rows, 8):
        for x in range(0, pitch, 16):
            for row in range(y, y+8):
                start = row*pitch+x
                pixels[start:start+16] = data[pos:pos+16]
                pos += 16
    if bits == 4:
        pixels = bytes(value for byte in pixels for value in (byte & 15, byte >> 4))
        pitch *= 2
    image = Image.frombytes("P", (pitch, rows), bytes(pixels))
    image.putpalette(colors, "RGBA")
    return image.crop((0, 0, width, height)).convert("RGBA")


def label(data, text, style=None):
    canvas = decode(data)
    width, height = canvas.size
    if style == "repair":
        from repair import repair_notice
        return indexed8(data, repair_notice(canvas, text))
    if style == "gallery_stamp":
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbi.ttf", 16)
        for y, line in zip((11, 33), text.split("|")):
            draw.rectangle((0,y-9,width-1,y+9), fill="#101c29")
            draw.text((width//2,y), line, font=font, anchor="mm", fill="white")
        return indexed8(data, canvas)
    if style == "stats":
        return stats_panel(data, canvas.size, text)
    if style == "pilot_stats":
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 11)
        labels = text.split("|")
        if len(labels) != 7:
            raise ValueError(text)
        for i, name in enumerate(labels):
            y = 1 + i * (20 if width == 44 else 19)
            for row in range(y, y+16):
                draw.line((2, row, width-3, row), fill=canvas.getpixel((1,row)))
            draw.text((width//2-2, y+8), name, anchor="mm", font=font, fill="white",
                      stroke_width=1, stroke_fill="black")
        return indexed8(data, canvas)
    if style == "boundary":
        canvas = Image.new("RGBA", canvas.size)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((0, 5, width-1, height-8), outline="#fe3bee", width=2)
        for y, size, part in zip((24, 41, 48), (14, 8, 7), text.split("|")):
            draw.text((width//2, y), part, fill="#fe3bee", anchor="mm",
                      font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size))
        return indexed4(data, canvas)
    if style in ("tutorial", "result", "banner", "room", "stamp", "exam", "auto", "keyboard"):
        return interface_label(data, canvas, text, style)
    if style == "choice":
        draw = ImageDraw.Draw(canvas)
        for y in range(2, height-2):
            draw.line((4,y,width-4,y), fill=canvas.getpixel((5,y)))
        draw.text((width//2, height//2), text, font=ImageFont.truetype(
            "C:/Windows/Fonts/arialbd.ttf", 13), anchor="mm", fill="white")
        return indexed8(data,canvas)
    if style in ("red", "yellow", "success"):
        color = {"red": "#ff4444", "yellow": "#fffa35", "success": "#65f689"}[style]
        canvas = Image.new("RGBA", canvas.size)
        draw = ImageDraw.Draw(canvas)
        for size in range(height, 4, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left, top, right, bottom = draw.textbbox((0,0), text, font=font, stroke_width=1)
            if right-left <= width and bottom-top <= height:
                break
        else:
            raise ValueError(text)
        draw.text(((width-right-left)//2, (height-top-bottom)//2), text, font=font,
                  fill=color, stroke_width=1, stroke_fill="black")
        return indexed4(data, canvas) if data[68]==4 else indexed8(data, canvas)
    if style == "alert":
        mask = Image.new("RGBA", (width,height))
        color = max((c for _, c in canvas.getcolors(256) if c[3]>100),
                    key=lambda c: max(c[:3])-min(c[:3]))
        draw = ImageDraw.Draw(mask)
        for size in range(14,5,-1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",size)
            left,top,right,bottom=draw.textbbox((0,0),text,font=font,stroke_width=1)
            if right-left<=width and bottom-top<=height:
                break
        draw.text(((width-left-right)//2,(height-top-bottom)//2),text,font=font,fill="white",
                  stroke_width=1,stroke_fill=color)
        return indexed4(data,mask) if data[68]==4 else indexed8(data,mask)
    if style == "drill_subtitle":
        mask = Image.new("L", canvas.size)
        draw = ImageDraw.Draw(mask)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        if right-left > width or bottom-top > height:
            raise ValueError(text)
        draw.text(((width-left-right)//2, (height-top-bottom)//2), text, font=font, fill=255)
        result = bytearray(indexed4(data, mask))
        palette = 64 + word(data, 56) + 64
        for i in range(16):
            start = palette + 4*i
            result[start:start+3] = bytes((89, 89, 89))
        return bytes(result)
    if style == "pause_item":
        # Options and Autosave are centered sprites. The other items start
        # at the left edge of the 148-pixel row.
        canvas = Image.new("RGBA", canvas.size)
        draw = ImageDraw.Draw(canvas)
        center = width//2 if height < 24 else 74
        for size in (13, 12):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
            x = center - (left + right)//2
            if x+left >= 0 and x+right <= width and bottom-top <= height:
                break
        else:
            raise ValueError(text)
        # The 24-pixel sprites start at the button's top edge. Only the
        # first 20 pixels are visible button surface. The small sprites
        # instead have their own centers aligned with the button.
        row_height = 20 if height == 24 else height
        draw.text((x, (row_height-top-bottom)//2), text, font=font, fill="white")
        return indexed4(data, canvas) if data[68] == 4 else indexed8(data, canvas)
    if style in ("operation_first", "operation_last"):
        # Each word spans two independently positioned textures.
        canvas = Image.new("RGBA", canvas.size)
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 25)
        # Match the gap between the game's two tiles with the letter spacing.
        letters = []
        for char in text:
            left, top, right, bottom = draw.textbbox((0, 0), char, font=font)
            letters.append((char, left, right-left))
        span = sum(w for _, _, w in letters) + 3*(len(letters)-1)
        if span > width:
            raise ValueError(text)
        x = width-span if style == "operation_first" else 0
        for char, left, letter_width in letters:
            draw.text((x-left, height//2+9), char, font=font, fill="white", anchor="ls")
            x += letter_width+3
        return indexed4(data, canvas) if data[68] == 4 else indexed8(data, canvas)
    if style == "pause":
        draw = ImageDraw.Draw(canvas)
        for y, part in zip((19,37), text.split("|")):
            draw.rectangle((20,y,109,y+15),fill="#252525")
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",12)
            draw.text((64,y+8),part,font=font,anchor="mm",fill="white")
        return indexed4(data,canvas)
    if data[68] == 4 and not style:
        return title(data, text, width, height)
    if style and style != "main_menu":
        canvas = Image.new("RGBA",(width,height))
        draw = ImageDraw.Draw(canvas)
        outline = style in ("green","outlined")
        for size in range(min(height,56), 5, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left,top,right,bottom = draw.textbbox((0,0),text,font=font,stroke_width=int(outline))
            if right-left<=width-2 and bottom-top<=height-1:
                break
        else:
            raise ValueError(text)
        draw.text(((width-left-right)//2,(height-top-bottom)//2),text,font=font,
                  fill="#98fe80" if style=="green" else "white",stroke_width=int(outline),stroke_fill="black")
        return indexed4(data,canvas) if data[68]==4 else indexed8(data,canvas)
    parts = text.split("|")
    panel = height == 250
    dark = len(parts) > 1
    step = (29 if len(parts) == 6 else 30) if panel else (24 if dark else height)
    side = panel or (not dark and height >= 29)
    draw = ImageDraw.Draw(canvas)
    for i, part in enumerate(parts):
        start = i*step + (41 if panel else 0)
        limit = ([85, 92, 75, 75, 75] if len(parts) == 5 else [85, 76, 77, 65, 85, 65])[i] if panel else width-12
        for y in range(start+1, min(start+20, height)):
            for x in range(4 if side else 19, limit):
                if canvas.getpixel((x,y))[3] < 240:
                    continue
                if panel:
                    value = round((130 if len(parts) == 5 else 70)-.64*x)
                else:
                    value = round(255-1.03*x if side else (119-.65*x if dark else 244-.88*x))
                if not side and y-start < 3:
                    continue
                if not side and y-start >= 17:
                    continue
                draw.point((x,y), fill=(value,value,value,255))
        for size in range(15, 8, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left, top, right, bottom = draw.textbbox((0, 0), part, font=font, stroke_width=1)
            if right-left <= limit-(6 if side else 25) and bottom-top <= 17:
                break
        else:
            raise ValueError(part)
        x = (6 if side else (width-right+left)//2)-left
        if style == "main_menu":
            # The visible face is 22 pixels tall, with a 29-pixel pitch.
            # Include the outline and one-pixel drop shadow in the bounds.
            # Highlight sprites sit one pixel lower than the panel artwork.
            row_top = 39 + i*29 if panel else 0
            y = row_top + (22-bottom-top)//2
            if not panel:
                y -= 1
        else:
            y = start+(18-bottom-top)//2
        draw.text((x+1, y+1), part, font=font, fill="#111111", stroke_width=1, stroke_fill="#171717")
        draw.text((x, y), part, font=font, fill="#999999" if dark else "white",
                  stroke_width=1, stroke_fill="#333333")
    return indexed8(data,canvas)


def stats_panel(data, size, text):
    width, height = size
    canvas = Image.new("L", size)
    draw = ImageDraw.Draw(canvas)
    labels = text.split("|")
    if size == (248, 40):
        boxes = [(0, 0, 56, 16), (0, 19, 56, 16), (98, 0, 82, 16),
                 (200, 0, 13, 16), (190, 24, 58, 16)]
    elif size == (144, 16):
        boxes = [(0, 0, 34, 16), (53, 0, 56, 16), (120, 0, 24, 16)]
    else:
        boxes = [(0, y, width, 16) for y in (0, 23, 52, 76)]
    for (x, y, w, h), label in zip(boxes, labels):
        if not label:
            continue
        for font_size in range(16, 4, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", font_size)
            left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
            if right-left <= w and bottom-top <= h:
                break
        draw.text((x-left, y+(h-top-bottom)//2), label, font=font, fill=255)
    return indexed4(data, canvas)


def interface_label(data, canvas, text, style):
    width, height = canvas.size
    lines = text.split("|")
    if style in ("tutorial", "banner", "stamp", "exam"):
        canvas = Image.new("RGBA", canvas.size)
    draw = ImageDraw.Draw(canvas)
    if style == "exam":
        draw.text((240, 48), "EXAM", font=ImageFont.truetype("C:/Windows/Fonts/times.ttf", 108),
                  anchor="mm", fill="white")
        for y, line in zip((110, 130, 150), lines):
            draw.text((240, y), line, font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16),
                      anchor="mm", fill="white")
        return indexed4(data, canvas)
    if style == "stamp":
        draw.ellipse((0, 0, width-1, height-1), outline="red")
    if style == "room":
        for y in range(3, 19):
            draw.line((3, y, width-26, y), fill=canvas.getpixel((2, y)))
    if style == "auto":
        draw.rectangle((2, height//2-13, width-3, height//2+12), fill=(20,20,20,235))
    if style == "keyboard":
        for y in range(2, height-2):
            draw.line((3,y,width-4,y), fill=canvas.getpixel((2,y)))
    step = height // len(lines)
    for i, line in enumerate(lines):
        center = (i*step + step//2)
        if style == "result":
            for y in range(i*step, (i+1)*step):
                edge = canvas.getpixel((1,y))
                draw.line((2,y,width-3,y),fill=edge)
        if style == "room":
            center = 11
        outline = 2 if style == "tutorial" else 1
        if style == "stamp":
            outline = 0
        max_size = 13 if style == "result" else 56 if style == "banner" else 27
        for size in range(min(max_size, step), 4, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left, top, right, bottom = draw.textbbox((0,0), line, font=font, stroke_width=outline)
            if right-left <= width-(30 if style=="room" else 4) and bottom-top <= step-1:
                break
        else:
            raise ValueError(line)
        center_x = (width-22)//2 if style=="room" else width//2
        pos = (center_x-(right+left)//2, center-(top+bottom)//2)
        draw.text(pos, line, font=font, fill="red" if style=="stamp" else "white",
                  stroke_width=outline, stroke_fill="#25ae27" if style=="tutorial" else "black")
    return indexed4(data, canvas) if data[68]==4 else indexed8(data, canvas)


def indexed8(data,canvas):
    width,height = canvas.size
    indexed = canvas.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    colors = indexed.getpalette("RGBA")
    palette = 64 + word(data, 56) + 64
    result = bytearray(data)
    result[palette:palette+1024] = bytes(colors).ljust(1024, b"\0")
    pixels = indexed.load()
    pos = 64 + word(data, 92)
    for y in range(0, align(height, 8), 8):
        for x in range(0, align(width, 16), 16):
            for row in range(y, y+8):
                for col in range(x, x+16):
                    result[pos] = pixels[col, row] if col < width and row < height else 0
                    pos += 1
    return bytes(result)


def title(data, text, width, height):
    mask = Image.new("L",(width,height))
    draw = ImageDraw.Draw(mask)
    for size in range(min(36,16 if height==24 else height), 5, -1):
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",size)
        left, top, right, bottom = draw.textbbox((0,0),text,font=font)
        if right-left <= width-4 and bottom-top <= height-2:
            break
    else:
        raise ValueError(text)
    draw.text(((width-right-left)//2,(height-bottom-top)//2),text,font=font,fill=255)
    return indexed4(data,mask)


def indexed4(data,mask):
    width,height = mask.size
    result = bytearray(data)
    palette = 64+word(data,56)+64
    if mask.mode=="L":
        result[palette:palette+64] = b"".join(bytes((255,255,255,i*17)) for i in range(16))
        mask = mask.point(lambda a:a//17)
    else:
        mask = mask.quantize(colors=16,method=Image.Quantize.FASTOCTREE)
        result[palette:palette+64]=bytes(mask.getpalette("RGBA")).ljust(64,b"\0")
    pixels = mask.load()
    pos = 64 + word(data, 92)
    for y in range(0,align(height,8),8):
        for x in range(0,align(width,32),32):
            for row in range(y,y+8):
                for col in range(x,x+32,2):
                    first = pixels[col,row] if col<width and row<height else 0
                    second = pixels[col+1,row] if col+1<width and row<height else 0
                    result[pos] = first | second<<4
                    pos += 1
    if pos > 64+word(data,96):
        raise ValueError("Unexpected texture extent")
    return bytes(result)
