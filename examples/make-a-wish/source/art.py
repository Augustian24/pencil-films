import math
from functools import lru_cache
import cv2,numpy as np
from pencil import Board,mx,I,curve,hatch,oval
S,C,pi=math.sin,math.cos,math.pi
def clamp(v):return min(1,max(0,v))
def sm(v):v=clamp(v);return v*v*(3-2*v)
def K(f,*pts):
 for (a,v),(b,w) in zip(pts,pts[1:]):
  if f<=b:
   q=sm((f-a)/(b-a));return v+(w-v)*q
 return pts[-1][1]
@lru_cache(12)
def interpolator(pts):
 from scipy.interpolate import PchipInterpolator
 x,y=zip(*pts)
 return PchipInterpolator(x,y)
def flycurve(f,*pts):return float(interpolator(pts)(f))
def bump(f,a,b,c):return sm((f-a)/(b-a))*(1-sm((f-b)/(c-b)))
def shape(b,m,p,fill=244,w=1.8,ink=48,round=True):
 b.line(m,p,w,ink,round,True,fill)
def line(b,m,p,w=1,ink=76):b.line(m,p,w,ink)
def dash(b,m,p,w=.8,ink=95):b.dash(m,p,w,ink)
def rub(b,m,p,tilt,space,w,ink):hatch(b,m,p,tilt,space,w,ink)
def ellipse(b,m,x,y,rx,ry,fill,ink=54,w=1,ang=0):b.ell(m,x,y,rx,ry,w,ink,fill,ang)
def mix(a,b,q):return np.array(a,float)*(1-q)+np.array(b,float)*q
@lru_cache(8)
def paper(w,h):
 n=512;rng=np.random.default_rng(372);raw=rng.normal(0,.88,(n,n))+cv2.resize(rng.normal(0,.45,(32,32)),(n,n),interpolation=cv2.INTER_CUBIC)
 for i in range(100):
  x,y=rng.integers(0,n,2);cv2.line(raw,(x,y),(x+int(rng.integers(3,11)),y+int(rng.integers(-1,2))),float(rng.uniform(-2,2)),1)
 g=np.uint8(np.clip(2.5+raw,0,7))
 tooth=rng.gamma(1.8,12,(n,n))+cv2.resize(rng.normal(1,4,(128,128)),(n,n),interpolation=cv2.INTER_CUBIC)
 t=np.uint8(np.clip(tooth,0,99))
 def tile(v):return np.ascontiguousarray(np.tile(v,(math.ceil(h/n),math.ceil(w/n)))[:h,:w])
 return tile(g),tile(t)
def limb(b,m,pts,w=3.8,dark=52):
 line(b,m,pts,w,dark);line(b,m,pts,.95,191)
def boot(b,m,pos,angle,back=False):
 mm=m@mx(*pos,angle)
 pp=[(-4,-7),(1,-9),(5,-6),(14,-6),(24,-4),(27,-1),(25,1),(6,2),(-3,1)]
 shape(b,mm,pp,217 if back else 233,1.65,49)
 line(b,mm,[(-2,0),(5,.8),(17,.7),(25,-.9)],.91,94)
 for k in range(3):dash(b,mm,[(9+k*3.2,-5),(8+k*3.2,-2.7)],.65,105)
def hand(b,m,x,y,mode,ang=0):
 mm=m@mx(x,y,ang)
 if mode=='point':
  # top of the index is precisely at the underside of the weight
  pp=[(-3,21),(-7,15),(-12,12),(-13,7),(-10,6),(-6,10),(-3,12),(-3,2),(-1,0),(1.5,.3),(2,3),(2,12),(5,8),(8,8),(8,11),(11,10),(13,12),(11,16),(8,20),(6,22)]
 elif mode=='hip':
  pp=[(-4,0),(-4,-4),(0,-7),(4,-9),(6,-6),(3,-3),(8,-5),(10,-4),(9,-1),(4,2),(8,2),(7,5),(0,6)]
 else:
  pp=[(-5,1),(-7,-3),(-5,-5),(0,-3),(2,-10),(5,-11),(6,-9),(5,-4),(10,-8),(12,-6),(9,-2),(13,-3),(14,0),(9,3),(2,6)]
 shape(b,mm,pp,240,1.23,59)
 line(b,mm,[(-2,3),(0,3),(2,2)],.55,131)
