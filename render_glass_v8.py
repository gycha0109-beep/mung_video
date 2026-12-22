import bpy,sys,time,struct
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"glass_panel_challenge_v8"
bpy.ops.wm.open_mainfile(filepath=str(O/"V8_V6_HYBRID.blend"))
s=bpy.context.scene
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "preview"
s.render.resolution_percentage=65 if mode=="preview" else 100
s.cycles.samples=24 if mode=="preview" else 32
s.cycles.adaptive_threshold=.075 if mode=="preview" else .06
D=O/("preview" if mode=="preview" else "frames")
D.mkdir(exist_ok=True)
frames=[1,24,41,43,46,49,55,66,84] if mode=="preview" else list(range(1,85))
try:
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="CUDA";prefs.get_devices()
    for d in prefs.devices:d.use=d.type=="CUDA"
    if any(d.type=="CUDA" for d in prefs.devices):s.cycles.device="GPU"
    print("DEVICE",s.cycles.device,flush=True)
except Exception as e:print("CPU_FALLBACK",e,flush=True)
for f in frames:
    p=D/f"frame_{f:04d}.png"
    if p.exists() and p.stat().st_size>20000:
        with p.open("rb") as h:header=h.read(24)
        expected=(int(720*s.render.resolution_percentage/100),int(1280*s.render.resolution_percentage/100))
        if header.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II",header[16:24])==expected:
            print("SKIP",f,flush=True);continue
    s.frame_set(f);s.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    print("V8_FRAME",f,flush=True)
print("V8_DONE",mode,flush=True)
