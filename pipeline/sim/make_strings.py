import math,os,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","ornaments")); import assemble as A
T="/tmp/st"; os.makedirs(T,exist_ok=True); NAMES=["Brazil","India","Nigeria","USA","Morocco","Indonesia"]
def star(d,x,y,r,**k): d.polygon([(x+(r if i%2==0 else r*.382)*math.sin(i*math.pi/5),y-(r if i%2==0 else r*.382)*math.cos(i*math.pi/5)) for i in range(10)],**k)
def flags():
    S=1024; o=[]
    for n in NAMES:
        im=Image.new("RGB",(S,S)); d=ImageDraw.Draw(im); c=S/2
        if n=="Brazil": d.rectangle((0,0,S,S),fill=(0,151,57)); d.polygon([(60,c),(c,190),(S-60,c),(c,S-190)],fill=(254,221,0)); d.ellipse((c-190,c-190,c+190,c+190),fill=(1,33,105)); d.arc((c-330,c-60,c+330,c+520),238,300,fill=(255,255,255),width=34)
        if n=="India":
            for i,q in enumerate(((255,153,51),(255,255,255),(19,136,8))): d.rectangle((0,i*S/3,S,(i+1)*S/3),fill=q)
            r=135; d.ellipse((c-r,c-r,c+r,c+r),outline=(0,0,128),width=20); d.ellipse((c-24,c-24,c+24,c+24),fill=(0,0,128))
            for i in range(24): a=i*math.pi/12; d.line((c,c,c+r*math.cos(a),c+r*math.sin(a)),fill=(0,0,128),width=8)
        if n=="Nigeria": d.rectangle((0,0,S,S),fill=(0,135,81)); d.rectangle((S/3,0,S*2/3,S),fill=(255,255,255))
        if n=="USA":
            for i in range(13): d.rectangle((0,i*S/13,S,(i+1)*S/13),fill=(191,10,48) if i%2==0 else (255,255,255))
            d.rectangle((0,0,S*.56,S*7/13),fill=(10,49,97))
            for r_ in range(9):
                for c_ in range(6 if r_%2==0 else 5): star(d,S*.56*(c_*2+1+(r_%2))/12,S*7/13*(r_+1)/10,19,fill=(255,255,255))
        if n=="Morocco":
            d.rectangle((0,0,S,S),fill=(193,39,45)); q=[(c+270*math.sin(i*4*math.pi/5),c+15-270*math.cos(i*4*math.pi/5)) for i in range(6)]; d.line(q+[q[1]],fill=(0,98,51),width=46,joint="curve")
        if n=="Indonesia": d.rectangle((0,0,S,c),fill=(220,20,40)); d.rectangle((0,c,S,S),fill=(255,255,255))
        o.append(im.resize((256,256),Image.LANCZOS).tobytes())
    open(T+"/flags.rgb","wb").write(b"".join(o))
if __name__=="__main__":
    out,seed=sys.argv[1],sys.argv[2]; flags(); subprocess.run(["gcc","-O3","-ffast-math",HERE+"/strings.c","-o","/tmp/strings","-lm"],check=True)
    p=subprocess.Popen(["/tmp/strings",T,"/dev/stdout",seed],stdout=subprocess.PIPE)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p",T+"/v.mp4"],stdin=p.stdout,check=True); p.wait()
    ev=[l.split() for l in open(f"{T}/ev_{seed}.txt")]; dur=sum(e[0]=="F" for e in ev)/30; SR=A.SR; au=np.zeros(int((dur+3)*SR)); rng=np.random.default_rng(4)
    ode=[4,4,5,7,7,5,4,2,0,0,2,4,4,2,2,4,4,5,7,7,5,4,2,0,0,2,4,2,0,0]
    def tone(f,am,d,k): x=np.arange(int(d*SR))/SR; return am*(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)*np.exp(-6*x)+.15*np.sin(2*np.pi*3.98*f*x)*np.exp(-20*x))*np.exp(-k*x)*np.clip(x*700,0,1)
    i=0; lc=-1
    for e in ev:
        if e[0]=="F": continue
        t=float(e[1])
        if e[0]=="B": A.add(au,tone(523.25*2**(ode[i%30]/12),.5,.8,6),t); i+=1
        if e[0]=="C" and t-lc>.05: A.add(au,tone(1568*2**(rng.integers(0,3)*2/12),.13,.12,34),t); lc=t
        if e[0]=="H": A.add(au,tone(150,.34,.12,30),t)
        if e[0]=="X": A.add(au,A.shatter(rng,dur=1.0,amp=.75),t); x=np.arange(int(.6*SR))/SR; A.add(au,.9*np.sin(2*np.pi*(70-30*x)*x)*np.exp(-7*x),t)
        if e[0]=="W":
            for j,n in enumerate((4,4,5,7,12,16,19)): A.add(au,tone(523.25*2**(n/12),.5,1.6,2.6),t+.45+j*.16)
    au=au[:int(dur*SR)]; au=np.tanh(au/np.percentile(abs(au),99.7)*1.05)*.9; q=int(.3*SR); au[-q:]*=np.linspace(1,0,q); A.write_wav(T+"/a.wav",au)
    subprocess.run(["ffmpeg","-v","error","-y","-i",T+"/v.mp4","-i",T+"/a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("ok",dur,[e for e in ev if e[0] in "XW"])
