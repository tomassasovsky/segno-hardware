"""The faceplate variant that carries the screens and the ring (SEG-319)."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import faceplate_screw_mounts as fsm


class FaceplateScrewMountsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = fsm.parts()

    def test_the_design_passes_its_fit_checks(self):
        info = fsm.check(self.parts)
        self.assertGreaterEqual(info["pi_air"], 25.0)
        self.assertGreater(info["foam_gap"], 0.3)

    def test_boss_counts(self):
        kinds = [b[0][:2] for b in fsm.bosses()]
        self.assertEqual({k: kinds.count(k) for k in set(kinds)}, {"S7": 4, "DK": 5, "BR": 3, "RG": 4})

    def test_a_boss_too_near_a_cutout_is_refused(self):
        moved = [(r, t, n, u, v - (12.0 if r.startswith("BR") else 0.0)) for r, t, n, u, v in fsm.bosses()]
        with patch.object(fsm, "bosses", return_value=moved):
            with self.assertRaisesRegex(AssertionError, "BR-1"):
                fsm.check(self.parts)


if __name__ == "__main__":
    unittest.main()
