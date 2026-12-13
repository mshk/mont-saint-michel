"""Build architectural geometry in east, south, altitude (metres)."""
from geo import *
from window_fit import runs
estimates=[]
import shapely as sh,random,math,pickle
from math import pi,sin,cos,hypot,ceil,floor,atan2
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,median_filter
from PIL import Image
random.seed(717)
choice=random.choice
rand=random.random
V=lambda a:np.asarray(a,dtype=float)
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def rot(u):return V([-u[1],u[0]])
X=V([1,0]);Z=rot(X)
mesh=defaultdict(lambda:([],[],[]))
group='Mont'
def face(mat,points,uv=None):
 verts,faces,uvs=mesh[(group,mat)]
 i=len(verts);verts.extend(points);faces.append(tuple(range(i,i+len(points))))
 if mat=='glass' and len(points)==4 and points[2][2]>points[1][2]+.25:
  # Stable row and column within each opening, with a separate seed for each pane.
  x,z,y=points[0]
  k=2*int(abs(13*x+17*z+11*y)%61)
  uv=[(k,0),(k+1,0),(k+1,1),(k,1)]
 if uv is None:
  u=points[1][0]-points[0][0];v=points[1][1]-points[0][1]
  d=hypot(u,v)
  if d>.0001 and abs(points[0][2]-points[-1][2])>.001:
   uv=[((x*u+z*v)/d,y) for x,z,y in points]
  else:uv=[(x,-z) for x,z,y in points]
 uvs.extend(uv)
def P(p,h):return (p[0],p[1],h)
def panel(m,a,b,low,high):
 face(m,[P(a,low),P(b,low),P(b,high),P(a,high)])
def box(m,c,u,w,d,h,t,bottom=False):
 if t<=h:return
 a=V(c)-u*w/2-rot(u)*d/2;b=a+u*w
 f=rot(u)*d
 co=[a,b,b+f,a+f]
 for j in range(4):panel(m,co[j],co[j-1],h,t)
 face(m,[P(q,t) for q in co[::-1]])
 if bottom:face(m,[P(q,h) for q in co])
def beam(m,a,b,d,h,t,bottom=False):
 L=np.linalg.norm(b-a)
 if L>.001:box(m,(a+b)/2,(b-a)/L,L,d,h,t,bottom)
def ring(m,c,r,h,t,s=None,n=16):
 if s==None:s=r
 pts=[V([cos(2*pi*j/n),sin(2*pi*j/n)]) for j in range(n)]
 for j,u in enumerate(pts):
  v=pts[j-1]
  q=[P(c+r*u,h),P(c+r*v,h),P(c+s*v,t),P(c+s*u,t)]
  face(m,q if s else q[:3],[(j*2*pi*r/n,h),((j-1)*2*pi*r/n,h),((j-1)*2*pi*r/n,t),(j*2*pi*r/n,t)][:4 if s else 3])
 if s:face(m,[P(c+s*u,t) for u in pts[::-1]])
def gable(c,u,w,d,eave,rise,wall='granite',roof='slate',base=None):
 v=rot(u)
 if base!=None:box(wall,c,u,w,d,base,eave)
 for side in [-1,1]:
  a=c+u*side*w/2
  face(wall,[P(a-v*d/2,eave),P(a+v*d/2,eave),P(a,eave+rise)])
  a=c-u*(w/2+.17);b=c+u*(w/2+.17);q=v*(d/2+.2)*side
  face(roof,[P(a+q,eave-.14),P(b+q,eave-.14),P(b,eave+rise),P(a,eave+rise)],[(0,0),(w,0),(w,hypot(rise,d/2)),(0,hypot(rise,d/2))])
  beam('lead',a+q,b+q,.15,eave-.25,eave-.1)
 beam('lead',a,b,.18,eave+rise-.04,eave+rise+.12)
def segments(poly):
 pts=V(poly.exterior.coords)[:,:2]
 return zip(pts,pts[1:])
def pieces(g):
 for p in sh.get_parts(g):
  if p.geom_type=='Polygon' and p.area>0.03:yield sh.orient_polygons(p,exterior_cw=True)
def arc(c,u,y,r,rise,trim=.2,mat='trim',fill='dark',n=12):
 v=rot(u)
 def pt(a,d=0):return P(c+u*cos(a)*(r+d),y+sin(a)*(rise+d))
 for j in range(n):
  a=j*pi/n;b=(j+1)*pi/n
  if fill:face(fill,[P(c,y),pt(a),pt(b)])
  face(mat,[pt(a),pt(b),pt(b,trim),pt(a,trim)])
def gothic(c,u,y,w,h):
 v=rot(u)
 c=c+v*.055
 panel('dark',c-u*w/2,c+u*w/2,y,y+h-w*.8)
 arc(c,u,y+h-w*.8,w*.5,w*.8,w*.14)
 for j in (-.56,-.18,.18,.56):
  box('trim',c+u*j*w+v*.04,u,w*(.14 if abs(j)>.5 else .05),.18,y,y+h-(.8 if abs(j)>.5 else .24)*w)
 box('trim',c+v*.04,u,w*1.4,.32,y-.23,y)
 box('trim',c+v*.04,u,w,.13,y+h*.55,y+h*.55+.11)
# Paths derived from IGN centrelines
def path(ids):
 a=[]
 for idx in ids:
  pts=list(R[abs(idx)][1].coords)
  if idx<0:pts.reverse()
  a+=pts if not a else pts[1:]
 return LineString(a)
main=path([28,51,-27,47,11,57,22,41,34,52,50,2,58,23,5,19,21])
from shapely.ops import substring
main=substring(main, main.project(Point(145,430)),main.length)
wall=path([-31,-30])
def dense(line):
 d=np.linspace(0,line.length,round(line.length/.33))
 p=sh.get_coordinates(sh.line_interpolate_point(line,d))
 p=gaussian_filter1d(p,2.3,axis=0,mode='nearest')
 return p
def near(p,a):return np.argmin(np.linalg.norm(p-a,axis=1))
p=dense(main);w=dense(wall)
bridge=near(p,[-2,207]);entry=near(p,[2,119])
h=sample(mnt,*p.T)
h[:bridge]=np.linspace(9.45,7.3,bridge)
for _ in range(2):h=gaussian_filter1d(median_filter(h,7),2.8)
h+=.14
wh=np.interp(np.arange(len(w)),[near(w,a) for a in [(67,115),(98,103),(106,97),(129,65),(136,20),(135,-26),(144,-39),(125,-37),(94,-58),(83,-75)]],[15.2,15.2,16.12,16.25,17.7,18.05,19.65,19.65,31.1,35.8])
road=LineString(p);ramp=LineString(w)
cut=road.buffer(1.64).union(ramp.buffer(1.39))
tree=cKDTree(p)
group='01 | Grande Rue'
def roadmesh(pts,alt,onwall=False):
 n=len(pts);u=np.gradient(pts,axis=0);u/=np.linalg.norm(u,axis=1)[:,None]
 normals=np.stack([-u[:,1],u[:,0]],1)
 steep=np.abs(np.gradient(alt))>.06
 levels=np.where(steep,np.ceil(alt/.16)*.16,alt)
 for i in range(n-1):
  a,b=pts[i:i+2];j,k=normals[i:i+2];t=levels[i];s=t if steep[i] else levels[i+1]
  if not onwall and i<bridge:
   def deck(m,l,r,dy=0):
    face(m,[P(a+j*l,t+dy),P(a+j*r,t+dy),P(b+k*r,s+dy),P(b+k*l,s+dy)],[(i*.33,l),(i*.33,r),(i*.33+.33,r),(i*.33+.33,l)])
   deck('timber',-1.95,1.94);deck('asphalt',1.94,8.42,-.06);deck('timber',8.42,10.6)
   deck('trim',1.83,2.04,.016);deck('trim',8.3,8.51,.016)
   deck('ivory',5.13,5.21,-.047)
   for left,right in [(-1.95,1.85),(8.5,10.6)]:
    for delta in [0,.5]:
     A=a*(1-delta)+b*delta;J=j*(1-delta)+k*delta
     beam('seam',A+J*left,A+J*right,.012,t-.006,t+.006)
   for offset,side in [(-1.95,-1),(10.6,1)]:
    f=a+j*offset;g=b+k*offset
    panel('lead',f,g,t-.62,t)
    if i%6==0:
     box('lead',f,unit(b-a),.082,.12,t-.5,t+1.04)
    if i%32==0:ring('lead',f-1.4*j*side,.21,-1,t-.1,None,8)
    for l0 in [.23,.48,.73,1.01]:
     thick=.075 if l0>1 else .016
     beam('lead',f,g,thick,t+l0,t+l0+thick)
    beam('timber',f,g,.135,t+1.085,t+1.142)
   continue
  D=1.48 if onwall else (6.2 if i<bridge else 5.2 if i<entry else 4.85 if i<1154 else 3.37 if i<1380 else 2.28)
  mat='lime' if (not onwall and i<entry) or steep[i] else ('street' if onwall or i<1240 else 'paver')
  face(mat,[P(a-j*D,t),P(a+j*D,t),P(b+k*D,s),P(b-k*D,s)],[(0,i*.33),(2*D,i*.33),(2*D,i*.33+.33),(0,i*.33+.33)])
  if steep[i]:panel('lime',b-k*D,b+k*D,min(s,levels[i+1])-.02,max(s,levels[i+1]))
  for sign in [-1,1]:
   f=a+j*sign*D;g=b+k*sign*D
   base=1 if onwall or i<bridge else min(t,s)-2
   panel('granite',f,g,base,max(t,s)+(.01 if onwall else -.01))
   if not onwall and 1258<i<1780:
    offset=1.37
    A=a+j*sign*offset;B0=b+k*sign*offset
    face('trim',[P(A,t+.014),P(A+j*sign*.19,t+.014),P(B0+k*sign*.19,s+.014),P(B0,s+.014)])
   if onwall or (i>entry and steep[i] and a[1]<-29):
    if sign==1 or not onwall or a[1]<-35 or i%13<7:
     beam('granite',f,g,.38,t-.2,t+.88)
     beam('trim',f,g,.46,t+.86,t+.97,True)
   if not onwall and i>1990 and steep[i]:
    beam('trim',a-j*D,a+j*D,.058,t-.035,t+.012,True)
 return np.column_stack((pts,levels)).round(3).tolist()
routes=[roadmesh(p,h),roadmesh(w,wh,True)]
print('routes',bridge,entry,routes[0][-1])
# Ground with a cut for the cobbles and foundations
group='02 | Le rocher'
z,x=np.mgrid[-156:236:1,-188:188:1]
dist,idx=tree.query(np.stack([x,z],axis=-1))
mask=np.clip((np.where(idx<entry,5.5,3.9)-dist)*.68,0,1)
ground=sample(mnt,x+.5,z+.5)*(1-mask)+(h[idx]-.28)*mask
ground=np.where((x>-62)&(x<-24)&(z>-12)&(z<23),np.minimum(ground,79),ground)
landing=(x>48)&(x<56)&(z>=-37)&(z<-28)
ground[landing]=np.minimum(ground[landing],49.14)
box('street',V([51.67,-32.56]),X,5.4,7.18,46,49.45)
# Blend the survey boundary into the wider bay, keeping the shoreline.
edge=np.minimum.reduce([x+187,187-x,z+155,235-z])
radius=np.hypot(x/1.15,z)
fade=np.minimum(np.clip(edge/27,0,1),np.clip((162-radius+np.sin(x/10)*4)/22,0,1))
fade=np.maximum(fade,np.clip((27-abs(x+6))/14,0,1)*np.clip((213-z)/13,0,1)*(z>100))
ground=1.68+(ground-1.68)*fade
vs,fs,uv=mesh[group,'terrain']
for a,b,c in zip(x.flat,z.flat,ground.flat):
 vs.append((a+.5,b+.5,c));uv.append(((a+200.5)/400,1-(b+160.5)/400))
stride=x.shape[1]
for j in range(len(x)-1):
 for i in range(stride-1):
  l=j*stride+i
  if ground[j,i]>3 or ground[j+1,i+1]>3:fs.append((l,l+stride,l+stride+1,l+1))
# Fortifications
group='03 | Les remparts'
for i,g,prop in W:
 if i in (1,5,10,12,14,33):continue
 a=V(g.coords)
 for f,b in zip(a,a[1:]):
  y1,y2=f[2],b[2];f=f[:2];b=b[:2];c=(f+b)/2;L=hypot(*(b-f))
  if L<.08:continue
  if min(y1,y2)<0:y1=y2=13
  y1=min(y1,80.1);y2=min(y2,80.1)
  for part in sh.get_parts(LineString([f,b]).difference(cut)):
   if part.length<.2:continue
   A,Bb=V(part.coords)[[0,-1]]
   m=max(1,ceil(part.length/2.2))
   for k in range(m):
    start=A+(Bb-A)*k/m;end=A+(Bb-A)*(k+1)/m
    t=y1+(y2-y1)*(np.linalg.norm((start+end)/2-f)/L)
    if i==11 and c[0]>60:t=min(t,39)
    if i==11 and c[0]<60:t=min(t,float(sample(mnt,*c))+4)
    width=1.38 if i<14 else .78
    beam('granite',start,end,width,1,t)
    beam('trim',start,end,width+.19,t-.17,t+.09)
    if i<14 and k%2==0:beam('granite',start,start*.38+end*.62,width,t,t+.83)
def tower(c,r,t,cap=0,base=1):
 c=V(c)
 ring('granite',c,r*1.15,base,t-2,r,30)
 for j,s in enumerate([1.02,1.055,1.085,1.105]):
  ring('trim' if j==3 else 'granite',c,r*s,t-2+j*.3,t-1.7+j*.3,None,30)
 ring('granite',c,r*1.08,t-.8,t,None,30)
 n=round(2*pi*r/1.95)
 for j in range(n):
  u=V([cos(2*pi*j/n),sin(2*pi*j/n)])
  if not cap and ramp.distance(Point(c+u*r))>2.16:box('granite',c+u*r,rot(u),1.19,.8,t,t+.98)
  if j%3==0:box('dark',c+u*r*1.035,rot(u),.21,.21,t-5.8,t-4.2)
 if cap:
  ring('slate',c,r*1.15,t,t+cap,0,32)
  ring('lead',c,.095,t+cap-.3,t+cap+1.4)
for a,r,t,cap in [((-110,51),9.2,17,0),((-106,48),3.4,22,5),((47,122),4.1,16,0),((62,116),4.65,16.5,0),((115,95),5.8,16.05,0),((142,36),5.4,16.77,0),((139,-37),8.1,17.95,0),((82,-78),5.3,34.5,0)]:
 tower(a,r,t,cap)
# The gate and arched vault
def gate(c,u,base,top,width,d):
 v=rot(u);r=width/2;spring=base+2.65
 for side in [-1,1]:
  box('granite',c+u*(r+1.4)*side,u,2.8,d,base-2,top)
  for l in range(7):box('trim',c+u*side*(r+.13),u,.32,d+.22,base+l*.38,base+l*.38+.36)
  for j in range(14):
   a=j*pi/14;b=a+pi/14
   x1,x2=u*cos(a)*r,u*cos(b)*r;h1=spring+r*sin(a);h2=spring+r*sin(b)
   f=c+v*side*d/2
   face('granite',[P(f+x1,h1),P(f+x2,h2),P(f+x2,top),P(f+x1,top)])
   if side==1:face('granite',[P(f+x1,h1),P(f+x2,h2),P(f+x2-v*d,h2),P(f+x1-v*d,h1)])
  arc(c+v*side*(d/2+.08),u,spring,r,r,.37,'trim',None,14)
 box('trim',c,u,width+5.9,d+.28,top-.12,top+.18)
 for j in range(-3,4):box('granite',c+u*1.5*j,u,.92,d,top,top+.84)
# Porte de l'Avancée. Cart opening, stone lintel and small pedestrian arch.
a=p[1091];u=unit(V([1,.36]));v=rot(u);y=6.49
for xx,width in [(-5.22,2.16),(-2.05,.56),(3.46,3.58)]:
 box('granite',a+u*xx,u,width,1.35,4.7,y+4.45)
box('granite',a,u,3.54,1.35,y+3.72,y+5.33,True)
box('timber',a+v*.61,u,4.12,.4,y+3.51,y+3.8,True)
box('trim',a,u,4.32,1.56,y+5.32,y+5.49)
small=a-u*3.22
box('granite',small,u,1.9,1.35,y+2.78,y+4.45,True)
for side in [-1,1]:
 c=small+v*.68*side
 arc(c,u,y+1.86,.92,.92,.23,'trim',None)
 for j in range(12):
  aa=j*pi/12;bb=aa+pi/12
  f=c+u*.92*cos(aa);g=c+u*.92*cos(bb)
  hf=y+1.86+.92*sin(aa);hg=y+1.86+.92*sin(bb)
  face('ashlar',[P(f,hf),P(g,hg),P(g,y+2.8),P(f,y+2.8)])
  if side==1:face('ashlar',[P(f,hf),P(g,hg),P(g-v*1.36,hg),P(f-v*1.36,hf)])
gable(a-u*5.45-v*2.32,u,6.6,6.1,11.4,3.65,'ashlar','slate',None)
box('ashlar',a-u*6.38-v*2.2,u,4.26,5.86,4,11.4)
for xx in [-7.27,-5.65]:
 c=a+xx*u+v*.76
 panel('glass',c-u*.38,c+u*.38,9.1,10.45)
 box('trim',c,u,1,.35,9,9.09)
 box('pine',c,u,.04,.1,9.1,10.45)
# Connect the southern parapet and its tapered buttresses.
beam('granite',a+u*4.91,V([15.48,120.2]),1.3,2,11.67)
beam('trim',a+u*4.91,V([15.48,120.2]),1.51,11.6,11.89)
beam('granite',V([15.48,120.2]),V([13.5,126.6]),1.28,2,11.67)
for k in range(3):
 q=V([9+k*2.8,120.73])
 box('granite',q,X,.67,1.1,3.4,10.79)
 box('trim',q,X,.76,1.23,10.75,10.91)
for q,cols in [(V([17,124.2]),['navy','ivory','wine']),(V([24,124.1]),['wine']*3)]:
 ring('lead',q,.044,12,18.3,None,8)
 for j in range(12):
  f=q+V([j*.19,sin(j*.62)*.14]);b0=q+V([(j+1)*.19,sin((j+1)*.62)*.14])
  h0=18-.1*sin(j*.27);h1=18-.1*sin((j+1)*.27)
  face(cols[j//4],[P(f,h0),P(b0,h1),P(b0,h1-1.37),P(f,h0-1.37)])
# Porte du Boulevard
gate(p[1157],unit(V([-.23,1])),7.67,14.9,3.65,1.83)
# Porte du Roy at the gatehouse recorded by LiDAR.
a=p[1246];d=unit(p[1250]-p[1242]);u=rot(d)
gate(a,u*-1,8.52,16.55,3.75,4.76)
box('granite',a,u,8.85,4.81,16.54,21.85,True)
gable(a,u,9,5.03,21.86,3.35)
for side in [-1,1]:
 for j in [-1,1]:
  c=a+u*j*2.66+d*2.42*side
  gothic(c,-u*side,17.14,1.12,3.6)
# Timber bridge deck, chains and ornamental clock.
for k in range(1223,1239):
 v0=rot(unit(p[k+1]-p[k-1]));v1=rot(unit(p[k+2]-p[k]))
 A=p[k];B0=p[k+1]
 H=h[k]+.084;H1=h[k+1]+.084
 face('timber',[P(A-v0*1.82,H),P(A+v0*1.82,H),P(B0+v1*1.82,H1),P(B0-v1*1.82,H1)],[(0,k*.33),(3.64,k*.33),(3.64,k*.33+.33),(0,k*.33+.33)])
 beam('seam',A-v0*1.82,A+v0*1.82,.019,H-.01,H+.006)
 for sign in [-1,1]:
  f=A+v0*sign*1.66;g=B0+v1*sign*1.66
  if k%2:box('timber',f,v0,.135,.129,H-.15,H+1.01)
  for dy in [.51,.94]:beam('timber',f,g,.135,H+dy,H+dy+.094,True)
for sign in (-1,1):
 A=a+u*sign*1.69-d*2.5;B0=p[1223]+rot(unit(p[1224]-p[1222]))*sign*1.66
 for j in range(36):
  aa=j/36;bb=(j+1)/36
  f=A*(1-aa)+B0*aa;g=A*(1-bb)+B0*bb
  h0=14.16-aa*4.55;h1=14.16-bb*4.55
  for side in [-1,1]:
   v0=u*.034*side
   face('lead',[P(f+v0,h0),P(g+v0,h1),P(g+v0,h1+.099),P(f+v0,h0+.099)])
   face('lead',[P(f+v0,h0+.099),P(g+v0,h1+.099),P(g-v0,h1+.099),P(f-v0,h0+.099)])
  if j%2==0:ring('lead',f,.069,h0-.054,h0+.071,None,6)
c=a-d*2.49
for j in range(48):
 aa=j*pi/24;bb=aa+pi/24
 def pt0(angle,r):return P(c+u*r*cos(angle),17.67+r*sin(angle))
 face('navy',[P(c,17.67),pt0(aa,1.12),pt0(bb,1.12)])
 face('gold',[pt0(aa,1.12),pt0(bb,1.12),pt0(bb,1.19),pt0(aa,1.19)])
 if j%4==0:box('gold',c-d*.026+u*.93*cos(aa),u,.077,.08,17.6+.94*sin(aa),17.74+.94*sin(aa))
for aa,L in [(pi*.64,.61),(.32,.83)]:
 face('gold',[P(c-d*.08-u*.06,17.6),P(c-d*.08+u*.06,17.73),P(c-d*.08+u*L*cos(aa),17.67+L*sin(aa))])
# Slate-clad room spanning Grande Rue
a=p[1350];d=unit(p[1355]-p[1345]);u=rot(d)
box('slate',a,u,6.45,3.25,12.16,18.56,True)
gable(a,u,6.58,3.55,18.55,2.36)
for j in range(6):
 box('timber',a+d*(j*.55-1.36),u,6.4,.23,11.84,12.2,True)
for side in [-1,1]:
 c=a+d*side*1.68
 for y in [12.98,15.85]:
  panel('glass',c-u*.92,c+u*.92,y,y+1.56)
  box('trim',c,u,2.16,.27,y-.14,y)
  for xx in [-.92,0,.92]:box('marine',c+u*xx,u,.12,.15,y,y+1.56)
  box('marine',c,u,1.84,.13,y+1.15,y+1.22)
 gable(c-d*side*.66,u,1.37,1.48,19.9,.83,'slate','slate',18.35)
 panel('glass',c+d*side*.11-u*.47,c+d*side*.11+u*.47,18.68,19.78)
group='04 | Le village'
signs=[]
display_ids=[]
def window(c,u,y,paint,shutters=True):
 v=rot(u)
 panel(choice(['glass','glass','glass','pane']),c+v*.052-u*.48,c+v*.052+u*.48,y,y+1.46)
 box('trim',c+v*.09,u,1.37,.35,y-.14,y)
 box('trim',c+v*.075,u,1.28,.24,y+1.45,y+1.61)
 for s in [-1,1]:
  box('trim',c+u*.55*s+v*.06,u,.145,.18,y,y+1.48)
  if shutters:
   q=c+u*.887*s+v*.053
   box(paint,q,u,.46,.09,y,y+1.45)
   for dy in [.23,1.14]:box(paint,q+.06*v,u,.48,.06,y+dy,y+dy+.09)
 box('ivory',c+v*.08,u,.045,.07,y,y+1.45)
 for dy in [.5,.98]:box('ivory',c+v*.08,u,.96,.045,y+dy,y+dy+.038)
stores=json.load(open('data/shops.json'))
by_id={r['id']:j for j,r in enumerate(stores)}
def plaque(idx,c,u,y,w,h,kind=0):
 # Independent faces on each side of projecting signs keep the lettering upright.
 j=by_id[idx];l=j%4*1024;t=j//4*512
 x0,y0,x1,y1=[(490,14,1013,117),(490,142,1013,245),(2,2,478,493)][kind]
 uv=[((l+x)/4096,1-(t+z)/3072) for x,z in [(x0,y1),(x1,y1),(x1,y0),(x0,y0)]]
 a=c-u*w/2;b=c+u*w/2
 face('enseignes',[P(a,y-h/2),P(b,y-h/2),P(b,y+h/2),P(a,y+h/2)],uv)
def bracket(idx,f,u,y):
 v=rot(u)
 w,h=(.76,1.01) if idx in (15,32,72) else (.86,.85)
 if idx==40:w=h=1.02
 box('lead',f+v*.532,u,.051,1.31,y+3.45,y+3.52,True)
 box('lead',f,u,.095,.1,y+3.15,y+3.98)
 for a in [.32,.88]:box('lead',f+v*a,u,.027,.03,y+3.23,y+3.47)
 for side in [-1,1]:
  plaque(idx,f-u*.014*side+v*.60,v*side,y+3.28-h/2,w,h,2)
  for j in range(32):
   def curl(k):
    r=.29-.006*k;ang=k*.26
    return f+v*(.29+.53*(side==1)-side*r*cos(ang)),y+3.54+r*sin(ang)
   a,z0=curl(j);b,z1=curl(j+1)
   face('lead',[P(a,z0),P(a,z0+.031),P(b,z1+.031),P(b,z1)])
 ring('gold',f+v*1.13,.051,y+3.46,y+3.58,.021,8)
def canopy(q,u,w,y,mat,idx=None):
 v=rot(u);edge=q+v*.87
 face(mat,[P(q-u*w/2,y+3.1),P(q+u*w/2,y+3.1),P(edge+u*w/2,y+2.6),P(edge-u*w/2,y+2.6)])
 box(mat,edge,u,w,.041,y+2.35,y+2.61)
 for z0 in [2.37,2.58]:box('ivory',edge+v*.023,u,w,.009,y+z0,y+z0+.012)
 if idx is not None:plaque(idx,edge+v*.032,u,y+2.478,w*.96,.20)
 for s in [-1,1]:
  f=q+u*s*(w/2-.025)
  box('lead',f+v*.44,u,.025,.91,y+2.55,y+2.58)
def lightbox(c,u,y,w,h,mat):
 v=rot(u)
 box(mat,c,u,w,.16,y,y+h,True)
 box('light',c+v*.087,u,w-.09,.025,y+.053,y+h-.053)
 for m in [-1,1]:
  for n in range(9):
   box('timber',c+v*.103+u*m*w*.226,u,w*(.22+.084*(n%3)),.006,y+h*(.16+n*.08),y+h*(.16+n*.08)+.009)
def sash(c,u,y,w,h,frame='ivory',stone='trim',nx=2,ny=3,shutter=None,rail=False,jamb=.14):
 v=rot(u)
 def bar(mat,x,wide,z,ht,dist,depth):
  box(mat,c+u*x+v*dist,u,wide,depth,y+z,y+z+ht,True)
 bar('dark',0,w+.1,-.04,h+.08,.023,.042)
 bar('glass',0,w,.015,h-.03,.048,.021)
 for k in [-1,1]:
  bar(stone,k*(w/2+jamb/2+.005),jamb,-.08,h+.19,.081,.16)
  if shutter:
   x=k*(w*.755+.15)
   for n in range(5):bar(shutter,x+(n-2)*w*.098,w*.094,0,h,.083,.092)
   for z in [.16,h-.21]:
    bar(shutter,x,w*.5,z,.066,.137,.058)
    bar('lead',x-k*.111,w*.3,z+.01,.031,.17,.017)
 for k in range(nx+1):bar(frame,w*(k/nx-.5),.062 if k in [0,nx] else .035,0,h,.078,.071)
 for k in range(ny+1):bar(frame,0,w,h*k/ny-.019,.044 if k in [0,ny] else .032,.077,.053)
 bar(stone,0,w+min(.38,2*jamb+.10 if jamb>=.14 else 2*jamb+.014),-.155,.155,.107,.29)
 bar(stone,0,w+min(.31,2*jamb+.03 if jamb>=.14 else 2*jamb+.014),h,.15,.09,.19)
 if rail:
  for t in [.05,.38]:bar('lead',0,w+.19,t,.031,.234,.042)
  for t in np.linspace(-.47,.47,9):bar('lead',w*t,.015,.05,.34,.234,.016)
def framing(c,u,w,y,t,mat):
 v=rot(u)
 box('plaster',c+v*.028,u,w,.084,y,t,True)
 for x in np.linspace(-w/2+.075,w/2-.075,round(w/.45)+1):
  box(mat,c+u*x+v*.087,u,.104,.081,y,t)
 for z in [y,y+.19,t-.18]:box(mat,c+v*.118,u,w,.16,z,z+.132,True)
 for x in np.linspace(-w*.43,w*.43,round(w/.65)):
  for j in range(3):box(mat,c+u*x+v*(.036+j*.025),u,.16,.17+.04*j,y-.23+j*.08,y-.15+j*.08,True)
def documented(i,idx,j,count,c,u,w,y,limit,retail):
 # Street-facing elevations. Window positions in metres within measured IGN bays.
 v=rot(u);t=limit-.03
 if i==18 and count==5:
  base=8.35
  center=c+u*(2-j)*w
  if j!=0:return True
  # The two wings have three axes each. The right salon has a broad glazed front.
  for k in range(6):
   a=center+u*(k-2.5)*(5*w/6)
   for l in range(3):
    z=base+3.74+l*3.26
    if k>=3 and l==0:
     if k==4:
      sash(a,u,z-.19,7.08,2.46,'wine','trim',10,3)
      for x in [-1.36,1.36]:box('trim',a+u*x+v*.13,u,.24,.25,z-.3,z+2.45)
     continue
    sash(a,u,z,1.23 if l<2 else 1.12,2.04 if l<2 else 1.84,'wine','trim',2,3,None,l>0)
    if l==0:
     box('pine',a+v*.28,u,1.48,.26,z-.19,z+.044,True)
     for n in range(13):ring('grass',a+v*.38+u*(n-6)*.111,.098,z-.13-.11*(n%4),z+.145,.07,6)
   q=a-v*.71
   gable(q,v,1.94,1.71,base+15.16,.61,'trim','slate',base+12.52)
   sash(a+v*.275,u,base+13.1,1.03,1.85,'wine','trim',2,3)
  for z in [3.22,6.36,9.65,12.52]:
   box('trim',center+v*.084,u,5*w,.33,base+z,base+z+.162,True)
  for x in np.arange(-2.5*w+.14,2.5*w,.37):box('trim',center+u*x+v*.17,u,.15,.19,base+12.26,base+12.54,True)
  return True
 if i==45 and count==2 and 1400<idx<1430:
  a=c-v*.01
  framing(a,u,w,10.96,18.93,'timber')
  for l in range(3):
   z=12.04+l*2.58
   box('timber',a+v*.15,u,w,.23,z-.13,z+.03,True)
   for x in [-.274,0,.274]:
    b=a+u*w*x+v*.148
    sash(b,u,z+.03,.805,1.04,'lead','timber',4,4)
    sash(b,u,z+1.34,.805,.34,'timber','timber',1,1)
   box('timber',a+v*.16,u,w,.21,z+1.82,z+1.93,True)
   for s in [-1,1]:box('timber',a+u*s*(w*.5-.105)+v*.16,u,.178,.24,z-.1,z+1.89,True)
  return True
 if i==62 and count in [2,3] and u[1]>.7 and 1410<idx<1462:
  if count==2:
   for l in [0,1]:
    z=12.27+l*2.83
    for x in ([-.21,.21] if j==0 else [0]):
     sash(c+u*w*x,u,z,1.01,1.76,'ivory','trim',2,3,'grey' if j==1 else None)
   box('trim',c+v*.08,u,w,.24,11.45,11.61)
  else:
   mat='wine' if j==2 else 'lead'
   framing(c,u,w,11.12,17.29,mat)
   for z in [12.19,15.04]:
    box(mat,c+v*.133,u,w,.194,z-.117,z+.02,True)
    for x in [-.145,.145]:sash(c+v*.142+u*w*x,u,z+.04,.757,1.63,mat,mat,1,2)
  return True
 if i==25 and count==4 and u[1]>.9:
  # A single level above the entrance, its sill remains level despite the slope.
  sash(c+u*(.14 if j==0 else -.12),u,21.18,1.13,1.85,'wine','blocks',2,3,'mulberry')
  box('lead',c+v*.15,u,w,.19,23.82,23.94)
  if j in (0,2):
   gable(c-v*.66,v,1.75,1.61,25.52,.66,'granite','slate',23.7)
   sash(c+v*.26,u,24.04,.92,1.25,'wine','trim',2,2)
  return True
 if i==23 and u[1]>.8 and 1550<idx<1581:
  if idx<1560:
   box('slate',c+v*.028,u,w,.09,15.26,t)
   for k,z in enumerate([15.93,18.68]):
    for x in [-.292,0,.292]:sash(c+v*.064+u*w*x,u,z,.76,1.52 if k==0 else 1.27,'timber','timber',2,4)
  else:
   mat='timber' if idx<1570 else 'pine'
   framing(c,u,w,y+3.01,t,mat)
   for z in [y+4.03,y+6.54]:
    if z+1.5<t:
     for x in [-.15,.15]:sash(c+u*x*w+v*.149,u,z,.71,1.36,'lead',mat,3,5)
  return True
 return False

def infer_elevation(i,run,u,roof,paint):
 global group
 from window_fit import layout
 v=rot(u);length=sum(b['width'] for b in run)
 start=run[0]['center']-u*(run[0]['width']/2)
 center=start+u*(length*.5)
 height=lambda x:float(roof(start+u*x))
 pat,units=layout(run,height)
 info=dict(building=int(i),bays=[b['shop'] for b in run if b['shop'] is not None],
           route=[int(b['idx']) for b in run],ground=max(b['ground'] for b in run),width=length,source=pat.source if units else None,
           pattern=pat.name if units else None,openings=units)
 estimates.append(info)
 if not units:return
 previous=group;group='08 | Fenêtres estimées'
 z0=max(b['ground'] for b in run)+3.14
 top=min(height(0),height(length))-.21
 mat=['pine','wine','timber','marine'][i%4]
 offset=.014
 if pat.wall=='timber':
  offset=.176
  framing(center,u,length,z0,top,mat)
  for sill in sorted(set(q['sill'] for q in units)):
   if sill>top:continue
   box(mat,center+v*.132,u,length,.20,sill-.223,sill-.09,True)
  # Sloping braces flank the windows, leaving the openings unobstructed.
  for b in run:
   for side in [-1,1]:
    w=b['width'];f=b['center']+u*side*(w*.5-.12)+v*.155
    end=f-u*side*min(.56,w*.17)
    for sill in sorted(set(q['sill'] for q in units)):
     if sill>top or sill-z0<.5:continue
     face(mat,[P(f,sill-.22),P(f,sill-.40),P(end,sill-.82),P(end,sill-.64)])
 elif pat.wall=='slate':
  offset=.069
  box('slate',center+v*.018,u,length,.072,z0,top,True)
  box('lead',center+v*.071,u,length,.14,z0,z0+.13,True)
 frame=mat if pat.wall=='timber' else 'timber' if pat.wall=='slate' else 'ivory'
 surround=frame if pat.wall!='stone' else 'trim'
 for q in units:
  x=q['x'];z=q['sill'];w=q['w'];h0=q['h']
  a=start+u*x+v*offset
  gap=min((abs(other['x']-x)-w for other in units if other['level']==q['level'] and other is not q),default=1.)
  jamb=.14 if gap>.40 else min(.132,(gap-.02)/2)
  sash(a,u,z,w,h0,frame,surround,*pat.panes,paint if q['shutter'] else None,pat.name=='poulard' and q['level']>0,jamb)
  if q['transom']:sash(a,u,z+h0+.31,w,.33,frame,surround,1,1,jamb=jamb)
  q['center']=[float(s) for s in a]
  q['roof']=min(height(x-w/2-.19),height(x+w/2+.19))
 # Align roof openings with the centre of the corresponding window group.
 for b in run:
  if not b['dormer']:continue
  candidates=[q for q in units if q['level']==0 and abs((V(q['center'])-b['center'])@u)<b['width']*.5]
  if not candidates:continue
  c=start+u*np.mean([q['x'] for q in candidates])
  t=roof(c)
  gable(c-v*.69,v,1.76,1.31,t+1.5,.64,'granite','slate',t-.13)
  sash(c+v*.202,u,t+.20,.78,1.11,frame,'trim',2,2)
  info.setdefault('dormers',[]).append([float(s) for s in c])
 if run[0]['j']==0:
  f=start+v*.18+u*.07
  ring('grey',f,.057,run[0]['ground']-.22,top,None,8)
  for z in np.arange(run[0]['ground']+.44,top,2.37):ring('lead',f,.071,z,z+.067,None,8)

 group=previous

def shop(c,u,y,width,paint):
 v=rot(u);idx=len(signs);c=c+v*.09
 if idx%7 in [1,4]:paint='timber'
 if idx%9==2:paint='sage'
 if idx in [14,15,16,31,32,33,59,80]:paint='wine'
 if idx in [18,72,77]:paint='pine'
 if idx in [57,58]:paint='navy'
 if idx in [27,28,40,66]:paint='timber'
 top=2.98+(.18,-.07,.05,0,.11)[idx%5]
 if idx in [31,32]:
  q=c+v*.133
  sash(c,u,y+.63,1.27,1.68,'wine','trim',4,5)
  for r in range(-2,3):box('lead',q+v*.107+u*r*.255,u,.035,.05,y+.43,y+2.46)
  for z in [.72,1.46,2.21]:box('lead',q+v*.111,u,1.55,.044,y+z,y+z+.042)
  if idx==32:
   plaque(32,q+v*.07-u*.98,u,y+2.71,1.37,.57)
   bracket(32,q-u*1.43,u,y+.12)
   lightbox(q-u*1.2,u,y+1.07,.8,.81,'wine')
  else:lightbox(q+u*1.21,u,y+1.03,.81,.85,'wine')
  signs.append([*q.tolist(),y+2.72,*u.tolist(),width-.22])
  return
 box(paint,c,u,width,.21,y-.39,y+top)
 box('lead',c+v*.05,u,width+.09,.4,y+top,y+top+.1,True)
 q=c+v*.133
 door=q-u*(width/2-.64)
 box('timber',door,u,.88,.07,y,y+2.41)
 box('glass',door+v*.05,u,.64,.05,y+.72,y+2.24)
 box('gold',door+v*.15+u*.354,u,.04,.065,y+.85,y+1.2)
 box('trim',door+v*.07,u,1.09,.49,y-.24,y+.085)
 for off in [-.28,.28]:
  box(paint,door+v*.066+u*off,u,.05,.07,y+.7,y+2.3)
 for dy in [.7,1.76,2.26]:box(paint,door+.072*v,u,.64,.083,y+dy,y+dy+.06)
 box('pane',q+u*.5,u,width-1.46,.07,y+.52,y+2.41)
 a=q+u*.5+v*.041
 f=a-u*(width-1.46)/2;g=a+u*(width-1.46)/2
 display_ids.append(idx)
 face('display',[P(f,y+.52),P(g,y+.52),P(g,y+2.41),P(f,y+2.41)],[(0,0),(1,0),(1,1),(0,1)])
 if idx in (14,15,16,40,57,58,59,27,28):
  for k in range(1,5):
   box(paint,q+v*.071+u*.5,u,width-1.39,.066,y+.52+k*.368,y+.559+k*.368)
  for k in range(1,4):
   box(paint,door+v*.092,u,.68,.046,y+.73+k*.38,y+.767+k*.38)
  box(paint,door+v*.092,u,.04,.045,y+.71,y+2.24)
 panes=5 if idx in [40,57,58,59] else [2,4,3,1,2][idx%5]
 for j in range(1,panes):
  box(paint,q+v*.06+u*(.5+(width-1.46)*(j/panes-.5)),u,.055,.06,y+.52,y+2.41)
 for k in [.51,1.86,2.38]:box(paint,q+v*.05+u*.5,u,width-1.38,.08,y+k,y+k+.085)
 for side in [-1,1]:
  box(paint,q+u*(width/2-.09)*side,u,.21,.15,y-.2,y+top)
  box('gold' if idx%3==0 else 'timber',q+v*.025,u,width-.16,.06,y+(top+2.44)/2+.202*side,y+(top+2.44)/2+.218*side)
 signs.append([*q.tolist(),y+(top+2.44)/2,*u.tolist(),width-.22])
 # Postcards on tiered shop racks
 if idx%5 in [0,2] and idx not in (15,27,57):
  a=q+v*.28+u*(width*.5-.49)
  box('timber',a,u,.68,.23,y-.06,y+1.61)
  for row in range(6):
   y0=y+.21+row*.23
   box('lead',a+v*.165,u,.695,.18,y0,y0+.026)
   for k in [-1,0,1]:
    m=a+v*.14+u*k*.212
    box('ivory',m,u,.197,.042,y0+.03,y0+.18)
    # illustrated sunset postcards
    mat=['marine','sage','clay','grey','navy'][(idx+k+row*3)%5]
    panel(mat,m+v*.024-u*.088,m+v*.024+u*.088,y0+.05,y0+.165)
    face('gold',[P(m+v*.027-u*.067,y0+.062),P(m+v*.027,y0+.154),P(m+v*.027+u*.071,y0+.062)])
 if idx in (14,15,16):
  canopy(q+v*.04,u,width-.24,y,'crimson',15)
  if idx==15:bracket(15,q-u*(width/2-.022)+v*.102,u,y+.77)
  if idx in (14,16):
   box('wine',q+u*.49+v*.212,u,width-1.387,.22,y+.49,y+.69,True)
   for k in range(15):
    f=q+u*(.49+(k-7)*.118)+v*.284
    ring('pine',f,.091,y+.51-.102*(k%3),y+.77,.073,6)
  return
 if idx in by_id:
  plaque(idx,q+v*.108,u,y+(top+2.44)/2,width-.4,.374,1 if idx==40 else 0)
  anchor=(width/2-.19)*(-1 if idx in [18,40,72] else 1)
  bracket(idx,q-u*anchor,u,y+.08)
  if idx==40:
   for i in [-1,1]:
    f=q+u*i*(width/2-.084)
    box('lead',f+v*.17,u,.038,.346,y+3.41,y+3.46)
    box('light',f+v*.32,u,.13,.142,y+3.2,y+3.43)
    ring('lead',f+v*.32,.129,y+3.41,y+3.51,.031,4)
    for j in [-1,1]:box('lead',f+v*.392+u*.057*j,u,.018,.019,y+3.19,y+3.42)
    box('lead',f+v*.32,u,.163,.174,y+3.177,y+3.202)

  if idx==40:plaque(40,q+v*.076,u,y+3.696,width-.44,.49)
  if idx==57:lightbox(q+u*(width*.5-.18)+v*.13,u,y+1.14,.48,.64,'lead')
  return
 if idx in [27,58,59]:
  if idx==27:plaque(28,q+v*.109,u,y+2.71,width-.4,.39,1)
  elif idx==58:plaque(57,q+v*.11,u,y+2.71,width-.4,.38,1)
  return
 if idx%7 in [1,5] and idx!=33:
  style='wine' if idx%3 else 'pine'
  edge=q+v*.95
  face(style,[P(q-u*width*.49,y+top),P(q+u*width*.49,y+top),P(edge+u*width*.49,y+2.56),P(edge-u*width*.49,y+2.56)])
  panel(style,edge-u*width*.49,edge+u*width*.49,y+2.37,y+2.57)
  panel('ivory',edge+v*.015-u*width*.49,edge+v*.015+u*width*.49,y+2.39,y+2.414)
 if idx%5 in [1,2]:
  f=q+v*.38-u*(width/2-.16)
  box('lead',f-v*.14,u,.052,.49,y+2.83,y+2.91)
  for l in [2.23,2.65]:box('lead',f,u,.32,.32,y+l,y+l+.063,True)
  ring('lead',f,.255,y+2.705,y+2.9,.044,4)
  box('light',f,u,.245,.245,y+2.27,y+2.68)
  for j in [-1,1]:
   for k in [-1,1]:box('lead',f+v*j*.122+u*k*.122,u,.024,.024,y+2.26,y+2.68)
def house(i,poly,prop):
 pts=V(poly.exterior.coords)[:,:2]
 ctr=V(poly.centroid.coords[0])[:2]
 x0,z0,x1,z1=poly.bounds
 z,x=np.mgrid[z0:z1:.5,x0:x1:.5]
 mask=sh.contains_xy(poly,x,z)
 data=sample(mns,x[mask],z[mask])
 if len(data)<5:return
 # Robust gable fit to measured roof heights
 coords=V(poly.minimum_rotated_rectangle.exterior.coords)
 axes=np.diff(coords,axis=0)
 U=unit(axes[np.argmax(np.linalg.norm(axes,axis=1))])
 best=-1e5
 for u in (U,rot(U)):
  v=rot(u);l,r=min(pts@v),max(pts@v)
  if r-l>20 and u is not U:continue
  d=V([x[mask],z[mask]]).T@v
  for rel in [.39,.5,.61]:
   mid=l+(r-l)*rel
   for slope in [.45,.68,.89,1.08,1.28]:
    peaks=data+slope*abs(d-mid)
    peak=np.median(peaks);res=abs(peaks-peak)
    score=np.mean(res<.54)-.07*np.median(res)-.032*abs(slope-.82)+.07*(u is U)
    if score>best:
     best=score;params=(u,v,mid,slope,peak,l,r)
 u,v,mid,slope,peak,l,r=params
 if prop['altitude_maximale_toit'] and abs(peak-prop['altitude_maximale_toit'])>3:peak=prop['altitude_maximale_toit']
 if i==42:peak=37
 if i==31:peak=16.5
 if i in [33,101,79,78,53]:peak=86
 eave=peak-min(6.6,slope*(r-l)*.54)
 def roof(a):
  if i==18:return min(peak,21.17+max(0,(a[0]-23.6)*.255+109-a[1])*1.02)
  return max(eave,peak-slope*abs(a@v-mid))
 material='plaster' if poly.area<150 and rand()<.13 and i!=10 else choice(['blocks','blocks','granite'])
 paint=choice(['pine','sage','marine','grey'])
 storefront=choice(['wine','pine','navy','navy','wine'])
 for a,b in segments(poly):
  length=hypot(*(a-b));axis=unit(b-a);out=rot(axis)
  if length<.02:continue
  wall=[P(a,1),P(b,1),P(b,roof(b))]
  if (a@v-mid)*(b@v-mid)<0:
   cross=a+(b-a)*(mid-a@v)/((b-a)@v);wall.append(P(cross,peak))
  wall.append(P(a,roof(a)))
  face(material,wall)
  if abs((b-a)@v)<.38*length:beam('lead',a,b,.28,min(roof(a),roof(b))-.16,min(roof(a),roof(b))+.035)
  if length<1.62:continue
  count=max(1,round(length/3.35));width=length/count
  start,end=a,b
  bays=[]
  for j in range(count):
   c=start+(j+.5)/count*(end-start)
   probe=c+out*.78
   d,idx=tree.query(probe)
   front=d<3.8 and idx>entry and np.dot(out,p[idx]-c)>.15
   if not front and sample(mns,*probe)>roof(c)-1.1:continue
   ground=h[idx] if front else max(float(sample(mnt,*probe)),eave-15)
   limit=min(roof(c),roof(c+axis*.56),roof(c-axis*.56))-.25
   if i==42 or i in [33,101,79]:
    for y in np.arange(limit-5,max(ground,limit-19),-6):gothic(c,axis,y,1.45,4.5)
    continue
   retail=front and width>2.35 and limit>ground+3.02 and c[1]>-22 and 1167<idx<1776
   shop_id=len(signs) if retail and j%7 not in [1,4] else None
   if shop_id is not None:shop(c,axis,ground,width-.06,storefront)
   elif retail:
    box('timber',c+out*.04,axis,1.37,.16,ground-.4,ground+2.45)
    for k in (-1,1):box('trim',c+axis*k*.78,axis,.21,.39,ground-.37,ground+2.45)
    box('trim',c,axis,1.91,.39,ground+2.45,ground+2.67)
    arc(c+out*.109,axis,ground+2.32,.7,.36,.14,'trim','timber')
    for k in [-1,1]:box('lead',c+out*.16+axis*k*.42,axis,.074,.07,ground+.12,ground+2.29)
    for k in [.37,1.96]:box('lead',c+out*.154,axis,1.33,.084,ground+k,ground+k+.069)
    box('gold',c+out*.235,axis,.084,.107,ground+1.05,ground+1.167)
   if retail and i==18 and count==5 and j in (1,4):
    canopy(c+out*.206,axis,width-.48,ground,'crimson',15)
   if retail and i==25 and j==1:
    lightbox(c+axis*1.29+out*.19,axis,ground+1.08,.74,.82,'wine')
   if front and documented(i,idx,j,count,c,axis,width,ground,limit,retail):continue
   framed=front and (i in [43,44,45,62,83,84,85,86,70,94,25,30,20,91,68,50,4,73] or 1355<idx<1395)
   if retail:
    # Keep the original random stream for the other buildings and vegetation.
    # No random draw determines the inferred window axes, rows or shutters.
    prior_pair=(i==20 and idx==1389) or (i==84 and count==3 and axis[0]>.7) or (i==86 and count==2 and axis[0]>.4)
    dormer=False
    if not prior_pair:
     for _ in np.arange(ground+3.72,limit-1.57,2.83):
      if width>2.52:rand()
      choice(range(4))
     dormer=width>2.85 and abs(axis@u)>.94 and rand()<.49
    wall='timber' if framed else 'slate' if i%4==1 else 'stone'
    bays.append(dict(center=c,ground=float(ground),limit=float(limit),width=width,j=j,wall=wall,
                     shop=shop_id,idx=idx,dormer=dormer))
    continue
   if front and limit>ground+4.35:
    if framed:
     timber=['pine','wine','timber','marine'][i%4]
     panel('plaster',c+out*.013-axis*width*.5,c+out*.013+axis*width*.5,ground+3.08,limit)
     for k in [-.48,-.28,.28,.48]:
      box(timber,c+out*.05+axis*k*width,axis,.128,.162,ground+3.04,limit+.03)
     for l in np.arange(ground+3.12,limit,2.83):
      box(timber,c+out*.066,axis,width,.226,l,l+.164)
      for side in [-1,1]:
       a=c+out*.143+axis*width*side*.46;b=a-axis*side*.19*width
       face(timber,[P(a,l+.12),P(a,l+.35),P(b,min(limit,l+1.78)),P(b,min(limit,l+1.55))])
    elif i%4==1:
     panel('slate',c+out*.013-axis*width*.5,c+out*.013+axis*width*.5,ground+3.08,limit)
    if j==0:
     f=c+out*.18-axis*(width/2-.1)
     ring('grey',f,.057,ground-.22,limit,None,8)
     for q0 in np.arange(ground+.44,limit,2.37):ring('lead',f,.071,q0,q0+.067,None,8)
   for y in np.arange(ground+(.74 if not retail else 3.72),limit-1.57,2.83):
    window(c+out*(.09 if framed else .01),axis,y,paint,width>2.52 and rand()<.49 and not framed)
    if front and y-ground<5 and (i+j)%4==0:
     a=c+out*.39
     box('clay',a,axis,1.22,.285,y-.17,y+.074)
     for s0 in range(7):
      b0=a+axis*(s0-3)*.154
      ring('grass',b0,.163,y+.062,y+.206,.124,6)
      ring('wine' if s0%2 else 'ivory',b0+out*.092,.055,y+.15,y+.237,.038,6)
   if front and width>2.85 and abs(axis@u)>.94 and rand()<.49:
    q=c-out*.67;t=roof(c)
    gable(q,axis,1.37,1.63,t+1.48,.92,'granite','slate',t-.14)
    panel('glass',q+out*.85-axis*.4,q+out*.85+axis*.4,t+.2,t+1.29)
    box('ivory',q+out*.87,axis,.05,.05,t+.19,t+1.3)
  for run in runs(bays):infer_elevation(i,run,axis,roof,paint)
 # Split both slopes at the ridge, then triangulate non-convex roofs.
 for side in [-1,1]:
  q=ctr+v*(mid-ctr@v)
  half=Polygon([q-u*150,q+u*150,q+u*150+v*side*150,q-u*150+v*side*150])
  for part in pieces(poly.buffer(.135,join_style=2,mitre_limit=2).intersection(half)):
   for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
    T=V(tri.exterior.coords)[:3]
    face('slate',[P(a,roof(a)) for a in T],[(a@u,-abs(a@v-mid)*1.33) for a in T])
 if poly.area>33:
  a=ctr+u*(.29*(max(pts@u)-min(pts@u)))
  if not poly.contains(Point(a)):a=V(poly.representative_point().coords[0])
  t=roof(a)+1.78
  box('granite',a,u,.94,.69,t-3.5,t)
  box('trim',a,u,1.09,.84,t,t+.18)
  for s in [-1,1]:ring('clay',a+u*s*.25,.14,t+.12,t+.62,None,8)
for i,g,prop in B:
 if i in (0,43,60,97,13,35,37,38,39,55,56,81,106,54,32):continue
 for poly in pieces(sh.make_valid(force_2d(g)).difference(cut).simplify(.11)):
  if poly.area>3:house(i,poly,prop)
tower([98,-5],2.8,38,6,24)
box('granite',V([102,-4]),X,5.1,5.1,22,38.8)
gable(V([102,-4]),X,5.4,5.4,38.8,3.2)
for u0 in [X,-X,Z,-Z]:gothic(V([102,-4])+rot(u0)*2.56,u0,34,1.63,3.8)
tower([-124,-56],.83,17.3,1.2,13)
print('shops',len(signs))
with open('data/window-layouts.json','w') as f:
 json.dump(estimates,f,ensure_ascii=False,indent=1)
print('estimated',sum(len(r['openings']) for r in estimates),'on',sum(bool(r['openings']) for r in estimates),'walls')
for record in stores:
 ix=record['id']
 assert np.linalg.norm(p[record['point']]-signs[ix][:2])<4.5,record
# Abbey complex
group='05 | Abbatiale'
U=unit(V([1,-.218]));N=rot(U)
def xy(a,b):return V([3,1])+U*a+N*b
def nave(c,u,l,d,base,eave,rise,n,both=True):
 v=rot(u)
 gable(c,u,l,d,eave,rise,'granite','slate',base)
 for s in ([-1,1] if both else [1]):
  o=c+v*d*.5*s
  beam('trim',o-u*l/2,o+u*l/2,.5,eave-.45,eave)
  for j in range(n+1):
   q=o+u*l*(j/n-.5)
   box('granite',q,u,.97,2,base,eave+.4)
   box('trim',q,u,1.13,2.19,eave-.4,eave+.06)
   if j<n:
    pos=q+u*l/(2*n)
    for h0 in np.arange(eave-9,max(base,eave-36),-10):
     gothic(pos,u*s,h0,min(2.32,l/n*.53),7.7)
nave(xy(-14,0),U,30,12,76,99,6.2,6)
nave(xy(0,1),N,36,11.6,62,97,6.5,6)
nave(xy(13,0),U,19,13,69,100,6.3,5)
for s in (-1,1):
 nave(xy(-16,9*s),U,25,6,66,90,3,6)
 for j in range(6):
  c=xy(-28+4.7*j,s*12)
  box('granite',c,U,1,1.6,60,93)
  ring('trim',c,.91,93,97,0,4)
  for a in [U,-U]:
   f=c+a*.36
   face('trim',[P(f,91),P(f-N*6*s,97),P(f-N*6*s,98.4),P(f,92.5)])
for j in range(9):
 a=pi*(j/8-.5);d=U*cos(a)+N*sin(a)
 c=xy(20,0)+d*11
 ring('granite',c,2.96,61,88.9,None,10)
 ring('slate',c,3.17,88.9,92,0,10)
 gothic(c+d*2.96,-rot(d),80,1.49,6.8)
 f=c+d*2.37
 box('granite',f,d,1.64,1.16,60,93)
 ring('trim',f,.94,93,100,0,4)
 q0=c-d*2.63
 box('granite',q0,d,1.3,1.19,86,101)
 for y0 in [95,99,101]:box('trim',q0,d,1.51,1.47,y0,y0+.28)
 ring('trim',q0,1.01,101,106.3,0,4)
 for side in [-1,1]:
  q=f+rot(d)*.44
  face('trim',[P(q,91),P(q,93),P(q-d*7,99.8),P(q-d*7,98.4)])
ring('granite',xy(19,0),6.6,65,100,None,16)
ring('slate',xy(19,0),7,100,106.5,0,16)
for a in np.arange(-1.27,1.56,.43):
 d=U*cos(a)+N*sin(a);gothic(xy(19,0)+d*6.62,-rot(d),90,1.85,8.4)
# West front, terrace, Merveille and cloister
c=xy(-29,0)
for j in [-1,0,1]:
 f=c+N*j*4-U*.17
 panel('timber',f-N*1.46,f+N*1.46,80,84.35)
 arc(f,N,84.35,1.46,1.65,.26,'trim','timber')
 for k in [-1,1]:
  box('trim',f+N*1.6*k,N,.29,.56,80,84.35)
  for dy in [80.6,82.9,83.8]:
   box('lead',f+N*.91*k-U*.07,N,1.13,.12,dy,dy+.094)
  ring('gold',f+N*.26*k-U*.18,.092,81.4,81.62,None,8)
 for k in range(-7,8):box('lead',f+N*k*.193-U*.015,N,.013,.044,80,84.38)
 box('trim',f-U*.21,N,3.56,.81,80,80.16)
 gothic(f,N,89,2.46,8)
for h1 in [87,98]:beam('trim',c-N*6,c+N*6,.95,h1,h1+.61)
box('granite',xy(-43,0),U,28,28,36,79.78)
box('street',xy(-43,0),U,28,28,79.76,80.01)
for j in [-1,1]:box('trim',xy(-43,j*14),U,28,.71,79.66,81)
box('trim',xy(-57,0),U,.8,28,79.66,81)
L=unit(V([1,-.095]))
nave(V([20,-33]),L,38,12,31,88,6.5,9)
nave(V([22,-21]),L,42,9,55,85,4,10)
nave(V([42,-27]),rot(L),24,9,41,78,5,5)
box('granite',V([-12,-24]),L,29,21,35,79)
box('grass',V([-12,-24]),L,21,13,79,79.1)
for s in [-1,1]:
 for a,d,l in [(L,8,26),(rot(L),12.5,19)]:
  c=V([-12,-24])+rot(a)*s*d
  gable(c,a,l,4.8,82.6,1.73)
  for j in np.arange(-l/2,l/2,.97):
   q=c+a*j-rot(a)*s*1.88
   ring('trim',q,.124,79,82.65,None,8)
   arc(q+a*.485,a,81.75,.47,.64,.14,'trim',None,8)
   box('granite',q+rot(a)*s*3.62,a,.99,.54,48,82.61)
for j in range(9):
 f=V([-24,-33])+L*j*3.2
 box('granite',f,L,1.13,3,29,81)
 for y in [59,69]:gothic(f+L*1.5-rot(L)*1.24,-L,y,1.68,7.6)
group='06 | Saint-Michel'
c=xy(0,0)
box('granite',c,U,11.4,11.4,96,114)
for dy,r in [(103,12),(105,12.3),(112.9,12),(114,12.7)]:
 box('trim',c,U,r,r,dy,dy+.48)
for u in [U,N,-U,-N]:
 v=rot(u)
 for j in [-1,0,1]:gothic(c+v*5.71+u*j*2.63,u,105.6,1.59,6.7)
 for j in [-1,1]:
  f=c+v*5.3+u*j*5.3
  box('trim',f,u,1.37,1.37,99,116)
  ring('lead',f,1.09,116,122,0,8)
 gable(c+v*4.38,u,6,2.66,114.45,5,'lead')
 gothic(c+v*5.82,u,114,1.62,3.89)
ring('lead',c,7.36,114.3,125,2.62,8)
ring('marine',c,2.73,124.4,130.1,2.21,8)
for t in [124.71,126.45,129.93,136,142]:
 ring('trim' if t==124.71 else 'pine',c,2.92-(t-124.71)*.095,t,t+.29,None,8)
ring('marine',c,2.32,129.8,151.5,.27,8)
for j in range(8):
 u=V([cos(pi*j/4),sin(pi*j/4)])
 for k in range(6):
  q=c+u*(2.51-k*.40)
  ring('pine',q,.19,124+k*4.3,126+k*4.3,0,6)
ring('gold',c,.54,151.45,153.96,.21)
ring('gold',c,.78,153.7,156.2,.36)
ring('gold',c,.44,156.1,156.83,.31)
for s in [-1,1]:
 face('gold',[P(c,154.6),P(c+U*2.14*s,158.1),P(c+U*1.55*s,155.3)])
ring('gold',c+U*1.32,.065,153.5,158.15)
# Forest samples from surface model and aerial vegetation
trees=[];im=np.array(Image.open('data/ortho.jpg').convert('RGB'),dtype=float)
buildings=sh.union_all([sh.make_valid(force_2d(g)) for i,g,_ in B]).buffer(1.8)
sh.prepare(buildings)
for x in np.arange(-140,130,2.85):
 for z in np.arange(-113,107,2.85):
  a=x+rand()*2.6;b=z+rand()*2.6;c=Point(a,b)
  y=float(sample(mnt,a,b));height=float(sample(mns,a,b)-y)
  r,g,blue=sample(im,a,b)
  if y<6 or height<2.5 or y>75 or height>28 or buildings.contains(c) or road.distance(c)<3.8 or ramp.distance(c)<3.6:continue
  if not (g>r*.83 and g>blue*.71 and r<125 and (a<-42 or b<-38 or g>r*.97)):continue
  if -64<a<-20 and -15<b<28:continue
  trees.append([round(a,2),round(b,2),round(y,2),round(min(height,15),2)])
for _ in range(1800):
 a=random.uniform(-104,98);b=random.uniform(-92,104);c=Point(a,b)
 y=float(sample(mnt,a,b))
 if y<9 or y>66 or (a>-35 and b<44 and b>-40) or buildings.contains(c) or road.distance(c)<4.2 or ramp.distance(c)<4.2:continue
 if (a<51 and b<0) or (b>0 and y<40 and rand()<.29):trees.append([round(a,2),round(b,2),round(y,2),round(2.1+rand()*4,2)])
for ix in range(1855,2070,3):
 pt=p[ix];v=rot(unit(p[ix+1]-p[ix-1]))
 a=pt-v*(3.1+rand()*1.47)
 trees.append([*a.tolist(),float(h[ix]-.5),1.96+rand()*2.32])
for _ in range(175):
 x=random.uniform(-67,65);z=random.uniform(42,68)
 if not buildings.contains(Point(x,z)):trees.append([x,z,float(sample(mnt,x,z)),2+rand()*5.2])
print('trees',len(trees),'faces',sum(len(f) for v,f,u in mesh.values()))
json.dump(dict(paths=routes,trees=trees,signs=signs,displays=display_ids,outline=[V(force_2d(g).simplify(.6).exterior.coords).round(1).tolist() for _,g,_ in B]),open('public/paths.json','w'),separators=(',',':'))
pickle.dump(dict(mesh),open('.tools/geometry','wb'),protocol=5)
