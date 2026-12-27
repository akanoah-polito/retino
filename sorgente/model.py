import cadquery as cq, json, math, os
OUT = os.environ.get("TELAIO_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output"))
os.makedirs(OUT, exist_ok=True)
_P = json.loads(os.environ.get("TELAIO_PARAM", "{}"))   # impostato da genera_telaio.py
# ---- parametri (mm)
W,L,H = _P.get("W",500.0), _P.get("L",350.0), _P.get("H",250.0)     # ingombro esterno telaio: larghezza (X), lunghezza (Y, verso traino), altezza (Z)
A   = 40.0   # lato manicotti/bracci
ARM = 30.0   # lunghezza bracci del nodo
C   = 40.0   # cubo centrale nodo
E   = C+ARM  # 70
SOCK= 30.0   # sede quadrata
DEP = 28.0   # profondità sede
T   = _P.get("T",29.4)   # tenone (gioco 0.3 per lato)
TL  = 27.5   # lunghezza tenone
B   = 34.0   # sezione trave
HOLE= 8.3    # foro perno
PIN = 7.8    # perno
CH  = 1.0    # smussi

def sq_tube_socket(wp_solid, axis_len_pos, open_face):  # helper unused
    pass

# lunghezze travi ricavate dall'ingombro
LW = (W-2*E-E)/2 + 2*TL      # mezza trave larghezza (tra nodo e manicotto)
LL = (L-2*E-E)/2 + 2*TL      # mezza trave lunghezza
LH = H-2*E + 2*TL            # trave altezza

# ---------- NODO (angolo) ----------
def make_node():
    n = cq.Workplane("XY").box(C,C,C,centered=False)
    n = n.union(cq.Workplane("XY").box(ARM,A,A,centered=False).translate((C,0,0)))
    n = n.union(cq.Workplane("XY").box(A,ARM,A,centered=False).translate((0,C,0)))
    n = n.union(cq.Workplane("XY").box(A,A,ARM,centered=False).translate((0,0,C)))
    n = n.edges().chamfer(CH)
    o=(A-SOCK)/2
    n = n.cut(cq.Workplane("XY").box(DEP,SOCK,SOCK,centered=False).translate((E-DEP,o,o)))
    n = n.cut(cq.Workplane("XY").box(SOCK,DEP,SOCK,centered=False).translate((o,E-DEP,o)))
    n = n.cut(cq.Workplane("XY").box(SOCK,SOCK,DEP,centered=False).translate((o,o,E-DEP)))
    hp=E-14
    n = n.cut(cq.Workplane("XY").circle(HOLE/2).extrude(A+2).translate((hp,A/2,-1)))          # braccio X: foro verticale
    n = n.cut(cq.Workplane("XY").circle(HOLE/2).extrude(A+2).translate((A/2,hp,-1)))          # braccio Y: foro verticale
    n = n.cut(cq.Workplane("YZ").circle(HOLE/2).extrude(A+2).translate((-1,A/2,hp)))          # braccio Z: foro lungo X
    n = n.cut(cq.Workplane("XZ").circle(HOLE/2).extrude(-(A+2)).translate((A/2,-1,hp)))       # braccio Z: foro lungo Y
    return n

# ---------- TRAVE (lungo X locale, sezione centrata) ----------
def make_beam(Lb, label):
    b = cq.Workplane("YZ").rect(B,B).extrude(Lb).edges("|X").fillet(2)
    ring = cq.Workplane("YZ").rect(B+2,B+2).rect(T,T).extrude(TL)
    b = b.cut(ring).cut(ring.translate((Lb-TL,0,0)))
    b = b.edges("|X").edges(cq.selectors.BoxSelector((-1,-T/2-0.1,-T/2-0.1),(TL+0.1,T/2+0.1,T/2+0.1))).fillet(0.8) if False else b
    b = b.faces("<X").chamfer(1.5).faces(">X").chamfer(1.5)
    for x in (TL-14, Lb-TL+14):
        b = b.cut(cq.Workplane("XY").circle(HOLE/2).extrude(B+2).translate((x,0,-B/2-1)))
    txt = cq.Workplane("XY").workplane(offset=B/2-0.6).center(Lb/2,0).text(label,8,1.2,kind="bold",halign="center",valign="center")
    b = b.cut(txt)
    return b

# ---------- MANICOTTO ----------
def make_coupler(tow=False):
    m = cq.Workplane("YZ").rect(A,A).extrude(E).edges("|X").fillet(3)
    if tow:
        lug = (cq.Workplane("XY").center(E/2,-A/2-22).rect(40,44).extrude(14).translate((0,0,-7))
               .edges("|Z").fillet(6))
        m = m.union(lug)
        # nervature
        for x in (E/2-17, E/2+17):
            rib = (cq.Workplane("YZ").polyline([(-A/2,-A/2+2),(-A/2-30,-7),(-A/2-30,7),(-A/2,A/2-2)]).close()
                   .extrude(5).translate((x-2.5,0,0)))
            m = m.union(rib)
        m = m.cut(cq.Workplane("XY").circle(7).extrude(30).translate((E/2,-A/2-30,-15)))
    m = m.edges("not |X").chamfer(0.8) if not tow else m
    m = m.cut(cq.Workplane("YZ").rect(SOCK,SOCK).extrude(DEP))
    m = m.cut(cq.Workplane("YZ").rect(SOCK,SOCK).extrude(DEP).translate((E-DEP,0,0)))
    for x in (14, E-14):
        m = m.cut(cq.Workplane("XY").circle(HOLE/2).extrude(A+2).translate((x,0,-A/2-1)))
    return m

# ---------- PERNO ----------
def make_pin():
    p = cq.Workplane("XY").circle(7).extrude(3)
    p = p.union(cq.Workplane("XY").circle(PIN/2).extrude(48).translate((0,0,3)))
    p = p.faces(">Z").chamfer(0.8)
    p = p.cut(cq.Workplane("XZ").circle(1.6).extrude(10,both=True).translate((0,0,3+A+3.5)))
    p = p.cut(cq.Workplane("XY").box(20,10,60,centered=(True,False,False)).translate((0,-3.3-10,-1)))  # lato piatto per stampa sdraiata
    return p

# ---------- PROVINO DI TOLLERANZA ----------
def make_test():
    blk = cq.Workplane("XY").box(A,A,34,centered=(True,True,False)).edges("|Z").fillet(3)
    blk = blk.cut(cq.Workplane("XY").rect(SOCK,SOCK).extrude(DEP).translate((0,0,34-DEP)))
    blk = blk.cut(cq.Workplane("YZ").circle(HOLE/2).extrude(A+2).translate((-A/2-1,0,34-14)))
    stub = make_beam(2*TL+20,"T").translate((60,0,B/2))
    return blk.union(stub) if False else (blk, stub)

# ---------- STAFFA GALLEGGIANTE (clip sulla trave + anello per tubo Ø60) ----------
def make_float_clip():
    w=25
    sad = cq.Workplane("XZ").rect(B+8,B+8).extrude(w/2,both=True)
    sad = sad.cut(cq.Workplane("XZ").rect(B+0.6,B+0.6).extrude(w,both=True))
    sad = sad.cut(cq.Workplane("XY").box(B-6,w+2,6).translate((0,0,-(B+8)/2+2)))   # apertura a scatto sotto
    ring_c = -(B+8)/2-36
    ring = cq.Workplane("XZ").circle(38).extrude(w/2,both=True).translate((ring_c,0,0))
    ring = ring.cut(cq.Workplane("XZ").circle(31).extrude(w,both=True).translate((ring_c,0,0)))
    ring = ring.cut(cq.Workplane("XY").box(30,w+2,30).translate((ring_c-30,0,0)))  # apertura per inserire il tubo
    arm = cq.Workplane("XY").box(12,w,20).translate((-(B+8)/2-2,0,0))
    c = sad.union(arm).union(ring)
    return c

parts = {
 "nodo_angolo": make_node(),
 "trave_larghezza": make_beam(LW,"W"),
 "trave_lunghezza": make_beam(LL,"L"),
 "trave_altezza":   make_beam(LH,"H"),
 "manicotto":       make_coupler(False),
 "manicotto_traino":make_coupler(True),
 "perno":           make_pin(),
 "staffa_galleggiante": make_float_clip(),
}
_b,_s = make_test()
parts["provino_sede"] = _b
parts["provino_tenone"] = _s
info={}
for k,v in parts.items():
    s=v.val()
    bb=s.BoundingBox()
    info[k]={"vol_cm3":round(s.Volume()/1000,1),"bbox":[round(bb.xlen,1),round(bb.ylen,1),round(bb.zlen,1)],"valid":s.isValid()}
    cq.exporters.export(v, f"{OUT}/{k}.stl", tolerance=0.05, angularTolerance=0.15)
    cq.exporters.export(v, f"{OUT}/{k}.step")
json.dump(info,open(f"{OUT}/info.json","w"),indent=1)
