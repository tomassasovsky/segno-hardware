# Faceplate with the screens and the LED ring screwed to it (SEG-319)

A design for the owner to approve. It is not in the order package, and the
released parts in [MANUFACTURING.md](../MANUFACTURING.md) are unchanged. Source:
`faceplate_screw_mounts.py`, which checks every fit below and writes
`out_screw_mounts/`.

## What changes

The lid keeps its outline, folds and cutouts. Sixteen threaded aluminium bosses
(ISO 13918 type IT, 5 mm outside for M3 and 6 mm for M4) are welded to its
underside before coating, with their threads masked. No screw shows on top.
`boss_schedule.csv` lists every position.

| Held part | Bosses | How |
| --- | --- | --- |
| 7in screen | 4 × M3, 6 mm long | M3×6 through the module's own tabs, 0.5 mm washers |
| 15.6in screen | 5 × M4, 15 mm long | A folded 2 mm aluminium deck, screwed to the monitor's two VESA holes and to the bosses |
| 15.6in rear edge | 3 × M4, 8 mm long | A flat 2 mm bar over 13 mm of the monitor's back, with adhesive foam in the 0.8 mm gap |
| LED ring | 4 × M3, 6 mm long | M3×18 through a clamp ring, then a post of the lens, into the boss |

The ring lens has four full-height posts and is no longer glued. The clamp ring
sits 0.2 mm under the edge of the ring board, so the board cannot drop out of its press
fit. A push on the knob goes through the posts to the four screws.

Not needed any more: the 7in tower, both 15.6in towers, their two pads and all
shims, and the 14 floor holes they used. A base that already has the holes can
keep them.

## Limits found while placing the parts

- The support beam's web is 1.4 mm in front of the 15.6in monitor, so nothing
  can be screwed along its front edge.
- The monitor's ports are on the lower half of its left edge. The deck is cut back
  there and has no boss. The ports and adapters were never measured.
- The deck stays where the released one is, so the Pi keeps 27.1 mm under the
  plate and the window over it.

## Loads

`_stomp_fea.py`'s plate model, with this lid's cutouts and supports, at 6 and
9 mm meshes. The screens do not stiffen the lid in it.

| Load | Lid moves | Peak stress |
| --- | --- | --- |
| Monitor and deck, own weight | 0.13 mm | 5 MPa |
| 60 N on the left of the 15.6in screen | 1.0 mm | 52 MPa |
| 60 N on the front of the 7in screen | 1.2 mm | 55 MPa |
| 60 N on the knob | 0.8 mm | 23 MPa |

The sheet's minimum yield is 95 MPa. Not calculated: a stomp on a screen, a drop,
or the strength of the welds.

## Before ordering

1. Ask the shop whether it can stud-weld M3 and M4 internally threaded bosses on
   2 mm 1100-H14, and weld one of each on scrap. Check that the top face shows
   nothing after coating, and pull each boss.
2. Measure the monitor's ports with their adapters fitted.
3. Print the lens and the clamp ring and fit them to the ring board.
4. Give the cables of both screens enough slack, or a plug in reach, to lift the lid.
   The screens now come up with it.
