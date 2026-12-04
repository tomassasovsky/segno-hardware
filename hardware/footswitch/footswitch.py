"""Segno folded footswitch (SEG-126): our own pedal in the Cherub WTB-006 envelope.

Three folded parts in 1.5 mm mild steel replace the bought WTB-006:

  TREADLE   the top the foot presses: a flat top on the case's sloped top plane,
            two side flanges carrying the pivot bearings, and a toe flange.
  BASE      a tray: floor, two side walls carrying the pivot, a back wall with
            the cable grommet. The four sled screw holes are the WTB-006's own.
  BRACKET   a hat-section bridge riveted to the floor. Its top is the 1.5 mm
            plate the MX-style switch (Akko V3 Fairy Silent) clips into.

The treadle turns on the WTB-006's own side-screw axis (PEDAL_SCREW_BACK,
PEDAL_SCREW_Z), so the screw heads sit where the console already clears them.
Every part stays inside the WTB-006 envelope, so the faceplate slot, the sleds,
the base holes, the top pad's tile window and the bottom pad pocket all fit it
unchanged. The envelope numbers are read from segno_enclosure, never retyped.

Action. Two compression springs on the bracket lift the toe. At rest the treadle
lies on two rubber bumpers on the back wall's top edge, with its underside just
touching the switch stem. Pressing the toe turns the treadle about the axle; the
stem goes down S_STOP, past the switch's worst pre-travel and short of its
bottom-out, when the toe flange lands on two rubber bumpers on the floor. The
stomp goes through the bumpers and the pivot, never through the switch.

Frame: the pedal frame of the Fusion "Cherub WTB-006 Footswitch" component.
x across (0 on the centreline), y from the case BACK edge (cable end) toward the
toe, z up from the case bottom (the floor's underside). The treadle is built in
its own frame (u, w, n): u = x, w along the top surface from the back edge, n
the outward normal; to_world() maps it.

The STEP models every fold as a sharp corner. A sharp outer corner encloses the
real radius, so every envelope and clearance check made on it is conservative.
The DXF flat patterns carry the real development (K-factor, RI) and are what
the shop cuts.

Run with the enclosure venv: python footswitch.py   (writes out/, runs the gates)
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "enclosure"))
import segno_enclosure as V  # noqa: E402

OUT = os.path.join(HERE, "out")

# --- the WTB-006 envelope (segno_enclosure is the source) --------------------
W_BACK = V.PEDAL_W            # case width at the back edge
W_TOE = V.PEDAL_TOE_W         # ...and at the toe (the case tapers in plan)
D = V.PEDAL_D                 # case length, back to toe
H_BACK = V.PEDAL_BODY_H       # case top at the back edge, above the case bottom
H_TOE = 22.1                  # case top at the toe (segno_enclosure's PEDAL_BODY_H note)
YA = V.PEDAL_SCREW_BACK       # side-screw axis: distance from the back edge
ZA = V.PEDAL_SCREW_Z          # ...and height above the case bottom
HEAD_MAX = (V.PEDAL_SCREW_SPAN - V.PEDAL_W) / 2.0   # 3.45: screw head proud of the case wall
ALPHA = math.atan2(H_BACK - H_TOE, D)               # slope of the case top
CA, SA = math.cos(ALPHA), math.sin(ALPHA)


def hw_env(y):
    """Half the case width at distance y from the back edge."""
    return (W_BACK - (W_BACK - W_TOE) * y / D) / 2.0


def z_env(y):
    """Case top height at distance y from the back edge."""
    return H_BACK - (H_BACK - H_TOE) * y / D


# --- sheet and brake -----------------------------------------------------------
T = 1.5          # 1.5 mm cold-rolled mild steel (DC01), owner 2026-12-04
RI = 1.5         # inside bend radius. Confirm with the shop's trial bend: the flats
                 # are developed from RI and KF, so a different radius re-develops them.
KF = V.KF        # K-factor, the enclosure's 0.33
DIE_V = 8.0      # V8 die on every fold (5.3 x T, normal for 1.5 mm mild steel)
BA90 = math.radians(90.0) * (RI + KF * T)    # bend allowance of a 90 deg fold
DEV90 = (RI + T) - BA90 / 2.0                # per-flap deduction (enclosure convention:
                                             # flap flat = outer length - DEV90)
MIN_FLANGE = DIE_V / 2.0 + RI + T            # shortest outer flange the V8 die forms
RELIEF_W = T                                 # bend relief slot width
HOLE_BEND_MIN = DIE_V / 2.0                  # a cut edge closer than V/2 to a bend line
                                             # rides the die shoulder and distorts
HOLE_EDGE_MIN = 2.0 * T                      # hole edge to a free cut edge

# --- pivot hardware (per side) ---------------------------------------------------
# Outward from the base wall: a round spacer clamped against the base wall, the
# treadle wall riding on it, a washer, the button head. A nyloc nut inside the
# base clamps the stack, so the screw does not turn with the treadle.
SLEEVE_OD = 7.0      # round spacer for M4, Ø7 x 2.0 (brass or nylon; a Ø7 tube cut to length)
SLEEVE_L = 2.0
D_BEARING = 7.3      # treadle bearing bore, bare. Mask it when coating.
D_M4 = V.D_M4        # 4.6, M4 clearance in the base wall
WASHER_OD, WASHER_T = 9.0, 0.8    # DIN 125 M4
HEAD_D, HEAD_H = 7.6, 2.2         # ISO 7380 M4 button head
NUT_AF, NUT_H = 7.0, 5.0          # M4 nyloc (DIN 985)
GAP = (SLEEVE_L - T) / 2.0        # treadle wall to base wall, each side, centred

# --- switch: Akko V3 Fairy Silent, MX structure, 5-pin ---------------------------
MX_CUT = 14.0          # plate cutout, 14.0 square (MX standard, 1.5 mm plate)
MX_ABOVE = 10.2        # plate top to stem top, unpressed: 15.2 PCB-to-stem (Cherry)
                       # less 5.0 plate-top-to-PCB
MX_BELOW = 5.0         # plate top to housing bottom
MX_PINS = 3.3          # pins below the housing bottom
MX_BODY = 15.6         # housing, square
MX_STEM_PROUD = 3.6    # ASSUMED: stem above the top housing at rest (Deskthority: the
                       # stem is "around 3.7 mm tall"). Only the housing-clearance gate reads it.
MX_PRE, MX_PRE_TOL = 2.0, 0.5     # Akko: pre-travel 2.0 +/- 0.5
MX_TRAVEL = 3.3                   # Akko: total travel
S_STOP = 2.9           # stem travel when the toe lands on its bumpers: 0.4 past the
                       # worst pre-travel, 0.4 short of bottom-out
Y_SW = 72.0            # switch centre, from the back edge
ACT_MARGIN = 0.3       # each side of S_STOP must keep at least this

# --- bumpers, springs -------------------------------------------------------------
BUMPER_D, BUMPER_T = 8.0, 1.5     # adhesive polyurethane bumper. Measure the bought
                                  # part: its thickness moves the rest and the stop.
BUMPER_X = 20.0                   # bumpers at x = +/-20 (rest pair and stop pair)
WALL_CLR = 1.0                    # base wall top below the treadle underside, worst case
SPRING_X = 15.0                   # two springs on the bracket top, x = +/-15
SPRING_OD = 8.0                   # located over an M3 nut (corners 6.0)
M3_NUT_E, M3_NUT_H = 6.1, 2.4
M3_HEAD_D, M3_HEAD_H = 5.7, 1.65  # ISO 7380 M3
SPRING_SCREW_L = 6.0              # M3 x 6 button head, head under the bracket top

# --- bracket ---------------------------------------------------------------------
BRK_HW = 22.0          # half width (x)
BRK_TOP_D = 29.0       # top, outer depth (y)
BRK_FOOT = 14.0        # each foot, outer
RIVET_D = 3.3          # Ø3.2 countersunk blind rivet; 120 deg csk to Ø6.0 under the floor
RIVET_CSK = 6.0
RIVET_X = 14.0
RIVET_FROM_LEG = 8.5   # rivet centre to the leg's outer face

# --- base ------------------------------------------------------------------------
D_M3 = V.D_M3_METAL    # 3.6: the four sled screws (M3, driven from inside into the sled)
D_GROMMET = 8.0        # rubber grommet for the switch lead, 8 mm panel hole
GROMMET_X, GROMMET_Z = 20.0, 12.0
FLOOR_TOP = T

STEMS = {"treadle": "segno_footswitch_treadle",
         "base": "segno_footswitch_base",
         "bracket": "segno_footswitch_switch_bracket",
         "pad": "segno_footswitch_bottom_pad"}


# =============================================================================
# Treadle frame
# =============================================================================

def to_world(u, w, n):
    return (u, w * CA + n * SA, H_BACK - w * SA + n * CA)


def to_local(y, z):
    zz = z - H_BACK
    return (y * CA - zz * SA, y * SA + zz * CA)       # (w, n)


def rot(y, z, theta):
    """(y, z) turned by theta about the axle, toe DOWN for theta > 0."""
    ry, rz = y - YA, z - ZA
    return (YA + ry * math.cos(theta) + rz * math.sin(theta),
            ZA - ry * math.sin(theta) + rz * math.cos(theta))


def _bisect(f, lo, hi, n=80):
    flo = f(lo)
    for _ in range(n):
        mid = (lo + hi) / 2.0
        if (f(mid) > 0) == (flo > 0):
            lo, flo = mid, f(mid)
        else:
            hi = mid
    return (lo + hi) / 2.0


def underside_z(y, theta=0.0):
    """World z of the treadle top's underside above world y, turned by theta."""
    p0 = rot(*to_world(0, 0.0, -T)[1:], theta)
    p1 = rot(*to_world(0, 120.0, -T)[1:], theta)
    return p0[1] + (p1[1] - p0[1]) * (y - p0[0]) / (p1[0] - p0[0])


# =============================================================================
# The design, as numbers. Pure arithmetic: the gates and every builder read it.
# =============================================================================

@dataclass
class Design:
    L: float = 0.0            # treadle: toe outer face, local w
    w0: float = 0.0           # treadle: back edge, local w
    theta_stop: float = 0.0   # treadle turn at the stop
    h_toe: float = 0.0        # toe flange outer depth
    side_n: tuple = ()        # side flange bottom edge: (w1, n1, w2, n2) local line
    side_end: float = 0.0     # side flanges end here (local w), before the toe relief
    bearing: tuple = ()       # (w, n) of the axle in the treadle frame
    z_plate: float = 0.0      # bracket top face (the switch plate top)
    z_back: float = 0.0       # base back wall top
    wall_y0: float = 0.0      # base side walls start (after the back corner relief)
    wall_y1: float = 0.0      # ...and end (before the toe flange)
    wall_z1: float = 0.0      # side wall top, behind the axle
    wall_z2: float = 0.0      # side wall top at wall_y1
    toe_y: float = 0.0        # toe bumper centre
    extras: dict = field(default_factory=dict)

    def side_depth(self, w):
        """Treadle side flange outer depth (measured from the top's outer face)."""
        w1, n1, w2, n2 = self.side_n
        return -(n1 + (n2 - n1) * (w - w1) / (w2 - w1))

    def wall_h(self, y):
        """Base side wall height (outer, from the floor's underside)."""
        if y <= YA:
            return self.wall_z1
        return self.wall_z1 + (self.wall_z2 - self.wall_z1) * (y - YA) / (self.wall_y1 - YA)


def hw_t(w):
    """Treadle outer half width at local w (the envelope at the top surface)."""
    return hw_env(w * CA)


def hw_b(y):
    """Base outer half width: inside the treadle wall by T + GAP."""
    return hw_env(y) - T - GAP


def design() -> Design:
    d = Design()
    d.L = D / CA                       # toe outer face meets the top plane at y = D
    d.w0 = T * math.tan(ALPHA)         # back edge cut on the normal: its lower corner at y = 0
    # The switch: the stem top touches the underside at rest.
    d.z_plate = underside_z(Y_SW) - MX_ABOVE
    # The stop: the turn that moves the underside S_STOP down over the stem.
    d.theta_stop = _bisect(lambda th: (underside_z(Y_SW) - underside_z(Y_SW, th)) - S_STOP,
                           0.0, 0.3)
    th = d.theta_stop

    # Toe flange: at the stop its lowest bottom corner sits on the floor bumpers.
    def toe_low(h):
        return min(rot(*to_world(0, w, -h)[1:], th)[1] for w in (d.L - T, d.L))
    d.h_toe = _bisect(lambda h: toe_low(h) - (FLOOR_TOP + BUMPER_T), 2.0, 25.0)
    # Toe bumper under the toe flange, on the floor tongue, kept inside the floor.
    d.toe_y = D - BUMPER_D / 2.0

    # Side flanges: bottom edge 3.0 above the case bottom at the axle, meeting the toe
    # flange's bottom at the toe. At the stop the edge is near level at 3.0.
    w1, n1 = to_local(YA, 3.0)
    d.side_n = (w1, n1, d.L, -d.h_toe)
    d.side_end = d.L - (RI + T) - RELIEF_W
    d.bearing = to_local(YA, ZA)

    # Base back wall: its top edge carries the rest, under the treadle's two bumpers.
    d.z_back = underside_z(T / 2.0) - BUMPER_T
    # Side walls start behind the back wall's corner relief and stop 1.0 short of the
    # toe flange's inner face over the whole travel.
    d.wall_y0 = (RI + T) + RELIEF_W
    inner = []
    for t in (0.0, th / 2.0, th):
        for n in (-T, -d.h_toe):
            inner.append(rot(*to_world(0, d.L - T, n)[1:], t)[0])
    d.wall_y1 = min(inner) - 1.0
    # Side wall top: below the underside by WALL_CLR at rest behind the axle, and at
    # the stop in front of it (both are straight lines in y).
    d.wall_z1 = underside_z(YA) - WALL_CLR
    d.wall_z2 = underside_z(d.wall_y1, th) - WALL_CLR
    d.extras = {
        "spring_rest": underside_z(Y_SW) - d.z_plate,
        "spring_pressed": underside_z(Y_SW, th) - d.z_plate,
    }
    return d


# =============================================================================
# Flat patterns
# =============================================================================

@dataclass
class Flat:
    stem: str
    outline: list                                   # closed polygon (x, y)
    holes: list = field(default_factory=list)       # (x, y, dia, what)
    squares: list = field(default_factory=list)     # (x, y, side, what)
    bends: list = field(default_factory=list)       # ((x0, y0), (x1, y1), name)
    flanges: list = field(default_factory=list)     # (name, min outer length)
    reliefs: list = field(default_factory=list)     # widths
    note: str = ""


def _edge_frame(hw, s):
    """Right-side edge point E, unit outward normal N, for a half-width law hw(s)."""
    ds = 1e-3
    du = (hw(s + ds) - hw(s - ds)) / (2 * ds)
    m = math.hypot(du, 1.0)
    e = (du / m, 1.0 / m)
    return (hw(s), s), (e[1], -e[0])


def _flap_pt(hw, s, depth):
    """Flat point of a side flap point: edge parameter s, outer depth `depth`."""
    (eu, es), (nu, ns) = _edge_frame(hw, s)
    k = depth - 2.0 * DEV90
    return (eu + k * nu, es + k * ns)


def lean_start(s0, depth, lean):
    """Where a flange's back end meets its bottom edge when that end is cut `lean`
    mm along per mm of depth (the treadle's back end, cut vertical in the console)."""
    s = s0
    for _ in range(4):
        s = s0 + depth(s) * lean
    return s


def _mirror(pts):
    return [(-x, y) for x, y in reversed(pts)]


def pan_flat(stem, hw, s0, s1, *, end, end_depth, side, side_depth, side_kinks=(),
             side_lean=0.0, plate_holes=(), flap_holes=(), end_holes=(), squares=()):
    """Flat pattern of a pan: a plate between s0 and s1 (outer), one full-width end
    flap at `end` ("s0" or "s1"), and a side flap on each side over side=(sa, sb),
    outer depth side_depth(s). The side flaps stop short of the end flap behind a
    RELIEF_W slot; the plate runs to its outer edge there, as the end flap does, so
    the end bend runs edge to edge. A free end of a side flap that is not at a plate
    end gets the same relief. Coordinates: x = u across, y = s along."""
    sa, sb = side
    tangent = -(RI + T) + 2.0 * DEV90       # depth whose flat point is the plate-side
                                            # tangent of the side bend
    right = []
    if end == "s0":
        e_out = s0 - (end_depth - 2.0 * DEV90)
        right += [(0.0, e_out), (hw(s0), e_out), (hw(s0), s0 + DEV90)]
        right.append((hw(sa - RELIEF_W), sa - RELIEF_W))
        right += [_flap_pt(hw, sa - RELIEF_W, tangent), _flap_pt(hw, sa, tangent)]
    else:
        right += [(0.0, s0), _flap_pt(hw, s0, DEV90)]
    ks = [lean_start(sa, side_depth, side_lean)] + [k for k in side_kinks if sa < k < sb] + [sb]
    right += [_flap_pt(hw, s, side_depth(s)) for s in ks]
    right += [_flap_pt(hw, sb, tangent), _flap_pt(hw, sb + RELIEF_W, tangent),
              (hw(sb + RELIEF_W), sb + RELIEF_W)]
    if end == "s1":
        e_out = s1 + end_depth - 2.0 * DEV90
        right += [(hw(s1), s1 - DEV90), (hw(s1), e_out), (0.0, e_out)]
    else:
        right += [(hw(s1), s1), (0.0, s1)]
    outline = right + _mirror(right[1:-1])
    f = Flat(stem, outline)
    f.reliefs = [RELIEF_W]
    # bends
    sbl = s1 - DEV90 if end == "s1" else s0 + DEV90
    f.bends.append(((-hw(s1 if end == "s1" else s0), sbl),
                    (hw(s1 if end == "s1" else s0), sbl), "end"))
    for sign in (1, -1):
        p0, p1 = _flap_pt(hw, sa, DEV90), _flap_pt(hw, sb, DEV90)
        f.bends.append(((sign * p0[0], p0[1]), (sign * p1[0], p1[1]),
                        "right" if sign > 0 else "left"))
    f.flanges.append(("end", end_depth))
    f.flanges.append(("side", min(side_depth(s) for s in ks)))
    for x, y, dia, what in plate_holes:
        f.holes.append((x, y, dia, what))
    for s, depth, dia, what in flap_holes:
        px, py = _flap_pt(hw, s, depth)
        f.holes += [(px, py, dia, what), (-px, py, dia, what)]
    for x, depth, dia, what in end_holes:
        y = (s1 + depth - 2 * DEV90) if end == "s1" else (s0 - (depth - 2 * DEV90))
        f.holes.append((x, y, dia, what))
    f.squares += list(squares)
    return f


def treadle_flat(d: Design) -> Flat:
    w_b, n_b = d.bearing
    return pan_flat(STEMS["treadle"], hw_t, d.w0, d.L, end="s1", end_depth=d.h_toe,
                    side=(d.w0, d.side_end), side_depth=d.side_depth,
                    side_lean=math.tan(ALPHA), flap_holes=[(w_b, -n_b, D_BEARING, "pivot bearing")])


def base_flat(d: Design) -> Flat:
    sled = [(side * span / 2.0, y, D_M3, "sled screw M3")
            for y, span in ((V.PEDAL_BASE_REAR_BACK, V.PEDAL_BASE_SPAN_REAR),
                            (V.PEDAL_BASE_FRONT_BACK, V.PEDAL_BASE_SPAN_FRONT))
            for side in (1, -1)]
    rivets = [(sx * RIVET_X, y, RIVET_D, "rivet, csk under")
              for y in bracket_rivet_y() for sx in (1, -1)]
    return pan_flat(STEMS["base"], hw_b, 0.0, D, end="s0", end_depth=d.z_back,
                    side=(d.wall_y0, d.wall_y1), side_depth=d.wall_h, side_kinks=(YA,),
                    plate_holes=sled + rivets,
                    flap_holes=[(YA, ZA, D_M4, "pivot M4")],
                    end_holes=[(GROMMET_X, GROMMET_Z, D_GROMMET, "grommet")])


def bracket_segments(d: Design):
    """Outer lengths along y, toe-ward: foot, leg, top, leg, foot."""
    leg = d.z_plate - FLOOR_TOP
    return [BRK_FOOT, leg, BRK_TOP_D, leg, BRK_FOOT]


def bracket_rivet_y():
    off = BRK_TOP_D / 2.0 + RIVET_FROM_LEG
    return (Y_SW - off, Y_SW + off)


def bracket_flat(d: Design) -> Flat:
    seg = bracket_segments(d)
    flat_len = [seg[0] - DEV90, seg[1] - 2 * DEV90, seg[2] - 2 * DEV90,
                seg[3] - 2 * DEV90, seg[4] - DEV90]
    total = sum(flat_len)
    y0 = -total / 2.0
    edges = [y0]
    for ln in flat_len:
        edges.append(edges[-1] + ln)
    f = Flat(STEMS["bracket"], [(-BRK_HW, y0), (BRK_HW, y0), (BRK_HW, -y0), (-BRK_HW, -y0)])
    names = ["foot rear", "leg rear", "leg front", "foot front"]
    for yb, name in zip(edges[1:5], names):
        f.bends.append(((-BRK_HW, yb), (BRK_HW, yb), name))
    f.flanges = [("foot", seg[0]), ("leg", seg[1])]
    # rivets: RIVET_FROM_LEG from the leg's outer face, on each foot
    for sign, edge in ((-1, edges[1]), (1, edges[4])):
        y = edge + sign * (RIVET_FROM_LEG - DEV90)
        f.holes += [(RIVET_X, y, RIVET_D, "rivet"), (-RIVET_X, y, RIVET_D, "rivet")]
    f.holes += [(SPRING_X, 0.0, 3.4, "spring screw M3"), (-SPRING_X, 0.0, 3.4, "spring screw M3")]
    f.squares.append((0.0, 0.0, MX_CUT, "switch"))
    return f


def pad_flat() -> Flat:
    w, dd, y0 = V.PEDAL_PAD_W, V.PEDAL_PAD_D, V.PEDAL_PAD_BACK_INSET
    f = Flat(STEMS["pad"], [(-w / 2, y0), (w / 2, y0), (w / 2, y0 + dd), (-w / 2, y0 + dd)])
    for x, y, dia, what in base_flat(design()).holes:
        if what.startswith("sled"):
            f.holes.append((x, y, dia, what))
    return f


# =============================================================================
# Gates
# =============================================================================

def _seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _poly_edge_dist(p, poly):
    return min(_seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def _inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def check_flat(f: Flat):
    """Holes clear the bends and the cut edges; flanges and reliefs are formable."""
    # Each feature as (centre, boundary points, radius added to those points).
    feats = [((x, y), [(x, y)], dia / 2.0, what) for x, y, dia, what in f.holes]
    feats += [((x, y), [(x + sx * side / 2, y + sy * side / 2) for sx in (-1, 1) for sy in (-1, 1)],
               0.0, what) for x, y, side, what in f.squares]
    for c, pts, r, what in feats:
        assert _inside(c, f.outline), f"{f.stem}: {what} at ({c[0]:.2f}, {c[1]:.2f}) is off the part"
        for a, b, name in f.bends:
            gap = min(_seg_dist(p, a, b) for p in pts) - r
            assert gap >= HOLE_BEND_MIN - 1e-6, (
                f"{f.stem}: {what} edge {gap:.2f} mm from bend '{name}' (needs {HOLE_BEND_MIN:.1f})")
        gap = min(_poly_edge_dist(p, f.outline) for p in pts) - r
        assert gap >= HOLE_EDGE_MIN - 1e-6, f"{f.stem}: {what} edge {gap:.2f} mm from a cut edge"
    for name, ln in f.flanges:
        assert ln >= MIN_FLANGE - 1e-6, f"{f.stem}: {name} flange {ln:.2f} < {MIN_FLANGE:.2f}"
    for r in f.reliefs:
        assert r >= T - 1e-9, f"{f.stem}: relief {r} narrower than the sheet"


def check_design(d: Design):
    # Switch travel: actuates past the worst pre-travel, stops short of bottom-out.
    assert S_STOP - (MX_PRE + MX_PRE_TOL) >= ACT_MARGIN, "stop does not reach the worst pre-travel"
    assert MX_TRAVEL - S_STOP >= ACT_MARGIN, "stop lets the switch bottom out"
    # The treadle never reaches the switch housing.
    housing_top = d.z_plate + MX_ABOVE - MX_STEM_PROUD
    assert underside_z(Y_SW, d.theta_stop) - housing_top >= 0.3, "treadle reaches the switch housing"
    # Switch pins clear the floor.
    pins = d.z_plate - MX_BELOW - MX_PINS
    assert pins - FLOOR_TOP >= 1.0, f"switch pins {pins - FLOOR_TOP:.2f} above the floor"
    # Pivot stack proud of the treadle wall within the WTB-006's screw heads.
    proud = (SLEEVE_L - T - GAP) + WASHER_T + HEAD_H
    assert proud <= HEAD_MAX + 1e-9, f"pivot head {proud:.2f} proud (WTB-006 {HEAD_MAX:.2f})"
    assert WASHER_OD > D_BEARING + 1.0, "washer does not retain the treadle"
    assert SLEEVE_OD < D_BEARING, "sleeve does not fit the bearing"
    # Bearing hole keeps 2T to the side flange's bottom edge.
    w_b, n_b = d.bearing
    edge = (-n_b + D_BEARING / 2.0) - d.side_depth(w_b)
    assert -edge >= HOLE_EDGE_MIN, f"bearing {-edge:.2f} from the flange edge"
    # The side wall clears the pivot hole above it.
    assert d.wall_h(YA) - (ZA + D_M4 / 2.0) >= HOLE_EDGE_MIN, "pivot hole too near the wall top"
    # Side flanges stay above the case bottom over the travel.
    for th in (0.0, d.theta_stop):
        for w in (d.w0, d.side_end):
            z = rot(*to_world(0, w, -d.side_depth(w))[1:], th)[1]
            assert z >= 0.5, f"side flange reaches z {z:.2f} at theta {th:.4f}"
    # Spring lengths.
    rest, pressed = d.extras["spring_rest"], d.extras["spring_pressed"]
    assert pressed > 6.8, "spring pressed length below the solid-length budget"
    # The stop is a real turn and the toe flange is formable.
    assert 0.02 < d.theta_stop < 0.1
    assert d.h_toe >= MIN_FLANGE
    return {"rest": rest, "pressed": pressed}


def toe_travel(d: Design):
    return to_world(0, d.L, -d.h_toe)[2] - rot(*to_world(0, d.L, -d.h_toe)[1:], d.theta_stop)[1]


# =============================================================================
# DXF + PDF
# =============================================================================

def write_dxf(f: Flat, path):
    doc = V._doc(); msp = doc.modelspace()
    V._poly(msp, f.outline, "CUT")
    for a, b, _name in f.bends:
        V._poly(msp, [a, b], "BEND", closed=False)
    for x, y, dia, _what in f.holes:
        V._circle(msp, x, y, dia)
    for x, y, side, _what in f.squares:
        V._rrect(msp, x - side / 2, y - side / 2, side, side, r=0.3)
    ys = [p[1] for p in f.outline]
    xs = [p[0] for p in f.outline]
    V._note(msp, min(xs), max(ys) + 6, f.note)
    V._save(doc, path)


def _notes(d: Design):
    steel = f"ACERO DC01 laminado en frío de {T:.1f} mm"
    dev = (f"Desarrollo con Ri {RI:.1f} mm y factor K {KF}: deducción {DEV90:.3f} mm por pestaña "
           f"(pestaña plana = largo exterior - deducción). Matriz V{DIE_V:.0f} en todos los plegados. "
           f"Si el Ri real del taller no es {RI:.1f}, avisar: hay que volver a desarrollar.")
    return {
        "treadle": (f"Segno PEDAL - TAPA (segno_footswitch_treadle)  {steel}  CANT. 10. "
                    f"Tres plegados a 90°, todos hacia el mismo lado (ABAJO, opuesto a la cara dibujada, que es la cara de arriba). "
                    f"Pestaña de punta {d.h_toe:.2f} exteriores, de lado a lado. Laterales en cuña (el borde inferior es oblicuo), "
                    f"terminan en un alivio de {RELIEF_W:.1f} mm antes de la punta. Los laterales NO son paralelos: la pieza se angosta "
                    f"hacia la punta, referenciar cada plegado lateral contra su propia línea. 2 agujeros Ø{D_BEARING:.1f} (cojinetes del eje): "
                    f"ENMASCARAR al pintar. {dev} Pintura: negro, ambas caras. Desbarbar."),
        "base": (f"Segno PEDAL - BASE (segno_footswitch_base)  {steel}  CANT. 10. "
                 f"Tres plegados a 90° hacia ARRIBA (hacia la cara dibujada, que es la cara interior). Pared trasera de lado a lado, "
                 f"{d.z_back:.2f} exteriores; laterales con alivio de {RELIEF_W:.1f} mm en ambos extremos y borde superior quebrado en el eje. "
                 f"4 agujeros Ø{D_M3:.1f} (tornillos M3 al soporte), 2 Ø{D_M4:.1f} (eje M4), 1 Ø{D_GROMMET:.0f} (pasacable), "
                 f"4 Ø{RIVET_D:.1f} avellanados a 120° hasta Ø{RIVET_CSK:.1f} por la cara EXTERIOR (de abajo) para remaches ciegos "
                 f"avellanados Ø3.2. {dev} Pintura: negro, ambas caras; los avellanados se pintan."),
        "bracket": (f"Segno PEDAL - SOPORTE DE LLAVE (segno_footswitch_switch_bracket)  {steel}  CANT. 10. "
                    f"Perfil sombrero, cuatro plegados a 90°: patas abajo y pies hacia afuera. Ventana {MX_CUT:.2f} x {MX_CUT:.2f} "
                    f"±0.05 con radio de esquina máximo 0.3 (la llave MX se engancha en la chapa de {T:.1f}: NO pintar, "
                    f"cincado o sin terminación). 4 Ø{RIVET_D:.1f} para remaches, 2 Ø3.4 para tornillos M3. {dev}"),
        "pad": (f"Segno PEDAL - GOMA INFERIOR (segno_footswitch_bottom_pad)  neopreno macizo o TPU de "
                f"{V.PEDAL_PAD_T:.1f} mm  CANT. 10. Adhesivo de un lado. Cubre los remaches avellanados."),
    }


def write_outputs(d: Design):
    os.makedirs(OUT, exist_ok=True)
    notes = _notes(d)
    flats = {"treadle": treadle_flat(d), "base": base_flat(d), "bracket": bracket_flat(d),
             "pad": pad_flat()}
    mat = {"treadle": f"{T:.1f} mm acero DC01", "base": f"{T:.1f} mm acero DC01",
           "bracket": f"{T:.1f} mm acero DC01", "pad": f"{V.PEDAL_PAD_T:.1f} mm neopreno/TPU"}
    titles = {"treadle": "Pedal - tapa", "base": "Pedal - base",
              "bracket": "Pedal - soporte de llave", "pad": "Pedal - goma inferior"}
    for key, f in flats.items():
        f.note = notes[key]
        if key != "pad":
            check_flat(f)
            V.BEND_TABLES[f.stem] = [
                (i + 1, name, *(("y", a[1]) if abs(a[1] - b[1]) < 1e-6 else ("x (oblicua)", a[0])),
                 math.dist(a, b), 90.0,
                 V.UP_TOWARD if key == "base" else V.DN_AWAY, RI, DEV90)
                for i, (a, b, name) in enumerate(f.bends)]
        dxf = os.path.join(OUT, f.stem + ".dxf")
        write_dxf(f, dxf)
        V.dxf_to_pdf(dxf, os.path.join(OUT, f.stem + ".pdf"), titles[key], mat[key], 10)
    return flats


# =============================================================================
# 3D (cadquery): sharp folds, world frame, at rest
# =============================================================================

def _side_flanges(cq, hw, s_lo, s_hi, depth_pts, up_sign, holes):
    """Both side flanges of a pan in its own frame (x across, y along, z = sheet
    normal, flange growing toward z*up_sign). depth_pts: [(s, depth)]."""
    out = []
    for sign in (1, -1):
        (eu, es), (nu, ns) = _edge_frame(hw, s_lo)
        ex, ey = -ns, nu                    # along-edge unit vector (toward +s)
        if ey < 0:
            ex, ey = -ex, -ey
        org = (sign * eu, es, 0.0)
        xdir = (sign * ex, ey, 0.0)
        nrm = (sign * nu, ns, 0.0)
        # cq.Plane's local y is normal x xDir; flip the depth sign to point it up_sign
        pl = cq.Plane(origin=org, xDir=xdir, normal=nrm)
        ysign = 1.0 if pl.yDir.z * up_sign > 0 else -1.0
        L = lambda s: (s - s_lo) / ey
        pts = [(L(s_lo), 0.0)] + [(L(s), ysign * dd) for s, dd in depth_pts] + [(L(s_hi), 0.0)]
        fl = cq.Workplane(pl).polyline(pts).close().extrude(-T)
        for s, dd, dia in holes:
            c = (cq.Workplane(pl).center(L(s), ysign * dd).circle(dia / 2.0).extrude(-T * 3)
                 .translate((sign * nu * T, ns * T, 0)))
            fl = fl.cut(c)
        out.append(fl)
    return out


def treadle_solid(d: Design):
    import cadquery as cq
    w0, L = d.w0, d.L
    top = (cq.Workplane("XY").polyline([(-hw_t(w0), w0), (hw_t(w0), w0), (hw_t(L), L), (-hw_t(L), L)])
           .close().extrude(-T))
    toe = (cq.Workplane("XY").polyline([(-hw_t(L - T), L - T), (hw_t(L - T), L - T),
                                        (hw_t(L), L), (-hw_t(L), L)])
           .close().extrude(-d.h_toe))
    w_b, n_b = d.bearing
    ws = lean_start(w0, d.side_depth, math.tan(ALPHA))   # back end vertical in the console
    sides = _side_flanges(cq, hw_t, w0, d.side_end,
                          [(ws, d.side_depth(ws)), (d.side_end, d.side_depth(d.side_end))],
                          -1, [(w_b, -n_b, D_BEARING)])
    s = top.union(toe)
    for f in sides:
        s = s.union(f)
    sol = s.val().rotate((0, 0, 0), (1, 0, 0), -math.degrees(ALPHA)).translate((0, 0, H_BACK))
    return sol


def base_solid(d: Design):
    import cadquery as cq
    floor = (cq.Workplane("XY").polyline([(-hw_b(0), 0), (hw_b(0), 0), (hw_b(D), D), (-hw_b(D), D)])
             .close().extrude(T))
    bf = base_flat(d)
    for x, y, dia, what in bf.holes:
        if what.startswith(("sled", "rivet")):
            floor = floor.cut(cq.Workplane("XY").center(x, y).circle(dia / 2.0).extrude(T * 3)
                              .translate((0, 0, -T)))
    back = (cq.Workplane("XZ").polyline([(-hw_b(0), 0), (hw_b(0), 0), (hw_b(0), d.z_back),
                                         (-hw_b(0), d.z_back)]).close().extrude(-T))
    back = back.cut(cq.Workplane("XZ").center(GROMMET_X, GROMMET_Z).circle(D_GROMMET / 2)
                    .extrude(-3 * T).translate((0, T, 0)))
    pts = [(d.wall_y0, d.wall_h(d.wall_y0)), (YA, d.wall_h(YA)), (d.wall_y1, d.wall_h(d.wall_y1))]
    sides = _side_flanges(cq, hw_b, d.wall_y0, d.wall_y1, pts, 1, [(YA, ZA, D_M4)])
    s = floor.union(back)
    for f in sides:
        s = s.union(f)
    return s.val()


def bracket_solid(d: Design):
    import cadquery as cq
    zt, zb = d.z_plate, FLOOR_TOP
    y_lo, y_hi = Y_SW - BRK_TOP_D / 2, Y_SW + BRK_TOP_D / 2
    box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY").box(
        x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    s = box(-BRK_HW, BRK_HW, y_lo, y_hi, zt - T, zt)
    s = s.union(box(-BRK_HW, BRK_HW, y_lo, y_lo + T, zb, zt))
    s = s.union(box(-BRK_HW, BRK_HW, y_hi - T, y_hi, zb, zt))
    s = s.union(box(-BRK_HW, BRK_HW, y_lo - BRK_FOOT + T, y_lo + T, zb, zb + T))
    s = s.union(box(-BRK_HW, BRK_HW, y_hi - T, y_hi + BRK_FOOT - T, zb, zb + T))
    s = s.cut(box(-MX_CUT / 2, MX_CUT / 2, Y_SW - MX_CUT / 2, Y_SW + MX_CUT / 2, zt - 2 * T, zt + T))
    for x in (SPRING_X, -SPRING_X):
        s = s.cut(cq.Workplane("XY").center(x, Y_SW).circle(1.7).extrude(3 * T).translate((0, 0, zt - 2 * T)))
    for y in bracket_rivet_y():
        for x in (RIVET_X, -RIVET_X):
            s = s.cut(cq.Workplane("XY").center(x, y).circle(RIVET_D / 2).extrude(3 * T).translate((0, 0, zb - T)))
    return s.val()


def hardware_solids(d: Design):
    """Static hardware at rest: {name: solid}. The pivot stack, nuts, screw heads,
    the switch housing above and below the plate, spring nuts and screws, bumpers."""
    import cadquery as cq
    h = {}
    cyl_x = lambda x0, length, r: (cq.Workplane("YZ").center(YA, ZA).circle(r).extrude(length)
                                   .translate((x0, 0, 0)))
    for sign in (1, -1):
        # The wall tapers 0.85 deg in plan; a part seated square on it touches the
        # wall face at the outermost (or innermost) point of its own diameter.
        r_nut = NUT_AF / 2 / math.cos(math.radians(30))
        xo = hw_b(YA - SLEEVE_OD / 2)                   # wall outer face, sleeve seat
        xi = hw_b(YA + r_nut) - T                       # wall inner face, nut seat
        parts = [("sleeve", xo, SLEEVE_L, SLEEVE_OD / 2),
                 ("washer", xo + SLEEVE_L, WASHER_T, WASHER_OD / 2),
                 ("head", xo + SLEEVE_L + WASHER_T, HEAD_H, HEAD_D / 2),
                 ("nut", xi - NUT_H, NUT_H, r_nut)]
        for name, x0, ln, r in parts:
            s = cyl_x(x0, ln, r)
            if sign < 0:
                s = s.mirror("YZ")
            h[f"pivot {name} {'R' if sign > 0 else 'L'}"] = s.val()
    for x, y, dia, what in base_flat(d).holes:
        if what.startswith("sled"):
            h[f"sled head {x:+.0f},{y:.0f}"] = (cq.Workplane("XY").center(x, y)
                                               .circle(M3_HEAD_D / 2).extrude(M3_HEAD_H)
                                               .translate((0, 0, FLOOR_TOP))).val()
    zp = d.z_plate
    h["switch above"] = (cq.Workplane("XY").center(0, Y_SW).rect(MX_BODY, MX_BODY)
                         .extrude(MX_ABOVE - MX_STEM_PROUD).translate((0, 0, zp))).val()
    h["switch below"] = (cq.Workplane("XY").center(0, Y_SW).rect(MX_CUT, MX_CUT)
                         .extrude(MX_BELOW - T).translate((0, 0, zp - MX_BELOW))).val()
    for x in (SPRING_X, -SPRING_X):
        h[f"spring nut {x:+.0f}"] = (cq.Workplane("XY").center(x, Y_SW).polygon(6, M3_NUT_E)
                                     .circle(1.5).extrude(M3_NUT_H).translate((0, 0, zp))).val()
        h[f"spring screw {x:+.0f}"] = (cq.Workplane("XY").center(x, Y_SW).circle(1.5)
                                       .extrude(SPRING_SCREW_L).translate((0, 0, zp - T))).val()
    for x in (BUMPER_X, -BUMPER_X):
        h[f"toe bumper {x:+.0f}"] = (cq.Workplane("XY").center(x, d.toe_y).circle(BUMPER_D / 2)
                                     .extrude(BUMPER_T).translate((0, 0, FLOOR_TOP))).val()
    return h


def treadle_bumpers(d: Design):
    """The two rest bumpers glued under the treadle above the back wall (move with it)."""
    import cadquery as cq
    zu = underside_z(T / 2.0)
    return [(cq.Workplane("XY").center(x, T / 2.0 + BUMPER_D / 2 - T / 2).circle(BUMPER_D / 2)
             .extrude(-BUMPER_T).translate((0, 0, zu))).val() for x in (BUMPER_X, -BUMPER_X)]


def _turn(shape, theta):
    return shape.rotate((0, YA, ZA), (1, YA, ZA), -math.degrees(theta))


def check_sweep(d: Design, steps=(0.0, 0.5, 1.0), tol=0.05):
    """No interference between the moving treadle (with its rest bumpers) and
    everything fixed, at rest, mid-travel and the stop. Returns min volumes."""
    tr = treadle_solid(d)
    moving = [tr] + treadle_bumpers(d)
    static = {"base": base_solid(d), "bracket": bracket_solid(d)}
    static.update(hardware_solids(d))
    worst = {}
    for k in steps:
        th = d.theta_stop * k
        for m in moving:
            mm = _turn(m, th)
            for name, s in static.items():
                v = mm.intersect(s).Volume()
                worst[name] = max(worst.get(name, 0.0), v)
                assert v < tol, f"treadle meets {name} at {k:.0%} travel ({v:.3f} mm3)"
    # Fixed parts only touch each other: seated faces meet with no volume.
    names = list(static)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = static[a].intersect(static[b]).Volume()
            assert v < tol, f"{a} meets {b} ({v:.3f} mm3)"
    return worst


def check_envelope(d: Design, tol=0.02):
    """Every vertex of every part inside the WTB-006 case; the pivot heads inside
    the case's own screw heads."""
    parts = {"treadle": treadle_solid(d), "base": base_solid(d), "bracket": bracket_solid(d)}
    for name, s in parts.items():
        for v in s.Vertices():
            x, y, z = v.X, v.Y, v.Z
            assert -tol <= y <= D + tol, f"{name} vertex y {y:.3f} outside the case"
            assert -tol <= z <= z_env(y) + tol, f"{name} vertex z {z:.3f} above the case top at y {y:.2f}"
            assert abs(x) <= hw_env(y) + tol, f"{name} vertex x {x:.3f} outside the case at y {y:.2f}"
    for name, s in hardware_solids(d).items():
        bb = s.BoundingBox()
        lim = hw_env(YA) + HEAD_MAX if name.startswith("pivot") else hw_env(bb.ymin)
        assert max(abs(bb.xmin), abs(bb.xmax)) <= lim + tol, f"{name} outside the envelope"


def write_step(d: Design):
    import cadquery as cq
    tr, base, brk = treadle_solid(d), base_solid(d), bracket_solid(d)
    for key, s in (("treadle", tr), ("base", base), ("bracket", brk)):
        cq.exporters.export(cq.Workplane().add(s), os.path.join(OUT, STEMS[key] + ".step"))
    pad = pad_flat()
    p = (cq.Workplane("XY").polyline(pad.outline).close().extrude(-V.PEDAL_PAD_T))
    for x, y, dia, _w in pad.holes:
        p = p.cut(cq.Workplane("XY").center(x, y).circle(dia / 2).extrude(-3 * V.PEDAL_PAD_T)
                  .translate((0, 0, 1)))
    cq.exporters.export(p, os.path.join(OUT, STEMS["pad"] + ".step"))
    asm = cq.Assembly(name="segno_footswitch")
    asm.add(cq.Workplane().add(tr), name="treadle", color=cq.Color(0.12, 0.12, 0.13))
    asm.add(cq.Workplane().add(base), name="base", color=cq.Color(0.2, 0.2, 0.22))
    asm.add(cq.Workplane().add(brk), name="switch_bracket", color=cq.Color(0.75, 0.75, 0.7))
    asm.add(p, name="bottom_pad", color=cq.Color(0.05, 0.05, 0.05))
    for name, s in hardware_solids(d).items():
        asm.add(cq.Workplane().add(s), name=name.replace(" ", "_").replace(",", "_"),
                color=cq.Color(0.6, 0.6, 0.62))
    for i, s in enumerate(treadle_bumpers(d)):
        asm.add(cq.Workplane().add(s), name=f"rest_bumper_{i}", color=cq.Color(0.1, 0.1, 0.1))
    asm.save(os.path.join(OUT, "segno_footswitch_assembly.step"))


def summary(d: Design):
    sp = check_design(d)
    return (f"stop turn {math.degrees(d.theta_stop):.2f} deg, toe travel {toe_travel(d):.2f} mm, "
            f"stem travel {S_STOP:.2f} (actuates {MX_PRE:.1f}+/-{MX_PRE_TOL:.1f}, bottoms {MX_TRAVEL:.1f}); "
            f"toe flange {d.h_toe:.2f}, back wall {d.z_back:.2f}, side walls {d.wall_z1:.2f} -> "
            f"{d.wall_z2:.2f}, switch plate top z {d.z_plate:.2f}; "
            f"spring {sp['rest']:.2f} rest / {sp['pressed']:.2f} pressed")


def main():
    d = design()
    print("footswitch:", summary(d))
    write_outputs(d)
    check_envelope(d)
    worst = check_sweep(d)
    write_step(d)
    print("sweep worst overlaps (mm3):", {k: round(v, 4) for k, v in worst.items() if v > 0})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
