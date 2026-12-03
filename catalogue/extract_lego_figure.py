"""Recolour the published attention cells in Zhang et al., arXiv:2206.04301, Fig. 7.

Run once with pypdf and Pillow. The static site uses the committed PNGs and
token indices. The plotted colours resolve visual maxima, not raw model weights.
"""
import json
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from pypdf.generic import ContentStream

HERE = Path(__file__).resolve().parent
reader = PdfReader(next((HERE.parent / "full_sweep/archive/pdfs").glob("*__unveiling_transformers_with_lego*.pdf")))
figure = reader.pages[8]["/Resources"]["/XObject"]["/Fm6"]["/Resources"]["/XObject"]["/Im7"]
tokens = ["[BOS]", *"a=+1,b=+a,c=-b,d=+c,e=-d,f=-e,g=+f,h=-g,i=-h,j=-i,k=+j,l=-k,", "[EOS]"]
size = len(tokens)
cells = {}
path = []
colour = None
for args, op in ContentStream(figure, reader).operations:
    if op == b"rg":
        colour = tuple(round(255 * float(v)) for v in args)
    elif op == b"m":
        path = [tuple(map(float, args))]
    elif op == b"l":
        path.append(tuple(map(float, args)))
    elif op == b"f" and len(path) == 5 and path[0] == path[-1]:
        x, y = path[0]
        if 19 < path[1][0] - x < 20 and 19 < y - path[2][1] < 20:
            cells[x, y] = colour
xs = sorted({x for x, y in cells})
ys = sorted({y for x, y in cells}, reverse=True)
assert len(xs) == size * 2 and len(ys) == size and len(cells) == 2 * size ** 2
data = {"tokens": tokens, "heads": []}
# The published colour bar runs from high to low. Recover its indexed levels
# before drawing the same data on a shared white-to-raspberry scale.
palette_bytes = figure["/Resources"]["/XObject"]["/I1"]["/ColorSpace"][3]
levels = {tuple(palette_bytes[i:i + 3]): 255 - i // 3 for i in range(0, 768, 3)}
stops = [(0, (255, 255, 255)), (24, (245, 220, 232)), (88, (222, 111, 154)),
         (160, (177, 47, 109)), (255, (83, 18, 71))]
washes = []
for (low, a), (high, b) in zip(stops, stops[1:]):
    for level in range(low, high):
        washes.append(tuple(round(x + (y - x) * (level - low) / (high - low)) for x, y in zip(a, b)))
washes.append(stops[-1][1])
for i, name in enumerate(["local", "association"]):
    columns = xs[i * size:(i + 1) * size]
    rows = [[cells[x, y] for x in columns] for y in ys]
    image = Image.new("RGB", (size, size))
    image.putdata([washes[levels[colour]] for row in rows for colour in row])
    image.save(HERE / f"lego-{name}.png", optimize=True)
    data["heads"].append([max(range(size), key=lambda j: levels[row[j]]) for row in rows])
(HERE / "lego-figure.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
