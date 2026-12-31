#!/usr/bin/env python3
"""exports/FujiNet-Pocket-Rev0-cpl-jlc.csv: KiCad's placement file (exports/...-pos.csv) turned into
JLCPCB's CPL, with each part number's rotation and centre corrected to JLC's own footprint.

The corrections (CORR, by footprint and LCSC code) come from matching JLC's footprint for each LCSC
code (EasyEDA's library) to the KiCad footprint pad by pad (2026-12-31, the board check):
  kicad_local = rot(jlc_local, rot_add) + (dx, dy)
so JLC's rotation is KiCad's + rot_add, and JLC's centre sits at (dx, dy) in the KiCad footprint's
own frame -- except for polarised two-pad parts, which are matched by their cathode, not their
pad numbers.  JLC's KT-0603R (C2286) has its cathode on pad 2 (its symbol's K is pin 2; the
footprint's "-" mark and chamfered silk corner are at pad 2's end, -x), KiCad's on pad 1 at -x:
the cathodes line up at 0 degrees, so C2286 takes no correction (a pad-number match gave 180, which
would have placed D2 and D6 backwards).  KT-0603G (C12624), SS34 (C8678) and ESD5Z5.0T1G (C82044)
have the cathode on pad 1 at -x in both libraries; TPD1E10B06 (C3712135) is bidirectional.  The TS-1187A is placed at 0: JLC numbers its pads 1-4 round the corners, KiCad pairs
them (1 top, 2 bottom), and the pad geometry is the same at 0 degrees (90 would short the switch).
Parts without an LCSC code are left out and listed (none since the owner's codes, 2026-12-31).
Check JLC's placement preview all the same.  CERN-OHL-W-2.0, FujiNet Pocket Rev0.
"""
import csv, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, '..', 'exports')
POS = os.path.join(EXP, D.PROJECT + '-pos.csv')
OUT = os.path.join(EXP, D.PROJECT + '-cpl-jlc.csv')
# LCSC code -> (rotation to add, dx, dy in mm, KiCad footprint frame)
CORR = {
    'C37704': (180, 0.10, 0),    # BAT54C, SOT-23
    'C15127': (180, 0.07, 0),    # AO3401A, SOT-23
    'C62892': (180, 0, 0),       # UMH3N, SC-70-6
    'C29718': (270, 0, 0),       # 4x0603 array
    'C840096': (180, 0, 0),      # SN74LVC1G34DBVR, SOT-23-5 (JLC's pad 1 at the other corner)
    'C424093': (270, 0, 0),      # MCP73831T-2ACI/OT, SOT-23-5 drawn across (pins along x)
    'C165948': (0, 0, -1.57),    # HRO TYPE-C-31-M-12: JLC's origin 1.57 mm back from KiCad's, away from the mouth
    'C2913202': (0, 0, 3.63),    # ESP32-S3-WROOM-1: JLC's origin at the module's centre, 3.63 mm from KiCad's
}


def main():
    lcsc = {p.ref: p.lcsc for p in D.PARTS}
    rows, left_out = [], []
    for r in csv.DictReader(open(POS)):
        ref = r['Ref']
        code = (lcsc.get(ref) or '').strip()
        if not code:
            left_out.append(ref)
            continue
        x, y, rot = float(r['PosX']), float(r['PosY']), float(r['Rot'])   # KiCad's file: y up
        add, dx, dy = CORR.get(code, (0, 0, 0))
        a = math.radians(rot)                     # (dx, dy) in the footprint's frame, y down
        ox = dx * math.cos(a) + dy * math.sin(a)
        oy = -dx * math.sin(a) + dy * math.cos(a)
        rows.append((ref, '%.4fmm' % (x + ox), '%.4fmm' % (y - oy), 'Top', '%g' % ((rot + add) % 360)))
    with open(OUT, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        w.writerows(rows)
    print('jlc_cpl: %d parts -> %s; left out (no LCSC code): %s' % (len(rows), os.path.basename(OUT), ' '.join(left_out)))


if __name__ == '__main__':
    main()
