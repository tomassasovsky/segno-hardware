"""34-LED strip ring for the CONSOLE (#1075, #1088). Units mm.

The standalone ring (strip_ring.py, PR #1083) is a bench prototype with its own
printed top cover, sleeve and bottom. Inside the console the 2 mm aluminium
faceplate is the cover and the case is the enclosure, so this variant keeps
only what sits between the faceplate and the ring carrier:

  lens       white, one piece (owner, 2026-12-23): the lens 0.5 mm proud of
             the faceplate top in the Ø67 window, its inner neck and the encoder
             seat; round it a roof glued to the faceplate underside; the wall
             under the roof carries the strip, LEDs facing in; and the carrier
             presses into a ring at the wall's foot. It was a lens and a cup,
             the cup trapping the lens's flange against the faceplate; both
             were white and the cup was glued anyway, so they are one part;
  retainer, spacer, centre cap
             the standalone encoder stack, the spacer sized for the fitted
             encoder, disc flush with the
             faceplate top, 0.5 mm below the lens face.

Why 34 LEDs: owner's call, 2026-09-30 (#1090). 34 was first forced by the 7in
module (42.9 from the axis at ENC_V 229.16). Since the ring moved to ENC_V 215.0
the module is 57.0 away and a 40-LED cup (r 46.9) would also fit, but at 34 the
LEDs sit 3 mm from the lens instead of 9.6: in the light model one LED lights
~22 deg of the ring instead of ~32, and the ring is ~1.7x brighter at the same
drive, so the comet's head reads sharper. The cup's outer wall is at r 40.3.

Frame: z = 0 is the faceplate TOP at the encoder axis, +z outward, the axis at
the origin. The faceplate underside is z = -FACEPLATE_T. The standalone ring's
frame is this one shifted by its FACE_Z (9.0); every z below is the
standalone's number minus 9 unless stated.

Carrier: the v3 XIAO ring carrier (Ø80) without its Ring24 module, the strip's
DIN soldered to J3 pad 1 from below (SEG-118). It sits LIGHT_LIFT
(7.0) deeper than today's Ring24 stack, the same lift as the standalone, so the
strip's LED faces clear the PCB. Its top
components stay inside r 26.65 or below the chamber (checked in Fusion against
the v3 STEP: ~1 mm3 of grazing each). The encoder nut clamps the retainer on the
diffuser's seat and the carrier hangs from the encoder, as in the standalone. The
encoder is the Same Sky ACZ11BR1E-20FD1-20C, measured on the assembled board.
"""

from math import pi, degrees
from pathlib import Path
import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out_console"

# The cup's wall is sized for 34 LEDs. The fitted strip has 35 (#1075); it fits
# as printed, with the first and last LEDs overlapping slightly at the seam
# (owner, bench fit, 2026-10-23), so the geometry stays at 34.
COUNT = 34
PITCH = 1000 / 144                 # owner's 144/m strip
SEAM = 4.0
STRIP_W, FPC_T, LED_H, LED_SIDE = 12.0, 0.53, 1.6, 5.0
ADHESIVE = 0.2
NEUTRAL_R = (COUNT * PITCH + SEAM) / (2 * pi)
BACK_R = NEUTRAL_R + FPC_T / 2
GLUE_R = BACK_R + ADHESIVE
CUP_R = GLUE_R + 1.6
LED_FACE_R = NEUTRAL_R - FPC_T / 2 - LED_H

FACEPLATE_T = 2.0
UNDER = -FACEPLATE_T               # faceplate underside = the roof's glue plane
LIGHT_LIFT = 7.0
# The standalone's passive-board datum, carried over: PCB top 7.085 below its
# face-7 plane. The board hangs from the encoder: the nut pulls the encoder's
# shoulder up against the spacer, so the spacer sets the board's height.
CARRIER_TOP = -16.085
STRIP_BOTTOM = CARRIER_TOP + 0.085  # the strip edge stands just clear of the PCB
STRIP_TOP = STRIP_BOTTOM + STRIP_W
LENS_R, LENS_BORE_R = 33.4, 25.85  # = the console's RING_OD/RING_ID less clearance
SEAT_R, SEAT_HOLE_R = 25.9, 9.9    # hole clears the encoder body's corners
CAP_SCREWS = [(-18, 0), (18, 0)]
CAP_HEAD_FLOOR_Z = -2.6
CAP_SEAT_Z = CAP_HEAD_FLOOR_Z - 1.0
# The fitted ACZ11, measured on the assembled carrier (owner, 2026-10-16). The
# old 3.5 mm spacer assumed a generic EC11 whose shoulder sat 4.585 above the
# board; the ACZ11's sits 6.39 above it (datasheet 6.5), so the spacer is thinner
# and the board, strip, catches and tower clearance stay where they were.
ENC_BODY_H = 6.39                  # board top to the body top, where the bushing starts
ENC_BUSHING_L = 5.0                # M7x0.75 thread above the body
ENC_SHAFT_TIP = 26.5               # shaft tip above the board
ENC_PUSH_MAX = 0.8                 # switch travel 0.5 + 0.3 drawing tolerance
NUT_T_MAX = 2.1                    # SJ5-43502PM-nut, 2.0 +/- 0.1
SEAT_TOP = -8.0                    # diffuser seat top = retainer underside
RETAINER_TOP = -7.0
ENC_SHOULDER_Z = CARRIER_TOP + ENC_BODY_H
ENC_BODY_HALF_W, ENC_BODY_REACH = 5.85, 7.25  # 11.7 wide; 7.25 of 13.75 on the long side
ENC_BODY_TOL = 0.3                 # drawing's general tolerance through 10 mm
FRONT_JOINT_H = 2.0                # tallest solder joint on the carrier's front, measured;
                                   # U2, C1, C4 and J1 joints sit under the neck at r ~26
# The neck ends at the seat floor's underside. Reaching on to -13.2 it left 2.9 mm
# over those joints, and the printed lens sat on the carrier's pin ends (owner,
# 2026-12-18); ending here leaves 6 mm at any rotation of the board. The light
# that now passes under the neck reaches only the seat floor, which the black
# retainer covers.
NECK_BOTTOM = SEAT_TOP - 2.0
# The lens carries the knob (SEG-219): the encoder stack clamps to the seat, so a
# press runs up the 0.8 mm neck and across the 0.8 mm face to the lens wall, and
# now on into the roof (it ran to a flange on a shelf of the separate cup, which
# the FE below held). Both ends of the face met their walls at sharp corners, the peak of
# that bending. The neck now thickens toward the face and both corners are filled;
# an axisymmetric linear FE (straight push on the seat, flange held by the shelf,
# peak averaged over 0.4 mm) puts the peak at 58 % of the old lens's; the numbers
# are in segno-hardware PR 27.
# All of it is inside the light chamber: the face keeps its thickness between the
# fills, and every face that meets the lid, cup, retainer or carrier is unchanged.
LENS_FACE_T = 0.8
# The owner's first one-piece lens (2026-12-24) sat below the faceplate's top
# in the window; the face now stands LENS_PROUD above it, and the light
# chamber rises with it so the face keeps its thickness.
LENS_PROUD = 0.5
LENS_FACE_Z = LENS_PROUD - LENS_FACE_T   # the face's underside, the chamber's top
CHAMBER_R_IN, CHAMBER_R_OUT = 26.65, 32.6  # the neck's outer face, the lens wall's inner
NECK_EXTRA = 0.4                   # added to the neck's 0.8 mm at the flange's underside
NECK_TAPER_Z = SEAT_TOP - 2.0      # the thickening starts here, at the seat floor's underside
LENS_CORNER = 0.8                  # 45-degree fill in each corner under the face
KNOB_BORE = 12.0                   # purchased knob's blind bore (model assumption)
KNOB_BOTTOM = 1.0                  # knob pushed on to this far above the face, so the
                                   # switch's full travel never bottoms it on the face

# Carrier press fit (#1090, SEG-223). The v3 carrier has no screw holes. Its
# board presses into a ring at the wall's foot and friction holds it there;
# nothing flexes. The wall's foot is the stop above the board. The earlier
# design's three snap arms bent too easily and did not hold the board (owner,
# 2026-12-18), and the owner asked for a plain snug fit.
#
# A printed bore's size varies by a tenth or two, so the board does not bear on
# the whole bore: the bore clears the board by RING_CLEAR, and twelve small
# vertical crush ribs stand RING_SQUEEZE into the board's edge. Each rib's tip
# shaves or flattens as the board goes in, so the fit stays tight over the
# print's tolerance. A 45-degree chamfer at the ring's mouth starts the board
# straight. The strip seam's lead slot runs down through the ring. A test print
# of the ring alone at 0.05, 0.10, 0.15 and 0.20 mm held the board best at 0.10.
PCB_R, PCB_T = 40.0, 1.6           # v3 carrier: Ø80 Edge.Cuts circle, 1.6 mm FR4
PCB_BOTTOM = CARRIER_TOP - PCB_T
CARRIER_PARTS_R = 37.4             # outermost underside part (D1), measured in Fusion
# The carrier's THT parts (U2, J1, C1-C5, R1-R5, D1) sit on its underside, so
# their soldered pin ends stand up from its top face, under the lens and the
# strip. Their pads span these radii (segno_pedal_ring.kicad_pcb, pad plus
# solder fillet).
CARRIER_TAILS_R = (12.0, 37.3)
TOWER_CLEAR_R = 41.5               # segno_enclosure.S7T_RING_CLEAR_R (tower gate)
TOWER_AIR = 0.3                    # the ring's least air to the printed 7in tower
RING_CLEAR = 0.15                  # the bore's radial clearance round the board
RING_SQUEEZE = 0.10                # each rib's tip inside the board's edge: the
                                   # owner's pick from a 0.05-0.20 test print (2026-12-18)
RING_R_IN = PCB_R + RING_CLEAR
RING_R_OUT = 41.3
RING_BOTTOM = PCB_BOTTOM - 0.8     # below the board: the mouth and the ribs' lead-in
RING_TOP = STRIP_BOTTOM + 2.0      # the band fused to the wall's outer face above the foot
RING_MOUTH = 0.4                   # 45-degree chamfer at the bore's mouth
RIB_COUNT = 12
RIB_W = 1.0                        # tangential width at the bore
RIB_ANGLE0 = 15.0                  # deg; keeps every rib off the strip seam at 0

# Seam notch for the strip's leads (SEG-118). The owner solders the strip's DIN to
# the carrier's J3 pad 1 on its underside, so the joint stays reachable after the
# carrier presses into the cup; +5V and GND go to the near-ring AUX split. All three
# leads leave the strip's ends into the seam gap and pass out through a slot in the
# wall; DIN then runs down the outside of the cup and turns in under the board's
# edge. The slot is a straight cut of
# constant width, centred in the seam gap, open at the wall's foot and reaching up
# past the top lead; the roof and the diffuser's shelf stay whole. Routed in the
# populated Fusion model (2026-12-01), whose ring frame measures depth from the
# roof's underside.
LEAD_D = 1.6                       # each lead's insulated diameter
ROOF_UNDER = UNDER - 1.2           # the roof's underside, the Fusion frame's depth 0
TOP_LEAD_Z = ROOF_UNDER - 3.8      # GND lead's centre where it crosses the wall
NOTCH_THETA = -0.8                 # deg from +x, inside the seam gap
NOTCH_W = 2.4                      # tangential: the leads pass one above the other
NOTCH_R_IN, NOTCH_R_OUT = 38.3, 41.5  # radially through the whole wall
NOTCH_TOP = TOP_LEAD_Z + LEAD_D / 2.0 + 0.4  # 2.6 below the roof's underside

# One piece (owner, 2026-12-23). The lens and the roof are one part, so the
# lens needs no flange and the roof no shelf to hold it: the roof runs in to the
# lens's outer face and the knob's push goes from the face into the roof, which
# is glued to the faceplate. Printed face down, the roof's glue face is a flat
# ring ROOF_SUPPORT_H above the bed, from the lens out to the wall: it prints on
# supports, as the seat already does.
ROOF_SUPPORT_H = FACEPLATE_T


# Hard limits this variant exists to meet (Fusion clone, 2026-09-30, ENC_V 215.0):
SCREEN7_CLEAR_R = 57.0             # 7in module's nearest point to the axis
WINDOW_R = 33.7                    # coated Ø67 window in the faceplate


def annulus(ro, ri, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri)
            .extrude(z1 - z0).val())


def lens():
    """The one-piece lens: the lens in the window, the neck and the seat, the roof
    glued to the faceplate underside, the wall that carries the strip down to
    just above the carrier, the ring the carrier presses into, and the seam
    notch that lets the strip's leads out."""
    body = annulus(LENS_R, LENS_BORE_R, ROOF_UNDER, LENS_PROUD)
    roof = annulus(CUP_R, LENS_R - 0.2, ROOF_UNDER, UNDER)
    wall = annulus(CUP_R, GLUE_R, STRIP_BOTTOM, UNDER)
    body = body.fuse(roof, wall, carrier_ring())
    body = body.cut(annulus(CHAMBER_R_OUT, CHAMBER_R_IN, ROOF_UNDER - 0.01, LENS_FACE_Z))
    entrance = (cq.Workplane("XZ")
                .polyline([(CHAMBER_R_OUT, ROOF_UNDER - 0.01), (LENS_R - 0.39, ROOF_UNDER - 0.01),
                           (CHAMBER_R_OUT, UNDER - 0.40)])
                .close().revolve().val())
    body = body.cut(entrance)
    neck = annulus(CHAMBER_R_IN, LENS_BORE_R, NECK_BOTTOM, UNDER)
    floor = annulus(SEAT_R, SEAT_HOLE_R, SEAT_TOP - 2.0, SEAT_TOP)
    body = body.fuse(neck, floor, *lens_reinforcement())
    return body.cut(seam_notch()).clean()


def lens_reinforcement():
    """The neck's taper with the corner fill above it, and the fill in the lens
    wall's corner; each overlaps the part it joins by 0.2."""
    face, c = LENS_FACE_Z, LENS_CORNER
    r_in, r_out = CHAMBER_R_IN + NECK_EXTRA, CHAMBER_R_OUT
    neck = [(CHAMBER_R_IN - 0.2, NECK_TAPER_Z), (CHAMBER_R_IN, NECK_TAPER_Z), (r_in, UNDER - 1.2),
            (r_in, face - c), (r_in + c, face), (r_in + c, face + 0.2), (CHAMBER_R_IN - 0.2, face + 0.2)]
    wall = [(r_out + 0.2, face - c), (r_out, face - c), (r_out - c, face),
            (r_out - c, face + 0.2), (r_out + 0.2, face + 0.2)]
    return [cq.Workplane("XZ").polyline(p).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
            for p in (neck, wall)]


def _sector(ro, ri, z0, z1, deg_c, width):
    span = degrees(width / ((ro + ri) / 2.0))
    w = (cq.Workplane("XZ").polyline([(ri, z0), (ro, z0), (ro, z1), (ri, z1)]).close()
         .revolve(span, (0, 0, 0), (0, 1, 0)).val())
    return w.rotate((0, 0, 0), (0, 0, 1), deg_c - span / 2.0)


def carrier_ring():
    """The ring at the wall's foot the board presses into: a band fused to the
    wall's outer face, a 45-degree top so it prints on the wall, the bore with a
    chamfered mouth, and the crush ribs."""
    c = RING_MOUTH
    top_out = RING_TOP - (RING_R_OUT - CUP_R)
    band = (cq.Workplane("XZ")
            .polyline([(CUP_R - 0.2, RING_TOP), (CUP_R, RING_TOP), (RING_R_OUT, top_out),
                       (RING_R_OUT, RING_BOTTOM), (RING_R_IN + c, RING_BOTTOM),
                       (RING_R_IN, RING_BOTTOM + c), (RING_R_IN, STRIP_BOTTOM),
                       (CUP_R - 0.2, STRIP_BOTTOM)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
    tip_r = PCB_R - RING_SQUEEZE
    z0, z1 = RING_BOTTOM + c, STRIP_BOTTOM   # ribs start above the mouth
    lead = RING_R_IN - tip_r + 0.1           # 45-degree lead-in at each rib's foot
    lead_in = (cq.Workplane("XZ")
               .polyline([(tip_r - 1.0, z0 - 0.01), (RING_R_IN + 0.11, z0 - 0.01),
                          (tip_r - 1.0, z0 + lead + 1.0)])
               .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
    for i in range(RIB_COUNT):
        rib = (cq.Workplane("XY").workplane(offset=z0)
               .polyline([(RING_R_IN + 0.1, -RIB_W / 2), (tip_r, -0.15), (tip_r, 0.15),
                          (RING_R_IN + 0.1, RIB_W / 2)]).close()
               .extrude(z1 - z0).val()
               .rotate((0, 0, 0), (0, 0, 1), RIB_ANGLE0 + i * 360.0 / RIB_COUNT))
        band = band.fuse(rib.cut(lead_in))
    return band


def seam_notch():
    """The slot the strip's leads leave the wall through: NOTCH_W wide, from below
    the press-fit ring up to NOTCH_TOP, across the wall and the ring at NOTCH_THETA."""
    z0 = RING_BOTTOM - 0.5
    return (cq.Workplane("XY")
            .box(NOTCH_R_OUT - NOTCH_R_IN, NOTCH_W, NOTCH_TOP - z0, centered=(False, True, False))
            .translate((NOTCH_R_IN, 0, z0)).val()
            .rotate((0, 0, 0), (0, 0, 1), NOTCH_THETA))


# The retainer sits inside the cap's rim, so the cap rests on the lens's seat
# (owner, 2026-12-23). Resting on the retainer, the assembled disc stood 1 to
# 1.5 mm proud of the face; with the cap straight on the seat it was flush, so
# the assembled seat stands about SEAT_RISE above its drawn height (support
# remains, or the encoder pushing the centre up). The retainer's bosses are
# SEAT_RISE shorter for the same reason: both parts rest on that seat.
SEAT_RISE = 1.0
RETAINER_R = 23.9                  # 0.3 mm inside the cap rim's 24.2


def encoder_retainer():
    plate = annulus(RETAINER_R, 4.25, SEAT_TOP, RETAINER_TOP)
    for x, y in CAP_SCREWS:
        plate = plate.fuse(cq.Solid.makeCylinder(5, CAP_SEAT_Z - SEAT_RISE + 7.0, cq.Vector(x, y, -7.0)))
        plate = plate.cut(cq.Solid.makeCylinder(1.25, CAP_SEAT_Z + 8.02, cq.Vector(x, y, -8.01)))
    return plate.clean()


# The lid's aluminium centre disc (segno_ring_disc, 2.0 mm, coated with the lid)
# is glued on the cap so the centre matches the faceplate (#1090): the cap's plate
# sits one disc thickness down and the disc's top is flush with the face. The
# screw heads stay where they were and rise into the disc's two access holes.
DISC_T = 2.0
CAP_TOP = -DISC_T


def centre_cap():
    cap = annulus(25.6, 4.25, CAP_TOP - 1.0, CAP_TOP)
    cap = cap.fuse(annulus(25.6, 24.2, -7.0, CAP_TOP - 1.0))
    for x, y in CAP_SCREWS:
        cap = cap.fuse(cq.Solid.makeCylinder(5, CAP_TOP - CAP_SEAT_Z, cq.Vector(x, y, CAP_SEAT_Z)))
        cap = cap.cut(cq.Solid.makeCylinder(1.7, -CAP_SEAT_Z + .02, cq.Vector(x, y, CAP_SEAT_Z - .01)))
        cap = cap.cut(cq.Solid.makeCylinder(3.7, CAP_TOP - CAP_HEAD_FLOOR_Z + .01, cq.Vector(x, y, CAP_HEAD_FLOOR_Z)))
    return cap.clean()


def spacer():
    """Fills the gap from the encoder's shoulder to the seat's top. Its hole is a
    close fit on the M7 thread (Ø7.3: printed holes come out about 0.2 small),
    so it stays centred (owner, 2026-12-23: the Ø10 hole was loose)."""
    return annulus(8, SPACER_HOLE_D / 2.0, ENC_SHOULDER_Z, SEAT_TOP)


SPACER_HOLE_D = 7.3


def led_strip():
    """Reference only: FPC and 34 LED packages, seam on +x."""
    gap = degrees(SEAM / NEUTRAL_R)
    fpc = (cq.Workplane("XZ")
           .polyline([(NEUTRAL_R - FPC_T / 2, STRIP_BOTTOM), (BACK_R, STRIP_BOTTOM),
                      (BACK_R, STRIP_TOP), (NEUTRAL_R - FPC_T / 2, STRIP_TOP)])
           .close().revolve(360 - gap, (0, 0), (0, 1)).val()
           .rotate((0, 0, 0), (0, 0, 1), gap / 2))
    r = NEUTRAL_R - FPC_T / 2 - LED_H / 2
    leds = [cq.Workplane("XY").box(LED_H, LED_SIDE, LED_SIDE)
            .translate((r, 0, (STRIP_TOP + STRIP_BOTTOM) / 2)).val()
            .rotate((0, 0, 0), (0, 0, 1), degrees((SEAM / 2 + (i + .5) * PITCH) / NEUTRAL_R))
            for i in range(COUNT)]
    return fpc, leds


BENCH_PLATE = 120.0                # square faceplate stand-in (fits a 220 mm bed)
BENCH_LEG_H = 34.0                 # under the plate: clears the carrier's underside
                                   # parts (down to about z -26) with the bench below
BENCH_WINDOW_R = 33.5              # the faceplate's Ø67 window, bare


def bench_faceplate():
    """BENCH STAND-IN for the faceplate (print BLACK, #1090): a 2 mm plate with
    the real Ø67 window on four legs, so the console ring can be lit and judged
    at its real optics (34 LEDs, 3 mm chamber) before the ring choice is made.
    Printed plate-down, the bed face is the visible face. The lens's roof glues
    (or tapes) to the plate's underside exactly as it will to the metal; the
    sides are open between the legs, so the carrier's cable leaves freely."""
    h = FACEPLATE_T
    plate = (cq.Workplane("XY").box(BENCH_PLATE, BENCH_PLATE, h, centered=(True, True, False))
             .translate((0, 0, -h)))
    plate = plate.cut(cq.Workplane("XY").workplane(offset=-h - 0.1).circle(BENCH_WINDOW_R).extrude(h + 0.2))
    leg = 8.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.union(cq.Workplane("XY").box(leg, leg, BENCH_LEG_H, centered=(True, True, False))
                                .translate((sx * (BENCH_PLATE - leg) / 2.0, sy * (BENCH_PLATE - leg) / 2.0,
                                            -h - BENCH_LEG_H)))
    solid = plate.val()
    assert solid.isValid() and len(plate.solids().vals()) == 1
    assert (BENCH_PLATE - 2 * leg) / 2.0 > CUP_R + 2.0, "bench legs foul the cup"
    return solid


def print_pose(name, shape):
    """Bed orientation, as the standalone ring prints them: the visible or glue
    face down for the diffuser, cup and cap, everything else as modelled."""
    if name in ("lens", "centre_cap"):
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    return shape.translate((0, 0, -shape.BoundingBox().zmin))


def parts():
    return {"lens": lens(), "encoder_retainer": encoder_retainer(),
            "centre_cap": centre_cap(), "encoder_spacer": spacer()}


def check():
    """The limits this variant exists for; raises on any breach."""
    assert CUP_R + 0.5 <= SCREEN7_CLEAR_R - 2.0, (
        f"cup r {CUP_R:.2f} leaves under 2 mm to the 7in module at r {SCREEN7_CLEAR_R}")
    assert LENS_R < WINDOW_R, "lens does not pass the coated window"
    assert CUP_R - WINDOW_R >= 5.0, "the roof's glue ring is under 5 mm wide"
    assert LED_FACE_R > LENS_R + 1.0, "LED faces foul the lens"
    assert STRIP_TOP <= UNDER - 2.0, "strip top reaches the shelf/roof"
    assert STRIP_BOTTOM > CARRIER_TOP, "strip edge reaches below the carrier PCB top"
    assert CUP_R < TOWER_CLEAR_R, "cup wall reaches the 7in tower's clearance"
    assert RING_R_OUT < TOWER_CLEAR_R, "the press-fit ring reaches the 7in tower's clearance"
    assert 0.1 <= RING_SQUEEZE <= 0.25, "the ribs' squeeze is outside a printable press fit"
    assert RING_CLEAR >= 0.1, "the bore itself grips the board: the ribs no longer set the fit"
    assert RING_R_OUT - RING_R_IN >= 1.0, "the press-fit ring is too thin to hold its shape"
    assert RING_BOTTOM + RING_MOUTH + 0.3 <= PCB_BOTTOM, "the ribs' lead-in reaches the board's edge"
    assert PCB_R - RING_SQUEEZE > CARRIER_PARTS_R + 1.0, "a rib reaches the carrier's underside parts"
    assert (ENC_BODY_HALF_W ** 2 + ENC_BODY_REACH ** 2) ** 0.5 + ENC_BODY_TOL < SEAT_HOLE_R, (
        "the encoder body's corners reach the diffuser seat")
    assert NECK_BOTTOM - CARRIER_TOP >= FRONT_JOINT_H + 0.5, "front solder joints reach the neck"
    assert SEAT_TOP - ENC_SHOULDER_Z >= 1.2, "encoder spacer too thin to print"
    assert ENC_SHOULDER_Z + ENC_BUSHING_L >= RETAINER_TOP + NUT_T_MAX, (
        "the encoder's thread does not pass the nut")
    assert CARRIER_TOP + ENC_SHAFT_TIP - KNOB_BOTTOM < KNOB_BORE, "shaft bottoms in the knob"
    assert KNOB_BOTTOM >= ENC_PUSH_MAX, "a full press bottoms the knob on the face"
    assert RETAINER_R + 5.0 > 18.0 + 5.0 and RETAINER_R < 24.2 - 0.25, "the retainer does not fit inside the cap's rim"
    for i in range(RIB_COUNT):
        a = (RIB_ANGLE0 + i * 360.0 / RIB_COUNT) % 360.0
        assert min(a, 360 - a) > 10, "a crush rib sits in the lead slot"
    half_gap = degrees(SEAM / NEUTRAL_R) / 2.0
    assert abs(NOTCH_THETA) + degrees(NOTCH_W / 2.0 / GLUE_R) < half_gap, (
        "the seam notch reaches the strip's glue band past the seam gap")
    assert NOTCH_R_IN < GLUE_R and NOTCH_R_OUT > RING_R_OUT, "the seam notch does not cross the wall and ring"
    assert NOTCH_W >= LEAD_D + 0.6, "the seam notch pinches the leads"
    assert NOTCH_TOP >= TOP_LEAD_Z + LEAD_D / 2.0 + 0.3, "the seam notch's top pinches the top lead"
    assert NOTCH_TOP < ROOF_UNDER - 1.0, "the seam notch reaches into the roof"
    for name, shape in parts().items():
        assert shape.isValid() and len(shape.Solids()) == 1, name
    return {"leds": COUNT, "neutral_r": NEUTRAL_R, "led_face_r": LED_FACE_R,
            "cup_r": CUP_R, "chamber_mm": LED_FACE_R - LENS_R}


def export():
    OUT.mkdir(exist_ok=True)
    info = check()
    asm = cq.Assembly(name="strip_ring_console_34")
    for name, shape in parts().items():
        cq.exporters.export(shape, str(OUT / f"console_ring_{name}.step"))
        cq.exporters.export(print_pose(name, shape), str(OUT / f"console_ring_{name}.stl"),
                            tolerance=0.03, angularTolerance=0.1)
        asm.add(shape, name=name, color=cq.Color("ivory" if name == "lens" else "black"))
    bench = bench_faceplate()
    cq.exporters.export(bench, str(OUT / "console_ring_bench_faceplate.step"))
    cq.exporters.export(print_pose("bench", bench.rotate((0, 0, 0), (1, 0, 0), 180)),
                        str(OUT / "console_ring_bench_faceplate.stl"),
                        tolerance=0.03, angularTolerance=0.1)
    fpc, leds = led_strip()
    asm.add(fpc, name="strip_backing_reference", color=cq.Color("white"))
    asm.add(cq.Compound.makeCompound(leds), name=f"{COUNT}_leds_reference", color=cq.Color("gold"))
    asm.save(str(OUT / "console_ring_assembly.step"))
    for path in OUT.glob("*.step"):
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    return info


if __name__ == "__main__":
    print(export())
