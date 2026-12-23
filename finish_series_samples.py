import bpy
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"satisfying_series_samples"
for name,scale in [("01_FIT",9.15),("02_CHAIN",10.35),("03_CRUSH",8.25)]:
    p=O/name/(name+".blend")
    bpy.ops.wm.open_mainfile(filepath=str(p))
    s=bpy.context.scene
    s.camera.data.ortho_scale=scale
    if name=="03_CRUSH":
        beam=bpy.data.objects["Top crossbeam"]
        beam.scale.y=3.4
        beam.location.y=.28
        # The piston now meets an actual overhead crossbeam.
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,3.76))
        head=bpy.context.object;head.name="Recessed piston housing"
        head.dimensions=(.79,.79,.31)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        head.data.materials.append(bpy.data.materials["Dark satin machine finish"])
        b=head.modifiers.new("Rounded piston housing","BEVEL");b.width=.065;b.segments=3
        head.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(p))
    print("REFINED",name,flush=True)
