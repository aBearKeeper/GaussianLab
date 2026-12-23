import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from gaussianlab import api, worker
from gaussianlab.core import Error, read, write
from gaussianlab.process import gpu_slot


class TaskTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        for name, value in (
            ("gaussianlab.api.RUNS", self.home / "runs"),
            ("gaussianlab.worker.HOME", self.home),
        ):
            ctx = patch(name, value)
            ctx.start()
            self.addCleanup(ctx.stop)
        self.data = self.home / "testscene"
        self.data.mkdir()
        for i, split in enumerate(("train", "test")):
            write(
                self.data / ("transforms_" + split + ".json"),
                dict(
                    camera_angle_x=0.8,
                    frames=[
                        dict(
                            file_path="img",
                            time=i,
                            transform_matrix=[[int(i == j) for j in range(4)] for i in range(4)],
                        )
                    ],
                ),
            )
        (self.data / "img.png").touch()

    def test_inspect_raw_photos(self):
        photos = self.home / "photos"
        photos.mkdir()
        for name in ("a.png", "b.JPG", "notes.txt"):
            (photos / name).touch()
        self.assertEqual(api.execute("inspect", input=photos)["frames"], {"images": 2})
        with self.assertRaises(Error):
            api.execute("inspect", input=photos / "a.png")

    def train(self, run):
        dest = run / "model"
        write(run / "resolved.json", dict(model=dict(model_path=str(dest)), iterations=700))
        cloud = dest / "point_cloud/iteration_700"
        cloud.mkdir(parents=True)
        (cloud / "point_cloud.ply").write_bytes(b"ply\nelement vertex 1\n")
        for name in ["deformation", "deformation_table", "deformation_accum"]:
            (cloud / (name + ".pth")).write_bytes(b"test")

    def test_failure_reuse(self):
        def failure(run, phase, spec):
            if phase == "train":
                self.train(run)
            else:
                raise Error("RENDER_FAILED", "synthetic render failure")

        def success(run, phase, spec):
            if phase == "render":
                directory = run / "render/test/ours_700"
                for name in ("renders", "gt"):
                    (directory / name).mkdir(parents=True)
                    (directory / name / "00000.png").write_bytes(b"mock")
                (directory / "video_rgb.mp4").write_bytes(b"mock")
            else:
                write(run / "metrics.json", dict(psnr_db=20.0))

        with patch.object(api, "run_phase", failure):
            original = api.reconstruct("4dgs", self.data)
        self.assertEqual(original["completed"], ["train"])
        self.assertEqual(original["state"], "failed")
        with patch.object(api, "run_phase", success):
            again = api.execute("render", run=original["run_id"])
        self.assertEqual(again["state"], "succeeded")
        self.assertEqual(again["model"], original["model"])
        self.assertNotEqual(again["directory"], original["directory"])
        self.assertEqual(api.result(original["run_id"])["state"], "failed")

    def test_missing_data(self):
        (self.data / "img.png").unlink()
        with self.assertRaises(Error):
            api.reconstruct("4dgs", self.data)

    def test_missing_output(self):
        with patch.object(api, "run_phase", return_value=None):
            r = api.reconstruct("4dgs", self.data)
        self.assertEqual(r["state"], "failed")
        self.assertNotIn("model", r)

    def test_busy(self):
        lock = self.home / "locks/gpu0.lock"
        write(lock.with_suffix(".json"), dict(run_id="other"))
        with gpu_slot(lock):
            with self.assertRaises(Error) as err:
                api.reconstruct("4dgs", self.data)
        self.assertEqual(err.exception.data["run_id"], "other")

    def test_interrupted(self):
        rid = "a" * 32
        folder = api.RUNS / rid
        write(
            folder / "run.json",
            dict(run_id=rid, pid=99999999, state="running", started=time.time()),
        )
        self.assertEqual(api.result(rid)["state"], "interrupted")

    def test_cancel(self):
        def request(run, phase, spec):
            api.execute("cancel", run=spec["run_id"])
            self.train(run)

        with patch.object(api, "run_phase", request):
            r = api.reconstruct("4dgs", self.data)
        self.assertEqual(r["state"], "cancelled")
        self.assertEqual(r["completed"], ["train"])

    def test_invalid_id(self):
        with self.assertRaises(Error):
            api.result("../../x")
