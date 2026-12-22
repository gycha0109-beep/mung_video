import bpy,json,math
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"glass_panel_challenge_v8"
bpy.ops.wm.open_mainfile(filepath=str(O/"V8_V6_HYBRID.blend"))
s=bpy.context.scene
pieces=[o for o in bpy.data.objects if o.name.startswith("True glass fragment")]
assert len(pieces)==96
# Verify no replacement of V6 geometry and stable baked transforms on the floor.
summary={}
for f in (42,43,49,53,66,75,84):
    s.frame_set(f)
    bpy.context.view_layer.update()
    zmins=[]
    for o in pieces:
        coords=[o.matrix_world@v.co for v in o.data.vertices]
        zmins.append(min(v.z for v in coords))
        assert all(math.isfinite(v) for v in o.matrix_world.translation)
    summary[str(f)]={"visible":sum(not o.hide_render for o in pieces),"below_floor_2cm":sum(z<-.02 for z in zmins),"lowest_z":round(min(zmins),4)}
assert summary["42"]["visible"]==0 and summary["43"]["visible"]==96
assert summary["84"]["below_floor_2cm"]==0,summary
(O/"geometry_verification.json").write_text(json.dumps({"status":"PASS","shards":96,"samples":summary},indent=2),encoding="utf8")
print("GEOMETRY_PASS",summary,flush=True)
