#! /usr/local/bin/python3

from pack import Pt, Circ

import gizeh as giz
import sys
import json
import subprocess

#### #### #### ####

filename = sys.argv[1] if len(sys.argv) > 1 else "output/img"
data = None
with open(f"{filename}.json") as f:
    data = json.load(f)
cage = data['cage']
circles = [Circ.fromJson(c) for c in data['circles']]

#### #### #### ####

colors = [(51, 24, 50), (216, 30, 91), (240, 84, 79), (198, 216, 211), (253, 240, 213)]
colors = [[c/256 for c in color] for color in colors]

surf = giz.Surface(width=cage, height=cage, bg_color=colors[4]) # in pixels

def dcirc(c): giz.circle(r=c.r, xy=c.p.tup(), fill=colors[3]).draw(surf)
def dline(p1, p2): giz.polyline(points=[p1.tup(), p2.tup()], stroke=colors[0]).draw(surf)
def draw(file=filename, open=True):
    surf.write_to_png(f"{file}.png") # export the surface as a PNG
    if open: subprocess.call(['open', f"{file}.png"])

#### #### #### ####

for c in circles: dcirc(c)
draw()
