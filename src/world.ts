import stores from '../data/shops.json'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Water } from 'three/addons/objects/Water.js'
export type MapData={paths:number[][][],trees:number[][],signs:number[][],displays:number[],outline:number[][][]}
const asset=(name:string)=>(window as any).assets?.[name]||'./'+name
const loader=new T.TextureLoader()
const tex=(name:string)=>loader.loadAsync(asset(name+'.jpg'))
const v=(x:number,y:number,z:number)=>new T.Vector3(x,y,z)
let seed=242
function rand(){seed=seed*16807%2147483647;return seed/2147483647}
function canvas(w:number,h:number){const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d')!}
function trees(scene:T.Scene,data:MapData){
 const ctx=canvas(512,512)
 for(let i=0;i<150;i++){
  const a=rand()*Math.PI*2,r=Math.sqrt(rand())*201,x=256+Math.cos(a)*r,y=256+Math.sin(a)*r
  for(let j=0;j<185;j++){
   const b=rand()*Math.PI*2,s=rand()*55,k=rand()*.18+.29*(1-y/512)+.16-.15*Math.sin(b)
   ctx.fillStyle='rgb('+Math.floor(k*135)+','+Math.floor(k*166)+','+Math.floor(k*72)+')'
   ctx.beginPath();ctx.arc(x+s*Math.cos(b),y+s*Math.sin(b),2+rand()*6,0,Math.PI*2);ctx.fill()
  }
 }
 const canopy=new T.CanvasTexture(ctx.canvas);canopy.colorSpace=T.SRGBColorSpace
 const crowns=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.MeshStandardMaterial({map:canopy,alphaTest:.5,side:T.DoubleSide,roughness:.98}),data.trees.length*6)
 const trunks=new T.InstancedMesh(new T.CylinderGeometry(.09,.24,1,6),new T.MeshLambertMaterial({color:0x47392d}),data.trees.length)
 const o=new T.Object3D()
 data.trees.forEach(([x,z,y,h],i)=>{
  o.position.set(x,y+h*.28,z);o.scale.set(1,h*.76,1);o.rotation.set(0,0,0);o.updateMatrix();trunks.setMatrixAt(i,o.matrix)
  const w=Math.min(8,h*.83+1)*(rand()<.15?.48:1),a=rand()*6
  const color=new T.Color().setRGB(.57+rand()*.42,.52+rand()*.5,.44+rand()*.33)
  for(let j=0;j<6;j++){
   o.position.set(x,y+h*.68,z);o.scale.set(w,h*.81,1);o.rotation.set(j>3?1.12:.1,a+j*2.35,.09,'YXZ')
   o.updateMatrix();crowns.setMatrixAt(i*6+j,o.matrix);crowns.setColorAt(i*6+j,color)
  }
 })
 crowns.castShadow=crowns.receiveShadow=true;scene.add(crowns,trunks)
}
function interior(){
 const c=canvas(1024,2048);c.save();c.beginPath();c.rect(0,0,512,512);c.clip()
 const g=c.createLinearGradient(0,0,0,512)
 g.addColorStop(0,'#482c21');g.addColorStop(.4,'#d59959');g.addColorStop(1,'#4e291c')
 c.fillStyle=g;c.fillRect(0,0,512,512)
 for(let i=0;i<12;i++){
  c.fillStyle='rgba(42,20,14,.38)';c.fillRect(i*44,0,4,512)
 }
 for(const y of [430,308,201]){
  for(let i=0;i<18;i++){
   const x=13+i*27,h=34+rand()*47
   c.fillStyle=['#532116','#b4813e','#ffe699','#723e16','#2b3422','#a54127'][Math.floor(rand()*6)]
   c.fillRect(x+6,y-h,9,20);c.beginPath();c.roundRect(x,y-h+11,22,h-11,5);c.fill()
   c.fillStyle='#eac792';c.fillRect(x+1,y-23,20,14);c.fillStyle='#883819';c.fillRect(x+4,y-17,13,3)
   c.fillStyle='#fff6';c.fillRect(x+3,y-h+14,3,h*.27)
  }
  c.fillStyle='#4a2317';c.fillRect(0,y,512,15);c.fillStyle='#f6ba66';c.fillRect(0,y,512,3)
 }
 for(const x of [119,389]){
  c.fillStyle='#482516';c.fillRect(x,0,6,82)
  const radial=c.createRadialGradient(x,84,3,x,85,132);radial.addColorStop(0,'#fff7d0');radial.addColorStop(.22,'#ffcd67ab');radial.addColorStop(1,'#ffd36b00')
  c.fillStyle=radial;c.fillRect(x-140,0,280,240)
  c.fillStyle='#fff3b0';c.beginPath();c.arc(x,87,13,0,7);c.fill()
 }
 c.fillStyle='#241614';c.fillRect(0,0,512,15);c.fillRect(0,457,512,55)
 c.fillStyle='#f7fffb1a';c.beginPath();c.moveTo(0,160);c.lineTo(310,0);c.lineTo(490,0);c.lineTo(0,305);c.fill()
 // Cafe, bakery and bookseller windows share the same texture atlas.
 c.restore()
 for(let i=1;i<4;i++){
  c.save();c.translate((i%2)*512,Math.floor(i/2)*512)
  c.beginPath();c.rect(0,0,512,512);c.clip()
  const g=c.createRadialGradient(254,170,60,230,280,410)
  g.addColorStop(0,['','#97775a','#c99964','#795331'][i]);g.addColorStop(1,'#201916')
  c.fillStyle=g;c.fillRect(0,0,512,512)
  for(let x=0;x<512;x+=57){c.fillStyle='#21130730';c.fillRect(x,0,3,510)}
  if(i===1){
   c.fillStyle='#432719';c.fillRect(124,102,265,258)
   c.fillStyle='#1e2927';c.fillRect(134,112,245,238)
   c.textAlign='center';c.fillStyle='#fff8d6'
   c.font='italic 33px Georgia';c.fillText('La carte',256,160)
   c.font='21px Georgia';['Galettes','Crêpes au beurre','Chocolat chaud','Café maison'].forEach((line,j)=>c.fillText(line,256,204+j*36))
   for(const side of [0,1]){
    for(let k=0;k<25;k++){
     c.fillStyle='rgb('+(164+48*Math.cos(k))+','+(129+42*Math.cos(k))+','+(97+33*Math.cos(k))+')'
     c.fillRect(side?512-k*4:k*4,0,4,342+5*Math.sin(k))
    }
   }
   c.fillStyle='#291911';c.fillRect(0,394,512,118)
   for(let k=0;k<5;k++){
    const x=66+k*96
    c.fillStyle='#ddcdb8';c.beginPath();c.ellipse(x,386,37,5,0,0,7);c.fill()
    c.beginPath();c.roundRect(x-22,353,44,33,11);c.fill()
   }
  }else for(const row of [175,305,438]){
   c.fillStyle='#402417';c.fillRect(0,row,512,14)
   c.fillStyle='#edbd76';c.fillRect(0,row,512,2)
   for(let k=0;k<8;k++){
    let x=35+64*k
    if(i===2){
     for(let j=0;j<3;j++){
      const y=row-13-19*j
      c.fillStyle=['#b8672d','#df984b','#a34d1e'][(k+j)%3];c.beginPath();c.ellipse(x,y,30,14,.05,0,7);c.fill()
      c.fillStyle='#ffd481';for(let l=-1;l<2;l++){c.beginPath();c.ellipse(x+9*l,y-5,2.3,7,.65,0,7);c.fill()}
     }
     if(k%2){c.fillStyle='#f7ebcc';c.fillRect(x-19,row-8,38,16);c.fillStyle='#49301b';c.fillRect(x-14,row,26,2)}
    }else{
     const h=72+rand()*42
     c.fillStyle=['#738188','#653b29','#85332e','#263c3f','#c7a677'][Math.floor(rand()*5)]
     c.fillRect(x-29,row-h,57,h)
     c.fillStyle='#eacc9a';c.font='11px Georgia';c.fillText('LE MONT',x-24,row-h+16)
     c.beginPath();c.moveTo(x-23,row-16);c.lineTo(x,row-h+27);c.lineTo(x+23,row-16);c.fill()
    }
   }
  }
  for(const x of [94,414]){
   c.fillStyle='#1f1913';c.fillRect(x-2,0,4,59)
   const l=c.createRadialGradient(x,66,4,x,66,88)
   l.addColorStop(0,'#ffedc8');l.addColorStop(1,'#ffa33600')
   c.fillStyle=l;c.fillRect(x-88,0,176,160)
  }
  c.fillStyle='#2b1d11';c.fillRect(0,460,512,52);c.restore()
 }
 // Shop-specific displays share the same atlas and draw call as the other windows.
 for(let cell=4;cell<8;cell++){
  c.save();c.translate((cell%2)*512,Math.floor(cell/2)*512)
  c.beginPath();c.rect(0,0,512,512);c.clip()
  const wash=c.createRadialGradient(270,134,16,256,200,356)
  wash.addColorStop(0,'#ce8d52');wash.addColorStop(1,'#291e1b')
  c.fillStyle=wash;c.fillRect(0,0,512,512)
  for(const x of [88,250,438]){
   const lamp=c.createRadialGradient(x,40,1,x,40,97)
   lamp.addColorStop(0,'#fff6d1');lamp.addColorStop(.11,'#ffd089');lamp.addColorStop(1,'#ff9b3600')
   c.fillStyle=lamp;c.fillRect(x-98,0,196,153)
  }
  if(cell===4){
   c.fillStyle='#271f1b';c.fillRect(0,88,512,9)
   for(let j=0;j<3;j++){
    c.save();c.translate(86+j*171,142+(j%2)*24)
    c.lineWidth=4;c.strokeStyle='#ca9b54';c.beginPath();c.moveTo(-49,4);c.lineTo(0,-24);c.lineTo(52,4);c.lineTo(-49,4);c.stroke()
    c.beginPath();c.arc(1,-40,13,-3.1,1.7);c.stroke()
    c.beginPath();c.moveTo(-28,-16);c.quadraticCurveTo(0,26,28,-16)
    for(const [x,y] of [[61,4],[92,116],[61,125],[47,58],[50,169],[-50,169],[-47,58],[-61,125],[-92,116],[-61,4]])c.lineTo(x,y)
    c.closePath();c.clip();c.fillStyle=['#eee3c6','#263045','#97292b'][j];c.fillRect(-97,-20,194,202)
    c.fillStyle=['#183345','#e8e1d9','#f5e6ca'][j];for(let y=29;y<168;y+=15)c.fillRect(-97,y,194,5)
    c.restore()
   }
   for(let j=0;j<4;j++)for(let k=0;k<5;k++){
    c.fillStyle=['#1b2a45','#ede5d4','#a13928','#ac8140'][(j+k)%4];c.beginPath()
    c.roundRect(9+j*126,443-k*20,115,18,6);c.fill()
   }
  }else for(let row=0;row<3;row++){
   const y=196+row*130
   c.fillStyle='#34201d';c.fillRect(0,y,512,12)
   c.fillStyle='#eac492';c.fillRect(0,y,512,2)
   for(let k=0;k<6;k++){
    const x=12+84*k
    if(cell===5){
     c.fillStyle='#f5ddae';c.fillRect(x,y-97,70,97)
     c.fillStyle=['#395570','#5d8586','#a17155'][(row+k)%3];c.fillRect(x+4,y-93,62,76)
     c.fillStyle='#eab85b';c.beginPath();c.arc(x+49,y-77,7,0,7);c.fill()
     c.fillStyle='#302b2a';c.fillRect(x+32,y-87,3,55);c.fillRect(x+23,y-65,19,37)
     for(let s=0;s<9;s++)c.fillRect(x+5+s*6.5,y-29,7,-27+Math.abs(4-s)*5)
     c.fillStyle='#713521';c.fillRect(x+12,y-11,48,3)
    }else{
     for(let j=0;j<2;j++){
      c.fillStyle=['#871c21','#b7873e','#ece2ba'][(row+k)%3];c.fillRect(x,y-47-j*46,75,44)
      c.fillStyle='#4c2018';c.fillRect(x,y-47-j*46,75,4)
      c.fillStyle='#f5d792';c.beginPath();c.ellipse(x+36,y-24-j*46,23,14,0,0,7);c.fill()
      c.fillStyle='#712216';c.fillRect(x+21,y-24-j*46,31,3)
     }
    }
   }
  }
  c.fillStyle='#1a100c';c.fillRect(0,462,512,50);c.restore()
 }
 const t=new T.CanvasTexture(c.canvas);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t
}
function waves(){
 const n=256,bytes=new Uint8Array(n*n*4)
 const a=Array.from({length:n*n},()=>rand())
 const sample=(x:number,y:number)=>a[(x&255)+((y&255)<<8)]
 for(let x=0;x<n;x++)for(let y=0;y<n;y++){
  const i=4*(x+y*n)
  bytes[i]=128+(sample(x+1,y)-sample(x-1,y))*28;bytes[i+1]=128+(sample(x,y+1)-sample(x,y-1))*28;bytes[i+2]=250;bytes[i+3]=255
 }
 const t=new T.DataTexture(bytes,n,n)
 t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true
 return t
}
export async function create(canvas:HTMLCanvasElement,progress:HTMLProgressElement){
 const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'})
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(50,1,.08,5800)
 const fog=scene.fog=new T.FogExp2(0xffdebd,.00062)
 const sun=new T.DirectionalLight(0xffdfb1,3.7),hemi=new T.HemisphereLight(0xe1eaff,0xb9a484,1.55)
 sun.castShadow=true;sun.shadow.mapSize.setScalar(3072);sun.shadow.normalBias=.045;sun.shadow.bias=-.00018
 Object.assign(sun.shadow.camera,{left:-200,right:200,top:200,bottom:-200,near:1,far:920})
 sun.target.position.set(0,50,0);sun.position.set(-266,292,351);sun.shadow.camera.updateProjectionMatrix()
 scene.add(sun,sun.target,hemi)
 progress.value=12
 const getFile=async(name:string)=>{const res=await fetch(asset(name));if(!res.ok)throw Error(name);return res}
 const [data,model,dusk,sky,cliff,sand,normals]=await Promise.all([
  getFile('paths.json').then(r=>r.json()) as Promise<MapData>,
  getFile('mont.glb.gz').then(async r=>{progress.value=35;const raw=await r.arrayBuffer();const bytes=new Uint8Array(raw)[0]===31?await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():raw;progress.value=61;return new GLTFLoader().parseAsync(bytes,'')}),
  tex('dusk'),tex('clouds'),tex('cliff'),tex('sand'),Promise.all(['paver','lime','ashlar','blocks','granite','street','timber','slate'].map(async key=>{const t=await tex(key+'-n');t.flipY=false;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;return [key,t] as const})).then(a=>Object.fromEntries(a))
 ])
 progress.value=80
 for(const m of [cliff,sand]){m.colorSpace=T.SRGBColorSpace;m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4}
 const mats=new Set<T.MeshStandardMaterial>()
 model.scene.traverse(obj=>{
  if(!(obj instanceof T.Mesh))return
  const m=obj.material as T.MeshStandardMaterial
  obj.castShadow=m.name!=='terrain';obj.receiveShadow=true
  if(m.name==='display'){
   const attr=obj.geometry.attributes.uv
   for(let n=0;n<attr.count;n++){
    const id=data.displays[Math.floor(n/4)]
    const cell=stores.find(s=>s.id===id)?.cell??([14,16,27,58,59].includes(id)?1:(id*7%4))
    attr.setXY(n,(cell%2+.012+attr.getX(n)*.976)*.5,1-(Math.floor(cell/2)+.012+attr.getY(n)*.976)*.25)
   }
  }
  if(mats.has(m))return
  mats.add(m);m.side=T.DoubleSide
  if(m.name==='enseignes'){
   m.side=T.FrontSide;m.transparent=false;m.depthWrite=true;m.alphaTest=.38
   m.emissiveMap=m.map;m.emissive.setHex(0xffeedf);m.emissiveIntensity=.25
  }
  if(m.map)m.map.anisotropy=8
  if(normals[m.name]){
   m.normalMap=normals[m.name];m.normalScale.setScalar(.57)
  }
  const colors:Record<string,number>={blocks:0xbcc3ca,granite:0xfffdf9,street:0xdfded4,slate:0x8390ac,timber:0xbeafa2,terrain:0xbabbac}
  if(colors[m.name])m.color.setHex(colors[m.name])
  if(m.name==='granite')m.color.setRGB(1.32,1.39,1.48)
  if(m.name==='paver')m.color.setRGB(1.68,2.08,2.57)
  if(m.name==='lime')m.color.setRGB(1.76,1.85,2.08)
  if(m.name==='light'||m.name==='gold'){m.emissive.set(0xffab3b);m.emissiveIntensity=m.name==='gold'?.14:.32}
 })
 const list=[...mats]
 const texture=list.find(m=>m.name==='lime')!.map!
 for(const m of mats){
  if(m.name==='glass'||m.name==='pane'||m.name==='display'){
   if(m.name!=='display')m.color.setHex(m.name==='glass'?0x405063:0x51413b)
   m.roughness=.23
   m.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 dir=reflect(-normalize(vViewPosition),normal);
      float fresnel=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
      outgoingLight+=vec3(.16,.20,.29)*(.25+fresnel)*smoothstep(-.16,.32,dir.y);
      #include <opaque_fragment>
    `)
   }
  }
  if(m.name==='glass'){
   m.color.setHex(0x26323f)
   m.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec2 glazing;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nglazing=uv;')
    shader.fragmentShader='varying vec2 glazing;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 pane=vec2(mod(glazing.x,2.),1.-glazing.y);
     float key=floor(glazing.x*.5);
     float room=fract(sin(key*14.1+1.4)*1378.23);
     vec3 eye=normalize(vViewPosition);
     vec3 refl=inverseTransformDirection(reflect(-eye,normal),viewMatrix);
     float grazing=pow(1.-abs(dot(normal,eye)),3.);
     float roofline=.39+.34*abs(fract(atan(refl.x,refl.z)*2.4)-.5);
     float reflected=smoothstep(roofline-.035,roofline+.035,refl.y);
     float edge=min(pane.x,1.-pane.x);
     float curtain=1.-smoothstep(.06,.076,edge-room*.19-.28*pow(abs(pane.y-.35),1.36));
     float pleat=.7+.26*cos(pane.x*82.+sin(pane.y*4.6+key));
     float reveal=smoothstep(.0,.1,min(edge,min(pane.y,1.-pane.y)));
     vec3 fabric=mix(vec3(.92,.79,.57),vec3(.43,.39,.34),room);
     vec3 warmth=totalEmissiveRadiance*(.04+step(.49,room)*2.75)*(.65+.65*pane.y);
     vec3 inside=outgoingLight*.33+warmth+curtain*pleat*fabric*(.12+.28*room);
     float sunlit=1.-smoothstep(.02,.26,totalEmissiveRadiance.r);
     vec3 mirror=mix(vec3(.04,.043,.051),vec3(.19,.28,.42),reflected);
     outgoingLight=(inside*(.28+.72*reveal)+mirror*(.34+grazing)*(.25+.75*sunlit));
     #include <opaque_fragment>
    `)
   }
  }
  if(m.name==='display'){
   m.roughness=.29
   m.emissiveMap=m.map=interior();m.emissive.setHex(0xffd6a0);m.emissiveIntensity=.72}
  if(m.name==='trim'){m.map=texture;m.color.setRGB(1.58,1.65,1.8)}
  if(m.name==='asphalt'){m.map=texture;m.color.setHex(0x929aa3)}
  if(['wine','pine','navy','marine','sage','grey','plaster','ivory'].includes(m.name)){
   m.map=texture;m.color.multiplyScalar(2.55)
  }
  if(['granite','blocks','ashlar','slate','plaster'].includes(m.name)){
   m.onBeforeCompile=shader=>{
    shader.uniforms.patina={value:texture}
    shader.vertexShader='varying vec3 worldP;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nworldP=position;')
    shader.fragmentShader='uniform sampler2D patina; varying vec3 worldP;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
     #include <map_fragment>
     vec2 st=vec2(worldP.x+worldP.z*.63,worldP.y);
     float patinaV=texture2D(patina,st/10.).g;
     float splash=smoothstep(5.,8.9,worldP.y+patinaV*1.95);
     diffuseColor.rgb*=mix(vec3(.31,.39,.30),vec3(.88+.84*patinaV),splash);
    `)
   }
  }
  if(m.name==='terrain'){
   m.onBeforeCompile=shader=>{
    shader.uniforms.stone={value:cliff}
    shader.vertexShader='varying vec3 localPos;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalPos=position;')
    shader.fragmentShader='uniform sampler2D stone;varying vec3 localPos;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
     #include <map_fragment>
     vec3 slope=abs(normalize(cross(dFdx(localPos),dFdy(localPos))));
     vec3 rock=texture2D(stone,vec2(localPos.x+localPos.z*.73,localPos.y)/6.).rgb;
     float rocky=smoothstep(.14,.85,1.-slope.y);
     diffuseColor.rgb=mix(diffuseColor.rgb*(.62+rock*1.3),rock*vec3(1.11,1.17,1.28),rocky*.99);
    `)
   }
  }
 }
 scene.add(model.scene);trees(scene,data)
 dusk.wrapS=sky.wrapS=T.RepeatWrapping;dusk.colorSpace=sky.colorSpace=T.SRGBColorSpace
 const skymat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{sky:{value:dusk},tone:{value:v(1.27,1.06,.94)},haze:{value:new T.Color(0xffdab0)},offset:{value:.761}},vertexShader:`
 varying vec3 dir;
 void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`
 varying vec3 dir;uniform sampler2D sky;uniform vec3 tone,haze;uniform float offset;
 void main(){
 vec3 d=normalize(dir);
 vec2 uv=vec2(fract(atan(d.x,-d.z)/6.283185+offset),.5+asin(d.y)/3.141593);
 vec3 color=textureLod(sky,uv,0.).rgb*tone;
 color=mix(color,haze,0.68*exp(-abs(d.y)*18.));
 gl_FragColor=vec4(color,1.);
 #include <colorspace_fragment>
 }`})
 const skyball=new T.Mesh(new T.SphereGeometry(4900,64,32),skymat);skyball.renderOrder=-2;scene.add(skyball)
 const water=new Water(new T.PlaneGeometry(9000,9000),{textureWidth:1024,textureHeight:768,waterNormals:waves(),waterColor:0x526f78,sunColor:0xfce2c4,sunDirection:v(-.85,.1,-.55).normalize(),distortionScale:9, fog:true})
 water.position.y=5.95;water.rotation.x=-Math.PI/2
 water.material.uniforms.size.value=.94
 // Composite the channels and sand on the same surface. Two overlapping
 // depth buffers along the shoreline produced moving speckles at low tide.
 const wu=water.material.uniforms
 wu.flatsMap={value:sand}
 wu.flatLight={value:v(1,1,1)}
 wu.lowWater={value:1}
 water.receiveShadow=true
 const mirror=wu.mirrorSampler.value as T.Texture
 mirror.generateMipmaps=true
 mirror.minFilter=T.LinearMipmapLinearFilter
 water.material.fragmentShader=`uniform sampler2D flatsMap;
 uniform vec3 flatLight;
 uniform float lowWater;
 `+water.material.fragmentShader
  .replace('vec3( 0.1 ) + reflectionSample * 0.9','vec3( 0.012 ) + reflectionSample * 0.89')
  .replace('vec3( 1.5, 1.0, 1.5 )','vec3( 1.0, 1.0, 1.0 )')
  .replace('100.0, 2.0, 0.5','52.0, 0.41, 0.5')
  .replace('0.001 + 1.0 / distance','0.0006 + 0.53 / max(32., distance)')
  .replace('mirrorCoord.xy / mirrorCoord.w + distortion )','mirrorCoord.xy / mirrorCoord.w + distortion, 0.68 )')
  .replace('vec3 outgoingLight = albedo;',`
   vec3 outgoingLight=albedo;
   if(lowWater>.5){
    vec2 p=worldPosition.xz;
    float channel=p.x-142.+71.*sin(p.y*.014)+p.y*.016+19.*cos(p.y*.037);
    float bed=3.02+.26*sin(.025*p.y+sin(p.x*.017)*1.5)
      +.14*sin(.051*p.y+p.x*.013)+.12*sin(.044*p.x+.028*p.y)
      -2.15*exp(-channel*channel/580.)-clamp((length(p)-370.)*.002,0.,3.);
    vec3 a=texture2D(flatsMap,p*.008,.4).rgb;
    vec3 b=texture2D(flatsMap,p.yx*.127,1.0).rgb;
    float edge=.052+min(.18,1.35*fwidth(bed));
    float exposed=smoothstep(2.83-edge,2.83+edge,bed);
    float dry=smoothstep(2.84,3.36,bed+.32*a.g);
    vec3 mud=(.64*a+.36*b)*mix(vec3(.85,1.12,1.26),vec3(2.42,2.37,2.15),dry);
    mud*=flatLight*(.62+.38*getShadowMask());
    outgoingLight=mix(albedo,mud,exposed*(.78+.22*dry));
   }
  `)
 scene.add(water)
 const reflect=water.onBeforeRender.bind(water)
 let reflectionDirty=true
 function tide(high:boolean){
  water.position.y=high?5.95:2.83
  wu.lowWater.value=high?0:1
  wu.distortionScale.value=high?4.3:2.6
  reflectionDirty=true
 }
 const last=new T.Matrix4(),lastLens=new T.Matrix4()
 water.onBeforeRender=(...args)=>{
  if(reflectionDirty||!last.equals(camera.matrixWorld)||!lastLens.equals(camera.projectionMatrix)){
   last.copy(camera.matrixWorld);lastLens.copy(camera.projectionMatrix)
   reflect(...args);reflectionDirty=false
  }
 }
 // Distant coastline
 const ridge:number[]=[]
 for(let i=0;i<=384;i++){
  const a=i*Math.PI/192,r=1960,h=44+Math.sin(a*14)*4+Math.sin(a*8)*8+rand()*4+Math.sin(a*37)*2
  ridge.push(r*Math.cos(a),h,r*Math.sin(a),r*Math.cos(a),-20,r*Math.sin(a))
 }
 const hills=new T.BufferGeometry();hills.setAttribute('position',new T.Float32BufferAttribute(ridge,3))
 hills.setIndex(Array.from({length:384},(_,i)=>[2*i,2*i+1,2*i+2,2*i+2,2*i+1,2*i+3]).flat())
 scene.add(new T.Mesh(hills,new T.MeshBasicMaterial({side:T.DoubleSide,color:0x536576})))
 const flock=Array.from({length:12},()=>{
  const shape=new T.BufferGeometry();shape.setAttribute('position',new T.Float32BufferAttribute([-1,0,0,-.45,.25,0,0,0,.2,0,0,-.2,.45,.25,0,1,0,0],3));shape.setIndex([0,1,2,1,2,3,2,3,4,2,4,5])
  const gull=new T.Mesh(shape,new T.MeshBasicMaterial({color:0x363535,side:T.DoubleSide}))
  gull.rotation.y=rand()*.9;gull.scale.setScalar(.63+rand()*.66);scene.add(gull);return gull
 })
 let toneMode=1
 function light(mode:number){
  toneMode=mode
  const night=mode===2,day=mode===1
  sun.color.setHex(night?0xa1c4ff:day?0xfff5e5:0xffdc9e);sun.intensity=night?.67:day?3.32:4.47
  sun.position.set(day?321:-240,day?407:226,day?122:335)
  hemi.intensity=night?.43:day?2.39:2.03
  hemi.color.setHex(night?0x7889ba:0xdce9ff)
  skymat.uniforms.offset.value=day?.56:.761;skymat.uniforms.sky.value=day?sky:dusk;skymat.uniforms.tone.value.copy(night?v(.068,.096,.2):day?v(1.18,1.2,1.22):v(1.13,1.015,.99))
  fog.color.setHex(night?0x28304b:day?0xcde1f4:0xffdbb1);skymat.uniforms.haze.value.copy(fog.color)
  wu.flatLight.value.copy(night?v(.076,.098,.17):day?v(1.10,1.08,1.02):v(1.16,.86,.65))
  water.material.uniforms.sunColor.value.setHex(night?0x384457:0xffecde)
  mats.forEach(m=>{if(m.name==='enseignes')m.emissiveIntensity=night?.58:day?.25:.42;if(m.name==='display')m.emissiveIntensity=night?1.24:day?.27:.65;if(['glass','pane'].includes(m.name)){m.emissive.setHex(0xff8e37);m.emissiveIntensity=(night?1.23:day?.024:.27)*(m.name==='glass'?.23:1)}})
  renderer.shadowMap.needsUpdate=reflectionDirty=true
 }
 light(1);tide(false)
 function resize(){
  renderer.setPixelRatio(Math.min(1.65,devicePixelRatio));renderer.setSize(innerWidth,innerHeight,false)
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();reflectionDirty=true
 }
 resize();window.addEventListener('resize',resize)
 function draw(t:number){
  const d=camera.position
  const narrow=T.MathUtils.smoothstep(d.x,6,34)*(1-T.MathUtils.smoothstep(d.y,35,64))*(1-T.MathUtils.smoothstep(d.z,119,154))
  hemi.intensity=toneMode===1?2.17+2.31*narrow:toneMode===2?.42+.27*narrow:1.84+.95*narrow
  fog.density=(camera.aspect<.8&&camera.position.length()>520)?.00036:.00054
  skyball.position.copy(camera.position)
  water.material.uniforms.time.value=t*.45
  flock.forEach((g,i)=>{
   g.position.set(109+Math.sin(t*.044+i*.6)*138,90+20*Math.cos(i*3.5+t*.14)+i*2,124+Math.cos(i*7+t*.067)*75)
   const attr=g.geometry.attributes.position
   attr.setY(0,Math.sin(t*4.3+i)*.38);attr.setY(5,Math.sin(t*4.3+i)*.38);attr.needsUpdate=true
  })
  renderer.render(scene,camera)
 }
 return {scene,data,camera,draw,light,tide}
}
