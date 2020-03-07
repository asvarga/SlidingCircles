#! /usr/local/bin/pypy3

from math import sqrt, atan2, sin, cos
import random
import os
import json

#### #### #### ####

cage = 750

TOL = 1/1000/1000
def eq(x, y): return abs(x-y) < TOL
def ne(x, y): return not eq(x, y)
def gt(x, y): return x > y and ne(x, y)
def ge(x, y): return x > y or eq(x, y)
def lt(x, y): return x < y and ne(x, y)
def le(x, y): return x < y or eq(x, y)
def sq(x): return x*x
def d2(p1, p2): return (p1-p2).mag2()
def rnd(x): return round(x*1000)/1000

class Pt:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def mag2(self): return sq(self.x)+sq(self.y)
    def tup(self): return (self.x, self.y)
    def __eq__(self, other): return eq(self.x, other.x) and eq(self.y, other.y)
    def __add__(self, other): return Pt(self.x+other.x, self.y+other.y)
    def __sub__(self, other): return Pt(self.x-other.x, self.y-other.y)
    def __repr__(self): return f"p({rnd(self.x)}, {rnd(self.y)})"
    def toJson(self): return {"x": self.x, "y": self.y}
    @classmethod
    def fromJson(cls, js): return cls(js['x'], js['y']) 
class Circ:
    def __init__(self, p, r):
        self.p = p
        self.r = r
    def __eq__(self, other): return self.p == other.p and eq(self.r, other.r)
    def __repr__(self): return f"c({self.p}, {rnd(self.r)})"
    def toJson(self): return {"p": self.p.toJson(), "r": self.r}
    @classmethod
    def fromJson(cls, js): return cls(Pt.fromJson(js['p']), js['r']) 
LW, RW, TW, BW = WALLS = "LRTB"

#### #### #### ####

def placeCircle(r, circles):
    places = []
    
    # touching 2 walls
    places += [Pt(r,r), Pt(r, cage-r), Pt(cage-r, r), Pt(cage-r, cage-r)]
    # places += [Pt(r,r)]
    
    for (i1, c1) in enumerate(circles):
        c1 = circles[i1]
        # touching wall and circle
        side = touchWC(c1.p.x, c1.r, r) 
        if (ge(side, 0)): 
            places.append(Pt(r, c1.p.y+side))
            places.append(Pt(r, c1.p.y-side))
        side = touchWC(cage-c1.p.x, c1.r, r)
        if (ge(side, 0)): 
            places.append(Pt(cage-r, c1.p.y+side))
            places.append(Pt(cage-r, c1.p.y-side))
        side = touchWC(c1.p.y, c1.r, r) 
        if (ge(side, 0)): 
            places.append(Pt(c1.p.x+side, r))
            places.append(Pt(c1.p.x-side, r))
        side = touchWC(cage-c1.p.y, c1.r, r)
        if (ge(side, 0)): 
            places.append(Pt(c1.p.x+side, cage-r))
            places.append(Pt(c1.p.x-side, cage-r))
        
        for c2 in circles[i1+1:]:
            ccc = touchCC(c1, c2, r)
            if (ccc):
                e = ccc[0]
                h = ccc[1]
                angle = atan2(c2.p.y-c1.p.y, c2.p.x-c1.p.x)
                m = Pt(c1.p.x+e*cos(angle), c1.p.y+e*sin(angle))
                places.append(Pt(m.x+h*sin(angle), m.y-h*cos(angle)))
                places.append(Pt(m.x-h*sin(angle), m.y+h*cos(angle)))
    
    def legal(p):
        # check walls
        if (lt(p.x, r) or gt(p.x, cage-r) or lt(p.y, r) or gt(p.y, cage-r)): return False
        for c in circles:
            # check circles
            if (lt(d2(c.p, p), sq(c.r + r))): return False
        return True
        
    places = list(filter(legal, places))
    
    # TODO: remove duplicates
    
    # return len(places) ? places[0] : Pt(0, 0)
    # return len(places) ? places[len(places)-1] : Pt(0, 0)
    return random.choice(places) if places else Pt(0, 0)

def touchWC(d, r1, r2):
    if (lt(r1+2*r2, d)): return -1  # can't reach wall
    if (eq(r1+2*r2, d)): return 0  # exact fit
    return sqrt(sq(r1+r2)-sq(d-r2))  # 2 solutions
def touchCC(c1, c2, r):
    d_2 = d2(c1.p, c2.p)
    if (lt(sq(c1.r+c2.r+2*r), d_2)): return False # can't reach both
    if (eq(sq(c1.r+c2.r+2*r), d_2)): return [c1.r+r, 0] # exact fit
    d = sqrt(d_2)
    e1 = c1.r+r
    e1_2 = sq(e1)
    e2 = c2.r+r
    e2_2 = sq(e2)
    e = (e1_2-e2_2+d_2)/(2*d)
    h = sqrt(e1_2-sq(e))
    return (e, h)

def build():
    circles = []
    R = 101
    S = 13
    
    # circles.append(Circ(Pt(cage/2, cage/2), cage/4))
    
    for i in range(400):
        r = R*S/(S+i)
        # r = i==0 ? 20*(1+sqrt(1/2))/(1-sqrt(1/2)) : 20
        # r = 17
        p = placeCircle(r, circles) 
        if (eq(p.x, 0)): break
        c = Circ(p, r)
        circles.append(c)
    return circles

#### #### #### ####

if __name__ == "__main__":
    filename = "output/img"
    circles = build()
    with open(f"{filename}.json", 'w') as f:
        data = {"cage": cage, "circles": [c.toJson() for c in circles]}
        json.dump(data, f)
    os.system(f"./draw.py {filename}")

