import bpy, math, json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;O=R/"physics_race_01"
D=json.loads((O/"race_data.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE";s.render.resolution_x=540;s.render.resolution_y=780;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=121;s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
s.view_settings.view_transform="AgX"
try:s.view_settings.look="AgX - Medium High Contrast"
except:pass
try:s.eevee.taa_render_samples=24
except:pass
s.world=bpy.data.worlds.new("Studio");s.world.use_nodes=True
s.world.node_tree.nodes["Background"].inputs[0].default_value=(.32,.39,.47,1)
s.world.node_tree.nodes["Background"].inputs[1].default_value=.45
def mat(n,c,m=0,r=.35):
    a=bpy.data.materials.new(n);a.use_nodes=True;p=a.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*c,1);p.inputs["Metallic"].default_value=m;p.inputs["Roughness"].default_value=r
    return a
def box(n,loc,dim,m,bev=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bev:
        b=o.modifiers.new("Edge radii","BEVEL");b.width=bev;b.segments=3;o.modifiers.new("Normals","WEIGHTED_NORMAL")
    return o
def wire(n,pts,rad,m):
    c=bpy.data.curves.new(n,"CURVE");c.dimensions="3D";c.resolution_u=12;c.bevel_depth=rad;c.bevel_resolution=5
    sp=c.splines.new("POLY");sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
back=mat("Dark blue-black board",(.025,.045,.068),.23,.56)
panel=mat("Inset slate",(.045,.079,.10),.12,.63)
border=mat("Precision anodized edge",(.15,.22,.26),.65,.34)
white=mat("Satin ivory ceramic",(.86,.9,.91),.11,.26)
box("Studio",(0,1.0,5.5),(200,.2,200),back,0)
X=D["x"];H=D["drop"];x0=-X/2
colors=[(.045,.42,.78),(.96,.40,.035),(.045,.70,.43)]
def interp(t,ts,vs):
    import bisect
    i=bisect.bisect_left(ts,t)
    if i<=0:return vs[0]
    if i>=len(ts):return vs[-1]
    z=(t-ts[i-1])/(ts[i]-ts[i-1]);return vs[i-1]*(1-z)+vs[i]*z
for i,p in enumerate(D["tracks"]):
    base=(2-i)*3.42+.35
    m=mat(p["id"]+" enamel",colors[i],.52,.24)
    bm=mat(p["id"]+" bead",colors[i],.38,.17)
    box("Precision panel "+p["id"],(0,.25,base+1.44),(5.75,.22,3.20),panel,.12)
    # Quiet reference marks: same start and finish height in each panel.
    for j in range(6):
        z=base+.15+j*H/5
        box("Height guide", (0,.098,z),(4.70,.014,.008),border,.0)
    pts=[(x0+x,-.15,base+.28+H-y) for x,y in zip(p["x"],p["y"])]
    wire(p["id"]+" ideal guide wire",pts,.043,m)
    for x,z in [pts[0][::2],pts[-1][::2]]:
        box("Wire mounting bracket",(x,.075,z),(.11,.42,.13),border,.02)
    # A bead slides along the guide; ideal physics is calculated separately.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.175,location=pts[0])
    b=bpy.context.object;b.name=p["id"]+" bead";b.data.materials.append(bm)
    for q in b.data.polygons:q.use_smooth=True
    for f in range(1,122):
        t=max(0,(f-1)/120*2.10)
        b.location=(x0+interp(t,p["t"],p["x"]),-.15,base+.28+H-interp(t,p["t"],p["y"]))
        b.keyframe_insert(data_path="location",frame=f)
def light(n,loc,target,power,size):
    d=bpy.data.lights.new(n,"AREA");d.energy=power;d.shape="RECTANGLE";d.size=size[0];d.size_y=size[1]
    o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
light("Long studio key",(-5,-6,9),(0,0,5),1800,(5,10))
light("Right edge", (4,-3,7),(0,0,5),1300,(2,8))
light("Soft lower fill",(0,-5,1),(0,0,4),650,(5,4))
bpy.ops.object.camera_add(location=(0,-22,5.33))
c=bpy.context.object;c.rotation_euler=(Vector((0,0,5.33))-c.location).to_track_quat("-Z","Y").to_euler();c.data.type="ORTHO";c.data.ortho_scale=10.8;s.camera=c
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(O/"RACE.blend"))
out=O/"frames";out.mkdir(exist_ok=True)
for f in range(1,122):
    p=out/f"frame_{f:04d}.png"
    if p.exists() and p.stat().st_size>10000:continue
    s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
    if f%10==0:print("FRAME",f,flush=True)
print("RACE_RENDER_COMPLETE",flush=True)
