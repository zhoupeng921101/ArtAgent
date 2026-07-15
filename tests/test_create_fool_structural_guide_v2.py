import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from scripts.create_fool_structural_guide_v2 import (
    DOG_BOUNDS,
    FACE_CENTER,
    FIGURE_BOUNDS,
    HEIGHT,
    TITLE_TOP,
    WIDTH,
    render_guide,
)


class FoolStructuralGuideV2Tests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.output = Path(self.temp_dir.name) / "guide.png"

    def test_geometry_constants_are_the_approved_values(self):
        self.assertEqual((1024, 1536), (WIDTH, HEIGHT))
        self.assertEqual((737, 722), FACE_CENTER)
        self.assertEqual(1352, TITLE_TOP)
        self.assertEqual((594, 660, 881, 1229), FIGURE_BOUNDS)
        self.assertEqual((799, 1075, 952, 1260), DOG_BOUNDS)

    def test_output_is_rgb_png_and_title_center_is_white(self):
        render_guide(self.output)
        with Image.open(self.output) as image:
            self.assertEqual("PNG", image.format)
            self.assertEqual("RGB", image.mode)
            self.assertEqual((1024, 1536), image.size)
            title_center = image.crop((120, 1365, 904, 1480))
            self.assertEqual(
                ((255, 255), (255, 255), (255, 255)),
                title_center.getextrema(),
            )

    def test_face_figure_dog_cliff_and_light_regions_are_drawn(self):
        render_guide(self.output)
        with Image.open(self.output) as image:
            for box in (
                (700, 680, 775, 765),
                (594, 660, 881, 1229),
                (799, 1075, 952, 1260),
                (70, 1050, 950, 1350),
                (120, 120, 430, 600),
            ):
                crop = image.crop(box)
                white = Image.new("RGB", crop.size, (255, 255, 255))
                self.assertIsNotNone(ImageChops.difference(crop, white).getbbox())


if __name__ == "__main__":
    unittest.main()
