import math,os,random,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
W,H=1080,1920; out=sys.argv[1]; COUNT='count' in sys.argv[2:]; tmp="/tmp/sg"; os.makedirs(tmp,exist_ok=True)
y=np.linspace(0,1,H)[:,None,None]; g=np.array([8,22,58])*(1-y)+np.array([38,120,150])*y; im=Image.fromarray(np.broadcast_to(g,(H,W,3)).astype(np.uint8).copy()); r=random.Random(8)
lay=Image.new("RGB",(W,H)); d=ImageDraw.Draw(lay)
for i in range(46):
    q=r.randint(12,46); x,yy=r.randint(0,W),r.randint(0,1500); c=r.choice([(120,70,20),(110,24,50),(24,60,110),(90,40,110)]); d.ellipse((x-q,yy-q,x+q,yy+q),fill=c)
im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(lay.filter(ImageFilter.GaussianBlur(5))).astype(int)//2,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
for i in range(140): x,yy=r.randint(0,W),r.randint(0,1450); q=r.choice([1,1,2]); d.ellipse((x-q,yy-q,x+q,yy+q),fill=(225,220,255))
# village roofs with lit windows, snow, clock stand
x=-40
while x<W+40:
    w=r.randint(120,190); h=r.randint(150,300); b=1690; d.rectangle((x,b-h,x+w,b),fill=(30,16,52)); d.polygon([(x-14,b-h),(x+w/2,b-h-80),(x+w+14,b-h)],fill=(214,218,242)); d.polygon([(x+6,b-h),(x+w/2,b-h-58),(x+w-6,b-h)],fill=(44,22,66))
    for wx in range(x+22,x+w-30,46):
        for wy in range(b-h+30,b-40,60):
            if r.random()<.75: d.rounded_rectangle((wx,wy,wx+22,wy+30),5,fill=(255,196,92))
    x+=w+r.randint(4,26)
for k,(c,o) in enumerate((((168,176,222),1650),((206,212,244),1690))): d.polygon([(0,H)]+[(q,o+26*math.sin(q/170+k*2)) for q in range(0,W+20,20)]+[(W,H)],fill=c)

for x,h in ((40,430),(985,470),(170,300),(900,280)):
    for q in range(3): d.polygon([(x-h*.26+q*h*.05,1720-h*.27*q),(x,1720-h*.27*q-h*.46),(x+h*.26-q*h*.05,1720-h*.27*q)],fill=[(16,84,78),(22,102,90),(30,122,104)][q]); d.polygon([(x-h*.05,1720-h*.27*q-h*.37),(x,1720-h*.27*q-h*.46),(x+h*.05,1720-h*.27*q-h*.37)],fill=(226,240,250))
im.save(tmp+"/bg.png"); open(tmp+"/bg.rgb","wb").write(im.tobytes())
subprocess.run(["gcc","-O3","-ffast-math",os.path.join(HERE,"snowglobe.c"),"-o","/tmp/snowglobe","-lm"],check=True)
subprocess.run(["/tmp/snowglobe",tmp+"/bg.rgb",tmp+"/o.raw",tmp+"/ev.txt"],check=True)
ev=[l.split() for l in open(tmp+"/ev.txt")]; F=[(int(a[2]),float(a[3])) for a in ev if a[0]=="F"]; E_=[(float(a[0]),int(a[1]),float(a[2])) for a in ev if a[0]!="F"]
tb=next(t for t,k,_ in E_ if k==-1); nf=len(F); total=nf/30
font=next(p for p in subprocess.run("fc-match -f '%{file}\n' 'Poppins:bold'; fc-match -f '%{file}\n' 'DejaVu Sans:bold'",shell=True,capture_output=True,text=True).stdout.split("\n") if p)
cache={}
def num(n,sz):
    if (n,sz) not in cache:
        f=ImageFont.truetype(font,sz); q=Image.new("RGBA",(900,280)); dd=ImageDraw.Draw(q); dd.text((450,146),f"{n}",font=f,anchor="mm",fill=(0,0,0,150)); q=q.filter(ImageFilter.GaussianBlur(9)); ImageDraw.Draw(q).text((450,138),f"{n}",font=f,anchor="mm",fill=(255,255,255,255) if n<2027 else (255,206,84,255)); cache.clear(); a=np.asarray(q).astype(np.float32); cache[(n,sz)]=(a[...,:3],a[...,3:]/255)
    return cache[(n,sz)]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",tmp+"/v.mp4"],stdin=subprocess.PIPE)
fi=open(tmp+"/o.raw","rb"); prev=1; bump=0
for n,sh in F:
    a=np.frombuffer(fi.read(W*H*3),np.uint8).reshape(H,W,3).copy(); bump=bump*.75+(.12 if n!=prev else 0); prev=n; 
    if COUNT:
        c,al=num(n,int(170*(1+min(.16,bump))+ (22 if n==2027 else 0))); z=a[190:470,90:990]; z[:]=(z*(1-al)+c*al).astype(np.uint8); 
    p.stdin.write(a.tobytes())
p.stdin.close(); p.wait(); os.remove(tmp+"/o.raw")
# sound: a rising pentatonic ping per new ball, ticking clock, rising tension, boom, fireworks, happy bells
SR=A.SR; rng=np.random.default_rng(2); a=np.zeros(int((total+3)*SR)); pent=[0,2,4,7,9]; lastt=-1; cnt=0
def ping(f,am,dur=.35): x=np.arange(int(dur*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2.76*f*x)*np.exp(-20*x))*np.exp(-11*x)*np.clip(x*900,0,1)
TW=[0,0,7,7,9,9,7,5,5,4,4,2,2,0,7,7,5,5,4,4,2,7,7,5,5,4,4,2,0,0,7,7,9,9,7,5,5,4,4,2,2,0]
for t,k,_ in E_:  # every new snowball plays the next note of Twinkle Twinkle, faster and faster
    if k>1 and t-lastt>.075:
        f=523.25*2**((TW[cnt%42]+12*((cnt//42)%2))/12); A.add(a,ping(f,.42 if k<80 else .24,.5),t); lastt=t; cnt+=1
t=1.5
while t<tb-.8: A.add(a,A.jingle(rng,.07),t); t+=.3653
n=int(5.0*SR); x=np.arange(n)/SR; ri=np.sin(2*np.pi*(90*x+34*x**2))*.16*(x/5)**2+rng.normal(size=n)*.05*(x/5)**3; A.add(a,ri,tb-5.0)
n=int(2.2*SR); x=np.arange(n)/SR; lp=np.convolve(rng.normal(size=n),np.ones(24)/24,"same"); A.add(a,1.5*np.sin(2*np.pi*(62-14*x)*x)*np.exp(-2.6*x)+3.0*lp*np.exp(-3.2*x),tb); A.add(a,A.shatter(rng,dur=1.6,amp=.8),tb+.02)
for t,k,_ in E_:
    if k==-2: A.add(a,ping(95,.5,.4),t); A.add(a,A.shatter(rng,dur=.7,amp=.2),t+.05)
for i,f in enumerate((523.25,523.25,783.99,783.99,880,880,783.99)): A.add(a,A.bell(f*2,1.4,.42),tb+.55+i*.34)
a=a[:int(total*SR)]; a=np.tanh(a/np.percentile(abs(a),99.7)*1.1)*.92; q=int(.3*SR); a[-q:]*=np.linspace(1,0,q); A.write_wav(tmp+"/a.wav",a)
subprocess.run(["ffmpeg","-v","error","-y","-i",tmp+"/v.mp4","-i",tmp+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(total,2),"boom",round(tb,2),"splits",sum(k>0 for _,k,_ in E_))
