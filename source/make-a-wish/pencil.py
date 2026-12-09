import math, sys, os, subprocess
from functools import lru_cache
import numpy as np, cv2
cv2.setNumThreads(1)
sin,cos,pi=math.sin,math.cos,math.pi
TAU=2*pi
def clamp(v): return max(0,min(1,v))
def sm(v): v=clamp(v);return v*v*(3-2*v)
def step(t,a,b):return sm((t-a)/(b-a))
def keys(t, pts, smooth=True):
 for (a,v),(b,w) in zip(pts,pts[1:]):
  if t<=b:
   f=clamp((t-a)/(b-a));return v+(w-v)*(sm(f) if smooth else f)
 return pts[-1][1]
def peak(t,a,b,c):return step(t,a,b)*(1-step(t,b,c))
def bump(t,c,w):return max(0,1-abs(t-c)/w)**2
def arc(t,a,b,h): return -h*sin(pi*clamp((t-a)/(b-a)))
def mx(x=0,y=0,a=0,sx=1,sy=1):
 c,s=cos(a),sin(a)
 return np.array([[c*sx,-s*sy,x],[s*sx,c*sy,y],[0,0,1.]])
I=mx()
@lru_cache(5000)
def spline_index(n,closed):
 k=7
 ind=np.repeat(np.arange(n if closed else n-1),k)
 v=np.tile(np.arange(k)/k,n if closed else n-1)[:,None]
 ids=np.stack([ind-1,ind,ind+1,ind+2],axis=1)
 ids=ids%n if closed else np.clip(ids,0,n-1)
 w=.5*np.concatenate([-v+2*v*v-v**3,2-5*v*v+3*v**3,v+4*v*v-3*v**3,-v*v+v**3],axis=1)
 return ids,w
def curve(pts,closed=False):
 p=np.asarray(pts,float);ids,w=spline_index(len(p),closed)
 vals=(p[ids]*w[:,:,None]).sum(1)
 return np.vstack([vals,p[0] if closed else p[-1]])
def oval(x,y,rx,ry,tilt=0,n=30):
 a=np.arange(n)*TAU/n;xx=rx*np.cos(a);yy=ry*np.sin(a)
 return np.column_stack([x+xx*cos(tilt)-yy*sin(tilt),y+xx*sin(tilt)+yy*cos(tilt)])
class Board:
 def __init__(self,res,t,cam):
  self.r=res; self.w=int(960*res);self.h=int(540*res)
  self.im=np.full((self.h,self.w),252,np.uint8);self.n=0;self.f=int(t*8);self.cam=mx(480*res,270*res,0,res*cam[2],res*cam[2])@mx(-cam[0],-cam[1])
 def line(self,m,p,w=1,c=60,cur=True,closed=False,fill=None,grain=True):
  self.n+=1
  p=curve(p,closed) if cur else np.array(p,float)
  if closed and not cur:p=np.vstack([p,p[0]])
  mat=self.cam@m;sc=math.hypot(mat[0,0],mat[1,0])
  q=p@mat[:2,:2].T+mat[:2,2]
  if q[:,0].max()<-4 or q[:,1].max()<-4 or q[:,0].min()>self.w+4 or q[:,1].min()>self.h+4:return
  if grain and len(q)>3:
   along=np.cumsum(np.hypot(*np.diff(q,axis=0,prepend=q[:1]).T))/max(.1,sc)
   seed=(p[0,0]*.13+p[0,1]*.21)//1
   q[:,0]+=.28*sc*np.sin(along*.55+seed+sin(self.f*1.5+seed))
   q[:,1]+=.32*sc*np.sin(along*.37+seed*2+cos(self.f*.9+seed))
  pp=np.int32(np.rint(q*16))
  if fill is not None:cv2.fillPoly(self.im,[pp],int(fill),cv2.LINE_AA,4)
  if w>0:
   if w>=1.05 and c<100 and len(q)>8:
    guide=np.arange(len(q))
    offset=np.c_[np.sin(guide*.16+self.f*.32),np.cos(guide*.103+self.f*.29)]*(w*.43+.28)*sc
    cv2.polylines(self.im,[np.int32(np.rint((q+offset)*16))],closed,int(.58*c+103),max(1,int(round(w*sc*.68))),cv2.LINE_AA,4)
   cv2.polylines(self.im,[pp],closed,int(c),max(1,int(round(w*sc))),cv2.LINE_AA,4)
 def ell(self,m,x,y,rx,ry,w=1,c=55,fill=None,tilt=0):
  self.line(m,oval(x,y,rx,ry,tilt),w,c,False,True,fill)
 def dash(self,m,p,w=.6,c=120):self.line(m,p,w,c,False,grain=False)
def hatch(b,m,poly,angle,space,w,c,seed=4):
 # Clip each individual pencil stroke to a contour in its own drawing plane.
 p=np.asarray(poly); d=np.array([cos(angle),sin(angle)]); n=np.array([-d[1],d[0]])
 a=p@n; u=p@d; v=np.roll(a,-1);z=np.roll(u,-1)
 for j,k in enumerate(np.arange(min(a)+space*.43,max(a),space)):
  ix=np.flatnonzero((a>k)!=(v>k))
  inter=np.sort(u[ix]+(k-a[ix])*(z[ix]-u[ix])/(v[ix]-a[ix]))
  for l,h in zip(inter[::2],inter[1::2]):
   if h-l<1:continue
   mid=(h+l)/2; wob=sin(j*6.74+seed)
   b.dash(m,[d*l+n*k,d*mid+n*(k+.25*wob),d*h+n*(k+.4*wob)],w,c+int(10*wob))
