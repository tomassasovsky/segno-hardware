"""Gates for the folded footswitch (SEG-126).

The pedal has to drop into the console where a Cherub WTB-006 stands today, and
it has to work: the switch actuates at every pre-travel the Akko spec allows and
never bottoms out, because the stomp lands on the toe bumpers instead. These
tests hold both, plus the brake rules the flat patterns must keep.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import footswitch as F  # noqa: E402


class Action(unittest.TestCase):
    def setUp(self):
        self.d = F.design()

    def test_design_gates(self):
        F.check_design(self.d)

    def test_stop_moves_the_stem_s_stop(self):
        drop = F.underside_z(F.Y_SW) - F.underside_z(F.Y_SW, self.d.theta_stop)
        self.assertAlmostEqual(drop, F.S_STOP, places=4)

    def test_toe_lands_on_its_bumpers(self):
        th = self.d.theta_stop
        low = min(F.rot(*F.to_world(0, w, -self.d.h_toe)[1:], th)[1]
                  for w in (self.d.L - F.T, self.d.L))
        self.assertAlmostEqual(low, F.FLOOR_TOP + F.BUMPER_T, places=4)

    def test_rest_bumpers_sit_on_the_back_wall(self):
        self.assertAlmostEqual(F.underside_z(F.T / 2) - F.BUMPER_T, self.d.z_back, places=6)

    def test_pivot_is_the_wtb006_axle(self):
        w, n = self.d.bearing
        _u, y, z = F.to_world(0, w, n)
        self.assertAlmostEqual(y, F.V.PEDAL_SCREW_BACK, places=6)
        self.assertAlmostEqual(z, F.V.PEDAL_SCREW_Z, places=6)


class FlatPatterns(unittest.TestCase):
    def setUp(self):
        self.d = F.design()

    def test_brake_rules(self):
        for f in (F.treadle_flat(self.d), F.base_flat(self.d), F.bracket_flat(self.d)):
            with self.subTest(part=f.stem):
                F.check_flat(f)

    def test_sled_holes_are_the_wtb006_holes(self):
        holes = sorted((round(x, 3), round(y, 3)) for x, y, _d, what in F.base_flat(self.d).holes
                       if what.startswith("sled"))
        want = sorted((round(s * span / 2, 3), round(y, 3))
                      for y, span in ((F.V.PEDAL_BASE_REAR_BACK, F.V.PEDAL_BASE_SPAN_REAR),
                                      (F.V.PEDAL_BASE_FRONT_BACK, F.V.PEDAL_BASE_SPAN_FRONT))
                      for s in (1, -1))
        self.assertEqual(holes, want)

    def test_bracket_flat_length_develops_to_its_outer_lengths(self):
        f = F.bracket_flat(self.d)
        ys = [p[1] for p in f.outline]
        flat = max(ys) - min(ys)
        seg = F.bracket_segments(self.d)
        self.assertAlmostEqual(flat, sum(seg) - 8 * F.DEV90, places=6)

    def test_switch_cutout_is_mx(self):
        (_x, _y, side, _w), = F.bracket_flat(self.d).squares
        self.assertEqual(side, 14.0)


class Solids(unittest.TestCase):
    """CadQuery checks: the parts inside the WTB-006 case, nothing colliding over
    the whole travel."""

    @classmethod
    def setUpClass(cls):
        cls.d = F.design()

    def test_inside_the_wtb006_envelope(self):
        F.check_envelope(self.d)

    def test_no_interference_over_the_travel(self):
        F.check_sweep(self.d, steps=(0.0, 0.25, 0.5, 0.75, 1.0))

    def test_parts_are_single_valid_solids(self):
        for s in (F.treadle_solid(self.d), F.base_solid(self.d), F.bracket_solid(self.d)):
            self.assertTrue(s.isValid())
            self.assertEqual(len(s.Solids()), 1)


if __name__ == "__main__":
    unittest.main()
