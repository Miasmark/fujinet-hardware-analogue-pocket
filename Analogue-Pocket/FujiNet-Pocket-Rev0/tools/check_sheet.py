#!/usr/bin/env python3
"""docs/check-before-ordering.pdf (and .svg): the board at real size on A4 for the bench, from the
routed board: outline, the 32 fingers (pins 1, 5, 31, 32 named), the USB-C and microSD outlines,
the buttons, the six holes, the Pocket's top (65 mm) and lip lines, a 50 mm ruler to prove the
scale; what to lay on it; the pins to meter on the first board; and a first power-up list.
Print at 100 %.  Needs KiCad's pcbnew; cairosvg for the PDF.  CERN-OHL-W-2.0, FujiNet Pocket Rev0.
"""
import os, sys, datetime
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
import gen_pcb as G

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
b = pcbnew.LoadBoard(os.path.join(PRJ, D.PROJECT + '.kicad_pcb'))
K = D.KEY
mm = lambda v: v / 1e6
out = []
INK, RED, BLUE, GREY = '#111', '#d0021b', '#1f5fbf', '#888'
OX, OY = 20 - G.X0, 28 - G.Y0          # board frame -> sheet (A4 portrait, mm)
P = lambda x, y: (x + OX, y + OY)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text(x, y, s, size=2.4, c=INK, anchor='start', weight='normal'):
    out.append('<text x="%.2f" y="%.2f" font-family="DejaVu Sans, Arial, sans-serif" font-size="%.2f" fill="%s" '
               'text-anchor="%s" font-weight="%s">%s</text>' % (x, y, size, c, anchor, weight, esc(s)))


def line(x0, y0, x1, y1, w=0.25, c=INK, dash=None):
    out.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"%s/>' % (
        x0, y0, x1, y1, c, w, ' stroke-dasharray="%s"' % dash if dash else ''))


def poly(pts, w=0.3, c=INK, fill='none'):
    out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (
        ' '.join('%.2f,%.2f' % P(*p) for p in pts), fill, c, w))


def box(x0, y0, x1, y1, **k):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)


def courtyard(ref):
    fp = b.FindFootprintByReference(ref)
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    return mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())


text(12, 12, 'FujiNet Pocket Rev0: check before ordering (real size)', 4.0, weight='bold')
text(12, 17, 'Print at 100 % on A4 and lay the parts on it. Component side up, fingers down, pin 1 on the left.', 2.3)
poly(G.OUTLINE, 0.35, '#2d6b2d', '#e6f2e3')
for i in range(32):
    x = 100 + G.EG.pin_x(i + 1)
    box(x - 0.5, G.Y1 - 7.0, x + 0.5, G.Y1 - 1.5, w=0.1, c='#b8860b', fill='#f3d27a')
for n, dy in ((1, 3.2), (5, 3.2), (31, 5.8), (32, 3.2)):     # 31 a line lower: 1.5 mm from 32
    x, y = P(100 + G.EG.pin_x(n), G.Y1 + dy)
    text(x, y, str(n), 2.2, INK, 'middle', 'bold')
text(*P(100, G.Y1 + 9.5), 'pin 1 CART_VCC, 5 POCKET_TX (into the board), 31 POCKET_RX (out), 32 GND', 2.0, INK, 'middle')
for hx, hy, hd in G.HOLES:
    cx, cy = P(hx, hy)
    out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fff" stroke="%s" stroke-width="0.25"/>' % (cx, cy, hd / 2, INK))
for key, lab in (('J_USB', 'USB-C (HRO TYPE-C-31-M-12)'), ('J_SD', 'microSD (TF-015)'),
                 ('SW_S3EN', 'RST'), ('SW_S3BOOT', 'BOOT'), ('U_S3', 'ESP32-S3-WROOM-1')):
    x0, y0, x1, y1 = courtyard(K[key])
    box(x0, y0, x1, y1, w=0.3, c=BLUE)
    text(*P((x0 + x1) / 2, y0 - 0.8), lab, 1.8, BLUE, 'middle')
for y, lab, c in ((G.SLOT_Y, 'Pocket top (65 mm)', RED),
                  (G.Y1 - 10, 'Pocket lip, about 10 mm', RED), (G.LIP_Y, 'low parts only below (15 mm)', GREY)):
    line(*P(G.X0 - 4, y), *P(G.X1 + 4, y), 0.3, c, '2,1')
    text(*P(G.X1 + 5, y + 0.8), lab, 1.9, c)
# ruler
rx, ry = 14, 283
for i in range(5):
    out.append('<rect x="%.2f" y="%.2f" width="10" height="2" fill="%s" stroke="%s" stroke-width="0.2"/>' % (
        rx + 10 * i, ry, INK if i % 2 == 0 else '#fff', INK))
text(rx, ry - 1.5, 'this bar must measure 50 mm', 2.2)

TX, TY = 112, 28
def para(title, lines, y):
    text(TX, y, title, 2.8, weight='bold'); y += 4.2
    for ln in lines:
        text(TX, y, ln, 2.05); y += 3.0
    return y + 2.5

y = para('Lay on it', [
    '- A GB or GBA cartridge board: its 32 fingers on these, pin 1 left.',
    '- The USB-C receptacle and a microSD card on their outlines: the',
    '  mouths at the edges, both above the Pocket-top line.',
    '- A TS-1187A switch on RST / BOOT; the ESP32-S3 module.',
    '- The printed shell (case/): fit it to the outline, then to a Pocket.',
], TY)
y = para('Meter on the first board (unpowered)', [
    '- J1 pin 1 - TP1, pin 5 - TP2, pin 31 - TP3 via 100R, pin 32 - TP4: 0 ohm',
    '  (pin 31: 100 ohm, R4).',
    '- Each switch: the two pads on one side (top, bottom) 0 ohm; across',
    '  open; pressed 0 ohm. If a side reads open, the pairing is the other way.',
    '- USB-C CC1, CC2 to GND: 5.1 kohm each (R9, R10).',
    '- microSD card detect (IO42) to GND, with and without a card: note',
    '  which reads 0 ohm (sets PIN_CARD_DETECT in pocket.h).',
    '- J4 + (VBAT) and - (GND) as marked on the silk: check before soldering',
    '  the cell; there is no reverse-polarity protection.',
], y)
y = para('First power-up', [
    '1. Resistance to GND, unpowered: VBUS about 4.4 kohm (R16 4.7k with',
    '   R11+R12 69k; less one way round, through D7); VSYS, VBAT, +3V3:',
    '   none below 100 ohm.',
    '2. USB only (no cell, out of the Pocket), current limit 300 mA: VBUS',
    '   5 V, VSYS about 4.6 V, +3V3 3.30 V +- 3 %, current under 150 mA.',
    '3. Flash over USB (esptool auto-reset via DTR / RTS); the console prints.',
    '4. Cell in, USB in: CHG LED on, charge current about 210 mA.',
    '5. Cell only, out of the Pocket: +3V3 off, PWR_EN under 0.4 V, VBUS',
    '   node under 0.4 V (the SS34\'s leakage into R16), battery drain in uA.',
    '6. In the Pocket, FujiNet core: +3V3 on with the Pocket, off with it;',
    '   TP2 idles at 3.3 V; the core sees the device (the rig\'s link test).',
    '7. microSD: a card mounts; WiFi joins; the LEDs light (low = on).',
], y)
y = para('Warnings', [
    '- Insert and remove the board with the Pocket off.',
    '- Plug USB in before the cell when both are new; unplug it before',
    '  desoldering the cell.',
    '- Never connect the cell reversed.',
], y)
text(TX, 287, 'From FujiNet-Pocket-Rev0.kicad_pcb (tools/check_sheet.py), %s.' % datetime.date.today().isoformat(), 1.9, GREY)

svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" '
       'viewBox="0 0 210 297">\n<rect width="210" height="297" fill="#fff"/>\n' + '\n'.join(out) + '\n</svg>\n')
os.makedirs(os.path.join(PRJ, 'docs'), exist_ok=True)
fn = os.path.join(PRJ, 'docs', 'check-before-ordering')
open(fn + '.svg', 'w').write(svg)
try:
    import cairosvg
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=fn + '.pdf')
    print('check_sheet: docs/check-before-ordering.pdf, .svg')
except ImportError:
    print('check_sheet: docs/check-before-ordering.svg (no cairosvg: no PDF)')
