"""Portable replay controls for the six suites that used to disagree across hosts."""
import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
MEDIA = OUT / "studio-engine-kit" / "media-return"
INK = MEDIA.parent / "inkling"


class PortableReplay(unittest.TestCase):
    def test_historical_outputs(self):
        # Frozen from d06512d. A change to a result must never be hidden by refreshing a source list.
        ledger = json.loads((ROOT / "scripts/replay_hashes.json").read_bytes())
        self.assertEqual(len(ledger), 8)
        for name, digest in ledger.items():
            with self.subTest(receipt=name):
                self.assertEqual(hashlib.sha256((OUT / name).read_bytes()).hexdigest(), digest)

    def test_wrong_pixels_and_equivalent_reencoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for path in [MEDIA / "fixtures.py", MEDIA / "red.idat.b64",
                         MEDIA / "blue.idat.b64", INK / "questions.py"]:
                shutil.copyfile(path, dest / path.name)
            # A valid blue image with the red scanlines must fail the independent pixel check.
            shutil.copyfile(dest / "red.idat.b64", dest / "blue.idat.b64")
            with self.assertRaisesRegex(ValueError, 'square pixels'):
                runpy.run_path(str(dest / "fixtures.py"))
            circle = dest / "circle.idat.b64"
            pixels = zlib.decompress(base64.b64decode((INK / circle.name).read_bytes()))
            def encode(raw):
                circle.write_bytes(base64.b64encode(zlib.compress(raw, level=0)))
            encode(pixels[:-1] + bytes([pixels[-1] ^ 1]))
            fixture = runpy.run_path(str(dest / "questions.py"))
            with self.assertRaisesRegex(ValueError, 'circle pixels'):
                fixture['image']()
            # Same pixels, different bytes. The pixel check passes but the request fingerprint changes.
            encode(pixels)
            self.assertNotEqual(fixture['protocol']()['vision'],
                                json.loads((INK / "protocol.json").read_bytes())['vision'])

    def test_failures_are_collected(self):
        called = []
        run_all = runpy.run_path(str(ROOT / "scripts/verify.py"))['run_all']
        def fail():
            raise ValueError("intentional")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "first, last"):
                run_all([("first", fail), ("control", lambda: called.append(1)), ("last", fail)])
        self.assertEqual(called, [1])


if __name__ == '__main__':
    unittest.main()
