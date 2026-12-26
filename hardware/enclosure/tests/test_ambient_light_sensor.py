"""Ambient light sensor window, carrier and diffuser (tomassasovsky/segno#1564,
SEG-134).

A VEML7700 on an Adafruit 4162 breakout screws into a black PETG carrier bonded
to the lid underside at the owner's spot A. A white PETG diffuser cup sits in
the hole with its face flush with the lid. Both parts are designed in Fusion
and exported to hardware/als_mount; these tests read those exports.
"""
import json
import math
from pathlib import Path
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import segno_enclosure as enclosure

LOGO = Path(__file__).resolve().parents[2] / "decals" / "reference" / "segno_logo_lid.json"


class SensorWindow(unittest.TestCase):

    def setUp(self):
        self.cuts = {c["ref"]: c for c in enclosure.faceplate_holes()}
        self.hole = self.cuts["ALS"]

    def test_spot_a_is_midway_between_clear_and_bank_on_the_logo_centre_line(self):
        clear, bank = self.cuts["CLEAR"], self.cuts["BANK"]
        mid = (clear["u"] + clear["w"] / 2 + bank["u"] + bank["w"] / 2) / 2
        self.assertAlmostEqual(self.hole["u"], mid, places=9)
        self.assertEqual(self.hole["v"], 385.0)
        xs = [p[0] for parts in json.loads(LOGO.read_text())["bodies"].values()
              for loop in parts for p in loop["pts"]]
        self.assertAlmostEqual(self.hole["u"], (min(xs) + max(xs)) / 2, delta=0.1)

    def test_the_smallest_painted_hole_clears_the_largest_diffuser_by_the_fit(self):
        smallest = self.hole["d"] - enclosure.SHOP_TOL - 2 * enclosure.COAT_MAX
        largest = enclosure.ALS_DIFF_MAX
        self.assertGreaterEqual(smallest - largest, 0.20 - 1e-9)

    def test_the_hole_is_clear_of_every_other_opening_and_the_rear_fold(self):
        box = enclosure._bbox(self.hole)
        for ref, cut in self.cuts.items():
            if ref == "ALS":
                continue
            with self.subTest(ref=ref):
                self.assertFalse(enclosure._overlap(box, enclosure._bbox(cut), clr=20.0))
        self.assertGreater(enclosure.FP_V - box[3], 15.0)

    def test_the_laser_cuts_it(self):
        self.assertIn("ALS", {c["ref"] for c in enclosure.faceplate_metal_cuts()})


class CutFiles(unittest.TestCase):
    """The window in the files the shop cuts from, not just in the schedule:
    the generated lid DXF and the flat exported from the formed Fusion lid."""

    def sensor_circles(self, path):
        import ezdxf
        r = enclosure.ALS_HOLE_D / 2
        return [c for c in ezdxf.readfile(path).modelspace().query("CIRCLE")
                if abs(c.dxf.radius - r) < 1e-6]

    def test_the_generated_lid_drawing_cuts_it(self):
        path = Path(enclosure.OUT) / "segno_faceplate.dxf"
        if not path.exists():
            self.skipTest("run segno_enclosure.py first")
        circles = self.sensor_circles(path)
        self.assertEqual(len(circles), 1)
        c = circles[0]
        self.assertEqual(c.dxf.layer, "CUT")
        self.assertAlmostEqual(c.dxf.center.x, enclosure.LID_OX + enclosure.ALS_U, places=6)
        self.assertAlmostEqual(c.dxf.center.y, enclosure.LID_FRONT_FL + enclosure.LID_FRONT_EXTRA
                               + enclosure.ALS_V, places=6)

    def test_the_formed_flat_from_fusion_cuts_the_same_hole(self):
        path = Path(enclosure.HERE) / "formed" / "segno_faceplate_flat.dxf"
        circles = self.sensor_circles(path)
        self.assertEqual(len(circles), 1, "formed flat is stale: re-export it from Fusion")
        c = circles[0]
        # drawn from the opposite face: mirrored across the blank's width
        self.assertAlmostEqual(c.dxf.center.x, enclosure.LID_OX + enclosure.ALS_U - enclosure.LID_W,
                               places=4)
        self.assertAlmostEqual(c.dxf.center.y, enclosure.LID_FRONT_FL + enclosure.LID_FRONT_EXTRA
                               + enclosure.ALS_V, places=4)


MOUNT = Path(enclosure.ALS_MOUNT)


def _step(stem):
    import cadquery as cq
    return cq.importers.importStep(str(MOUNT / (stem + ".step"))).val()


class Diffuser(unittest.TestCase):
    """The cup, as installed: face flush with the lid, open end toward the sensor."""

    @classmethod
    def setUpClass(cls):
        cls.solid = _step("segno_als_diffuser")

    def test_it_is_the_shank_the_hole_is_sized_for(self):
        bb = self.solid.BoundingBox()
        self.assertAlmostEqual(bb.xlen, enclosure.ALS_DIFF_D, places=3)
        self.assertAlmostEqual(bb.zlen, enclosure.ALS_DIFF_L, places=3)
        self.assertAlmostEqual(bb.zmax, enclosure.ALS_LID_T, places=3)

    def test_its_end_never_reaches_the_lip_and_never_holds_the_carrier_off(self):
        """Face down on the sheet, the face lands flush and the carrier on the
        lid. In the thinnest lid the cup stops the backstop short of the lip; in
        the thickest it sits a little further from it."""
        e = enclosure
        for lid in (e.ALS_LID_T_MIN, e.ALS_LID_T_MAX):
            with self.subTest(lid=lid):
                end = e.ALS_DIFF_L - lid - e.ALS_GLUE       # below the bond face
                self.assertGreaterEqual(e.ALS_LIP_Z0 - end, e.ALS_DIFF_BACKSTOP - 1e-9)
                self.assertLess(e.ALS_LIP_Z0 - end, 0.3)


class Carrier(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.solid = _step("segno_als_carrier")

    def test_it_is_one_valid_solid_with_a_flat_bond_face(self):
        self.assertTrue(self.solid.isValid())
        self.assertEqual(len(self.solid.Solids()), 1)
        top = self.solid.BoundingBox().zmax
        self.assertAlmostEqual(top, -enclosure.ALS_GLUE, places=4)
        bond = [f for f in self.solid.Faces()
                if f.geomType() == "PLANE" and abs(f.Center().z - top) < 1e-6]
        self.assertGreater(sum(f.Area() for f in bond), 500.0)

    def test_it_matches_the_lid_constants(self):
        bb = self.solid.BoundingBox()
        e = enclosure
        self.assertAlmostEqual(bb.zmin, -(e.ALS_GLUE + e.ALS_CARRIER_H + e.ALS_TONGUE_L), places=3)

    def test_the_tongue_hangs_from_the_wall_toward_j22(self):
        """On the down-slope wall the tongue went through the 7-inch screen's
        HDMI ribbon, which runs under the lid just below that edge in the
        console model. It hangs from the +x wall instead, well up the slope."""
        import cadquery as cq
        e = enclosure
        bb = self.solid.BoundingBox()
        rim = -(e.ALS_GLUE + e.ALS_CARRIER_H)
        below = cq.Solid.makeBox(100, 100, 50, cq.Vector(-50, -50, rim - 50 - 0.01))
        tongue = self.solid.intersect(below).BoundingBox()
        self.assertGreater(tongue.xmin, 25.4 / 2)            # beside the board, not under it
        self.assertGreater(tongue.ymin - bb.ymin, 8.0)      # clear of the down-slope edge

    def test_its_envelope_clears_the_parts_under_the_rear_strip(self):
        """The carrier hangs about 15.5 mm into the console. Keep it above the
        power group, inside the walls and short of the lid's rear fold if any of
        them moves."""
        e = enclosure
        (px, py, pz), n = e.als_axis_world()
        v = (0.0, n[2], -n[1])
        bb = self.solid.BoundingBox()
        corners = [(x, y, z) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax)
                   for z in (bb.zmin, bb.zmax)]
        world = [(px + x, py + y * v[1] + z * n[1], pz + y * v[2] + z * n[2]) for x, y, z in corners]
        x0, x1 = min(w[0] for w in world), max(w[0] for w in world)
        lowest = min(w[2] for w in world)
        self.assertLess(max(w[1] for w in world), e.D - e.T - 10.0)
        self.assertGreater(e.FP_V - (e.ALS_V + bb.ymax), 10.0)
        tops = []
        for _ref, u, v_, _ears in e.buck_mounts():
            tops.append((u, e.BUCK_BODY[0], e.T + e.RAIL_T + e.BUCK_BODY[2]))
        for _ref, u, v_, _holes, (su, sv), so, tall in e.aux_board_mounts():
            tops.append((u, su, e.T + so + e.AUX_PCB_T + tall))
        for u, su, top in tops:
            if u + su / 2 < x0 - 10 or u - su / 2 > x1 + 10:
                continue
            with self.subTest(u=u):
                self.assertGreater(lowest - top, 20.0)


class PrintPackage(unittest.TestCase):

    def test_both_parts_ship_in_the_print_package(self):
        archive = Path(enclosure.OUT) / "segno_3dprint.zip"
        if not archive.exists():
            self.skipTest("run segno_enclosure.py first")
        with zipfile.ZipFile(archive) as z:
            names = set(z.namelist())
        for stem in enclosure.ALS_PARTS:
            self.assertTrue({stem + ".step", stem + ".stl"} <= names)


if __name__ == "__main__":
    unittest.main()
