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

def rgba(r, g, b, a=1): return [r/256, g/256, b/256, a]
colors = [
    rgba(66, 129, 164),
    rgba(125, 130, 184),#, 0.25),
    rgba(254, 147, 140),
    rgba(230, 184, 156),
    rgba(234, 210, 172)]
# colors = [
#     rgba(51, 24, 50, 1), 
#     rgba(216, 30, 91, 1), 
#     rgba(240, 84, 79, 1), 
#     rgba(198, 216, 211, 1), 
#     rgba(253, 240, 213, 1)]

surf = giz.Surface(width=cage, height=cage, bg_color=colors[4]) # in pixels

def dcirc(c, fill=None): 
    fill = fill or colors[c.s or 0]
    giz.circle(r=c.r, xy=c.p.tup(), fill=fill).draw(surf)
def dline(p1, p2): giz.polyline(points=[p1.tup(), p2.tup()], stroke=colors[4]).draw(surf)
def draw(file=filename, open=True):
    surf.write_to_png(f"{file}.png") # export the surface as a PNG
    if open: subprocess.call(['open', f"{file}.png"])

def dcirc2(c, fill=colors[3]): giz.circle(r=c.r, xy=c.p.tup(), fill=fill).draw(surf)

#### #### #### ####

for c in circles: dcirc(c)
draw()
