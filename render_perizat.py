import sys, numpy as np, cv2, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=720,1280,30,22
NAME=sys.argv[1] if len(sys.argv)>1 else 'Perizat'
OUT=sys.argv[2] if len(sys.argv)>2 else 'perizat_silent.mp4'
rng=np.random.default_rng(7); random.seed(7)
import os, sys
BOLD=['fonts/Poppins-Bold.ttf','C:/Windows/Fonts/arialbd.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','Poppins-Bold.ttf']
ITAL=['fonts/Lora-Italic-Variable.ttf','C:/Windows/Fonts/georgiai.ttf','/System/Library/Fonts/Supplemental/Georgia Italic.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf','Lora-Italic-Variable.ttf']
def font(f,s):
    for p in (BOLD if 'Bold' in f else ITAL):
        if os.path.exists(p): return ImageFont.truetype(p,int(s))
    sys.exit('Shrift tabilmadi: fontti skript janina qoyin')

def sample(img,step=3):
    a=np.array(img); al=a[::step,::step,3]
    ys,xs=np.nonzero(al>110)
    pts=np.c_[xs*step,ys*step,a[ys*step,xs*step,0],a[ys*step,xs*step,1],a[ys*step,xs*step,2]].astype(np.float32)
    rng.shuffle(pts); return pts

def heart(d,cx,cy,s,fill):
    t=np.linspace(0,2*math.pi,80)
    x=16*np.sin(t)**3; y=-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))
    d.polygon([(cx+px*s/16,cy+py*s/16) for px,py in zip(x,y)],fill=fill)

def envelope():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    w=W*.84; h=w*.62; x=W/2-w/2; y=H*.4-h/2; g=(255,196,107,255)
    d.rectangle([x,y,x+w,y+h],outline=g,width=5)
    d.line([(x,y),(W/2,y+h*.56),(x+w,y)],fill=g,width=5,joint='curve')
    d.line([(x,y+h),(x+w*.36,y+h*.5)],fill=g,width=5); d.line([(x+w,y+h),(x+w*.64,y+h*.5)],fill=g,width=5)
    heart(d,W/2,y+h*.34,h*.2,(255,122,107,255))
    f=font('Poppins-Bold.ttf',h*.15); d.text((W/2,y+h*.66),'FOR YOU',font=f,fill=(255,208,138,255),anchor='mm')
    return sample(im)

def nameshape():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    s=200; f=font('Lora-Italic-Variable.ttf',s); wd=d.textlength(NAME,font=f)
    s=min(s*W*.84/wd,H*.2); f=font('Lora-Italic-Variable.ttf',s)
    d.text((W/2,H*.42),NAME,font=f,fill=(255,215,168,255),anchor='mm')
    return sample(im,3)

def rose():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx,cy,R=W/2,H*.27,min(W*.17,H*.095)
    # stem
    pts=[]
    for t in np.linspace(0,1,40):
        x=(1-t)**2*cx+2*(1-t)*t*(cx-R*.25)+t*t*(cx-R*.05); y=(1-t)**2*(cy+R*.8)+2*(1-t)*t*(cy+R*1.6)+t*t*(cy+R*2.5)
        pts.append((x,y))
    d.line(pts,fill=(92,196,108,255),width=int(R*.16))
    for s,yy in((-1,1.5),(1,1.9)):
        ox,oy=cx+s*R*.05,cy+R*yy; poly=[]
        for t in np.linspace(0,2*math.pi,30):
            px,py=s*R*.35+R*.42*math.cos(t),R*.15*math.sin(t); ang=s*.7
            poly.append((ox+px*math.cos(ang)-py*math.sin(ang),oy+px*math.sin(ang)+py*math.cos(ang)))
        d.polygon(poly,fill=(79,184,98,255))
    d.ellipse([cx-R*.78,cy-R*.78,cx+R*.78,cy+R*.78],fill=(210,50,55,140))
    cols=[(255,90,78),(255,122,92),(232,64,63),(255,154,106),(217,50,58)]
    for k in range(8):
        a=k*2.4; ccx=cx+math.cos(a)*R*.3; ccy=cy-R*.05+math.sin(a)*R*.25; r=R*(.45+(k%3)*.14)
        d.arc([ccx-r,ccy-r,ccx+r,ccy+r],math.degrees(a),math.degrees(a+math.pi*1.25),fill=cols[k%5]+(255,),width=int(R*.15))
    sp=[(cx+math.cos(a)*a*R*.035,cy+math.sin(a)*a*R*.035) for a in np.arange(0,14,.2)]
    d.line(sp,fill=(255,178,122,255),width=int(R*.1))
    f=font('Lora-Italic-Variable.ttf',46); d.text((cx,H*.6),'Sen ushın',font=f,fill=(243,217,176,255),anchor='mm')
    f=font('Lora-Italic-Variable.ttf',140); wd=d.textlength(NAME,font=f)
    if wd>W*.8: f=font('Lora-Italic-Variable.ttf',140*W*.8/wd)
    d.text((cx,H*.69),NAME,font=f,fill=(255,178,122,255),anchor='mm')
    return sample(im,3)

T={'env':envelope(),'name':nameshape(),'rose':rose()}
N=4200
pos=np.c_[rng.uniform(0,W,N),rng.uniform(0,H,N)].astype(np.float32); vel=np.zeros((N,2),np.float32)
col=np.tile(np.array([255,190,120],np.float32),(N,1)); tcol=col.copy(); tgt=pos.copy()
alpha=rng.uniform(.55,1,N).astype(np.float32); seed=rng.uniform(0,7,N).astype(np.float32)
delay=rng.uniform(0,.7,N).astype(np.float32); ang=rng.uniform(0,7,N); rad=rng.uniform(15,W*.4,N); sw=rng.uniform(.8,2.4,N)
timeline=[(0,'env'),(4.2,'swirl'),(6.4,'name'),(10.4,'rose')]
glowspec={'env':(W/2,H*.4,.14),'swirl':(W/2,H*.42,.5),'name':(W/2,H*.42,.4),'rose':(W/2,H*.3,.4)}
def settarget(ph):
    pts=T[ph]; q=pts[np.arange(N)%len(pts)]
    tgt[:]=q[:,:2]+rng.uniform(-1.2,1.2,(N,2)); tcol[:]=q[:,2:5]
yy,xx=np.mgrid[0:H,0:W]
stars=np.c_[rng.uniform(0,W,170),rng.uniform(0,H,170),rng.uniform(0,7,170)]
bg=np.zeros((H,W,3),np.float32); bg[:]=(18,10,8)  # BGR deep navy
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
cur=None; pstart=0; glow=np.array([W/2,H*.4,0.14]); dt=1/FPS
for fi in range(FPS*DUR):
    t=fi*dt
    ph=[p for s,p in timeline if t>=s][-1]
    if ph!=cur:
        cur=ph; pstart=t
        if ph=='swirl':
            tcol[:,0]=255; tcol[:,1]=rng.uniform(80,170,N); tcol[:,2]=rng.uniform(80,120,N)
        else: settarget(ph)
    el=t-pstart
    if ph=='swirl':
        a=ang+t*sw; rr=rad*(1+.2*np.sin(t*2+seed))
        tgt[:,0]=W/2+np.cos(a)*rr*1.5; tgt[:,1]=H*.42+np.sin(a)*rr*.65; k=np.full(N,7,np.float32)
    else: k=16*np.clip((el-delay)*3,0,1)
    vel+=(tgt-pos)*k[:,None]*dt; vel*=math.exp(-4.5*dt); pos+=vel*dt
    col+=(tcol-col)*min(1,dt*4)
    gx,gy,ga=glowspec[ph]; glow+=(np.array([gx,gy,ga])-glow)*min(1,dt*2)
    d2=((xx-glow[0])**2+(yy-glow[1])**2)/(W*.55)**2
    buf=bg+np.exp(-d2)[:,:,None]*glow[2]*np.array([100,140,255],np.float32)*.45
    for s in stars:
        buf[int(s[1]),int(s[0])]+=255*(.25+.5*abs(math.sin(t*.8+s[2])))
    tw=(.65+.35*np.sin(t*3+seed*5))*alpha
    ix=(pos[:,0]+np.sin(t*2+seed)*.6).astype(int); iy=(pos[:,1]+np.cos(t*2.3+seed)*.6).astype(int)
    ok=(ix>=0)&(ix<W-1)&(iy>=0)&(iy<H-1); ix,iy,c,w=ix[ok],iy[ok],col[ok][:,::-1],tw[ok]
    cw=c*w[:,None]; pl=np.zeros((H*W,3),np.float32)
    for dx,dy in((0,0),(1,0),(0,1),(1,1)):
        idx=(iy+dy)*W+(ix+dx)
        for ch in range(3): pl[:,ch]+=np.bincount(idx,weights=cw[:,ch],minlength=H*W).astype(np.float32)
    pl=pl.reshape(H,W,3)
    gl=cv2.GaussianBlur(pl,(0,0),7)*1.6
    out=buf+pl+gl
    fade=min(1,t/.6)*min(1,(DUR-t)/.8)
    out=np.clip(out*fade,0,255).astype(np.uint8)
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait()
print('done')
