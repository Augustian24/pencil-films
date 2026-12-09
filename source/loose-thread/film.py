"""Loose Thread. Run score.py then film.py to render the 16:9 master."""
from pathlib import Path
import subprocess,sys,tempfile
from PIL import Image,ImageDraw,ImageFont
from art import *
from actor import face,crest
ROOT=Path(__file__).resolve().parent.parent
ACTION=248;END=139;FPS=24
def pt(f,keys):
 return np.array([flycurve(f,*[(k,v[j]) for k,v in keys]) for j in range(2)])
def tr(m,p):return (m@np.array([*p,1.]))[:2]
class Frame(Board):
 def __init__(self,w,h,f):
  self.w=w;self.h=h;self.f=f//3;self.n=0;self.im=np.full((h,w),251,np.uint8)
  if f<37:cx,cy,width=240,211,530
  elif f<116:cx,cy,width=306,230,557
  elif f<151:cx,cy,width=401,291,272
  elif f<213:cx,cy,width=374,235,624
  else:cx,cy,width=224,163,354
  self.r=w/width;self.cam=mx(w/2,h/2,0,self.r,self.r)@mx(-cx,-cy)
def button(b,p,r,angle=0,edge=1.0):
 m=mx(*p,angle,r/7,r/7*edge)
 ellipse(b,m,0,0,7.3,7.3,188,48,1.1);ellipse(b,m,0,0,5.5,5.5,220,123,.65)
 for x,y in [(-1.8,-1.8),(1.8,-1.8),(-1.8,1.8),(1.8,1.8)]:ellipse(b,m,x,y,1.02,1.02,62,55,.15)
def woolbody(b,m,r,earliness=0):
 # Three different winding directions and a broad overwrap give the ball depth.
 if r<=.4:return
 z=m@mx(0,0,0,r/32,r/32)
 aa=np.linspace(0,2*pi,72,endpoint=False);rr=32+(np.sin(aa*12+.4)*1.15+np.sin(aa*7)*.60)*earliness
 pp=np.c_[rr*np.cos(aa),rr*np.sin(aa)]
 shape(b,z,pp,211,1.65,53,False)
 for j in range(10):
  k=-.88+j*.117
  a=math.acos(max(-1,min(1,k)));a1=pi-a*.06
  # Each strand follows the curvature of the spool.
  ang=np.linspace(a+.19,a1+1.8,25)
  y=29*np.cos(ang);x=28*k*np.sin(ang)+3*np.cos(ang)
  angle=-.72;dx=x*C(angle)-y*S(angle);dy=x*S(angle)+y*C(angle)
  b.line(z,np.c_[dx,dy],.79,102+j%3*9,False)
 # A wide belt of wool winds around the middle of the sphere.
 band=[(-31,-5),(-29,-13),(-13,-6),(4,1),(23,5),(31,2),(29,12),(20,20),(0,16),(-20,7)]
 shape(b,z,band,223,.69,106)
 for k in range(5):
  h=k*2.15
  line(b,z,[(-28,-11+h),(-13,-4+h),(4,2+h),(21,6+h),(29-k*.9,4+h)],.8,94+6*(k%3))
 for k in range(4):
  line(b,z,[(-15+k*3,24+k*.7),(-4+k*3,28),(8+k*2,27-k*.3)],.58,132)
def ground(b):
 for x in range(30,720,69):
  line(b,I,[(x,349),(x+14,348.9),(x+31,349.4),(x+51,349)],.55,204)
def shadow(b,x,rad,level=1):
 for k in range(6):
  rr=rad*(.46+.53*S((k+1)*pi/7));line(b,I,[(x-rr,349+k*.34),(x,349.4+k*.33),(x+rr,349.1+k*.38)],.50,round(241-(50-k*3)*level))
def phys(f):
 unravel=K(f,(0,0),(29,0),(37,.14),(47,.13),(55,.18),(67,.36),(77,.62),(87,.84),(92,1),(248,1))
 strain=bump(f,24,36,47)+.55*bump(f,80,91,100)
 armbeat=sm((f-48)/6)*(1-sm((f-85)/9));spin=(f-47)*.54
 recoil=bump(f,90,97,112)
 lean=K(f,(0,0),(15,8),(28,3),(37,-7),(50,1),(62,-4),(87,-8),(95,-15),(112,8),(142,12),(162,4),(191,9),(205,20),(215,10),(230,1),(248,1))
 crouch=bump(f,191,204,222)
 hc=np.array([216.+lean,150+4*strain+4*armbeat*S(spin)+21*crouch-3*recoil])
 sh=np.array([215.+lean*.5,199+13*crouch+2*armbeat*S(spin)])
 hip=np.array([217.,267+6*crouch])
 tilt=K(f,(0,.04),(16,.24),(29,.16),(38,-.15),(65,.04),(91,-.17),(97,-.32),(113,.12),(151,.24),(166,.06),(208,.23),(222,-.11),(247,-.09))
 return unravel,armbeat,spin,hc,sh,hip,tilt
def wrapcenter(f):
 return pt(f,[(0,(268,254)),(24,(267,254)),(38,(305,237)),(46,(295,239)),(60,(301,225)),(79,(315,211)),(91,(331,204)),(94,(347,187)),(99,(366,173)),(103,(380,185)),(110,(403,315)),(115,(409,288)),(122,(413,315)),(126,(413,312)),(130,(414,315)),(248,(414,315))])
def sheepstate(f):
 spr=sm((f-125)/18);walk=sm((f-148)/7)*(1-sm((f-177)/6))
 x=K(f,(0,414),(146,414),(150,411),(160,439),(172,487),(183,510),(190,512),(248,512))
 y=315-16*spr-5.8*walk*abs(S((f-149)*.39))
 return x,y,spr,walk
def sheep(b,f):
 x,y,s,walk=sheepstate(f);u=(f-151)*.4
 m=mx(x,y,.026*walk*S(u),1+.11*s,1-.04*s)
 shadow(b,x,34+12*s,.75)
 for j,(px,sg) in enumerate([(-16,-1),(12,1),(-21,1),(17,-1)]):
  k=mx(px,17,0,1,max(.06,s))
  foot=(sg*C(u)*11*walk+(-1 if j<2 else 2),31-8*max(0,S(u)*sg)*walk-(4 if j<2 else 0))
  line(b,m@k,[(0,-1),(sg*3+4*walk*C(u),16),foot],3.6,64 if j<2 else 50);ellipse(b,m@k,foot[0]+2,foot[1],4.5,1.9,75,53,.7)
 if s>.02:
  tm=m@mx(-29,1,-.42-.37*S(f*.31)*s,s,s)
  shape(b,tm,[(0,1),(-5,-2),(-11,-7),(-16,-8),(-17,-3),(-12,3),(-6,5)],209,1.2,65)
 woolbody(b,m,32,s)
 if s<.02:return
 head=m@mx(23+s*7,-7-s*6,-.09+.10*walk*S(u),s,s)
 nib=K(f,(0,0),(178,0),(184,1),(191,0),(220,0),(228,.88),(236,0),(248,0))
 shape(b,head,[(-13,-6),(-7,-15),(2,-17),(11,-13),(14,-6),(17,0),(23,4),(22,11),(15,15+nib*3),(4,13),(-7,8)],167,1.4,55)
 for sg in [-1,1]:
  em=head@mx(-1+sg*8,-13,sg*(.2+.12*S(f*.37)))
  shape(b,em,[(0,2),(sg*5,-3),(sg*13,-5),(sg*17,-2),(sg*12,3),(sg*4,5)],182,1.15,59)
  dash(b,em,[(sg*2,2),(sg*11,-1)],.56,111)
 # White forelock and eye distinguish the sheep from the yarn after it sprouts feet.
 shape(b,head,[(-11,-11),(-10,-16),(-6,-18),(-2,-17),(2,-20),(7,-18),(9,-16),(7,-12),(3,-11),(-1,-12),(-5,-9)],225,1.0,71)
 blink=1-.92*bump(f,191,194,197)
 ellipse(b,head,8,-4,3.6,4.35*blink,247,53,1)
 ellipse(b,head,8.7-(2.0 if f>193 else 0),-3.7,1.45,max(.22,2.2*blink),51,51,.35)
 ellipse(b,head,19,3,2.9,2.05,57,52,.6,.2)
 if nib>.2:ellipse(b,head,18.7,9,2.65,1.5+nib*1.5,76,52,.8)
 else:line(b,head,[(10,8),(15,10),(19,8)],.85,71)
def fabric(b,f,sh,hip,q):
 # The bottom row rises as the thread comes away. The waistband and pattern go with it.
 x,y=sh;bottom=hip[1]+1;length=bottom-y;extent=(1-q)
 if extent<.016:return np.array([x+6,y+1])
 hh=max(1.4,length*extent)
 def half(fr):return 20.5-4.8*S(pi*clamp(fr)) + 1.7*clamp(fr)
 def cx(fr):return x+(hip[0]-x)*fr
 # The armholes and neckline collapse in the final three turns.
 def P(norm,fr):return [cx(fr*extent)+norm*half(fr*extent),y+hh*fr]
 p=[P(-1,0),P(-.50,-.035),P(.03,.17),P(.50,-.035),P(1,.02),P(.84,.22),P(.84,.48),P(1,.96),P(.89,1),P(-.89,1),P(-1,.97),P(-.80,.46),P(-.80,.22)]
 shape(b,I,p,205,1.55,54)
 if hh>11:
  line(b,I,[P(-.57,.02),P(.03,.22),P(.53,.02)],1.05,105)
  for n in range(8):
   fr=.27+n*.09
   for j in range(5):
    xx=-.66+j*.31;dy=.045
    b.line(I,[P(xx,fr),P(xx+.09,fr+dy),P(xx+.18,fr)],.6,125+(n%2)*16,False)
  line(b,I,[P(-.90,.91),P(-.2,.926),P(.86,.91)],1.05,92)
  if q<.82:button(b,P(.26,.46),3.6,.1)
 return np.array(P(.90,.98))
def thread(b,pts):
 line(b,I,pts,2.0,75);line(b,I,[(x,y-.44) for x,y in pts],.59,169)
def human(b,f):
 q,crank,phase,hc,sh,hip,tilt=phys(f)
 right=pt(f,[(0,(273,257)),(12,(276,250)),(21,(253,253)),(29,(254,253)),(38,(307,238)),(49,(291,239)),(62,(300,225)),(81,(315,209)),(94,(328,204)),(101,(338,192)),(108,(319,202)),(123,(296,219)),(145,(283,226)),(165,(265,246)),(187,(262,255)),(200,(270,296)),(206,(265,312)),(216,(245,275)),(224,(225,231)),(248,(226,235))])
 left=pt(f,[(0,(204,239)),(22,(202,235)),(38,(208,229)),(49,(242,231)),(63,(262,222)),(84,(284,216)),(93,(278,211)),(101,(194,182)),(115,(191,221)),(138,(200,240)),(166,(205,249)),(203,(198,276)),(224,(203,246)),(248,(204,247))])+crank*np.array([16*C(phase),17*S(phase)])
 for j in range(2):
  foot=np.array([(191,245)[j],346]);knee=np.array([(191,239)[j],304+3*bump(f,194,205,221)])
  limb(b,I,[hip+[(-3,3)[j],0],knee,foot],3.85,70 if j==0 else 52);boot(b,I,foot,-.10 if j==0 else .02,j==0)
 shadow(b,220,40)
 l_el=(sh+left)*.5+[-26,9+4*crank*C(phase)]
 limb(b,I,[sh+[-4,3],l_el,left],3.7,66);hand(b,I,*left,'open' if 93<f<118 else 'hip',-.25)
 limb(b,I,[hip,hip*.5+sh*.5+[-3,0],sh],3.8,63)
 limb(b,I,[sh,(hc+sh)*.5+[-2,0],hc],4.1)
 tip=fabric(b,f,sh,hip,q)
 hm=mx(*hc,tilt,1+.055*bump(f,91,97,107),1-.055*bump(f,91,97,107))
 face(b,hm,f,0,0,0);crest(b,hm@mx(-18,-36,-.035),-.08*crank*C(phase))
 center=wrapcenter(f)
 if f<=93:
  if f<25:
   slack=1-sm((f-20)/7);end=mix(tip+[21,3],right,sm((f-15)/10))
   pts=[tip,tip+[7,7],tip+[7+8*slack,14+4*slack],end+[-3,7],end]
  else:
   end=right if q<.15 else center+[-(4+q*27),5]
   mid=(tip+end)/2;pts=[tip,mid+[-2,8+(1-q)*9+crank*3*S(phase)],end]
  thread(b,pts)
 r_el=(sh+right)*.5+[7,22+5*bump(f,192,205,215)]
 limb(b,I,[sh+[4,2],r_el,right],4.05,53);hand(b,I,*right,'open' if 95<f<165 or 185<f<207 else 'hip',-.32)
 if 34<=f<124:
  r=K(f,(34,.7),(39,6),(50,6),(65,13),(78,23),(92,32),(124,32))
  trans=mx(*center,(.18+crank*phase*.55+.9*sm((f-92)/16))*(1-sm((f-111)/13)),1+.11*bump(f,108,110,115),1-.18*bump(f,108,110,115))
  woolbody(b,trans,r)
  if f>=96:shadow(b,center[0],r*.9,.32+.5*sm((f-102)/10))
 if f>=124:sheep(b,f)
 if f>=184:
  if f<207:
   # A single oversized button bounces from the fleece and rolls back into his hand.
   bt=pt(f,[(184,(494,309)),(188,(471,281)),(194,(390,329)),(197,(351,340)),(201,(300,317)),(207,tuple(right+[4,0]))]);ang=(f-184)*.58
  else:bt=right+[2,0];ang=.07
  button(b,bt,6.2,ang)
 if 53<=f<=90:
  for j in range(2):
   t=.7+phase+j*.17
   line(b,I,[(center[0]+(13+q*28)*C(t+u),center[1]+(12+q*27)*S(t+u)) for u in [0,.15,.31,.47]],.68,151+j*16)
 if 109<=f<118:
  u=(f-109)/9
  for j in [-1,1]:line(b,I,[(403+j*(27+9*u),345-6*S(pi*u)),(403+j*(34+12*u),342-8*S(pi*u))],.84,135+int(75*u))
def draw(f,w,h):
 d=f if 29<=f<=40 or 53<=f<=116 or 126<=f<=151 or 183<=f<=208 else f//2*2
 b=Frame(w,h,d);ground(b)
 if 116<=d<151:
  if d>=124:sheep(b,d)
  else:
   center=wrapcenter(d);angle=(.18+.9*sm((d-92)/16))*(1-sm((d-111)/13))
   shadow(b,center[0],31,.8);woolbody(b,mx(*center,angle),32)
 else:human(b,d)
 grain,tooth=paper(w,h)
 return cv2.subtract(cv2.add(b.im,cv2.multiply(255-b.im,tooth,scale=1/255)),grain)
@lru_cache(6)
def cardart(w,h):
 m=h;card=np.full((h,w),251,np.uint8);b=Frame(w,h,197);b.im=card
 # A little ball of wool walks into the role of the end-title illustration.
 xx,yy,_,_=sheepstate(197);sc=h/477
 b.cam=mx(w*.5-12*sc,h*.376,0,sc,sc)@mx(-xx,-yy);sheep(b,197)
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf',round(.14*h))
 bb=font.getbbox('Loose Thread');mask=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(mask).text((4-bb[0],4-bb[1]),'Loose Thread',font=font,fill=255)
 grain,_=paper(w,h)
 blank=cv2.subtract(np.full((h,w),251,np.uint8),grain)
 return cv2.subtract(card,grain),blank,np.asarray(mask),w*.5+30*sc,h*.376-16*sc
def closing(f,last):
 h,w=last.shape;art,blank,mask,ix,iy=cardart(w,h)
 if f<23:return cv2.addWeighted(last,1-sm((f-17)/6),blank,sm((f-17)/6),0)
 if f>=130:return np.zeros_like(last)
 mixart=sm((f-31)/9)
 out=cv2.addWeighted(blank,1-mixart,art,mixart,0)
 z=.89+.142*sm((f-23)/8)-.032*sm((f-31)/7)
 a=cv2.resize(mask,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC) if f<38 else mask
 hh,ww=a.shape;xx=(w-ww)//2;yy=round(h*.574-hh/2+(1-sm((f-23)/8))*h*.011)
 alpha=a.astype(np.float32)*(sm((f-22)/6)/255)
 roi=out[yy:yy+hh,xx:xx+ww];roi[:]=roi*(1-alpha)+46*alpha
 if f>=97:
  big=math.hypot(max(ix,w-ix),max(iy,h-iy))+3
  r=big+(h*.043-big)*sm((f-97)/26) if f<123 else h*.043*(1-sm((f-126)/4))
  d=radial(w,h,ix,iy)
  out=np.uint8(out*np.clip((r-d)/max(1,h*.0007)+.5,0,1))
 return out
@lru_cache(3)
def radial(w,h,x,y):
 return np.sqrt((np.arange(w,dtype='float32')-x)[None,:]**2+(np.arange(h,dtype='float32')-y)[:,None]**2)
def encode():
 w,h=3840,2160;dest=ROOT/'Loose-Thread-4K.mp4';wav=Path(__file__).with_name('score.wav')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','3840x2160','-r','24','-i','-','-i',str(wav),'-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=limited,format=yuv420p,setsar=1','-c:v','libx264','-preset','veryfast','-threads','6','-crf','17','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','volume=1.18,alimiter=limit=0.85:level=false:latency=true,asetpts=N/SR/TB','-c:a','aac','-b:a','224k','-t','16.125','-movflags','+faststart','-metadata','title=Loose Thread',str(dest)],stdin=subprocess.PIPE)
 for i in range(ACTION):
  a=draw(i,w,h);p.stdin.write(memoryview(a))
 last=a;cache={}
 for f in range(END):
  j=0 if f<=17 else 59 if 42<=f<97 else 130 if f>=130 else f
  if j in [0,59,130]:
   if j not in cache:cache[j]=closing(j,last)
   a=cache[j]
  else:a=closing(f,last)
  p.stdin.write(memoryview(a))
 p.stdin.close()
 if p.wait():raise RuntimeError('FFmpeg export failed')
def board(path):
 frames=[0,19,38,72,92,101,118,142,154,184,201,225,290,367,376]
 sheet=Image.new('L',(5*320,3*192),255)
 for j,f in enumerate(frames):
  im=draw(f,640,360) if f<ACTION else closing(f-ACTION,draw(ACTION-1,640,360))
  x=j%5*320;y=j//5*192;sheet.paste(Image.fromarray(im).resize((320,180),Image.Resampling.LANCZOS),(x,y));ImageDraw.Draw(sheet).text((x+4,y+179),str(f),fill=65)
 sheet.save(path)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='board':board(sys.argv[2])
 else:encode()
