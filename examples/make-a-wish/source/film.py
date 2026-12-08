"""Make a Wish. Run python3 film.py phone or python3 film.py wide after score.py."""
from pathlib import Path
import tempfile,subprocess,sys
from art import *
ROOT=Path(__file__).resolve().parent.parent
SOUND=Path(__file__).with_name('score.wav')
LEN=252
def timed(f,pts):return K(f,*pts)
def pos(f,pts):
 return np.array([K(f,*[(k,v[i]) for k,v in pts]) for i in (0,1)])
def smoothpos(f,pts):
 return np.array([flycurve(f,*[(k,v[i]) for k,v in pts]) for i in (0,1)])
def blink(f,events):
 return min([1.]+[1-.975*max(0,1-abs(f-k)/span) for k,span in events])
class Frame(Board):
 def __init__(self,w,h,f,mode):
  self.w=w;self.h=h;self.n=0;self.f=f//4
  # The first breath reads in a two-shot. The candle gets its own reaction close-up.
  if mode=='phone':
   mid=(261,302);z=w/405;vertical=.526
   if 68<=f<104:mid=(351,272);z=w/198;vertical=.502
   if 162<=f<194:mid=(168,248);z=w/210;vertical=.509
   if f>=194:mid=(263,285);z=w/370;vertical=.513
  else:
   mid=(255,315);z=h/352;vertical=.49
   if 104<=f<162:mid=(251,276);z=h/418;vertical=.50
   if 68<=f<104:mid=(342,264);z=h/186;vertical=.49
   if 162<=f<194:mid=(148,250);z=h/149;vertical=.53
   if f>=194:mid=(260,275);z=h/250;vertical=.52
  self.r=z;self.cam=mx(w*.5,h*vertical,0,z,z)@mx(-mid[0],-mid[1]);self.im=np.full((h,w),251,np.uint8)
def ground(b,f):
 for a,z in [(19,106),(113,205),(211,279),(288,400),(408,482)]:
  line(b,I,[(a,466),(a+(z-a)*.55,466.4),(z,465.8)],.56,199)
 for x,rad in [(173,46),(350,44)]:
  for k in range(7):
   r=rad*(.54+.46*S((k+1)*pi/8))
   line(b,I,[(x-r,466.6+.43*k),(x,467+.39*k),(x+r,466.4+.45*k)],.56,193+4*k)
def stand(b):
 m=mx(348,0)
 # Porcelain cake stand, including its oval foot and cast rim.
 shape(b,m,[(-6,373),(-7,437),(-12,448),(-34,455),(-37,459),(-29,462),(1,464),(31,462),(36,458),(31,454),(12,447),(7,438),(6,373)],233,1.5,62)
 rub(b,m,[(-6,379),(-2,379),(-1,442),(-11,450),(-27,455),(-12,447),(-7,439)],-1.0,2,.57,146)
 line(b,m,[(-32,458),(-15,460),(9,461),(31,458)],.86,137)
 shape(b,m,[(-61,356),(-49,350),(0,348),(51,351),(62,356),(57,362),(35,367),(14,369),(8,374),(-7,374),(-15,369),(-42,365),(-58,361)],219,1.45,60)
 ellipse(b,m,0,356,61,6.5,247,72,.95)
 line(b,m,[(-47,360),(-15,364),(17,364),(44,361)],.80,131)
def cupcake(b,f):
 jig=bump(f,46,50,56)*.025+.057*bump(f,111,119,129)-.027*bump(f,122,128,135)+.025*bump(f,151,155,162)
 m=mx(348,355,jig)
 casing=[(-45,-39),(-38,-8),(-33,-2),(-10,1),(16,1),(34,-2),(39,-8),(46,-40)]
 shape(b,m,casing,197,1.7,46)
 for j in range(12):
  x=-41+j*7.26;y=-37+(j%3)*.5
  b.line(m,[(x,y),(x*.9,-20),(x*.77,-4)],1.07,103,False)
  b.line(m,[(x+1.7,y),(x*.9+1.4,-21),(x*.77+1.5,-5)],.65,224,False)
 line(b,m,[(-34,-4),(-22,-2),(2,-1),(29,-4)],.76,113)
 frost=[(-47,-40),(-48,-47),(-42,-54),(-34,-57),(-31,-65),(-20,-69),(-9,-70),(-6,-78),(4,-81),(6,-74),(18,-73),(25,-67),(35,-65),(40,-58),(46,-54),(49,-46),(46,-42),(39,-41),(36,-33),(30,-31),(26,-38),(20,-38),(15,-34),(9,-37),(2,-35),(-5,-31),(-14,-35),(-20,-37),(-28,-33),(-36,-38)]
 shape(b,m,frost,242,1.65,51)
 line(b,m,[(-38,-54),(-25,-54),(-13,-58),(-7,-62)],.91,120)
 line(b,m,[(-24,-66),(-14,-65),(-1,-68),(6,-72)],.78,133)
 line(b,m,[(5,-58),(18,-55),(30,-56),(37,-57)],.82,133)
 for j,(x,y) in enumerate([(-33,-46),(-19,-50),(-3,-44),(11,-49),(24,-45),(33,-49),(-21,-62),(15,-63)]):
  dash(b,m,[(x,y),(x+2.4,y+(-1)**j*2)],1.12,89+j%3*11)
 return m
def candle_state(f):
 bend=K(f,(0,0),(29,0),(38,.15),(45,.24),(52,-.06),(59,0),(77,0),(87,-.04),(99,.12),(105,.18),(111,-.26),(117,-.49),(124,-.38),(131,.07),(141,0),(154,.06),(162,-.04),(190,0),(211,-.07),(220,.06),(230,-.05),(247,-.10))
 # Positive sine in the first gust points to the right.
 return mx(348,288,bend)@mx(0,-47)
def flame(b,m,f):
 lit=K(f,(0,1),(32,1),(39,.91),(44,.3),(47,0),(76,0),(78,.26),(80,1.22),(84,.88),(89,1),(106,1),(115,.83),(121,.26),(124,0),(251,0))
 if lit<.02:return
 wind=K(f,(0,-1),(29,0),(36,13),(42,28),(47,37),(55,0),(89,0),(111,-2),(119,-15),(124,-23))
 sx=(.95+.05*S(f*.48))*lit
 fm=m@mx(0,-14,0,sx,lit)
 tip=(1+wind+1.9*S(f*.42),-27-1.6*C(f*.36))
 shape(b,fm,[(0,0),(-5,-2),(-7,-9),(-5+wind*.18,-15),tip,(6+wind*.4,-16),(9+wind*.22,-8),(6,-2)],231,1.38,52)
 shape(b,fm,[(0,-1),(-2,-4),(-1,-8),(2+wind*.18,-14),(4,-7),(3,-3)],182,.62,133)
def candle(b,f):
 m=candle_state(f)
 cheek=5.6*bump(f,94,106,113)
 body=[(-13,45),(-13,23),(-14-cheek,11),(-14,-4),(-12,-9),(-8,-10),(-4,-7),(0,-10),(3,-9),(7,-11),(13,-8),(14,-4),(13,44),(5,46),(-8,46)]
 shape(b,m,body,238,1.5,50)
 for y in [25,38]:
  stripe=[(-12,y+3),(-12,y-1),(12,y-10),(12,y-6)]
  shape(b,m,stripe,169,.58,130,False)
 line(b,m,[(-11,9),(-11,21),(-10,34)],.66,159)
 line(b,m,[(0,-8),(1,-12),(0,-16)],1.6,47)
 litface=sm((f-66)/10)
 if litface>0:
  bl=blink(f,[(85,2),(151,3),(226,2)])
  for xx in [-7.7,2.8]:
   op=bl*(1-.98*bump(f,237,241,247)) if xx<0 else bl
   ellipse(b,m,xx,.6,2.35,max(.3,3.3*op),250,64,.82)
   if op>.22:ellipse(b,m,xx-.8,.65,1.1,2.0*op,51,51,.48)
  if 108<f<132:ellipse(b,m,-10.8,9.2,3.1,2.9,72,46,.8)
  else:line(b,m,[(-7,10),(-4.6,11.7),(-1,11),(1,9.3)],.97,64)
  if f>88:
   line(b,m,[(-10,-4),(-7,-3.5),(-5,-2.5)],.83,65)
 if 47<=f<=75 or 124<=f<=150:
  a=47 if f<=75 else 124;u=(f-a)/29
  for j in range(2):
   sc=.6+u*.45
   pts=[(j*2+1+6*S(u*4+j+k*.73)*sc,-16-24*u-k*3.1) for k in range(6)]
   line(b,m,pts,.68,round(137+89*u+j*9))
 flame(b,m,f)
 return m
def crest(b,m,wind=0):
 # A single recognisable swirl of three graphite locks. Its lower edge fits the scalp and wick.
 h=m@mx(0,0,wind)
 p=[(-20,0),(-22,-4),(-28,-12),(-29,-19),(-25,-21),(-18,-15),(-14,-10),(-20,-22),(-19,-28),(-15,-29),(-10,-25),(-4,-15),(-7,-27),(-5,-33),(-1,-33),(5,-25),(10,-12),(17,-7),(19,-3),(12,0),(1,1)]
 shape(b,h,p,193,1.46,47)
 for j in range(8):
  x=-17+j*3.65;line(b,h,[(x,-2),(x-2,-5.4),(x-4,-8-j%3*1.7)],.69,106)
 for pts in [[(-25,-18),(-19,-11),(-15,-7)],[(-17,-26),(-13,-20),(-8,-12)],[(-3,-29),(1,-18),(5,-12)]]:
  line(b,h,pts,.71,93)
def comb(b,x,y,a):
 m=mx(x,y,a)
 shape(b,m,[(-17,-4),(13,-4),(16,-3),(16,0),(-17,0),(-19,-1.5)],163,1.1,59)
 for j in range(9):
  xx=-15+j*3.5
  dash(b,m,[(xx,-.2),(xx+.4,6-j%2*.6)],1.35,66)
def bodypose(f):
 puffs=bump(f,17,28,40);blow=bump(f,28,38,50);pride=bump(f,51,62,78)
 recoil=K(f,(0,0),(110,0),(114,.48),(118,1),(122,1.02),(128,.68),(134,.18),(140,0),(251,0))
 reach=sm((f-185)/18)
 hc=np.array([177-11*puffs+23*blow-6*pride-32*recoil+31*reach,239+4*puffs-6*blow-3*pride-9*recoil+3*reach])
 sh=np.array([171-5*puffs+11*blow-19*recoil+15*reach,302+3*puffs-6*recoil])
 hip=np.array([168+4*blow-6*recoil+3*reach,387+4*puffs-4*recoil])
 tilt=K(f,(0,-.06),(16,-.14),(27,-.22),(37,.06),(54,-.12),(66,-.16),(104,-.07),(118,-.45),(129,-.22),(143,-.10),(152,.01),(163,-.1),(176,-.19),(188,.0),(207,-.13),(234,-.12),(246,-.035))
 return hc,sh,hip,tilt,puffs,blow,recoil,reach
def arm(b,sh,el,wr,gesture,angle,back=False):
 limb(b,I,[sh,el,wr],4.05,69 if back else 48)
 hand(b,I,*wr,gesture,angle)
def face(b,h,f,puff,blow,recoil):
 pp=[(-51,-5),(-47,-22),(-36,-34),(-15,-41),(4,-42),(26,-37),(43,-27),(51,-13),(53+8*puff,0),(48+9*puff,13),(33,25),(11,31),(-12,32),(-33,25),(-47,14)]
 shape(b,h,pp,247,1.89,45)
 sh=[(-49,-9),(-44,5),(-34,16),(-16,24),(3,27),(24,25),(34,23),(22,29),(6,31),(-13,31),(-34,24),(-46,14)]
 rub(b,h,curve(sh,True),-1.0,1.95,.68,131)
 rub(b,h,[(-43,11),(-28,21),(-8,28),(4,30),(-17,28),(-34,22)],.58,3.0,.5,151)
 line(b,h,[(-49,-14),(-41,-28),(-30,-36),(-17,-41)],.61,131)
 line(b,h,[(38,20),(25,29),(7,33),(-8,32.7)],.59,134)
 bl=blink(f,[(10,5),(29,2),(54,2.2),(64,3),(117,4),(125,2),(163,2.7),(179,2.5),(199,2),(235,2)])
 gx=K(f,(0,.84),(54,1),(61,.04),(69,.05),(79,1),(110,1),(116,.3),(124,-.92),(133,.3),(143,.9),(153,1),(164,-.19),(176,-.65),(187,.8),(230,1),(239,.03),(251,.03))
 gy=K(f,(0,.2),(29,.19),(41,.38),(62,.1),(79,.5),(108,.3),(119,-.9),(128,-1),(142,-1),(152,-.24),(164,-.82),(184,-.95),(190,.7),(202,-.3),(229,-.25),(240,.03))
 wide=bump(f,106,115,137)+.35*bump(f,144,151,161)
 for x,y,rx,ry,ang in [(-3,-8,13.0,15.4,-.11),(26,-11,8.6,11.0,.13)]:
  em=h@mx(x,y,ang);rh=max(.65,(ry+wide*2)*bl)
  ellipse(b,em,0,0,rx,rh,252,47,1.5)
  if rh>2:
   px=rx*.41*gx;py=rh*.35*gy
   ellipse(b,em,px,py,rx*.34,rh*.52,51,44,.7)
   ellipse(b,em,px-1,py-rh*.18,1,.9,251,251,0)
 for pts in [[(-17,-26-3*wide),(-10,-29-4*wide),(-3,-28-wide)],[(20,-26-2*wide),(27,-28-3*wide),(32,-26-3*wide)]]:line(b,h,pts,1.74,49)
 line(b,h,[(10,1),(14,3),(11,5)],1.0,66)
 if blow>.14:ellipse(b,h,44,10,3+blow*1.9,3.4,72,49,1.1)
 elif wide>.35:ellipse(b,h,24,13,3.9,5.3,77,49,1.1)
 elif 149<f<198:line(b,h,[(11,14),(18,13),(25,14)],1.38,54)
 else:line(b,h,[(10,12),(17,15.1),(25,14),(31,10)],1.46,52)
 for j in range(7):
  x=-29+(j%4)*3.8;y=3+(j//4)*3+.8*S(j*3);dash(b,h,[(x,y),(x+1.1,y-.9)],.61,114)
def hero(b,f):
 hc,sh,hip,tilt,puff,blow,recoil,reach=bodypose(f)
 legs=[(np.array([146-7*recoil,419+3*puff]),(138,463),-.09),
       (np.array([192+5*recoil,420+3*puff]),(203,463),.025)]
 for j,(k,foot,angle) in enumerate(legs):
  limb(b,I,[hip+[-3+j*6,0],k,foot],4.2,64 if j==0 else 49)
  boot(b,I,foot,angle,j==0)
 # Tailored little graphite vest with a pocket for the comb.
 v=sh-hip;n=np.array([-v[1],v[0]])/(np.linalg.norm(v)+1e-8)
 torso=[hip-n*7,hip-n*11+v*.16,hip-n*6+v*.51,sh-n*7,sh+[0,-4],sh+n*7,hip+n*7+v*.60,hip+n*11+v*.19,hip+n*5]
 shape(b,I,torso,200,1.6,50);rub(b,I,curve(torso,True),-1.06,2.0,.67,96)
 line(b,I,[tuple(hip+[-5,-16]),tuple(hip+[2,-14]),tuple(hip+[8,-17])],1.1,82)
 limb(b,I,[sh,(sh+hc)*.5+[-3,0],hc],4.3)
 # The far hand joins the wish, flies open, then finds the unexpectedly bald scalp.
 backEl=pos(f,[(0,(144,314)),(16,(143,308)),(37,(134,322)),(52,(146,321)),(66,(130,319)),(107,(148,329)),(120,(96,293)),(133,(114,308)),(150,(144,320)),(159,(120,280)),(164,(111,229)),(172,(121,222)),(181,(119,226)),(190,(129,274)),(203,(139,319)),(251,(142,332))])
 backWr=pos(f,[(0,(209,291)),(16,(204,281)),(36,(169,329)),(53,(176,342)),(65,(161,325)),(108,(169,345)),(119,(94,253)),(133,(108,280)),(150,(157,323)),(160,(121,234)),(166,(160,201)),(171,(159,201)),(175,(154,190)),(181,(160,201)),(187,(140,229)),(200,(166,347)),(251,(178,360))])
 arm(b,sh+[-5,1],backEl,backWr,'open' if (113<f<138 or 157<f<190) else 'hip',.15 if f<157 or f>189 else .98,True)
 hm=mx(*hc,tilt,1+recoil*.05,1-recoil*.04);face(b,hm,f,puff,blow,recoil)
 if 158<=f<=187:
  # Draw the touching fingers in front of the scalp, with the elbow still behind the head.
  tip=backWr+np.array([1.5,0])
  hand(b,I,*tip,'open',1.05)
 # The near hand takes the comb from the little hip pocket in one readable arc.
 earlyEl=pos(f,[(0,(198,322)),(16,(195,316)),(28,(208,318)),(38,(224,294)),(51,(216,315)),(65,(198,322)),(105,(197,321)),(119,(165,286)),(129,(172,289)),(149,(204,315)),(176,(198,321)),(186,(204,338)),(194,(204,345)),(205,(244,292)),(216,(266,286)),(229,(265,289)),(239,(230,293)),(251,(220,304))])
 wr=pos(f,[(0,(211,289)),(16,(210,280)),(28,(219,294)),(38,(248,270)),(51,(223,298)),(65,(215,295)),(106,(206,338)),(119,(153,261)),(131,(164,263)),(147,(222,291)),(163,(201,330)),(181,(194,334)),(186,(180,367)),(193,(181,365)),(196,(208,343)),(205,(306,217)),(209,(332,216)),(214,(350,221)),(218,(326,210)),(222,(330,216)),(228,(350,221)),(232,(336,215)),(238,(270,271)),(247,(243,286)),(251,(243,286))])
 arm(b,sh+[4,1],earlyEl,wr,'open' if 111<f<155 or 27<f<50 else 'hip',-.42 if f<185 else .15)
 if f>=190:
  angle=K(f,(190,-1.0),(196,-.78),(205,.08),(214,.12),(218,-.10),(228,.09),(238,-.43),(251,-.40))
  comb(b,wr[0]+16*C(angle),wr[1]+16*S(angle),angle)
 return hm
def hair(b,f,hm,cm):
 if f<115:
  crest(b,hm@mx(-17,-36,-.05),-.11*bump(f,110,114,123));return
 if f>=154:
  mm=cm@mx(0,-11,0,.83,.83)
  ss=-.15*bump(f,154,157,163)+.13*bump(f,209,214,218)+.12*bump(f,222,228,234)
  crest(b,mm,ss);return
 hc,*_=bodypose(114);temp=mx(*hc,bodypose(114)[3])@mx(-17,-36,-.05)
 start=temp[:2,2];land=(candle_state(154)@np.array([0,-11,1]))[:2]
 path=[(114,tuple(start)),(120,(99,181)),(125,(92,152)),(131,(124,119)),(139,(223,110)),(146,(300,143)),(152,(344,204)),(154,tuple(land))]
 xy=smoothpos(f,path)
 spin=flycurve(f,(114,-.28),(122,-1.17),(131,-.25),(142,3.6),(150,5.88),(154,2*pi+.04))
 sz=K(f,(114,1),(136,.94),(154,.83))
 crest(b,mx(*xy,spin,sz,sz))
 if 118<f<150:
  for j in range(2):
   xx,yy=xy;dire=-1 if f<125 else 1
   line(b,I,[(xx-27*dire,yy+8*j),(xx-35*dire,yy+8*j+3),(xx-40*dire,yy+8*j+4)],.62,154+j*10)
def effects(b,f):
 if 34<=f<=47:
  for j in range(3):
   u=clamp((f-34-j)/10);x=249+71*u;y=245-7*u+j*5
   line(b,I,[(x,y),(x+6,y-1),(x+12,y-2.8)],.76,133+int(45*u))
 if 110<=f<=124:
  mo=(candle_state(f)@np.array([-12,10,1]))[:2]
  for j in range(4):
   u=clamp((f-110-j)/9);x=mo[0]-11-u*104;y=mo[1]-u*15+j*4.7
   line(b,I,[(x,y),(x-8,y-1.5),(x-16-j*1.7,y-2)],.94,98+int(55*u)+j*5)
 if 154<=f<159:
  for j in [-1,1]:
   dash(b,I,[(348+j*21,221),(348+j*27,215)],.83,123+(f-154)*12)
def renderframe(f,w,h,mode):
 d=f if 32<=f<=51 or 73<=f<=84 or 108<=f<=158 or 202<=f<=232 else f//2*2
 b=Frame(w,h,d,mode);ground(b,d);stand(b);cupcake(b,d);cm=candle(b,d)
 hm=hero(b,d);hair(b,d,hm,cm);effects(b,d)
 # Pocket-comb teeth should remain on top of the hair during the two passes.
 if 205<=d<=232:
  wrist=pos(d,[(205,(306,217)),(209,(332,216)),(214,(350,221)),(218,(326,210)),(222,(330,216)),(228,(350,221)),(232,(336,215))])
  angle=K(d,(205,.08),(214,.12),(218,-.10),(228,.09),(232,-.05))
  comb(b,wrist[0]+16*C(angle),wrist[1]+16*S(angle),angle)
  # The acting drawing already carries the comb. Add only a few contact hatches at its teeth.
  for impact in [213,227]:
   if abs(d-impact)<=1:
    for j in range(2):dash(b,I,[(356+j*3,212),(360+j*3,209)],.59,140)
 grain,tooth=paper(w,h);return cv2.subtract(cv2.add(b.im,cv2.multiply(255-b.im,tooth,scale=1/255)),grain)
def encode(mode):
 w,h=(1080,1920) if mode=='phone' else (3840,2160);name='Vertical' if mode=='phone' else '4K'
 output=ROOT/('Make-A-Wish-'+name+'.mp4')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{w}x{h}','-r','24','-i','-','-i',str(SOUND),'-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=limited,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','5','-crf','17','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-af','loudnorm=I=-15.5:TP=-1.5:LRA=6,aresample=48000','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=Make a Wish','-metadata','artist=Augustbuilds',str(output)],stdin=subprocess.PIPE)
 for i in range(LEN):p.stdin.write(memoryview(renderframe(i,w,h,mode)))
 p.stdin.close()
 if p.wait():raise RuntimeError('FFmpeg export failed')
def board(out):
 from PIL import Image,ImageDraw
 fr=[0,37,53,85,109,119,132,145,154,173,191,213,226,247]
 sh=Image.new('L',(7*190,2*353),255);dr=ImageDraw.Draw(sh)
 for j,i in enumerate(fr):
  im=Image.fromarray(renderframe(i,432,768,'phone')).resize((188,334),Image.Resampling.LANCZOS)
  x=j%7*190;y=j//7*353;sh.paste(im,(x,y));dr.text((x+4,y+334),str(i),fill=55)
 sh.save(out)
if __name__=='__main__':
 if sys.argv[1]=='board':board(sys.argv[2])
 else:encode(sys.argv[1])
