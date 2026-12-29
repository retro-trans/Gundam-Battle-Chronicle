"""Render the five illustrated strategy cards and their gallery previews."""
from PIL import Image, ImageDraw, ImageFont

# Left edge, right edge and title alignment of the original text panels.
LAYOUT = {
    "iwa01": (0, 281, 140),
    "iwa02": (0, 315, 157),
    "iwa03": (158, 480, 318),
    "iwa04": (0, 292, 146),
    "iwa05": (0, 325, 156),
}


def lines(draw, text, width, font):
    result = []
    for word in text.split():
        if result and draw.textlength(result[-1]+" "+word, font=font) <= width:
            result[-1] += " " + word
        else:
            result.append(word)
    return result


def card(image, text, key):
    left, right, center = LAYOUT[key]
    draw = ImageDraw.Draw(image)
    rows = text.splitlines()
    title = rows.pop(0)
    signature = rows.pop()[1:]
    draw.rectangle((left, 0, right-1, 246), fill="#081829")
    draw.rectangle((left, 0, right-1, 25), fill="#030912")
    draw.line((left, 26, right-1, 26), fill="#62badd")
    draw.line((left, 226, right-1, 226), fill="#477288")
    if key == "iwa01":
        draw.rectangle((281, 190, 301, 205), fill="#081829")
    if key == "iwa02":
        draw.rectangle((315, 108, 340, 246), fill="#081829")
        draw.rectangle((340, 173, 351, 190), fill="#081829")
        draw.line((315, 226, 340, 226), fill="#477288")
    if key == "iwa04":
        draw.rectangle((292, 204, 479, 246), fill="#081829")
        draw.line((292, 226, 479, 226), fill="#477288")
    if key == "iwa05":
        draw.rectangle((325, 111, 331, 123), fill="#081829")
    title_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    draw.text((center, 13), title, anchor="mm", font=title_font, fill="white")
    font_path = "C:/Windows/Fonts/arial.ttf"
    bold_path = "C:/Windows/Fonts/arialbd.ttf"
    for size in range(14, 9, -1):
        normal = ImageFont.truetype(font_path, size)
        bold = ImageFont.truetype(bold_path, size)
        items = []
        for row in rows:
            if not row:
                items.append(("", normal, 4))
                continue
            heading = row.startswith("#")
            font = bold if heading else normal
            width = 465 if key == "iwa04" and row.startswith("Ground Melee x2 >") else right-left-14
            for part in lines(draw, row.lstrip("#"), width, font):
                items.append((part, font, size+2))
        height = sum(item[2] for item in items)
        if height <= 193:
            break
    else:
        raise ValueError(f"Overflow on {key}")
    y = 30+(192-height)//2
    for part, font, step in items:
        draw.text((left+7, y+step//2), part, font=font, anchor="lm",
                  fill="#8edeff" if font == bold else "white")
        y += step
    draw.text((left+7, 237), signature, font=bold, anchor="lm", fill="#b7daed")
    return image
