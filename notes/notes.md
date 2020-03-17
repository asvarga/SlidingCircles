

## TODO

- what to do about solutions that violate our hypothesis like th 11 circles?
    - does this only happen in stuck packings?

- from some solution, find all reachable solutions
    - for mover in circles
        - if locked in place by touching anchors: continue
        - for anchor1 in touching anchors (just the 2 furthest apart)
            - A = anchors s.t. mover could touch them and anchor1
            - B = all legal points touching anchor1 and some anchor2 ∈ A
            - sort A+B+mover by angle from anchor1
            - move mover to either side of the obstacle to its left/right
        + OR
        - find all positions only moving this circle by tracing around perimeter until back where started
            - use above technique but only use 1 left/right-most anchor

- mod over same circle moving multiple times

- perf
    - find overlaps faster
        - kd-trees?
        - a tangency graph on the circles/regions?
    - minimize copying
- solve 13 puzzle (currently 89/91)

## FIX


## OLD CODE

```python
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
```











```python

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
```


```python
        # for reg in list(regions): # copied
        #     if eq(r, reg.c.r): circles.add(reg.c)
        #     if lt(r, reg.c.r):
        #         L = len(reg.anchors)
        #         regions.remove(reg)
        #         # print(f"reg : {reg}")
        #         for i in range(L):
        #             a1 = reg.anchors[i]
        #             a2 = reg.anchors[(i+1)%L]
        #             c = touch2(a1, a2, r)
        #             if legal(c):
        #                 circles.add(c)
        #                 addRegs = set()
        #                 for j in range(L):
        #                     b1 = reg.anchors[j]
        #                     b2 = reg.anchors[(j+1)%L]
        #                     c2 = touch3(b1, b2, c)
        #                     if legal(c2): addRegs.add(Region(c2, [b1, b2, c]))
        #                 regions.update(addRegs)
        #                 helper(mode)
        #                 # if mode==ONESHOT: raise Solution
        #                 regions.difference_update(addRegs)
        #                 circles.remove(c)
        #         regions.add(reg)
        #         # if mode==ONESHOT: raise Solution

```