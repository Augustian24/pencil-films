"""Add a six-and-a-quarter-second illustrated end title and circular iris to a pencil short.
Usage: python3 endings.py /absolute/path/to/original.mp4
Requires FFmpeg, ffprobe, NumPy, OpenCV, SciPy, Pillow and the standard macOS supplemental fonts.
"""
import json,math,subprocess,sys,tempfile,wave
from functools import lru_cache
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
cv2.setNumThreads(1)
FPS=24; FRAMES=150; SR=48000
MOVIES={'Make-A-Wish':('Make a Wish','candle',62),'One-Feather-Over':('One Feather Over','feather',65),'Take-A-Seat':('Take a Seat','stool',62),'The-Strange-Little-Sketch':('The Strange Little Sketch','gem',62)}
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def run(cmd):subprocess.run(cmd,check=True)
def params(path):
 p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,avg_frame_rate','-of','json',str(path)]))['streams'][0]
 assert p['avg_frame_rate']=='24/1'
 return p['width'],p['height'],int(p['nb_frames'])
def endframe(path,w,h,n):
 # Seek to the final second and decode the last presented frame.
 buf=subprocess.check_output(['ffmpeg','-v','error','-ss',str(max(0,(n-12)/24)),'-i',str(path),'-an','-pix_fmt','yuv420p','-f','rawvideo','-'])
 framebytes=w*h*3//2
 assert len(buf)>=framebytes
 luma=np.frombuffer(buf[-framebytes:],np.uint8,count=w*h).reshape(h,w)
 return np.uint8(np.clip(np.rint((luma.astype(np.float32)-16)*(255/219)),0,255))

def spline(p,closed=False):
 p=np.asarray(p,float);N=len(p);idx=np.arange(N if closed else N-1);t=np.arange(8)[None,:,None]/8
 inds=idx[:,None]+np.arange(-1,3);inds=inds%N if closed else inds.clip(0,N-1);a,b,c,d=p[inds].transpose(1,0,2)
 q=b[:,None]+.5*t*((c-a)[:,None]+t*((2*a-5*b+4*c-d)[:,None]+t*(-a+3*b-3*c+d)[:,None]))
 return np.vstack((q.reshape(-1,2),p[0] if closed else p[-1]))
def motif(kind,size,beat):
 # Local coordinates fill a 150 x 120 pencil drawing; paper is the transparent colour.
 sc=size/150;img=np.full((round(120*sc),size),255,np.uint8);off=np.array((75.,60.));clock=beat
 def path(ps,w=1.4,ink=57,fill=None,smooth=True,closed=False):
  q=spline(ps,closed) if smooth else np.array(ps,float)
  l=np.cumsum(np.hypot(*np.diff(q,axis=0,prepend=q[:1]).T))
  q=q+np.c_[.14*np.sin(l*.43+q[0,0]*.3),.14*np.sin(l*.37+q[0,1]*.2)]
  pp=np.int32(np.rint((q+off)*sc*16))
  if fill is not None:cv2.fillPoly(img,[pp],int(fill),cv2.LINE_AA,4)
  if w:cv2.polylines(img,[pp],closed,int(ink),max(1,round(w*sc)),cv2.LINE_AA,4)
 def oval(x,y,rx,ry,fill=245,ink=53,w=1.2):
  a=np.linspace(0,2*math.pi,49);q=np.c_[x+rx*np.cos(a),y+ry*np.sin(a)];path(q,w,ink,fill,False,True)
 def body(p,tone=239):path(p,1.58,53,tone,True,True)
 def line(p,w=.85,tone=106):path(p,w,tone)
 def stroke(p,w=.69,tone=127):path(p,w,tone,None,False)
 def hatch(p,angle,gap,w,colour):
  p=np.asarray(p);u=np.array([math.cos(angle),math.sin(angle)]);v=np.array([-u[1],u[0]])
  n=p@v;t=p@u;nn=np.roll(n,-1);tt=np.roll(t,-1)
  for j,k in enumerate(np.arange(n.min()+gap*.45,n.max(),gap)):
   ii=np.flatnonzero((n>k)!=(nn>k));z=np.sort(t[ii]+(k-n[ii])*(tt[ii]-t[ii])/(nn[ii]-n[ii]))
   for l,h in zip(z[::2],z[1::2]):stroke([u*l+v*k,u*h+v*(k+.21*math.sin(j*2.3))],w,colour)
 wink=1-.93*max(0,1-abs(clock-89)/4)
 if kind=='candle':
  body([(-16,31),(-16,-15),(-12,-20),(-6,-17),(0,-20),(8,-18),(14,-20),(17,-16),(17,31),(8,34),(-8,34)])
  for y in [18,29]:
   p=[(-15,y+3),(15,y-9),(15,y-4),(-14,y+8)];path(p,.65,132,184,False,True)
  for j,x in enumerate([-6,5.5]):
   ht=3.9*(wink if j==0 else 1);oval(x,-6,2.85,ht);oval(x-.5,-6,1.23,max(.5,ht*.59),50,50,.35)
  line([(-7,2),(-3,5),(2,5),(7,1)],1.25,60)
  crest=[(-18,-18),(-24,-18),(-31,-28),(-31,-34),(-27,-34),(-18,-26),(-21,-37),(-19,-41),(-15,-40),(-6,-27),(-8,-40),(-5,-44),(-1,-44),(6,-33),(9,-26),(18,-22),(18,-17),(6,-16)]
  body(crest,194)
  hatch([(-21,-24),(-13,-25),(12,-21),(16,-18),(-17,-18)],-.99,2.8,.62,108)
  for l in [[(-27,-31),(-22,-26),(-17,-23)],[(-17,-37),(-14,-33),(-10,-28)],[(-4,-40),(0,-31),(4,-26)]]:line(l,.7,119)
  # Just a scallop of icing anchors the comic portrait.
  line([(-44,38),(-36,33),(-28,34),(-22,32),(-16,31)],1,112);line([(17,31),(24,31),(29,35),(34,34),(42,39)],1,112)
 elif kind=='feather':
  p=[(-36,34),(-33,19),(-30,8),(-24,8),(-25,1),(-16,-11),(-12,-10),(-12,-17),(0,-27),(10,-30),(13,-33),(29,-37),(39,-39),(36,-26),(32,-18),(23,-12),(20,-12),(21,-8),(8,3),(0,7),(-9,16),(-15,18),(-23,25)]
  body(p,235);hatch([(-34,31),(-13,10),(15,-12),(38,-37),(34,-24),(17,-6),(-9,14),(-22,24)],.68,3.0,.67,135)
  line([(-45,45),(-33,32),(-17,14),(1,-3),(21,-23),(38,-38)],1.45,61)
  for j in range(9):
   u=(j+1)/11;x=-33+66*u;y=31-64*u
   line([(x,y),(x+1.5,y-4),(x+2+.23*j,y-10)],.69,124)
 elif kind=='stool':
  rock=math.sin(clock*.14)*2
  for j,(x,side) in enumerate([(-18,-1),(12,1),(-26,-1),(24,1)]):
   p=[(x,-10),(x+side*5,9),(x+side*8+rock*(j%2),28+(j%2)*5)]
   line(p,4.5,61);line(p,2,167);oval(p[-1][0],p[-1][1],4.1,1.7,155,69,.8)
  body([(-39,-19),(-28,-23),(0,-25),(29,-23),(39,-19),(37,-12),(14,-8),(-16,-8),(-36,-12)],189)
  hatch([(-37,-17),(0,-14),(38,-19),(35,-12),(0,-9),(-33,-12)],-.99,2.7,.7,123)
  oval(0,-19,39,6,236,53,1.3)
  for k in range(4):line([(-27+k*12,-20),(-22+k*12,-21),(-14+k*12,-20)],.59,139)
  for j,x in enumerate([8,20]):
   h=2.5*(wink if j else 1);oval(x,-11.9,1.9,h,243,59,.7);oval(x+.35,-11.9,.73,max(.35,h*.64),53,53,.4)
 elif kind=='gem':
  p=[(-35,4),(-2,-35),(36,-20),(20,23),(-10,35)]
  path(p,1.8,48,244,False,True)
  for pp,shade,angle in [([p[0],(-1,-4),p[1]],205,-.97),([p[0],p[4],p[3],(-1,-4)],227,.87)]:
   path(pp,.94,75,shade,False,True);hatch(pp,angle,3.3,.64,121)
  stroke([(-1,-4),p[2]],1.14,80);stroke([(3,-12),(20,-21),(9,-22)],.74,126)
  line([(-43,6),(-51,10),(-57,11)],.88,136);line([(-39,14),(-46,18),(-50,19)],.65,154)
 return img
fonts='/System/Library/Fonts/Supplemental/'
def textmask(s,px,face):
 f=ImageFont.truetype(fonts+face,max(8,round(px)));l,t,r,b=f.getbbox(s)
 im=Image.new('L',(r-l+6,b-t+6));ImageDraw.Draw(im).text((3-l,3-t),s,font=f,fill=255)
 return np.asarray(im)
def maketitle(title,w,h):
 m=min(w,h);vertical=h>w
 lines=([ 'The Strange','Little Sketch'] if title=='The Strange Little Sketch' else ['One Feather','Over'] if title=='One Feather Over' else [title]) if vertical else [title]
 px=.14*m if vertical else .124*m; widthcap=w*(.86 if vertical else .78)
 def masks():return [textmask(s,px,'Georgia Bold Italic.ttf') for s in lines]
 ms=masks();ratio=widthcap/max(a.shape[1] for a in ms)
 if ratio<1:px*=ratio;ms=masks()
 # Set lines separately with optical centring, followed by the smaller roman credit.
 ms_h=sum(a.shape[0] for a in ms);gap=round(px*.17)
 th=ms_h+gap*(len(ms)-1);tw=max(a.shape[1] for a in ms)
 mask=np.zeros((th,tw),np.uint8);yy=0
 for a in ms:
  x=(tw-a.shape[1])//2;mask[yy:yy+a.shape[0],x:x+a.shape[1]]=a;yy+=a.shape[0]+gap
 creditmask=textmask('A short film by Augustbuilds',m*(.044 if vertical else .036),'Georgia.ttf')
 return mask,creditmask
class End:
 def __init__(self,last,title,kind):
  self.last=last;self.h,self.w=last.shape;self.m=min(last.shape);self.kind=kind;self.v=self.h>self.w
  h,w=self.h,self.w;m=self.m
  self.title,self.credit=maketitle(title,w,h)
  rng=np.random.default_rng(22015);tex=rng.normal(0,.90,(384,384))+cv2.resize(rng.normal(0,.53,(24,24)),(384,384),interpolation=cv2.INTER_CUBIC)
  tile=np.uint8(np.clip(249+tex,243,253))
  self.paper=np.tile(tile,(math.ceil(h/384),math.ceil(w/384)))[:h,:w].copy()
  self.ty=round(h*(.505 if self.v else .535));self.ix=w//2
  self.isize=round(m*(.29 if self.v else .254))
  self.iy=round(self.ty-self.title.shape[0]*.5-self.isize*.4-m*.037)
  self.cy=round(self.ty+self.title.shape[0]*.5+m*(.082 if self.v else .071))
  self.artcache={}
  self.distance=np.sqrt((np.arange(w,dtype='float32')-self.ix)[None,:]**2+(np.arange(h,dtype='float32')-self.iy)[:,None]**2)
  self.maxr=float(self.distance.max())+5
 def blend(self,out,a,x,y,ink,opacity):
  if opacity<=0:return
  h,w=a.shape;xx=round(x-w/2);yy=round(y-h/2)
  x0=max(0,xx);y0=max(0,yy);x1=min(self.w,xx+w);y1=min(self.h,yy+h)
  roi=out[y0:y1,x0:x1];ma=a[y0-yy:y1-yy,x0-xx:x1-xx].astype('float32')*(opacity/255)
  roi[:]=np.rint((1-ma)*roi+ma*ink).astype('uint8')
 def card(self,f):
  out=self.paper.copy();m=self.m
  if f<23:
   return cv2.addWeighted(self.last,1-sm((f-17)/6),out,sm((f-17)/6),0)
  # The letters arrive together with a small overshoot, then settle on the baseline.
  scale=.865+.165*sm((f-23)/7)-.030*sm((f-30)/7)
  a=self.title if f>=37 else cv2.resize(self.title,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
  alpha=sm((f-22)/5);y=self.ty+(1-sm((f-23)/8))*m*.016
  self.blend(out,a,self.ix+m*.002,y+m*.0035,166,alpha*.69)
  self.blend(out,a,self.ix,y,46,alpha)
  self.blend(out,self.credit,self.ix,self.cy+(1-sm((f-39)/7))*m*.007,92,sm((f-39)/8))
  if f>32:
   key=f if ((self.kind=='candle' and 85<=f<=93) or self.kind=='stool') else 72
   if key not in self.artcache:self.artcache[key]=255-motif(self.kind,self.isize,key)
   self.blend(out,self.artcache[key],self.ix,self.iy,0,sm((f-32)/8))
  if f>=104:
   if f>=137:return np.zeros_like(out)
   if f<130:r=self.maxr+(.047*m-self.maxr)*sm((f-104)/26)
   elif f<133:r=.047*m
   else:r=.047*m*(1-sm((f-133)/4))
   # Euclidean distance in native pixels gives a circular aperture in both formats.
   alpha=np.clip((r-self.distance)/max(1.,m*.00085)+.5,0,1)
   out=np.uint8(np.rint(out*alpha))
  return out
def music(path,n,root):
 # A short resolved plucked phrase under the lettering and a soft final note at iris closure.
 dur=FRAMES/FPS;tlen=round(dur*SR);out=np.zeros((tlen,2));rng=np.random.default_rng(356)
 def key(fr,note,amp,kind='felt',pan=0,d=.83):
  t=np.arange(round(d*SR))/SR;a=2*np.pi*440*2**((note-69)/12)*t
  if kind=='wood':s=(np.sin(a)*np.exp(-9*t)+.46*np.sin(a*2.73)*np.exp(-23*t))*(1-np.exp(-420*t))
  elif kind=='bass':s=(np.sin(a+.36*np.sin(2*a)*np.exp(-11*t))+.23*np.sin(2*a))*np.exp(-5.2*t)*(1-np.exp(-125*t))
  else:s=(np.sin(a)*np.exp(-3.75*t)+.34*np.sin(2.004*a)*np.exp(-7*t)+.11*np.sin(3.01*a)*np.exp(-11*t))*(1-np.exp(-158*t))
  s*=np.clip((d-t)*26,0,1)
  for delay,g,p in [(0,1,pan),(.047,.09,-pan),(.11,.038,.32)]:
   i=round((fr/FPS+delay)*SR);k=min(len(s),tlen-i)
   if k<=0:continue
   ang=(p+1)*np.pi*.25;out[i:i+k]+=s[:k,None]*amp*g*np.array([np.cos(ang),np.sin(ang)])
 for f,iv,amp,voice,p in [(5,-12,.145,'bass',-.18),(12,0,.12,'felt',-.07),(18,4,.109,'felt',.09),(24,7,.161,'wood',.25),(26,-5,.116,'bass',-.12),(34,12,.112,'felt',.21),(41,7,.13,'felt',-.16),(48,4,.085,'felt',.23),(65,-12,.118,'bass',-.17),(72,0,.087,'felt',.03),(90,7,.063,'wood',.23),(105,9,.076,'felt',.13),(113,7,.086,'felt',.08),(121,4,.10,'wood',-.08),(134,0,.141,'felt',.02),(134,-12,.101,'bass',-.19)]:key(f,root+iv,amp,voice,p)
 out=np.tanh(out*1.59);out*=np.clip(np.arange(tlen)[::-1,None]/(SR*.105),0,1)
 # Decode the original audio precisely to the original last frame; preserve its mix.
 source=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-f','s16le','-ar',str(SR),'-ac','2','-'])
 src=np.frombuffer(source,'<i2').reshape(-1,2);target=n*SR//FPS
 if len(src)<target:src=np.pad(src,((0,target-len(src)),(0,0)))
 return src[:target],np.int16(np.rint(out*32767))
def build(src,preview=False):
 key=next(k for k in MOVIES if src.stem.startswith(k));title,kind,root=MOVIES[key]
 w,h,n=params(src);last=endframe(src,w,h,n);out=src.with_name(src.stem+'-Iris.mp4')
 if preview:
  scale=min(1.,840/max(w,h));eng=End(cv2.resize(last,None,fx=scale,fy=scale),title,kind)
  ims=[eng.card(f) for f in [12,32,72,119,131]];cv2.imwrite(str(Path(tempfile.gettempdir())/(src.stem+'-iris-preview.jpg')),np.hstack(ims));return
 with tempfile.TemporaryDirectory(prefix='end-title-') as td:
  t=Path(td);tail=t/'tail.mp4';old=t/'base.mp4';audio=t/'sound.wav';ls=t/'join.txt'
  eng=End(last,title,kind)
  proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=in_range=full:out_range=limited,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','4','-crf','17','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-an',str(tail)],stdin=subprocess.PIPE)
  # Cache the fully settled title, as most of these drawings intentionally hold.
  still={}
  for f in range(FRAMES):
   idx=0 if f<=17 else 137 if f>=137 else 59 if (49<=f<104 and kind in ['feather','gem']) else f
   if idx in [0,59,137]:
    if idx not in still:still[idx]=eng.card(idx)
    a=still[idx]
   else:a=eng.card(f)
   proc.stdin.write(memoryview(a))
  proc.stdin.close()
  if proc.wait():raise RuntimeError('end-title render failed')
  orig,score=music(src,n,root)
  with wave.open(str(audio),'wb') as wav:
   wav.setparams((2,2,SR,0,'NONE',''));wav.writeframes(orig.tobytes());wav.writeframes(score.tobytes())
  run(['ffmpeg','-v','error','-y','-i',str(src),'-map','0:v:0','-c:v','copy','-an',str(old)])
  ls.write_text("file 'base.mp4'\nfile 'tail.mp4'\n")
  run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',str(ls),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title='+title,'-metadata','artist=Augustbuilds',str(out)])
  assert params(out)==(w,h,n+FRAMES)
if __name__=='__main__':build(Path(sys.argv[1]).resolve(),len(sys.argv)>2 and sys.argv[2]=='preview')
