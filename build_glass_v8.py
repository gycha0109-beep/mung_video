import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parent
O=R/"glass_panel_challenge_v8"
O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(R/"glass_panel_challenge_v6"/"GLASS_V6_QUALITY_FINAL.blend"))
s=bpy.context.scene
s.frame_set(1)
shards=sorted([o for o in bpy.data.objects if o.name.startswith("True glass fragment")],key=lambda o:o.name)
chips=[o for o in bpy.data.objects if o.name.startswith("V6 real 3D microchip")]
pane=bpy.data.objects["Actual tempered glass pane"]
# Preserve V6 topology; fix orientation for physically correct transmission.
fixed=0
for ob in shards+chips+[pane]:
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    fixed+=1
# Glass shader: coherent index, nearly neutral faces and subtle absorption in solid volume.
def glass_material(name,rough,density):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear()
    bs=n.new("ShaderNodeBsdfGlass")
    bs.inputs["Color"].default_value=(.985,.994,.995,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["IOR"].default_value=1.51
    absorb=n.new("ShaderNodeVolumeAbsorption")
    absorb.inputs["Color"].default_value=(.76,.92,.88,1)
    absorb.inputs["Density"].default_value=density
    output=n.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(bs.outputs[0],output.inputs["Surface"])
    m.node_tree.links.new(absorb.outputs[0],output.inputs["Volume"])
    return m
face=glass_material("V8 optical clear glass",.018,.20)
cut=glass_material("V8 rough exposed glass edges",.065,.20)
for ob in shards+[pane]+chips:
    if len(ob.data.materials):ob.data.materials[0]=face
    else:ob.data.materials.append(face)
    if len(ob.data.materials)>1:ob.data.materials[1]=cut
    for mod in ob.modifiers:
        if mod.type=="BEVEL":mod.width=min(mod.width,.00065)
# Retain V6 crack silhouette. Sample original pre-impact and airborne animation.
original={}
for f in range(1,85):
    s.frame_set(f)
    for o in shards:
        original.setdefault(o.name,{})[f]=(o.location.copy(),o.rotation_euler.copy(),bool(o.hide_render))
s.frame_set(1)
ground=bpy.data.objects["Concrete studio floor"]
bpy.ops.object.select_all(action="DESELECT")
ground.select_set(True);bpy.context.view_layer.objects.active=ground
bpy.ops.rigidbody.object_add(type="PASSIVE")
ground.rigid_body.friction=.72
ground.rigid_body.restitution=.08
# Physical handoff only after the original artistic break has separated all pieces.
handoff=53
for o in shards:
    o.hide_viewport=False
    # Remove viewport hide curves without touching the visible/render animation.
    act=o.animation_data.action
    try:
        for fc in list(act.fcurves):
            if fc.data_path=="hide_viewport":act.fcurves.remove(fc)
    except Exception:
        pass
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    rb=o.rigid_body
    rb.collision_shape="CONVEX_HULL"
    rb.use_margin=True;rb.collision_margin=.00065
    rb.mass=max(.008,abs(o.data.polygons[0].area)*18)
    rb.friction=.63;rb.restitution=.12
    rb.linear_damping=.23;rb.angular_damping=.33
    rb.kinematic=True
    rb.keyframe_insert(data_path="kinematic",frame=1)
    rb.keyframe_insert(data_path="kinematic",frame=handoff-1)
    rb.kinematic=False
    rb.keyframe_insert(data_path="kinematic",frame=handoff)
s.rigidbody_world.substeps_per_frame=16
s.rigidbody_world.solver_iterations=20
s.rigidbody_world.point_cache.frame_start=1
s.rigidbody_world.point_cache.frame_end=84
# Evaluate Bullet sequentially and bake the result to ordinary animation.
baked={o.name:{} for o in shards}
for f in range(1,85):
    s.frame_set(f);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    if f>=handoff:
        for o in shards:
            mat=o.evaluated_get(dg).matrix_world.copy()
            baked[o.name][f]=mat
# Verify there is actual movement, not a static failed physics cache.
moved=sum((baked[o.name][84].translation-baked[o.name][handoff].translation).length>.10 for o in shards)
assert moved>len(shards)*.5,("Physics did not advance",moved)
for o in shards:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.rigidbody.object_remove()
    o.animation_data_clear()
    o.rotation_mode="QUATERNION"
    for f in range(1,85):
        if f<handoff:
            loc,rot,hidden=original[o.name][f]
            q=rot.to_quaternion()
        else:
            loc,q,scale=baked[o.name][f].decompose()
            hidden=False
        o.location=loc;o.rotation_quaternion=q
        o.hide_render=hidden;o.hide_viewport=False
        o.keyframe_insert(data_path="location",frame=f)
        o.keyframe_insert(data_path="rotation_quaternion",frame=f)
        if f in (1,42,43,84):o.keyframe_insert(data_path="hide_render",frame=f)
# Improve photographic set with real environment reflections and matte textured surfaces.
world=s.world
world.use_nodes=True
n=world.node_tree.nodes;n.clear()
tex=n.new("ShaderNodeTexEnvironment")
tex.image=bpy.data.images.load(str(R/"glass_panel_challenge_v7"/"assets"/"studio_small_09_1k.exr"),check_existing=True)
bg=n.new("ShaderNodeBackground");bg.inputs["Strength"].default_value=.22
out=n.new("ShaderNodeOutputWorld")
world.node_tree.links.new(tex.outputs["Color"],bg.inputs["Color"])
world.node_tree.links.new(bg.outputs[0],out.inputs["Surface"])
def material(name,color,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    return m
def texture(m,lo,hi,scale,strength,distance):
    n=m.node_tree.nodes;l=m.node_tree.links;p=n["Principled BSDF"]
    coord=n.new("ShaderNodeTexCoord")
    noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=scale;noise.inputs["Detail"].default_value=3
    l.new(coord.outputs["Object"],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].color=(*lo,1);ramp.color_ramp.elements[1].color=(*hi,1)
    l.new(noise.outputs["Fac"],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs["Base Color"])
    b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=strength;b.inputs["Distance"].default_value=distance
    l.new(noise.outputs["Fac"],b.inputs["Height"]);l.new(b.outputs[0],p.inputs["Normal"])
floor=material("V8 graphite stone shooting surface",(.14,.155,.16),.79)
texture(floor,(.09,.105,.11),(.23,.24,.25),38,.23,.009)
ground.data.materials[0]=floor
wall=bpy.data.objects["Gradual textured rear"]
wm=material("V8 matte dark photographic backdrop",(.09,.105,.12),.9)
texture(wm,(.07,.08,.09),(.13,.145,.16),3,.08,.008)
wall.data.materials[0]=wm
metal=material("V8 satin dark support alloy",(.11,.125,.135),.32,.75)
for o in bpy.data.objects:
    if o.name.startswith(("Support shoe foot","Machined steel clamp body")) and o.type=="MESH":
        o.data.materials[0]=metal
# A grounded display fixture visually removes the unsupported floating launcher.
def cube(name,xyz,dims,mat,b=.014):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
    o=bpy.context.object;o.name=name;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    m=o.modifiers.new("Rounded manufacturing edges","BEVEL");m.width=b;m.segments=3
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
cube("V8 visual display plinth",(0,-4.05,.065),(.64,.55,.13),metal)
cube("V8 display stand column",(0,-4.05,.40),(.13,.14,.67),metal)
# Reduce bright rectangular glare; emphasize rim highlights and shadow depth.
for ob in bpy.data.objects:
    if ob.type=="LIGHT":
        ob.data.energy*=.42
        if ob.data.type=="AREA":ob.data.color=(.94,.97,1)
s.view_settings.exposure=-.12
s.cycles.max_bounces=10;s.cycles.transmission_bounces=8
s.cycles.use_denoising=True;s.cycles.samples=40
s.cycles.adaptive_threshold=.065
# Short shutter keeps slow-motion shards legible while avoiding strobing.
if hasattr(s.render,"use_motion_blur"):s.render.use_motion_blur=True
if hasattr(s.render,"motion_blur_shutter"):s.render.motion_blur_shutter=.18
s.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(O/"V8_V6_HYBRID.blend"))
report={"source":"V6","original_fragments":len(shards),"microchips":len(chips),"normals_recalculated":fixed,"rigid_body_handoff_frame":handoff,"physically_moved_fragments":moved,"frames":84,"fps":24,"limitations":"Art-directed opening and initial fracture; simulated major fragment landing, baked for deterministic rendering. Not a real impact test."}
(O/"scene_info.json").write_text(json.dumps(report,indent=2),encoding="utf8")
print("V8_READY",report,flush=True)
