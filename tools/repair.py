"""Replace the handwritten maintenance message on the campaign event image."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np


def repair_notice(image, text):
    if text != "IN REPAIR" or image.size != (480, 272):
        raise ValueError("Unexpected repair notice")
    # Interpolate the paper tones between the unmarked pixels in each column.
    pixels = np.array(image)
    for x in range(234, 456):
        column = pixels[:, x, :3]
        mark = column[:, 0].astype(int)-column[:, 1] > 12
        clear = np.flatnonzero(~mark)
        for channel in range(3):
            column[mark,channel] = np.interp(np.flatnonzero(mark),clear,column[clear,channel])
    image = Image.fromarray(pixels)
    image.paste(image.crop((234,0,456,272)).filter(ImageFilter.GaussianBlur(7)), (234,0))
    pen = ImageDraw.Draw(image)
    # Letter strokes follow the slant of the original drawing.
    strokes = [
        [(283, 29), (284, 90)],
        [(313, 87), (313, 22), (365, 91), (363, 22)],
        [(241, 229), (242, 137), (264, 132), (272, 141), (271, 159), (244, 171), (278, 220)],
        [(309, 128), (288, 132), (288, 220), (314, 218)],
        [(289, 173), (307, 170)],
        [(326, 215), (327, 129), (348, 126), (355, 142), (350, 157), (328, 165)],
        [(357, 208), (374, 121), (390, 207)],
        [(364, 172), (383, 169)],
        [(402, 119), (404, 205)],
        [(418, 204), (416, 115), (438, 110), (446, 122), (444, 143), (418, 155), (450, 197)],
    ]
    for path in strokes:
        pen.line(path, fill="#d58bab", width=8, joint="curve")
        for x, y in (path[0], path[-1]):
            pen.ellipse((x-4,y-4,x+3,y+3), fill="#d58bab")
    return image
