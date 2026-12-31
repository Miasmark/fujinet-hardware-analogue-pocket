#!/usr/bin/env python3
"""The shell's fit drawing: case/FujiNet-Pocket-Fit.svg and .pdf (A3, front and side views 1:1,
two details 4:1), with the clearances to measure on a Pocket circled and numbered, and a table of
what each should be.  Everything comes from board-anchors.json (tools/gen_pcb.py) and the
parameters at the top of FujiNet-Pocket-Shell.scad, so it follows the layout.

  python3 case/drawing.py          (needs shapely; cairosvg for the PDF)

Print the PDF at 100 % (no "fit to page"): the 50 mm scale bar must measure 50 mm.
CERN-OHL-W-2.0, FujiNet Pocket Rev0.
"""
import json, os, re, sys, datetime
from shapely.geometry import Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, 'board-anchors.json')))
SCAD = open(os.path.join(HERE, 'FujiNet-Pocket-Shell.scad')).read()


def P(name):
    m = re.search(r'^%s\s*=\s*([-\d.]+)\s*;' % re.escape(name), SCAD, re.M)
    return float(m.group(1))


def PV(name):
    m = re.search(r'^%s\s*=\s*\[([-\d.]+),\s*([-\d.]+)\]' % re.escape(name), SCAD, re.M)
    return float(m.group(1)), float(m.group(2))


# ---- the numbers ------------------------------------------------------------------------
pcb_t, back_wall = A['thickness'], A['back_wall']
slot_y, lip_y = A['slot_y'], A['lip_y']
X0, Y0, X1, TAB_Y = A['body']
TX0, _, TX1, Y1 = A['tab']
clr, wall, roof = P('clr'), P('wall'), P('roof')
low_h, low_clr, cover_end = P('low_h'), P('low_clr'), P('cover_end')
swell, bay_clr, bay_wall, lid_t = P('swell'), P('bay_clr'), P('bay_wall'), P('lid_t')
back_top_t, back_end_clr = P('back_top_t'), P('back_end_clr')
usb_win, sd_win = PV('usb_win'), PV('sd_win')
shelf_z, cell_t, cell = A['shelf_top_z'], A['cell_max_thickness'], A['cell_on_shelf']
notch = A['switch_notch']
usb_y, sd_y = A['usb_c_west'][1], A['microsd_east'][1]
LIP_MEASURED = 10.0                 # the Pocket's lip, measured from the case's bottom edge
PLUG_W = 12.35                      # USB-C plug overmold, widest the spec allows
TOP_FULL = 65.0                     # the Pocket's full top, measured from the insertion edge
                                    # (slot_y's 64 is where the recess starts holding the board)
off = clr + wall                    # wall outside the board's edge

z_f = pcb_t                                  # board front (z = 0 at the board's back)
roof_top = pcb_t + shelf_z
low_top = z_f + low_h + low_clr + roof
bay_top = roof_top + cell_t + swell
lid_top = bay_top + lid_t
back_y_end = slot_y - back_end_clr
bay_y0, bay_y1 = cell[1] - bay_clr - bay_wall, cell[3] + bay_clr + bay_wall
sd_lo = sd_y + sd_win[0] / 2                 # the microSD window's lower edge (board y)
plug_lo = usb_y + PLUG_W / 2                 # a USB-C plug's overmold, lower edge
fe = lambda y: Y1 - y                        # board y -> mm from the insertion edge
y_full = Y1 - TOP_FULL                       # the Pocket's full top (board y)

board_poly = Polygon(A['outline'])
shell_front = board_poly.buffer(off, join_style=2).intersection(box(0, 0, 300, cover_end))
shell_back = shell_front.union(board_poly.intersection(box(0, cover_end - 0.01, 300, Y1)))
W_SHELL = X1 - X0 + 2 * off

ITEMS = [   # n, what, design value, how, pass
    (1, 'Pocket top to the microSD window (east)',
     '%.1f mm above the %.0f mm line, %.1f against the full %.0f mm top (window\'s lower edge %.1f mm from the insertion edge)' % (
         fe(sd_lo) - fe(slot_y), fe(slot_y), fe(sd_lo) - TOP_FULL, TOP_FULL, fe(sd_lo)),
     'Seat the blank. Feeler gauge or calipers from the Pocket\'s side wall top (east) to the window\'s lower edge.',
     'A gap of at least 0.3 mm; a card goes in and out (push-push) without touching the Pocket. If the side walls reach %.0f mm, the window is %.1f mm too low: note it.' % (TOP_FULL, TOP_FULL - fe(sd_lo))),
    (2, 'Pocket top to a USB-C plug (west)',
     '%.1f mm to the full %.0f mm top (a %.2f mm overmold\'s lower edge %.1f mm from the insertion edge)' % (
         fe(plug_lo) - TOP_FULL, TOP_FULL, PLUG_W, fe(plug_lo)),
     'Measure your cable\'s overmold width. Seat the blank and plug the cable in.',
     'The plug seats fully; its overmold is clear of the Pocket\'s top and of the shell.'),
    (3, 'The back\'s step above the Pocket top',
     '%.1f mm above the full %.0f mm top (the 2.7 mm back ends %.1f mm from the insertion edge)' % (
         fe(back_y_end) - TOP_FULL, TOP_FULL, fe(back_y_end)),
     'Seat the blank and look along the back: the step must be outside the recess.',
     'The 1.7 mm wall lies flat on the recess floor; the step does not ride on the Pocket\'s top.'),
    (4, 'The stack at the contacts: wall + board',
     '%.1f + %.1f = %.1f mm (the rig: 1.7 + 0.85)' % (back_wall, pcb_t, back_wall + pcb_t),
     'Calipers over the printed wall at the tab, then over wall + a 0.8 mm board (or blank).',
     '%.1f mm +- 0.1; on the bench, the slot\'s contacts press (the rig\'s link test).' % (back_wall + pcb_t)),
    (5, 'Under the Pocket\'s lip: back face to the low band',
     '%.1f mm (wall %.1f + board %.1f + parts %.2f + %.2f + roof %.1f), from %.1f to %.1f mm up' % (
         back_wall + low_top, back_wall, pcb_t, low_h, low_clr, roof, fe(cover_end), fe(lip_y)),
     'Measure the Pocket\'s opening under the lip: recess floor to the lip\'s underside.',
     'The opening is at least %.1f mm (0.3 to slide); the blank goes in without force.' % (back_wall + low_top + 0.3)),
    (6, 'The voltage-switch corner (left, pin 1\'s side)',
     'the shell steps out %.1f mm from the insertion edge (the switch needs 10)' % fe(notch[1]),
     'Seat the blank fully and check the switch; with a board, measure pin 1.',
     'The switch is never pressed: the slot stays at 3.3 V.'),
    (7, 'Width in the recess',
     '%.1f mm over the walls (board %.1f + 2 x %.1f); the tab %.1f' % (W_SHELL, X1 - X0, off, TX1 - TX0),
     'Calipers across the recess, and between the shoulder buttons.',
     'It slides in without force; at most 57 mm where it stands between the shoulder buttons, and they are not pressed.'),
    (8, 'The front band\'s end to the contacts',
     'the band ends %.1f mm from the insertion edge; the fingers run %.1f mm up' % (fe(cover_end), fe(Y1 - 7.0)),
     'Look into the slot: how far up do the contact springs reach?',
     'The springs touch only the fingers (they reach less than %.1f mm up).' % fe(cover_end)),
    (9, 'The battery bay\'s lower end to the lip',
     'the bay ends %.1f mm from the insertion edge, %.1f mm high off the back face; the lip is about %.0f' % (
         fe(bay_y1), back_wall + lid_top, LIP_MEASURED),
     'Seat the blank with the bay and lid on.',
     'No contact between the bay and the lip.'),
    (10, 'How far the shell stands out of the recess',
     '%.1f mm from the back face to the lid' % (back_wall + lid_top),
     'Measure the recess depth (floor to the Pocket\'s back surface) beside the slot.',
     'For the record: nothing on the Pocket touches the bay or the lid.'),
]

# ---- SVG helpers ------------------------------------------------------------------------
out = []
RED, BLUE, GREY, INK = '#d0021b', '#1f5fbf', '#8a8a8a', '#111'


def add(s):
    out.append(s)


def line(x0, y0, x1, y1, w=0.25, c=INK, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    add('<line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="%s" stroke-width="%.2f"%s/>' % (x0, y0, x1, y1, c, w, d))


def poly(pts, w=0.3, c=INK, fill='none', dash=None, closed=True):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    tag = 'polygon' if closed else 'polyline'
    add('<%s points="%s" fill="%s" stroke="%s" stroke-width="%.2f"%s/>' % (
        tag, ' '.join('%.3f,%.3f' % p for p in pts), fill, c, w, d))


def rect(x0, y0, x1, y1, **k):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)


def text(x, y, s, size=2.5, c=INK, anchor='start', weight='normal', rot=0):
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    tr = ' transform="rotate(%g %.3f %.3f)"' % (rot, x, y) if rot else ''
    add('<text x="%.3f" y="%.3f" font-family="DejaVu Sans, Arial, sans-serif" font-size="%.2f" fill="%s" '
        'text-anchor="%s" font-weight="%s"%s>%s</text>' % (x, y, size, c, anchor, weight, tr, s))


def arrow(x, y, ang, c=INK, L=1.6):
    import math
    a = math.radians(ang)
    p1 = (x - L * math.cos(a - 0.3), y - L * math.sin(a - 0.3))
    p2 = (x - L * math.cos(a + 0.3), y - L * math.sin(a + 0.3))
    poly([(x, y), p1, p2], w=0.1, c=c, fill=c)


def vdim(x, ya, yb, label, c=INK, side=1, ext_from=None, size=2.2):
    """vertical dimension at x between ya and yb (sheet), label beside it"""
    line(x, ya, x, yb, 0.18, c)
    arrow(x, ya, -90 if ya < yb else 90, c)
    arrow(x, yb, 90 if ya < yb else -90, c)
    if ext_from is not None:
        for yy in (ya, yb):
            line(ext_from, yy, x + 1.0 * side, yy, 0.12, c)
    text(x + 1.2 * side, (ya + yb) / 2 + 0.8, label, size, c, 'start' if side > 0 else 'end')


def hdim(y, xa, xb, label, c=INK, ext_from=None, size=2.2, above=True):
    line(xa, y, xb, y, 0.18, c)
    arrow(xa, y, 180, c)
    arrow(xb, y, 0, c)
    if ext_from is not None:
        for xx in (xa, xb):
            line(xx, ext_from, xx, y + (-1.0 if above else 1.0), 0.12, c)
    text((xa + xb) / 2, y - 0.8 if above else y + 3.0, label, size, c, 'middle')


def balloon(x, y, r, n, lx=None, ly=None):
    """a red circle round the feature, and its number in a filled disc at (lx, ly)"""
    add('<circle cx="%.3f" cy="%.3f" r="%.2f" fill="none" stroke="%s" stroke-width="0.45"/>' % (x, y, r, RED))
    if lx is None:
        lx, ly = x + r * 0.75 + 2.6, y - r * 0.75 - 2.6
    import math
    d = math.hypot(lx - x, ly - y)
    if d > r + 2.2:
        k0, k1 = r / d, (d - 2.2) / d
        line(x + (lx - x) * k0, y + (ly - y) * k0, x + (lx - x) * k1, y + (ly - y) * k1, 0.3, RED)
    add('<circle cx="%.3f" cy="%.3f" r="2.2" fill="%s"/>' % (lx, ly, RED))
    text(lx, ly + 1.0, str(n), 2.8, '#fff', 'middle', 'bold')


def hatch(x0, y0, x1, y1, c=GREY, step=1.2):
    add('<clipPath id="h%d"><rect x="%.3f" y="%.3f" width="%.3f" height="%.3f"/></clipPath>' % (
        len(out), x0, y0, x1 - x0, y1 - y0))
    cid = len(out) - 1
    s = ['<g clip-path="url(#h%d)">' % cid]
    t = -(y1 - y0)
    while t < (x1 - x0):
        s.append('<line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="%s" stroke-width="0.15"/>' % (
            x0 + t, y1, x0 + t + (y1 - y0), y0, c))
        t += step
    s.append('</g>')
    add(''.join(s))
    rect(x0, y0, x1, y1, w=0.2, c=c)


# ---- sheet -----------------------------------------------------------------------------
add('<rect x="5" y="5" width="410" height="287" fill="none" stroke="%s" stroke-width="0.5"/>' % INK)
text(10, 13, 'FujiNet Pocket Rev0: shell fit drawing (draft)', 4.2, INK, weight='bold')
text(10, 18.5, 'Board %.1f x %.0f mm, %.1f thick; the shell\'s back wall %.1f behind it in the recess. Mm; distances '
     'from the insertion edge unless marked. Red circles: measure these on a Pocket (table).' % (
         X1 - X0, Y1 - Y0, pcb_t, back_wall), 2.4)

# ---- front view 1:1 (the component side, as the board's top view; insertion edge down) ----
FX, FY = 40 - X0, 40 - (Y0 - off)
fv = lambda x, y: (x + FX, y + FY)
text(14, 26, 'FRONT VIEW  1:1', 2.6, weight='bold')
text(14, 29.5, 'the component side, which faces the Pocket\'s open back; insertion edge down', 2.0)


def shp(g, **k):
    geoms = getattr(g, 'geoms', [g])
    for gg in geoms:
        poly([fv(*p) for p in list(gg.exterior.coords)[:-1]], **k)


shp(shell_back, w=0.35, c=BLUE, fill='#eaf1fb')
shp(board_poly, w=0.3, c='#2d6b2d', fill='#dcefd8')
# the fingers
for i in range(32):
    x = 100 - 23.25 + i * 1.5
    rect(*fv(x - 0.5, Y1 - 7.0), *fv(x + 0.5, Y1 - 1.5), w=0.1, c='#b8860b', fill='#f3d27a')
# connectors, holes, cell
for hx, hy, hd in A['holes']:
    cx, cy = fv(hx, hy)
    add('<circle cx="%.3f" cy="%.3f" r="%.2f" fill="#fff" stroke="%s" stroke-width="0.25"/>' % (cx, cy, hd / 2, INK))
rect(*fv(X0 - 0.95, usb_y - 4.47), *fv(X0 + 7.3, usb_y + 4.47), w=0.25, c=INK, fill='#d9d9d9')
text(*fv(X0 + 8.2, usb_y + 0.8), 'USB-C', 2.0)
rect(*fv(X1 - 15.8, sd_y - 7.4), *fv(X1 + 0.4, sd_y + 7.4), w=0.25, c=INK, fill='#d9d9d9')
text(*fv(X1 - 15.0, sd_y - 3.5), 'microSD', 2.0)
rect(*fv(cell[0], cell[1]), *fv(cell[2], cell[3]), w=0.2, c=GREY, dash='1.2,0.8')
text(*fv((cell[0] + cell[2]) / 2, (cell[1] + cell[3]) / 2), 'cell (on the shelf)', 2.0, GREY, 'middle')
rect(*fv(cell[0] - bay_clr - bay_wall, bay_y0), *fv(cell[2] + bay_clr + bay_wall, bay_y1), w=0.25, c=BLUE, dash='2,1')
# windows in the side walls
rect(*fv(X0 - off, usb_y - usb_win[0] / 2), *fv(X0 - clr, usb_y + usb_win[0] / 2), w=0.2, c=BLUE, fill='#fff')
rect(*fv(X1 + clr, sd_y - sd_win[0] / 2), *fv(X1 + off, sd_y + sd_win[0] / 2), w=0.2, c=BLUE, fill='#fff')
# a USB-C plug's overmold, outside the west wall
rect(*fv(X0 - off - 14, usb_y - PLUG_W / 2), *fv(X0 - off - 0.6, usb_y + PLUG_W / 2), w=0.25, c=GREY, dash='1,0.6')
text(*fv(X0 - off - 7.3, usb_y + 0.8), 'plug %.2f' % PLUG_W, 1.8, GREY, 'middle')
# the Pocket's lines
xa, xb = fv(X0 - off - 16, 0)[0], fv(X1 + off + 40, 0)[0]
for y, lab, c, dash in ((slot_y, 'recess line 64', RED, '3,1.2'),
                        (y_full, 'Pocket top %.0f' % TOP_FULL, RED, None),
                        (Y1 - LIP_MEASURED, 'Pocket lip (~%.0f)' % LIP_MEASURED, RED, '1.2,1'),
                        (lip_y, 'lip line used', GREY, '1.2,1')):
    line(xa, fv(0, y)[1], xb, fv(0, y)[1], 0.25, c, dash)
    dy = -0.7 if y == y_full else (2.4 if y == slot_y else 0.7)   # the two top lines are 1 mm apart
    text(xb + 0.8, fv(0, y)[1] + dy, lab, 1.9, c, 'start')
# dimensions from the insertion edge (right side)
ye = fv(0, Y1)[1]
dx = fv(X1 + off, 0)[0]
for i, (y, lab) in enumerate(((sd_lo, '%.1f' % fe(sd_lo)), (y_full, '%.1f' % TOP_FULL),
                              (back_y_end, '%.1f' % fe(back_y_end)), (lip_y, '%.1f' % fe(lip_y)),
                              (cover_end, '%.1f' % fe(cover_end)))):
    vdim(dx + 4 + i * 7.5, fv(0, y)[1], ye, lab, ext_from=dx)
# left side: the USB plug's lower edge, the switch corner
lx0 = fv(X0 - off, 0)[0]
vdim(lx0 - 18, fv(0, plug_lo)[1], ye, '%.1f' % fe(plug_lo), side=-1, ext_from=lx0 - 0.5)
vdim(lx0 - 4, fv(0, notch[1])[1], ye, '%.1f' % fe(notch[1]), side=-1, ext_from=lx0)
# widths
hdim(fv(0, Y0 - off)[1] - 3, fv(X0 - off, 0)[0], fv(X1 + off, 0)[0], '%.1f over the walls' % W_SHELL,
     ext_from=fv(0, Y0 + 2)[1])
hdim(ye + 4, fv(TX0, 0)[0], fv(TX1, 0)[0], '%.1f tab' % (TX1 - TX0), above=False, ext_from=ye)
# balloons on the front view
balloon(*fv(X1 + off - 0.3, sd_lo + 0.3), 2.2, 1, *fv(X1 + off + 6, sd_lo + 6))
balloon(*fv(X0 - off - 7, plug_lo), 2.4, 2, *fv(X0 - off - 13, plug_lo + 7))
balloon(*fv(X0 - off - 0.6, notch[1]), 2.4, 6, *fv(X0 - off - 7, notch[1] - 6))
balloon(*fv((X0 + X1) / 2, cover_end), 2.4, 8, *fv((X0 + X1) / 2 + 7, cover_end - 7))
balloon(*fv(X1 + off - 0.2, 112), 2.4, 7, *fv(X1 + off + 6, 106))

# ---- side section 1:1 through the middle (back face left; y as the front view) -----------
SX = 152
sv = lambda z, y: (SX + z, y + FY)
text(SX - 12, 26, 'SIDE SECTION  1:1', 2.6, weight='bold')
text(SX - 12, 29.5, 'through the middle; back face left', 2.0)
# the Pocket: recess floor below its top, the lip
hatch(*sv(-back_wall - 4, y_full), *sv(-back_wall, Y1 + 1.5))
text(*sv(-back_wall - 4.3, slot_y + 18), 'Pocket recess floor', 1.8, GREY, 'end')
hatch(*sv(back_wall + low_top + 0.6 - back_wall, Y1 - LIP_MEASURED), *sv(low_top + 4.0, Y1 + 1.5))
text(*sv(low_top + 4.5, Y1 - 4), 'Pocket lip', 1.8, GREY)
# back: thick above, the wall below
poly([sv(-back_top_t, Y0 - off), sv(0, Y0 - off), sv(0, Y1), sv(-back_wall, Y1), sv(-back_wall, back_y_end),
      sv(-back_top_t, back_y_end)], w=0.3, c=BLUE, fill='#eaf1fb')
# board
rect(*sv(0, Y0), *sv(pcb_t, Y1), w=0.25, c='#2d6b2d', fill='#b9dcb2')
# front: roof over the parts to lip_y, then the low band to cover_end
poly([sv(z_f, Y0 - off), sv(roof_top, Y0 - off), sv(roof_top, lip_y), sv(low_top, lip_y), sv(low_top, cover_end),
      sv(low_top - roof, cover_end), sv(low_top - roof, lip_y + roof), sv(roof_top - roof, lip_y + roof * 0),
      sv(roof_top - roof, Y0 - off + wall), sv(z_f, Y0 - off + wall)], w=0.3, c=BLUE, fill='#eaf1fb')
# bay walls and lid
for yb in (bay_y0, bay_y1 - bay_wall):
    rect(*sv(roof_top, yb), *sv(bay_top, yb + bay_wall), w=0.25, c=BLUE, fill='#eaf1fb')
rect(*sv(roof_top + swell * 0, bay_y0), *sv(lid_top, bay_y1), w=0.25, c=BLUE, dash='1,0.6')
rect(*sv(bay_top, bay_y0), *sv(lid_top, bay_y1), w=0.25, c=BLUE, fill='#eaf1fb')
rect(*sv(roof_top + 0.1, cell[1]), *sv(roof_top + cell_t, cell[3]), w=0.2, c=GREY, dash='1,0.6')
line(*sv(-back_wall - 6, slot_y), *sv(lid_top + 3, slot_y), 0.25, RED, '3,1.2')
# thickness dimensions (along the top and bottom)
yt = fv(0, Y0 - off)[1] - 3
hdim(yt, sv(-back_top_t, 0)[0], sv(lid_top, 0)[0], '%.1f' % (back_top_t + lid_top), size=1.9)
yb_ = fv(0, Y1)[1] + 4
hdim(yb_, sv(-back_wall, 0)[0], sv(pcb_t, 0)[0], '%.1f' % (back_wall + pcb_t), above=False, size=1.9,
     ext_from=fv(0, Y1)[1])
balloon(*sv(-back_wall + 0.4, back_y_end + 0.5), 2.0, 3, *sv(-back_wall - 6.5, back_y_end - 4))
balloon(*sv((lid_top - back_wall) / 2, 99), 2.4, 10, *sv(lid_top + 5, 104))
balloon(*sv(lid_top - 1, bay_y1), 2.2, 9, *sv(lid_top + 5, bay_y1 + 5))

# ---- detail A 4:1: the slot end ---------------------------------------------------------
DS = 4.0
DAX, DAY, DAy0 = 195, 40, Y1 - 22.5
da = lambda z, y: (DAX + (z + back_wall + 2.5) * DS, DAY + (y - DAy0) * DS)
text(DAX - 2, 26, 'DETAIL A  4:1  (the slot end, section)', 2.6, weight='bold')
hatch(*da(-back_wall - 2.5, DAy0), *da(-back_wall, Y1 + 1.0), step=2.0)
hatch(*da(low_top + 0.8, Y1 - LIP_MEASURED), *da(low_top + 2.6, Y1 + 1.0), step=2.0)
text(*da(low_top + 1.7, Y1 - LIP_MEASURED - 1.0), 'lip', 2.2, GREY, 'middle')
text(*da(-back_wall - 1.25, DAy0 + 2), 'floor', 2.2, GREY, 'middle')
poly([da(-back_wall, DAy0), da(0, DAy0), da(0, Y1), da(-back_wall, Y1)], w=0.3, c=BLUE, fill='#eaf1fb')
rect(*da(0, DAy0), *da(pcb_t, Y1), w=0.3, c='#2d6b2d', fill='#b9dcb2')
rect(*da(pcb_t, Y1 - 7.0), *da(pcb_t + 0.05, Y1 - 1.5), w=0.6, c='#b8860b')
poly([da(low_top, DAy0), da(low_top, cover_end), da(low_top - roof, cover_end), da(low_top - roof, DAy0)],
     w=0.3, c=BLUE, fill='#eaf1fb')
add('<path d="M %.2f %.2f q %.2f %.2f %.2f %.2f" fill="none" stroke="#b8860b" stroke-width="0.6"/>' % (
    *da(pcb_t + 1.6, Y1 - 6.5), -1.4 * DS, 1.6 * DS, 0, 3.4 * DS))
text(*da(pcb_t + 1.8, Y1 - 3.0), 'contact', 2.0, '#8a6d00')
ytop = da(0, DAy0)[1] - 0
hdim(da(0, Y1)[1] + 5, da(-back_wall, 0)[0], da(pcb_t, 0)[0], '%.1f + %.1f = %.1f' % (back_wall, pcb_t, back_wall + pcb_t),
     above=False, ext_from=da(0, Y1)[1])
hdim(da(0, DAy0)[1] - 3, da(-back_wall, 0)[0], da(low_top, 0)[0], '%.1f' % (back_wall + low_top),
     ext_from=da(0, DAy0)[1])
vdim(da(low_top + 3.4, 0)[0], da(0, cover_end)[1], da(0, Y1)[1], '%.1f' % fe(cover_end), ext_from=da(low_top, 0)[0])
balloon(*da(-back_wall / 2 + pcb_t / 2, Y1 - 2.5), 4.0, 4, *da(-back_wall - 1.5, Y1 - 6))
balloon(*da(low_top + 0.4, Y1 - LIP_MEASURED + 1.5), 3.6, 5, *da(low_top + 3.6, Y1 - LIP_MEASURED - 4.5))
balloon(*da(low_top - roof / 2, cover_end), 3.0, 8, *da(low_top + 3.0, cover_end + 6.5))

# ---- detail B 4:1: the microSD window against the Pocket's top (seen from the east) --------
DBX, DBY, DBy0 = 195, 162, sd_y - 9.5
db = lambda z, y: (DBX + (z + back_top_t + 2.5) * DS, DBY + (y - DBy0) * DS)
text(DBX - 2, 156, 'DETAIL B  4:1  (east wall, the microSD window)', 2.6, weight='bold')
poly([db(-back_top_t, DBy0), db(0, DBy0), db(0, DBy0 + 23), db(-back_wall, DBy0 + 23), db(-back_wall, back_y_end),
      db(-back_top_t, back_y_end)], w=0.3, c=BLUE, fill='#eaf1fb')
rect(*db(0, DBy0), *db(roof_top, DBy0 + 23), w=0.3, c=BLUE, fill='#eaf1fb')
rect(*db(z_f - 0.2, sd_y - sd_win[0] / 2), *db(z_f - 0.2 + sd_win[1], sd_y + sd_win[0] / 2), w=0.3, c=BLUE, fill='#fff')
text(*db(z_f + 1.1, sd_y), 'window', 2.0, BLUE, 'middle', rot=-90)
hatch(*db(-back_wall - 2.5, y_full), *db(-back_wall, DBy0 + 23), step=2.0)
line(*db(-back_top_t - 2.5, slot_y), *db(roof_top + 2, slot_y), 0.35, RED, '3,1.2')
text(*db(roof_top + 2.3, slot_y + 0.6), 'recess line (64)', 2.0, RED)
line(*db(-back_top_t - 2.5, y_full), *db(roof_top + 2, y_full), 0.35, RED)
text(*db(roof_top + 2.3, y_full - 0.3), 'Pocket top, full (%.0f)' % TOP_FULL, 2.0, RED)
vdim(db(roof_top + 1.2, 0)[0], db(0, sd_lo)[1], db(0, slot_y)[1], '%.1f' % (slot_y - sd_lo), ext_from=db(z_f, 0)[0], size=2.0)
vdim(db(-back_top_t - 1.4, 0)[0], db(0, back_y_end)[1], db(0, y_full)[1], '%.1f' % (y_full - back_y_end), side=-1,
     ext_from=db(-back_wall, 0)[0], size=2.0)
balloon(*db(z_f + 1.0, (sd_lo + slot_y) / 2), 3.4, 1, *db(roof_top + 4.5, sd_lo - 4))
balloon(*db(-back_wall - 0.4, (back_y_end + y_full) / 2), 3.0, 3, *db(-back_top_t - 4.5, back_y_end - 4))
text(DBX - 2, db(0, DBy0 + 23)[1] + 6, 'The USB-C window (west) is the same, with %.1f mm from the full top to a %.2f mm plug (2).' % (
    y_full - plug_lo, PLUG_W), 2.1)

# ---- the table ------------------------------------------------------------------------
TX, TY = 262, 30
text(TX, 26, 'WHAT TO MEASURE', 2.6, weight='bold')


def wrap(s, n):
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        if len(cur) + len(w_) + 1 > n:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + ' ' + w_).strip()
    return lines + [cur]


y = TY
for n, what, design, how, ok in ITEMS:
    add('<circle cx="%.2f" cy="%.2f" r="2.2" fill="%s"/>' % (TX + 2.2, y + 1.2, RED))
    text(TX + 2.2, y + 2.2, str(n), 2.8, '#fff', 'middle', 'bold')
    text(TX + 6, y + 2.0, what, 2.4, weight='bold')
    yy = y + 5.0
    for lab, s in (('Design: ', design), ('How: ', how), ('Pass: ', ok)):
        for k, ln in enumerate(wrap(s, 78)):
            text(TX + 6, yy, (lab if k == 0 else '') + ln, 2.0, INK if lab != 'Pass: ' else '#2d6b2d')
            yy += 2.7
    y = yy + 1.6
    line(TX, y - 1.0, 410, y - 1.0, 0.1, GREY)

# ---- scale bar and title block ---------------------------------------------------------
sbx, sby = 12, 282
for i in range(5):
    rect(sbx + 10 * i, sby, sbx + 10 * (i + 1), sby + 2, w=0.2, fill=INK if i % 2 == 0 else '#fff')
text(sbx, sby - 1.5, 'Print at 100 %: this bar is 50 mm', 2.2)
text(sbx + 52, sby + 1.8, '50 mm', 2.2)
rect(262, 268, 410, 288, w=0.3)
text(265, 273.5, 'FujiNet Pocket Rev0  -  shell fit (draft)', 2.8, weight='bold')
text(265, 278.5, 'From case/board-anchors.json and FujiNet-Pocket-Shell.scad (case/drawing.py)', 2.0)
text(265, 283, 'A3, mm. Views 1:1, details 4:1. %s. CERN-OHL-W-2.0' % datetime.date.today().isoformat(), 2.0)

svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" '
       'viewBox="0 0 420 297">\n<rect width="420" height="297" fill="#fff"/>\n' + '\n'.join(out) + '\n</svg>\n')
fn = os.path.join(HERE, 'FujiNet-Pocket-Fit.svg')
open(fn, 'w').write(svg)
try:
    import cairosvg
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=os.path.join(HERE, 'FujiNet-Pocket-Fit.pdf'))
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(HERE, 'FujiNet-Pocket-Fit.png'), output_width=2520)
    print('drawing.py: FujiNet-Pocket-Fit.svg, .pdf, .png')
except ImportError:
    print('drawing.py: FujiNet-Pocket-Fit.svg (no cairosvg: no PDF)')
