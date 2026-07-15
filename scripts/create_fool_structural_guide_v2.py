"""Render the approved FOOL-COMP-02 structural composition guide."""

from pathlib import Path

from PIL import Image, ImageDraw


WIDTH, HEIGHT = 1024, 1536
FACE_CENTER = (737, 722)
TITLE_TOP = 1352
FIGURE_BOUNDS = (594, 660, 881, 1229)
DOG_BOUNDS = (799, 1075, 952, 1260)

_STRUCTURE = (126, 116, 112)
_AUXILIARY = (194, 185, 202)
_OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "00-参考图"
    / "画风"
    / "愚者-迎光停步-结构导引-v2.png"
)


def _draw_frame(draw: ImageDraw.ImageDraw) -> None:
    left, top = round(WIDTH * 0.05), round(HEIGHT * 0.05)
    right, bottom = WIDTH - left, HEIGHT - top
    draw.line((left, top, right, top), fill=_STRUCTURE, width=4)
    draw.line((left, top, left, bottom), fill=_STRUCTURE, width=4)
    draw.line((right, top, right, bottom), fill=_STRUCTURE, width=4)
    draw.line((left, bottom, 119, bottom), fill=_STRUCTURE, width=4)
    draw.line((905, bottom, right, bottom), fill=_STRUCTURE, width=4)
    draw.line((left, TITLE_TOP, right, TITLE_TOP), fill=_STRUCTURE, width=3)


def _draw_light_and_mountains(draw: ImageDraw.ImageDraw) -> None:
    draw.ellipse((155, 170, 299, 314), outline=_AUXILIARY, width=4)
    for radius in (105, 155, 205):
        draw.arc(
            (227 - radius, 242 - radius, 227 + radius, 242 + radius),
            204,
            72,
            fill=_AUXILIARY,
            width=3,
        )
    for angle_end in ((126, 388), (92, 324), (190, 430)):
        draw.line((227, 242, *angle_end), fill=_AUXILIARY, width=3)

    draw.line(
        ((96, 1008), (245, 874), (363, 968), (488, 820), (620, 954)),
        fill=_AUXILIARY,
        width=4,
        joint="curve",
    )
    draw.line(
        ((286, 1032), (430, 916), (552, 1010), (700, 885), (879, 1024)),
        fill=_AUXILIARY,
        width=3,
        joint="curve",
    )


def _draw_figure(draw: ImageDraw.ImageDraw) -> None:
    # Head and a compact, closed silhouette.
    draw.ellipse((707, 680, 767, 764), outline=_STRUCTURE, width=5)
    draw.polygon(
        ((676, 765), (737, 749), (796, 774), (806, 914), (679, 914)),
        outline=_STRUCTURE,
        fill=None,
        width=5,
    )
    draw.polygon(
        ((685, 906), (798, 906), (842, 1111), (646, 1111)),
        outline=_STRUCTURE,
        fill=None,
        width=5,
    )

    # Closed arms and simplified hands.
    draw.line((680, 784, 629, 895, 670, 982), fill=_STRUCTURE, width=7, joint="curve")
    draw.ellipse((655, 969, 677, 993), outline=_STRUCTURE, width=4)
    draw.line((793, 790, 823, 902, 796, 990), fill=_STRUCTURE, width=7, joint="curve")
    draw.ellipse((784, 978, 806, 1002), outline=_STRUCTURE, width=4)

    # Two grounded legs end close to the approved lower bound.
    draw.polygon(
        ((682, 1108), (737, 1108), (726, 1208), (672, 1225), (657, 1212)),
        outline=_STRUCTURE,
        fill=None,
        width=5,
    )
    draw.polygon(
        ((737, 1108), (796, 1108), (821, 1207), (800, 1228), (748, 1215)),
        outline=_STRUCTURE,
        fill=None,
        width=5,
    )

    # Rose held close to the body.
    draw.line((665, 978, 621, 887), fill=_STRUCTURE, width=4)
    draw.ellipse((602, 866, 628, 892), outline=_STRUCTURE, width=4)
    draw.arc((594, 858, 620, 885), 90, 280, fill=_STRUCTURE, width=3)

    # Staff and bundle remain inside the approved figure bounds.
    draw.line((861, 668, 846, 1218), fill=_STRUCTURE, width=6)
    draw.line((799, 777, 861, 690), fill=_STRUCTURE, width=5)
    draw.polygon(
        ((807, 706), (858, 680), (879, 728), (834, 758)),
        outline=_STRUCTURE,
        fill=None,
        width=4,
    )


def _draw_dog(draw: ImageDraw.ImageDraw) -> None:
    # Separate dog silhouette contained by DOG_BOUNDS.
    draw.polygon(
        (
            (808, 1151),
            (823, 1101),
            (847, 1130),
            (879, 1112),
            (916, 1144),
            (935, 1200),
            (917, 1238),
            (869, 1248),
            (829, 1224),
        ),
        outline=_STRUCTURE,
        fill=None,
        width=5,
    )
    draw.polygon(
        ((824, 1102), (831, 1078), (850, 1129)),
        outline=_STRUCTURE,
        fill=None,
        width=4,
    )
    draw.line((917, 1161, 949, 1126, 940, 1088), fill=_STRUCTURE, width=5, joint="curve")
    draw.line((848, 1233, 840, 1257), fill=_STRUCTURE, width=5)
    draw.line((904, 1238, 912, 1257), fill=_STRUCTURE, width=5)


def _draw_cliff(draw: ImageDraw.ImageDraw) -> None:
    # A broad lower-half cliff with its last line above TITLE_TOP.
    draw.line(
        ((74, 1120), (210, 1092), (359, 1118), (520, 1082), (681, 1114), (792, 1088)),
        fill=_STRUCTURE,
        width=6,
        joint="curve",
    )
    draw.line(
        ((74, 1120), (103, 1202), (90, 1284), (217, 1331), (394, 1312),
         (548, 1336), (706, 1307), (858, 1334), (950, 1302)),
        fill=_STRUCTURE,
        width=5,
        joint="curve",
    )
    draw.line((168, 1176, 252, 1242, 334, 1274), fill=_AUXILIARY, width=3)
    draw.line((455, 1161, 535, 1234, 619, 1271), fill=_AUXILIARY, width=3)


def render_guide(output: Path) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    _draw_frame(draw)
    _draw_light_and_mountains(draw)
    _draw_figure(draw)
    _draw_dog(draw)
    _draw_cliff(draw)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG")


if __name__ == "__main__":
    render_guide(_OUTPUT)
