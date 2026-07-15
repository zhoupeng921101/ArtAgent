import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.gate_check import Report, check_asset


class GrayContrastGateTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.image_path = Path(self.temp_dir.name) / "sample-card-v1-c1.png"
        Image.new("RGB", (1024, 1536), (128, 128, 128)).save(self.image_path)

    @staticmethod
    def gray_item(report):
        return next(item for item in report.items if item[1] == "灰度层级")

    def test_missing_gray_threshold_skips_with_observed_spread(self):
        report = Report(self.image_path.name)

        check_asset(self.image_path, kind="card", cfg={}, min_side=1024, rep=report)

        status, _, detail = self.gray_item(report)
        self.assertEqual("SKIP", status)
        self.assertIn("未配置 gray_contrast_min", detail)
        self.assertIn("P90-P10 = 0", detail)
        self.assertFalse(report.failed)

    def test_configured_gray_threshold_still_fails_low_contrast(self):
        report = Report(self.image_path.name)

        check_asset(
            self.image_path,
            kind="card",
            cfg={"gray_contrast_min": 30},
            min_side=1024,
            rep=report,
        )

        status, _, detail = self.gray_item(report)
        self.assertEqual("FAIL", status)
        self.assertIn("P90-P10 = 0", detail)
        self.assertTrue(report.failed)


if __name__ == "__main__":
    unittest.main()
