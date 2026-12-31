import math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out=sys.argv[1]; T="/tmp/bo"; os.makedirs(T,exist_ok=True); W,H=1080,1920; rng=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W]; v=np.clip(1-np.hypot((xx-540)/900,(yy-1150)/1200),0,1)[...,None]; open(T+"/bg.rgb","wb").write(np.clip(np.array([5,5,10])+v*np.array([26,20,38])+rng.normal(size=(H,W,1))*.9,0,255).astype(np.uint8).tobytes())
font=subprocess.run(["fc-match","-f","%{file}","Poppins:bold"],capture_output=True,text=True).stdout
subprocess.run(["gcc","-O3","-ffast-math",HERE+"/bottle.c","-o","/tmp/bottle","-lm"],check=True); subprocess.run(["/tmp/bottle","x","-",T+"/ev0.txt"]); F=[(int(l.split()[2]),float(l.split()[4])) for l in open(T+"/ev0.txt") if l[0]=="F"]
sim=subprocess.Popen(["/tmp/bottle",T+"/bg.rgb","/dev/stdout",T+"/ev.txt"],stdout=subprocess.PIPE); enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","21","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=subprocess.PIPE); k=0; pv=1; bump=0
while True:
    b=sim.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); n,bm=F[k]; bump=1 if n!=pv else bump*.8; pv=n
    if bm<0:
        q=Image.new("L",(1080,220)); ImageDraw.Draw(q).text((540,110),str(n),font=ImageFont.truetype(font,int(150*(1+.22*bump))),anchor="mm",fill=255); a=np.asarray(q).astype(np.float32)[...,None]/255; z=im[165:385]; z[:]=(z*(1-a)+np.array([255,206,84] if n>=256 else [245,246,250],np.float32)*a).astype(np.uint8)
    enc.stdin.write(im.tobytes()); k+=1
enc.stdin.close(); enc.wait(); sim.wait()
ev=[l.split() for l in open(T+"/ev.txt")]; SR=A.SR; dur=k/30; au=np.zeros(int((dur+3)*SR)); boom=next(float(e[1]) for e in ev if e[0]=="X"); ticks=[float(e[1]) for e in ev if e[0]=="T"]
def tone(f,am,dd,dec): x=np.arange(int(dd*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2.76*f*x)*np.exp(-20*x))*np.exp(-dec*x)*np.clip(x*900,0,1)
for i,t in enumerate(ticks):
    x=np.arange(int(.35*SR))/SR; A.add(au,.95*np.sin(2*np.pi*(125-140*x)*x)*np.exp(-13*x),t)
    for j in range(min(7,1+i)): A.add(au,tone(1318*2**(rng.integers(0,8)/12*1.0)*1.0,.12,.12,32),t+.03+rng.random()*.22)   # glassy rattle of balls
    for j in range(min(4,1+i//2)): A.add(au,tone(392*2**(([0,4,7,12][j]+i)/12),.24,.45,9),t+j*.008)
x=np.arange(int(.09*SR))/SR; A.add(au,2.6*np.sin(2*np.pi*(420*x+5200*x**2))*np.exp(-45*x),boom); A.add(au,2.2*rng.normal(size=int(.03*SR))*np.linspace(1,0,int(.03*SR))**2,boom); x=np.arange(int(1*SR))/SR; A.add(au,1.3*np.sin(2*np.pi*(70-25*x)*x)*np.exp(-6*x),boom)
m=int(3.4*SR); fz=np.diff(rng.normal(size=m+1)); A.add(au,fz*.10*np.exp(-np.arange(m)/SR*1.1),boom+.03)
for e in ev:
    if e[0]=="W": A.add(au,tone(95,.4,.35,9),float(e[1])); A.add(au,A.shatter(rng,dur=.6,amp=.13),float(e[1])+.05)
for i,n in enumerate((4,4,5,7,7,5,4,2,0,0,2,4,4,2,2)): A.add(au,A.bell(1046.5*2**(n/12),1.5,.44),boom+.55+[0,.27,.54,.81,1.08,1.35,1.62,1.89,2.16,2.43,2.7,2.97,3.24,3.64,3.78][i])   # Ode to Joy
au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.7)*1.05)*.92; q=int(.4*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(dur,1),"pop",round(boom,2),"same",F==[(int(e[2]),float(e[4])) for e in ev if e[0]=="F"])
