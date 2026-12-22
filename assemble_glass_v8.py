from pathlib import Path
import json, subprocess, re
import cv2
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
O=R/"glass_panel_challenge_v8"
F=O/"frames"
A=R/"glass_panel_challenge_v6"/"V6_LOCAL_MIX.wav"
P=O/"V8_GLASS_HYBRID_3P5S.mp4"
assert A.is_file(), "Existing licensed V6 local sound mix is required"
for n in range(1,85):
    p=F/f"frame_{n:04d}.png"
    im=cv2.imread(str(p))
    assert im is not None and im.shape[:2]==(1280,720),("BAD_FRAME",n)
print("PNG_84_VALIDATED",flush=True)
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate","24","-i",str(F/"frame_%04d.png"),"-i",str(A),"-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t","3.5","-movflags","+faststart",str(P)],check=True)
subprocess.run(["ffmpeg","-v","error","-i",str(P),"-f","null","NUL"],check=True)
data=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,nb_frames,r_frame_rate","-show_entries","format=duration","-of","json",str(P)],check=True,capture_output=True,text=True).stdout)
v=next(s for s in data["streams"] if s["codec_name"]=="h264")
assert (v["width"],v["height"],int(v["nb_frames"]),v["r_frame_rate"])==(720,1280,84,"24/1")
assert any(s["codec_name"]=="aac" for s in data["streams"])
assert abs(float(data["format"]["duration"])-3.5)<.05
shots=[1,24,41,43,46,49,55,66,75,84]
w,h=216,384
sheet=Image.new("RGB",(w*5,h*2))
fontpath=Path("C:/Windows/Fonts/segoeui.ttf")
font=ImageFont.truetype(str(fontpath),18) if fontpath.is_file() else None
for i,n in enumerate(shots):
    im=Image.open(F/f"frame_{n:04d}.png").convert("RGB").resize((w,h))
    d=ImageDraw.Draw(im);d.rectangle((0,0,100,27),fill=(12,18,24));d.text((7,3),f"Frame {n}",font=font,fill="white")
    sheet.paste(im,((i%5)*w,(i//5)*h))
sheet.save(O/"V8_STORYBOARD.jpg",quality=91)
report={"status":"PASS","video":P.name,"frames":84,"resolution":[720,1280],"fps":24,"duration_seconds":3.5,"audio":"V6 licensed recorded effects reused; unchanged timing","all_frames_decoded":True,"full_video_decoded":True,"visual_scope":"V6-derived single glass panel shot; not 20-panel full video","video_bytes":P.stat().st_size}
(O/"verification_v8.json").write_text(json.dumps(report,indent=2),encoding="utf8")
print("V8_VIDEO_VERIFIED",P,P.stat().st_size,flush=True)
