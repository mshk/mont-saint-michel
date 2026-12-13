"""Run with Blender's bpy 4.5 from the project directory."""
import bpy,os,pickle,math,numpy as np
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Le Mont-Saint-Michel • Normandie'
scene.unit_settings.system='METRIC'
mesh=pickle.load(open('.tools/geometry','rb'))
colors=dict(enseignes='ffffff',mulberry='794853',crimson='b01b36',ashlar='9b8873',paver='ada798',lime='aaa59d',asphalt='655f58',seam='312822',display='ffffff',granite='938777',blocks='91887a',terrain='64654c',timber='6c4d32',street='999488',slate='374354',dark='192027',trim='beb09b',lead='384354',plaster='d9ceb8',light='ffbf65',glass='344454',pane='52392c',ivory='eee1c8',pine='194434',sage='647567',marine='475f74',grey='6d767a',wine='702228',navy='173145',gold='ffc365',clay='924a2f',grass='63733d')
tiles=dict(lime=3.6,paver=3.6,ashlar=4.5,granite=4.6,blocks=2.43,timber=3.5,street=2.06,slate=3.2,terrain=1)
materials={}
for key,col in colors.items():
 m=bpy.data.materials.new(key);materials[key]=m
 rgb=tuple((int(col[k:k+2],16)/255)**2.2 for k in [0,2,4])+(1,)
 m.diffuse_color=rgb;m.use_nodes=True
 nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.83
 bs.inputs['Base Color'].default_value=rgb
 if key in tiles:
  tx=nodes.new('ShaderNodeTexImage');tx.location=(-460,280)
  tx.image=bpy.data.images.load(os.path.abspath('public/'+key+'.jpg' if key!='terrain' else 'data/ortho.jpg'));tx.image.pack()
  links.new(tx.outputs[0],bs.inputs['Base Color'])
 if key=='enseignes':
  tx=nodes.new('ShaderNodeTexImage');tx.location=(-440,270)
  tx.image=bpy.data.images.load(os.path.abspath('data/enseignes.png'));tx.image.pack()
  links.new(tx.outputs[0],bs.inputs['Base Color']);links.new(tx.outputs[1],bs.inputs['Alpha'])
  m.use_backface_culling=True
 if key=='gold':bs.inputs['Metallic'].default_value=.48
# Estimate sky visibility at each architectural vertex, using the surface model.
mns=np.fromfile('data/mns','<f').reshape(800,800)
def occlusion(a):
 x,y,h=a.T
 occ=np.zeros_like(x)
 for angle in np.arange(0,6.28,.7854):
  ob=np.zeros_like(x)
  for r in [2.5,6,14,30]:
   i=np.clip(((x+200+r*math.cos(angle))*2).astype(int),0,799)
   j=np.clip(((y+160+r*math.sin(angle))*2).astype(int),0,799)
   ob=np.maximum(ob,np.minimum(1,(mns[j,i]-h-.5)/r))
  occ+=ob
 return np.clip(1.14-occ*.066,.62,1)
for (group,key),(verts,faces,uv) in mesh.items():
 collection=bpy.data.collections.get(group)
 if not collection:
  collection=bpy.data.collections.new(group);scene.collection.children.link(collection)
 name=group.split(' | ')[-1]+' · '+key
 me=bpy.data.meshes.new(name)
 a=np.array(verts,np.float32)
 indices=np.fromiter((v for f in faces for v in f),np.int32)
 starts=np.cumsum([0]+[len(f) for f in faces[:-1]],dtype=np.int32)
 coords=a.copy();coords[:,1]*=-1
 me.vertices.add(len(a));me.vertices.foreach_set('co',coords.ravel())
 me.loops.add(len(indices));me.loops.foreach_set('vertex_index',indices)
 me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',starts)
 me.update(calc_edges=True)
 layer=me.uv_layers.new(name='UVMap')
 layer.data.foreach_set('uv',(np.array(uv,dtype=np.float32)[indices]/tiles.get(key,2.65 if key=="trim" else 1)).ravel())
 if key=='terrain':me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
 else:
  layer=me.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
  oc=occlusion(a)
  layer.data.foreach_set('color',np.column_stack((oc,oc,oc,np.ones_like(oc))).ravel())
  me.color_attributes.active_color=layer
 me.materials.append(materials[key]);me.update()
 obj=bpy.data.objects.new(name,me);collection.objects.link(obj)
print('Blender',bpy.app.version_string,'meshes',len(scene.objects),flush=True)
bpy.ops.object.light_add(type='SUN',location=(210,-250,200))
sun=bpy.context.object;sun.data.energy=3.4;sun.data.angle=.07;sun.data.color=(1,.82,.63)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(264,-445,54))
cam=bpy.context.object;cam.data.lens=52
cam.rotation_euler=(Vector((0,0,65))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
scene.world=bpy.data.worlds.new('La baie');scene.world.color=(.42,.53,.68)
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.clip_end=3500;space.region_3d.view_distance=380;space.region_3d.view_location=(0,0,61)
   space.region_3d.view_rotation=cam.rotation_euler.to_quaternion();space.shading.color_type='TEXTURE'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.export_scene.gltf(filepath=os.path.abspath('.tools/build/mont.glb'),export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_image_format='AUTO',export_cameras=False,export_lights=False)
# Editable camera tracks and bay for Blender. The player animates its own water and trees.
import json
data=json.load(open('public/paths.json'))
scene['Shop locations']='© OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright'
scene['Shop directory']=' • '.join(r['name'] for r in json.load(open('data/shops.json')))
scene.render.fps=24
scene.render.resolution_x=1920;scene.render.resolution_y=1080
scene.render.engine='CYCLES';scene.cycles.samples=24
cam.name='01 · La Baie'
cam.location=(299,-363,70)
cam.data.lens=38;cam.data.clip_end=6500
cam.rotation_euler=(Vector((0,0,55))-cam.location).to_track_quat('-Z','Y').to_euler()
def marker(camera,k):
 m=scene.timeline_markers.new(camera.name,frame=k);m.camera=camera
marker(cam,1)
def tour_camera(name,pts,first):
 bpy.ops.object.camera_add()
 camera=bpy.context.object;camera.name=name;camera.data.lens=17.2;camera.data.clip_start=.06;camera.data.clip_end=6500
 camera.rotation_mode='QUATERNION';last=None
 marker(camera,first)
 a=np.array(pts)[:,[0,1,2]]
 a[:,1]*=-1;a[:,2]+=1.655
 smooth=np.pad(a[:,2],(2,2),mode='edge')
 a[:,2]=np.convolve(smooth,[.1,.2,.4,.2,.1],mode='valid')
 for i,p in enumerate(a):
  camera.location=p;d=a[min(len(a)-1,i+10)]-a[max(0,i-4)];d[2]*=.69
  q=Vector(d).to_track_quat('-Z','Y')
  if last is not None and q.dot(last)<0:q.negate()
  last=q.copy();camera.rotation_quaternion=q
  camera.keyframe_insert(data_path='location',frame=first+3*i)
  camera.keyframe_insert(data_path='rotation_quaternion',frame=first+3*i)
 return first+len(a)*3+24
k=tour_camera('02 · La passerelle → Grand Degré',data['paths'][0][655:],97)
bpy.ops.object.camera_add(location=(-46,-10,81.68))
west=bpy.context.object;west.name='03 · Terrasse de l’Ouest';west.data.lens=18;west.data.clip_end=6500
west.rotation_euler=(Vector((-25,0,90))-west.location).to_track_quat('-Z','Y').to_euler()
marker(west,k)
scene.frame_end=tour_camera('04 · Les remparts',data['paths'][1][71:],k+96)
# Same periodic Catmull-Rom track as the interactive Three.js camera.
shots=np.array(json.load(open('data/flight.json')),float)
def flyby(t):
 i=int(t*8)%len(shots);r=t*8%1
 a,b,c,d=(shots[(i+j)%len(shots)] for j in (-1,0,1,2))
 return b+.5*r*((c-a)+r*(2*a-5*b+4*c-d+r*(3*(b-c)+d-a)))
def drone_track(first):
 bpy.ops.object.camera_add()
 camera=bpy.context.object;camera.name='05 · Survol de la baie'
 camera.rotation_mode='QUATERNION';last=None
 camera.data.sensor_fit='VERTICAL';camera.data.sensor_height=24
 camera.data.clip_end=6500;camera.data.clip_start=.1
 marker(camera,first)
 count=len(shots)*scene.render.fps//8
 for i in range(0,count+1,3):
  x,y,z,tx,ty,tz,fov=flyby(i/scene.render.fps)
  camera.location=(x,-z,y)
  q=Vector((tx-x,z-tz,ty-y)).to_track_quat('-Z','Y')
  if last is not None and q.dot(last)<0:q.negate()
  last=q.copy();camera.rotation_quaternion=q
  camera.data.lens=12/math.tan(math.radians(fov)*.5)
  camera.data.keyframe_insert(data_path='lens',frame=first+i)
  camera.keyframe_insert(data_path='location',frame=first+i)
  camera.keyframe_insert(data_path='rotation_quaternion',frame=first+i)
 for owner in (camera,camera.data):
  for curve in owner.animation_data.action.fcurves:
   for key in curve.keyframe_points:key.interpolation='LINEAR'
 strip=scene.sequence_editor_create().strips.new_sound('Lumière sur la baie – Valse',os.path.abspath('Lumiere-sur-la-baie.wav'),1,first)
 strip.volume=.49
 strip.sound.pack()
 reprise=scene.sequence_editor_create().strips.new_sound('Lumière sur la baie – Valse · II',os.path.abspath('Lumiere-sur-la-baie.wav'),1,first+96*scene.render.fps)
 reprise.sound=strip.sound
 reprise.frame_final_end=first+count
 # Fade only the end of the finite Blender render. Keep the waltz at 105 BPM.
 reprise.volume=.49
 reprise.keyframe_insert(data_path='volume',frame=first+count-1-scene.render.fps)
 reprise.volume=0.
 reprise.keyframe_insert(data_path='volume',frame=first+count-1)
 return first+count-1
scene.frame_end=drone_track(scene.frame_end+1)
scene['Author']='@mshk · https://x.com/mshk'
scene['Credit']='Codex Astra 6.3'
scene.frame_set(1);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,5.95))
sea=bpy.context.object;sea.name='La baie · marée haute'
m=bpy.data.materials.new('La mer');m.diffuse_color=(.095,.18,.23,1);m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
bs.inputs['Roughness'].default_value=.17;bs.inputs['Metallic'].default_value=.35
sea.data.materials.append(m)
forest=bpy.data.collections.new('07 | Le Petit Bois');scene.collection.children.link(forest)
for name,rgb in [('Hêtre',(.087,.137,.034,1)),('Chêne',(.105,.164,.051,1)),('Orme',(.046,.09,.018,1))]:
 m=bpy.data.materials.new(name);m.diffuse_color=rgb
import random
random.seed(11)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
crown=bpy.context.object;leaf=crown.data
for v in leaf.vertices:v.co*=.81+random.random()*.34
leaf.materials.append(m)
bpy.data.objects.remove(crown,do_unlink=True)
bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.18,radius2=.06,depth=1)
trunk=bpy.context.object;stem=trunk.data;stem.materials.append(materials['timber'])
bpy.data.objects.remove(trunk,do_unlink=True)
for x,z,y,height in data['trees']:
 tree=bpy.data.objects.new('Tronc',stem);forest.objects.link(tree)
 tree.location=(x,-z,y+height*.24);tree.scale.z=height*.76
 radius=min(3.8,height*.38+.42)
 for j in range(3):
  crown=bpy.data.objects.new('Feuillage',leaf);forest.objects.link(crown)
  crown.material_slots[0].link='OBJECT'
  crown.material_slots[0].material=bpy.data.materials[random.choice(['Hêtre','Chêne','Orme'])]
  crown.location=(x+radius*.39*math.cos(j*2.1),-z+radius*.39*math.sin(j*2.1),y+height*(.59+j*.073))
  crown.scale=(radius*.82,radius*.84,height*.32);crown.rotation_euler.z=random.random()*6
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Mont-Saint-Michel.blend'),compress=True)
print('Cameras:',len(scene.timeline_markers),'frames:',scene.frame_end)
