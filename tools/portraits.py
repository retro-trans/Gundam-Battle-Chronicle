"""Assemble Pilot Viewer pages from the game's pilot and mobile suit textures."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def compose(pilot, suit, caption, points):
    # The viewer displays 297x179 pixels and adds the nameplate at (164,165).
    art = Image.new("RGBA", pilot.size)
    draw = ImageDraw.Draw(art)
    draw.rectangle((0, 0, 296, 178), fill="#0a1927")
    suit = suit.resize((152, 149), Image.Resampling.LANCZOS)
    art.paste(suit, (0, 0))
    tint = Image.new("RGBA", art.size, "#081e30")
    art = Image.blend(art, tint, .19)
    mask = Image.new("L", pilot.size)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in points], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.7))
    art.paste(pilot, (0, 0), mask)
    draw = ImageDraw.Draw(art)
    # Keep the top of the original artwork unobstructed. The lower band
    # carries the short excerpts and leaves the right end for the name.
    draw.rectangle((0, 107, 296, 178), fill="#0a1927")
    draw.line((0, 107, 296, 107), fill="#6db1c8")
    parts = caption.split("|")
    for i, part in enumerate(parts[:-1]):
        font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
        if draw.textlength(part, font=font) > 280:
            raise ValueError(part)
        draw.text((8, 117+15*i), part, font=font, fill="#c5dfeb", anchor="lm")
    for size in range(15, 9, -1):
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
        lines = []
        for word in parts[-1].split():
            if lines and draw.textlength(lines[-1]+" "+word, font=font) <= 151:
                lines[-1] += " " + word
            else:
                lines.append(word)
        if draw.textlength(parts[-1],font=font) <= 280:
            lines = [parts[-1]]
            break
        if len(lines) <= 2 and all(draw.textlength(line,font=font) <= 151 for line in lines):
            break
    else:
        raise ValueError(caption)
    for i, line in enumerate(lines):
        y = 152 if len(lines)==1 else 151 + i*16
        draw.text((8, y), line, font=font, fill="white", anchor="lm")
    draw.rectangle((0,0,296,178), outline="#8294a3")
    # Preserve the texture's transparent padding.
    art.putalpha(pilot.getchannel("A"))
    return art
