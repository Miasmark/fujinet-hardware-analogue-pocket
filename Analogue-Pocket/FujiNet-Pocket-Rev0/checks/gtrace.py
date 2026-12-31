#!/usr/bin/env python3
"""Trace the copper in the ordered Gerbers and compare it with the schematic's netlist.

  SEXPR_DIR=tools python3 checks/gtrace.py GERBER_DIR PADS_JSON SCH_NET [--cut x,y] [--short x0,y0,x1,y1]

GERBER_DIR holds the unzipped order files.  PADS_JSON: [[ref, num, x, y, th], ...] pad centres
in the KiCad frame (mm, y down).  Connectivity comes only from the Gerbers and the PTH drill
file; which pins belong together comes only from the schematic (SCH_NET, kicad-cli's netlist).
--cut blanks a 0.6 mm square of F.Cu at (x, y), --short draws a 0.3 mm F.Cu line: the
mutation tests that prove the check sees an open and a short.
Board check of 2026-12-31 (docs/BOARD_CHECK.md): 0 shorts, 0 opens; one cut and one short in a
copy were both caught.  Needs gerbv, numpy, scipy, Pillow.  CERN-OHL-W-2.0, FujiNet Pocket Rev0.
"""
import sys, os, re, glob, json, subprocess, argparse, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('gdir'); ap.add_argument('pads'); ap.add_argument('net')
ap.add_argument('--cut'); ap.add_argument('--short')
a = ap.parse_args()
S = 40.0                    # px per mm (gerbv -D 1016)
G = lambda pat: glob.glob(os.path.join(a.gdir, pat))[0]
edge = G('*Edge_Cuts.gm1')
LAYERS = ['F_Cu.gtl', 'In1_Cu.g1', 'In2_Cu.g2', 'B_Cu.gbl']
tmp = tempfile.mkdtemp()


def render(f):
    out = os.path.join(tmp, os.path.basename(f) + '.png')
    subprocess.run(['gerbv', '-x', 'png', '-D', '1016', '-B', '0', '-b', '#000000',
                    '-f', '#FFFFFFFF', '-f', '#FF0000FF', '-o', out, f, edge], check=True,
                   capture_output=True)
    im = np.asarray(Image.open(out).convert('RGB')).astype(int)
    red = (im[:, :, 0] > 200) & (im[:, :, 1] < 80)
    cu = (im[:, :, 0] > 200) & (im[:, :, 1] > 200) & (im[:, :, 2] > 200)
    return cu, red


masks, frame = [], None
for L in LAYERS:
    cu, red = render(G('*' + L))
    ys, xs = np.nonzero(red)
    fr = (xs.min(), ys.min(), xs.max(), ys.max())
    if frame is None:
        frame = fr
    assert abs(fr[0] - frame[0]) <= 1 and abs(fr[1] - frame[1]) <= 1, ('layers misaligned', L, fr, frame)
    masks.append(cu)
X0, Y0K = 74.3, 58.0          # the board's bounding box in the KiCad frame (outline's top-left)
px = lambda x, y: (int(round(frame[0] + (x - X0) * S)), int(round(frame[1] + (y - Y0K) * S)))

if a.cut:
    x, y = map(float, a.cut.split(','))
    cx, cy = px(x, y); r = int(0.3 * S)
    masks[0][cy - r:cy + r, cx - r:cx + r] = False
if a.short:
    x0, y0, x1, y1 = map(float, a.short.split(','))
    (ax, ay), (bx, by) = px(x0, y0), px(x1, y1)
    for t in np.linspace(0, 1, 400):
        cx, cy = int(ax + (bx - ax) * t), int(ay + (by - ay) * t)
        masks[0][cy - 6:cy + 6, cx - 6:cx + 6] = True

labels = [ndimage.label(m)[0] for m in masks]
parent = {}
def find(k):
    parent.setdefault(k, k)
    while parent[k] != k:
        parent[k] = parent[parent[k]]; k = parent[k]
    return k
def union(p, q): parent[find(p)] = find(q)

# PTH drill hits join the layers (Excellon, metric, absolute; Y as Gerber: up)
drl = open(G('*-PTH.drl')).read()
tools, cur, hits = {}, None, []
for ln in drl.splitlines():
    m = re.match(r'T(\d+)C([\d.]+)', ln)
    if m: tools[m.group(1)] = float(m.group(2)); continue
    m = re.match(r'T(\d+)$', ln)
    if m: cur = m.group(1); continue
    m = re.match(r'X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?', ln)
    if m and cur:
        hits.append((float(m.group(1)), -float(m.group(2)), tools[cur]))
        if m.group(3): hits.append((float(m.group(3)), -float(m.group(4)), tools[cur]))
for x, y, d in hits:
    cx, cy = px(x, y)
    ks = [(i, labels[i][cy, cx]) for i in range(4) if labels[i][cy, cx]]
    for k in ks[1:]:
        union(ks[0], k)

# the schematic's nets
sys.path.insert(0, os.environ['SEXPR_DIR'])
from sexpr import parse as sparse, find as sfind, findall as sfindall
pin_net = {}
for nn in sfindall(sfind(sparse(open(a.net).read()), 'nets'), 'net'):
    name = str(sfind(nn, 'name')[1]).rsplit('/', 1)[-1]
    for nd in sfindall(nn, 'node'):
        pin_net[(str(sfind(nd, 'ref')[1]), str(sfind(nd, 'pin')[1]))] = name

pads = json.load(open(a.pads))
comp_nets, net_comps, missing = {}, {}, []
for ref, num, x, y, th in pads:
    n = pin_net.get((ref, num))
    if n is None:
        continue                    # mounting holes, paste apertures, fiducials
    cx, cy = px(x, y)
    lab = labels[0][cy, cx] or (th and next((labels[i][cy, cx] for i in range(1, 4) if labels[i][cy, cx]), 0))
    if not lab:
        missing.append('%s.%s' % (ref, num)); continue
    layer = 0 if labels[0][cy, cx] else next(i for i in range(1, 4) if labels[i][cy, cx])
    root = find((layer, lab))
    comp_nets.setdefault(root, set()).add(n)
    net_comps.setdefault(n, set()).add(root)

shorts = {r: ns for r, ns in comp_nets.items() if len(ns) > 1}
opens = {n: cs for n, cs in net_comps.items() if len(cs) > 1}
real = [n for n in net_comps if not n.startswith('unconnected')]
print('gtrace: %d drill hits, %d pads on %d schematic nets (%d named): shorts %d, opens %d, pads with no copper %d' % (
    len(hits), sum(1 for p in pads if (p[0], p[1]) in pin_net), len(net_comps), len(real), len(shorts), len(opens), len(missing)))
for r, ns in shorts.items(): print('  SHORT:', sorted(ns))
for n, cs in opens.items(): print('  OPEN:', n, len(cs), 'pieces')
for m_ in missing: print('  NO COPPER:', m_)
sys.exit(1 if shorts or opens or missing else 0)
