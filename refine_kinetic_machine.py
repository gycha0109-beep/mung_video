import bpy
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"kinetic_machine_sample"
bpy.ops.wm.open_mainfile(filepath=str(O/"KINETIC_MACHINE.blend"))
s=bpy.context.scene
# Leave both ends of receiving scoop open for the marble's transfer.
for i,o in enumerate([x for x in bpy.data.objects if x.name.startswith("Scoop side finger")]):
    o.location.x=0
    o.location.y=-.51+(-.24 if i==0 else .24)
    o.location.z=.73
    o.dimensions=(.39,.055,.12)
# Lower key exposure and add readable contrast without neon glow.
s.view_settings.exposure=-.32
for o in bpy.data.objects:
    if o.type=="LIGHT":o.data.energy*=.85
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(O/"KINETIC_MACHINE.blend"))
print("TRANSFER_REFINED",flush=True)
