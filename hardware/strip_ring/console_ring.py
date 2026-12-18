"""34-LED strip ring for the CONSOLE (#1075, #1088). Units mm.

The standalone ring (strip_ring.py, PR #1083) is a bench prototype with its own
printed top cover, sleeve and bottom. Inside the console the 2 mm aluminium
faceplate is the cover and the case is the enclosure, so this variant keeps
only what sits between the faceplate and the ring carrier:

  diffuser   white; lens flush with the faceplate top in the Ø67 window, hidden
             flange under the faceplate, inner neck and the encoder seat;
  cup        white; its roof is glued to the faceplate underside, its wall
             carries the strip, LEDs facing in, and three arms snap the carrier;
  retainer, spacer, centre cap
             the standalone encoder stack, the spacer sized for the fitted
             encoder, cap flush with the face.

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
UNDER = -FACEPLATE_T               # faceplate underside = the cup's glue plane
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
NECK_BOTTOM = -13.2                # the diffuser neck's lower end
# The lens carries the knob (SEG-219): the encoder stack clamps to the seat, so a
# press runs up the 0.8 mm neck and across the 0.8 mm face to the flange on the
# cup's shelf. Both ends of the face met their walls at sharp corners, the peak of
# that bending. The neck now thickens toward the face and both corners are filled;
# an axisymmetric linear FE (straight push on the seat, flange held by the shelf,
# peak averaged over 0.4 mm) puts the peak at 58 % of the old lens's; the numbers
# are in segno-hardware PR 27.
# All of it is inside the light chamber: the face keeps its thickness between the
# fills, and every face that meets the lid, cup, retainer or carrier is unchanged.
LENS_FACE_T = 0.8
CHAMBER_R_IN, CHAMBER_R_OUT = 26.65, 32.6  # the neck's outer face, the lens wall's inner
NECK_EXTRA = 0.4                   # added to the neck's 0.8 mm at the flange's underside
NECK_TAPER_Z = SEAT_TOP - 2.0      # the thickening starts here, at the seat floor's underside
LENS_CORNER = 0.8                  # 45-degree fill in each corner under the face
KNOB_BORE = 12.0                   # purchased knob's blind bore (model assumption)
KNOB_BOTTOM = 1.0                  # knob pushed on to this far above the face, so the
                                   # switch's full travel never bottoms it on the face

# Carrier snap hold (#1090, SEG-223). The v3 carrier has no screw holes:
# RING_ASSEMBLY.md says it snap-mounts. Three arms hang outside the strip wall and
# click a lead-in catch under the board edge.
#
# The cup prints roof-down, so the arms stand up with their layers across the
# way they bend, the weakest direction in an FDM part. The first print's 1.0 x
# 6 mm arms snapped along a layer line coming off the bed. The second design
# (8 mm wide, 1.8 to 1.0 mm, hanging 15 mm from the roof, the catch 0.6 mm under
# the board and 0.3 mm below it, the arm 0.4 mm off the board's edge) printed in
# PETG but did not hold the board (owner, 2026-12-18): the arms bent too easily,
# and the board could slide 0.4 mm sideways, which left the arm on the far side
# 0.2 mm of catch.
#
# Now each arm is solid with the wall from the roof down to CLIP_ROOT_Z and
# bends only below it, 2.0 mm thick at the root tapering to 1.2 mm. Below the
# wall's foot each arm steps in to CLIP_LAND_R, 0.1 mm off the board's edge, so
# the board stays centred and every catch keeps its full 0.8 mm under it. The
# catch sits CLIP_PLAY under the board, about a print tolerance, so the board is
# held between the wall's foot and the catches. Each arm is about five times as
# stiff as the second design's. A full flex strains the root about 1.3 %, which
# PETG takes with margin.
PCB_R, PCB_T = 40.0, 1.6           # v3 carrier: Ø80 Edge.Cuts circle, 1.6 mm FR4
PCB_BOTTOM = CARRIER_TOP - PCB_T
CLIP_ANGLES = (30.0, 150.0, 270.0)  # deg from +x; the strip seam and its wires are at 0
CLIP_W = 8.0                       # tangential arm width
CLIP_GAP = 0.12                    # arm inner face off the cup wall's outer face
CLIP_T_ROOT, CLIP_T_TIP = 2.0, 1.2  # radial arm thickness, tapering root to catch
CLIP_ROOT_CHAMFER = 0.4            # 45-degree fill in the root's inside corner
CLIP_PLAY = 0.1                    # catch below the board's underside
CLIP_CATCH_R = 39.2                # catch reaches in to here: 0.8 mm under the board edge
CLIP_CATCH_H = 1.6                 # catch height; its underside is the lead-in, about 33 deg
CLIP_STRAIN_MAX = 0.015            # root strain at full flex, for PETG layers
CARRIER_PARTS_R = 37.4             # outermost underside part (D1), measured in Fusion
TOWER_CLEAR_R = 41.5               # segno_enclosure.S7T_RING_CLEAR_R (tower gate)
# Arm relief. CLIP_GAP alone is far below the 0.3-0.5 mm an FDM print keeps open,
# so along the wall's 13 mm the arm would print fused to it. A pocket in the
# wall's outer face behind each arm opens the gap to CLIP_RELIEF_GAP from the
# roof down. The strip is glued to the wall's inner face, which the pocket does
# not reach.
CLIP_RELIEF_GAP = 0.6              # air between arm and wall behind each arm
CLIP_RELIEF_SIDE = 0.5             # pocket wider than the arm on each side
CLIP_R_IN = CUP_R + CLIP_GAP       # arm's inner face
CLIP_ROOT_Z = -7.0                 # arm's root: solid with the wall above, bends below
CLIP_LAND_R = PCB_R + 0.1          # arm's inner face below the wall's foot: locates the board
CLIP_LAND_TOP = STRIP_BOTTOM - 0.3  # where the arm steps in, clear of the wall's foot
CLIP_Z_TOP = PCB_BOTTOM - CLIP_PLAY  # catch's bearing face
CLIP_Z_BOT = CLIP_Z_TOP - CLIP_CATCH_H  # catch's lowest point
CLIP_RELIEF_R = CLIP_R_IN - CLIP_RELIEF_GAP  # pocket floor radius
WALL_MIN = 1.0                     # wall left behind the pocket
# Fully flexed (catch pushed out past the board edge), an arm must still clear the
# printed 7in tower: test_console_ring.py measures it against the tower's STEP.
TOWER_FLEX_AIR = 1.0

# Seam notch for the strip's leads (SEG-118). The owner solders the strip's DIN to
# the carrier's J3 pad 1 on its underside, so the joint stays reachable after the
# carrier clicks into the cup; +5V and GND go to the near-ring AUX split. All three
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

# The lens's flange sits on a shelf under the cup's roof. The cup prints
# roof-down, so a flat shelf stuck 1.25 mm in over the flange's pocket with
# nothing under it, and it printed stringy and curled (owner, 2026-12-18,
# SEG-223). The shelf's face is now a 45-degree cone that starts at the roof's
# opening on the bed, so every layer sits on the one below, and the flange's
# lower outer corner is bevelled to match, SHELF_GAP off it. The cone holds the
# lens up against the faceplate and centres it in the window.
ROOF_R_IN = 35.65                  # the roof's opening, round the lens flange
SHELF_R_IN, SHELF_R_OUT = 34.4, 36.2
SHELF_BOTTOM = UNDER - 2.0
SHELF_GAP = 0.2                    # between the flange's bevel and the cone


def shelf_cone_r(z):
    """The shelf's cone: the roof's opening at the faceplate, 1 mm in per mm down."""
    return ROOF_R_IN + (z - UNDER)


# Hard limits this variant exists to meet (Fusion clone, 2026-09-30, ENC_V 215.0):
SCREEN7_CLEAR_R = 57.0             # 7in module's nearest point to the axis
WINDOW_R = 33.7                    # coated Ø67 window in the faceplate


def annulus(ro, ri, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri)
            .extrude(z1 - z0).val())


def diffuser():
    lens = annulus(LENS_R, LENS_BORE_R, UNDER - 1.2, 0.0)
    lens = lens.fuse(annulus(35.4, LENS_BORE_R, UNDER - 1.2, UNDER))
    lens = lens.cut(annulus(CHAMBER_R_OUT, CHAMBER_R_IN, UNDER - 1.21, -LENS_FACE_T))
    z0 = UNDER - 1.3
    bevel = (cq.Workplane("XZ")
             .polyline([(shelf_cone_r(z0) - SHELF_GAP, z0), (36.0, z0), (36.0, UNDER),
                        (shelf_cone_r(UNDER) - SHELF_GAP, UNDER)])
             .close().revolve().val())
    lens = lens.cut(bevel)
    entrance = (cq.Workplane("XZ")
                .polyline([(CHAMBER_R_OUT, UNDER - 1.21), (33.41, UNDER - 1.21), (CHAMBER_R_OUT, UNDER - 0.40)])
                .close().revolve().val())
    lens = lens.cut(entrance)
    neck = annulus(CHAMBER_R_IN, LENS_BORE_R, NECK_BOTTOM, UNDER)
    floor = annulus(SEAT_R, SEAT_HOLE_R, SEAT_TOP - 2.0, SEAT_TOP)
    return lens.fuse(neck, floor, *lens_reinforcement()).clean()


def lens_reinforcement():
    """The neck's taper with the corner fill above it, and the fill in the lens
    wall's corner; each overlaps the part it joins by 0.2."""
    face, c = -LENS_FACE_T, LENS_CORNER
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


def carrier_clip(deg_c):
    """One snap arm: solid with the wall down to its root, then tapering down
    past the carrier, stepping in to the board's edge, and the catch under the
    board edge with its lead-in underneath."""
    r_in = CLIP_R_IN
    c = CLIP_ROOT_CHAMFER
    profile = [(CUP_R - 0.4, UNDER), (r_in + CLIP_T_ROOT, UNDER),
               (r_in + CLIP_T_ROOT, CLIP_ROOT_Z), (r_in + CLIP_T_TIP, CLIP_Z_TOP),
               (r_in + CLIP_T_TIP, CLIP_Z_BOT), (CLIP_LAND_R, CLIP_Z_BOT),
               (CLIP_CATCH_R, CLIP_Z_TOP - 0.2), (CLIP_CATCH_R, CLIP_Z_TOP),
               (CLIP_LAND_R, CLIP_Z_TOP), (CLIP_LAND_R, CLIP_LAND_TOP), (r_in, CLIP_LAND_TOP),
               (r_in, CLIP_ROOT_Z - c), (r_in - c, CLIP_ROOT_Z),
               (CUP_R - 0.4, CLIP_ROOT_Z)]
    span = degrees(CLIP_W / r_in)
    return (cq.Workplane("XZ").polyline(profile).close()
            .revolve(span, (0, 0, 0), (0, 1, 0)).val()
            .rotate((0, 0, 0), (0, 0, 1), deg_c - span / 2.0))


def clip_root_strain():
    """Root strain when the board's edge pushes the catch fully out: a tapered
    cantilever, root at the roof, loaded mid-catch, deflected by the overlap."""
    length = CLIP_ROOT_Z - (CLIP_Z_TOP - CLIP_CATCH_H / 2.0)
    n, flex = 2000, 0.0
    for i in range(n):              # deflection per unit load, unit width and modulus
        x = (i + 0.5) * length / n  # from the load point toward the root
        t = CLIP_T_TIP + (CLIP_T_ROOT - CLIP_T_TIP) * x / length
        flex += x * x / (t ** 3 / 12.0) * length / n
    load = (PCB_R - CLIP_CATCH_R) / flex
    return load * length * (CLIP_T_ROOT / 2.0) / (CLIP_T_ROOT ** 3 / 12.0)


def clip_relief(deg_c):
    """The pocket in the wall's outer face behind one arm, from the wall's foot
    up to the arm's root, above which arm and wall are one."""
    return _sector(CUP_R + 0.01, CLIP_RELIEF_R, STRIP_BOTTOM - 0.01, CLIP_ROOT_Z,
                   deg_c, CLIP_W + 2 * CLIP_RELIEF_SIDE)


def clip_flex_envelope(deg_c):
    """Everything one arm sweeps while the board's edge pushes its catch out:
    the arm from its relaxed radius out by the catch overlap."""
    return _sector(CLIP_R_IN + CLIP_T_ROOT + (PCB_R - CLIP_CATCH_R), CLIP_R_IN, CLIP_Z_BOT,
                   CLIP_ROOT_Z, deg_c, CLIP_W)


def seam_notch():
    """The slot the strip's leads leave the cup through: NOTCH_W wide, from below
    the wall's foot up to NOTCH_TOP, across the wall at NOTCH_THETA."""
    z0 = STRIP_BOTTOM - 0.5
    return (cq.Workplane("XY")
            .box(NOTCH_R_OUT - NOTCH_R_IN, NOTCH_W, NOTCH_TOP - z0, centered=(False, True, False))
            .translate((NOTCH_R_IN, 0, z0)).val()
            .rotate((0, 0, 0), (0, 0, 1), NOTCH_THETA))


def cup():
    """Roof glued to the faceplate underside; the diffuser's bevelled flange
    rests on the inner shelf's cone; the wall carries the strip down to just above the carrier; three
    arms snap the carrier in place, each over a relief pocket in the wall; the
    seam notch lets the strip's leads out."""
    roof = annulus(CUP_R, ROOF_R_IN, ROOF_UNDER, UNDER)
    z1 = UNDER - (ROOF_R_IN - SHELF_R_IN)  # where the cone reaches the shelf's bore
    shelf = (cq.Workplane("XZ")
             .polyline([(ROOF_R_IN, UNDER), (SHELF_R_OUT, UNDER), (SHELF_R_OUT, SHELF_BOTTOM),
                        (SHELF_R_IN, SHELF_BOTTOM), (SHELF_R_IN, z1)])
             .close().revolve().val())
    wall = annulus(CUP_R, GLUE_R, STRIP_BOTTOM, UNDER)
    for a in CLIP_ANGLES:
        wall = wall.cut(clip_relief(a))
    wall = wall.cut(seam_notch())
    body = roof.fuse(shelf, wall)
    for a in CLIP_ANGLES:
        body = body.fuse(carrier_clip(a))
    return body.clean()


def encoder_retainer():
    plate = annulus(25.6, 4.25, SEAT_TOP, RETAINER_TOP)
    for x, y in CAP_SCREWS:
        plate = plate.fuse(cq.Solid.makeCylinder(5, CAP_SEAT_Z + 7.0, cq.Vector(x, y, -7.0)))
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
    """Fills the gap from the encoder's shoulder to the seat's top."""
    return annulus(8, 5, ENC_SHOULDER_Z, SEAT_TOP)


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
    Printed plate-down, the bed face is the visible face. The cup's roof glues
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
    if name in ("diffuser", "cup", "centre_cap"):
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    return shape.translate((0, 0, -shape.BoundingBox().zmin))


def parts():
    return {"diffuser": diffuser(), "cup": cup(), "encoder_retainer": encoder_retainer(),
            "centre_cap": centre_cap(), "encoder_spacer": spacer()}


def check():
    """The limits this variant exists for; raises on any breach."""
    assert CUP_R + 0.5 <= SCREEN7_CLEAR_R - 2.0, (
        f"cup r {CUP_R:.2f} leaves under 2 mm to the 7in module at r {SCREEN7_CLEAR_R}")
    assert LENS_R < WINDOW_R, "lens does not pass the coated window"
    assert 35.4 > WINDOW_R + 1.0, "diffuser flange does not reach under the faceplate"
    assert LED_FACE_R > SHELF_R_OUT, "LED faces foul the cup's diffuser shelf"
    assert shelf_cone_r(UNDER) - SHELF_GAP >= 35.4, "the flange's bevel cuts its top face"
    assert shelf_cone_r(UNDER - 1.2) - SHELF_GAP > WINDOW_R + 0.3, "the bevel leaves the flange too narrow"
    assert STRIP_TOP <= UNDER - 2.0, "strip top reaches the shelf/roof"
    assert STRIP_BOTTOM > CARRIER_TOP, "strip edge reaches below the carrier PCB top"
    assert CUP_R < TOWER_CLEAR_R, "cup wall reaches the 7in tower's clearance"
    # the arms reach past it, at bearings away from the tower: test_console_ring.py
    # measures their full flex against the tower's STEP
    assert clip_root_strain() <= CLIP_STRAIN_MAX, "snap arm root strains too far"
    assert 0.05 <= CLIP_LAND_R - PCB_R <= 0.15, "the arms' land does not locate the board's edge"
    assert CLIP_LAND_TOP < STRIP_BOTTOM - 0.2, "the arms' land reaches the wall's foot"
    assert CLIP_CATCH_R <= PCB_R - 0.6, "catch overlaps the board edge by too little"
    assert CLIP_CATCH_R > CARRIER_PARTS_R + 1.0, "catch reaches the carrier's underside parts"
    assert (ENC_BODY_HALF_W ** 2 + ENC_BODY_REACH ** 2) ** 0.5 + ENC_BODY_TOL < SEAT_HOLE_R, (
        "the encoder body's corners reach the diffuser seat")
    assert NECK_BOTTOM - CARRIER_TOP >= FRONT_JOINT_H + 0.5, "front solder joints reach the neck"
    assert SEAT_TOP - ENC_SHOULDER_Z >= 1.2, "encoder spacer too thin to print"
    assert ENC_SHOULDER_Z + ENC_BUSHING_L >= RETAINER_TOP + NUT_T_MAX, (
        "the encoder's thread does not pass the nut")
    assert CARRIER_TOP + ENC_SHAFT_TIP - KNOB_BOTTOM < KNOB_BORE, "shaft bottoms in the knob"
    assert KNOB_BOTTOM >= ENC_PUSH_MAX, "a full press bottoms the knob on the face"
    assert CLIP_RELIEF_GAP >= 0.5, "arm relief too narrow to stay open in an FDM print"
    assert CLIP_RELIEF_R - GLUE_R >= WALL_MIN, "relief leaves too little wall behind the strip"
    for a in CLIP_ANGLES:
        assert min(abs(a), abs(360 - a)) > 15, "a snap arm sits on the strip seam"
    half_gap = degrees(SEAM / NEUTRAL_R) / 2.0
    assert abs(NOTCH_THETA) + degrees(NOTCH_W / 2.0 / GLUE_R) < half_gap, (
        "the seam notch reaches the strip's glue band past the seam gap")
    assert NOTCH_R_IN < GLUE_R and NOTCH_R_OUT > CUP_R, "the seam notch does not cross the wall"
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
        asm.add(shape, name=name, color=cq.Color("ivory" if name in ("diffuser", "cup") else "black"))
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
