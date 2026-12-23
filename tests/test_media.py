import tempfile
import unittest
from pathlib import Path
from gaussianlab.core import Error, read
from gaussianlab.lon import scene_input

try:
    from PIL import Image
    from gaussianlab.media import prepare, preprocess, sources
except ImportError:
    prepare = None


@unittest.skipUnless(prepare, "run in the media interpreter")
class Media(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.run_dir = Path(temp.name)
        self.photos = self.run_dir / "photos"
        self.photos.mkdir()
        for i in range(152):
            im = Image.new("RGBA", (40, 30), (0, 50, 175, 0))
            im.putpixel((16, 12), (80, 90, 120, 255))
            im.save(self.photos / f"picture{i}.png")

    def test_sequence(self):
        opts = {
            "intrinsics": [40, 42, 20, 15],
            "order": "filename",
            "crop": [4, 3, 32, 24],
            "edge": 16,
        }
        prepare(
            self.run_dir,
            dict(dataset_path=self.photos, options=opts, method="longaussian"),
            lambda *_: None,
        )
        d = self.run_dir / "dataset"
        k, files = scene_input(d, None)
        self.assertEqual(len(files), 152)
        self.assertEqual([k[n] for n in ["fl_x", "fl_y", "cx", "cy"]], [20, 21, 8, 6])
        self.assertEqual(read(self.run_dir / "frames.json")[2]["source"], "picture2.png")
        with Image.open(files[0]) as im:
            self.assertEqual(im.mode, "RGBA")

    def test_order(self):
        with self.assertRaises(Error) as err:
            sources(self.run_dir, self.photos, {})
        self.assertEqual(err.exception.data["code"], "ORDER_REQUIRED")

    def test_mask(self):
        Image.new("RGB", (40, 30)).save(self.photos / "picture0.png")
        with self.assertRaises(Error) as err:
            preprocess(
                self.run_dir, self.photos, dict(order="filename"), "dynamic-2dgs", lambda *_: None
            )
        self.assertEqual(err.exception.data["code"], "MASK_REQUIRED")

    def test_intrinsics(self):
        with self.assertRaises(Error) as err:
            prepare(
                self.run_dir,
                dict(
                    dataset_path=self.photos, options=dict(order="filename"), method="longaussian"
                ),
                lambda *_: None,
            )
        self.assertEqual(err.exception.data["code"], "MISSING_INTRINSICS")
