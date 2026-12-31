#!/usr/bin/env python3
"""Teardrops on FujiNet-Pocket-Rev0.kicad_pcb: where a track meets a via or a through-hole pin on
F.Cu or B.Cu, a small copper area on the track's net (a KiCad teardrop zone, type padvia) widens
the joint from the track's width to the via's or pin's.

KiCad's own generator ("Update teardrops") is not reachable from Python, so this draws them: the
convex hull of the via's or pin's circle and the track's width a little way out along it.  Each
keeps the full clearance (0.15 mm to other nets' copper, 0.25 mm to their holes, 0.3 mm to the
board edge, outside every keep-out): where the full one does not fit it is shortened, then slimmed,
then left out.  None goes where the via already sits in a copper area of its own net (the GND
pours, so stitching and GND vias get none), or where the track is about as wide as the ring.
Fine-pitch chip pads and the hand-laid regulator get none (only vias and through-hole pins).

Run after routing, stitching and the via check, before the silkscreen, zone fill and DRC
(route_board.sh).  It first removes any teardrops already there, so it can be re-run.
CERN-OHL-W-2.0, FujiNet Pocket Rev0.
"""
import os, sys, math, re
import pcbnew
from shapely.geometry import Point, LineString, Polygon, MultiPoint
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, '..', 'FujiNet-Pocket-Rev0.kicad_pcb')
CLR, HOLE_CLR, EDGE_CLR, MARGIN = 0.15, 0.25, 0.3, 0.02
TD_NAME = '$teardrop_padvia$'
LENGTHS = (0.6, 0.4, 0.25)            # out from the ring's edge along the track (mm)
SLIM = (1.0, 0.8)                     # the drop's width at the ring, as a share of the ring
mm = lambda v: v / 1e6
FM = pcbnew.FromMM

b = pcbnew.LoadBoard(PCB)
for z in list(b.Zones()):             # re-runnable: drop the last run's teardrops
    if z.IsTeardropArea():
        b.Remove(z)

LAYERS = {'F.Cu': b.GetLayerID('F.Cu'), 'B.Cu': b.GetLayerID('B.Cu')}


def poly_of(shape_poly_set):
    out = []
    for i in range(shape_poly_set.OutlineCount()):
        o = shape_poly_set.Outline(i)
        pts = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        if len(pts) >= 3:
            out.append(Polygon(pts).buffer(0))
    return unary_union(out) if out else None


# the copper of every net on F.Cu and B.Cu (tracks, vias, pads), holes, keep-outs, the edge
cu = {L: [] for L in LAYERS}          # (net, geometry)
holes = []                            # (net, geometry): drill holes, all layers
for t in b.GetTracks():
    n = t.GetNetCode()
    if t.Type() == pcbnew.PCB_VIA_T:
        c = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        for L in LAYERS:
            cu[L].append((n, c.buffer(mm(t.GetWidth(LAYERS[L])) / 2)))
        holes.append((n, c.buffer(mm(t.GetDrillValue()) / 2)))
    else:
        L = t.GetLayerName()
        if L in cu:
            ls = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))])
            cu[L].append((n, ls.buffer(mm(t.GetWidth()) / 2)))
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetCode()
        for L, lid in LAYERS.items():
            if p.IsOnLayer(lid):
                g = poly_of(p.GetEffectivePolygon(lid, pcbnew.ERROR_INSIDE))
                if g is not None:
                    cu[L].append((n, g))
        if p.GetDrillSizeX() > 0:
            q = p.GetPosition()
            holes.append((n if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else -1,
                          Point(mm(q.x), mm(q.y)).buffer(max(mm(p.GetDrillSizeX()), mm(p.GetDrillSizeY())) / 2)))
keep = {L: [] for L in LAYERS}
own_pour = {L: {} for L in LAYERS}    # net -> filled copper of its zones on the layer
for z in b.Zones():
    for L, lid in LAYERS.items():
        if not z.IsOnLayer(lid):
            continue
        if z.GetIsRuleArea():
            if z.GetDoNotAllowZoneFills() or z.GetDoNotAllowTracks():
                keep[L].append(poly_of(z.Outline()))
        elif not z.IsTeardropArea():
            g = poly_of(z.GetFilledPolysList(lid))
            if g is not None:
                own_pour[L][z.GetNetCode()] = unary_union([own_pour[L].get(z.GetNetCode(), Polygon()), g])
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline, False)
inside = poly_of(outline).buffer(-EDGE_CLR)

added = []                            # (net, layer, geometry)
skipped = {'own pour': 0, 'track as wide as the ring': 0, 'no room': 0}


def fits(net, L, g):
    if not inside.contains(g):
        return False
    gb = g.buffer(CLR + MARGIN)
    for n, o in cu[L]:
        if n != net and gb.intersects(o):
            return False
    for n, L2, o in added:
        if L2 == L and n != net and gb.intersects(o):
            return False
    gh = g.buffer(HOLE_CLR + MARGIN)
    for n, o in holes:
        if n != net and gh.intersects(o):
            return False
    return not any(k is not None and g.intersects(k) for k in keep[L])


def drop(c, r, u, w, length, slim):
    p = (c[0] + u[0] * (r + length), c[1] + u[1] * (r + length))
    nx, ny = -u[1], u[0]
    ring = Point(c).buffer(r * slim, 32)
    pts = list(ring.exterior.coords) + [(p[0] + nx * w / 2, p[1] + ny * w / 2), (p[0] - nx * w / 2, p[1] - ny * w / 2)]
    return MultiPoint(pts).convex_hull


def joints():
    """(net, layer name, centre, ring radius, track) for every track end at a via or a PTH pin"""
    ends = []
    rings = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            for L, lid in LAYERS.items():
                rings.append((t.GetNetCode(), L, (mm(t.GetPosition().x), mm(t.GetPosition().y)), mm(t.GetWidth(lid)) / 2))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.GetNetCode() > 0:
                q = p.GetPosition()
                for L, lid in LAYERS.items():
                    if p.IsOnLayer(lid):
                        rings.append((p.GetNetCode(), L, (mm(q.x), mm(q.y)), min(mm(p.GetSizeX()), mm(p.GetSizeY())) / 2))
    tracks = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayerName() in LAYERS]
    for net, L, c, r in rings:
        for t in tracks:
            if t.GetNetCode() != net or t.GetLayerName() != L:
                continue
            s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
            for a_, z_ in ((s, e), (e, s)):
                if math.hypot(a_[0] - c[0], a_[1] - c[1]) <= r * 0.5:
                    ends.append((net, L, c, r, t, z_))
    return ends


for net, L, c, r, t, far in joints():
    w = mm(t.GetWidth())
    pour = own_pour[L].get(net)
    if pour is not None and pour.contains(Point(c)):
        skipped['own pour'] += 1
        continue
    if w >= 1.8 * r:
        skipped['track as wide as the ring'] += 1
        continue
    seg = math.hypot(far[0] - c[0], far[1] - c[1])
    if seg < r + 0.2:                 # the track ends inside, or just past, the ring
        skipped['no room'] += 1
        continue
    u = ((far[0] - c[0]) / seg, (far[1] - c[1]) / seg)
    done = False
    for slim in SLIM:
        for length in LENGTHS:
            length = min(length, seg - r - 0.05)
            if length < 0.15:
                continue
            g = drop(c, r, u, w, length, slim)
            if fits(net, L, g):
                added.append((net, L, g))
                done = True
                break
        if done:
            break
    if not done:
        skipped['no room'] += 1

for i, (net, L, g) in enumerate(added):
    z = pcbnew.ZONE(b)
    z.SetLayer(LAYERS[L])
    z.SetNetCode(net)
    o = z.Outline()
    o.NewOutline()
    for x, y in list(g.exterior.coords)[:-1]:
        o.Append(FM(x), FM(y))
    z.SetAssignedPriority(100)
    z.SetMinThickness(FM(0.1))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetLocalClearance(FM(CLR))
    z.SetZoneName(TD_NAME)
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
# Mark them as teardrops the way KiCad's own files do (the Python bindings do not wrap
# TEARDROP_TYPE): the name KiCad gives them and an (attr (teardrop (type padvia))) block.
txt = open(PCB).read()
mark = '(name "%s")' % TD_NAME
txt = re.sub(r'(\n(\s*)\(name "%s"\))' % re.escape(TD_NAME),
             lambda m: m.group(1) + '\n%s(attr\n%s\t(teardrop\n%s\t\t(type padvia)\n%s\t)\n%s)' % ((m.group(2),) * 5), txt)
open(PCB, 'w').write(txt)
chk = pcbnew.LoadBoard(PCB)
n_td = sum(1 for z in chk.Zones() if z.IsTeardropArea())
assert n_td == len(added), ('teardrop zones read back', n_td, len(added))
by_layer = {L: sum(1 for _, l, _ in added if l == L) for L in LAYERS}
print('teardrops: %d added (F.Cu %d, B.Cu %d); none where: %s' % (
    len(added), by_layer['F.Cu'], by_layer['B.Cu'], ', '.join('%s %d' % kv for kv in skipped.items())))
