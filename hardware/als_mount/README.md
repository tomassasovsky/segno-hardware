# Light sensor carrier and diffuser (#1564, SEG-134)

The printed parts that hold the console's ambient light sensor under the lid:
a **VEML7700** on an **Adafruit 4162** breakout (STEMMA QT version). They
replace the sanded TEPT5600 and its sleeve. The VEML7700 reports lux, so no
load resistor is chosen per console and no console is calibrated on its own.

| | |
|---|---|
| Source | Fusion design **"Carrier Adafruit VEML7700"** (Default Project), kept here as `segno_als_mount.f3d` and rebuilt by `fusion_build.py`. The console model ("Segno Loopstation") links it |
| Exports | `segno_als_carrier.step/.stl`, `segno_als_diffuser.step/.stl`, `segno_als_assembly.step` (with the lid coupon, breakout, inserts and screws, for fit) |
| Carrier | black PETG, 29.1 × 21.5 × 7.4 mm plus an 8 mm cable-tie tongue, 2.38 cm³ |
| Diffuser | white PETG, Ø5.10 × 3.72 mm cup, 1.0 mm face |
| Hardware | 4× M2 × 3 brass heat-set inserts (Ø3.2 hole), 4× M2 × 5 pan head screws |

![From below](view_underside.png)
![The breakout with the carrier hidden](view_breakout.png)
![The lid from outside](view_lid.png)

## How it works

The carrier is a closed tray. Its bond face is epoxied to the lid underside
round the existing Ø5.75 window (the window the TEPT5600 used, so a lid
already cut takes these parts). The breakout screws in top face first, sensor
under the window, onto four insert bosses. The tray's roof and walls and the
board itself close the sensor in, so the only light that reaches it comes
through the diffuser.

The diffuser is a cup: a 1.0 mm white face, hollow behind it, open toward the
sensor. Its face sits flush with the lid. Below the lid its lower end sits in
the carrier's Ø5.4 bore, which closes at 45° to a Ø4.0 lip. The lip is a
backstop, and the bore needs no support when the carrier prints bond face
down.

Stack-up along the sensor axis, from the lid underside:

| | mm |
|---|---|
| epoxy line, lid to bond face | 0.05 |
| roof, bond face to pocket | 2.40 |
| pocket, roof to the board's top face (VEML7700 is 3.0 tall) | 3.40 |
| board | 1.60 |
| sensor top to the lip underside | 0.40 |
| cup end to where the bore starts closing, thinnest to thickest painted lid | 0.15–0.23 |

The cup is sized for the thinnest painted lid (2.12 mm), so in no lid does it
hold the carrier off the lid. With the lid face down on a flat sheet, the
cup's face lands on the sheet and the carrier lands on the lid.

The tongue hangs from the wall toward J22 (+x), 4 mm down the slope from the
sensor axis, and takes a 2.5 mm cable tie round the lead, so a pull on the lead
loads the carrier and not the solder joints on the board. It is not on the
down-slope wall because the 7-inch screen's HDMI ribbon runs under the lid
just below that edge; the tray clears the ribbon by 1.9 mm.

## The breakout

The carrier is drawn around Adafruit's own board file,
`Adafruit VEML7700 STEMMA QT.brd` in
[adafruit/Adafruit-VEML7700-PCB](https://github.com/adafruit/Adafruit-VEML7700-PCB):
outline 25.4 × 17.78 mm, Ø2.5 holes at (2.54, 2.54), (22.86, 2.54),
(2.54, 15.24), (22.86, 15.24), and the VEML7700 at (12.7, 13.716). A clone
with another layout does not fit. Before fitting:

- **Remove D1**, the green power LED beside the hole next to the sensor. It
  would light the closed pocket, and the upper-left insert boss sits where it
  is. With D1 gone, every boss clears the board's parts by 0.45 mm or more.
- Solder the lead to the 0.1" row from below, so the joints on the top face
  stand under 1 mm.

The wiring, J22's pins and the firmware notes are in
[`../segno_wiring.md`](../segno_wiring.md#console-board-j22--the-light-sensor-1564-seg-134).
Fitting is in [`../MANUFACTURING.md`](../MANUFACTURING.md) section 2.

## Printing

Both STLs are exported in the installed position, so **turn each one over**:
the carrier prints bond face down, the diffuser face down on a smooth plate
(the bed side is the face people see). Neither needs support. Both pass
`enclosure/_print_check.py` on every count, printed that way up. Use 100%
infill for both. Print every console's diffuser from the same white spool,
since its pigment and thickness set how much light reaches the sensor.

## Checks

- Fusion interference analysis over all 22 bodies (lid coupon, carrier,
  diffuser, board and its parts, inserts, screws): none.
- In the console model, against every visible body within 0.5 mm of the
  parts: none. The carrier is 0.05 mm from the lid (the epoxy line) and
  1.9 mm from the 7-inch HDMI ribbon.
- `enclosure/tests/test_ambient_light_sensor.py` reads the exported STEPs: the
  window clears the largest diffuser by the fit, the cup never reaches the
  lip, the carrier's bond face is flat and on the lid, the tongue hangs from
  the wall toward J22, and the carrier stays 20 mm above the power group,
  inside the walls and short of the rear fold.

## Changing it

Open the saved design in Fusion, change it there and save a new version (the
console model picks it up through its link), and re-export the five files above into this folder in one
commit, together with `segno_als_mount.f3d`. The design's user parameters
carry every size (`roof_t`, `pocket`, `insert_d`, `diff_l` and the rest).
`fusion_build.py` builds the same design from scratch: run `reset()` and then
each stage on a new design tagged with the attribute `segno/doc`. If a change
moves the stack-up, update the matching constants under "ambient light sensor
carrier and diffuser" in `../enclosure/segno_enclosure.py`; the tests compare
the two.
