import os, json, numpy as np, cadquery as cq
from model import parts, W,L,H,E,TL,A,B,LW,LL,LH,OUT
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
def T(t): M=np.eye(4); M[:3,3]=t; return M
def R(cols): M=np.eye(4); M[:3,:3]=np.array(cols).T; return M   # cols = immagini degli assi locali X,Y,Z
I3=[(1,0,0),(0,1,0),(0,0,1)]
inst=[]
def add(part,M,step,offset,name,delay=0.0):
    inst.append(dict(part=part,M=M,step=step,off=list(map(float,offset)),name=name,delay=delay))
def node(cx,cy,cz,step):
    s=[1 if c==0 else -1 for c in (cx,cy,cz)]
    p=[cx*W,cy*L,cz*H]
    M=T(p)@np.diag([s[0],s[1],s[2],1.0])
    off=np.array([s[0],s[1],s[2]])*-90.0
    add("nodo_angolo",M,step,off,f"Nodo {'ABCDEFGH'[cx+2*cy+4*cz]}")
def pin_v(x,y,z_top,step,delay,bolt=False):   # perno verticale inserito dall'alto
    M=T([x,y,z_top+3])@R([(1,0,0),(0,-1,0),(0,0,-1)])
    add("bullone" if bolt else "perno",M,step,[0,0,90],"Bullone M8" if bolt else "Perno",delay)
def pin_h(x,y_face,z,inward,step,delay):      # perno orizzontale lungo Y
    sgn=1 if inward>0 else -1
    M=T([x,y_face-sgn*3,z])@R([(1,0,0),(0,0,-sgn),(0,sgn,0)])
    add("perno",M,step,[0,-sgn*90,0],"Perno",delay)

def width_edge(yc,zc,step,tow):
    ym=1 if yc<L/2 else -1
    add("trave_larghezza",T([E-TL,yc,zc]),step,[-0,ym*-120,0],"Trave larghezza")
    add("trave_larghezza",T([W-E+TL-LW,yc,zc]),step,[0,ym*-120,0],"Trave larghezza")
    add("manicotto_traino" if tow else "manicotto",T([W/2-E/2,yc,zc]),step,[0,ym*-160,0],"Manicotto di traino" if tow else "Manicotto")
    for x in (E-14, W-E+14): pin_v(x,yc,zc+A/2,step,0.6)
    for x in (W/2-E/2+14, W/2+E/2-14): pin_v(x,yc,zc+A/2,step,0.6,bolt=tow)
def height_edge(xc,yc,step):
    xm=1 if xc<W/2 else -1
    add("trave_altezza",T([xc,yc,E-TL])@R([(0,0,1),(1,0,0),(0,1,0)]),step,[xm*-120,0,0],"Trave altezza")
def zpins(xc,yc,step,delay):
    inward=1 if yc<L/2 else -1
    face=yc-inward*A/2
    for z in (E-14,H-E+14): pin_h(xc,face,z,inward,step,delay)
def length_edge(xc,zc,step):
    Rz=R([(0,1,0),(-1,0,0),(0,0,1)])
    xm=1 if xc<W/2 else -1
    add("trave_lunghezza",T([xc,E-TL,zc])@Rz,step,[xm*-130,0,0],"Trave lunghezza")
    add("trave_lunghezza",T([xc,L-E+TL-LL,zc])@Rz,step,[xm*-130,0,0],"Trave lunghezza")
    add("manicotto",T([xc,L/2-E/2,zc])@Rz,step,[xm*-170,0,0],"Manicotto")
    for y in (E-14,L-E+14,L/2-E/2+14,L/2+E/2-14): pin_v(xc,y,zc+A/2,step,0.6)

# passo 1: anteriore inferiore
node(0,0,0,1); node(1,0,0,1); width_edge(A/2,A/2,1,True)
# passo 2: montanti anteriori
height_edge(A/2,A/2,2); height_edge(W-A/2,A/2,2)
# passo 3: anteriore superiore
node(0,0,1,3); node(1,0,1,3); width_edge(A/2,H-A/2,3,True)
zpins(A/2,A/2,3,0.6); zpins(W-A/2,A/2,3,0.6)
# passo 4: telaio posteriore
for cx in (0,1):
    for cz in (0,1): node(cx,1,cz,4)
width_edge(L-A/2,A/2,4,False); width_edge(L-A/2,H-A/2,4,False)
height_edge(A/2,L-A/2,4); height_edge(W-A/2,L-A/2,4)
zpins(A/2,L-A/2,4,0.6); zpins(W-A/2,L-A/2,4,0.6)
# passo 5: travi longitudinali
for xc in (A/2,W-A/2):
    for zc in (A/2,H-A/2): length_edge(xc,zc,5)
# passo 6: staffe galleggianti
for xc,s in ((A/2,1),(W-A/2,-1)):
    for y in (E+35, L-E-35):
        add("staffa_galleggiante",T([xc,y,H-A/2])@np.diag([s,1,1,1.0]),6,[0,0,110],"Staffa galleggiante")
# esporta
data=[dict(part=i["part"],m=[float(v) for v in i["M"].flatten()],step=i["step"],off=i["off"],name=i["name"],delay=i["delay"]) for i in inst]
json.dump(data,open(os.path.join(OUT,"assembly.json"),"w"))
from collections import Counter
print(Counter(i["part"] for i in inst))

# ---- verifica interferenze (solo parti strutturali + perni) e STEP assemblato
def place(shape,M):
    t=gp_Trsf(); t.SetValues(*[float(v) for v in M[:3,:].flatten()])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped,t,True).Shape())
shapes=[]
for i in inst:
    p = "perno" if i["part"]=="bullone" else i["part"]
    shapes.append((i["name"],place(parts[p].val(),i["M"])))
bad=0
for a in range(len(shapes)):
    for b in range(a+1,len(shapes)):
        sa,sb=shapes[a][1],shapes[b][1]
        ba,bb=sa.BoundingBox(),sb.BoundingBox()
        if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: continue
        v=sa.intersect(sb).Volume()
        if v>1: bad+=1; print("INTERF",shapes[a][0],shapes[b][0],round(v,1))
print("interferenze:",bad)
comp=cq.Compound.makeCompound([s for _,s in shapes])
bb=comp.BoundingBox(); print("ingombro",round(bb.xlen),round(bb.ylen),round(bb.zlen))
cq.exporters.export(cq.Workplane().add(comp),os.path.join(OUT,"TELAIO_ASSEMBLATO.step"))
