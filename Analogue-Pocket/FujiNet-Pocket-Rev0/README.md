# FujiNet Pocket Rev0 (draft)

A **FujiNet for the Analogue Pocket's cartridge slot**. On the Pocket the FPGA core is the
cartridge:
- It serves the console's FujiNet mailbox to the running program.
- It sends each request as a FujiBus packet in a SLIP frame at 115,200 baud 8N1, on cartridge
  pin 5, and listens on pin 31.

This board is therefore only the FujiNet half of a FujiNet cartridge: no bus logic, no SRAM, no
console-side microcontroller. It is the same for every Pocket core that speaks this link. The
first is openFPGA-7800 (2.2.7: CONFIG, the network devices and game loading, tested with
fujinet-pc on the link port, and since 2026-12-24 in the cartridge slot this board plugs into:
[The slot link, tested](#the-slot-link-tested-2026-12-24)). An Intellivision core and a 2600 core are scoped to follow.
Cores of the cart's own, a net terminal and a text web browser, are scoped in
[docs/NET_CORES_SCOPING.md](docs/NET_CORES_SCOPING.md).

**Status (2026-11-20): draft, schematic and board.** It is placed and routed, but has not
been ordered, built or run, and has not been fitted to a Pocket. The link it relies on, pins 5
and 31 of the slot, works on a Pocket (2026-12-24, a breakout cart and fujinet-pc).

| Check | Result |
|---|---|
| ERC (all severities) | 0 errors, 0 warnings |
| Netlist parity (kicad-cli netlist vs `tools/design.py`) | 41 / 41 nets |
| `tools/check_pins.py` (the netlist vs `firmware/pocket.h`, plus the link path) | pass |
| DRC, errors, with schematic parity | 0 violations, 0 unconnected, 0 parity |
| DRC warnings | 4: 2 dangling stitch vias, 2 silk near the edge |
| The slot link (pins 5, 31, 32), on a Pocket with a breakout cart | pass (2026-12-24) |
| Shell, fit in a Pocket | draft shell drawn (`case/`), not yet printed or fitted |

`tools/build_all.sh` regenerates the schematic and the checks; `LAYOUT=1 tools/build_all.sh`
also regenerates the board and its outputs. It needs:
- KiCad 10 and Python 3;
- for the board, KiCad's pcbnew Python module (`PCBNEW_PYTHON`, default `/usr/bin/python3`) and
  numpy;
- Freerouting 2.4.1, which needs Java 25 (`JAVA` names the binary).
- The circuit lives in `tools/design.py`.
- The sheet drawings live in `tools/sch_layout.py`.
- The `.kicad_sch` files are output: edit the Python, not them.
- The generator, the drawing toolkit and its checks are FujiNet-7800-Rev0's (`ATARI-7800/`).

## Block diagram

```
Pocket slot ──pin 5──1k────[LVC1G34 on +3V3]──────── UART1 RX (IO17) ┐
            ──pin 31─1k────[LVC1G34 on CART_VCC]──── UART1 TX (IO18) ├ ESP32-S3-WROOM-1-N16R8 ── microSD
            ──pin 1 (CART_VCC) ─┐                                    │   UART0 ── CP2102N ── USB-C
                                └─ BAT54C ─ PWR_EN ─ TPS63001 (3.3 V)┘                         │
                                     VBUS ─┘           ▲ VSYS                                  │
                         LiPo ── AO3401A ──────────────┤                                       │
                          ▲                 SS34 ──────┘◄────────────── VBUS ◄────────────────┘
                          └── MCP73831 (4.20 V, 213 mA) ◄── VBUS
```

## The slot side (sheet 2)

The Pocket's slot is a GB / GBA edge: 32 fingers at 1.5 mm on one face.

| Pin | GBA / GB name | Net | Use |
|---|---|---|---|
| 1 | VCC | CART_VCC | The cart rail: 3.3 V while the Pocket runs with cart power on. The core asks for it (`core.json` `cartridge_adapter` 0). |
| 5 | /CS | POCKET_TX | The core's TX, idle high. |
| 31 | /REQ (GB: VIN) | POCKET_RX | The core's RX. |
| 32 | GND | GND | |
| others | | open | Analogue's template leaves them as they are: bank 0 an output held high, the rest inputs. |

- **Two SN74LVC1G34 buffers, both with Ioff** (partial power-down), so neither side ever feeds the
  other when it is off:
  - **RX buffer:** runs on the device's +3V3.
  - **TX buffer:** runs on the Pocket's own rail (pin 1).
  - The Pocket can be on with the device's cell flat, and the device can be on (charging, flashing)
  with the Pocket off.
- **1k in series at each finger** (the LEDs' value: one part type fewer at JLC).
- **100k pull-downs** hold an unpowered side's line low:
  - The core counts a line only once it has idled high for 1 ms, so a low pin 31 is never heard.
  - The S3 sees a break, not noise.
- **Pin 1 also feeds the enable diode:** about 30 uA.

**Edge geometry** (`tools/make_edge_fp.py`) is re-drawn from Gekkio's GB-CART32K-A (gb-hardware,
CC-BY-4.0):
- pins 2-31 are 1.0 x 5.5 mm;
- pins 1 and 32 are 1.3 x 6.0 mm, so the rail and ground make contact first;
- the tab is 49.2 x 8.6 mm;
- the board is 0.8 mm thick, with the shell's 1.7 mm wall behind it (Gekkio's GB boards are
  1.0 mm; the Pocket's contacts want board and wall together at about 2.5 mm, measured below).

**Checked on a Pocket (2026-12-24):** the fingers and the parts are on the same face, and that face
is toward the Pocket's back, with pin 1 on the left seen from that face. All as drawn here.

### The slot link, tested (2026-12-24)

On a Pocket running openFPGA-7800, with a GBA cartridge breakout board in the slot and an FT2232H
(3.3 V logic, channel B) in this board's place:

| Slot pin | This board | In the test |
|---|---|---|
| 5 | POCKET_TX, to UART1 RX (IO17) | the FT2232H's RXD, through a series resistor |
| 31 | POCKET_RX, from UART1 TX (IO18) | the FT2232H's TXD, through a series resistor |
| 32 | GND | GND |
| 1 | CART_VCC | not connected |

The far end was fujinet-pc's RS232 build (`v1.6-33a532da1`, 115,200 baud), the firmware
personality this board is to run. In order:
1. Loopback, pin 5 to pin 31 through a resistor: `fn_test.a78` passed.
2. fujinet-pc on the adapter: `fn_test.a78` passed.
3. CONFIG mounted hosts and browsed them, and booted Five Card Stud (`fcs.a78`, 32K) from
   `apps.irata.online`. The game then fetched its table list over HTTPS.
4. NetTerm 0.5.0 (openfpga-netterm), Mode FujiNet Modem on the same wiring: dialled a BBS and
   got `CONNECT`, so the modem path works in the slot too.

**What it settles for this board:** the pins, their directions, the idle level, the baud rate and
the protocol, both ways, including a whole game pushed into the core.

**What it does not:** the two LVC1G34 buffers and the 1k series resistors, the TX buffer's supply from
pin 1 and the enable diode (pin 1 was left open), the ESP32-S3 build and `pocket.h`, the battery
and power path, speeds above 115,200, and everything mechanical (below).

### Make your own adapter, without this board

The same link from off-the-shelf parts, with fujinet-pc on a computer as the FujiNet. It is what the
test above used, and it runs every core this board is for. It needs:

- A **GBA cartridge breakout board** that brings out pins 5, 31 and 32. The contacts, and any parts
  on the board, face the Pocket's back.
- A **USB serial adapter with 3.3 V logic**: an FT2232H was used (and an FT232H on the link port). Not
  a 5 V one, and not RS-232 (+-12 V).
- **Two resistors:** about 330 ohm for pin 5, 330 ohm to 1 k for pin 31.
- A **multimeter**.

**Wiring:**

| Slot pin | GBA name | Game Boy name | To the adapter |
|---|---|---|---|
| 5 | /CS | /CS | **RX**, through the resistor (the Pocket sends) |
| 31 | /REQ (IRQ) | VIN | **TX**, through the resistor (the Pocket receives) |
| 32 | GND | GND | **GND** |
| 1 | VCC | VCC | nothing: the adapter is powered by USB |

- **Easy mistakes:** pin 30 (/CS2, or /RST) is right beside pin 31, and /CS2 is not /CS.
- **On an FT2232H or FT232H:** TX is the channel's pin 0 and RX its pin 1 (AD0 and AD1; on an
  FT2232H's channel B, BD0 and BD1).

**Check first:**

1. **The voltage switch.** The slot has a switch at one end that a GB or GBC cartridge presses, and
   that puts the slot at 5 V. The adapter must not touch it. If you make your own board or shell, keep
   the corner on that side GBA-shaped, clear for the first 10 mm up from the case's bottom edge
   (measured on a Pocket), with a little more for safety.
2. **Pin numbers.** With the Pocket off, pin 32 has continuity to the Pocket's ground (the link port's
   metal shell). With the core running, pin 1 reads 3.3 V. If it reads 5 V, stop: the switch is
   pressed.

**Power order.** The adapter's TX idles high and would feed an unpowered Pocket through pin 31. Start
the core first and then plug in the adapter's USB; unplug the USB before turning the Pocket off.

**The FujiNet:** fujinet-firmware's RS232 build for PCs (`./build.sh -p RS232`), with this in its
`fnconfig.ini`:

```
[BOIP]
enabled=0

[Serial]
port=COM9
baud=115200
```

On Linux `port` is `/dev/ttyUSB0` or similar. On Windows, a port above COM9 needs the long form,
`port=\\.\COM11`; plain `COM11` fails with `Failed to open serial port, error: 2`.

**Test it in this order**, with nothing on the link port:

1. **Loopback, no adapter:** one resistor (330 ohm to 1 k) from pin 5 to pin 31, and openFPGA-7800's
   `fn_test.a78`. Expect `REPLY C4 LOOPBACK` and `PORT CART`.
2. **The adapter:** take the loopback resistor off, wire the adapter, start fujinet-pc. The same
   program shows `REPLY 06 ACK`, `RXLEN 00F0` and `PORT CART`.
3. **Use it:** FujiNet's CONFIG on openFPGA-7800 (its `docs/FUJINET_SETUP.md`), or NetTerm in Mode
   FujiNet Modem with Port set to Cartridge.

This is a bench rig: it has no buffers, so the power order matters. This board's two buffers are what
remove that care.

## The FujiNet half (sheets 3 and 4)

FujiNet-7800-Rev0's circuits, unchanged except as noted:
- **ESP32-S3-WROOM-1-N16R8:** with its EN RC, S3_RST and S3_BOOT buttons, and 22 uF bulk.
- **microSD:** TF-015, SPI, with pull-ups.
- **USB-C:** HRO TYPE-C-31-M-12, 5.1k Rd; ESD: TPD1E10B06 (12 pF) on D+, D- and VBUS.
- **CP2102N:** on UART0, with the UMH3N esptool auto-program pair.

Changed:
- **The link:** UART1 on IO17 (RX) and IO18 (TX) replaces the RP2354B's native USB and its
  RUN / BOOTSEL lines.
- **Status LEDs:** two plain LEDs, active low from +3V3, replace the WS2812C, which needs 3.7 V
  or more; this board has no 5 V rail.
  - WiFi: red, IO14.
  - Bus: red, IO16.
  - Both red, one part type at JLC (D1 was green).

## Power (sheet 5)

The device powers itself. The Pocket's cart rail has only been seen to supply about 0.2 W. An
ESP32-S3 on WiFi averages more than that and peaks several times higher (openFPGA-7800
`docs/FUJINET_POCKET_DEVICE.md`, section 5).

- **Cell:** a protected 1S LiPo pouch up to 30 x 50 x 5 mm, for example a 403050 or 503050
  (about 600-1000 mAh). It rides over the components on a shelf in the shell (layout below), with
  its leads soldered to two pads on the board, marked + and -. There is no connector, so there is
  no JST-PH polarity to get wrong.
  - The board has no protection circuit of its own: the cell's is relied on.
  - The cell is bought separately and is not on the BOM.
- **Charger:** MCP73831-2 (4.20 V), 213 mA (R_PROG 4.7k, about 0.5 C for 400 mAh), from USB
  only, with a charge LED.
- **Power path** (Microchip AN1149, as the 7800 board's 5 V OR):
  - USB VBUS goes through an SS34 onto VSYS.
  - The cell goes through an AO3401A, gate on VBUS: on without USB, off with it, so USB runs the
    board while the cell charges.
  - 1k (R16) holds the gate down against the SS34's leakage, which with the cell only would
    otherwise lift VBUS and PWR_EN; it draws about 5 mA from USB while plugged.
- **3.3 V:** a TPS63001 buck-boost, 1.8-5.5 V in. It holds 3.3 V over the cell's whole 3.0-4.2 V
  and through WiFi bursts.
  - PS/SYNC is tied low: power-save mode at light load.
- **Enable:** `PWR_EN = CART_VCC or VBUS` (BAT54C, 100k down).
  - The board runs while the Pocket is on, or while USB is in (charging, flashing).
  - Otherwise the regulator is shut down: no power switch is needed.

## Firmware

`firmware/pocket.h` and `firmware/platformio-fujinet-pocket.ini` are proposed for fujinet-firmware
as `include/pinmap/pocket.h` and `build-platforms/platformio-fujinet-pocket.ini`:
- **The build:** the generic RS232 build (`BUILD_RS232`) on a wired UART, as `rs232_s3.h`.
- **Pin assignments:**
  - **UART1:** the link, on 17 and 18. Defining `PIN_UART1_RX` is what selects the wired UART in
    `lib/bus/rs232/rs232.h`.
  - **SD and UART0:** as `fujiversal-rs232.h`.
  - **LEDs:** on 14 and 16.
  - **Not used:** the modem control lines and keys.cpp's buttons are `GPIO_NUM_NC`.
    `common.h` would otherwise put button C on GPIO14, this board's WiFi LED.

`pinmap.h` also needs its `#include "pinmap/pocket.h"`. Neither file has been compiled yet.


**It is also a modem.** The stock RS232 firmware passes any bytes outside
FujiBus frames to FujiNet's Hayes-style modem: a terminal core on the cart's
pins (NetTerm, Mode FujiNet Modem) dials Telnet BBSs with `ATDT host:port`.
See `docs/NET_CORES_SCOPING.md`, section 2.
## The board

![front](docs/board-top.png) ![back](docs/board-bottom.png)

- **Size and stack:** 51.4 x 92 mm, 0.8 mm thick, 4 layers:
  - F.Cu: signals and a GND pour;
  - In1: GND plane;
  - In2: +3V3 plane;
  - B.Cu: signals and a GND pour.
- **The tab:** the GB / GBA tab with its 32 fingers. The insertion corners are 0.9 mm arcs, as a
  GB cartridge's.
- **The voltage-switch corner:** on the left (pin 1's side, seen from the component side with
  the fingers down), the tab's edge runs straight on up 10 mm past the tab base before the body
  steps out to full width. The shell's GBA-shaped corner there then clears the Pocket's voltage
  switch. The height is `gen_pcb.NOTCH_H`. On a Pocket (2026-12-24) the switch needs 10 mm from the
  case's bottom edge, so this has margin.
- **The Pocket's cartridge recess** (measured on a Pocket, 2026-12-24; both lines drawn on the
  board's Fab layers):
  - **The line:** 65 mm from the insertion edge (`SLOT_Y` = 85), the Pocket's top with its side
    walls. Below it the board is in the recess; the top 27 mm stand clear of the Pocket.
  - **Back:** the board does not lie against the Pocket. The shell's 1.7 mm wall is behind it in
    the recess, down to the insertion edge: board and wall, about 2.5 mm, make the contacts press.
    Nothing is placed on the back.
  - **Front** (the component side, the fingers' side): it faces the recess's open side, covered
    only by the Pocket's lip below 15 mm from the insertion edge (measured at about 10 mm; 15 kept
    as the safer). Only low parts go there: the two link buffers over pins 5 and 31, the bring-up
    pads, the cell's lead pads.
- **Above the line, on the front:**
  - the ESP32-S3 at the top, its antenna flush with the top edge over its keep-out band (no
    copper, holes or parts across the board there; 6.25 mm);
  - USB-C on the west side and the microSD on the east side, between the band and the line:
    they open to the sides, which the recess's walls would block;
  - the two top screw holes, by the corners between the band and the connectors.
- **In the recess, on the front:** the reset and BOOT buttons and the three LEDs down the west
  side (they face the Pocket's open back); below the module, the charger and power path, the
  TPS63001, the CP2102N.
- **Why 92 mm:** a USB-C plug's overmold is up to 12.35 mm wide and the shell's microSD window
  12.4 mm. An 89 mm board gives them 17.45 mm between the band and the line, enough for the two
  connectors alone; but the TF-015's courtyard is 17.5 mm across, so the top screw holes, above
  the connectors by the corners, need about 91.4 mm. At 92 mm the plug's overmold spans y 69.3 to
  81.7 and the card window 71.8 to 84.2, against the line at 85: 3.3 and 0.8 mm clear.
- **The battery, on a shelf in the shell:**
  - the cell lies over the components, on a shelf whose top face is 4.4 mm above the board. The
    tallest parts under it are the module and USB-C, at 3.1-3.2 mm.
  - its place, 30 x 50 mm (x 88..118, y 79..129), is drawn on F.Fab and in the shell anchors. It
    is clear of the antenna band and the two buttons.
  - its leads come down from its lower end to two pads on the component side, just above the lip:
    `+` at the east, `-` at the west.
  - the 3D export shows a 30 x 50 x 4 mm stand-in at that height.
  - nothing is placed on the back, so assembly is single-sided.
- **Six holes** (2.2 mm) for the shell, each kept 3 mm clear of parts:
  - two M2 screw holes by the top corners, below the antenna band, the only holes above the line;
  - four inside the recess, for the front piece's locating pins, which go on into the back's
    wall (`case/README.md`).

  `case/board-anchors.json` and `.scad` carry them for the shell design, with the outline, the
  ports, buttons, LEDs and the cell. `case/README.md` lists what the shell must respect: the
  GBA-shaped corner, the antenna, the openings and the cell's room to swell.
- **Routing:** generated, as for FujiNet-7800-Rev0. The order:
  1. `tools/gen_pcb.py` places the parts from `tools/placement.py` and fans out the planes. It also
     lays four things down by hand, locked:
     - the TPS63001's pins, to its inductor and capacitors as its datasheet shows, and its VIN /
       VINA loop;
     - the USB pair: the USB-C crossover (D- under it on B.Cu, through two 0.45 / 0.2 mm vias),
       on to the ESD diodes, then on B.Cu under the module (nothing else is there but its ground
       vias) and down past the regulator's capacitors to the CP2102N's pins 4 and 5. Since USB-C
       moved above the line this is about 45 mm; the CP2102N is a full-speed device;
     - the UART0 escapes from the module to B.Cu;
     - the GND finger's stub.
  2. Freerouting routes the rest.
  3. The 7800 board's finisher closes what is left; stitching vias tie the GND pours to In1.
  4. `tools/teardrops.py` adds teardrops where tracks meet vias and through-hole pins, keeping the
     full clearance (shortened, slimmed or left out where one does not fit; none inside the
     via's own pour). 138 on this board.
- **Outputs** (`tools/export_fab.py`): `exports/`
  - gerbers and drill;
  - the front position file;
  - `FujiNet-Pocket-Rev0.step` (the board with every model and the cell's stand-in, for the
    shell);
  - the renders in `docs/`.

## Measure with the breakout cart

Each of these is one setting in `tools/gen_pcb.py` (and `tools/placement.py` for the slot line),
then `LAYOUT=1 tools/build_all.sh` re-runs the layout and the shell anchors. All five are now
measured (below) and in the layout.

| # | Measure | In the layout | Setting |
|---|---|---|---|
| 1 | **Voltage switch:** how far above the tab base the left corner must stay at the tab's width | 10 mm; **measured: 10 mm from the case's bottom edge**, so this has margin | `NOTCH_H` |
| 2 | **Seated depth:** how far from the insertion edge the board is in the Pocket's recess | **65 mm (y = 85), measured** | `SLOT_Y` (gen_pcb.py and placement.py) |
| 3 | **Lip:** how far up the component side the Pocket's lip covers (low parts only below) | 15 mm (y = 135); **measured: about 10 mm**, 15 kept as the safer | `LIP_Y` (gen_pcb.py and placement.py) |
| 4 | **Board thickness** the slot wants | **0.8 mm, with the shell's 1.7 mm wall behind it** (the working rig: 0.85 mm + 1.7 mm) | `THICKNESS`, `BACK_WALL`, and the shell |
| 5 | **Pin 1 side:** VCC (pin 1) on the left, seen from the contact side with the fingers down | as Gekkio's footprint; **confirmed** | `make_edge_fp.py` |

### Measured on a Pocket (2026-12-24)

Calipers, on the breakout board in its 3D-printed case, the rig that passed the link test:

| What | Measured | The layout has |
|---|---|---|
| Switch corner, from the case's bottom edge | 10 mm | 18.6 mm from the insertion edge (`NOTCH_H` 10 above the tab base): more than needed, kept |
| The Pocket's lip, from the case's bottom edge | about 10 mm | 15 mm from the insertion edge: kept, the safer figure |
| The Pocket's top, from the case's bottom edge | about 64 mm (10 + 54), about a whole Game Boy cartridge | (first figure; superseded below) |
| The Pocket's top, its full height from the insertion edge, side walls included | about 65 mm | 65 mm (y = 85); the back's 2.7 mm part starts at 66 mm |
| Pin 1 (VCC), seen from the contacts with the fingers down | left | left |
| The fingers and the parts | one face, toward the Pocket's back | the same |
| Board thickness | 0.85 mm | 0.8 mm |
| Case wall behind the board | about 1.7 mm | 1.7 mm, in the recess down to the insertion edge |
| Board and wall together, for the contacts to press properly | about 2.5 mm | 2.5 mm |

The first figure, 64 mm, was to where the recess starts; measured since to the Pocket's full top, side
walls included, it is 65 mm, and the layout follows that.

**What this layout changed for them (2026-12-24):**

1. **The recess line:** `SLOT_Y` = 85 (150 - 65).
2. **USB-C and the microSD** moved up above the line, below the antenna band: USB-C centred at
   y = 75.5, the microSD at y = 78. They open to the sides, so they cannot be in the recess. The
   buttons and LEDs moved down into it, on the west side: they face the Pocket's open back.
3. **A taller board: 92 mm** (82 before), the top edge at y = 58. The connectors alone would fit at
   89 mm (17.45 mm between the band, 6.25 mm deep, and the line, for a 12.35 mm plug overmold and a
   12.4 mm card window), but the two top screw holes then have nowhere to go: they sit above the
   connectors by the corners, and the microSD's 17.5 mm courtyard needs about 91.4 mm for that.
4. **0.8 mm board** (`THICKNESS`), with the shell's 1.7 mm wall behind it in the recess too
   (`BACK_WALL`, `case/`): 2.5 mm together, as the rig.
5. **The shell's fastening:** two M2 screws from the back at the two top holes, the only ones above
   the line; the back is 2.7 mm thick from 66 mm up (1 mm above the Pocket's top, 65 mm), room
   for the counterbores and for pockets under the
   USB-C's legs (about 1 mm proud) and the microSD's pegs. The four holes in the recess take the
   front's locating pins, which go on into blind holes in the wall. No screw in the recess: the
   wall is 1.7 mm and slides on the Pocket.

### After the re-route

**Final pass, after the measurements and the re-route:** clear the DRC warnings left then.
After the 92 mm re-route these are 2 dangling vias (the UART0 escapes', whose lines
the router finished on F.Cu) and 2 segments of the microSD's silkscreen near the east edge. Re-check the
renders and the shell anchors, and fit a printed blank.

## Before ordering boards

The board check of 2026-12-31 is in `docs/BOARD_CHECK.md`; `exports/NOT_FOR_ORDER.txt` lists what is
still open. The bench sheet `docs/check-before-ordering.pdf` (real size) has the meter and first
power-up lists.

1. **Edge:** measured (2026-12-24, above), and the layout follows it: the recess line, the
   connectors, the board's height and thickness, the wall behind it.
2. **Shell:** the ten clearances on the fit drawing (`case/FujiNet-Pocket-Fit.pdf`) were measured
   on a Pocket (2026-12-31) and look right, with the Pocket's top at 65 mm, side walls included.
   The bench sheet `docs/check-before-ordering.pdf`, printed at real size, fits as expected
   (2026-12-31). Still to do: print a blank with the GBA-shaped corner, and check that it seats fully, clears
   the voltage switch and the shoulder buttons, and that board and wall make the contacts press
   (`case/README.md`).
3. **Sourcing:** every part has an LCSC code (`FujiNet-Pocket-Rev0-BOM.csv`); the owner checked
   JLC's stock (2026-12-31).
4. **The inductor's saturation current:** checked (2026-12-31). SWPA4030S1R5NT saturates at 4.84 A
   (Sunlord), the TPS63001's switches limit at 2.0 A max (TI); peak about 1.1 A at 0.6 A out from
   2.5 V.
5. **The microSD card-detect polarity:** checked against SOFNG's drawing (2026-12-31): low = card
   in, the firmware's default; `pocket.h` now sets `PIN_CARD_DETECT` to IO42. Confirm with a card
   on the first board.
6. **The back in the recess:** the shell's 1.7 mm wall covers it and slides on the Pocket; check
   with a printed blank that board and wall together (2.5 mm) seat and make the contacts press,
   and that the wall's outside does not catch. The USB-C's shell legs and the microSD's pegs come
   through the board above the line, into pockets in the back.
7. **Fab review:**
   - the 4-layer, 0.8 mm stack;
   - hard gold on the fingers, with a bevel;
   - the 0.45 / 0.2 mm vias;
   - JLCPCB's placement preview, with `exports/FujiNet-Pocket-Rev0-cpl-jlc.csv`: rotations and centres
     corrected per part number against JLC's own footprints (`tools/jlc_cpl.py`). Looked over
     (2026-12-31): every pin-1 and polarity mark matches (`docs/BOARD_CHECK.md`, finding 9).
8. **Compile `pocket.h`** in fujinet-firmware; offer the pin map upstream once a board has run.
9. **Silkscreen:** the link to github.com/FujiNetWIFI is on the back, as this repository's notice
   requires.

## Files

| Path | What |
|---|---|
| `tools/design.py` | The circuit: every part, value, footprint, MPN, LCSC code and net. |
| `tools/sch_layout.py` | How each sheet is drawn. |
| `tools/gen_sch.py`, `sch_draw.py`, `sexpr.py` | The generator and its checks (FujiNet-7800-Rev0's). |
| `tools/harvest_symbols.py`, `symcache.sexpr` | The stock symbols embedded in the sheets. |
| `tools/make_edge_fp.py` | The slot edge footprint. |
| `tools/make_fp_extra.py` | The cell's lead pads footprint. |
| `tools/make_cell_step.py` | The cell's stand-in 3D model (a 30 x 50 x 4 mm box at shelf height, STEP written by hand). |
| `tools/placement.py`, `tools/gen_pcb.py` | Where every part goes; the board generator (outline, holes, planes, keep-outs, the pre-routes, the shell anchors). |
| `tools/fanout.py`, `route.py`, `finish_route.py`, `drc_fix.py`, `tidy_tracks.py`, `stitch_gnd.py`, `check_vias.py`, `fix_silk.py`, `fill_zones.py`, `set_models.py`, `route_board.sh` | Plane fan-out, Freerouting, the finisher and clean-up (FujiNet-7800-Rev0's). |
| `tools/teardrops.py` | Teardrops on vias and through-hole pins (route_board.sh). |
| `tools/export_fab.py` | Gerbers, drill, positions, STEP, renders. |
| `tools/jlc_cpl.py` | JLC's placement file, rotations and centres corrected per part number. |
| `tools/check_sheet.py` | `docs/check-before-ordering.pdf`: real size, what to meter, first power-up. |
| `docs/BOARD_CHECK.md` | The board check before ordering (2026-12-31). |
| `FujiNet-Pocket-Rev0.kicad_pcb` | The board (generated). |
| `case/` | The draft shell (`FujiNet-Pocket-Shell.scad`, STLs in `case/stl/`), its notes, and the board's anchors for it. |
| `3d/` | The 3D models (FujiNet-7800-Rev0's set, plus the cell's stand-in). |
| `exports/` | The fab and STEP outputs. |
| `tools/check_pins.py` | The netlist against `firmware/pocket.h` and the link path. |
| `tools/bom.py` | `FujiNet-Pocket-Rev0-BOM.csv`. |
| `firmware/` | The proposed fujinet-firmware pin map and build env. |
| `docs/FujiNet-Pocket-Rev0-schematic.pdf` | The schematic. |
| `docs/NET_CORES_SCOPING.md` | Scoping note: other cores for the cart (a net terminal, a text web browser) and why an "update cores" core isn't possible today. |

## Provenance and license

**CERN-OHL-W-2.0**, as FujiNet-7800-Rev0.
- **The FujiNet half, the generators and the drawing toolkit:** `ATARI-7800/FujiNet-7800-Rev0` in
  this repository, and through it SMS / NES Rev0.
- **The slot side, the LEDs and the power sheet:** new.
- **Edge geometry:** Gekkio, gb-hardware GB-CART32K-A, CC-BY-4.0 (measurements re-drawn).
- **The link protocol and pins:** openFPGA-7800 (MIT), `docs/FUJINET_POCKET_DEVICE.md`,
  `src/fpga/core/fujinet_mailbox.sv`.
- **Symbols and footprints:** official KiCad libraries (CC-BY-SA 4.0 with exception), except the
  project's own (the Pocket edge; the TF-015 microSD from FujiNet-7800-Rev0).
