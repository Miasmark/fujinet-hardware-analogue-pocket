# FujiNet Pocket Rev0: board check (2026-12-31)

**Ready for your own checks, not for ordering yet.** The copper, the order files and the rules
pass, the USB data lines' ESD diodes are now low-capacitance parts, R16 is 1k, and every part has
an LCSC code (in stock at JLC, per the owner). A polarity error in JLC's placement file for the red
LEDs was found and fixed (finding 8). The inductor, the microSD card detect, the switch pairing
and the SS34 leakage are checked against their data sheets (findings 2, 6, 7). Before boards are
ordered: nothing from the files; the owner has looked at JLC's placement preview (finding 9).
A printed blank shell is deferred (no printer for now); the real-size paper print and the ten
clearances fit.

The board checked: 51.4 x 92 mm, 0.8 mm, 4 layers, as `tools/build_all.sh` (LAYOUT=1) generates it
from commit 8ff150b plus this check's additions (teardrops, the JLC placement file, the back
silkscreen's 1 / 32, the bench sheet). KiCad 10.0.9; file format not upgraded by hand.

## The checks

| # | Check | Result |
|---|---|---|
| 1 | Netlist against the intended circuit, written separately from the data sheets (below) | 64 parts, 273 pins, 113 nets. No single-pin net; 72 pins unconnected on purpose (28 unused cartridge pins, SBU1/2, 2 buffer NC, 22 S3 GPIOs incl. the octal-PSRAM IO35-37 and the IO3/45/46 straps, 16 CP2102N GPIO/status pins) |
| 1 | ERC (all severities) | 0 |
| 1 | Pin map: `firmware/pocket.h`, openFPGA-7800 `docs/FUJINET_POCKET_DEVICE.md` | match (pin 5 = core TX -> IO17 UART1 RX; IO18 -> pin 31 = core RX; 32 GND; 1 sense only). UART1 RX / TX swapped in a copy: `check_pins.py` fails, as it should |
| 1 | Undriven nets (Pocket off, USB in; S3 in reset / bootloader; cell flat; USB absent) | each has a defined level: RXB_IN, LINK_TX, PWR_EN 100k down; EN 10k up; IO0 internal up; SD lines 10k up; Q1's gate via R16; CART_VCC floats with the Pocket off and feeds only U2 (Ioff) and D8's anode. See finding 2 for VBUS with the cell only |
| 1 | Straps and dual-purpose pins | IO0 (BOOT button), IO3/45/46 unconnected (defaults: 3.3 V flash), IO35-37 unused (PSRAM); IO39-42 (JTAG pins) used for the microSD: free with USB-JTAG, the default |
| 1 | Wrong plug | USB-C is reversible. The cartridge only goes in one way inside the shell; a bare board flipped would put the Pocket's 3.3 V onto GND through U2's protection diode and press the voltage switch: never insert a bare board. The cell has no reverse-polarity protection (sheet: meter J4 before soldering) |
| 2 | Footprints against JLC's (EasyEDA) footprint for the same LCSC part, pad by pad | every part number matched, RMS 0.00-0.20 mm (0603/0805, LEDs, SOD-523, SMA, SOT-23, SOT-23-5, SC-70-6, 4x0603 array, 4x4 inductor, TF-015 13 pads, USB-C 8, ESP32-S3 41, QFN-28 29, VSON-10 11). TS-1187A: same geometry, different numbering (see finding 6). Two-pad polarised parts compared by their cathode marks, not pad numbers (finding 8) |
| 2 | Sizes the layout assumes about the Pocket | measured on a Pocket against `case/FujiNet-Pocket-Fit.pdf` (2026-12-31): all ten clearances look right |
| 3 | Planes (zones filled, from the Gerbers) | In1 GND one island, In2 +3V3 one island, no merged slots; signals on F/B have the GND plane under them |
| 3 | Supplies: narrowest track, vias | VBUS 0.30-0.40 mm, 6 vias; VSYS 0.30 mm, 43 mm, no vias (70 mOhm by calculation, 42 mV at 0.6 A); VBAT 0.50 mm; CART_VCC 0.40 mm; +3V3 plane plus 23 vias; GND plane plus 248 vias |
| 3 | Decoupling, pin to capacitor (straight line) | 2.4-5 mm, ground via within 0.9-1.2 mm of each capacitor's ground pad. C6 (microSD supply) is 14 mm from the socket's VDD pin, over the +3V3 plane (finding 5) |
| 3 | TPS63001 | L1 3.1 mm to L1 / L2 pins, both input and output capacitors 2.4 mm, PGND 3.9 mm; FB tied to VOUT inside the pre-route (fixed 3.3 V part); switch nodes 3.3 mm, no vias |
| 3 | Vias in pads | only the ground vias in the QFN and VSON exposed pads (intended) |
| 4 | Teardrops | 138 added (F.Cu 78, B.Cu 60) by `tools/teardrops.py`; none where the via is in its own net's pour (52) or there was no room at full clearance (19). Tracks, vias and pads unchanged (1,143 items compared); DRC still 0 |
| 5 | Rules against JLCPCB (4-layer: 0.09 mm track and gap, 0.2 mm via hole, 0.45 mm via) | the board's are 0.15 mm, 0.15 mm, 0.2 / 0.45 mm (the via at JLC's stated minimum) |
| 5 | DRC, zones refilled, schematic parity | 0 errors, 0 unconnected, 0 parity. Warnings: 2 x silkscreen of J2 past the board edge (the fab clips it), 2 x dangling via (the UART0 escapes' B.Cu side, their lines finished on F.Cu) |
| 5 | Room for the plugs | the fit drawing: USB-C plug 3.3 mm, microSD window 0.8 mm clear of the Pocket's 65 mm top |
| 6 | Order package | 4 copper, 2 mask, 2 paste, 2 silk, outline, PTH (325 vias, 12 module vias, 4 USB-C slots) and NPTH (6 x 2.2 shell holes, microSD and USB-C pegs), drill maps, job file |
| 6 | Copper traced from the Gerbers against the schematic | 292 pads on 113 nets: 0 shorts, 0 opens, every pad on copper (`checks/gtrace.py`; layers rasterised at 40 px/mm and joined at the drill hits). In a copy, one track cut and one short added: both caught |
| 6 | Rebuilt from the saved project | all 16 Gerber / drill files and the position file identical apart from dates |
| 7 | Against the 82 mm board (13d9188) | meant to change: the outline, SLOT_Y, the connectors' and buttons' places, thickness, holes, the shell. The schematic is unchanged: no pad changes net; the only footprint change is the edge's description. Every net's copper changed (re-placed and re-routed) |
| 8 | Silkscreen | revision on the front ("FujiNet Pocket Rev0"); 1 / 32 at the fingers on both faces now; no text over pads (`fix_silk`, 0 left). References hidden for lack of room: J1, R8, U7 |
| 9 | Stock and price (LCSC, 2026-12-31) | see finding 3. 1-off prices: ESP32-S3-WROOM-1-N16R8 $5.63, CP2102N $1.80, USB-C $0.19, TF-015 $0.13 |
| 9 | JLC placement | `exports/FujiNet-Pocket-Rev0-cpl-jlc.csv` (`tools/jlc_cpl.py`): rotations +180 for the SOT-23s, the 74LVC1G34s and UMH3N, +270 for the array and the MCP73831; centre offsets for USB-C (1.57 mm) and the module (3.63 mm). Diodes and LEDs matched by cathode (finding 8); 55 parts, none left out |
| 10 | Edge | fingers end 1.0 mm (pins 1, 32) and 1.5 mm from the insertion edge; no inner copper or vias in the tab. A 30 or 45 degree bevel takes 0.4-0.7 mm at 0.8 mm (calculation): fine. 20 degrees (about 1.1 mm) would reach pins 1 and 32: do not choose it |
| 10 | 5 V on the cart rail | only if the voltage switch were pressed (the shell prevents it): U2 (LVC, 5.5 V max) survives but its input threshold rises above the S3's 3.3 V, U1's input is 5 V tolerant, the regulator's EN (7 V max) is fine |
| 11 | Real-size sheet | `docs/check-before-ordering.pdf`: outline, fingers, connectors, holes, the Pocket's lines, a 50 mm bar, what to meter, first power-up |

## Findings

1. **USB D+ / D- ESD: done.** D3 and D4 were ESD5Z5.0T1G, 80 pF max each (onsemi's table, 0 V,
   1 MHz), more than full-speed USB's 50 pF load. They are now TI TPD1E10B06DYAR (LCSC C3712135,
   17,745 in stock at $0.157 on 2026-12-31): bidirectional, 12 pF typical, 14 V clamp, in the same
   SOD-523 footprint and pads. Rebuilt: pads, mask, paste, silkscreen and drills unchanged; the
   re-route moved a few track segments away from the diodes; ERC 0, DRC 0 / 0 / 0, check_pins
   pass, copper re-traced from the new Gerbers: 0 shorts, 0 opens. JLC's footprint for it matches
   KiCad's at 0 degrees (pads at +-0.75 against +-0.70 mm). D5 on VBUS stays ESD5Z5.0T1G.
   Alternatives looked at: ST USBLC6-2SC6 (C7519, about 3 pF, SOT-23-6: would need the hand route
   redone) and ElecSuper's TPD1E10B06DYAR(ES) clone (C46970792, 4.5 pF, 5,360 in stock).
2. **D7 (SS34) leaks back into the VBUS node with only the cell connected: R16 now 1k.** R16 held
   that node down with 4.7k, and D8 carries it to PWR_EN. By calculation, hot, the SS34's leakage
   could bring PWR_EN near the TPS63001's 0.4 V low limit through 4.7k (85 uA is enough), so the
   device could half-wake on its cell. R16 is now 1k (0603WAF1001T5E, C21190): it takes 0.4 mA to
   reach 0.4 V. Cost: about 5 mA (26 mW in the 0603, rated 100 mW) from USB while plugged in. The
   P-FET's gate still sees VBUS with USB in and 0 V without. Against the SS34's data sheet (MDD,
   fig. 2, typical, at about 10 % of rated voltage, i.e. the cell's 4.2 V): 1.5 uA at 25 C, 90 uA at
   75 C, 500 uA at 100 C. Through 1k that is 1.5 mV, 90 mV and 0.5 V on VBUS, and PWR_EN sits a
   BAT54 drop below it: under the 0.4 V EN limit to about 90 C junction, where 4.7k reached it near
   75 C. The diode idles at the Pocket's temperature, so this is margin, not a likely case; the
   data sheet's maxima are only given at the rated 40 V. Measure on the first board (sheet,
   power-up step 5).
3. **Parts: settled.** The owner chose the missing codes (2026-12-31): D1 KT-0603G C12624, L1
   SWPA4030S1R5NT C42100, U1 / U2 SN74LVC1G34DBVR C840096, U6 MCP73831T-2ACI/OT C424093, U7
   TPS63001DRCR C28060. Each checked against LCSC's record (maker, MPN, package; C42100 from
   EasyEDA's, LCSC's page returned nothing) and its JLC footprint against KiCad's. Stock: the owner
   sees the ESP32-S3-WROOM-1-N16R8 (over 25k) and both Samsung capacitors (millions) in stock at JLC;
   LCSC's product API still read 0 for those three, so its figure is not JLC's.
4. **Silkscreen:** R8, U7 and J1 have no reference on the board (no room); J2's outline runs past
   the edge (clipped by the fab).
5. **C6 (microSD supply, 10 uF)** sits 14 mm from the socket's VDD pin. It works through the +3V3
   plane; nearer the socket would be better at the next revision.
6. **TS-1187A pairing: checked.** XKB's drawing (TS-1187A-X-X-X, via LCSC C318884) joins A-B (the
   top pair) and C-D (the bottom pair), with the contact between them; the footprint pairs the top
   pads (1) and the bottom pads (2), and its pads match XKB's layout (6.0 x 3.75 mm centres,
   1.0 x 0.75 mm pads). The meter check on the first board stays on the sheet.
7. **Checked from the data sheets (2026-12-31):**
   - Inductor: SWPA4030S1R5NT saturates at 4.84 A (Sunlord SWPA series, 30 % drop) and carries
     3.34 A for its heat rating; the TPS63001's switch limit is 1.6-2.0 A (TI). Boost peak (TI's
     equation 4) at 0.6 A out from 2.5 V with L at its -30 % (1.05 uH) and 1.25 MHz: about 1.1 A.
     TI's typical circuit shows 2.2 uH; 1.5 uH gives more ripple (about 0.46 A peak to peak in
     that case), still well inside both limits.
   - microSD card detect: SOFNG's TF-015 drawing shows the switch open with the card out and
     closed (Cd to G, the grounded shell) with it in. With R6's 10k pull-up, IO42 reads low with
     a card in, which is fujinet-firmware's default (fnSystem.cpp, no CARD_DETECT_HIGH); the RS232
     build on an S3 enables it because PIN_BUTTON_C is defined. `pocket.h` now sets
     PIN_CARD_DETECT (and _FIX) to IO42, and `check_pins.py` holds it there and fails if
     CARD_DETECT_HIGH appears (tried in a copy: caught). Ejecting a card reboots the S3, as on
     every FujiNet. Confirm with a card on the first board.
8. **JLC placement, red LEDs: fixed.** JLC's footprint for KT-0603R (C2286) has its cathode on pad 2
   (its symbol's K is pin 2; the footprint's "-" mark and chamfered silk corner are at that end).
   KiCad's LED has it on pad 1, at the same end. The board check matched the pads by number and
   gave +180 degrees, which would have placed D2 and D6 backwards; matched by cathode it is 0.
   `tools/jlc_cpl.py` now says so. The other polarised two-pad parts (KT-0603G, SS34, ESD5Z) have
   the cathode on pad 1 in both libraries; TPD1E10B06 is bidirectional. Look at the LEDs and
   diodes in JLC's preview all the same.
9. **Placement preview:** JLC's placement preview (the owner's screenshot, 2026-12-31) checked part by part: every pin-1 mark
   (U1-U7, Q1, D8, the module) on KiCad's pad 1; the LEDs' "+" at the top (anode; cathode, pad 1, at
   the bottom), D5's cathode at the bottom, D7's "-" on the left (pad 1); D3/D4 bidirectional; the
   switches, inductor, array and microSD on their pads. The USB-C sits about 1 mm past the west edge
   in both JLC's and KiCad's renders (its mouth at the edge, by design); its pins on the pads want a
   zoomed look in the preview.
10. **Part types merged for JLC's standard assembly** (2026-12-31): every unique part costs a
    $1.55 feeder loading fee there, basic or extended (31 types: $48.05 in the owner's quote).
    Five fewer, with no footprint or layout change: C5 (EN delay) and C7 (VBUS) 1 uF -> 4.7 uF
    (47 ms reset delay; 9.5 uF on VBUS, under USB's 10 uF); C6 (microSD) 10 uF -> 4.7 uF (three
    22 uF on the same rail); the CP2102N's VBUS divider 22k / 47k -> 4.7k / 10k (the same 0.68
    ratio as Silicon Labs' 22.1k / 47.5k); D5 (VBUS ESD) ESD5Z5.0T1G -> TPD1E10B06, as D3 / D4
    (5.5 V working voltage against the ESD5Z's 5.0 V). Then, the owner's choice: D1 (WiFi LED)
    green -> red, as D2 / D6; R1 / R4 (link series at the fingers) 100R -> 1k, the LEDs' value
    (1k with a few pF is nanoseconds at 115,200 baud). 24 types: $10.85 less.

## Left for you

- Fit a printed blank in a Pocket (the fit drawing's ten clearances are measured; the seat, the
  voltage switch and the contacts pressing are not).
- `docs/check-before-ordering.pdf` printed at 100 %: the paper fits as expected (2026-12-31). Lay
  the parts themselves on it when they arrive.
- Zoom in on the USB-C in JLC's preview: its pins on the pads (finding 9). The rest of the preview
  matches the board.
- ERC and DRC once more in KiCad itself.
- On the first board: the meter list and the power-up list on the sheet.

## Not checked

- Footprints against the makers' own drawings (they were compared with JLC's and KiCad's).
- Signal integrity beyond rules (USB is full speed only; no clocks leave the module).
- Thermal behaviour, and anything that needs a real board: every result above is from the files,
  a calculation or a script.
