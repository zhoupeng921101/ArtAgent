import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from scripts.create_fool_composition_guide import render_guide


class FoolCompositionGuideTests(unittest.TestCase):
    def test_guide_is_exact_white_background_2_to_3_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                self.assertEqual((1024, 1536), image.size)
                self.assertEqual("RGB", image.mode)
                self.assertEqual((255, 255, 255), image.getpixel((512, 1500)))

    def test_title_safe_zone_center_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                crop = image.crop((154, 1360, 870, 1480))
                self.assertEqual(
                    ((255, 255), (255, 255), (255, 255)), crop.getextrema()
                )

    def test_character_and_light_occupy_opposite_upper_halves(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                left = image.crop((80, 160, 430, 640))
                right = image.crop((570, 420, 900, 1120))
                left_white = Image.new("RGB", left.size, (255, 255, 255))
                right_white = Image.new("RGB", right.size, (255, 255, 255))
                self.assertIsNotNone(
                    ImageChops.difference(left, left_white).getbbox()
                )
                self.assertIsNotNone(
                    ImageChops.difference(right, right_white).getbbox()
                )


if __name__ == "__main__":
    unittest.main()
