# Shell notes (draft)

No shell is designed yet. This is what the board gives a shell, molded or printed, and the limits
it has to respect.

## The draft shell

`FujiNet-Pocket-Shell.scad` (OpenSCAD 2021.01) builds three parts from `board-anchors.scad`, so it
follows the board whenever the layout is re-run. Pick the part with `-D 'part="front"'`, `"lid"`,
`"plungers"`, `"back"`, `"assembly"` or `"all"`; ready STLs are in `stl/`, one per part and
`FujiNet-Pocket-Shell-all.stl` with every piece on one 163 x 94 mm plate, each in the print
orientation below and flat on the bed (a slicer's "split to objects" separates them). `render.sh` re-renders the
STLs and the two pictures below after the layout has re-run, and `drawing.py` the fit drawing.

**Fit drawing:** `FujiNet-Pocket-Fit.pdf` (A3; print at 100 %, the 50 mm bar must measure 50 mm):
front and side views 1:1, the slot end and the microSD window 4:1, and ten clearances circled and
numbered, each with its design value, how to measure it on a Pocket, and what passes. Measured
on a Pocket against it (2026-12-31): all ten look right, with the Pocket's top at 65 mm. A printed
blank has not been fitted yet; fit one before ordering boards.

| Part | What | Print |
|---|---|---|
| **front** | Walls round the board and a roof over the parts, 0.3 mm above the tallest. The roof is the battery shelf. On top: the battery bay. Below the lip: a low band, stopping just above the fingers. The USB-C (west) and microSD (east) windows, above the recess line. Guide collars for the two button plungers. Light-pipe holes (1.6 mm) over the three LEDs. The cell's lead slot over its pads. Bosses at the six holes: M2 pilots at the two above the recess (the top corners), locating pins at the four inside it, through the board and 1 mm into the back's wall. | Turned over, standing on the battery bay's rim (z 10.7, 5.5 mm above the roof): supports under the roof beside the bay and under the side windows |
| **lid** | Closes the battery bay, with a locating lip. Its face has the label recess: 0.4 mm deep, 1.5 mm in from the edges, about 31 x 51 mm. | Face down |
| **plungers** (2) | For the S3 reset and BOOT buttons. A 2.2 mm stem through a guide collar on the roof. A 4 mm flange under the roof keeps each one captive: fit them from inside before the board goes in. The top stands 0.6 mm above the collar, beside the battery bay's wall: press with a fingertip or nail, which also keeps them from being pressed by accident. | Standing on the stem's foot; the flange's 0.9 mm overhang needs no support |
| **back** | The whole back. Inside the recess, a 1.7 mm wall right behind the board, down to the insertion edge (the tab's width below the front's band): board and wall together are 2.5 mm, what makes the slot's contacts press, as on the rig that passed the link test. Above the line, outside the Pocket, 2.7 mm, from 66 mm up (1 mm above the Pocket's top at 65 mm): two M2 counterbored holes, and 1.3 mm pockets under the USB-C's legs (about 1 mm proud) and the microSD's pegs. Blind holes for the front's four locating pins. | Inside down: the inside is one flat face (outside down would leave the 1.7 mm wall 1 mm off the bed) |

![front, outside and inside](shell-front.png)

**Fasteners:** 2x M2 x 6 pan head, from the back through the board into the front's bosses at the
two top holes, the only holes above the recess line (USB-C and the microSD took the top corners'
old room, so the holes sit above them, just below the antenna band). The pilots are 1.7 mm for
self-tapping; open them to 3.2 mm for M2 heat-set inserts. In the recess the front's four
locating pins go through the board into the back's wall: they hold the two in line, and a drop
of CA on each keeps the wall on without the screws' help. No screw goes in the recess: the wall
there is only 1.7 mm, and its outside slides on the Pocket.

![lid label recess and plungers](shell-parts.png)

**Light pipes (not printed):** each LED is 3.6 mm under the 0.8 mm roof, so a pipe is about 4.4 mm
long. Options:
- **1.5 mm clear acrylic rod or end-glow optical fibre:** cut to 4.5 mm, pushed through the hole
  to just above the LED, held with a drop of CA or UV glue.
- **Off-the-shelf press-fit light pipes:** Bivar, Dialight or Lumex round PC / acrylic pipes. Set
  `led_d` to the part's barrel.
- **Clear UV resin or epoxy:** fill each hole flush from outside.
- **Translucent filament:** print the front in it and leave a 0.4 mm skin over each hole.

**Overall thickness:** board 0.8 + the parts' roof 4.4 + cell 5.0 + 0.5 + lid 1.2 = about 12 mm
over the battery, from the board's back. The back adds 1.7 mm in the recess and 2.7 mm above it.

**Draft:**
- The recess numbers in `board-anchors.scad` are measured on one Pocket with a printed rig
  (../README.md, "Measured on a Pocket"). Print a blank front and back and fit them in a Pocket
  before ordering boards: it must seat fully, clear the voltage switch, and the contacts must press.
- Still to come:
  - snap fits in place of screws, if wanted;
  - rounding.

## Inputs

All of these are generated: run `tools/gen_pcb.py`, then `tools/export_fab.py`.

| File | What |
|---|---|
| `case/board-anchors.json`, `case/board-anchors.scad` | Board outline, thickness, the six holes, the cell's place on its shelf (`cell`, `shelf_z`) and its lead pads, the USB-C and microSD mouths, buttons, LEDs, antenna, and the recess lines (`slot_y`, `lip_y`). KiCad frame: mm, y down, front = the component side. |
| `exports/FujiNet-Pocket-Rev0.step` | The board with every part and a 30 x 50 x 4 mm stand-in for the cell at shelf height, for the CAD the shell is drawn in. |

## The board in the Pocket

- **Board:** 51.4 x 92 mm, 0.8 mm thick.
  - Bottom 8.6 mm: the Game Boy-style tab, 49.2 mm wide, with the 32 fingers.
  - 65 mm, measured from the insertion edge, goes into the Pocket's cartridge recess (`slot_y`,
    measured on a Pocket: ../README.md, "Measured on a Pocket"). The top 27 mm stand clear.
- **Back** (the flat side): it does **not** lie against the Pocket. The back piece's wall,
  `back_wall` = 1.7 mm, is behind it in the recess: board and wall together, about 2.5 mm, are what
  makes the contacts press (the rig: 0.85 mm board + 1.7 mm wall).
  - Nothing is placed on the back anywhere.
  - Above the recess, the USB-C's four shell legs and the microSD's two locating pegs come
    through the back, about 1 mm proud: `back_reliefs` in the anchors, pockets in the back.
- **Front** (the component side, the fingers' side): in the recess it faces the open side.
  - The Pocket's lip covers it below 15 mm from the insertion edge (`lip_y`; measured at about
    10 mm, 15 kept). Only low parts go there: SOT-23-5 (1.45 mm), 0603s, flat pads.
  - Above `lip_y` the front is open. The parts are 3.3 mm at most (ESP32-S3 module 3.1 mm, USB-C
    3.2 mm).

## The battery shelf

- The cell (a protected 1S LiPo up to 30 x 50 x 5 mm, e.g. a 403050 or 503050) rides over the
  components on a shelf in the shell.
  - It lies over the board at `cell` (x 88..118, y 79..129).
  - The shelf's top face is `shelf_z` = 4.4 mm above the board: the tallest parts under it plus
    0.4 mm clearance, plus a 0.8 mm shelf.
  - It is clear of the antenna band (the top 7 mm) and of the two buttons.
- Its leads come down from its lower end, where a pouch's protection board is, to the two pads at
  `cell_leads`, just above the lip: `+` 3 mm east, `-` 3 mm west. Leave a channel for them.
- **Thickness:** from the board's back, about 0.8 (board) + 4.4 (shelf) + 5.0 (cell) + 0.5
  (swelling room) + the front wall, about 11-12 mm over the cell.
  - Below `lip_y` the shell keeps to a GB cartridge's profile.
- **Hold the cell, don't pot it:** LiPo pouches swell with age. Use foam tape on the shelf and
  about 0.5 mm of room over the cell. The shelf must not press on the parts under it.

## Must

1. **Voltage switch:** the lower corner over the Pocket's voltage switch must be **GBA-shaped**,
   so the switch is never pressed and the slot stays at 3.3 V. A GB/GBC corner puts the slot at
   5 V. Cut it 0.5-1 mm deeper and wider than a GBA cart's. On that side the board keeps the
   tab's width for 10 mm above the tab base (`switch_notch`; a Pocket needs 10 mm from the case's bottom edge, so it has margin), so the corner has
   room. Print a
   blank first and check that it seats fully and clears the switch.
2. **Antenna:** keep the top 7 mm (the module's antenna, flush with the top edge) under plastic
   only: no metal, no screws, no ink or paint with metal in it, and a thin wall. The cell stops
   below it.
3. **Openings:**
   - USB-C, west side, plug in from the west, above `slot_y`;
   - microSD, east side, card in from the east, under the shelf's edge, above `slot_y`;
   - the two buttons (S3 reset, S3 BOOT), by plungers or pin holes, west of the shelf;
   - the three LEDs on the west edge (WiFi, bus, charge), by light pipes or thin windows.
4. **Holes:** six holes (2.2 mm), with 3 mm around each kept free of parts:
   - two M2 screw holes by the top corners, below the antenna band and above the connectors: the
     only holes above `slot_y`;
   - four inside the recess, for locating pins.

   Use them for screws into heat-set inserts, or for locating pins when molding around the board.
   The shelf can stand on bosses over them. Inside the recess the back's 1.7 mm wall has no room
   for screw heads: the holes there are for locating pins.

## Watch

- **The back in the recess:** the 1.7 mm wall's outside must slide on the Pocket without
  catching, and board plus wall (2.5 mm) must seat with the contacts pressing.
- **Shoulder buttons:** the shell is no wider than a GB cartridge (57 mm) where it stands
  between them.
