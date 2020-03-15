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
    def __mul__(self, other): return Pt(self.x*other, self.y*other)
    def __div__(self, other): return Pt(self.x/other, self.y/other)
    def __repr__(self): return f"p({rnd(self.x)}, {rnd(self.y)})"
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
    def __repr__(self): return f"c({self.p}, {rnd(self.r)})"
    def toJson(self):
        ret = {"p": self.p.toJson(), "r": self.r}
        if self.s: ret["s"] = self.s
        return ret
    @classmethod
    def fromJson(cls, js): return cls(Pt.fromJson(js['p']), js['r'], js.get('s'))
WALLS = N, E, S, W = "NESW"
class Region:
    def __init__(self, c, anchors):
        self.c = c              # max circle that can fit
        self.anchors = anchors  # anchors this is touching (at least 3, going CW)
    def __eq__(self, other): return self.c == other.c
    def __repr__(self): return f"r({self.c}, {self.anchors})"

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
        if (side > -1): 
            places.append(Pt(r, c1.p.y+side))
            places.append(Pt(r, c1.p.y-side))
        side = touchWC(cage-c1.p.x, c1.r, r)
        if (side > -1): 
            places.append(Pt(cage-r, c1.p.y+side))
            places.append(Pt(cage-r, c1.p.y-side))
        side = touchWC(c1.p.y, c1.r, r) 
        if (side > -1): 
            places.append(Pt(c1.p.x+side, r))
            places.append(Pt(c1.p.x-side, r))
        side = touchWC(cage-c1.p.y, c1.r, r)
        if (side > -1): 
            places.append(Pt(c1.p.x+side, cage-r))
            places.append(Pt(c1.p.x-side, cage-r))
        
        for c2 in circles[i1+1:]:
            e, h = touchCC(c1, c2, r)
            if (e > -1):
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
def touchCW(a1, a2, r):
    c, w, q = a1, a2, 1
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
def touchWW(a1, a2, r): print("touchWW")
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
    r = (-sqrt(C_1**2-C_0*C_2)-C_1)/C_2
    if r < 0: return None
    # Solve for [x,y]
    x = A_0+A_1*r
    y = B_0+B_1*r
    return Circ(Pt(x, y), r)
def touchCCW(c1, c2, w):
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
    elif w == E:
        c1 = Circ(Pt(cage-c1.p.y, c1.p.x), c1.r)
        c2 = Circ(Pt(cage-c2.p.y, c2.p.x), c2.r)
        c = helper(c1, c2)
        return Circ(Pt(c.p.y, cage-c.p.x), c.r)
    elif w == W:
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


    print("touchCWW")
def touchWWW(c1, c2, c3): return Circ(Pt(cage/2, cage/2), cage/2)
def touch3(a1, a2, a3):
    case = isinstance(a1, Circ) + isinstance(a2, Circ) + isinstance(a3, Circ)
    if case == 0: return touchWWW(a1, a2, a3) 
    elif case == 1: return touchCWW(a1, a2, a3)
    elif case == 2: return touchCCW(a1, a2, a3)
    else: return touchCCC(a1, a2, a3)

def build():
    circles = []
    R = 101
    S = 13
    
    circles.append(Circ(Pt(cage/2, cage/2), cage/4))
    
    for i in range(400):
        r = R*S/(S+i)
        # r = i==0 ? 20*(1+sqrt(1/2))/(1-sqrt(1/2)) : 20
        # r = 17
        p = placeCircle(r, circles) 
        if (eq(p.x, 0)): break
        c = Circ(p, r)
        circles.append(c)
    return circles

def build2():
    circles = []
    regions = []

    def xy(): return random.random()*cage#/2+cage/4
    def r1(): return random.random()*cage/12+cage/12
    def r2(): return cage/2-random.random()*cage/12
    def c(): return Circ(Pt(xy(), xy()), r1())
    # circles.append(c())
    # circles.append(c())
    # circles.append(c())

    SW = Circ(Pt(0, cage), r2())
    NW = Circ(Pt(0, 0), r2())
    NE = Circ(Pt(cage, 0), r2())
    SE = Circ(Pt(cage, cage), r2())

    c1 = Circ(Pt(cage*0.75, cage*0.8), cage*0.2)
    c2 = Circ(Pt(cage*0.25, cage*0.2), cage*0.1)
    # circles += [SW, NW, NE]
    # anchors = [SW, NW, NE]
    # circles += [SE, SW]#, NW, NE]
    # anchors = [SE, SW, N]
    circles += [c1, c2]
    anchors = [c1, c2, N]

    # c = touch3(*anchors)
    # print(f"c : {c}")
    # if c:
    #     reg = Region(c, anchors)
    #     circles.append(c.sets(3))
    
    circles.append(touch3(N, E, S).sets(1))

    circles.append(touch3(c1, c2, N).sets(3))
    circles.append(touch3(c2, c1, S).sets(3))
    circles.append(touch3(c2, c1, E).sets(3))
    circles.append(touch3(c1, c2, W).sets(3))

    circles.append(touch3(c2, W, N).sets(2))
    circles.append(touch3(c2, E, S).sets(2))
    circles.append(touch3(c2, N, E).sets(2))
    circles.append(touch3(c2, S, W).sets(2))


        # r = r1()
        # print(f"r : {r}")

        # if eq(r, reg.c.r): circles.append(reg.c)
        # if lt(r, reg.c.r):
        #     L = len(reg.anchors)
        #     for i in range(L):
        #         a1 = reg.anchors[i]
        #         a2 = reg.anchors[(i+1)%L]
        #         c = touch2(a1, a2, r)
        #         print(f"c : {c}")
        #         if c: circles.append(c.sets(4))


    # circles.append(Circ(Pt(0, 0), 100, 2))

    # regions.append(Region(Circ(Pt(cage/2, cage/2), cage/2), WALLS))
    # reg = regions[0]
    # r = r()
    # if eq(r, reg.c.r): circles.append(reg.c)
    # if lt(r, reg.c.r):
    #     L = len(reg.anchors)
    #     for i in range(L):
    #         a1 = reg.anchors[i]
    #         a2 = reg.anchors[(i+1)%L]
    #         print(f"a1 : {a1}")
    #         print(f"a2 : {a2}")

    return circles


#### #### #### ####

if __name__ == "__main__":
    filename = "output/img"
    circles = build2()
    print(f"circles : {circles}")
    with open(f"{filename}.json", 'w') as f:
        data = {
            "cage": cage, 
            "circles": [c.toJson() for c in circles]
        }
        json.dump(data, f)
    os.system(f"./draw.py {filename}")

