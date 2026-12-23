from pathlib import Path
import subprocess,json,math,wave
import numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
O=R/"kinetic_machine_sample"
F=O/"frames"
FPS=24;N=288;SR=48000
for i in range(1,N+1):
    p=F/f"frame_{i:04d}.png"
    with Image.open(p) as im:
        assert im.size==(540,960),(i,im.size)
        im.verify()
print("ALL_FRAMES_VERIFIED",flush=True)
a=np.zeros((SR*12,2),dtype=np.float32)
rng=np.random.default_rng(4401)
def add(t,clip,gain=1,pan=0):
    ix=int(t*SR);n=min(len(clip),len(a)-ix)
    if n>0:
        a[ix:ix+n,0]+=clip[:n]*gain*math.sqrt((1-pan)/2)
        a[ix:ix+n,1]+=clip[:n]*gain*math.sqrt((1+pan)/2)
def click(t,f=660,amp=.30,dur=.16,decay=.038):
    x=np.arange(int(SR*dur))/SR
    y=(np.sin(2*np.pi*f*x)*.54+np.sin(2*np.pi*f*2.31*x)*.23+rng.normal(0,.12,len(x)))*np.exp(-x/decay)*(1-np.exp(-x/.0015))
    add(t,y,amp)
def roll(f1,f2,gain=.15):
    dur=(f2-f1)/FPS
    x=np.arange(int(SR*dur))/SR
    y=rng.normal(0,1,len(x));y=np.convolve(y,np.ones(12)/12,mode="same")
    env=np.sin(np.pi*x/dur)**.7
    sig=(y*(.5+.5*np.sin(2*np.pi*(12*x+8*x*x)))+.12*np.sin(2*np.pi*(86*x+40*x*x)))*env
    add((f1-1)/FPS,sig,gain)
roll(10,67,.25);roll(122,166,.23);roll(216,242,.24)
for f,freq in [(67,650),(112,910),(122,420),(179,490),(204,590),(216,470),(242,360)]:click((f-1)/FPS,freq,.38,.20)
for f in [76,85,94,103,187,194,201]:click((f-1)/FPS,780,.16,.10)
for f in [246,250,253,256,259,263,267,270]:click((f-1)/FPS,500+(f%7)*70,.30,.12,.024)
meta=json.loads((O/"scene_info.json").read_text())
if meta.get("bell_frame"):
    x=np.arange(int(SR*.95))/SR
    sig=sum(k*np.sin(2*np.pi*f*x)*np.exp(-x/d) for k,f,d in [(.55,1100,.26),(.24,1780,.18),(.15,2680,.15),(.07,3900,.10)])
    add((meta["bell_frame"]-1)/FPS,sig,.57)
a=np.tanh(a*1.22)
wav=O/"local_audio.wav"
with wave.open(str(wav),"wb") as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype(np.int16).tobytes())
P=O/"KINETIC_MACHINE_12SEC.mp4"
def run(args):return subprocess.run(args,check=True,capture_output=True,text=True)
run(["ffmpeg","-v","error","-y","-framerate","24","-i",str(F/"frame_%04d.png"),"-i",str(wav),"-t","12","-c:v","libx264","-crf","18","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(P)])
run(["ffmpeg","-v","error","-xerror","-i",str(P),"-f","null","NUL"])
j=json.loads(run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,nb_frames,r_frame_rate","-show_entries","format=duration","-of","json",str(P)]).stdout)
v=next(x for x in j["streams"] if x["codec_name"]=="h264")
assert (v["width"],v["height"],int(v["nb_frames"]),v["r_frame_rate"])==(540,960,288,"24/1")
assert any(x["codec_name"]=="aac" for x in j["streams"])
assert abs(float(j["format"]["duration"])-12)<.05
shots=[1,67,89,150,179,204,242,288];sheet=Image.new("RGB",(864,768))
for i,f in enumerate(shots):
    im=Image.open(F/f"frame_{f:04d}.png").convert("RGB").resize((216,384))
    d=ImageDraw.Draw(im);d.rectangle((0,0,92,22),fill=(14,23,28));d.text((5,4),f"Frame {f}",fill="white")
    sheet.paste(im,((i%4)*216,(i//4)*384))
sheet.save(O/"STORYBOARD.jpg",quality=90)
(O/"verification.json").write_text(json.dumps({"status":"PASS","frames":288,"fps":24,"duration_seconds":12,"resolution":[540,960],"full_decode":True,"domino_count":meta["domino_count"],"domino_fallen":meta["domino_fallen"],"audio":"Synthesized mechanical sound, timed to the visual events","limitations":"Marble and first two mechanisms are artist-directed; domino collision is simulated; not full free-dynamics physics."},indent=2),encoding="utf8")
print("VIDEO_VERIFIED",P,P.stat().st_size,flush=True)
