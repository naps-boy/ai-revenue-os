import math,os,random,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
W,H=1080,1920; out=sys.argv[1]; SEED=sys.argv[2]; tmp="/tmp/rb"; os.makedirs(tmp,exist_ok=True)
y=np.linspace(0,1,H)[:,None,None]; g=np.array([10,8,34])*(1-y)+np.array([74,28,92])*y; xx=np.linspace(0,1,W)[None,:,None]; mixv=1/(1+np.exp(-(xx-.5)*14)); g=(np.array([74,10,30])*(1-mixv)+np.array([10,30,92])*mixv)*(.45+.75*y); im=Image.fromarray(g.astype(np.uint8)); r=random.Random(5)
lay=Image.new("RGB",(W,H)); d=ImageDraw.Draw(lay)
for i in range(46):
    q=r.randint(12,46); x,yy=r.randint(0,W),r.randint(0,1500); c=r.choice(([(120,40,50),(120,70,30)] if x<W/2 else [(30,70,130),(50,50,130)])); d.ellipse((x-q,yy-q,x+q,yy+q),fill=c)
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
d.rounded_rectangle((330,1650,750,1720),30,fill=(120,84,40)); d.polygon([(400,1660),(680,1660),(640,1500),(440,1500)],fill=(168,122,58)); d.rounded_rectangle((330,1650,750,1668),9,fill=(236,190,96)); im.save(tmp+"/bg.png"); open(tmp+"/bg.rgb","wb").write(im.tobytes())
subprocess.run(["gcc","-O3","-ffast-math",os.path.join(HERE,"redblue.c"),"-o","/tmp/redblue","-lm"],check=True)
subprocess.run(["/tmp/redblue",tmp+"/bg.rgb",tmp+"/o.raw",tmp+"/ev.txt",SEED],check=True)
ev=[l.split() for l in open(tmp+"/ev.txt")]; F=[(int(a[2]),int(a[3]),float(a[4])) for a in ev if a[0]=="F"]; E_=[(float(a[0]),int(a[1]),float(a[2])) for a in ev if a[0]!="F"]
tb=next(t for t,k,_ in E_ if k==-1); nf=len(F); total=nf/30
font=next(p for p in subprocess.run("fc-match -f '%{file}\n' 'Poppins:bold'; fc-match -f '%{file}\n' 'DejaVu Sans:bold'",shell=True,capture_output=True,text=True).stdout.split("\n") if p)
cache={}
def num(n,sz,col):
    k=(n,sz,col)
    if k not in cache:
        f=ImageFont.truetype(font,sz); q=Image.new("RGBA",(520,250)); ImageDraw.Draw(q).text((260,132),f"{n}",font=f,anchor="mm",fill=(0,0,0,170)); q=q.filter(ImageFilter.GaussianBlur(8)); ImageDraw.Draw(q).text((260,125),f"{n}",font=f,anchor="mm",fill=col+(255,)); a=np.asarray(q).astype(np.float32)
        if len(cache)>40: cache.clear()
        cache[k]=(a[...,:3],a[...,3:]/255)
    return cache[k]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",tmp+"/v.mp4"],stdin=subprocess.PIPE)
fi=open(tmp+"/o.raw","rb"); bp=[0,0]; pv=[0,0]; sh=.5
for a_,b_,bm in F:
    a=np.frombuffer(fi.read(W*H*3),np.uint8).reshape(H,W,3).copy(); v=(a_,b_); w=a_>=b_
    for k in (0,1):
        bp[k]=bp[k]*.75+(.1 if v[k]!=pv[k] else 0); lead=(k==0)==w and a_!=b_; sz=int((176 if lead else 134)*(1+min(.14,bp[k]))+(26 if bm>0 and lead else 0)); c,al=num(v[k],sz,((255,92,98),(96,176,255))[k]); x=20 if k==0 else 540; z=a[170:420,x:x+520]; z[:]=(z*(1-al)+c*al).astype(np.uint8)
    pv=list(v); sh+=((a_+1)/(a_+b_+2)-sh)*.25; q=Image.fromarray(a[425:475]); dd=ImageDraw.Draw(q); m=int(120+840*sh); dd.rounded_rectangle((112,4,968,46),21,fill=(255,255,255)); dd.rounded_rectangle((120,11,960,39),14,fill=(40,130,250)); dd.rounded_rectangle((120,11,m,39),14,fill=(240,48,62)); dd.rectangle((m-5,4,m+5,46),fill=(255,255,255)); a[425:475]=np.asarray(q); p.stdin.write(a.tobytes())
p.stdin.close(); p.wait(); os.remove(tmp+"/o.raw")
# sound: a rising pentatonic ping per new ball, ticking clock, rising tension, boom, fireworks, happy bells
SR=A.SR; rng=np.random.default_rng(2); a=np.zeros(int((total+3)*SR)); pent=[0,2,4,7,9]; lastt=-1; cnt=0
def ping(f,am,dur=.35): x=np.arange(int(dur*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2.76*f*x)*np.exp(-20*x))*np.exp(-11*x)*np.clip(x*900,0,1)
for t,k,c in E_:  # red plays low warm notes, blue plays bright high ones, both climb as the glass fills
    if k>1 and t-lastt>.055:
        L=math.log2(k)/10; deg=int(L*8)+int(rng.integers(0,3)); f=(261.63 if c<1 else 523.25)*2**((pent[deg%5]+12*(deg//5))/12); A.add(a,ping(min(f,4200),.36 if k<60 else .22),t); lastt=t
def drum(am): x=np.arange(int(.22*SR))/SR; return am*np.sin(2*np.pi*(120-190*x)*x)*np.exp(-17*x)
t=.35; q=0
while t<tb-.7: A.add(a,drum(.5 if q%2==0 else .26),t); q+=1; t+=max(.17,.36*(1-.45*t/tb))
n=int(5.0*SR); x=np.arange(n)/SR; ri=np.sin(2*np.pi*(90*x+34*x**2))*.16*(x/5)**2+rng.normal(size=n)*.05*(x/5)**3; A.add(a,ri,tb-5.0)
n=int(2.2*SR); x=np.arange(n)/SR; lp=np.convolve(rng.normal(size=n),np.ones(24)/24,"same"); A.add(a,1.5*np.sin(2*np.pi*(62-14*x)*x)*np.exp(-2.6*x)+3.0*lp*np.exp(-3.2*x),tb); A.add(a,A.shatter(rng,dur=1.6,amp=.8),tb+.02)
for t,k,_ in E_:
    if k==-2: A.add(a,ping(95,.5,.4),t); A.add(a,A.shatter(rng,dur=.7,amp=.2),t+.05)
for i,f in enumerate((523.25,698.46,698.46,698.46,880,783.99,698.46,783.99,880)): A.add(a,A.bell(f*2,1.4,.42),tb+.55+[0,.32,.8,.96,1.28,1.6,2.08,2.24,2.56][i])
a=a[:int(total*SR)]; a=np.tanh(a/np.percentile(abs(a),99.7)*1.1)*.92; q=int(.3*SR); a[-q:]*=np.linspace(1,0,q); A.write_wav(tmp+"/a.wav",a)
subprocess.run(["ffmpeg","-v","error","-y","-i",tmp+"/v.mp4","-i",tmp+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(total,2),"boom",round(tb,2),"splits",sum(k>0 for _,k,_ in E_))
