import math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out=sys.argv[1]; T="/tmp/cd"; os.makedirs(T,exist_ok=True); W,H=1080,1920; rng=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W]; v=np.clip(1-np.hypot((xx-540)/950,(yy-1040)/1250),0,1)[...,None]; open(T+"/bg.rgb","wb").write(np.clip(np.array([5,5,10])+v*np.array([20,20,36])+rng.normal(size=(H,W,1))*.9,0,255).astype(np.uint8).tobytes())
font=subprocess.run(["fc-match","-f","%{file}","Poppins:bold"],capture_output=True,text=True).stdout
m=Image.new("L",(W,H)); d=ImageDraw.Draw(m); f=ImageFont.truetype(font,760); d.text((540,640),"20",font=f,anchor="mm",fill=255); d.text((540,1270),"27",font=f,anchor="mm",fill=255); bb=m.getbbox(); s=min(960/(bb[2]-bb[0]),1240/(bb[3]-bb[1])); g=m.crop(bb).resize((int((bb[2]-bb[0])*s),int((bb[3]-bb[1])*s))); m=Image.new("L",(W,H)); m.paste(g,(540-g.width//2,1000-g.height//2)); M=np.asarray(m)>128
def pts(sp): return [(x+(sp/2 if j%2 else 0),y) for j,y in enumerate(np.arange(200,1800,sp*.866)) for x in np.arange(20,1050,sp) if M[int(y),min(W-1,int(x+(sp/2 if j%2 else 0)))]]
lo,hi=12.,60.
for _ in range(30):
    mid=(lo+hi)/2
    if len(pts(mid))>1024: lo=mid
    else: hi=mid
P=pts(hi); print("spacing",round(hi,1),"points",len(P)); P=(P+[P[i] for i in rng.integers(0,len(P),1024-len(P))])[:1024]; P=np.array(P,np.float32); rng.shuffle(P); P.tofile(T+"/t.bin")
subprocess.run(["gcc","-O3","-ffast-math",HERE+"/countdown.c","-o","/tmp/countdown","-lm"],check=True); subprocess.run(["/tmp/countdown","x","-",T+"/ev0.txt",T+"/t.bin"]); F=[(int(l.split()[2]),int(l.split()[3]),float(l.split()[4])) for l in open(T+"/ev0.txt") if l[0]=="F"]
sim=subprocess.Popen(["/tmp/countdown",T+"/bg.rgb","/dev/stdout",T+"/ev.txt",T+"/t.bin"],stdout=subprocess.PIPE); enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=subprocess.PIPE)
k=0; last=None; bump=0; cache=(None,None)
while True:
    b=sim.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); n,dn,bm=F[k]; left=10-dn
    if bm<0:
        bump=1 if left!=last else bump*.8; last=left; sz=int(230*(1+.28*bump)); key=(left,sz)
        if cache[0]!=key:
            q=Image.new("L",(1080,330)); ImageDraw.Draw(q).text((540,165),str(left),font=ImageFont.truetype(font,sz),anchor="mm",fill=255); cache=(key,np.asarray(q).astype(np.float32)[...,None]/255)
        a=cache[1]; z=im[165:495]; z[:]=(z*(1-a)+np.array([255,206,84] if left<=3 else [245,246,250],np.float32)*a).astype(np.uint8)
    enc.stdin.write(im.tobytes()); k+=1
enc.stdin.close(); enc.wait(); sim.wait()
ev=[l.split() for l in open(T+"/ev.txt")]; SR=A.SR; dur=k/30; au=np.zeros(int((dur+3)*SR)); boom=next(float(e[1]) for e in ev if e[0]=="X"); ticks=[float(e[1]) for e in ev if e[0]=="T"]
def tone(f,am,dd,dec): x=np.arange(int(dd*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2.76*f*x)*np.exp(-20*x))*np.exp(-dec*x)*np.clip(x*900,0,1)
for i,t in enumerate(ticks):  # one tick a second, nothing between
    x=np.arange(int(.35*SR))/SR; A.add(au,.95*np.sin(2*np.pi*(130-150*x)*x)*np.exp(-13*x),t); A.add(au,tone(1700,.35,.05,60),t)
    for j in range(min(6,1+i//2)): A.add(au,tone(523.25*2**(([0,4,7,12,16,19][j])/12),.26/math.sqrt(1+i//2)*1.3,.5,8),t+j*.008)
x=np.arange(int(2.2*SR))/SR; lp=np.convolve(rng.normal(size=len(x)),np.ones(24)/24,"same"); A.add(au,1.6*np.sin(2*np.pi*(62-13*x)*x)*np.exp(-2.6*x)+2.6*lp*np.exp(-3.4*x),boom); A.add(au,A.shatter(rng,dur=1.6,amp=.8),boom+.02)
for e in ev:
    if e[0]=="W": A.add(au,tone(95,.4,.35,9),float(e[1])); A.add(au,A.shatter(rng,dur=.6,amp=.14),float(e[1])+.05)
for i,f in enumerate((523.25,698.46,698.46,698.46,880,783.99,698.46,783.99,880,698.46,698.46,880,1046.5,1174.66)): A.add(au,A.bell(f*2,1.6,.46),boom+.6+[0,.3,.72,.87,1.17,1.47,1.89,2.04,2.34,2.64,2.94,3.12,3.3,3.6][i])
au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.7)*1.05)*.92; q=int(.4*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(dur,1),"boom",round(boom,2),"ticks",len(ticks))
