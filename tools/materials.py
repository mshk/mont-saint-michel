import subprocess as sp,concurrent.futures as cf,json
from pathlib import Path
sources=dict(clouds='kloofendal_48d_partly_cloudy_puresky',ashlar='granite_wall',paver='rectangular_paving',cliff='rock_face_03',sand='damp_beach_sand_02',lime='concrete_floor_02',granite='medieval_wall_02',blocks='medieval_blocks_06',street='cobblestone_floor_08',slate='roof_slates_02',timber='medieval_wood',sky='qwantani_late_afternoon_puresky',dusk='qwantani_sunset_puresky')
def download(url):
 return sp.check_output(['curl','--max-time','95','-fsSL','--retry','2',url])
def asset(pair):
 key,name=pair
 if Path(f"public/{key}.jpg").exists():return
 meta=json.loads(download('https://api.polyhaven.com/files/'+name))
 if 'tonemapped' in meta:
  dest=f'.tools/{key}.jpg'
  Path(dest).write_bytes(download(meta['tonemapped']['url']))
  sp.run(['sips','-Z','4096',dest,'--out',f'public/{key}.jpg'])
 else:
  for label,suffix in [('Diffuse',''),('nor_gl','-n')]:
   if label not in meta:print(key,meta.keys());continue
   url=meta[label]['1k']['jpg']['url']
   Path(f'public/{key}{suffix}.jpg').write_bytes(download(url))
   print(key,url,flush=True)
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(asset,sources.items()))
Path('public/credits.json').write_text(json.dumps({'IGN':'BD TOPO, LiDAR HD, BD ORTHO / Licence Ouverte 2.0 / 2026-12-13 / https://data.geopf.fr','Poly Haven CC0':{k:'https://polyhaven.com/a/'+v for k,v in sources.items()}},indent=2))
