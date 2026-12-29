# Faceplate with the screens and the LED ring screwed to it (SEG-319)

A design for the owner to approve. It is not in the order package, and the
released parts in [MANUFACTURING.md](../MANUFACTURING.md) are unchanged. Source:
`faceplate_screw_mounts.py`, which checks the fits below and writes
`out_screw_mounts/`.

## What changes

The lid keeps its outline, folds and cutouts and gains 17 countersunk holes:
Ø3.4, countersunk Ø6.6 × 90° from the top before coating. Black M3 flat-head Torx
screws (ISO 14581) go in from the top and stay visible (owner, 2026-12-29: no
welding). The countersink leaves 0.4 mm of straight wall in the 2 mm sheet, so the
heads must be M3: an M4 head is deeper than the sheet. The rear screws of both
screens share one row, and the 15.6in screen's side screws share its end columns.

Both screen openings are bevelled from the top: 45°, 1.5 mm wide, leaving a 0.5 mm
straight edge at the glass (owner, 2026-12-29). The openings keep their size at the
glass. A 90° V cutter does it after the laser and before coating. On the cut file the
layer `BISEL` is the bevel's outer edge, not a cut.

Each top screw runs right through. A threaded standoff on it locks it to the lid
(thread locker), and a lock nut behind holds the part.

| Held part | Top screws | Behind the lid |
| --- | --- | --- |
| 7in screen | 4 × M3×20 | 6 mm standoff, two Ø12×1 washers, rail, Ø12×1 washer, nut. The screen's four tabs bolt to the two rails with M3×10, a 0.5 mm washer between tab and rail |
| 15.6in screen | 4 × M3×25 | 15 mm standoff, folded 2 mm deck, washer, nut. The monitor is held to the deck by M4×8 in its two VESA holes, with Ø12×1 washers |
| 15.6in rear edge | 3 × M3×20 | 8 mm standoff, flat 2 mm bar, washer, nut. Adhesive foam fills the 0.8 mm to the monitor |
| 15.6in front edge | 2 × M3×25 | 15 mm standoff, 0.5 mm washer, folded 2 mm bar, washer, nut. 0.5 mm adhesive felt on the bar; the monitor rests on it and still slides |
| LED ring | 4 × M3×30 | A post of the lens, the clamp ring, washer, nut |

Put insulating tape on the side of the rails that faces the 7in screen's board:
the gap is 0.5 mm.

The ring lens is no longer glued. The clamp ring sits 0.2 mm under the edge of
the ring board, so the board cannot drop out of its press fit.

Not needed any more: the 7in tower, both 15.6in towers, their pads and shims,
and the 14 floor holes they used.

## Centring the screens

The visible screws do not move. Each screen slides 1.5 mm each way, and turns
slightly, on oversized holes that the big washers cover. Toward the player the
15.6in screen has about 1.4 mm in the model, where it meets the support beam.

1. Take the lid off and stand it up so both faces are in reach, screens connected.
2. Show `centre_7in_1024x600.png` or `centre_15in_1920x1080.png` (in `reference/screw_mounts/`) full screen, with
   no scaling. The coloured bands are 3 pixels wide, about 0.5 mm.
3. Loosen the holding screws until the screen just slides. 7in: the four nuts with
   big washers. 15.6in: the two VESA screws, and the three nuts of the rear bar.
4. Move it until the outermost colour is the same on all four sides, then tighten.

The 15.6in picture is 0.8 mm larger than its opening on every side, so a small
error does not show. The 7in picture is exactly the size of its opening, so any
error shows as a dark line. If one remains, a new lid could make that opening
0.5 mm smaller on each side.

## Limits found while placing the parts

- The deck alone does not hold the bottom edge: its screws are about 100 mm behind it,
  so 60 N there puts 116 N on each lower screw and pulls 86 N on each upper one. The
  front bar takes that press on its own two screws.
- The support beam's web is 1.5 mm in front of the 15.6in monitor, so nothing
  can be screwed along its front edge.
- The monitor's ports are on the lower half of its left edge. The deck and the front
  bar leave the 78 mm between v 195 and v 273 open there; the front bar's screw and
  end are below it. The ports and adapters were never measured.
- The deck stays where the released one is, so the Pi keeps 27.1 mm under the
  plate and the window over it.

## Loads

`_stomp_fea.py`'s plate model, with this lid's cutouts and supports, 6 mm mesh. The
screens, the countersunk holes and the bevels are not in it.

| Load | Lid moves | Peak stress |
| --- | --- | --- |
| Monitor and deck, own weight | 0.11 mm | 5 MPa |
| 60 N on the left of the 15.6in screen | 1.0 mm | 52 MPa |
| 60 N on the bottom edge of the 15.6in screen, centre | 0.1 mm | 15 MPa |
| 60 N on its bottom left corner | 0.1 mm | 24 MPa |
| The same bottom-edge press without the front bar | 1.1 mm | 57 MPa |
| 60 N at the rear edge of the 15.6in screen | 1.1 mm | 42 MPa |
| 60 N on the front of the 7in screen | 1.1 mm | 49 MPa |
| 60 N on the knob | 0.9 mm | 25 MPa |

The front bar itself bends 0.23 mm at mid-span under 60 N, at 30 MPa at most.

The sheet's minimum yield is 95 MPa. Not calculated: a stomp on a screen or a drop.

## Before ordering

1. Ask the shop to quote the bevel, and see it on an offcut.
2. Countersink one hole in a painted 2 mm offcut and check that the head sits flush.
3. Measure the monitor's ports with their adapters fitted.
4. Print the lens and the clamp ring and fit them to the ring board.
5. Give the cables of both screens enough slack, or a plug in reach, to lift the lid.
   The screens now come up with it.

The holes can also be drilled, and the openings bevelled, in a lid that is already made and painted. The
bare edges then need black touch-up paint.
