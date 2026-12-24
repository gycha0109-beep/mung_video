from pathlib import Path
import json, math, subprocess, wave, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor
R=Path(__file__).resolve().parent;O=R/"physics_race_01"
D=json.loads((O/"race_data.json").read_text());P=D["tracks"]
W,H,FPS,SEC=720,1280,24,62
BG=(12,23,34);FG=(236,245,250);MUT=(154,179,194);GRID=(43,62,76)
C=[ImageColor.getrgb(p["color"]) for p in P]
FONT=Path("C:/Windows/Fonts")
@functools.lru_cache(None)
def font(sz,b=True):
    return ImageFont.truetype(str(FONT/("malgunbd.ttf" if b else "malgun.ttf")),sz)
def txt(d,x,y,s,size=38,col=FG,b=True,anchor=None):
    d.text((x,y),s,font=font(size,b),fill=col,anchor=anchor)
def line(d,pts,fill,width=2):d.line(pts,fill=fill,width=width,joint="curve")
def rect(d,box,fill,rad=12,outline=None,width=1):d.rounded_rectangle(box,radius=rad,fill=fill,outline=outline,width=width)
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def interp(p,t,key):return float(np.interp(t,p["t"],p[key]))
def fade(t,a,b):return min(1,max(0,(t-a)/(b-a)))
def base(title,sub,chapter,t):
    im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im)
    txt(d,48,70,"MUNG  /  PHYSICS 01",20,(109,192,208))
    txt(d,672,70,chapter,20,MUT,False,"ra")
    line(d,[(48,110),(672,110)],GRID)
    txt(d,48,143,title,48)
    txt(d,48,212,sub,27,MUT,False)
    txt(d,48,1178,"이상적 조건의 물리 계산 · 실제 실험 영상 아님",20,MUT,False)
    rect(d,(48,1220,672,1227),GRID,3)
    rect(d,(48,1220,48+624*t/SEC,1227),(100,221,185),3)
    return im,d
@functools.lru_cache(12)
def frame(n):
    p=O/"frames"/f"frame_{n:04d}.png"
    with Image.open(p) as im:return im.convert("RGB").resize((608,878),Image.Resampling.LANCZOS)
def race(im,d,physical,show_time=False):
    n=1+int(round(min(2.1,max(0,physical))/2.1*120));im.paste(frame(n),(56,270))
    for i,p in enumerate(P):
        y=284+i*278
        rect(d,(80,y+12,278,y+52),(17,36,48),9)
        txt(d,91,y+15,["A 직선","B 완만한 시작","C 사이클로이드"][i],22,C[i])
        if show_time and physical>=p["time"]:
            rect(d,(452,y+12,635,y+55),(14,35,45),9)
            txt(d,625,y+15,f'{p["time"]:.3f} s',25,C[i],True,"ra")
    if show_time:
        rect(d,(249,1093,471,1154),(12,27,38),13)
        txt(d,360,1101,f'{min(physical,P[1]["time"]):.2f} s',31,FG,True,"ma")
def bars(d,values,maxv,unit,order,caption,progress=1):
    for k,i in enumerate(order):
        y=350+k*214
        txt(d,65,y,["A  직선","B  완만한 시작","C  사이클로이드"][i],34,C[i])
        rect(d,(65,y+66,655,y+122),GRID,10)
        wid=590*values[i]/maxv*progress
        if wid>1:rect(d,(65,y+66,65+wid,y+122),C[i],10)
        txt(d,650,y+12,f"{values[i]:.2f} {unit}",35,FG,True,"ra")
    txt(d,65,1030,caption,28,MUT,False)
def graph(d,physical,mode):
    # Shared geometry and live speed values; equal axes for every route.
    x0,x1,y0,y1=82,650,345,810
    for k in range(6):
        y=y0+(y1-y0)*k/5
        line(d,[(x0,y),(x1,y)],GRID)
        txt(d,x0-10,y-9,f'{D["drop"]*(1-k/5):.1f}',18,MUT,False,"ra")
    txt(d,85,302,"높이 (m)",22,MUT,False)
    txt(d,650,823,"수평 거리 3.93 m",22,MUT,False,"ra")
    for i,p in enumerate(P):
        pts=[(x0+(x/D["x"])*(x1-x0),y0+(y/D["drop"])*(y1-y0)) for x,y in zip(p["x"],p["y"])]
        line(d,pts,C[i],5)
        xx=interp(p,physical,"x");yy=interp(p,physical,"y")
        xp=x0+xx/D["x"]*(x1-x0);yp=y0+yy/D["drop"]*(y1-y0)
        dot(d,xp,yp,13,FG);dot(d,xp,yp,9,C[i])
        v=math.sqrt(2*D["g"]*yy)
        txt(d,70,880+i*74,["A  직선","B  완만한 시작","C  사이클로이드"][i],27,C[i])
        txt(d,648,880+i*74,f'{v:.2f} m/s',32,FG,True,"ra")
    txt(d,360,1100,f'경과 시간  {physical:.2f}초',28,MUT,True,"ma")
# Validate original frames before assembly.
for n in range(1,122):
    with Image.open(O/"frames"/f"frame_{n:04d}.png") as im:
        assert im.size==(540,780),(n,im.size);im.verify()
print("121_RACE_FRAMES_OK",flush=True)
SR=48000;audio=np.zeros((SR*SEC,2),dtype=np.float32)
def cue(t,f=550,gain=.12,dur=.20):
    x=np.arange(int(SR*dur))/SR
    sig=(np.sin(2*np.pi*f*x)+.23*np.sin(2*np.pi*f*2.02*x))*np.exp(-x/.075)*(1-np.exp(-x/.003))*gain
    j=int(t*SR);n=min(len(sig),len(audio)-j)
    if n>0:audio[j:j+n,:]+=sig[:n,None]
for t,f in [(0,270),(4,420),(10,620),(19,390),(26,480),(38,440),(47,540),(55,640)]:cue(t,f,.11)
for i,p in enumerate(P):
    cue(10+p["time"]*4.0, [720,470,1040][i],.18,.32)
    cue(55+p["time"]*2.4,[720,470,1040][i],.11,.25)
wav=O/"local_audio.wav"
with wave.open(str(wav),"wb") as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(audio,-1,1)*32767).astype(np.int16).tobytes())
mp4=O/"PHYSICS_01_FASTEST_PATH_62S.mp4"
cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","720x1280","-framerate","24","-i","pipe:0","-i",str(wav),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-t","62","-movflags","+faststart",str(mp4)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
stills=[2,8,15,22,32,43,50,59]
for f in range(SEC*FPS):
    t=f/FPS
    if t<4:
        im,d=base("가장 빠른 길은?","같은 출발점, 같은 도착점.","01  /  질문",t)
        race(im,d,min(.38,t*.16))
        rect(d,(175,1057,545,1114),(17,35,47),12)
        txt(d,360,1068,"직선이 이길까요?",32,FG,True,"ma")
    elif t<10:
        im,d=base("조건은 완전히 같다","중력 9.81 m/s² · 마찰 없음","02  /  조건",t)
        race(im,d,0)
        rect(d,(80,1068,640,1141),(14,32,44),12)
        txt(d,360,1077,"수평 3.93 m  /  낙차 2.50 m",26,FG,True,"ma")
        txt(d,360,1111,"세 구슬 모두 정지 상태에서 출발",21,MUT,False,"ma")
    elif t<19:
        im,d=base("동시에 출발!","4배 느린 재생 · 숫자는 실제 계산 시간","03  /  경주",t)
        race(im,d,min(2.1,(t-10)/4),True)
    elif t<26:
        im,d=base("곡선이 더 빨랐다","도착 시간 비교 · 짧을수록 빠름","04  /  결과",t)
        bars(d,[p["time"] for p in P],2.15,"s",[2,0,1],"C는 A보다 약 15.6% 짧은 시간",fade(t,19,20))
    elif t<38:
        phys=min(1.0,(t-26)/10)
        im,d=base("이유는 초반의 속도","더 가파른 출발은 더 일찍 속도를 얻는다.","05  /  원리",t)
        graph(d,phys,"speed")
    elif t<47:
        im,d=base("마지막 속도는 같다","도착 직전 · 마찰이 없을 때","06  /  반전",t)
        v=D["finish_speed"]
        for i,p in enumerate(P):
            y=350+i*215
            txt(d,65,y,["A  직선","B  완만한 시작","C  사이클로이드"][i],34,C[i])
            txt(d,650,y+60,f"{v:.2f} m/s",49,FG,True,"ra")
            rect(d,(65,y+125,655,y+148),GRID,9)
            rect(d,(65,y+125,65+590*fade(t,38,39.2),y+148),C[i],9)
        txt(d,65,1020,"같은 높이만큼 내려오면",31,FG)
        txt(d,65,1066,"같은 운동 에너지를 얻습니다.",28,MUT,False)
    elif t<55:
        im,d=base("가장 긴 길이 이겼다","경로의 실제 길이 비교","07  /  거리",t)
        bars(d,[p["length"] for p in P],5.25,"m",[0,1,2],"C는 직선보다 약 7.4% 더 긴 경로",fade(t,47,48))
    else:
        im,d=base("최단 거리 ≠ 최단 시간","이 곡선을 사이클로이드라고 합니다.","08  /  결론",t)
        race(im,d,min(2.1,(t-55)/2.4),True)
    if round(t,4) in stills:im.save(O/f"shot_{int(t):02d}.jpg",quality=91)
    proc.stdin.write(im.tobytes())
    if f%240==0:print("EDIT_SECONDS",t,flush=True)
proc.stdin.close()
assert proc.wait()==0
def run(args):return subprocess.run(args,capture_output=True,text=True,check=True)
j=json.loads(run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,nb_frames,r_frame_rate","-show_entries","format=duration","-of","json",str(mp4)]).stdout)
v=next(x for x in j["streams"] if x["codec_name"]=="h264")
assert (v["width"],v["height"],int(v["nb_frames"]),v["r_frame_rate"])==(720,1280,1488,"24/1")
assert abs(float(j["format"]["duration"])-62)<.05
run(["ffmpeg","-v","error","-xerror","-i",str(mp4),"-f","null","NUL"])
(O/"verification.json").write_text(json.dumps({"status":"PASS","duration":62,"frames":1488,"resolution":[720,1280],"audio":"original synthesized cue tones, no narration","times":{p["id"]:p["time"] for p in P},"source":D["source"],"assumptions":D["assumptions"]},ensure_ascii=False,indent=2),encoding="utf8")
print("FINAL_VIDEO_VERIFIED",mp4,mp4.stat().st_size,flush=True)
