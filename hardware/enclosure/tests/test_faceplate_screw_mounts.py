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

    def test_visible_screws(self):
        rows = fsm.screws()
        kinds = [b[0][:2] for b in rows]
        self.assertEqual({k: kinds.count(k) for k in set(kinds)}, {"S7": 4, "DK": 4, "FR": 2, "BR": 3, "RG": 4})
        rear = {round(b[3], 6) for b in rows if b[0] in ("S7-1", "S7-2", "BR-1", "BR-2", "BR-3")}
        self.assertEqual(len(rear), 1, "the rear screws of both screens share one row")

    def test_a_screw_too_near_a_cutout_is_refused(self):
        moved = [(r, n, u, v - (12.0 if r.startswith("BR") else 0.0)) for r, n, u, v in fsm.screws()]
        with patch.object(fsm, "screws", return_value=moved):
            with self.assertRaisesRegex(AssertionError, "BR-2"):
                fsm.check(self.parts)

    def test_too_much_travel_is_refused(self):
        with patch.object(fsm, "FLOAT", 5.0):
            with self.assertRaisesRegex(AssertionError, "moved"):
                fsm.check(self.parts)


    def test_the_bevel_keeps_the_opening_and_a_straight_edge(self):
        plate = fsm.lid()
        for u, v, w, h in fsm.openings():
            edge = u - w / 2.0
            def metal(du, z0, z1):
                probe = fsm.box(edge - du - 0.01, edge - du + 0.01, v - 1, v + 1, z0, z1)
                return plate.intersect(probe).Volume() / probe.Volume()
            self.assertAlmostEqual(metal(0.05, fsm.UNDER, fsm.UNDER + fsm.BEVEL_LAND), 1.0, 2)
            self.assertAlmostEqual(metal(0.05, fsm.UNDER + fsm.BEVEL_LAND + 0.1, 0), 0.0, 2)
            self.assertAlmostEqual(metal(fsm.BEVEL_W + 0.1, fsm.UNDER, 0), 1.0, 2)
            self.assertAlmostEqual(metal(-0.05, fsm.UNDER, 0), 0.0, 2)


if __name__ == "__main__":
    unittest.main()
