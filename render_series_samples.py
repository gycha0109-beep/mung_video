import bpy,sys
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"satisfying_series_samples"
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "preview"
for name in ["01_FIT","02_CHAIN","03_CRUSH"]:
    folder=O/name
    bpy.ops.wm.open_mainfile(filepath=str(folder/(name+".blend")))
    s=bpy.context.scene
    dest=folder/("preview" if mode=="preview" else "frames")
    dest.mkdir(exist_ok=True)
    frames=[1,35,70,105] if mode=="preview" else range(1,109)
    for f in frames:
        p=dest/f"frame_{f:04d}.png"
        if p.exists() and p.stat().st_size>8000:continue
        s.frame_set(f);s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
    print("RENDERED",name,mode,flush=True)
print("ALL_RENDERED",mode,flush=True)
