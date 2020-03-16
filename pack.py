#! /usr/local/bin/pypy3

from math import sqrt, atan2, sin, cos, pi
from copy import copy
import random
import os
import json

#### #### #### ####

cage = 750

TOL = 1000*1000
def eq(x, y): return abs(x-y) < 1/TOL
def ne(x, y): return not eq(x, y)
def gt(x, y): return x > y and ne(x, y)
def ge(x, y): return x > y or eq(x, y)
def lt(x, y): return x < y and ne(x, y)
def le(x, y): return x < y or eq(x, y)
def zero(x): return eq(x, 0)
def one(x): return eq(x, 1)
def sq(x): return x*x
def d2(p1, p2): return (p1-p2).mag2()
def rnd(x, prec=TOL): return round(x*prec)/prec
def overlap(c1, c2): return lt(d2(c1.p, c2.p), sq(c1.r + c2.r))

class Pt:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def mag2(self): return sq(self.x)+sq(self.y)
    def tup(self): return (self.x, self.y)
    def __eq__(self, other): return eq(self.x, other.x) and eq(self.y, other.y)
    def __add__(self, other): return Pt(self.x+other.x, self.y+other.y)
    def __sub__(self, other): return Pt(self.x-other.x, self.y-other.y)
    def __mul__(self, other): return Pt(self.x*other, self.y*other)
    def __truediv__(self, other): return Pt(self.x/other, self.y/other)
    def __repr__(self): return f"p({rnd(self.x, 1000)}, {rnd(self.y, 1000)})"
    def __hash__(self): return hash((rnd(self.x), rnd(self.y)))
    def toJson(self): return {"x": self.x, "y": self.y}
    @classmethod
    def fromJson(cls, js): return cls(js['x'], js['y']) 
class Circ:
    def __init__(self, p, r, s=0):
        self.p = p
        self.r = r
        self.s = s
    def sets(self, s):
        self.s = s
        return self
    def __eq__(self, other): return self.p == other.p and eq(self.r, other.r)
    def __repr__(self): return f"c({self.p}, {rnd(self.r, 1000)})"
    def toJson(self):
        ret = {"p": self.p.toJson(), "r": self.r}
        if self.s: ret["s"] = self.s
        return ret
    def __hash__(self): return hash((self.p, rnd(self.r)))
    @classmethod
    def fromJson(cls, js): return cls(Pt.fromJson(js['p']), js['r'], js.get('s'))
WALLS = N, E, S, W = "NESW"
class Region:
    def __init__(self, c, anchors):
        self.c = c              # max circle that can fit
        self.anchors = tuple(anchors)  # anchors this is touching (at least 3, going CW)
    def __eq__(self, other): return self.c == other.c
    def __repr__(self): return f"r({self.c}, {self.anchors})"
    # def __hash__(self): return hash((self.c, self.anchors))
    def __hash__(self): return hash(self.c)    # only use circle
class Solution(Exception):
    def __init__(self, value=None): self.value = value

#### #### #### ####

def touchCC(c1, c2, r):
    d_2 = d2(c1.p, c2.p)
    if (lt(sq(c1.r+c2.r+2*r), d_2)): return None # can't reach both
    if (eq(sq(c1.r+c2.r+2*r), d_2)): # exact fit
        return Circ((c1.p*c1.r+c2.p*c2.r)/(c1.r+c2.r), r)   # TODO: test
    d = sqrt(d_2)
    e1 = c1.r+r
    e1_2 = sq(e1)
    e2 = c2.r+r
    e2_2 = sq(e2)
    e = (e1_2-e2_2+d_2)/(2*d)
    h = sqrt(e1_2-sq(e))
    angle = atan2(c2.p.y-c1.p.y, c2.p.x-c1.p.x) # TODO: avoid angles
    m = Pt(c1.p.x+e*cos(angle), c1.p.y+e*sin(angle))
    return Circ(Pt(m.x-h*sin(angle), m.y+h*cos(angle)), r)
def touchCW(c, w, r):
    q = 1
    if isinstance(w, Circ): c, w, q = w, c, -1
    def helper(d):
        if (lt(c.r+2*r, d)): return -1  # can't reach wall
        if (eq(c.r+2*r, d)): return 0  # exact fit
        return sqrt(sq(c.r+r)-sq(d-r))  # 2 solutions
    if w == N:
        side = helper(c.p.y)
        if (side > -1): return Circ(Pt(c.p.x+side*q, r), r)
    if w == E:
        side = helper(cage-c.p.x)
        if (side > -1): return Circ(Pt(cage-r, c.p.y+side*q), r)
    if w == S:
        side = helper(cage-c.p.y)
        if (side > -1): return Circ(Pt(c.p.x-side*q, cage-r), r)
    if w == W:
        side = helper(c.p.x)
        if (side > -1): return Circ(Pt(r, c.p.y-side*q), r)
def touchWW(w1, w2, r): 
    if set([w1, w2]) == set([W, N]):
        return Circ(Pt(r, r), r)
    elif set([w1, w2]) == set([E, S]):
        return Circ(Pt(cage-r, cage-r), r)
    elif set([w1, w2]) == set([N, E]):
        return Circ(Pt(cage-r, r), r)
    elif set([w1, w2]) == set([S, W]):
        return Circ(Pt(r, cage-r), r)
def touch2(a1, a2, r):
    case = isinstance(a1, Circ) + isinstance(a2, Circ)
    if case == 0: return touchWW(a1, a2, r) 
    elif case == 1: return touchCW(a1, a2, r)
    else: return touchCC(a1, a2, r)

def touchCCC(c1, c2, c3):
    # Find constant of circle #2- cirlce #1
    K_a = -c1.r**2+c2.r**2+c1.p.x**2-c2.p.x**2+c1.p.y**2-c2.p.y**2
    # Find constant of circle #3- cirlce #1
    K_b = -c1.r**2+c3.r**2+c1.p.x**2-c3.p.x**2+c1.p.y**2-c3.p.y**2
    # Find constants of [x=A_0+A_1*r, y=B_0+B_1*r]
    D = c1.p.x*(c2.p.y-c3.p.y)+c2.p.x*(c3.p.y-c1.p.y)+c3.p.x*(c1.p.y-c2.p.y)
    if zero(D): return None
    A_0 = (K_a*(c1.p.y-c3.p.y)+K_b*(c2.p.y-c1.p.y))/(2*D)
    B_0 = -(K_a*(c1.p.x-c3.p.x)+K_b*(c2.p.x-c1.p.x))/(2*D)
    A_1 = -(c1.r*(c2.p.y-c3.p.y)+c2.r*(c3.p.y-c1.p.y)+c3.r*(c1.p.y-c2.p.y))/D
    B_1 = (c1.r*(c2.p.x-c3.p.x)+c2.r*(c3.p.x-c1.p.x)+c3.r*(c1.p.x-c2.p.x))/D
    # Find constants of C_0 + 2*C_1*r + C_2**2 = 0
    C_0 = A_0**2-2*A_0*c1.p.x+B_0**2-2*B_0*c1.p.y-c1.r**2+c1.p.x**2+c1.p.y**2
    C_1 = A_0*A_1-A_1*c1.p.x+B_0*B_1-B_1*c1.p.y-c1.r
    C_2 = A_1**2+B_1**2-1
    # Solve for r
    if C_1**2-C_0*C_2 < 0: return None
    r = 0
    if C_2 == 0: r = -C_0/C_1/2
    else: r = (-sqrt(C_1**2-C_0*C_2)-C_1)/C_2 
    if r < 0: return None
    # Solve for [x,y]
    x = A_0+A_1*r
    y = B_0+B_1*r
    return Circ(Pt(x, y), r)
def touchCCW(c1, c2, w):
    # print(f"(c1, c2, w) : {(c1, c2, w)}")
    if not isinstance(c1, Circ): c1, c2, w = c2, w, c1
    elif not isinstance(c2, Circ): c1, c2, w = w, c1, c2
    
    # helper assumes using y=0 line (N)
    def helper(c1, c2):
        dx = c1.p.x - c2.p.x
        ry1 = (c1.r+c1.p.y)
        ry2 = (c2.r+c2.p.y)
        A = 1/ry2 - 1/ry1
        B = 2*dx/ry1
        C = (c2.p.y**2-c2.r**2)/ry2 - (dx**2+c1.p.y**2-c1.r**2)/ry1
        x = 0
        if A == 0:  # linear
            x = -C/B
        else:       # quadratic
            disc = B**2-4*A*C
            if disc < 0: return None
            x = (-B+sqrt(disc))/(2*A)
        r = ((dx-x)**2+c1.p.y**2-c1.r**2)/(2*ry1)
        # rr = (x**2+c2.p.y**2-c2.r**2)/(2*ry2)
        return Circ(Pt(c2.p.x+x, r), r)
    if w == N: return helper(c1, c2)
    elif w == S:
        c1 = Circ(Pt(cage-c1.p.x, cage-c1.p.y), c1.r)
        c2 = Circ(Pt(cage-c2.p.x, cage-c2.p.y), c2.r)
        c = helper(c1, c2)
        return Circ(Pt(cage-c.p.x, cage-c.p.y), c.r)
    elif w == W:
        c1 = Circ(Pt(cage-c1.p.y, c1.p.x), c1.r)
        c2 = Circ(Pt(cage-c2.p.y, c2.p.x), c2.r)
        c = helper(c1, c2)
        return Circ(Pt(c.p.y, cage-c.p.x), c.r)
    elif w == E:
        c1 = Circ(Pt(c1.p.y, cage-c1.p.x), c1.r)
        c2 = Circ(Pt(c2.p.y, cage-c2.p.x), c2.r)
        c = helper(c1, c2)
        return Circ(Pt(cage-c.p.y, c.p.x), c.r)
def touchCWW(c, w1, w2):
    if isinstance(w1, Circ): c, w1, w2 = w1, w2, c
    elif isinstance(w2, Circ): c, w1, w2 = w2, c, w1

    # helper assumes w1, w2 = W, N; returns radius
    def helper(c, inner=True):
        A = 1
        B = -2*(c.p.x+c.p.y+c.r)
        C = c.p.x**2+c.p.y**2-c.r**2
        disc = B**2-4*A*C
        if disc < 0: return None
        sign = -1 if inner else 1
        return (-B+sign*sqrt(disc))/(2*A)
    if set([w1, w2]) == set([W, N]):
        r = helper(c, w1==W)
        return Circ(Pt(r, r), r)
    elif set([w1, w2]) == set([E, S]):
        r = helper(Circ(Pt(cage-c.p.x, cage-c.p.y), c.r), w1==E)
        return Circ(Pt(cage-r, cage-r), r)
    elif set([w1, w2]) == set([N, E]):
        r = helper(Circ(Pt(c.p.y, cage-c.p.x), c.r), w1==N)
        return Circ(Pt(cage-r, r), r)
    elif set([w1, w2]) == set([S, W]):
        r = helper(Circ(Pt(cage-c.p.y, c.p.x), c.r), w1==S)
        return Circ(Pt(r, cage-r), r)
def touchWWW(c1, c2, c3): return Circ(Pt(cage/2, cage/2), cage/2)
def touch3(a1, a2, a3):
    case = isinstance(a1, Circ) + isinstance(a2, Circ) + isinstance(a3, Circ)
    if case == 0: return touchWWW(a1, a2, a3) 
    elif case == 1: return touchCWW(a1, a2, a3)
    elif case == 2: return touchCCW(a1, a2, a3)
    else: return touchCCC(a1, a2, a3)

ANGLE = { N: -pi/2, E: 0.0, S: pi/2, W: pi }
def angleTo(c, a): return atan2(a.p.y-c.p.y, a.p.x-c.p.x) if isinstance(a, Circ) else ANGLE[a] 

#### #### #### ####

def build(radii=None):
    radii = radii or []
    circles = set()
    regions = {}    # Circ |-> Region

    def legal(c):
        if not c: return False
        # check walls
        if lt(c.p.x, c.r) or gt(c.p.x, cage-c.r) or lt(c.p.y, c.r) or gt(c.p.y, cage-c.r): return False
        for c2 in circles:
            # check circles
            if overlap(c, c2): return False
        return True
    def addReg(reg, d):
        if reg.c in d:
            anchors = list(set(reg.anchors)|set(d[reg.c].anchors))
            anchors.sort(key=(lambda a: angleTo(reg.c, a)))
            d[reg.c] = Region(reg.c, anchors)
        else:
            d[reg.c] = reg       
    def remReg(reg, d):
        del d[reg.c]

    c = Circ(Pt(cage/2, cage/2), cage/2)
    reg = Region(c, WALLS)  # central region touching all 4 walls
    addReg(reg, regions)

    save = []

    def helper(fuel=None):
        # raise Solution
        if not radii: raise Solution # found! poor man's continuation
        r = radii.pop()
        options = {} # Circ |-> Region
        for reg in regions.values():
            if eq(r, reg.c.r): addReg(reg, options)
            if lt(r, reg.c.r):
                L = len(reg.anchors)
                for i in range(L):
                    a1 = reg.anchors[i]
                    a2 = reg.anchors[(i+1)%L]
                    c = touch2(a1, a2, r)
                    if legal(c): addReg(Region(c, [a1, a2]), options)
        for c, opt in options.items():

            # view = c.p.x > 708
            # if view: print(f"opt : {opt}")
            regCopy = copy(regions)
            L = len(opt.anchors)
            for i in range(L):
                a1 = opt.anchors[i]
                a2 = opt.anchors[(i+1)%L]
                c2 = touch3(a1, a2, c) # why don't we need the other order?
                if legal(c2): addReg(Region(c2, [a1, a2, c]), regions) 
                # c2 = touch3(a2, a1, c) # why don't we need the other order?
                # if legal(c2): addReg(Region(c2, [a2, a1, c]), regions)            
            for reg in regCopy.values():
                if overlap(c, reg.c):
                    # if view: print(f"reg : {reg}")
                    remReg(reg, regions)
                    L = len(reg.anchors)
                    # if view: print(f"L : {L}")
                    for i in range(L):
                        # view2 = view and (i==2)
                        a1 = reg.anchors[i]
                        a2 = reg.anchors[(i+1)%L]
                        # if view2: print("start")
                        c2 = touch3(a1, a2, c)
                        # if view2: print("end")
                        # if view2: 
                        #     # save.append(a1)
                        #     # save.append(a2)
                        #     # save.append(c)
                        #     save.append(c2)
                        #     print(f"i : {i}")
                        #     print(f"a1 : {a1}")
                        #     print(f"a2 : {a2}")
                        #     print(f"c : {c}")
                        #     print(f"c2 : {c2}")
                        if legal(c2): 
                            # if view2: print("legal")
                            addReg(Region(c2, [a1, a2, c]), regions)
            circles.add(c)
            helper(fuel)
            # if fuel: raise Solution
            circles.remove(c)
            regions.clear()
            regions.update(regCopy)

        # fails = fails + 1
        if fuel: 
            fuel[0] -= 1
            if not fuel[0]: raise Solution
        radii.append(r)

    try: helper([1])
    except Solution: pass # found!
    # except ZeroDivisionError: pass

    # for r in regions.values():
    #     if r.c.r < cage/10:
    #         print(r)

    return [c.sets(0) for c in circles] + [r.c.sets(1) for r in regions.values()] + [c.sets(2) for c in save]
    


#### #### #### ####

if __name__ == "__main__":

    # radii = [cage/6]*1
    # radii = [cage/10]*25
    # radii = [cage/14]*50       # oops gotta do outer circles
    # radii = [sqrt(i)*(cage/18.5901) for i in range(1,14) if i != 2]   # 89/91 points
    # random.shuffle(radii)
    radii = (lambda r, s, c: [r*s/(s+i) for i in range(c, 0, -1)])(117, 13, 100)
    # radii = [cage/4]*2+[cage/18]*20
    # radii.reverse()

    # print(f"radii : {radii}")
    circles = build(radii)
    # print(f"circles : {circles}")
    
    filename = "output/img"
    with open(f"{filename}.json", 'w') as f:
        data = {
            "cage": cage, 
            "circles": [c.toJson() for c in circles]
        }
        json.dump(data, f)
    os.system(f"./draw.py {filename}")

