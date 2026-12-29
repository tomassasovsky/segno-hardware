"""Faceplate variant with the screens and the LED ring screwed to it (SEG-319). mm.

An alternative to the current release, not part of its order package. The lid's
outline, folds and cutouts are the released ones (formed/segno_faceplate.step).
What changes is on its underside: 16 internally threaded aluminium weld bosses
(ISO 13918 type IT), welded before coating. Nothing shows on the top face.

  7in screen    four M3 bosses, straight into the module's own tabs;
  15.6in screen a folded deck plate on five M4 bosses, screwed to the monitor's
                two VESA holes, and a flat bar on three M4 bosses behind the
                monitor's rear edge;
  LED ring      four M3 bosses. Each screw passes a clamp ring under the carrier
                board and a post of the lens, and pulls both to the lid.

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

import segno_enclosure as s

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "strip_ring"))
import console_ring as r  # noqa: E402

OUT = HERE / "out_screw_mounts"
T = s.T
UNDER = -T
LID_Y0 = 13.0767                  # formed lid: y of schedule v = 0 (checked on the ring window)

# --- weld bosses, ISO 13918 IT: thread -> outside diameter
BOSS_D = {"M3": 5.0, "M4": 6.0}
BOSS_EDGE = 6.0                   # least metal from a boss's side to a cut edge or fold

# --- 7in screen
S7_VC = s.SCREEN_TOP_V - s.SMALL_H / 2.0
S7_BOSS_L = 6.0                   # tab front is 5.6 behind the glass: glass sits 0.4 behind the lid
S7_SETBACK = S7_BOSS_L - s.S7C_GLASS_TO_TABF

# --- 15.6in screen
DECK_BOSS_L = 15.0                # deck's top face; the VESA block's back is 14.7 behind the glass
S16_SETBACK = DECK_BOSS_L - s.S16_BLOCK_D
DECK_V0 = 216.13                  # front flange's outer face: the released deck's place, over the Pi
DECK_D = s.S16_BEAM_D
DECK_FL = 21.0                    # front flange, folded down (released deck: 17, on a shorter span)
DECK_BOSS_U = 440.0               # left boss column; the right one mirrors it about the screen
DECK_BOSS_V = (282.0, 316.0)
DECK_BOSS_V_RIGHT = (236.0,)      # right side only: the left has the monitor's ports there
DECK_EAR = 8.0                    # plate past each boss centre
PORT_V1 = 168.1 + s.S16_BODY_H / 2.0   # the monitor's ports are on the left edge, below this v
DECK_NOTCH_U = 452.0              # left edge of the plate in front of PORT_V1
BAR_BOSS_L = 8.0                  # flat back is 6.9 behind the glass; adhesive foam fills the rest
BAR_BOSS_V = 384.0
BAR_BOSS_DU = 148.0
BAR_V = (364.0, 392.0)
BAR_HALF_U = 165.0

# --- LED ring
RING_BOSS_L = 6.0
RING_BOSS_R = 47.0
RING_ANGLES = (35.0, 145.0, 215.0, 325.0)   # clear of the strip's lead slot at 0
POST_R = 5.5
CLAMP_T = 3.0
CLAMP_R_IN = 38.0                 # the board's parts end at r 37.4
CLAMP_AIR = 0.2                   # clamp's step to the board: it may move this far and no more
RING_SCREW_L = 18.0

M3_CLR, M4_CLR = 3.4, 4.8


def uv(u, v, z=0.0):
    return cq.Vector(u + s.LID_OX, v + LID_Y0, z)


def cyl(d, x, y, z0, z1):
    return cq.Solid.makeCylinder(d / 2.0, z1 - z0, cq.Vector(x, y, z0))


def box(u0, u1, v0, v1, z0, z1):
    return cq.Solid.makeBox(u1 - u0, v1 - v0, z1 - z0, uv(u0, v0, z0))


def mirror_u(u):
    return 2.0 * s.SCREEN_16_U - u


def bosses():
    """(ref, thread, length, u, v) for every weld boss."""
    out = [(f"S7-{i + 1}", "M3", S7_BOSS_L, s.COL_U + x, S7_VC + y)
           for i, (x, y) in enumerate(s.S7C_HOLES)]
    left = [(DECK_BOSS_U, v) for v in DECK_BOSS_V]
    right = [(mirror_u(DECK_BOSS_U), v) for v in DECK_BOSS_V_RIGHT + DECK_BOSS_V]
    out += [(f"DK-{i + 1}", "M4", DECK_BOSS_L, u, v) for i, (u, v) in enumerate(left + right)]
    out += [(f"BR-{i + 1}", "M4", BAR_BOSS_L, s.SCREEN_16_U + d, BAR_BOSS_V)
            for i, d in enumerate((-BAR_BOSS_DU, 0.0, BAR_BOSS_DU))]
    out += [(f"RG-{i + 1}", "M3", RING_BOSS_L, s.COL_U + RING_BOSS_R * cos(radians(a)),
             s.ENC_V + RING_BOSS_R * sin(radians(a))) for i, a in enumerate(RING_ANGLES)]
    return out


def boss_solid(b):
    _ref, th, length, u, v = b
    p = uv(u, v)
    core = 2.5 if th == "M3" else 3.3
    return cyl(BOSS_D[th], p.x, p.y, UNDER - length, UNDER).cut(
        cyl(core, p.x, p.y, UNDER - length, UNDER - 1.0))


def lid():
    return cq.importers.importStep(str(HERE / "formed" / "segno_faceplate.step")).val()


# --- 15.6in parts ------------------------------------------------------------
def deck_outline():
    """The deck's web in (u, v): full width behind the ports, notched beside them."""
    u0, u1 = DECK_BOSS_U - DECK_EAR, mirror_u(DECK_BOSS_U) + DECK_EAR
    v0, v1 = DECK_V0, DECK_V0 + DECK_D
    return [(DECK_NOTCH_U, v0), (u1, v0), (u1, v1), (u0, v1), (u0, PORT_V1 + 1.0),
            (DECK_NOTCH_U, PORT_V1 + 1.0)]


def deck():
    top = UNDER - DECK_BOSS_L
    pts = [uv(u, v).toTuple()[:2] for u, v in deck_outline()]
    web = cq.Workplane("XY").workplane(offset=top - T).polyline(pts).close().extrude(T).val()
    u1 = mirror_u(DECK_BOSS_U) + DECK_EAR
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
        body = body.cut(cyl(s.S16_VESA_CLR_D, p.x, p.y, top - 5, top + 5))
    for b in bosses():
        if b[0].startswith("DK"):
            p = uv(b[3], b[4])
            body = body.cut(cyl(M4_CLR, p.x, p.y, top - 5, top + 5))
    return body


def rear_bar():
    top = UNDER - BAR_BOSS_L
    bar = box(s.SCREEN_16_U - BAR_HALF_U, s.SCREEN_16_U + BAR_HALF_U, *BAR_V, top - T, top)
    for b in bosses():
        if b[0].startswith("BR"):
            p = uv(b[3], b[4])
            bar = bar.cut(cyl(M4_CLR, p.x, p.y, top - 5, top + 5))
    return bar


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
    return [(RING_BOSS_R * cos(radians(a)), RING_BOSS_R * sin(radians(a)), a) for a in RING_ANGLES]


def ring_lens():
    """console_ring.lens() with four posts from the lid to below the board."""
    body = r.lens()
    keep_out = cyl(2 * (r.CUP_R - 0.2), 0, 0, r.RING_BOTTOM - 1, UNDER + 1)
    for x, y, a in _stations():
        post = cyl(2 * POST_R, x, y, r.RING_BOTTOM, UNDER)
        web = (cq.Workplane("XY").workplane(offset=r.RING_BOTTOM)
               .box(RING_BOSS_R - r.CUP_R + 0.2, 2 * POST_R, UNDER - r.RING_BOTTOM,
                    centered=(False, True, False)).val()
               .translate(cq.Vector(r.CUP_R - 0.2, 0, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a))
        add = post.fuse(web).cut(keep_out)
        # keep the board's press-fit bore and its ribs as they are
        add = add.cut(cyl(2 * (r.RING_R_IN + 0.5), 0, 0, r.RING_BOTTOM - 1, r.STRIP_BOTTOM))
        body = body.fuse(add)
    for x, y, _a in _stations():
        body = body.cut(cyl(BOSS_D["M3"] + 0.8, x, y, UNDER - RING_BOSS_L - 0.4, UNDER + 1))
        body = body.cut(cyl(M3_CLR, x, y, r.RING_BOTTOM - 1, UNDER))
    return body.clean()


def clamp_ring():
    """Holds the carrier board's rim from below, on the same four screws."""
    z1 = r.RING_BOTTOM
    z0 = z1 - CLAMP_T
    body = r.annulus(r.RING_R_OUT, CLAMP_R_IN, z0, z1)
    body = body.fuse(r.annulus(r.PCB_R - 0.3, CLAMP_R_IN, z1, r.PCB_BOTTOM - CLAMP_AIR))
    for x, y, a in _stations():
        web = (cq.Workplane("XY").workplane(offset=z0)
               .box(RING_BOSS_R - CLAMP_R_IN - 1, 2 * POST_R, CLAMP_T, centered=(False, True, False)).val()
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
    p.update(deck=deck(), rear_bar=rear_bar(), ref_board=at_ring(board()),
             ref_monitor=monitor(), ref_screen7=screen7(),
             bosses=cq.Compound.makeCompound([boss_solid(b) for b in bosses()]))
    return p


# --- checks ------------------------------------------------------------------
def deck_strength():
    """segno_enclosure's deck check on this span: simply supported between the
    boss columns, 60 N plus the monitor at mid-span, section through the window."""
    d = s.s16_deck()
    span = mirror_u(DECK_BOSS_U) - DECK_BOSS_U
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
    plate = lid()
    info = {}
    # the frame: the ring window in the formed lid is where this file puts it
    hole = cyl(66.0, *uv(s.COL_U, s.ENC_V).toTuple()[:2], UNDER, 0)
    assert plate.intersect(hole).Volume() < 1e-3, "the lid frame is off: LID_Y0"
    # every boss stands on flat lid, BOSS_EDGE from any cut edge or fold
    for b in bosses():
        c = uv(b[3], b[4])
        d = BOSS_D[b[1]] + 2 * BOSS_EDGE
        pad = cyl(d, c.x, c.y, UNDER, 0)
        assert abs(plate.intersect(pad).Volume() - pad.Volume()) < 0.01, (
            f"{b[0]}: under {BOSS_EDGE} mm of flat lid round the boss")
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
    # the 7in bosses land on the module's tabs, and the tab holes are under them
    ends = [cyl(5.0, uv(b[3], b[4]).x, uv(b[3], b[4]).y, UNDER - b[2] - 1.0, UNDER - b[2] - 0.05)
            for b in bosses() if b[0].startswith("S7")]
    for e in ends:
        assert p["ref_screen7"].intersect(e).Volume() > 8.0, "a 7in boss misses its tab"
    info["ring_to_screen7"] = min(p["ring_lens"].distance(p["ref_screen7"]),
                                  p["ring_clamp"].distance(p["ref_screen7"]))
    assert info["ring_to_screen7"] >= 2.0
    # floor-mounted neighbours, in (u, v): the lid prop, BANK's pedestal, the beam
    prop = (s.PROP_U - s.PROP_W / 2, s.PROP_U + s.PROP_W / 2, s.PROP_V - 17, s.PROP_V + 17)
    beam_v = (s._BEAM_VP + 2.093) / cos(radians(s.SLOPE_ANGLE))
    for name in ("deck", "rear_bar", "ring_lens", "ring_clamp"):
        bb = p[name].BoundingBox()
        assert bb.ymin - LID_Y0 > beam_v + 3.0, f"{name} reaches the support beam"
    prop_box = box(*prop, -90, UNDER)
    for name in ("deck", "bosses"):
        assert p[name].intersect(prop_box).Volume() < 1e-6, f"{name} reaches the lid prop"
        assert p[name].BoundingBox().xmax - s.LID_OX < s.FP_W - 20.0, "too near the side wall"
    info["deck_to_prop"] = p["deck"].distance(prop_box)
    assert DECK_BOSS_U - DECK_EAR > 416.8 + 5.0, "the deck reaches BANK's pedestal"
    # board-side: clearance from the deck's underside to what stands on the floor
    c, sn = cos(radians(s.SLOPE_ANGLE)), sin(radians(s.SLOPE_ANGLE))
    depth = DECK_BOSS_L + DECK_FL
    tip_y = c * DECK_V0 - 2.093 + sn * depth
    tip_z = s.LID_UNDER_Z0 + sn * (DECK_V0 - 2.093 / c) - c * depth
    _n, _bu, bv, _h = s.board_mounts()[0]
    front = bv - s.BOARD_SIZE[1] / 2.0
    info["flange_to_console_board"] = front - (tip_y + T)
    info["flange_tip_z"] = tip_z
    assert info["flange_to_console_board"] >= 3.0, "the deck's flange reaches the console board"
    # clearance over the Pi: only the plate's depth changed against the release
    was = s.S16_BLOCK_D + s.SCREEN_COATED_SETBACK
    info["pi_air"] = s.s16_pi_clearances()["solid"][0] - (DECK_BOSS_L - was) / c
    assert info["pi_air"] >= 25.0
    # screws: engagement in the bosses
    ring_stack = CLAMP_T + (UNDER - RING_BOSS_L - r.RING_BOTTOM)
    info["ring_thread"] = RING_SCREW_L - ring_stack - 0.5
    assert 3.0 <= info["ring_thread"] <= RING_BOSS_L - 1.5
    info["s7_thread"] = 6.0 - s.S7C_TAB_T - 0.5
    assert info["s7_thread"] >= 3.0
    info["foam_gap"] = BAR_BOSS_L - (S16_SETBACK + s.S16_BODY_D)
    info["bar_over_monitor"] = s.s16_deck().body_v0 + s.S16_BODY_H - BAR_V[0]
    assert info["bar_over_monitor"] >= 10.0
    info["deck_mm"], info["deck_mpa"] = deck_strength()
    assert info["deck_mm"] < 0.5 and info["deck_mpa"] < s.AL_1100_H14_YIELD / 3.0, info
    for n in ("deck", "rear_bar", "ring_lens", "ring_clamp"):
        assert p[n].isValid() and len(p[n].Solids()) == 1, f"{n}: not one valid solid"
    info["kg"] = {n: round(p[n].Volume() * (2.71e-6 if n in ("deck", "rear_bar") else 1.27e-6), 3)
                  for n in ("deck", "rear_bar", "ring_lens", "ring_clamp")}
    info["kg"]["lid"] = round(plate.Volume() * 2.71e-6, 2)
    return info


# --- outputs -----------------------------------------------------------------
def flat_dxfs():
    """The deck's developed blank and the rear bar, drawn on the face to the monitor."""
    d = s.s16_deck()
    off = d.v2L(0.0)
    grow = DECK_FL - 2.0 * s.DEV90                 # blank y = v - DECK_V0 + grow
    u0 = DECK_BOSS_U - DECK_EAR
    f = lambda u, v: (u - u0, v - DECK_V0 + grow)
    doc = s._doc()
    msp = doc.modelspace()
    pts = [f(u, v) for u, v in deck_outline()]
    pts[0], pts[1] = (pts[0][0], 0.0), (pts[1][0], 0.0)
    s._poly(msp, pts, "CUT")
    bend = DECK_FL - s.DEV90
    s._poly(msp, [(pts[0][0], bend), (pts[1][0], bend)], "BEND", closed=False)
    for u, L in d.vesa:
        s._circle(msp, *f(u, L - off), s.S16_VESA_CLR_D)
    for b in bosses():
        if b[0].startswith("DK"):
            s._circle(msp, *f(b[3], b[4]), M4_CLR)
    x0, y0 = f(d.win[0], d.win[2] - off)
    s._rrect(msp, x0, y0, d.win[1] - d.win[0], d.win[3] - d.win[2], r=s.R_FILLET)
    s._save(doc, str(OUT / "segno_monitor_deck_lid.dxf"))
    doc = s._doc()
    msp = doc.modelspace()
    w, h = 2 * BAR_HALF_U, BAR_V[1] - BAR_V[0]
    s._poly(msp, [(0, 0), (w, 0), (w, h), (0, h)], "CUT")
    for du in (-BAR_BOSS_DU, 0.0, BAR_BOSS_DU):
        s._circle(msp, BAR_HALF_U + du, BAR_BOSS_V - BAR_V[0], M4_CLR)
    s._save(doc, str(OUT / "segno_monitor_rear_bar.dxf"))


def export(p):
    OUT.mkdir(exist_ok=True)
    welded = cq.Compound.makeCompound([lid(), *p["bosses"].Solids()])
    names = {"deck": "segno_monitor_deck_lid", "rear_bar": "segno_monitor_rear_bar"}
    cq.exporters.export(cq.Workplane(welded), str(OUT / "segno_faceplate_bosses.step"))
    asm = cq.Assembly(name="segno_faceplate_screw_mounts")
    asm.add(welded, name="faceplate", color=cq.Color(.12, .12, .13))
    for n, shape in p.items():
        if n != "bosses":
            asm.add(shape, name=n)
            cq.exporters.export(cq.Workplane(shape), str(OUT / f"{names.get(n, n)}.step"))
    asm.export(str(OUT / "faceplate_assembly.step"))
    lens = r.print_pose("lens", ring_lens())
    clamp = r.print_pose("clamp", clamp_ring())
    for n, shape in (("ring_lens", lens), ("ring_clamp", clamp)):
        cq.exporters.export(cq.Workplane(shape), str(OUT / f"{n}.stl"), tolerance=0.03, angularTolerance=0.1)
    flat_dxfs()
    with open(OUT / "boss_schedule.csv", "w") as fh:
        fh.write("ref,thread,length_mm,u_mm,v_mm\n")
        fh.writelines(f"{a},{t},{n:.1f},{u:.2f},{v:.2f}\n" for a, t, n, u, v in bosses())


if __name__ == "__main__":
    P = parts()
    for key, val in check(P).items():
        print(key, val)
    export(P)
