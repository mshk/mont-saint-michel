from shapely.geometry import shape,Point,LineString,Polygon
from shapely import affinity,force_2d
import json,numpy as np
def features(name):
 for i,f in enumerate(json.load(open(f'data/{name}.json'))['features']):
  g=affinity.scale(affinity.translate(shape(f['geometry']),-367758,-6846812),1,-1,origin=(0,0))
  for part in g.geoms if hasattr(g,'geoms') else [g]:
   yield i,part,f['properties']
B=list(features('batiment'))
R=list(features('troncon_de_route'))
W=list(features('construction_lineaire'))
if __name__=='__main__':
 for i,g,p in R:
  print(i,p.get('nom_1_gauche') or p.get('nom_1_droite') or p['nature'],np.round(np.array(g.coords)[[0,-1]]).astype(int).flatten())
 for i,g,p in B:
  if g.area>180 or p['nature']!='Indifférencié':print(i,p['nature'],np.round(g.bounds).astype(int),p['hauteur'],p['altitude_maximale_toit'])
mnt=np.fromfile('data/mnt','<f').reshape(400,400)
mns=np.fromfile('data/mns','<f').reshape(800,800)
def sample(a,x,z):
 n=len(a)//400
 return a[np.clip(np.floor((z+160)*n).astype(int),0,len(a)-1),np.clip(np.floor((x+200)*n).astype(int),0,len(a)-1)]
