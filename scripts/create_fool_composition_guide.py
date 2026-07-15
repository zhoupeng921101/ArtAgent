#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw


WIDTH = 1024
HEIGHT = 1536
WHITE = (255, 255, 255)
LINE = (121, 113, 126)
GUIDE = (196, 187, 205)


def render_guide(output: Path) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)

    margin = 52
    title_top = 1352
    draw.rounded_rectangle(
        (margin, 42, WIDTH - margin, HEIGHT - 42),
        radius=36,
        outline=GUIDE,
        width=5,
    )
    draw.line((margin, title_top, WIDTH - margin, title_top), fill=GUIDE, width=4)

    draw.ellipse((160, 150, 330, 320), outline=GUIDE, width=6)
    draw.line((155, 345, 380, 640), fill=GUIDE, width=5)
    draw.line((115, 740, 455, 650, 610, 720), fill=GUIDE, width=5)

    draw.ellipse((690, 500, 760, 580), outline=LINE, width=9)
    draw.line((700, 585, 660, 870, 720, 1110), fill=LINE, width=12)
    draw.line((720, 650, 610, 805), fill=LINE, width=10)
    draw.line((720, 650, 825, 760), fill=LINE, width=10)
    draw.ellipse((590, 790, 625, 825), outline=LINE, width=7)
    draw.line((608, 805, 575, 775), fill=LINE, width=7)
    draw.line((608, 805, 610, 755), fill=LINE, width=7)
    draw.line((608, 805, 645, 772), fill=LINE, width=7)
    draw.ellipse((820, 760, 900, 850), outline=LINE, width=8)
    draw.line((735, 770, 838, 790), fill=LINE, width=8)
    draw.line((660, 870, 620, 1180), fill=LINE, width=12)
    draw.line((700, 875, 770, 1180), fill=LINE, width=12)

    draw.polygon(
        ((75, 1195), (420, 1080), (640, 1165), (950, 1045), (950, 1350), (75, 1350)),
        outline=LINE,
    )
    draw.ellipse((790, 1110, 900, 1210), outline=LINE, width=8)
    draw.line((805, 1160, 760, 1215), fill=LINE, width=7)
    draw.line((865, 1185, 910, 1220), fill=LINE, width=7)

    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)


if __name__ == "__main__":
    render_guide(
        Path("assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png")
    )
