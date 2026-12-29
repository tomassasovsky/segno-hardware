"""Faceplate variant with the screens and the LED ring screwed to it (SEG-319). mm.

An alternative to the current release, not part of its order package. The lid keeps
the released outline, folds and cutouts (formed/segno_faceplate.step) and gains 17
countersunk M3 holes. Black flat-head screws (ISO 14581) go in from the top and
stay visible; nothing is welded (owner, 2026-12-29). Both screen openings are
bevelled from the top, so the edge beside the glass is thin.

Every top screw runs right through: a threaded standoff on it locks it to the lid,
and a nut behind holds the part. The screens slide FLOAT each way on hidden
oversized holes, so they are centred from behind without moving a visible screw.

  7in screen    bolted by its own tabs to two flat rails; four top screws carry the
                rails, which slide on them;
  15.6in screen four top screws carry a folded deck plate, and the monitor slides on
                it, held by its two VESA screws; three carry a flat bar behind its
                rear edge; two at the bottom corners carry a folded bar under its
                front edge, so a press there does not lever on the deck;
  LED ring      four screws through a post of the lens and a clamp ring under the
                carrier board, nuts behind.

The 7in tower, the two 15.6in towers, their pads, their shims and the 14 floor
anchors they used are not needed.

Frame: the lid's own. x = u + LID_OX, y = v + LID_Y0 (the formed lid's), z = 0 is
the lid's top face, +z outward. "Depth" is measured from the lid's underside.

    python faceplate_screw_mounts.py      # checks, then out_screw_mounts/
"""

import sys
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq
import ezdxf

import segno_enclosure as s

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "strip_ring"))
import console_ring as r  # noqa: E402

OUT = HERE / "out_screw_mounts"
T = s.T
UNDER = -T
LID_Y0 = 13.0767                  # formed lid: y of schedule v = 0 (checked on the ring window)

# --- the screws: M3 ISO 14581 (Torx flat head, 90 degrees), black. An M4 head is
# 2.7 mm deep and does not fit a 2 mm sheet; the M3 leaves CSK_LAND of straight wall.
M3_CLR = 3.4
CSK_D = 6.6                       # bare; coating both flanks brings it to the head's 6.3
CSK_LAND = T - (CSK_D - M3_CLR) / 2.0
HEAD_D = 5.5
SPACER_D = 6.0                    # round spacers; hex standoffs are 5.5 across flats, 6.35 across corners
EDGE = 5.0                        # least metal from a spacer's side to a cut edge or fold
NUT_H = 4.0                       # M3 nyloc, DIN 985
WASHER_T = 0.5

# --- bevel round both screen openings, cut from the top; the opening keeps its size
BEVEL_LAND = 0.5                  # straight edge left at the glass side
BEVEL_W = T - BEVEL_LAND          # 45 degrees: as wide as it is deep

# --- centring the screens
FLOAT = 1.5                       # each screen moves this far each way, and turns a little
BIG_WASHER = (12.0, 1.0)          # OD, thickness; covers an oversized hole at full travel
RAIL_HOLE_D = 3.4 + 2 * FLOAT     # 6.4 round an M3
VESA_HOLE_D = 4.0 + 2 * FLOAT     # 7.0 round an M4

# --- 7in screen
S7_VC = s.SCREEN_TOP_V - s.SMALL_H / 2.0
S7_STANDOFF_L = 6.0               # then two big washers, the rail, one more and the nut
S7_RAIL_Z = S7_STANDOFF_L + 2 * BIG_WASHER[1]     # rail's front face, below the lid
S7_SCREW_DU = 92.0                # top screws, symmetric about the opening
S7_RAIL_V = (-6.0, 10.0)          # the rail's edges from its screw row
S7_SETBACK = S7_RAIL_Z - WASHER_T - s.S7C_TAB_T - s.S7C_GLASS_TO_TABF   # 0.2, as released

# --- 15.6in screen
DECK_STANDOFF_L = 15.0                # deck's top face; the VESA block's back is 14.7 behind the glass
S16_SETBACK = DECK_STANDOFF_L - s.S16_BLOCK_D
DECK_V0 = 216.13                  # front flange's outer face: the released deck's place, over the Pi
DECK_D = s.S16_BEAM_D
DECK_FL = 21.0                    # front flange, folded down (released deck: 17, on a shorter span)
DECK_SCREW_U = 440.0               # left screw column; the right one mirrors it about the screen
DECK_SCREW_V = (282.0, 316.0)
DECK_EAR = 8.0                    # plate past each screw centre
PORT_V1 = 168.1 + s.S16_BODY_H / 2.0   # the monitor's ports are on the left edge, below this v
DECK_NOTCH_U = 452.0              # left edge of the plate in front of PORT_V1
BAR_STANDOFF_L = 8.0                  # flat back is 6.9 behind the glass; adhesive foam fills the rest
BAR_SCREW_V = S7_VC + s.S7C_HOLES[0][1]   # one row with the 7in screen's rear screws
BAR_SCREW_DU = s.SCREEN_16_U - DECK_SCREW_U   # its end screws continue the deck's two columns
BAR_V = (364.0, 392.0)
BAR_HALF_U = BAR_SCREW_DU + 8.0

# Under the monitor's front edge. A washer between standoff and bar makes room for the felt.
FRONT_FELT = 0.5
FRONT_V = (170.5, 212.0)          # clear of the beam's web and of the deck's flange
FRONT_SCREW_V = FRONT_V[0] + 8.0
FRONT_FL = 24.0                   # rear flange, folded down
FRONT_EAR_V1 = 195.0              # left of the monitor the bar ends here: the ports are behind it

# --- LED ring
RING_SCREW_R = 47.0
RING_ANGLES = (45.0, 135.0, 225.0, 315.0)   # clear of the strip's lead slot at 0
POST_R = 5.5
CLAMP_T = 3.0
CLAMP_R_IN = 38.0                 # the board's parts end at r 37.4
CLAMP_AIR = 0.2                   # clamp's step to the board: it may move this far and no more
RING_SCREW_L = 30.0
S7_SCREW_L = 20.0
DECK_SCREW_L = 25.0
BAR_SCREW_L = 20.0


def uv(u, v, z=0.0):
    return cq.Vector(u + s.LID_OX, v + LID_Y0, z)


def cyl(d, x, y, z0, z1):
    return cq.Solid.makeCylinder(d / 2.0, z1 - z0, cq.Vector(x, y, z0))


def box(u0, u1, v0, v1, z0, z1):
    return cq.Solid.makeBox(u1 - u0, v1 - v0, z1 - z0, uv(u0, v0, z0))


def mirror_u(u):
    return 2.0 * s.SCREEN_16_U - u


def screws():
    """(ref, length of the spacer, standoff or post under the lid, u, v)."""
    out = [(f"S7-{i + 1}", S7_STANDOFF_L, s.COL_U + x, v) for i, (x, v) in enumerate(
        (x, S7_VC + y) for y in (s.S7C_HOLES[0][1], s.S7C_HOLES[2][1]) for x in (-S7_SCREW_DU, S7_SCREW_DU))]
    cols = (DECK_SCREW_U, mirror_u(DECK_SCREW_U))
    out += [(f"DK-{i + 1}", DECK_STANDOFF_L, u, v)
            for i, (u, v) in enumerate((u, v) for u in cols for v in DECK_SCREW_V)]
    out += [(f"FR-{i + 1}", DECK_STANDOFF_L, u, FRONT_SCREW_V) for i, u in enumerate(cols)]
    out += [(f"BR-{i + 1}", BAR_STANDOFF_L, s.SCREEN_16_U + d, BAR_SCREW_V)
            for i, d in enumerate((-BAR_SCREW_DU, 0.0, BAR_SCREW_DU))]
    out += [(f"RG-{i + 1}", UNDER - r.RING_BOTTOM, s.COL_U + RING_SCREW_R * cos(radians(a)),
             s.ENC_V + RING_SCREW_R * sin(radians(a))) for i, a in enumerate(RING_ANGLES)]
    return out


def spacers():
    """The threaded standoffs. The ring needs none: the lens's posts do that."""
    return cq.Compound.makeCompound(
        [cyl(SPACER_D, uv(u, v).x, uv(u, v).y, UNDER - n, UNDER).cut(
            cyl(2.5, uv(u, v).x, uv(u, v).y, UNDER - n, UNDER))
         for ref, n, u, v in screws() if not ref.startswith("RG")])


def released_lid():
    return cq.importers.importStep(str(HERE / "formed" / "segno_faceplate.step")).val()


def openings():
    """Both screen openings as (centre u, centre v, width, height)."""
    return ((s.COL_U, S7_VC, s.SMALL_W, s.SMALL_H),
            (s.SCREEN_16_U, s.SCREEN_TOP_V - s.BIG_H / 2.0, s.BIG_W, s.BIG_H))


def bevelled_lid():
    plate = released_lid()
    for u, v, w, h in openings():
        cone = (cq.Workplane("XY").sketch().rect(w, h).vertices().fillet(s.R_FILLET).finalize()
                .extrude(BEVEL_W, taper=-45).val())
        plate = plate.cut(cone.translate(uv(u, v, -BEVEL_W)))
    return plate


def lid():
    plate = bevelled_lid()
    for _ref, _n, u, v in screws():
        p = uv(u, v)
        depth = (CSK_D - M3_CLR) / 2.0
        cone = cq.Solid.makeCone(CSK_D / 2.0, M3_CLR / 2.0, depth, p, cq.Vector(0, 0, -1))
        plate = plate.cut(cyl(M3_CLR, p.x, p.y, UNDER - 1, 1), cone)
    return plate


# --- 15.6in parts ------------------------------------------------------------
def deck_outline():
    """The deck's web in (u, v): full width behind the ports, notched beside them."""
    u0, u1 = DECK_SCREW_U - DECK_EAR, mirror_u(DECK_SCREW_U) + DECK_EAR
    v0, v1 = DECK_V0, DECK_V0 + DECK_D
    return [(DECK_NOTCH_U, v0), (u1, v0), (u1, v1), (u0, v1), (u0, PORT_V1 + 1.0),
            (DECK_NOTCH_U, PORT_V1 + 1.0)]


def deck():
    top = UNDER - DECK_STANDOFF_L
    pts = [uv(u, v).toTuple()[:2] for u, v in deck_outline()]
    web = cq.Workplane("XY").workplane(offset=top - T).polyline(pts).close().extrude(T).val()
    u1 = mirror_u(DECK_SCREW_U) + DECK_EAR
    flange = box(DECK_NOTCH_U, u1, DECK_V0, DECK_V0 + T, top - DECK_FL, top)
    body = cq.Workplane(web.fuse(flange).clean())
    # the brake's radii on the one fold
    ye, ze = LID_Y0 + DECK_V0, top
    body = body.edges(cq.selectors.BoxSelector((0, ye - .1, ze - .1), (900, ye + .1, ze + .1))).fillet(s.RI + T)
    ye, ze = ye + T, top - T
    body = body.edges(cq.selectors.BoxSelector((0, ye - .1, ze - .1), (900, ye + .1, ze + .1))).fillet(s.RI)
    body = body.val()
    d = s.s16_deck()
    off = d.v2L(0.0)
    wu0, wu1, wL0, wL1 = d.win
    win = cq.Workplane("XY").box(wu1 - wu0, wL1 - wL0, 10).edges("|Z").fillet(s.R_FILLET).val()
    body = body.cut(win.translate(uv((wu0 + wu1) / 2, (wL0 + wL1) / 2 - off, top)))
    for u, L in d.vesa:
        p = uv(u, L - off)
        body = body.cut(cyl(VESA_HOLE_D, p.x, p.y, top - 5, top + 5))
    for b in screws():
        if b[0].startswith("DK"):
            p = uv(b[2], b[3])
            body = body.cut(cyl(M3_CLR, p.x, p.y, top - 5, top + 5))
    return body


def front_bar_outline():
    u0, u1 = DECK_SCREW_U - DECK_EAR, mirror_u(DECK_SCREW_U) + DECK_EAR
    v0, v1 = FRONT_V
    return [(u0, v0), (u1, v0), (u1, v1), (DECK_NOTCH_U, v1), (DECK_NOTCH_U, FRONT_EAR_V1), (u0, FRONT_EAR_V1)]


def front_bar():
    top = UNDER - DECK_STANDOFF_L - FRONT_FELT
    pts = [uv(u, v).toTuple()[:2] for u, v in front_bar_outline()]
    web = cq.Workplane("XY").workplane(offset=top - T).polyline(pts).close().extrude(T).val()
    v1 = FRONT_V[1]
    flange = box(DECK_NOTCH_U, mirror_u(DECK_SCREW_U) + DECK_EAR, v1 - T, v1, top - FRONT_FL, top)
    body = cq.Workplane(web.fuse(flange).clean())
    for y, z, rad in ((LID_Y0 + v1, top, s.RI + T), (LID_Y0 + v1 - T, top - T, s.RI)):
        body = body.edges(cq.selectors.BoxSelector((0, y - .1, z - .1), (900, y + .1, z + .1))).fillet(rad)
    body = body.val()
    for b in screws():
        if b[0].startswith("FR"):
            p = uv(b[2], b[3])
            body = body.cut(cyl(M3_CLR, p.x, p.y, top - 5, top + 5))
    return body


def rear_bar():
    top = UNDER - BAR_STANDOFF_L
    bar = box(s.SCREEN_16_U - BAR_HALF_U, s.SCREEN_16_U + BAR_HALF_U, *BAR_V, top - T, top)
    for b in screws():
        if b[0].startswith("BR"):
            p = uv(b[2], b[3])
            bar = bar.cut(cyl(M3_CLR, p.x, p.y, top - 5, top + 5))
    return bar


def screen7_rails():
    """Two of one flat part, both with the wide side to the rear: clear of the LED ring."""
    out = []
    for y in (s.S7C_HOLES[0][1], s.S7C_HOLES[2][1]):
        v = S7_VC + y
        lo, hi = v + S7_RAIL_V[0], v + S7_RAIL_V[1]
        z = UNDER - S7_RAIL_Z
        half = S7_SCREW_DU + 9.0
        bar = box(s.COL_U - half, s.COL_U + half, lo, hi, z - T, z)
        for x, d in ((-S7_SCREW_DU, RAIL_HOLE_D), (S7_SCREW_DU, RAIL_HOLE_D),
                     (s.S7C_HOLES[0][0], M3_CLR), (s.S7C_HOLES[1][0], M3_CLR)):
            c = uv(s.COL_U + x, v)
            bar = bar.cut(cyl(d, c.x, c.y, z - 5, z + 5))
        out.append(bar)
    return cq.Compound.makeCompound(out)


def monitor():
    """The measured 15.6in monitor (segno_enclosure's numbers), in this frame."""
    z = UNDER - S16_SETBACK
    v0, uc = s.s16_deck().body_v0, s.SCREEN_16_U
    body = box(uc - s.S16_BODY_W / 2, uc + s.S16_BODY_W / 2, v0, v0 + s.S16_BODY_H, z - s.S16_BODY_D, z)
    i = s.S16_BLOCK_INSET
    return body.fuse(box(uc - s.S16_BODY_W / 2 + i, uc + s.S16_BODY_W / 2 - i, v0 + i,
                         v0 + i + s.S16_BLOCK_H, z - s.S16_BLOCK_D, z - s.S16_BODY_D))


def screen7():
    """The measured 7in module. Its STEP is x right, y into the case, z up the slope;
    the lit area's centre is the origin of segno_enclosure's tab table."""
    m = cq.importers.importStep(str(HERE / "ref" / "screen7_module_measured.step")).val()
    m = m.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)       # (x, y, z) -> (x, -z, y)
    m = m.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)      # -> (x, z, -y)
    front = m.BoundingBox().zmax
    return m.translate(uv(s.COL_U + 1.75, S7_VC - 0.25, UNDER - S7_SETBACK - front))


# --- LED ring ----------------------------------------------------------------
def _stations():
    return [(RING_SCREW_R * cos(radians(a)), RING_SCREW_R * sin(radians(a)), a) for a in RING_ANGLES]


def ring_lens():
    """console_ring.lens() with four screw posts from the lid to below the board."""
    body = r.lens()
    keep_out = cyl(2 * (r.CUP_R - 0.2), 0, 0, r.RING_BOTTOM - 1, UNDER + 1)
    for x, y, a in _stations():
        post = cyl(2 * POST_R, x, y, r.RING_BOTTOM, UNDER)
        web = (cq.Workplane("XY").workplane(offset=r.RING_BOTTOM)
               .box(RING_SCREW_R - r.CUP_R + 0.2, 2 * POST_R, UNDER - r.RING_BOTTOM,
                    centered=(False, True, False)).val()
               .translate(cq.Vector(r.CUP_R - 0.2, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
        add = post.fuse(web).cut(keep_out)
        # keep the board's press-fit bore and its ribs as they are
        add = add.cut(cyl(2 * (r.RING_R_IN + 0.5), 0, 0, r.RING_BOTTOM - 1, r.STRIP_BOTTOM))
        body = body.fuse(add)
    for x, y, _a in _stations():
        body = body.cut(cyl(M3_CLR, x, y, r.RING_BOTTOM - 1, UNDER + 1))
    return body.clean()


def clamp_ring():
    """Holds the carrier board's rim from below, on the same four screws."""
    z1 = r.RING_BOTTOM
    z0 = z1 - CLAMP_T
    body = r.annulus(r.RING_R_OUT, CLAMP_R_IN, z0, z1)
    body = body.fuse(r.annulus(r.PCB_R - 0.3, CLAMP_R_IN, z1, r.PCB_BOTTOM - CLAMP_AIR))
    for x, y, a in _stations():
        web = (cq.Workplane("XY").workplane(offset=z0)
               .box(RING_SCREW_R - CLAMP_R_IN - 1, 2 * POST_R, CLAMP_T, centered=(False, True, False)).val()
               .translate(cq.Vector(CLAMP_R_IN + 1, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
        body = body.fuse(cyl(2 * POST_R, x, y, z0, z1), web)
    for x, y, _a in _stations():
        body = body.cut(cyl(M3_CLR, x, y, z0 - 1, z1 + 1))
    # open where the strip's leads leave the wall and DIN turns in under the board
    gap = cq.Workplane("XY").box(12, 10, 20).val().translate(cq.Vector(r.PCB_R + 1, 0, z0))
    return body.cut(gap).clean()


def board():
    return cyl(2 * r.PCB_R, 0, 0, r.PCB_BOTTOM, r.CARRIER_TOP)


def at_ring(shape):
    return shape.translate(uv(s.COL_U, s.ENC_V))


def parts():
    ring = {"ring_lens": ring_lens(), "ring_clamp": clamp_ring()}
    ring.update({"ring_" + k: v for k, v in r.parts().items() if k != "lens"})
    p = {k: at_ring(v) for k, v in ring.items()}
    p.update(screen7_rails=screen7_rails(), deck=deck(), front_bar=front_bar(), rear_bar=rear_bar(), ref_board=at_ring(board()),
             ref_monitor=monitor(), ref_screen7=screen7(),
             spacers=spacers())
    return p


def front_bar_strength():
    """The bar's own check: 60 N at mid-span, and its left ear with 60 N at the
    monitor's nearest corner. The deck and the monitor's stiffness are left out."""
    span, P = mirror_u(DECK_SCREW_U) - DECK_SCREW_U, s.S16_DECK_TEST_N
    D = FRONT_V[1] - FRONT_V[0]
    rects = [(D - T, D, T - FRONT_FL, 0.0), (0.0, D, 0.0, T)]
    _A, sb, wb, Iw, Is, Isw = s._section_props(rects)
    det, M = Iw * Is - Isw ** 2, P * span / 4.0
    pts = [(x, w) for x0, x1, w0, w1 in rects for x in (x0, x1) for w in (w0, w1)]
    sigma = max(abs(M * (Is * (w - wb) - Isw * (x - sb)) / det) for x, w in pts)
    corner = s.SCREEN_16_U - s.S16_BODY_W / 2.0 + s.S16_BLOCK_INSET
    reaction = P * (mirror_u(DECK_SCREW_U) - corner) / span
    arm = DECK_NOTCH_U - DECK_SCREW_U - 3.5            # from the washer's rim
    ear = 6.0 * reaction * arm / ((FRONT_EAR_V1 - FRONT_V[0]) * T ** 2)
    return P * span ** 3 / (48.0 * s.AL_1100_H14_E * det / Is), sigma, ear


# --- checks ------------------------------------------------------------------
def deck_strength():
    """segno_enclosure's deck check on this span: simply supported between the
    screw columns, 60 N plus the monitor at mid-span, section through the window."""
    d = s.s16_deck()
    span = mirror_u(DECK_SCREW_U) - DECK_SCREW_U
    P = s.S16_DECK_TEST_N + s.S16_MONITOR_KG * 9.81
    a, b = d.win[2] - d.Lf, d.win[3] - d.Lf
    rects = [(0.0, T, T - DECK_FL, 0.0), (0.0, a, 0.0, T), (b, DECK_D, 0.0, T)]
    _A, sb, wb, Iw, Is, Isw = s._section_props(rects)
    det, M = Iw * Is - Isw ** 2, P * span / 4.0
    pts = [(x, w) for x0, x1, w0, w1 in rects for x in (x0, x1) for w in (w0, w1)]
    sigma = max(abs(M * (Is * (w - wb) - Isw * (x - sb)) / det) for x, w in pts)
    return P * span ** 3 / (48.0 * s.AL_1100_H14_E * det / Is), sigma


def check(p=None):
    p = p or parts()
    plate, bare = lid(), bevelled_lid()
    info = {}
    # the frame: the ring window in the formed lid is where this file puts it
    hole = cyl(66.0, *uv(s.COL_U, s.ENC_V).toTuple()[:2], UNDER, 0)
    assert plate.intersect(hole).Volume() < 1e-3, "the lid frame is off: LID_Y0"
    # every screw goes through flat lid, EDGE from any cut edge or fold
    assert CSK_LAND >= 0.35 and CSK_D > HEAD_D + 0.6, "the countersink does not suit the sheet or the head"
    for b in screws():
        c = uv(b[2], b[3])
        pad = cyl(max(SPACER_D, CSK_D) + 2 * EDGE, c.x, c.y, UNDER, 0)
        assert abs(bare.intersect(pad).Volume() - pad.Volume()) < 0.01, (
            f"{b[0]}: under {EDGE} mm of flat lid round the screw")
    # nothing overlaps anything it should not
    solid = dict(p, lid=plate)
    names = list(solid)
    allowed = {frozenset(("ring_lens", "ref_board"))}    # the press fit's 0.10 crush ribs
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ba, bb = solid[a].BoundingBox(), solid[b].BoundingBox()
            if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                    or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
                continue
            v = solid[a].intersect(solid[b]).Volume()
            if frozenset((a, b)) not in allowed:
                assert v < 0.05, f"{a} overlaps {b} by {v:.2f} mm3"
    # the rails' fixed holes are over the module's tabs
    for x, y in s.S7C_HOLES:
        c = uv(s.COL_U + x, S7_VC + y)
        z = UNDER - S7_RAIL_Z + WASHER_T
        tab = p["ref_screen7"].intersect(cyl(6.0, c.x, c.y, z, z + s.S7C_TAB_T)).Volume()
        assert tab > 8.0, "a rail hole misses the 7in module's tab"
    info["rail_to_ring"] = min(p["screen7_rails"].distance(p["ring_lens"]),
                               p["screen7_rails"].distance(p["ring_clamp"]))
    assert info["rail_to_ring"] >= FLOAT + 1.0, "the 7in rail reaches the LED ring at full travel"
    # centring: at full travel each way nothing touches, and the washers still cover their holes
    for name, carried, fixed in (
            ("ref_screen7", ("ref_screen7", "screen7_rails"), ("lid", "spacers", "ring_lens", "ring_clamp")),
            ("ref_monitor", ("ref_monitor",), ("lid", "spacers", "deck", "front_bar", "rear_bar"))):
        for du in (-FLOAT, FLOAT):
            for dv in (-FLOAT, FLOAT):
                for a in carried:
                    moved = solid[a].translate(cq.Vector(du, dv, 0))
                    for b in fixed:
                        hit = moved.intersect(solid[b]).Volume()
                        assert hit < 0.05, f"{a} moved ({du}, {dv}) reaches {b} by {hit:.2f} mm3"
    for hole in (RAIL_HOLE_D, VESA_HOLE_D):
        assert BIG_WASHER[0] / 2.0 - FLOAT >= hole / 2.0 + 0.9, "a washer uncovers its hole"
    info["ring_to_screen7"] = min(p["ring_lens"].distance(p["ref_screen7"]),
                                  p["ring_clamp"].distance(p["ref_screen7"]))
    assert info["ring_to_screen7"] >= 2.0
    # floor-mounted neighbours, in (u, v): the lid prop, BANK's pedestal, the beam
    prop = (s.PROP_U - s.PROP_W / 2, s.PROP_U + s.PROP_W / 2, s.PROP_V - 17, s.PROP_V + 17)
    beam_v = (s._BEAM_VP + 2.093) / cos(radians(s.SLOPE_ANGLE))
    for name in ("deck", "front_bar", "rear_bar", "ring_lens", "ring_clamp"):
        bb = p[name].BoundingBox()
        assert bb.ymin - LID_Y0 > beam_v + 3.0, f"{name} reaches the support beam"
    prop_box = box(*prop, -90, UNDER)
    for name in ("deck", "front_bar", "spacers"):
        assert p[name].intersect(prop_box).Volume() < 1e-6, f"{name} reaches the lid prop"
        assert p[name].BoundingBox().xmax - s.LID_OX < s.FP_W - 20.0, "too near the side wall"
    # the monitor's travel toward the player ends at the beam's web, not at FLOAT
    info["monitor_to_beam"] = s.s16_deck().body_v0 - beam_v - s.BEAM_T / cos(radians(s.SLOPE_ANGLE))
    assert info["monitor_to_beam"] >= 1.0, "no room to centre the monitor in front of the beam"
    info["deck_to_prop"] = p["deck"].distance(prop_box)
    assert DECK_SCREW_U - DECK_EAR > 416.8 + 5.0, "the deck reaches BANK's pedestal"
    # board-side: clearance from the deck's underside to what stands on the floor
    c, sn = cos(radians(s.SLOPE_ANGLE)), sin(radians(s.SLOPE_ANGLE))
    depth = DECK_STANDOFF_L + DECK_FL
    tip_y = c * DECK_V0 - 2.093 + sn * depth
    tip_z = s.LID_UNDER_Z0 + sn * (DECK_V0 - 2.093 / c) - c * depth
    _n, _bu, bv, _h = s.board_mounts()[0]
    front = bv - s.BOARD_SIZE[1] / 2.0
    info["flange_to_console_board"] = front - (tip_y + T)
    info["flange_tip_z"] = tip_z
    assert info["flange_to_console_board"] >= 3.0, "the deck's flange reaches the console board"
    # the front bar passes over the cable windows in the beam's web, and over the floor
    z = lambda v, dep: s.LID_UNDER_Z0 + sn * (v - 2.093 / c) - c * dep
    web_under = z(FRONT_V[0], DECK_STANDOFF_L + FRONT_FELT + T)
    info["front_bar_over_cable_window"] = web_under - (s.T + (s.BEAM_H + s.BEAM_CABLE_H) / 2.0)
    assert info["front_bar_over_cable_window"] >= 1.5, "the front bar covers the beam's cable windows"
    info["front_flange_over_floor"] = z(FRONT_V[1], DECK_STANDOFF_L + FRONT_FELT + FRONT_FL) - s.T
    assert info["front_flange_over_floor"] >= 15.0, "no room for the cables under the front bar"
    info["front_bar_to_deck"] = p["front_bar"].distance(p["deck"])
    assert info["front_bar_to_deck"] >= 3.0
    # clearance over the Pi: only the plate's depth changed against the release
    was = s.S16_BLOCK_D + s.SCREEN_COATED_SETBACK
    info["pi_air"] = s.s16_pi_clearances()["solid"][0] - (DECK_STANDOFF_L - was) / c
    assert info["pi_air"] >= 25.0
    # every top screw reaches through its nut
    after = WASHER_T + NUT_H
    stacks = {"ring": (RING_SCREW_L, UNDER - r.RING_BOTTOM + CLAMP_T + after),
              "s7": (S7_SCREW_L, S7_RAIL_Z + T + BIG_WASHER[1] + NUT_H),
              "deck": (DECK_SCREW_L, DECK_STANDOFF_L + T + after),
              "front": (DECK_SCREW_L, DECK_STANDOFF_L + FRONT_FELT + T + after),
              "bar": (BAR_SCREW_L, BAR_STANDOFF_L + T + after)}
    for what, (length, stack) in stacks.items():
        info[f"{what}_past_nut"] = length - T - stack
        assert 1.0 <= info[f"{what}_past_nut"] <= 6.0, f"{what}: wrong screw length"
    info["foam_gap"] = BAR_STANDOFF_L - (S16_SETBACK + s.S16_BODY_D)
    info["bar_over_monitor"] = s.s16_deck().body_v0 + s.S16_BODY_H - BAR_V[0]
    assert info["bar_over_monitor"] >= 10.0
    info["deck_mm"], info["deck_mpa"] = deck_strength()
    assert info["deck_mm"] < 0.5 and info["deck_mpa"] < s.AL_1100_H14_YIELD / 3.0, info
    info["front_mm"], info["front_mpa"], info["front_ear_mpa"] = front_bar_strength()
    assert info["front_mm"] < 0.5 and max(info["front_mpa"], info["front_ear_mpa"]) < s.AL_1100_H14_YIELD / 3.0, info
    for n in ("deck", "front_bar", "rear_bar", "ring_lens", "ring_clamp"):
        assert p[n].isValid() and len(p[n].Solids()) == 1, f"{n}: not one valid solid"
    info["kg"] = {n: round(p[n].Volume() * (2.71e-6 if n in ("deck", "front_bar", "rear_bar") else 1.27e-6), 3)
                  for n in ("deck", "front_bar", "rear_bar", "ring_lens", "ring_clamp")}
    info["kg"]["lid"] = round(plate.Volume() * 2.71e-6, 2)
    return info


# --- outputs -----------------------------------------------------------------
def flat_dxfs():
    """The lid, and the deck's blank and the rear bar drawn on the face to the monitor."""
    # the released lid's flat pattern plus the new holes, drawn on its top face
    path = str(OUT / "segno_faceplate_screws.dxf")
    s.dxf_faceplate(path)
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    # not DRILL: the shop reads that layer as a through hole of the drawn diameter
    doc.layers.add("AVELLANADO", color=1)
    fy = s.LID_FRONT_FL + s.LID_FRONT_EXTRA
    for _ref, _n, u, v in screws():
        s._circle(msp, u + s.LID_OX, v + fy, M3_CLR)
        s._circle(msp, u + s.LID_OX, v + fy, CSK_D, "AVELLANADO")
    s._note(msp, 10, -14, f"SEG-319: {len(screws())} agujeros Ø{M3_CLR} pasantes, avellanados Ø{CSK_D} x 90° "
            "(capa AVELLANADO, NO pasante) por la CARA EXTERIOR (la dibujada) para M3 ISO 14581, antes de pintar. No pasar de Ø6.7.")
    doc.layers.add("BISEL", color=3)
    for u, v, w, h in openings():
        s._rrect(msp, u - w / 2 - BEVEL_W + s.LID_OX, v - h / 2 - BEVEL_W + fy, w + 2 * BEVEL_W, h + 2 * BEVEL_W,
                 r=s.R_FILLET + BEVEL_W, layer="BISEL")
    s._note(msp, 10, -20, f"SEG-319: ventanas de las 2 pantallas con BISEL de 45° por la CARA EXTERIOR, {BEVEL_W} mm de "
            f"ancho (capa BISEL = borde superior, NO pasante); queda un canto recto de {BEVEL_LAND} mm. Antes de pintar.")
    doc.saveas(path)
    d = s.s16_deck()
    off = d.v2L(0.0)
    grow = DECK_FL - 2.0 * s.DEV90                 # blank y = v - DECK_V0 + grow
    u0 = DECK_SCREW_U - DECK_EAR
    f = lambda u, v: (u - u0, v - DECK_V0 + grow)
    doc = s._doc()
    msp = doc.modelspace()
    pts = [f(u, v) for u, v in deck_outline()]
    pts[0], pts[1] = (pts[0][0], 0.0), (pts[1][0], 0.0)
    s._poly(msp, pts, "CUT")
    bend = DECK_FL - s.DEV90
    s._poly(msp, [(pts[0][0], bend), (pts[1][0], bend)], "BEND", closed=False)
    for u, L in d.vesa:
        s._circle(msp, *f(u, L - off), VESA_HOLE_D)
    for b in screws():
        if b[0].startswith("DK"):
            s._circle(msp, *f(b[2], b[3]), M3_CLR)
    x0, y0 = f(d.win[0], d.win[2] - off)
    s._rrect(msp, x0, y0, d.win[1] - d.win[0], d.win[3] - d.win[2], r=s.R_FILLET)
    s._save(doc, str(OUT / "segno_monitor_deck_lid.dxf"))
    # the front bar, drawn on its face to the monitor
    grow = FRONT_FL - 2.0 * s.DEV90
    f = lambda u, v: (u - u0, v - FRONT_V[0])
    doc = s._doc()
    msp = doc.modelspace()
    pts = [f(u, v) for u, v in front_bar_outline()]
    y1 = FRONT_V[1] - FRONT_V[0] + grow
    pts[2], pts[3] = (pts[2][0], y1), (pts[3][0], y1)
    s._poly(msp, pts, "CUT")
    bend = FRONT_V[1] - FRONT_V[0] - s.DEV90
    s._poly(msp, [(pts[3][0], bend), (pts[2][0], bend)], "BEND", closed=False)
    for b in screws():
        if b[0].startswith("FR"):
            s._circle(msp, *f(b[2], b[3]), M3_CLR)
    s._save(doc, str(OUT / "segno_monitor_front_bar.dxf"))
    doc = s._doc()
    msp = doc.modelspace()
    w, h = 2 * (S7_SCREW_DU + 9.0), S7_RAIL_V[1] - S7_RAIL_V[0]
    s._poly(msp, [(0, 0), (w, 0), (w, h), (0, h)], "CUT")
    for x, dia in ((-S7_SCREW_DU, RAIL_HOLE_D), (S7_SCREW_DU, RAIL_HOLE_D),
                   (s.S7C_HOLES[0][0], M3_CLR), (s.S7C_HOLES[1][0], M3_CLR)):
        s._circle(msp, w / 2.0 + x, -S7_RAIL_V[0], dia)
    s._save(doc, str(OUT / "segno_screen7_rail.dxf"))
    doc = s._doc()
    msp = doc.modelspace()
    w, h = 2 * BAR_HALF_U, BAR_V[1] - BAR_V[0]
    s._poly(msp, [(0, 0), (w, 0), (w, h), (0, h)], "CUT")
    for du in (-BAR_SCREW_DU, 0.0, BAR_SCREW_DU):
        s._circle(msp, BAR_HALF_U + du, BAR_SCREW_V - BAR_V[0], M3_CLR)
    s._save(doc, str(OUT / "segno_monitor_rear_bar.dxf"))


def export(p):
    OUT.mkdir(exist_ok=True)
    plate = lid()
    names = {"deck": "segno_monitor_deck_lid", "front_bar": "segno_monitor_front_bar", "rear_bar": "segno_monitor_rear_bar"}
    cq.exporters.export(cq.Workplane(plate), str(OUT / "segno_faceplate_screws.step"))
    asm = cq.Assembly(name="segno_faceplate_screw_mounts")
    asm.add(plate, name="faceplate", color=cq.Color(.12, .12, .13))
    for n, shape in p.items():
        asm.add(shape, name=n)
        cq.exporters.export(cq.Workplane(shape), str(OUT / f"{names.get(n, n)}.step"))
    asm.export(str(OUT / "faceplate_assembly.step"))
    lens = r.print_pose("lens", ring_lens())
    clamp = r.print_pose("clamp", clamp_ring())
    for n, shape in (("ring_lens", lens), ("ring_clamp", clamp)):
        cq.exporters.export(cq.Workplane(shape), str(OUT / f"{n}.stl"), tolerance=0.03, angularTolerance=0.1)
    flat_dxfs()
    with open(OUT / "screw_schedule.csv", "w") as fh:
        fh.write("ref,under_lid_mm,u_mm,v_mm\n")
        fh.writelines(f"{a},{n:.1f},{u:.2f},{v:.2f}\n" for a, n, u, v in screws())


if __name__ == "__main__":
    P = parts()
    for key, val in check(P).items():
        print(key, val)
    export(P)
