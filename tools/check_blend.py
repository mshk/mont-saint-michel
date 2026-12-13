import bpy,os
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Mont-Saint-Michel.blend'))
s=bpy.context.scene
assert len(s.timeline_markers)==5
fitted=bpy.data.collections['08 | Fenêtres estimées']
assert any(o.name.endswith(' · glass') and len(o.data.polygons)>1000 for o in fitted.objects)
assert any(im.name.startswith('enseignes') and im.packed_file for im in bpy.data.images)
assert any('enseignes' in o.name and len(o.data.polygons)>=69 for o in s.objects)
assert len(s['Shop directory'].split(' • '))==23
assert len([im for im in bpy.data.images if im.packed_file])>=6
for f in [1,97,2940,4372,4420,4800,6772,6773,7925,9076,9077,10229,10972]:
 s.frame_set(f)
 print(f,s.camera.name,tuple(round(a,2) for a in s.camera.location))
assert len(set(m.camera.name for m in s.timeline_markers))==5

assert s.frame_end==10972
assert s.camera.name.startswith('05')
strip=next(iter(s.sequence_editor.strips))
assert strip.sound.packed_file and strip.frame_start==6773
assert strip.frame_final_duration==2304
assert len(s.sequence_editor.strips)==2
assert all(t.sound.packed_file for t in s.sequence_editor.strips)
assert max(t.frame_final_end for t in s.sequence_editor.strips)==10973
s.frame_set(6773)
assert (s.camera.location-__import__('mathutils').Vector((60,-434,34))).length<.02

# Match the interactive player's audio and roof crossings in the saved file.
from pathlib import Path
import json
from mathutils import Vector
assert bytes(strip.sound.packed_file.data)==Path('Lumiere-sur-la-baie.wav').read_bytes()
shots=json.loads(Path('data/flight.json').read_text())
for time in (21.5,27.25,38.25,51.5,59.25,75.625,106.625):
 s.frame_set(6773+int(time*24))
 x,y,z=shots[int(time*8)][:3]
 assert (s.camera.location-Vector((x,-z,y))).length<.001
print('Packed waltz and drone positions OK')
