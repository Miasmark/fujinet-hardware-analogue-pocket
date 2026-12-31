#!/usr/bin/env bash
# Re-render the draft shell after the layout has re-run (tools/gen_pcb.py writes board-anchors.scad):
# the four STLs in stl/ and all of them on one plate (FujiNet-Pocket-Shell-all.stl), and shell-front.png and shell-back.png (each part from outside and from
# inside, side by side), and the fit drawing (drawing.py).  shell-parts.png (lid and plungers) is
# left as it is.
# Needs OpenSCAD 2021.01, and for the pictures xvfb-run (OpenSCAD draws them with OpenGL) and
# Python 3 with Pillow.  CERN-OHL-W-2.0, FujiNet Pocket Rev0.
set -euo pipefail
cd "$(dirname "$0")"
SCAD=FujiNet-Pocket-Shell.scad
for p in front back lid plungers all; do
    openscad -q -o "stl/FujiNet-Pocket-Shell-$p.stl" -D "part=\"$p\"" "$SCAD"
done
command -v xvfb-run >/dev/null || { echo "render.sh: STLs done; no xvfb-run, pictures not redrawn"; exit 0; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# outside = as printed for the back (outside down) seen from below; the front seen from its roof
view() {   # part, flip (0: as modelled, 1: turned over), output
    xvfb-run -a openscad -q --render --imgsize=900,750 --viewall --autocenter \
        --camera=0,0,0,55,0,25,0 --projection=p -D "part=\"$1\"" -D "flip=$2" -o "$3" "$SCAD"
}
view front 0 "$tmp/f_out.png"; view front 1 "$tmp/f_in.png"
view back 1 "$tmp/b_out.png";  view back 0 "$tmp/b_in.png"
python3 - "$tmp" <<'EOF'
import sys
from PIL import Image
t = sys.argv[1]
for a, b, out in (('f_out', 'f_in', 'shell-front.png'), ('b_out', 'b_in', 'shell-back.png')):
    i1, i2 = Image.open('%s/%s.png' % (t, a)), Image.open('%s/%s.png' % (t, b))
    im = Image.new('RGB', (i1.width + i2.width, max(i1.height, i2.height)), i1.getpixel((0, 0)))
    im.paste(i1, (0, 0)); im.paste(i2, (i1.width, 0))
    im.save(out)
EOF
python3 drawing.py || echo "render.sh: drawing.py needs shapely and cairosvg"
echo "render.sh: stl/*.stl, shell-front.png, shell-back.png"
