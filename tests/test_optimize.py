import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import optimize  # noqa: E402


class OptimizeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.src = self.root / "entrada"
        (self.src / "sub").mkdir(parents=True)
        Image.new("RGB", (3000, 2000), (30, 120, 200)).save(self.src / "grande.jpg", quality=95)
        Image.new("RGB", (800, 600), (200, 80, 40)).save(self.src / "sub" / "chica.png")

    def tearDown(self):
        self.tmp.cleanup()

    def test_convierte_y_redimensiona(self):
        out = self.root / "salida"
        self.assertEqual(optimize.main([str(self.src), "-o", str(out), "--max-width", "1200"]), 0)

        grande = out / "grande.webp"
        chica = out / "sub" / "chica.webp"
        self.assertTrue(grande.is_file())
        self.assertTrue(chica.is_file())

        with Image.open(grande) as im:
            self.assertEqual(im.format, "WEBP")
            self.assertLessEqual(im.width, 1200)
            self.assertLessEqual(im.height, 1200)

        with Image.open(chica) as im:
            self.assertEqual(im.format, "WEBP")
            self.assertEqual(im.size, (800, 600))

    def test_carpeta_inexistente_falla(self):
        with self.assertRaises(SystemExit):
            optimize.main([str(self.root / "no-existe")])

    def test_sin_imagenes_devuelve_error(self):
        vacia = self.root / "vacia"
        vacia.mkdir()
        (vacia / "nota.txt").write_text("hola")
        self.assertEqual(optimize.main([str(vacia)]), 1)

    def test_dry_run_no_escribe(self):
        out = self.root / "dry"
        self.assertEqual(optimize.main([str(self.src), "-o", str(out), "--dry-run"]), 0)
        self.assertFalse(out.exists())

    def test_cli_de_punta_a_punta(self):
        out = self.root / "cli"
        result = subprocess.run(
            [sys.executable, str(ROOT / "optimize.py"), str(self.src), "-o", str(out)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((out / "grande.webp").is_file())


if __name__ == "__main__":
    unittest.main()
