from pathlib import Path
import subprocess, json, math, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
O=R/"satisfying_series_samples"
SR=48000; FPS=18; N=108; D=N/FPS
rng=np.random.default_rng(240122)
names=["01_FIT","02_CHAIN","03_CRUSH"]
def tone(t, duration, freq, decay, gain, noise=.10):
    n=int(duration*SR);x=np.arange(n)/SR
    env=(1-np.exp(-x/.0018))*np.exp(-x/decay)
    wave1=(np.sin(2*np.pi*freq*x)*.6+np.sin(2*np.pi*freq*2.57*x)*.23+rng.normal(0,noise,n))*env*gain
    return int(t*SR),wave1
def add(a,t,clip,pan=0):
    offset=int(t*SR);n=min(len(clip),len(a)-offset)
    if n>0:
        a[offset:offset+n,0]+=clip[:n]*math.sqrt((1-pan)/2)
        a[offset:offset+n,1]+=clip[:n]*math.sqrt((1+pan)/2)
def sound(name,folder):
    a=np.zeros((int(SR*D),2))
    if name=="01_FIT":
        for i in range(19):
            t=(6+4*i+7-1)/FPS
            _,clip=tone(t,.19,570+((i*137)%690),.035,.38,noise=.16)
            add(a,t,clip,.32*math.sin(i*.8))
    elif name=="02_CHAIN":
        # Match the animation's ordered falling tiles, not a real recording.
        for i in range(48):
            t=(8+i*79/47+4-1)/FPS
            _,clip=tone(t,.09,440+(i%9)*51,.022,.23,noise=.20)
            add(a,t,clip,.38*math.sin(i*.4))
        _,clip=tone(98/FPS,.30,970,.09,.26,noise=.02)
        add(a,98/FPS,clip)
    else:
        for start,dur,gain in [(0.65,3.25,.24),(4.47,1.2,.15)]:
            n=int(dur*SR);t=np.arange(n)/SR
            raw=rng.normal(0,1,n);low=np.zeros(n)
            for k in range(1,n):low[k]=low[k-1]*.975+raw[k]*.025
            env=np.sin(np.pi*t/dur)**1.25
            low=env*(low*.60+np.sin(2*np.pi*(57*t+5*t*t))*.17)*gain
            add(a,start,low)
        for k in range(8):
            at=1.2+k*.24
            _,clip=tone(at,.23,112+k*13,.06,.13,noise=.36)
            add(a,at,clip,.12*math.sin(k))
        _,clip=tone(3.78,.34,94,.075,.22,noise=.12)
        add(a,3.78,clip)
    a=np.tanh(a*1.5)
    wav=folder/"local_sound.wav"
    with wave.open(str(wav),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype(np.int16).tobytes())
    return wav
def run(args):
    return subprocess.run(args,check=True,capture_output=True,text=True)
def validate(p,frames):
    v=json.loads(run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,nb_frames,r_frame_rate","-show_entries","format=duration","-of","json",str(p)]).stdout)
    a=next(x for x in v["streams"] if x["codec_name"]=="h264")
    assert (a["width"],a["height"],int(a["nb_frames"]),a["r_frame_rate"])==(480,854,frames,"18/1"),v
    assert any(x["codec_name"]=="aac" for x in v["streams"])
    assert abs(float(v["format"]["duration"])-frames/18)<.05
    run(["ffmpeg","-v","error","-xerror","-i",str(p),"-f","null","NUL"])
    return {"file":p.relative_to(O).as_posix(),"frames":frames,"duration":frames/18,"resolution":[480,854],"bytes":p.stat().st_size}
results=[]
for name in names:
    folder=O/name
    for i in range(1,N+1):
        im=cv2.imread(str(folder/"frames"/f"frame_{i:04d}.png"))
        assert im is not None and im.shape[:2]==(854,480),(name,i)
    a=sound(name,folder)
    p=folder/(name+".mp4")
    run(["ffmpeg","-v","error","-y","-framerate","18","-i",str(folder/"frames"/"frame_%04d.png"),"-i",str(a),"-t","6","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(p)])
    results.append(validate(p,N))
    Image.open(folder/"frames"/"frame_0070.png").convert("RGB").save(folder/"poster.jpg",quality=90)
    print("VERIFIED",name,flush=True)
concat=O/"concat.txt"
concat.write_text("".join("file '"+(O/n/(n+".mp4")).as_posix()+"'\n" for n in names),encoding="utf8")
p=O/"SAMPLES_18SEC.mp4"
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(p)])
# AAC concat padding may make output duration a few hundredths longer.
results.append(validate(p,N*3))
sheet=Image.new("RGB",(720,427),(18,24,30))
for i,n in enumerate(names):
    im=Image.open(O/n/"poster.jpg").resize((240,427))
    sheet.paste(im,(i*240,0))
sheet.save(O/"SAMPLES_STORYBOARD.jpg",quality=91)
(O/"verification.json").write_text(json.dumps({"status":"PASS","samples":results,"audio":"Original synthesized Foley-style sounds; not real recorded effects","note":"Six-second concept tests, not full sixty-second uploads; movements are art-directed, not measured physics."},indent=2),encoding="utf8")
print("ALL_VIDEOS_VERIFIED",flush=True)
