"""Measure the distance to the nearest model face along the shop fly-through."""
import json, pickle
import numpy as np
from scipy.spatial import cKDTree

def dot(a,b):return np.einsum('ij,ij->i',a,b)
def distance(pt,abc):
    a,b,c=abc.transpose((1,0,2))
    n=np.cross(b-a,c-a)
    nn=dot(n,n)
    inside=nn>1e-16
    d2=np.full(len(a),np.inf)
    for start,end in [(a,b),(b,c),(c,a)]:
        e=end-start
        w=pt-start
        inside &= dot(n,np.cross(e,w))>=0
        t=np.clip(dot(w,e)/np.maximum(dot(e,e),1e-16),0.,1.)
        v=w-e*t[:,None]
        d2=np.minimum(d2,dot(v,v))
    return np.sqrt(np.where(inside,dot(n,pt-a)**2/np.maximum(nn,1e-16),d2))

f=np.array(json.load(open('data/flight.json')))[:,[0,2,1]]
a,b,c,d=(np.roll(f,-k,axis=0) for k in [-1,0,1,2])
t=np.arange(3)[None,:,None]/3
a,b,c,d=(v[:,None,:] for v in (a,b,c,d))
track=(b+.5*t*((c-a)+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))).reshape(-1,3)
tree=cKDTree(track[:,:2])
top=np.zeros(len(track))
geo=pickle.load(open('.tools/geometry','rb'))
nearest=np.full(len(track),1.)
for (group,material),(verts,fs,_) in geo.items():
    if not fs:continue
    ids=np.array([(f[0],f[k-1],f[k]) for f in fs for k in range(2,len(f))],dtype=int)
    tri=np.asarray(verts)[ids]
    lo,hi=tri.min(axis=1),tri.max(axis=1)
    use=(hi[:,2]>=6)
    lo,hi,tri=lo[use],hi[use],tri[use]
    lo=lo[:,:2];hi=hi[:,:2]
    pairs=tree.query_ball_point((lo+hi)*.5,np.linalg.norm(hi-lo,axis=1)*.5+1.)
    ij=np.array([(i,j) for i,items in enumerate(pairs) for j in items],dtype=int)
    if not len(ij):continue
    i,j=ij.T
    use=((track[j,:2]>=lo[i]-1.)&(track[j,:2]<=hi[i]+1.)).all(axis=1)
    i,j=i[use],j[use]
    if not len(i):continue
    # Check directly below each frame too. A flight underneath a roof
    # can easily pass a nearest-surface test. Include nearby eaves.
    abc=tri[i]
    a,b,c=abc.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    inside=abs(n[:,2])>1e-10
    r=track[j,:2]
    for start,end in [(a,b),(b,c),(c,a)]:
        e=end[:,:2]-start[:,:2]
        w=r-start[:,:2]
        inside &= (e[:,0]*w[:,1]-e[:,1]*w[:,0])*np.sign(n[:,2])>=0
        u=np.clip(dot(w,e)/np.maximum(dot(e,e),1e-16),0.,1.)
        h=start[:,2]+u*(end[:,2]-start[:,2])
        v=w-e*u[:,None]
        np.maximum.at(top,j,np.where(dot(v,v)<.52**2,h,0))
    z=a[:,2]-dot(n[:,:2],r-a[:,:2])/np.where(inside,n[:,2],1)
    np.maximum.at(top,j,np.where(inside,z,0))
    dist=distance(track[j],tri[i])
    np.minimum.at(nearest,j,dist)
    if dist.min()<.43: print(group,material,dist.min(),j[dist.argmin()]/24,track[j[dist.argmin()]])
print('min mesh clearance (m)',nearest.min(),'at',np.argmin(nearest)/24,'seconds')
assert len(track)==175*24 and nearest.min()>.18

gap=track[:,2]-top
print('Minimum vertical gap',gap.min(),'at',np.argmin(gap)/24)
for start,end in [(20,23),(25,29),(36,41),(50,53)]:
    section=slice(start*24,end*24)
    print('Crossing',start,end,'roof',top[section].max(),'minimum gap',gap[section].min())
    assert gap[section].min()>3
assert gap.min()>0
