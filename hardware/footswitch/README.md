# Folded footswitch (SEG-126)

Our own footswitch, folded from 1.5 mm mild steel, to replace the bought
Cherub WTB-006. It keeps the WTB-006's outside shape, so it drops into the
console where a WTB-006 stands today: the faceplate slot, the sleds and their
four M3 screws, the bottom-pad pocket, and the top pad with its name tile all
fit it without changes.

![Closed](footswitch_closed.png) ![Treadle removed](footswitch_open.png)

| | |
|---|---|
| Source of truth | `footswitch.py` (cadquery). It reads the WTB-006 numbers from `enclosure/segno_enclosure.py`. |
| Outputs (`out/`, built by CI) | DXF + PDF flat pattern and STEP for each part, and `segno_footswitch_assembly.step` at rest |
| Frame | The Fusion "Cherub WTB-006 Footswitch" component's frame: origin on the back edge, so the assembly replaces a WTB-006 at its existing placement |
| Gates | `test_footswitch.py`, run in CI |

## Parts (per pedal)

| Part | Material | What it is |
|---|---|---|
| `segno_footswitch_treadle` | 1.5 mm DC01 steel, black | The top. Flat on the WTB-006's sloped top, side flanges with the pivot bearings, a full-width toe flange. Three folds. |
| `segno_footswitch_base` | 1.5 mm DC01 steel, black | The tray. Floor with the four WTB-006 sled-screw holes, two side walls with the pivot, a back wall with the cable grommet. Three folds. |
| `segno_footswitch_switch_bracket` | 1.5 mm DC01 steel, **zinc or bare, not painted** | A hat section riveted to the floor. Its top is the switch plate: a 14.0 mm MX cutout, which needs the bare 1.5 mm sheet for the switch's clips. Four folds. |
| `segno_footswitch_bottom_pad` | 2.2 mm solid neoprene or TPU, adhesive | The WTB-006 bottom pad's size, for the sled pocket. It covers the rivet heads. |
| Top pad | — | The WTB-006 top pad sits on the same plane. Its STEP is in the Fusion "Cherub WTB-006 Footswitch" document (`Top Pad`). |

Bought parts per pedal: one Akko V3 Fairy Silent switch; two M4 × 10 ISO 7380
button heads, two M4 DIN 125 washers, two M4 nyloc nuts, two Ø7 × 2.0 round
spacers for M4 (the pivot); four Ø3.2 countersunk blind rivets; two M3 × 6
ISO 7380 button heads and two M3 nuts (spring posts); two compression springs
(below); four Ø8 × 1.5 adhesive polyurethane bumpers; one rubber grommet for an
8 mm panel hole; the four M3 sled screws the WTB-006 already uses.

## How it works

The treadle turns on the WTB-006's own side-screw axis, 23.24 mm from the back
edge and 10.10 mm up. Each side has a spacer clamped to the base wall by the
M4 screw and its nyloc nut; the treadle wall rides on the spacer, held by the
washer under the head. The head stands 3.25 mm proud of the treadle wall,
inside the WTB-006's 3.45 mm.

Two springs on the bracket push the toe up. At rest, two bumpers under the
treadle sit on the base's back wall, and the treadle's underside just touches
the switch stem. Pressing the toe turns the treadle 3.45°: the toe drops
5.2 mm and the stem 2.9 mm, when the toe flange lands on two bumpers on the
floor. The Akko switch actuates at 2.0 ± 0.5 mm and bottoms at 3.3 mm, so it
actuates with 0.4 mm to spare and never bottoms out. A stomp goes into the
bumpers and the pivot, not into the switch.

## Brake rules

V8 die, inside radius 1.5 mm, K 0.33: 1.433 mm deduction per flange. The shop
confirms the radius with a trial bend; a different radius changes the flats,
so the generator has to be rerun with it. Every hole edge is at least 4.0 mm
(half the die) from a bend line, every flange is at least 7.0 mm outside, and
every bend that ends mid-edge ends in a 1.5 mm relief. The treadle's and the
base's side folds follow the case's taper, so they are not parallel to each
other.

## Still open

- **Springs.** Each is compressed to 10.2 mm at rest and 7.3 mm at the stop,
  located over the M3 nut (8 mm outside diameter, solid length under 6.8 mm).
  The rate sets the pedal's feel: with a 15 mm free length, 0.5 N/mm takes
  about 2 N at the toe to start the treadle moving, 1.8 N/mm about 9 N. Choose on the bench.
- **Bumper thickness.** The rest and the stop are both drawn for 1.5 mm
  bumpers. Measure the bought ones; a different thickness moves the stop.
- **Switch heights.** The plate-to-stem height (10.2 mm) is Cherry's MX
  figure. Akko says only "standard MX structure". Check one switch: if the
  stem stands higher or lower than 10.2 mm above the plate, the rest preload
  changes by the same amount.
- **A bench build**, which is what closes SEG-126: the action, the feel, and
  the pedal in a console slot.
