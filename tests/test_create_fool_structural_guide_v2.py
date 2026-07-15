import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from scripts.create_fool_structural_guide_v2 import (
    DOG_BOUNDS,
    FACE_CENTER,
    FIGURE_BOUNDS,
    HEIGHT,
    TITLE_TOP,
    WIDTH,
    _draw_cliff,
    _draw_dog,
    _draw_figure,
    render_guide,
)


class FoolStructuralGuideV2Tests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.output = Path(self.temp_dir.name) / "guide.png"

    def render_layer(self, draw_layer):
        image = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))
        draw_layer(ImageDraw.Draw(image))
        return image

    def non_white_bbox(self, image):
        white = Image.new("RGB", image.size, (255, 255, 255))
        return ImageChops.difference(image, white).getbbox()

    def assert_bbox_within(self, bbox, bounds):
        self.assertIsNotNone(bbox)
        left, top, right, bottom = bbox
        min_x, min_y, max_x, max_y = bounds
        self.assertGreaterEqual(left, min_x)
        self.assertGreaterEqual(top, min_y)
        self.assertLessEqual(right - 1, max_x)
        self.assertLessEqual(bottom - 1, max_y)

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

    def test_figure_layer_stays_within_approved_bounds(self):
        image = self.render_layer(_draw_figure)
        self.assert_bbox_within(self.non_white_bbox(image), FIGURE_BOUNDS)

    def test_head_ellipse_edges_are_bound_to_face_center(self):
        image = self.render_layer(_draw_figure)
        center_x, center_y = FACE_CENTER
        edge_probes = (
            (center_x, center_y - 42),
            (center_x + 30, center_y),
            (center_x, center_y + 42),
            (center_x - 30, center_y),
        )
        for probe in edge_probes:
            self.assertNotEqual((255, 255, 255), image.getpixel(probe))

    def test_dog_layer_stays_within_approved_bounds(self):
        image = self.render_layer(_draw_dog)
        self.assert_bbox_within(self.non_white_bbox(image), DOG_BOUNDS)

    def test_cliff_layer_stays_in_lower_half_above_title(self):
        image = self.render_layer(_draw_cliff)
        bbox = self.non_white_bbox(image)
        self.assertIsNotNone(bbox)
        _, top, _, bottom = bbox
        self.assertGreaterEqual(top, 1080)
        self.assertLessEqual(bottom - 1, 1338)
        self.assertLessEqual(bottom, TITLE_TOP)

    def test_upper_left_light_region_is_drawn(self):
        render_guide(self.output)
        with Image.open(self.output) as image:
            crop = image.crop((120, 120, 430, 600))
            self.assertIsNotNone(self.non_white_bbox(crop))


if __name__ == "__main__":
    unittest.main()
