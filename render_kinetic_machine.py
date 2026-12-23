import bpy,sys
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"kinetic_machine_sample"
bpy.ops.wm.open_mainfile(filepath=str(O/"KINETIC_MACHINE.blend"))
s=bpy.context.scene
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "preview"
d=O/("preview" if mode=="preview" else "frames");d.mkdir(exist_ok=True)
frames=[1,45,67,89,112,150,179,204,216,242,260,275,288] if mode=="preview" else range(1,289)
for f in frames:
    p=d/f"frame_{f:04d}.png"
    if p.exists() and p.stat().st_size>10000:continue
    s.frame_set(f);s.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    print("FRAME",f,flush=True)
print("RENDER_DONE",mode,flush=True)
