import numpy as np, json
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"physics_race_01";O.mkdir(exist_ok=True)
g=9.81;a=1.25;X=np.pi*a;H=2*a
u=np.linspace(0,1,20001)**2
tracks=[]
for name,label,color in [("straight","Straight","#5CC8FC"),("shallow","Gentle start","#FFBC62"),("cycloid","Cycloid","#65E5BC")]:
    if name=="straight":
        x=X*u;y=H*u;t=np.sqrt(u)*2*np.hypot(X,H)/np.sqrt(2*g*H)
    elif name=="shallow":
        x=X*u;y=H*(.2*u+.8*u*u)
        t=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y))/np.sqrt(g*(y[1:]+y[:-1])))]
    else:
        theta=np.pi*u;x=a*(theta-np.sin(theta));y=2*a*np.sin(theta/2)**2;t=theta*np.sqrt(a/g)
    length=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    indices=np.linspace(0,len(u)-1,1001).astype(int)
    tracks.append(dict(id=name,label=label,color=color,time=float(t[-1]),length=float(length[-1]),
                       x=x[indices].tolist(),y=y[indices].tolist(),t=t[indices].tolist(),s=length[indices].tolist()))
data=dict(g=g,x=X,drop=H,finish_speed=np.sqrt(2*g*H),tracks=tracks,
          assumptions="Point beads sliding frictionlessly from rest under constant gravity on ideal constrained paths; no air drag.",
          source="MIT OpenCourseWare Calculus, Chapter 12.6, Brachistochrone; https://ocw.mit.edu/courses/res-18-001-calculus-fall-2023/")
(O/"race_data.json").write_text(json.dumps(data,indent=2),encoding="utf8")
for p in tracks:print(p["id"],p["time"],p["length"])
assert tracks[2]["time"]<tracks[0]["time"]<tracks[1]["time"]
