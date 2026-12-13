import pickle,numpy as np,json
from scipy.spatial import cKDTree
from collections import Counter
m=pickle.load(open('.tools/geometry','rb'))
failed=False
for path in json.load(open('public/paths.json'))['paths']:
 p=np.asarray(path)
 print('checking',len(p))
 for (group,material),(v,fs,_) in m.items():
  if group.startswith('02'):continue
  vs=np.array(v)
  faces=np.array([f for f in fs if len(f)==4])
  if len(faces)==0:continue
  f=vs[faces];b=f.min(1);t=f.max(1)
  candidates=np.where((t[:,2]>7)&(b[:,2]<53)&(t[:,2]-b[:,2]>.2))[0]
  f=f[candidates];b=b[candidates];t=t[candidates]
  if not len(f):continue
  tree=cKDTree(p[:,:2])
  d=np.linalg.norm((t-b)[:,:2],axis=1)/2
  a=tree.query_ball_point(((t+b)/2)[:,:2],d+1.06)
  pairs=np.array([(j,k) for j,r in enumerate(a) for k in r],int)
  if not len(pairs):continue
  j,k=pairs.T
  offsets=p[k,:2]-f[j,0,:2];ab=f[j,1,:2]-f[j,0,:2]
  nearest=(np.sum(offsets*ab,1)/np.maximum(.0000001,np.sum(ab**2,1))).clip(0,1)
  dist=np.linalg.norm(offsets-nearest[:,None]*ab,axis=1)
  margin=.79-.31*np.maximum(0,1-np.minimum(abs(k-1310),abs(k-1662))/18)
  mask=(dist<margin+.13)&(p[k,2]+1.65>b[j,2])&(p[k,2]+1.65<t[j,2])
  if np.any(mask):failed=True;print(group,material,len(k[mask]),np.unique(k[mask])[:40],f[j[mask][0]].round(1).tolist())

if failed:raise ValueError("insufficient lateral camera clearance")
