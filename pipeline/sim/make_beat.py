import math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out,seed,lim,reach=sys.argv[1:5]; T="/tmp/bt"; os.makedirs(T,exist_ok=True); W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W]; d=np.hypot((xx-540)/900,(yy-1050)/1150); v=np.clip(1-d,0,1)[...,None]; rng=np.random.default_rng(1)
bg=np.array([5,5,8])+v*np.array([19,20,27])+rng.normal(size=(H,W,1))*.9; open(T+"/bg.rgb","wb").write(np.clip(bg,0,255).astype(np.uint8).tobytes())
subprocess.run(["gcc","-O3","-ffast-math",HERE+"/beat.c","-o","/tmp/beat","-lm"],check=True); sim=subprocess.Popen(["/tmp/beat",T+"/bg.rgb","/dev/stdout",T+"/ev.txt",seed,lim,reach],stdout=subprocess.PIPE)
font=subprocess.run(["fc-match","-f","%{file}","Poppins:bold"],capture_output=True,text=True).stdout; LIM=int(lim)
subprocess.run(["/tmp/beat","x","-",T+"/ev0.txt",seed,lim,reach]); F=[int(l.split()[2]) for l in open(T+"/ev0.txt") if l[0]=="F"]
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=subprocess.PIPE)
cache=(None,None); bump=0; prev=1; k=0
while True:
    b=sim.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); n=F[k]; bump=bump*.7+(1 if n!=prev else 0); prev=n; sz=150+int(min(2,bump)*7); key=(n,sz)
    if cache[0]!=key:
        q=Image.new("L",(1080,230)); ImageDraw.Draw(q).text((540,115),f"{n:,}",font=ImageFont.truetype(font,sz),anchor="mm",fill=255); cache=(key,np.asarray(q).astype(np.float32)[...,None]/255)
    m=cache[1]; z=im[210:440]; col=np.array([255,206,84] if n>=LIM else [245,246,250],np.float32); z[:]=(z*(1-m)+col*m).astype(np.uint8); enc.stdin.write(im.tobytes()); k+=1
enc.stdin.close(); enc.wait(); sim.wait()
ev=[l.split() for l in open(T+"/ev.txt")]; SR=A.SR; dur=k/30; au=np.zeros(int((dur+3)*SR)); boom=next(float(e[1]) for e in ev if e[0]=="X")
def tone(f,am,dd,dec): x=np.arange(int(dd*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2.76*f*x)*np.exp(-20*x))*np.exp(-dec*x)*np.clip(x*900,0,1)
beats=[(float(e[1]),int(e[2])) for e in ev if e[0]=="P" and float(e[1])<boom-.01]; S=[(float(e[1]),int(e[2])) for e in ev if e[0]=="S"]
pent=[0,2,4,7,9]
for t,n in beats:  # one deep thump per beat, near silence between
    x=np.arange(int(.5*SR))/SR; A.add(au,1.05*np.sin(2*np.pi*(118*x-120*x**2*(x<.3)))*np.exp(-11*x)*np.clip(x*600,0,1),t); A.add(au,tone(196,.34,.18,26),t)
    c=[q for q in S if t-.001<=q[0]<t+.5]; m=min(9,len(c))   # bright notes only when balls really split, more of them each beat
    for j in range(m):
        q=c[int(j*len(c)/m)]; dg=int(math.log2(max(2,n))*1.1)+j; A.add(au,tone(min(3600,392*2**((pent[dg%5]+12*(dg//5))/12)),.30/math.sqrt(m)*1.5,.6,8),q[0]+j*.006)
x=np.arange(int(2.2*SR))/SR; lp=np.convolve(rng.normal(size=len(x)),np.ones(24)/24,"same"); A.add(au,1.6*np.sin(2*np.pi*(62-13*x)*x)*np.exp(-2.6*x)+2.6*lp*np.exp(-3.4*x),boom); A.add(au,A.shatter(rng,dur=1.6,amp=.8),boom+.02)
for j,s in enumerate((0,4,7,12,16)): A.add(au,tone(392*2**(s/12),.3,1.8,2.6),boom+.5+j*.09)
au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.75)*1.05)*.92; q=int(.3*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(dur,1),"boom",boom,"same",F==[int(e[2]) for e in ev if e[0]=="F"],[n for _,n in beats])
