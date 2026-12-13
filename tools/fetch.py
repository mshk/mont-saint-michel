import subprocess as sp,concurrent.futures as cf
from pathlib import Path
bounds="367558,6846572,367958,6846972"
def get(job):
 name,url=job
 target=Path('data',name)
 if target.exists() and target.stat().st_size>1500:return
 sp.run(['curl','--retry','2','--max-time','100','-fsSL','https://data.geopf.fr/'+url,'-o',str(target)])
 if target.exists():print(name,target.stat().st_size,target.read_bytes()[:110],flush=True)
jobs=[(layer+'.json',f'wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:{layer}&SRSNAME=EPSG:2154&BBOX={bounds},EPSG:2154&OUTPUTFORMAT=application/json') for layer in ('batiment','construction_lineaire','troncon_de_route')]
for name,layer,size in [('mnt','IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93',400),('mns','IGNF_LIDAR-HD_MNS_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93',800),('ortho.jpg','ORTHOIMAGERY.ORTHOPHOTOS',2000)]:
 fmt='image/jpeg' if name.endswith('jpg') else 'image/x-bil;bits=32'
 jobs.append((name,f'wms-r?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={layer}&STYLES=&CRS=EPSG:2154&BBOX={bounds}&WIDTH={size}&HEIGHT={size}&FORMAT={fmt.replace(";","%3B").replace("=","%3D")}'))
with cf.ThreadPoolExecutor(6) as pool:list(pool.map(get,jobs))
