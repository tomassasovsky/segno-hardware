"""Builds the light sensor carrier and diffuser (#1564, SEG-134) in Fusion.

Run inside Fusion (the Autodesk Fusion MCP script tool, or Scripts and
Add-Ins) on a design tagged with the attribute segno/doc: reset(), then
carrier_tray(), carrier_details(), diffuser(), references(), looks() and
check(). reset() deletes the parts and writes the user parameters. Each stage
is one function, so a stage can be run and checked on its own. The Fusion document is the source of truth once
built: edit it there and re-export, as README.md says.

Frame (as installed): origin on the sensor axis at the lid UNDERSIDE, +z out
of the console along the lid normal, +x along u (toward J22), +y up the slope
(v). Fusion's internal unit is the centimetre; lengths in this file are cm.
"""
import adsk.core
import adsk.fusion

V = adsk.core.ValueInput.createByString
P3 = adsk.core.Point3D.create
NEG = adsk.fusion.ExtentDirections.NegativeExtentDirection
POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

# The user parameters: name, expression, comment. Every feature distance below
# is one of these names or an expression of them.
PARAMS = [
    ("glue", "0.05 mm", "epoxy line, carrier bond face to lid underside"),
    ("lid_t", "2.16 mm", "coated lid at the hole, nominal (2.12-2.20)"),
    ("lid_t_min", "2.12 mm", "thinnest coated lid"),
    ("hole_d", "5.75 mm", "lid hole as cut (painted 5.35-5.83)"),
    ("roof_t", "2.4 mm", "bond face to pocket"),
    ("ada_tall", "3.0 mm", "VEML7700 body height, tallest part on the breakout"),
    ("pocket", "ada_tall + 0.4 mm", "roof to board top face"),
    ("ada_t", "1.6 mm", "Adafruit 4162 PCB"),
    ("carrier_h", "roof_t + pocket + ada_t", "bond face to tray rim, flush with board bottom"),
    ("wall", "1.6 mm", "tray wall"),
    ("tray_clr", "0.25 mm", "board edge to tray wall, per side"),
    ("bore_d", "5.4 mm", "bore round the diffuser cup"),
    ("lip_d", "4.0 mm", "backstop under the cup"),
    ("lip_z0", "1.7 mm", "bond face to where the bore closes at 45 deg"),
    ("insert_d", "3.2 mm", "hole for an M2 x 3 heat-set insert"),
    ("insert_l", "3.0 mm", "M2 heat-set insert length"),
    ("insert_depth", "insert_l + 1.0 mm", "insert hole depth from the board top: insert plus screw-tip room"),
    ("boss_d", "insert_d + 2 * 1.2 mm", "insert boss, 1.2 mm wall"),
    ("screw_l", "5 mm", "M2 pan head screw, under head"),
    ("relief_ri", "3.4 mm", "squeeze-out groove inner radius"),
    ("relief_ro", "4.4 mm", "squeeze-out groove outer radius"),
    ("relief_depth", "0.4 mm", "squeeze-out groove depth"),
    ("tongue_w", "6 mm", "cable-tie tongue width"),
    ("tongue_l", "8 mm", "cable-tie tongue length below the rim"),
    ("tie_w", "1.6 mm", "tie hole across"),
    ("tie_h", "3.0 mm", "tie hole along the lead"),
    ("diff_d", "5.1 mm", "diffuser shank"),
    ("diff_face", "1.0 mm", "diffuser face thickness"),
    ("diff_bore", "2.6 mm", "diffuser cup bore"),
    ("diff_backstop", "0.15 mm", "cup end to lip start, thinnest lid"),
    ("diff_l", "lid_t_min + glue + lip_z0 - diff_backstop", "diffuser length"),
]
COMPONENTS = ("carrier", "diffuser", "lid_coupon", "adafruit_4162", "inserts", "screws")

# Appearances from the Fusion Appearance Library, and the colours of the two
# copies made for parts the library has no match for.
LOOKS = {
    "carrier": "Plastic - Matte (Black)",              # black PETG
    "diffuser": "Plastic - Translucent Matte (White)",  # white PETG
    "lid": "Powder Coat (Black)",                      # RAL 9005, matte
    "pcb": "Plastic - Glossy (Black)",                 # black solder mask
    "IC1_VEML7700": "Plastic - Glossy (Black)",
    "CONN3": "Nylon 6-6 (White)", "CONN4": "Nylon 6-6 (White)",   # JST SH, natural nylon
    "U2": "Plastic - Matte (Black)", "Q2": "Plastic - Matte (Black)",
    "R1": "Plastic - Matte (Black)", "R3": "Plastic - Matte (Black)",
    "C1": "MLCC tan", "C2": "MLCC tan", "C3": "MLCC tan",
    "insert": "Brass - Polished",
    "screw": "Steel - Satin",                          # hidden: any finish
}
CUSTOM_LOOKS = {"MLCC tan": ("Plastic - Matte (Yellow)", (176, 150, 112))}

# Adafruit 4162 (VEML7700, STEMMA QT), board frame in mm from Adafruit's
# "Adafruit VEML7700 STEMMA QT.brd" (github.com/adafruit/Adafruit-VEML7700-PCB).
ADA_W, ADA_H, ADA_R = 25.4, 17.78, 2.54
ADA_SENSOR = (12.7, 13.716)
ADA_HOLES = ((2.54, 2.54), (22.86, 2.54), (2.54, 15.24), (22.86, 15.24))
ADA_HOLE_D = 2.5
# Top-face parts: (x0, x1, y0, y1) from pads and outlines, and a height in mm.
ADA_PARTS = {
    "IC1_VEML7700": ((12.7 - 3.4, 12.7 + 3.4, 13.716 - 1.175, 13.716 + 1.175), 3.0),
    # the JST SH sockets' bodies, without their pads
    "CONN3": ((20.57, 24.82, 5.89, 11.99), 2.9), "CONN4": ((0.58, 4.83, 5.79, 11.89), 2.9),
    "C1": ((11.19, 13.96, 10.93, 11.93), 0.9), "C2": ((6.36, 7.86, 7.32, 10.46), 1.35),
    "C3": ((12.46, 13.96, 7.45, 10.59), 1.35), "U2": ((8.26, 12.06, 7.37, 10.67), 1.45),
    "R1": ((5.22, 7.99, 11.06, 12.06), 0.55), "R3": ((14.99, 18.79, 9.01, 11.81), 0.6),
    "Q2": ((15.87, 18.17, 5.63, 7.83), 1.1),
    # D1, the green power LED (2.41-4.71 x 12.12-13.02), is taken off the board:
    # it would light the sensor's own pocket, and it sits where the upper-left
    # insert boss goes.
}


def ada(x_mm, y_mm):
    """A breakout point (board frame, mm) in the installed frame (cm)."""
    return ((x_mm - ADA_SENSOR[0]) / 10.0, (y_mm - ADA_SENSOR[1]) / 10.0)


def design():
    app = adsk.core.Application.get()
    for d in app.documents:
        des = adsk.fusion.Design.cast(d.products.itemByProductType("DesignProductType"))
        if des and des.attributes.itemByName("segno", "doc"):
            d.activate()
            return des
    raise RuntimeError("SEG-134 document is not open")


def pv(des, name):
    return des.userParameters.itemByName(name).value


def parameters(des):
    """Adds the user parameters, or sets their expressions if they exist."""
    for name, expr, comment in PARAMS:
        p = des.userParameters.itemByName(name)
        if p:
            p.expression, p.comment = expr, comment
        else:
            des.userParameters.add(name, V(expr), "mm", comment)


def reset():
    """Deletes the parts and rebuilds the empty components and the parameters,
    dropping parameters this file no longer lists."""
    des = design()
    root = des.rootComponent
    for occ in list(root.occurrences):
        occ.deleteMe()
    keep = {n for n, _e, _c in PARAMS}
    for p in [p for p in des.userParameters if p.name not in keep]:
        p.deleteMe()
    parameters(des)
    for name in COMPONENTS:
        root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component.name = name
    return [p.name for p in des.userParameters]


def component(des, name):
    return [o for o in des.rootComponent.occurrences if o.component.name == name][0].component


def plane(comp, name, offset):
    for p in comp.constructionPlanes:
        if p.name == name:
            return p
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(comp.xYConstructionPlane, V(offset))
    p = comp.constructionPlanes.add(pi)
    p.name = name
    return p


def sketch(comp, on, name):
    s = comp.sketches.add(on)
    s.name = name
    return s


def rect(s, x0, y0, x1, y1, z):
    a = s.modelToSketchSpace(P3(x0, y0, z))
    b = s.modelToSketchSpace(P3(x1, y1, z))
    s.sketchCurves.sketchLines.addTwoPointRectangle(a, b)


def circle(s, x, y, z, d):
    s.sketchCurves.sketchCircles.addByCenterRadius(s.modelToSketchSpace(P3(x, y, z)), d / 2.0)


def profiles(s):
    c = adsk.core.ObjectCollection.create()
    for p in s.profiles:
        c.add(p)
    return c


def extrude(comp, prof, op, dist, direction, name, bodies=None):
    ex = comp.features.extrudeFeatures
    inp = ex.createInput(prof, op)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V(dist)), direction)
    if bodies:
        inp.participantBodies = bodies
    f = ex.add(inp)
    f.name = name
    return f


def vertical_edges_at(body, pts, tol=1e-4):
    out = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if not isinstance(e.geometry, adsk.core.Line3D):
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if abs(a.x - b.x) > tol or abs(a.y - b.y) > tol:
            continue
        if any(abs(a.x - x) < tol and abs(a.y - y) < tol for x, y in pts):
            out.add(e)
    return out


def fillet(comp, edges, radius, name):
    fl = comp.features.filletFeatures
    inp = fl.createInput()
    inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, V(radius), True)
    f = fl.add(inp)
    f.name = name
    return f


def tray_boxes(des):
    """(inner, outer) rectangles of the tray in the installed frame, cm."""
    clr, wall = pv(des, "tray_clr"), pv(des, "wall")
    bx0, by0 = ada(0.0, 0.0)
    bx1, by1 = ada(ADA_W, ADA_H)
    inner = (bx0 - clr, by0 - clr, bx1 + clr, by1 + clr)
    outer = (inner[0] - wall, inner[1] - wall, inner[2] + wall, inner[3] + wall)
    return inner, outer


def carrier_tray():
    """Stage 1: the tray body, its pocket and the corner radii."""
    des = design()
    comp = component(des, "carrier")
    bond = plane(comp, "bond_face", "-glue")
    ceil = plane(comp, "pocket_ceiling", "-(glue + roof_t)")
    (ix0, iy0, ix1, iy1), (ox0, oy0, ox1, oy1) = tray_boxes(des)
    s = sketch(comp, bond, "tray_outline")
    z = -pv(des, "glue")
    rect(s, ox0, oy0, ox1, oy1, z)
    body = extrude(comp, s.profiles.item(0), NEW, "carrier_h", NEG, "tray").bodies.item(0)
    body.name = "carrier"
    fillet(comp, vertical_edges_at(body, [(ox0, oy0), (ox1, oy0), (ox0, oy1), (ox1, oy1)]),
           "tray_clr + wall + 2.54 mm", "tray_outer_radius")
    s = sketch(comp, ceil, "pocket")
    rect(s, ix0, iy0, ix1, iy1, z - pv(des, "roof_t"))
    # A through-all extent's NEG does not mean what a distance's NEG does here:
    # it cut up through the roof. Cut a set depth, past the rim.
    extrude(comp, s.profiles.item(0), CUT, "pocket + ada_t + 0.1 mm", NEG, "pocket", [body])
    fillet(comp, vertical_edges_at(body, [(ix0, iy0), (ix1, iy0), (ix0, iy1), (ix1, iy1)]),
           "tray_clr + 2.54 mm", "pocket_radius")
    bb = body.boundingBox
    return body.volume * 1000.0, [round(v * 10, 3) for v in (bb.minPoint.x, bb.maxPoint.x,
                                                               bb.minPoint.y, bb.maxPoint.y,
                                                               bb.minPoint.z, bb.maxPoint.z)]


def carrier_details():
    """Stage 2: insert bosses, the bore and lip, the glue groove, the tongue."""
    des = design()
    comp = component(des, "carrier")
    body = comp.bRepBodies.itemByName("carrier")
    glue, roof, pocket = pv(des, "glue"), pv(des, "roof_t"), pv(des, "pocket")
    z_bond, z_ceil, z_top = -glue, -(glue + roof), -(glue + roof + pocket)
    ceil = plane(comp, "pocket_ceiling", "-(glue + roof_t)")
    btop = plane(comp, "board_top", "-(glue + roof_t + pocket)")
    bond = plane(comp, "bond_face", "-glue")
    holes = [ada(x, y) for x, y in ADA_HOLES]
    # screw bosses from the pocket ceiling to the board's top face
    s = sketch(comp, ceil, "bosses")
    for x, y in holes:
        circle(s, x, y, z_ceil, pv(des, "boss_d"))
    extrude(comp, profiles(s), JOIN, "pocket", NEG, "bosses", [body])
    s = sketch(comp, btop, "insert_holes")
    for x, y in holes:
        circle(s, x, y, z_top, pv(des, "insert_d"))
    extrude(comp, profiles(s), CUT, "insert_depth", POS, "insert_holes", [body])
    # the bore round the cup, closing at 45 degrees to the lip: one revolve
    r_b, r_l, z0 = pv(des, "bore_d") / 2, pv(des, "lip_d") / 2, pv(des, "lip_z0")
    eps = 0.002
    pts = [(0, z_bond + eps), (r_b, z_bond + eps), (r_b, z_bond - z0),
           (r_l, z_bond - z0 - (r_b - r_l)), (r_l, z_ceil - eps), (0, z_ceil - eps)]
    s = sketch(comp, comp.xZConstructionPlane, "bore_profile")
    lines = s.sketchCurves.sketchLines
    sp = [s.modelToSketchSpace(P3(x, 0, zz)) for x, zz in pts]
    for i in range(len(sp)):
        lines.addByTwoPoints(sp[i], sp[(i + 1) % len(sp)])
    rv = comp.features.revolveFeatures
    inp = rv.createInput(s.profiles.item(0), comp.zConstructionAxis, CUT)
    inp.setAngleExtent(False, V("360 deg"))
    inp.participantBodies = [body]
    rv.add(inp).name = "bore_and_lip"
    # squeeze-out groove in the bond face, round the bore
    s = sketch(comp, bond, "glue_groove")
    circle(s, 0, 0, z_bond, 2 * pv(des, "relief_ro"))
    circle(s, 0, 0, z_bond, 2 * pv(des, "relief_ri"))
    ring = [p for p in s.profiles if p.profileLoops.count == 2][0]
    extrude(comp, ring, CUT, "relief_depth", NEG, "glue_groove", [body])
    carrier_tongue(des, comp, body)
    bb = body.boundingBox
    return body.volume * 1000.0, body.lumps.count, [round(v * 10, 3) for v in (
        bb.minPoint.x, bb.maxPoint.x, bb.minPoint.y, bb.maxPoint.y, bb.minPoint.z, bb.maxPoint.z)]


# The tongue's centre on the +x wall, up the slope from the sensor axis (cm).
# On the down-slope wall it went through the 7-inch screen's HDMI ribbon,
# which runs under the lid up to 1.7 mm below that edge; here it ends 4 mm
# up-slope of the ribbon.
TONGUE_Y = -0.4


def carrier_tongue(des, comp, body):
    """The cable-tie tongue on the +x wall (toward J22) and its tie hole."""
    (_ix0, _iy0, ix1, _iy1), (_ox0, _oy0, ox1, _oy1) = tray_boxes(des)
    rim = plane(comp, "tray_rim", "-(glue + carrier_h)")
    z_rim = -(pv(des, "glue") + pv(des, "carrier_h"))
    ty, tw = TONGUE_Y, pv(des, "tongue_w")
    s = sketch(comp, rim, "tongue")
    rect(s, ix1, ty - tw / 2, ox1, ty + tw / 2, z_rim)
    extrude(comp, s.profiles.item(0), JOIN, "tongue_l", NEG, "tongue", [body])
    # the tie goes through the tongue's thickness, along x
    s = sketch(comp, comp.yZConstructionPlane, "tie_hole")
    zc = z_rim - pv(des, "tongue_l") / 2
    a = s.modelToSketchSpace(P3(0, ty - pv(des, "tie_w") / 2, zc - pv(des, "tie_h") / 2))
    b = s.modelToSketchSpace(P3(0, ty + pv(des, "tie_w") / 2, zc + pv(des, "tie_h") / 2))
    s.sketchCurves.sketchLines.addTwoPointRectangle(a, b)
    ex = comp.features.extrudeFeatures
    inp = ex.createInput(s.profiles.item(0), CUT)
    inp.setSymmetricExtent(V("40 mm"), True)
    inp.participantBodies = [body]
    ex.add(inp).name = "tie_hole"


def diffuser():
    """Stage 3: the white cup, face flush with the nominal lid top."""
    des = design()
    comp = component(des, "diffuser")
    top = plane(comp, "lid_face", "lid_t")
    end = plane(comp, "cup_end", "lid_t - diff_l")
    s = sketch(comp, top, "shank")
    circle(s, 0, 0, pv(des, "lid_t"), pv(des, "diff_d"))
    body = extrude(comp, s.profiles.item(0), NEW, "diff_l", NEG, "cup").bodies.item(0)
    body.name = "diffuser"
    s = sketch(comp, end, "cup_bore")
    circle(s, 0, 0, pv(des, "lid_t") - pv(des, "diff_l"), pv(des, "diff_bore"))
    extrude(comp, s.profiles.item(0), CUT, "diff_l - diff_face", POS, "cup_bore", [body])
    return body.volume * 1000.0


def references():
    """Stage 4: the lid coupon, the breakout with its tall parts, and the screws."""
    des = design()
    # lid coupon with the window
    comp = component(des, "lid_coupon")
    s = sketch(comp, comp.xYConstructionPlane, "coupon")
    rect(s, -2.0, -2.5, 2.0, 2.5, 0)
    circle(s, 0, 0, 0, pv(des, "hole_d"))
    prof = [p for p in s.profiles if p.profileLoops.count == 2][0]
    extrude(comp, prof, NEW, "lid_t", POS, "coupon").bodies.item(0).name = "lid"
    # the breakout
    comp = component(des, "adafruit_4162")
    glue, roof, pocket = pv(des, "glue"), pv(des, "roof_t"), pv(des, "pocket")
    z_top = -(glue + roof + pocket)
    btop = plane(comp, "board_top", "-(glue + roof_t + pocket)")
    s = sketch(comp, btop, "pcb")
    x0, y0 = ada(0, 0)
    x1, y1 = ada(ADA_W, ADA_H)
    rect(s, x0, y0, x1, y1, z_top)
    pcb = extrude(comp, s.profiles.item(0), NEW, "ada_t", NEG, "pcb").bodies.item(0)
    pcb.name = "pcb"
    fillet(comp, vertical_edges_at(pcb, [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]), "2.54 mm",
           "pcb_corners")
    s = sketch(comp, btop, "pcb_holes")
    for x, y in ADA_HOLES:
        cx, cy = ada(x, y)
        circle(s, cx, cy, z_top, ADA_HOLE_D / 10.0)
    hp = adsk.core.ObjectCollection.create()
    for p in s.profiles:
        if p.profileLoops.count == 1 and p.areaProperties().area < 0.1:
            hp.add(p)
    extrude(comp, hp, CUT, "ada_t", NEG, "pcb_holes", [pcb])
    for name, ((px0, px1, py0, py1), h) in ADA_PARTS.items():
        s = sketch(comp, btop, name)
        a, b = ada(px0, py0), ada(px1, py1)
        rect(s, a[0], a[1], b[0], b[1], z_top)
        extrude(comp, s.profiles.item(0), NEW, f"{h} mm", POS, name).bodies.item(0).name = name
    # M2 x 3 heat-set inserts, flush with the boss faces (the board's top face)
    comp = component(des, "inserts")
    s = sketch(comp, plane(comp, "board_top", "-(glue + roof_t + pocket)"), "inserts")
    for x, y in ADA_HOLES:
        cx, cy = ada(x, y)
        circle(s, cx, cy, z_top, pv(des, "insert_d"))
        circle(s, cx, cy, z_top, 0.2)
    rings = adsk.core.ObjectCollection.create()
    for p in s.profiles:
        if p.profileLoops.count == 2:
            rings.add(p)
    f = extrude(comp, rings, NEW, "insert_l", POS, "inserts")
    for i, b in enumerate(f.bodies):
        b.name = f"insert_{i + 1}"
    # M2 x 5 pan heads (DIN 7985), from under the board into the inserts
    comp = component(des, "screws")
    bot = plane(comp, "board_bottom", "-(glue + carrier_h)")
    z_bot = -(glue + pv(des, "carrier_h"))
    s = sketch(comp, bot, "heads")
    for x, y in ADA_HOLES:
        cx, cy = ada(x, y)
        circle(s, cx, cy, z_bot, 0.38)
    heads = extrude(comp, profiles(s), NEW, "1.6 mm", NEG, "heads")
    s = sketch(comp, bot, "shanks")
    for x, y in ADA_HOLES:
        cx, cy = ada(x, y)
        circle(s, cx, cy, z_bot, 0.2)
    extrude(comp, profiles(s), JOIN, "screw_l", POS, "shanks", list(heads.bodies))
    for i, b in enumerate(comp.bRepBodies):
        b.name = f"screw_{i + 1}"
    return "ok"


def looks():
    """Stage 5: the appearance of every body."""
    app = adsk.core.Application.get()
    des = design()
    lib = app.materialLibraries.itemByName("Fusion Appearance Library")

    def get(name):
        a = des.appearances.itemByName(name)
        if a:
            return a
        if name in CUSTOM_LOOKS:
            base, (r, g, b) = CUSTOM_LOOKS[name]
            a = des.appearances.addByCopy(lib.appearances.itemByName(base), name)
            for prop in a.appearanceProperties:
                if isinstance(prop, adsk.core.ColorProperty) and prop.name in ("Color", "Colour"):
                    prop.value = adsk.core.Color.create(r, g, b, 0)
            return a
        return des.appearances.addByCopy(lib.appearances.itemByName(name), name)

    done = []
    for occ in des.rootComponent.occurrences:
        for b in occ.component.bRepBodies:
            key = b.name.split("_")[0] if b.name.startswith(("insert_", "screw_")) else b.name
            b.appearance = get(LOOKS[key])
            done.append((b.name, b.appearance.name))
    return done


def check():
    """Stage 6: interference among every body."""
    des = design()
    bodies = adsk.core.ObjectCollection.create()
    names = []
    for occ in des.rootComponent.occurrences:
        for b in occ.bRepBodies:
            bodies.add(b)
            names.append(occ.component.name + "/" + b.name)
    inp = des.createInterferenceInput(bodies)
    inp.areCoincidentFacesIncluded = False
    res = des.analyzeInterference(inp)
    hits = []
    for r in res:
        hits.append((r.entityOne.parentComponent.name + "/" + r.entityOne.name,
                     r.entityTwo.parentComponent.name + "/" + r.entityTwo.name,
                     round(r.interferenceBody.volume * 1000.0, 4)))
    return len(names), hits
