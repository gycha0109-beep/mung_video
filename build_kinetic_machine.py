import bpy, math, json
from pathlib import Path
from mathutils import Vector, Quaternion
R=Path(__file__).resolve().parent
O=R/"kinetic_machine_sample"
O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
FPS=24; N=288; RAD=.155; Y=-.25
S.render.engine="BLENDER_EEVEE"
S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100
S.render.fps=FPS;S.frame_start=1;S.frame_end=N
S.render.image_settings.file_format="PNG";S.render.image_settings.color_mode="RGB"
S.view_settings.view_transform="AgX"
S.view_settings.look="AgX - Medium High Contrast"
if hasattr(S.eevee,"taa_render_samples"):S.eevee.taa_render_samples=32
if hasattr(S.eevee,"use_raytracing"):S.eevee.use_raytracing=True
if hasattr(S.render,"use_motion_blur"):S.render.use_motion_blur=True
if hasattr(S.render,"motion_blur_shutter"):S.render.motion_blur_shutter=.25
S.world=bpy.data.worlds.new("Studio");S.world.use_nodes=True
w=S.world.node_tree.nodes["Background"];w.inputs[0].default_value=(.40,.52,.64,1);w.inputs[1].default_value=.40

def mat(name,c,metal=0,rough=.3):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return m
blue=mat("Deep petrol enamel",(.035,.16,.19),.53,.3)
brass=mat("Satin champagne brass",(.61,.35,.12),.76,.26)
steel=mat("Polished steel",(.55,.61,.66),.86,.17)
black=mat("Graphite rubber",(.028,.037,.042),.06,.72)
cream=mat("Warm ceramic",(.75,.70,.58),.08,.24)
red=mat("Vermilion lacquer",(.63,.045,.026),.24,.26)
wall=mat("Dark midnight slate",(.033,.055,.079),.04,.82)
floor=mat("Dark studio surface",(.072,.10,.115),.08,.68)
ballmat=mat("Golden marble",(.84,.46,.085),.71,.20)
def box(name,loc,dim,m,b=.025,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    if b:
        md=o.modifiers.new("Precision rounded edges","BEVEL");md.width=b;md.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    if parent:o.parent=parent;o.location=loc
    return o
def cyl(name,loc,r,h,m,axis="Z",verts=64,b=.012,parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=loc)
    o=bpy.context.object;o.name=name;o.data.materials.append(m)
    if axis=="Y":o.rotation_euler.x=math.pi/2
    if axis=="X":o.rotation_euler.y=math.pi/2
    if b:
        md=o.modifiers.new("Turned edge","BEVEL");md.width=b;md.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    if parent:o.parent=parent;o.location=loc
    return o
def empty(name,loc):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;return o
def linkbar(name,a,b,width,depth,m,parent=None):
    a=Vector(a);b=Vector(b);v=b-a
    o=box(name,(a+b)/2,(width,depth,v.length),m,min(.016,width*.22),parent)
    o.rotation_euler=v.to_track_quat("Z","Y").to_euler()
    return o
def bolt(pos):
    return cyl("Recessed brass fastener",pos,.046,.038,brass,"Y",6,.005)
def setrb(o,kind="PASSIVE",shape="BOX",mass=1):
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.rigidbody.object_add(type=kind)
    q=o.rigid_body;q.collision_shape=shape;q.mass=mass;q.use_margin=True;q.collision_margin=.003
    q.friction=.58;q.restitution=.14
    if kind=="ACTIVE":q.use_deactivation=False;q.linear_damping=.12;q.angular_damping=.15
    return q
def key(o,f,loc=None,rot=None):
    if loc is not None:o.location=loc;o.keyframe_insert(data_path="location",frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert(data_path="rotation_euler",frame=f)
def linear(o):
    try:
        a=o.animation_data.action
        for fc in a.fcurves:
            for k in fc.keyframe_points:k.interpolation="LINEAR"
    except:pass
def smooth(t):return t*t*(3-2*t)

# Designed like an industrial kinetic sculpture, in one continuous set.
box("Ground",(0,0,-.22),(200,200,.44),floor,.06)
box("Studio back wall",(0,3,5),(200,.25,20),wall,.03)
box("Sculpture pedestal",(0,.35,.28),(5.85,2.2,.56),blue,.13)
box("Brass pedestal accent",(0,-.78,.28),(5.55,.035,.15),brass,.015)
for x in (-2.45,2.45):
    box("Vertical structural post",(x,.74,3.8),(.16,.22,6.55),blue,.035)
    for z in (1.05,3.3,5.35,6.8):bolt((x,.605,z))
for z in (1.00,3.20,5.35,6.75):
    box("Structural crossbar",(0,.74,z),(5,.18,.14),blue,.025)

# Rail is fitted to the center path. Broad base and brass side lips.
def ramp(name,x1,z1,x2,z2,width=.62,body=blue):
    a=Vector((x1,Y,z1-RAD-.055));b=Vector((x2,Y,z2-RAD-.055))
    ob=linkbar(name+" channel",a,b,.11,width,body)
    for yy in (Y-width/2+.043,Y+width/2-.043):
        linkbar(name+" raised lip",(x1,yy,z1-RAD+.065),(x2,yy,z2-RAD+.065),.095,.075,brass)
    for x,z in [(x1,z1),(x2,z2)]:
        linkbar(name+" bracket",(x,.68,z-.40),(x,Y,z-.22),.09,.12,blue)
    return ob
ramp("01 Gravity chute",-2.05,6.85,1.48,6.12)
ramp("03 Return chute",.66,5.02,-1.96,4.50,.64)
ramp("05 Final downhill chute",-1.92,2.43,-1.21,1.72,.62)

# An escapement-style rotor with a receiving scoop on the rim.
pivot=Vector((1.48,.26,5.34))
rotor=empty("Rotor axis",pivot)
cyl("Rotor fixed shaft",(1.48,.70,5.34),.13,.55,steel,"Y")
cyl("Rotor hub",(0,0,0),.25,.19,blue,"Y",parent=rotor)
cyl("Rotor brass hub cap",(0,-.14,0),.16,.06,brass,"Y",parent=rotor)
bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=16,major_radius=.75,minor_radius=.048,location=(0,0,0),rotation=(math.pi/2,0,0))
ring=bpy.context.object;ring.name="Rotor circular rim";ring.data.materials.append(brass);ring.parent=rotor;ring.location=(0,0,0)
for i in range(6):
    a=i*math.tau/6
    linkbar("Rotor spoke",(0,0,0),(.72*math.sin(a),0,.72*math.cos(a)),.085,.09,blue,rotor)
    cyl("Rim rivet",(.74*math.sin(a),-.06,.74*math.cos(a)),.045,.05,steel,"Y",parent=rotor)
# Scoop supports the ball at rotor top then tips down onto the lower ramp.
box("Rotor receiving scoop",(0,Y-pivot.y,.78-RAD-.045),(.40,.56,.09),blue,.035,rotor)
for xx in (-.195,.195):
    box("Scoop side finger",(xx,Y-pivot.y,.78-.025),(.065,.56,.25),brass,.018,rotor)
# Curved side rails are intentionally open at transfer.
# Rocker: ball tips the left side; opposite end lifts a visible red counterweight.
lever=empty("Counterweighted tipping rocker",(-.48,.0,3.64))
cyl("Rocker support axle",(-.48,.47,3.64),.115,.65,steel,"Y")
box("Rocker base pedestal",(-.48,.49,2.89),(.36,.32,1.43),blue,.06)
box("Rocker beam",(0,Y,-.055),(3.00,.58,.14),blue,.045,lever)
for yy in (Y-.25,Y+.25):box("Rocker raised brass lips",(0,yy,.07),(3,.07,.16),brass,.018,lever)
cyl("Counterweight",(1.08,.18,.19),.24,.28,red,"Y",parent=lever)
cyl("Counterweight polished center",(1.08,.005,.19),.095,.055,brass,"Y",parent=lever)
# Final platform and dominoes. Native rigid-body simulation for actual chain.
deck=box("Domino run deck",(.37,Y,1.39),(3.65,.86,.27),blue,.07)
setrb(deck)
for x in (-1.32,2.02):linkbar("Deck strut",(x,.65,.85),(x,Y,1.26),.12,.16,blue)
dom=[]
for i in range(8):
    x=-.84+i*.33
    o=box("Ceramic trigger tile %02d"%i,(x,Y,1.80),(.115,.44,.55),cream if i%2==0 else red,.014)
    setrb(o,"ACTIVE","BOX",.20);dom.append(o)
# Bell reward: visibly swings when the last tile contacts its striker.
bellpivot=empty("Bell pivot",(2.20,.05,2.20))
cyl("Bell hanging shaft",(0,-.08,-.10),.035,.32,brass,"Z",parent=bellpivot)
cyl("Bell mount",(2.20,.55,2.20),.09,.70,steel,"Y")
# Revolved hollow bell profile.
def bellmesh():
    profile=[(.085,-.20),(.13,-.22),(.19,-.35),(.25,-.43),(.29,-.46),(.29,-.49),(.25,-.49),(.22,-.45),(.15,-.37),(.10,-.25)]
    n=96;v=[];f=[]
    for r,z in profile:
        for i in range(n):
            t=i*math.tau/n;v.append((r*math.cos(t),r*math.sin(t)-.08,z))
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
    mesh=bpy.data.meshes.new("Spun bell shell");mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new("Spun brass reward bell",mesh);bpy.context.collection.objects.link(o);o.parent=bellpivot;mesh.materials.append(brass)
    for p in mesh.polygons:p.use_smooth=True
bellmesh()
cyl("Bell clapper",(0,-.08,-.49),.065,.09,steel,parent=bellpivot)
# Marble trajectory: kinematically linked transfers, acceleration under a constrained ramp model.
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=RAD,location=(-2.05,Y,6.85))
ball=bpy.context.object;ball.name="Golden rolling marble";ball.data.materials.append(ballmat)
for p in ball.data.polygons:p.use_smooth=True
# Decorative curved enamel band makes rotation visible.
bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=8,major_radius=RAD*.997,minor_radius=.004,location=(0,0,0))
band=bpy.context.object;band.name="Marble ivory rotation stripe";band.data.materials.append(cream);band.parent=ball;band.location=(0,0,0);band.rotation_euler.x=math.pi/2
# Piecewise continuous motion; the curve endpoints meet the same physical supports.
def lerp(a,b,u):return a+(b-a)*u
def interp(a,b,u):return Vector((lerp(a[0],b[0],u),Y,lerp(a[1],b[1],u)))
def trajectory(f):
    if f<=10:return Vector((-2.05,Y,6.85))
    if f<=67:
        u=(f-10)/57;u=.18*u+.82*u*u
        return interp((-2.05,6.85),(1.48,6.12),u)
    if f<=112:
        u=smooth((f-67)/45);a=-math.pi/2*u
        return Vector((1.48+.78*math.sin(a),Y,5.34+.78*math.cos(a)))
    if f<=122:
        u=(f-112)/10
        return interp((.70,5.34),(.66,5.02),u*u)
    if f<=166:
        u=(f-122)/44;u=.3*u+.7*u*u
        return interp((.66,5.02),(-1.96,4.50),u)
    if f<=179:
        u=(f-166)/13
        # Initial rocker left end is elevated.
        return interp((-1.96,4.50),(-1.90,4.03),u*u)
    if f<=204:
        u=smooth((f-179)/25);a=lerp(.16,-.31,u)
        # World-space center follows rocker rotation around Y.
        x=-1.42;z=.20
        return Vector((-.48+x*math.cos(a)+z*math.sin(a),Y,3.64-x*math.sin(a)+z*math.cos(a)))
    if f<=216:
        u=(f-204)/12
        a=-.31;x=-1.42;z=.20
        start=(-.48+x*math.cos(a)+z*math.sin(a),3.64-x*math.sin(a)+z*math.cos(a))
        return interp(start,(-1.92,2.43),u*u)
    if f<=242:
        u=(f-216)/26
        return interp((-1.92,2.43),(-1.21,1.72),.35*u+.65*u*u)
    u=min(1,(f-242)/16)
    return interp((-1.21,1.72),(.00,1.69),u)
# Fix rocker sign: left end elevated at positive rotation around y.
ball.rotation_mode="QUATERNION";q=Quaternion();prev=trajectory(1)
for f in range(1,N+1):
    loc=trajectory(f);d=loc-prev
    if d.length>1e-6:
        axis=Vector((0,0,1)).cross(Vector((d.x,d.y,0)))
        if axis.length>1e-7:q=Quaternion(axis.normalized(),d.length/RAD)@q
    ball.location=loc;ball.rotation_quaternion=q
    ball.keyframe_insert(data_path="location",frame=f);ball.keyframe_insert(data_path="rotation_quaternion",frame=f)
    prev=loc
    theta=0 if f<=67 else -math.pi/2*smooth(min(1,(f-67)/45))
    rotor.rotation_euler.y=theta;rotor.keyframe_insert(data_path="rotation_euler",frame=f)
    a=.16 if f<=179 else lerp(.16,-.31,smooth(min(1,(f-179)/25)))
    lever.rotation_euler.y=a;lever.keyframe_insert(data_path="rotation_euler",frame=f)
# Actual Bullet chain: kinematic marble transfers momentum to the tiles.
rb=setrb(ball,"ACTIVE","SPHERE",.7);rb.kinematic=True
S.rigidbody_world.substeps_per_frame=12;S.rigidbody_world.solver_iterations=18
S.rigidbody_world.point_cache.frame_start=1;S.rigidbody_world.point_cache.frame_end=N
# Bake domino trajectories to ordinary animation for reproducible render.
baked={o.name:{} for o in dom}
for f in range(1,N+1):
    S.frame_set(f);bpy.context.view_layer.update()
    if f>=238:
        dg=bpy.context.evaluated_depsgraph_get()
        for o in dom:baked[o.name][f]=o.evaluated_get(dg).matrix_world.copy()
fallen=[]
for o in dom:
    m=baked[o.name][N]
    up=m.to_quaternion()@Vector((0,0,1))
    fallen.append(abs(up.z)<.75)
print("DOMINO_FALLEN",sum(fallen),"of",len(dom),flush=True)
for o in dom:
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.rigidbody.object_remove()
    o.rotation_mode="QUATERNION"
    for f in range(238,N+1):
        loc,rot,_=baked[o.name][f].decompose()
        o.location=loc;o.rotation_quaternion=rot
        o.keyframe_insert(data_path="location",frame=f);o.keyframe_insert(data_path="rotation_quaternion",frame=f)
    o.location,o.rotation_quaternion,_=baked[o.name][238].decompose()
    o.keyframe_insert(data_path="location",frame=1);o.keyframe_insert(data_path="rotation_quaternion",frame=1)
# Bell's animation is conditional on the actual final tile's fall.
bell_frame=None
if fallen[-1]:
    for f in range(238,N+1):
        up=baked[dom[-1].name][f].to_quaternion()@Vector((0,0,1))
        if abs(up.z)<.80:bell_frame=f;break
if bell_frame:
    for f in range(1,N+1):
        t=max(0,(f-bell_frame)/FPS)
        bellpivot.rotation_euler.y=.26*math.exp(-3.8*t)*math.sin(22*t) if f>=bell_frame else 0
        bellpivot.keyframe_insert(data_path="rotation_euler",frame=f)
# Remove remaining sim bodies to avoid dependence on render order.
for o in [ball,deck]:
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.rigidbody.object_remove()
def light(name,pos,aim,energy,size,color):
    d=bpy.data.lights.new(name,"AREA");d.energy=energy;d.shape="RECTANGLE";d.size=size[0];d.size_y=size[1];d.color=color
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat("-Z","Y").to_euler()
light("Large warm key",(-5,-6,8),(0,0,4),2600,(5,7),(1,.91,.80))
light("Cool fill",(4,-4,6),(0,0,4),1700,(4,7),(.77,.90,1))
light("Upper rim",(0,2,9),(0,0,4),2200,(4,3),(1,.94,.81))
# Camera tracks a moving scene, with a wide reveal at the end.
bpy.ops.object.camera_add(location=(5,-12,7))
cam=bpy.context.object;S.camera=cam;cam.data.type="ORTHO"
def camkey(f,target,offset,scale):
    aim=Vector(target);cam.location=aim+Vector(offset)
    cam.rotation_euler=(aim-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.keyframe_insert(data_path="location",frame=f);cam.keyframe_insert(data_path="rotation_euler",frame=f)
    cam.data.ortho_scale=scale;cam.data.keyframe_insert(data_path="ortho_scale",frame=f)
camkey(1,(-.45,0,6.1),(3.4,-12,3.1),6.65)
camkey(30,(-.25,0,6.1),(3,-12,2.7),6.35)
camkey(72,(.55,0,5.65),(3,-12,2.6),5.7)
camkey(112,(.20,0,5.2),(3.4,-12,2.7),6.15)
camkey(167,(-.55,0,4.3),(3.1,-12,2.5),6.4)
camkey(205,(-.50,0,3.3),(3,-12,2.5),6.3)
camkey(242,(.15,0,1.98),(3,-12,2.4),6.0)
camkey(275,(.35,0,1.9),(3,-12,2.4),6.0)
camkey(288,(.15,.1,3.65),(3.5,-12,2.5),9.7)
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(O/"KINETIC_MACHINE.blend"))
(O/"scene_info.json").write_text(json.dumps({"frames":N,"fps":FPS,"domino_count":len(dom),"domino_fallen":sum(fallen),"bell_frame":bell_frame,"method":"Constrained art-directed marble trajectory; linked rotor and rocker; native rigid-body domino contacts baked to animation. Not a full free-dynamics solver."},indent=2),encoding="utf8")
print("MACHINE_READY",flush=True)
