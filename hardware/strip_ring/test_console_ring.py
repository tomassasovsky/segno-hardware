"""The console strip ring's limits (#1075, #1088): run with the enclosure venv,
`python -m unittest hardware/strip_ring/test_console_ring.py`."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import console_ring as ring


class ConsoleRingTest(unittest.TestCase):

    def test_limits_hold_and_every_part_is_one_solid(self):
        info = ring.check()
        self.assertEqual(info["leds"], 34)

    def test_cup_clears_the_7in_module(self):
        self.assertLessEqual(ring.CUP_R, ring.SCREEN7_CLEAR_R - 2.0)

    def test_34_keeps_the_leds_close_to_the_lens(self):
        """Why 34 (owner's call, #1090): the LED faces sit about 3 mm outside the
        lens, which keeps one LED's spot narrow and the comet head sharp. A
        40-LED strip would put them 9.6 mm out."""
        self.assertLess(ring.LED_FACE_R - ring.LENS_R, 3.5)

    def test_lens_face_stands_proud_and_the_carrier_sits_one_light_lift_down(self):
        # the owner's first print sat below the faceplate top: the face stands 0.5 proud
        self.assertAlmostEqual(ring.lens().BoundingBox().zmax, ring.LENS_PROUD, places=6)
        # the cap sits one disc thickness down; the glued aluminium disc is flush
        self.assertAlmostEqual(ring.centre_cap().BoundingBox().zmax, -ring.DISC_T, places=6)

    def test_one_piece_only_the_lens_rises_through_the_window(self):
        """The lens and the roof are one part (owner, 2026-12-23). Above the
        faceplate underside there is only the lens, inside the coated window;
        outside it the roof's glue face is a flat ring at the underside, from
        the lens out to the wall, and the part is one solid."""
        lens = ring.lens()
        self.assertEqual(len(lens.Solids()), 1)
        above = ring.annulus(ring.CUP_R + 1.0, ring.WINDOW_R, ring.UNDER + 1e-3, ring.LENS_PROUD + 0.1)
        self.assertLess(lens.intersect(above).Volume(), 1e-6)
        glue = ring.annulus(ring.CUP_R, ring.LENS_R, ring.UNDER - 0.01, ring.UNDER)
        self.assertAlmostEqual(lens.intersect(glue).Volume(), glue.Volume(), delta=0.05)
        self.assertGreaterEqual(ring.CUP_R - ring.WINDOW_R, 5.0)

    def test_lens_reinforcement_stays_inside_the_light_chamber(self):
        """The neck's taper and the corner fills (SEG-219) add plastic only inside
        the chamber, so no face that meets another part moves. Between the fills
        the face keeps its thickness. Control: the plain lens has open corners."""
        face = ring.LENS_FACE_Z
        r_in, r_out = ring.CHAMBER_R_IN, ring.CHAMBER_R_OUT
        lens = ring.lens()
        self.assertTrue(lens.isValid())
        self.assertEqual(len(lens.Solids()), 1)
        # the plain section's walls: everything the reinforcement may sit inside of
        walls = [ring.annulus(r_in, ring.LENS_BORE_R, ring.NECK_BOTTOM, ring.LENS_PROUD),
                 ring.annulus(ring.LENS_R, ring.LENS_BORE_R, face, ring.LENS_PROUD),
                 ring.annulus(ring.LENS_R, r_out, face - ring.LENS_CORNER, ring.LENS_PROUD)]
        chamber = ring.annulus(r_out, r_in, ring.NECK_TAPER_Z, face)
        for part in ring.lens_reinforcement():
            self.assertLess(part.cut(chamber, *walls).Volume(), 1e-6)
            self.assertGreater(part.intersect(chamber).Volume(), 10.0)
            self.assertLess(part.cut(lens).Volume(), 1e-6)
            # control: in the plain lens the same volume is open
            self.assertGreater(part.cut(*walls).Volume(), 10.0)
        # the face between the fills
        a = r_in + ring.NECK_EXTRA + ring.LENS_CORNER
        b = r_out - ring.LENS_CORNER
        self.assertGreater(b - a, 3.9)
        self.assertLess(lens.intersect(ring.annulus(b, a, ring.UNDER - 1.2, face)).Volume(), 1e-6)
        band = ring.annulus(b, a, face, ring.LENS_PROUD)
        self.assertAlmostEqual(lens.intersect(band).Volume(), band.Volume(), places=3)

    def test_carriers_soldered_pin_ends_stand_clear(self):
        """The carrier's THT parts solder on its top face, so their pin ends
        stand up under the lens's neck and the strip. Nothing of the lens or the
        cup comes within 3 mm of the board over the pads' radii, at any rotation
        of the board: the first printed lens, 2.9 mm above them, sat on them."""
        r_in, r_out = ring.CARRIER_TAILS_R
        tails = ring.annulus(r_out, r_in, ring.CARRIER_TOP, ring.CARRIER_TOP + 3.0)
        self.assertLess(ring.lens().intersect(tails).Volume(), 1e-6)
        # the lens's neck now ends at the seat floor, 6 mm up
        self.assertLess(ring.lens().intersect(ring.annulus(r_out, r_in, ring.CARRIER_TOP, ring.CARRIER_TOP + 5.5)).Volume(), 1e-6)
        # the strip's LEDs start higher still, and its backing lies outside the pads
        self.assertGreater(ring.STRIP_BOTTOM + (ring.STRIP_W - ring.LED_SIDE) / 2 - ring.CARRIER_TOP, 3.0)
        self.assertGreater(ring.BACK_R - ring.FPC_T, r_out)

    def test_board_presses_in_snug_and_only_the_ribs_bear_on_it(self):
        """The carrier presses into the ring at the wall's foot (SEG-223): at its
        height the board's edge cuts into every crush rib by RING_SQUEEZE and
        touches no other part of the cup. Moved 0.3 mm sideways it would cut far
        deeper, so it stays centred. Lifted 0.2 mm it would run into the wall's
        foot, the stop above it."""
        import cadquery as cq
        cup = ring.lens()

        def board(dx=0.0, dz=0.0, r=ring.PCB_R):
            return (cq.Workplane("XY").workplane(offset=ring.PCB_BOTTOM + dz)
                    .circle(r).extrude(ring.PCB_T).val().translate((dx, 0, 0)))
        bite = cup.intersect(board()).Volume()
        self.assertGreater(bite, 0.5)
        # only the ribs: shrink the board by the squeeze and nothing touches
        self.assertLess(cup.intersect(board(r=ring.PCB_R - ring.RING_SQUEEZE - 0.01)).Volume(), 1e-6)
        self.assertGreater(cup.intersect(board(dx=0.3)).Volume(), 2.0 * bite)
        self.assertGreater(cup.intersect(board(dz=0.2, r=ring.PCB_R - 0.5)).Volume(), 1.0)
        # twelve ribs, none in the lead slot
        for i in range(ring.RIB_COUNT):
            a = (ring.RIB_ANGLE0 + i * 360.0 / ring.RIB_COUNT) % 360.0
            self.assertGreater(min(a, 360 - a), 10)

    def test_lead_slot_runs_through_the_ring(self):
        """The strip's leads leave through the seam slot; DIN runs down past the
        board's edge, so the slot is open through the ring to below it."""
        import cadquery as cq
        from math import radians, cos, sin
        cup = ring.lens()
        a = radians(ring.NOTCH_THETA)
        for z in (ring.STRIP_BOTTOM - 0.5, ring.PCB_BOTTOM, ring.RING_BOTTOM + 0.1):
            probe = cq.Solid.makeSphere(0.5, cq.Vector(40.8 * cos(a), 40.8 * sin(a), z))
            self.assertLess(cup.intersect(probe).Volume(), 1e-6, f"z {z}")

    def test_ring_clears_the_printed_7in_tower(self):
        """The ring runs right round the cup, so it passes the printed tower's
        nearest bearing; it stays TOWER_AIR clear of the tower's STEP."""
        import cadquery as cq
        enclosure_dir = Path(__file__).resolve().parents[1] / "enclosure"
        sys.path.insert(0, str(enclosure_dir))
        import segno_enclosure as enclosure
        tower = cq.importers.importStep(
            str(enclosure_dir / "out" / "segno_screen7_tower.step")).val()
        under, n = enclosure.screen7_tower_encoder_axis()
        n = cq.Vector(*n).normalized()
        x = cq.Vector(1, 0, 0)
        y = n.cross(x)
        o = cq.Vector(*under) + n * ring.FACEPLATE_T  # ring z = 0: faceplate top
        to_tower = cq.Matrix([[x.x, y.x, n.x, o.x], [x.y, y.y, n.y, o.y],
                              [x.z, y.z, n.z, o.z]])
        self.assertGreater(ring.carrier_ring().transformGeometry(to_tower).distance(tower),
                           ring.TOWER_AIR)

    def test_cap_passes_the_retainer_to_the_seat(self):
        """The cap's rim clears the retainer all round, so the cap rests on the
        lens's seat; lowered onto it, the cap touches the retainer nowhere
        (owner, 2026-12-23). Control: the old Ø51.2 retainer stops the rim."""
        cap = ring.centre_cap().translate((0, 0, ring.SEAT_TOP + 7.0))   # rim on the seat
        ret = ring.encoder_retainer()
        self.assertLess(cap.intersect(ret).Volume(), 1e-6)
        old = ring.annulus(25.6, 4.25, ring.SEAT_TOP, ring.RETAINER_TOP)
        self.assertGreater(cap.intersect(old).Volume(), 1.0)
        self.assertLessEqual(ret.BoundingBox().xlen, 2 * ring.RETAINER_R + 1e-6)

    def test_spacer_matches_the_measured_encoder(self):
        """The board hangs from the ACZ11's shoulder: the spacer runs from the
        shoulder, 6.39 above the board as measured, to the seat's top, and the
        nut still has thread above it."""
        bb = ring.spacer().BoundingBox()
        self.assertAlmostEqual(bb.zmin, ring.CARRIER_TOP + ring.ENC_BODY_H, places=6)
        self.assertAlmostEqual(bb.zmax, ring.SEAT_TOP, places=6)
        self.assertAlmostEqual(bb.zlen, 1.695, places=3)
        thread_past_nut = (ring.ENC_SHOULDER_Z + ring.ENC_BUSHING_L
                           - (ring.RETAINER_TOP + ring.NUT_T_MAX))
        self.assertGreaterEqual(thread_past_nut, 0.0)

    def test_encoder_body_clears_the_lens_seat_at_any_rotation(self):
        """The ACZ11 body rises 0.3 into the seat's hole. Swept through every
        rotation of the carrier (a cylinder at its corner radius plus the
        drawing tolerance), it touches nothing of the lens. Control: the
        old 9.25 hole would."""
        import cadquery as cq
        reach = (ring.ENC_BODY_HALF_W ** 2 + ring.ENC_BODY_REACH ** 2) ** 0.5 + ring.ENC_BODY_TOL
        body = cq.Solid.makeCylinder(reach, ring.ENC_BODY_H,
                                     cq.Vector(0, 0, ring.CARRIER_TOP))
        self.assertLess(ring.lens().intersect(body).Volume(), 1e-6)
        old_seat = ring.annulus(ring.SEAT_R, 9.25, ring.SEAT_TOP - 2.0, ring.SEAT_TOP)
        self.assertGreater(old_seat.intersect(body).Volume(), 0.1)

    def test_seam_notch_lets_the_leads_out_and_leaves_the_rest_whole(self):
        """The strip's leads leave the cup through a slot in the wall at the
        seam (SEG-118): open at the wall's foot, up past the top lead, through
        the whole wall. It cuts nothing of the glue band outside the seam gap,
        and leaves the roof whole."""
        import cadquery as cq
        from math import degrees
        cup = ring.lens()
        slot = ring.seam_notch()
        # the slot is air from the wall's foot to its top; control: plain wall
        probe = (cq.Workplane("XY")
                 .box(ring.CUP_R - ring.GLUE_R + 0.2, ring.NOTCH_W - 0.1,
                      ring.NOTCH_TOP - ring.STRIP_BOTTOM - 0.05, centered=(False, True, False))
                 .translate((ring.GLUE_R - 0.1, 0, ring.STRIP_BOTTOM)).val()
                 .rotate((0, 0, 0), (0, 0, 1), ring.NOTCH_THETA))
        self.assertLess(cup.intersect(probe).Volume(), 1e-6)
        plain_wall = ring.annulus(ring.CUP_R, ring.GLUE_R, ring.STRIP_BOTTOM, ring.UNDER)
        self.assertGreater(plain_wall.intersect(probe).Volume(), 30.0)
        # the strip's glue band outside the seam gap is all still there
        half_gap = degrees(ring.SEAM / ring.NEUTRAL_R) / 2.0
        band = ring.annulus(ring.GLUE_R + 0.5, ring.GLUE_R, ring.STRIP_BOTTOM, ring.STRIP_TOP)
        gap = ring._sector(ring.GLUE_R + 0.6, ring.GLUE_R - 0.1, ring.STRIP_BOTTOM - 0.1,
                           ring.STRIP_TOP + 0.1, 0.0, 2 * ring.NEUTRAL_R * half_gap / degrees(1))
        band = band.cut(gap)
        self.assertAlmostEqual(cup.intersect(band).Volume(), band.Volume(), places=3)
        # below the roof
        roof = ring.annulus(ring.CUP_R, ring.LENS_R, ring.ROOF_UNDER, ring.UNDER)
        self.assertLess(slot.intersect(roof).Volume(), 1e-6)
        # it takes out the wall in the slot and nothing else
        removed = plain_wall.intersect(slot).Volume()
        self.assertAlmostEqual(removed, 39.2, delta=0.5)

    def test_bench_plate_is_the_faceplate_where_it_matters(self):
        bench = ring.bench_faceplate()
        self.assertTrue(bench.isValid())
        # the window is the faceplate's, and the cup's glue face meets the
        # plate underside exactly where it meets the metal
        self.assertEqual(ring.BENCH_WINDOW_R, 33.5)
        glue = ring.annulus(ring.CUP_R, ring.BENCH_WINDOW_R, ring.UNDER - 0.01, ring.UNDER)
        self.assertGreater(ring.lens().intersect(glue).Volume(), 0.9 * glue.Volume())
        self.assertGreater(ring.BENCH_LEG_H, 26.0)


if __name__ == "__main__":
    unittest.main()
