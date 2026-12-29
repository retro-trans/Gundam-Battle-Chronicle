"""Localize the ULJS-00122 credit roll in its original PSP movie allocation."""
from hashlib import sha1
import json
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont
from archive import WORK, open_disc

OFFSET = 48889856
LENGTH = 26118144
SECTOR = 2048
FRAMES = 2908
SOURCE = WORK / "source/m_ed.pmf"
MOVIE = WORK / "source/m_ed.en.pmf"
CREDITS = WORK / "translation/en/credits.en.json"
FONT = "C:/Windows/Fonts/arial.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"


def credits(text):
    rows = text.splitlines()
    roll = Image.new("RGBA", (480, 3900))
    draw = ImageDraw.Draw(roll)
    for i, line in enumerate(rows):
        if not line:
            continue
        y = 14 + round(3600 * i / (len(rows)-1))
        if "|" in line:
            parts = [(220, "rm", line.split("|")[0]), (240, "lm", line.split("|")[1])]
        else:
            parts = [(240, "mm", line)]
        for x, anchor, name in parts:
            font = ImageFont.truetype(FONT if "|" in line else BOLD, 13 if "|" in line else 16)
            if draw.textlength(name, font=font) > 218:
                raise ValueError(name)
            draw.text((x, y), name, anchor=anchor, font=font, fill="white",
                      stroke_width=1, stroke_fill="#101525")
    return roll


def encode(text, path):
    roll = credits(text)
    roll.save(WORK / "ui/credits_roll.png")
    # Sample the original star field before the first text enters.
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "2", "-i", str(SOURCE),
        "-an", "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    stars = Image.frombytes("RGB", (480, 272), raw)
    # Copy the final logo sequence from the source frames.
    end = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(SOURCE),
        "-an", "-vf", "select=gte(n\\,2478)", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    frame_size = 480 * 272 * 3
    assert len(end) == (FRAMES - 2478) * frame_size
    encoder = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "480x272", "-r", "30000/1001", "-i", "-",
        "-an", "-c:v", "libx264", "-profile:v", "main", "-level:v", "2.1",
        "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "26", "-bf", "0",
        "-x264-params", "aud=1:ref=1:scenecut=0:keyint=59:min-keyint=59:repeat-headers=1",
        "-force_key_frames", "expr:eq(n,2761)+eq(n,2820)+eq(n,2879)",
        "-f", "h264", str(path)], stdin=subprocess.PIPE)
    for i in range(2820):
        if i < 2478:
            frame = stars.copy()
            y = 270 - round((i - 87) * 1.64)
            frame.paste(roll, (0, y), roll)
        else:
            n = (i-2478)*frame_size
            frame = Image.frombytes("RGB", (480, 272), end[n:n+frame_size])
            if i >= 2714:
                draw = ImageDraw.Draw(frame)
                bg = frame.getpixel((30, 130))
                draw.rectangle((50, 110, 430, 160), fill=bg)
                draw.text((240, 135), "Produced by  Bandai Namco Games Inc.",
                    font=ImageFont.truetype(FONT, 17), fill="black", anchor="mm")
        if i in (360, 1250, 2400, 2800):
            frame.save(WORK / f"ui/credits_{i}.png")
        encoder.stdin.write(frame.tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError("Video encode failed")
    # The final card is static. A single encoder thread keeps the short
    # predictive frames within the 59-byte slots of the original movie.
    tail = subprocess.check_output(["ffmpeg", "-v", "error", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "480x272", "-r", "30000/1001", "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-profile:v", "main", "-level:v", "2.1",
        "-pix_fmt", "yuv420p", "-crf", "26", "-bf", "0", "-x264-params",
        "aud=1:ref=1:scenecut=0:keyint=59:repeat-headers=1:threads=1:mbtree=0",
        "-f", "h264", "-"], input=frame.tobytes()*(FRAMES-2820))
    with path.open("ab") as output:
        output.write(tail)


def groups(source):
    return [i for i in range(1, len(source)//SECTOR) if source[i*SECTOR+17] == 0xbb]


def frames(video):
    offsets = [m.start() for m in re.finditer(b"\\x00\\x00\\x00\\x01\\x09", video)]
    if len(offsets) != FRAMES:
        raise ValueError(f"Unexpected frame count {len(offsets)}")
    return [video[a:b] for a, b in zip(offsets, offsets[1:]+[len(video)])]


def original_layout(source, video):
    """Keep the original time codes, frame sizes, sector boundaries and audio."""
    data = frames(video)
    result = bytearray(source)
    index = 0
    starts = groups(source)
    for start, stop in zip(starts, starts[1:] + [len(source)//SECTOR]):
        pos = start*SECTOR
        count = int.from_bytes(source[pos+54:pos+56],"big")
        group = data[index:index+count]
        if index < 59:
            index += count
            continue
        stream = bytearray()
        for i, frame in enumerate(group):
            size = int.from_bytes(source[pos+56+i*4:pos+60+i*4],"big") & 0x7fffff
            extra = size - len(frame)
            if extra < 6:
                raise ValueError(f"Frame {index+i} exceeds capacity by {6-extra} bytes")
            stream.extend(frame+b"\0\0\0\1\x0c"+b"\xff"*(extra-6)+b"\x80")
        cursor = 0
        for sector in range(start,stop):
            base = sector*SECTOR
            if source[base+17] == 0xbd:
                continue
            p = source.index(b"\0\0\1\xe0",base+14,base+SECTOR)
            end = p+6+int.from_bytes(source[p+4:p+6],"big")
            p += 9+source[p+8]
            result[p:end] = stream[cursor:cursor+end-p]
            cursor += end-p
        if cursor != len(stream):
            raise ValueError(f"Unexpected packet layout at {start}")
        index += count
    return result


def render(source, text):
    SOURCE.write_bytes(source)
    path = SOURCE.with_suffix(".h264")
    encode(text, path)
    movie = original_layout(source, path.read_bytes())
    if len(movie) != LENGTH:
        raise ValueError("Unexpected movie size")
    for pos in range(SECTOR, LENGTH, SECTOR):
        if source[pos+17] == 0xbd and source[pos:pos+SECTOR] != movie[pos:pos+SECTOR]:
            raise ValueError("Audio packet changed")
    MOVIE.write_bytes(movie)
    print("Credits",sha1(movie).hexdigest(),flush=True)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(MOVIE),"-an","-f","null","-"],check=True)
    return movie


def main():
    row, = json.loads(CREDITS.read_text("utf8"))
    with open_disc() as disc:
        source = disc[OFFSET:OFFSET+LENGTH]
    if sha1(source).hexdigest()!=row["hash"]:
        raise ValueError("Unexpected original credits")
    render(source, row["en"])


if __name__=="__main__":
    main()
