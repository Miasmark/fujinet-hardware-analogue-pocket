"""Component placement for gen_pcb.py: design.py key -> (x, y, rot).  KiCad frame, top view of
the component side (F.Cu), y down, rotation CCW; mm.

Board (gen_pcb.py): body x 74.3..125.7 from the top edge Y0 = 58 down to the tab base 141.4; the
49.2 mm tab below with the 32 fingers; insertion edge y = 150 (a 92 mm board).  The Pocket's shell
top is at SLOT_Y = 85, measured on a Pocket: 65 mm from the insertion edge to its full height, its
side walls included (2026-12-24 gave 64 to where the recess starts; 65 since).  Below that
line the board is in the Pocket's cartridge recess with the shell's 1.7 mm back wall behind it
(the board does not lie against the Pocket), and the component side (the fingers' side) faces the
recess's open side, covered by the Pocket's lip below LIP_Y = 135: there only low parts go.

Fingers (x = 100 + make_edge_fp.pin_x): pin 1 CART_VCC 76.6, pin 5 POCKET_TX 82.75, pin 31
POCKET_RX 121.75, pin 32 GND 123.4.

Why 92 mm: USB-C and the microSD open to the sides, so their mouths must be above SLOT_Y and below
the antenna band (the module's keep-out ends 6.75 mm below its centre, 6.25 mm from the top edge).
A USB-C plug's overmold is up to 12.35 mm wide and the shell's microSD window 12.4 mm, which an 89 mm
board would just fit (17.45 mm between the band and the line); but the TF-015's courtyard is 17.5 mm
across, so the two top screw holes (above the connectors, by the top corners) need about 91.4 mm.

Regions:
  above SLOT_Y      the ESP32-S3 top centre, antenna flush with the top edge over its keep-out band
                    (no copper, holes or parts across the whole width there); the two top screw
                    holes at the corners just below it; USB-C on the west edge (plug in from the
                    west) with its ESD and CC beside it, the S3's decoupling between them and the
                    module; the microSD on the east edge (card in from the east)
  in the recess,    the reset / boot buttons and the three LEDs on the west edge (they face the
  upper part        Pocket's open back); under the module, west to east: the charger and power
                    path, the TPS63001 and its inductor, the CP2102N and auto-program, the
                    microSD's pull-ups
  in the recess,    the RX chain over pin 5 (west), the TX chain over pin 31 (east), the bring-up
  lower part        pads between them, the battery's lead pads, four locating-pin holes
  the cell          rides on a shelf in the shell over the parts (gen_pcb.CELL), clear of the
                    antenna band and the buttons; its leads come down to J_BAT above the lip
  back (B side)     nothing: the shell's back wall covers it
The shell's holes (gen_pcb.HOLES) keep 3 mm rings clear of parts.
"""

SLOT_Y = 85.0
LIP_Y = 135.0


def do_placement(place, fiducials):
    # ---- in the recess, lower part ---------------------------------------------------
    # RX: pin 5 (x 82.75) -> R_RXIN -> RXB_IN (100k down) -> U_RXBUF -> LINK_RX up the west side
    place('R_RXIN', 82.75, 138.0, 90)
    place('R_RXPD', 86.0, 134.0, 90)
    place('U_RXBUF', 90.0, 130.0, 0)
    place('C_RXBUF', 90.0, 125.5, 0)
    # TX: LINK_TX -> (100k down) U_TXBUF on CART_VCC -> R_TXOUT -> pin 31 (x 121.75)
    place('R_TXOUT', 121.75, 138.0, 90)
    place('U_TXBUF', 112.0, 130.0, 0)
    place('R_TXPD', 107.5, 130.0, 90)
    place('C_TXBUF', 112.0, 125.5, 0)
    # bring-up pads: the link, the cart rail, the rails, ground (bench only: in the recess)
    place('TP_PTX', 86.0, 138.5, 0)
    place('TP_PRX', 117.5, 138.5, 0)
    place('TP_CVCC', 80.0, 122.0, 0)
    place('TP_GNDE', 100.0, 138.5, 0)
    place('TP_VBAT', 96.0, 122.0, 0)
    place('TP_3V3', 104.0, 122.0, 0)

    # ---- above the line: the module, USB-C (west), the microSD (east) ---------------
    place('U_S3', 100.0, 71, 0)            # antenna end at the top edge (courtyard top Y0 + 0.15)
    place('C_S3BULK', 88.9, 67, 90)        # by 3V3 (pad 2) and EN (pad 3), below the antenna band
    place('C_S3', 88.9, 70.3, 90)
    place('R_EN', 88.9, 73.4, 90)
    place('C_EN', 88.9, 76.5, 90)
    # USB-C on the west edge (plug in from the west): its mouth and a plug's 12.35 mm overmold
    # (69.3..81.7) between the band and SLOT_Y; ESD and CC in a column beside its pins
    place('J_USB', 77.5, 75.5, 270)
    place('D_ESDV', 85.4, 71.1, 90)
    place('D_ESDP', 85.4, 73.6, 90)
    place('D_ESDM', 85.4, 76.1, 90)
    place('R_CC1', 85.4, 79.1, 90)
    place('R_CC2', 85.4, 82.3, 90)
    place('C_VBUS', 86.6, 66.7, 90)
    place('C_VBUSHF', 84.4, 66.7, 90)
    # microSD on the east edge (card in from the east): the card window (71.8..84.2) above SLOT_Y
    place('J_SD', 116.3, 78, 90)

    # ---- in the recess, west: the buttons and LEDs face the Pocket's open back ------------
    place('SW_S3EN', 83.65, 88.55, 90)
    place('SW_S3BOOT', 83.65, 96.15, 90)
    # LEDs down the west edge (light pipes in the shell): WiFi, bus, charge
    place('D_LWIFI', 77.3, 88.0, 90)
    place('R_LWIFI', 79.3, 88.0, 90)
    place('D_LBUS', 77.3, 93.0, 90)
    place('R_LBUS', 79.3, 93.0, 90)
    place('D_CHG', 77.3, 98.0, 90)
    place('R_CHGLED', 79.3, 98.0, 90)

    # ---- the microSD's pull-ups and card detect ---------------------------------------
    place('RN_SD', 112.0, 90.5, 0)
    place('R_SDCD', 115.6, 90.5, 90)
    place('C_SD', 117.8, 90.5, 90)

    # ---- charger, power path, enable ----------------------------------------------
    place('U_CHG', 90.4, 90.0, 0)
    place('C_CHGIN', 88.0, 93.6, 0)
    place('C_CHGOUT', 92.8, 93.6, 0)
    place('R_PROG', 90.4, 95.8, 0)
    place('D_VBUS', 90.5, 99.6, 0)
    place('Q_BAT', 89.0, 104.0, 0)
    place('R_VBPD', 92.4, 104.0, 90)
    place('D_EN', 96.0, 104.0, 0)
    place('R_ENPD', 99.4, 104.0, 90)
    place('TP_VSYS', 96.5, 97.4, 0)         # by the regulator (VSYS is short)

    # ---- the TPS63001 (datasheet layout: the inductor straight across L1 / L2 on the IC's west
    # side, the input capacitor by VIN, the output capacitors by VOUT, VINA's on the east) ----
    place('U_REG', 101.0, 92.0, 0)
    place('L_REG', 96.7, 92.0, 90)
    place('C_REGIN', 100.6, 95.4, 0)
    place('C_VINA', 105.6, 92.775, 270)    # pad 1 (VSYS) level with VINA (pin 8)
    place('C_REGOUT1', 100.6, 88.6, 0)
    place('C_REGOUT2', 104.6, 88.8, 0)

    # ---- the CP2102N and auto-program -------------------------------------------------
    place('U_UART', 111.0, 99.5, 0)
    place('C_UART', 106.6, 102.8, 90)        # by VDD / VREGIN (pins 6, 7), clear of the USB pins (4, 5) and the north pins
    place('C_UARTBULK', 114.9, 102.0, 90)
    place('R_CPRST', 115.6, 94.8, 90)
    place('R_VBSH', 104.2, 103.6, 90)
    place('R_VBSL', 102.0, 103.6, 90)
    place('U_AUTOPROG', 111.0, 105.6, 0)

    # ---- the cell's leads -------------------------------------------------------------
    # the cell rides on the shell's shelf over the parts (gen_pcb.CELL: x 88..118, y 79..129); its
    # leads come down from its lower end to these pads, above the lip (pad 1 + at x 103, - at x 97)
    place('J_BAT', 100.0, 131.5, 0)

    # ---- the edge -------------------------------------------------------------------
    place('J_EDGE', 100.0, 146.0, 0)        # insertion edge at local y +4.0 -> board y 150

    fiducials += [('FID1', 76.2, 120.0), ('FID2', 123.8, 120.0), ('FID3', 100.0, 128.0)]
