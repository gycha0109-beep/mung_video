import bpy, math, random, sys, json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
O=R/"satisfying_series_samples"
O.mkdir(exist_ok=True)
FPS=18
N=108
def material(name,col,rough=.32,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*col,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    return m
def box(name,pos,dims,mat,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object;o.name=name;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Rounded product edges","BEVEL");b.width=bevel;b.segments=4
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def cyl(name,pos,r,h,mat,verts=96,bevel=.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=pos)
    o=bpy.context.object;o.name=name;o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Rounded edge","BEVEL");b.width=bevel;b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def light(name,pos,aim,power,size,col=(1,1,1)):
    d=bpy.data.lights.new(name,"AREA");d.energy=power;d.shape="DISK";d.size=size;d.color=col
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
def init(bg,campos,aim,ortho):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine="BLENDER_EEVEE"
    s.render.resolution_x=480;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.fps=FPS;s.frame_start=1;s.frame_end=N
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.view_settings.view_transform="AgX"
    try:s.view_settings.look="AgX - Medium High Contrast"
    except:pass
    if hasattr(s.eevee,"taa_samples"):s.eevee.taa_samples=16
    if hasattr(s.eevee,"taa_render_samples"):s.eevee.taa_render_samples=16
    s.eevee.use_raytracing=False
    s.world=bpy.data.worlds.new("Soft environment");s.world.use_nodes=True
    s.world.node_tree.nodes["Background"].inputs[0].default_value=(.55,.62,.73,1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value=.4
    floor=material("Matte studio backdrop",bg,.73)
    box("Infinite studio base",(0,0,-.17),(200,200,.34),floor,.03)
    bpy.ops.object.camera_add(location=campos)
    c=bpy.context.object;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler()
    c.data.type="ORTHO";c.data.ortho_scale=ortho;s.camera=c
    light("Key softbox",(-4,-4,8),(0,0,0),1400,5,(1,.94,.86))
    light("Cool fill",(4,-1,5),(0,0,0),850,4,(.85,.94,1))
    light("Rim reflection",(1,5,7),(0,0,0),1600,4,(1,.96,.91))
    return s
def key(o,f,loc=None,rot=None,scale=None):
    if loc is not None:o.location=loc;o.keyframe_insert(data_path="location",frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert(data_path="rotation_euler",frame=f)
    if scale is not None:o.scale=scale;o.keyframe_insert(data_path="scale",frame=f)
def palette(colors,rough=.28,metal=0):
    return [material("Color %02d"%i,c,rough,metal) for i,c in enumerate(colors)]
def save(s,name):
    dest=O/name;dest.mkdir(exist_ok=True);s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(name+".blend")))
    print("SCENE_READY",name,flush=True)

# FIT: a precision honeycomb mosaic fills itself with ceramic tiles.
s=init((.075,.105,.125),(4.6,-6.4,9.4),(0,0,.4),8.2)
base=material("Slate anodized tray",(.035,.064,.082),.31,.44)
socket=material("Deep inset graphite",(.015,.028,.036),.65)
colors=palette([(.055,.66,.54),(.09,.32,.83),(.45,.20,.78),(.94,.24,.30),(.99,.57,.09),(.85,.86,.65)],.24,.08)
cyl("Machined round tray",(0,0,.15),2.48,.30,base,128,.08)
cyl("Tray inset",(0,0,.305),2.34,.03,socket,128,.012)
positions=[]
for q in range(-2,3):
    for r in range(-2,3):
        if max(abs(q),abs(r),abs(q+r))<=2:
            x=.78*(q+r/2);y=.78*math.sqrt(3)/2*r
            positions.append((q,r,x,y))
# Outside-to-inside, completing a color mosaic.
positions.sort(key=lambda p:(-max(abs(p[0]),abs(p[1]),abs(p[0]+p[1])),math.atan2(p[3],p[2])))
for i,(q,r,x,y) in enumerate(positions):
    well=cyl("Precision socket %02d"%i,(x,y,.331),.443,.045,base,6,.016)
    well.rotation_euler.z=math.pi/6
    tile=cyl("Ceramic tile %02d"%i,(x,y,.38),.421,.15,colors[(q-r)%6],6,.025)
    a=6+i*4; theta=math.atan2(y,x)
    start=(x+.36*math.cos(theta),y+.36*math.sin(theta),2.2+.12*(i%3))
    key(tile,1,start,rot=(.15,-.14,math.pi/6+.45))
    key(tile,a,start,rot=(.15,-.14,math.pi/6+.45))
    key(tile,a+5,(x,y,.50),rot=(0,0,math.pi/6))
    key(tile,a+7,(x,y,.429),rot=(0,0,math.pi/6))
    key(tile,a+9,(x,y,.46),rot=(0,0,math.pi/6))
    key(tile,a+11,(x,y,.426),rot=(0,0,math.pi/6))
# little polished outer lip
rim=material("Brushed aluminum highlight",(.25,.43,.46),.34,.7)
bpy.ops.mesh.primitive_torus_add(major_segments=128,minor_segments=10,major_radius=2.40,minor_radius=.018,location=(0,0,.29))
bpy.context.object.data.materials.append(rim)
save(s,"01_FIT")

# CHAIN: sequential falling dominoes in an inward gradient spiral.
s=init((.095,.072,.14),(4.8,-7.4,11.8),(0,0,.3),9.4)
deck=material("Warm dark violet platform",(.065,.035,.11),.41,.14)
cyl("Circular domino platform",(0,0,.10),2.78,.20,deck,128,.075)
cols=palette([(.14,.68,.84),(.10,.47,.85),(.30,.24,.75),(.66,.19,.70),(.91,.22,.47),(.98,.47,.18),(.99,.77,.24)],.28,.05)
pts=[]
# Archimedean spiral, resampled by arclength.
prev=None;remaining=0
for i in range(1201):
    t=i/1200
    a=-math.pi*.5+t*math.tau*2.2
    r=2.31-1.91*t
    p=Vector((r*math.cos(a),r*math.sin(a),.205))
    if prev is None:pts.append(p.copy())
    else:
        remaining+=(p-prev).length
        if remaining>=.35:pts.append(p.copy());remaining=0
    prev=p
for i,p in enumerate(pts):
    if i+1<len(pts):d=pts[i+1]-p
    else:d=p-pts[i-1]
    angle=math.atan2(d.y,d.x)-math.pi/2
    e=bpy.data.objects.new("Domino hinge %02d"%i,None);bpy.context.collection.objects.link(e)
    e.location=p;e.rotation_euler=(0,0,angle)
    obj=box("Gloss ceramic domino %02d"%i,(0,0,0),(.27,.108,.57),cols[min(6,int(i*7/len(pts)))],.027)
    obj.parent=e;obj.location=(0,0,.285)
    t=8+int(i*79/max(1,len(pts)-1))
    key(obj,1,rot=(0,0,0))
    # Rotate the hinge at its foot, not the tile's center.
    key(e,1,rot=(0,0,angle));key(e,t,rot=(0,0,angle))
    key(e,t+3,rot=(-.55,0,angle));key(e,t+7,rot=(-1.29,0,angle))
    key(e,t+10,rot=(-1.36,0,angle))
# Center medallion flips from dark to gold near the finale.
gold=material("Satin gold finale",(.94,.54,.10),.28,.62)
target=cyl("Final gold medallion",(0,0,.23),.27,.09,gold,64,.025)
key(target,1,scale=(.70,.70,.35));key(target,91,scale=(.70,.70,.35))
key(target,98,scale=(1.10,1.10,1.0));key(target,104,scale=(1,1,1))
save(s,"02_CHAIN")

# CRUSH: soft laminated object compresses and spreads, with art-directed deformation.
s=init((.14,.095,.09),(5.1,-7.6,5.4),(0,0,1.65),7.3)
frame=material("Dark satin machine finish",(.065,.09,.105),.30,.68)
silver=material("Brushed steel platen",(.48,.55,.58),.27,.72)
box("Rounded base",(0,0,.15),(3.5,2.8,.30),frame,.12)
box("Press bed",(0,0,.35),(2.85,2.30,.15),silver,.055)
# The side pillars stay outside the central silhouette.
for x in (-1.50,1.50):
    box("Press side rail",(x,.85,2.18),(.16,.22,3.65),frame,.035)
box("Top crossbeam",(0,.85,3.95),(3.35,.50,.27),frame,.065)
platen=box("Descending press face",(0,0,3.13),(2.55,2.05,.24),silver,.075)
rod=cyl("Polished piston",(0,0,3.65),.26,1.1,silver,64,.02)
layers=palette([(.89,.18,.26),(.99,.43,.14),(.97,.76,.15),(.13,.73,.48),(.12,.52,.91),(.57,.28,.87)],.32)
# Soft rounded-square cross-sections, using a shape key to bulge the center.
def soft_layer(idx,z,m):
    count=64;rings=[(-.5,.91),(-.38,1),(-.1,1.015),(.1,1.015),(.38,1),(.5,.91)]
    verts=[]
    for h,f in rings:
        for j in range(count):
            t=math.tau*j/count
            x=math.copysign(abs(math.cos(t))**.48,math.cos(t))*.93*f
            y=math.copysign(abs(math.sin(t))**.48,math.sin(t))*.78*f
            verts.append((x,y,h*.37))
    faces=[tuple(range(count-1,-1,-1))]
    for k in range(len(rings)-1):
        for j in range(count):
            a=k*count+j;b=k*count+(j+1)%count
            faces.append((a,b,b+count,a+count))
    faces.append(tuple(range((len(rings)-1)*count,len(rings)*count)))
    mesh=bpy.data.meshes.new("Rounded soft volume");mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new("Elastic layer %d"%idx,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(m)
    for p in mesh.polygons:p.use_smooth=True
    o.shape_key_add(name="Rest")
    sh=o.shape_key_add(name="Compressed bulge")
    for j,v in enumerate(verts):
        x,y,zz=v
        bulge=1.31+.14*math.cos(zz/.37*math.pi)
        sh.data[j].co=(x*bulge,y*bulge,zz*.36)
    return o,sh
stack=[]
for i,m in enumerate(layers):
    ob,sh=soft_layer(i,.44+i*.37+.185,m);stack.append((ob,sh))
# Plate contacts stack, compresses it progressively, then retracts.
for f,compression in [(1,0),(13,0),(25,.05),(39,.37),(57,.76),(69,1),(80,1),(94,.70),(108,.55)]:
    height=.37*(1-.64*compression)
    for i,(ob,sh) in enumerate(stack):
        key(ob,f,(0,0,.435+(i+.5)*height))
        sh.value=compression;sh.keyframe_insert(data_path="value",frame=f)
    z=.435+6*height+.12
    if f==1:z+=.65
    if f==13:z+=.16
    if f>=94:z+=.48+(f-94)*.021
    key(platen,f,(0,0,z))
    top=4.02;length=max(.1,top-(z+.12))
    key(rod,f,(0,0,(top+z+.12)/2),scale=(1,1,length/1.1))
save(s,"03_CRUSH")
(O/"scene_manifest.json").write_text(json.dumps({"fps":FPS,"frames_per_clip":N,"duration_seconds":N/FPS,"scenes":["01_FIT","02_CHAIN","03_CRUSH"],"note":"Art-directed animation concept samples, not physical measurements"},indent=2),encoding="utf8")
print("ALL_SCENES_READY",flush=True)
