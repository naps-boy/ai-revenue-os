import math,os,random,subprocess,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
out=sys.argv[1]; T="/tmp/sp"; os.makedirs(T,exist_ok=True); U=.182
# Beethoven, Fur Elise (1810): (semitones from A4, length in sixteenths)
E5,Ds,D5,C5,B4,A4,Gs,G4,F4,E4,C4,F5=7,6,5,3,2,0,-1,-2,-4,-5,-9,8
th=[(E5,1),(Ds,1),(E5,1),(Ds,1),(E5,1),(B4,1),(D5,1),(C5,1),(A4,3),(C4,1),(E4,1),(A4,1),(B4,3)]
a1=th+[(E4,1),(Gs,1),(B4,1),(C5,3),(E4,1)]; a2=th+[(E4,1),(C5,1),(B4,1)]
mid=[(A4,3),(B4,1),(C5,1),(D5,1),(E5,3),(G4,1),(F5,1),(E5,1),(D5,3),(F4,1),(E5,1),(D5,1),(C5,3),(E4,1),(D5,1),(C5,1),(B4,4)]
mel=a1+a2+mid+a2+[(A4,6)]
r=random.Random(11); t=.42; x=-150.; y=0.; d=1; ST=[]; off=[.36,.82,1.05,.62,.9,.78]; shp={n:i%6 for i,n in enumerate(sorted({n for n,_ in mel}))}
for i,(n,l) in enumerate(mel):
    big=i==len(mel)-1; k=2 if big else shp[n]; R=190 if big else 84
    ST.append(dict(t=t,n=n,l=l,x=x,y=y,k=k,big=big,hue=(n+9)/18*.86+.0,top=off[k]*R)); t+=l*U
    nx=x+d*r.uniform(185,235); 
    if abs(nx)>330: d=-d; nx=x+d*r.uniform(185,235)
    x=nx; y+=135 if l==1 else 250
    if i==len(mel)-2: x=0; y+=230
land=lambda s:s["y"]-s["top"]-50
FPS=30; tend=ST[-1]["t"]; dur=tend+2.3; FR=[]; cy=land(ST[0])+120; px=py=None; ts=[s["t"] for s in ST]
for f in range(int(dur*FPS)):
    q=f/FPS; i=int(np.searchsorted(ts,q+1e-6,"right"))-1; endk=0
    if i<0: bx=ST[0]["x"]-60*(1-q/ts[0]); by=land(ST[0])-560*(1-(q/ts[0])**2)
    elif i==len(ST)-1:
        u=q-tend; bx=ST[-1]["x"]; b=.62; hh=250; endk=min(1,u*3); by=land(ST[-1])
        while u>b and hh>12: u-=b; b*=.72; hh*=.52
        by-=4*hh*max(0,(u/b))*(max(0,1-u/b)) if hh>12 else 0
    else:
        s,e=ST[i],ST[i+1]; D=e["t"]-s["t"]; u=q-s["t"]; dy=land(e)-land(s); h=(34 if s["l"]==1 else 210); h=max(h,-dy+30)
        g=((math.sqrt(2*h)+math.sqrt(2*(h+dy)))/D)**2; by=land(s)-math.sqrt(2*g*h)*u+.5*g*u*u; bx=s["x"]+(e["x"]-s["x"])*u/D
    near=min((abs(q-w) for w in ts if q>=w-.02),default=9); sq=math.exp(-22*max(0,near)) if i>=0 else 0
    ahead=ST[min(len(ST)-1,i+2)]["y"] if i>=0 else 200; tgt=(by*.35+ahead*.65)+40; tgt=min(tgt,ST[-1]["y"]-170); cy+=(tgt-cy)*.13
    ang=math.atan2(by-(py if py is not None else by),bx-(px if px is not None else bx)) if px is not None else 1.5; px,py=bx,by
    z=1.12-.0*q; FR.append((bx,by,cy,z,sq,sq,ang,endk))
np.array([(s["x"],s["y"],s["k"],s["hue"],s["t"],1 if s["big"] else 0) for s in ST],np.float32).tofile(T+"/steps.bin"); np.array(FR,np.float32).tofile(T+"/frames.bin")
subprocess.run(["gcc","-O3","-march=native","-ffast-math",HERE+"/steps.c","-o","/tmp/steps","-lm"],check=True); p=subprocess.Popen(["/tmp/steps",T,"/dev/stdout"],stdout=subprocess.PIPE)
subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=p.stdout,check=True); p.wait()
SR=A.SR; au=np.zeros(int((dur+3)*SR)); rng=np.random.default_rng(2)
def note(f,am,d):  # warm music-box / piano tone, one per landing, nothing underneath
    x=np.arange(int(d*SR))/SR; y=np.sin(2*np.pi*f*x)*np.exp(-3.6*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-6*x)+.18*np.sin(2*np.pi*3*f*x)*np.exp(-9*x)+.10*np.sin(2*np.pi*4.01*f*x)*np.exp(-16*x)+.30*np.sin(np.pi*f*x)*np.exp(-5*x); k=int(.01*SR); y[:k]+=rng.normal(size=k)*.10*np.linspace(1,0,k); return am*y*np.clip(x*800,0,1)
for s in ST:
    A.add(au,note(440*2**(s["n"]/12),.5 if s["l"]==1 else .62,1.3),s["t"]); w=np.arange(int(.1*SR))/SR; A.add(au,.22*np.sin(2*np.pi*(120-300*w)*w)*np.exp(-34*w),s["t"])
for j,n in enumerate((-24,-12,-9,-5,0,3,7,12)): A.add(au,note(440*2**(n/12),.34,2.2),tend+j*.045)
au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.6)*1.0)*.9; q=int(.4*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",round(dur,1),"notes",len(ST),"depth",round(y))
