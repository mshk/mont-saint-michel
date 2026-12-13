import {chapters,flightSeconds,flightAt,fly} from './flight'
import {soundscape} from './audio'
import stores from '../data/shops.json'
import layouts from '../data/window-layouts.json'
import './main.css'
import * as T from 'three'
import { create } from './world'
const $=<E extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as E
const icons:Record<string,string>={
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v10a1 1 0 0 0 1 1h1"/>',
 music:'<path d="M9 17V5l11-2v12M9 9l11-2"/><ellipse cx="6" cy="17.5" rx="3.1" ry="2.4"/><ellipse cx="17" cy="15.5" rx="3.1" ry="2.4"/>',
 drone:'<circle cx="5" cy="5" r="3.4"/><circle cx="19" cy="5" r="3.4"/><circle cx="5" cy="19" r="3.4"/><circle cx="19" cy="19" r="3.4"/><path d="m5 5 14 14M5 19 19 5"/><rect x="9" y="9" width="6" height="6" rx="1.5" fill="currentColor"/>',
 walk:'<circle cx="14" cy="4" r="2"/><path d="m6 21 5-7 1-6-5 3-2 3m7-6 4 5 4 1m-9 0 4 3 1 5"/>',
 tide:'<path d="M2 8q2.5-3 5 0t5 0t5 0t5 0M2 13q2.5-3 5 0t5 0t5 0t5 0M2 18q2.5-3 5 0t5 0t5 0t5 0"/>',
 time:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
 sound:'<path d="M11 4 5 9H2v6h3l6 5zM16 10l5 5m0-5-5 5"/>',
 on:'<path d="M11 4 5 9H2v6h3l6 5zM15 8q4 4 0 8m3-11q7 7 0 14"/>',
 fullscreen:'<path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.6" stroke-width="2"/>',
 prev:'<path d="m14 6-6 6 6 6"/>',next:'<path d="m10 6 6 6-6 6"/>',
 play:'<path fill="currentColor" d="M6 4q0-2 2-1l13 8q1 1 0 2L8 21q-2 1-2-1z" stroke="none"/>',
 pause:'<path stroke-width="4" d="M8 5v14m8-14v14"/>',
 close:'<path d="m6 6 12 12M6 18 18 6"/>',
 mouse:'<rect x="5" y="2" height="20" width="14" rx="7"/><path d="M12 6v4"/>',
 expand:'<path d="M5 19 19 5M8 5h11v11"/>',
 up:'<path d="m5 15 7-7 7 7"/>',down:'<path d="m5 9 7 7 7-7"/>'
}
const icon=(name:string)=>'<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[name]+'</svg>'
for(const name in icons)if($(name)){$(name).innerHTML=icon(name);if($(name).title)$(name).setAttribute('aria-label',$(name).title)}
$('map').querySelector('span')!.innerHTML+=icon('expand')
const places:[string,string,number,number][]=[
 ['湾からの眺め','La baie',-1,0],['島への橋','La passerelle',0,655],['王の門','Porte du Roy',0,1216],['グランド・リュ','Grande Rue',0,1428],['サン・ピエール教会','Saint-Pierre',0,1695],['大階段','Grand Degré',0,2008],['西テラス','Terrasse de l’Ouest',2,0],['城壁の道','Les remparts',1,71]
]
const pad=(n:number)=>String(n).padStart(2,'0')
let timer=0
function notice(text:string){
 $('notice').textContent=text;$('notice').style.opacity='1'
 clearTimeout(timer);timer=window.setTimeout(()=>$('notice').style.opacity='0',1750)
}
const repoURL='https://github.com/mshk/mont-saint-michel'
const cloneCommand='git clone '+repoURL+'.git'
const repository=`<span class="repository">
 <a href="${repoURL}" target="_blank" rel="noopener noreferrer" aria-label="GitHubでソースコードを開く">GitHub ${icon('expand')}</a>
 <button type="button" data-clone title="git clone コマンドをコピー" aria-label="GitHubのクローンコマンドをコピー">${icon('copy')}Clone</button>
</span>`
document.querySelector('.byline')!.insertAdjacentHTML('afterend',repository)
document.addEventListener('click',async e=>{
 const button=e.target instanceof Element&&e.target.closest<HTMLButtonElement>('[data-clone]')
 if(!button)return
 try{
  await navigator.clipboard.writeText(cloneCommand)
  if(!button.isConnected)return
  if(!button.closest('dialog'))notice('クローンコマンドをコピーしました')
  button.innerHTML='✓ Copied'
  window.setTimeout(()=>{button.innerHTML=icon('copy')+'Clone'},1800)
 }catch{
  // Clipboard access may be blocked in a file URL or an embedded browser.
  window.prompt('このコマンドをコピーしてください',cloneCommand)
 }
})
const sound=soundscape(notice,icon)
$('fullscreen').onclick=()=>{(document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()).catch(()=>notice('全画面表示は利用できません'))}
const panel=$<HTMLDialogElement>('panel')
$('close').onclick=()=>panel.close()
panel.onclick=e=>{if(e.target===panel&&!(e.clientX>=panel.offsetLeft&&e.clientX<panel.offsetLeft+panel.offsetWidth&&e.clientY>=panel.offsetTop&&e.clientY<panel.offsetTop+panel.offsetHeight))panel.close()}
const clamp=T.MathUtils.clamp
async function init(){
 const canvas=$<HTMLCanvasElement>('bay')
 const {data,camera,draw,light,tide}=await create(canvas,document.querySelector('progress')!)
 const routes=data.paths.map(path=>path.map(([x,z,h])=>new T.Vector3(x,h,z)))
 const at=(r:number,s:number)=>{
  const path=routes[r];s=clamp(s,0,path.length-1)
  return path[Math.floor(s)].clone().lerp(path[Math.ceil(s)],s%1)
 }
 let selected=0,route=-1,index=0,lateral=0,tilt=0,yaw=0,mode=1,auto=false,delay=0,zoom=1,orbit=.69,elev=.016
 const facade=$<HTMLButtonElement>('facade')
 let looking=false,lookUp=false,low=0,highAngle=0,aim:number|null=null
 function unfocus(){
  if(document.body.classList.contains('at-store')){document.body.classList.remove('at-store');caption(selected)}
  facade.hidden=true;lookUp=false;aim=null
 }
 let shopLabel='',windowLabel=''
 function lookLabel(){
  facade.textContent=lookUp?'↓　店先に戻る':'↑　窓を見上げる'
  $('french').textContent=lookUp?windowLabel:shopLabel
 }
 facade.onclick=()=>{lookUp=!lookUp;aim=lookUp?highAngle:low;lookLabel()}
 let tx=-46,tz=10
 const keys=new Set<string>()
 const seek=$<HTMLInputElement>('flightTime')
 seek.max=String(flightSeconds)
 const drone=$<HTMLButtonElement>('drone')
 let chapter=-1,previous:undefined|(()=>void)
 const stamp=(s:number)=>Math.floor(s/60)+':'+pad(Math.floor(s%60))
 function panelFlight(active:boolean){
  document.body.classList.toggle('flying',active)
  drone.setAttribute('aria-pressed',String(active))
  drone.innerHTML=icon(active?'walk':'drone')+(active?'元に戻る':'ドローン')
  drone.title=active?'飛行を終了して元の地点に戻る':'ドローンで自動飛行'
  $('prev').title=active?'前の飛行区間':'前の地点';$('next').title=active?'次の飛行区間':'次の地点'
  for(const id of ['prev','next'])$(id).setAttribute('aria-label',$(id).title)
 }
 function updateFlight(){
  const k=chapters.filter(([t])=>index>=t).length-1
  if(k!==chapter){
   chapter=k
   $('number').textContent=pad(k+1);$('name').textContent=chapters[k][1]
   $('french').textContent='DRONE  /  '+chapters[k][2].toUpperCase()
  }
  seek.value=String(index)
  $('stamp').textContent=stamp(index)+' / '+stamp(flightSeconds)
 }
 function launch(){
  if(route===-2){previous?.();return}
  const state={selected,index,lateral,tilt,yaw,zoom,orbit,elev,tx,tz,looking,lookUp,low,highAngle,shopLabel,windowLabel,name:$('name').textContent}
  previous=()=>{
   go(state.selected)
   ;({index,lateral,tilt,yaw,zoom,orbit,elev,tx,tz,looking,lookUp,low,highAngle,shopLabel,windowLabel}=state)
   if(looking&&state.name){$('name').textContent=state.name;facade.hidden=false;lookLabel();document.body.classList.add('at-store')}
  }
  unfocus();looking=false;keys.clear();chapter=-1;route=-2;index=0;tilt=yaw=0;zoom=1
  panelFlight(true);document.body.classList.remove('walking')
  $('hint').innerHTML=icon('mouse')+'ドラッグで見回す<i></i>スペースで再生・停止'
  updateFlight();tour(true,true)
 }
 function jumpFlight(t:number){
  index=clamp(t,0,flightSeconds);yaw=tilt=0;zoom=1
  if(auto){sound.drone(false);sound.drone(true,index)}
  updateFlight()
 }
 drone.onclick=launch;panelFlight(false)
 seek.oninput=()=>{if(route===-2){if(auto)tour(false);jumpFlight(+seek.value)}}
 seek.onkeydown=e=>{if(e.code!=='Space')e.stopPropagation()}
 window.addEventListener('keydown',e=>{if(e.code==='Escape'&&!panel.open&&route===-2)launch()})
 function tour(state:boolean,start=false){
  if(route===-2&&(auto!==state||start))sound.drone(state,index)
  auto=state;delay=0;$('tour').innerHTML=icon(auto?'pause':'play')+(auto?'一時停止':route===-2?'再生':'自動ツアー')
 }
 function caption(i:number){
  selected=i
  $('name').textContent=places[i][0];$('number').textContent=pad(i+1);$('french').textContent=places[i][1].toUpperCase()
  $('hint').innerHTML=icon('mouse')+(route===-1?'ドラッグで回転<i></i>スクロールで拡大':'ドラッグで視点移動<i></i><b>W</b><b>S</b> 前進・後退')
  document.body.classList.toggle('walking',route!==-1)
 }
 function go(i:number,play=false){
  if(route===-2){panelFlight(false);sound.drone(false);previous=undefined}
  unfocus();looking=false;route=places[i][2];index=places[i][3];tx=-46;tz=10
  tilt=yaw=lateral=0;zoom=1;orbit=.69;elev=.016
  if(route===2){yaw=1.35;tilt=.29}
  if(route===1)yaw=-.5
  if(i===1){tilt=.17;yaw=.36}
  if(i===2){yaw=-.29;tilt=.32}
  if(i===3)tilt=.105
  if(i===4){yaw=-.47;tilt=.26}
  if(i===5)tilt=.14
  if(play&&route>=0&&route<2){yaw=0;tilt=.09}
  tour(play);caption(i)
 }
 function advance(dir:number){
  if(route===-2){jumpFlight(chapters[(chapter+dir+chapters.length)%chapters.length][0]);return}
  go((selected+dir+places.length)%places.length)
 }
 function tourPitch(i:number){return .097+.093*Math.exp(-(((i-1222)/28)**2))+.124*Math.exp(-(((i-1335)/21)**2))}
 function toggle(){
  if(route===-2){tour(!auto);return}
  if(auto){
   if(route===0){yaw+=.38*clamp((813-index)/41,0,1);tilt=tourPitch(index)+tilt-.09}
   tour(false);return
  }
  if(route===-1){go(1,true);return}
  unfocus();looking=false;yaw=route===2?1.35:0;tilt=.09;lateral=0;tour(true)
 }
 $('tour').onclick=toggle;$('prev').onclick=()=>advance(-1);$('next').onclick=()=>advance(1)
 let high=false
 $('tide').onclick=()=>{high=!high;tide(high);notice(high?'満潮':'干潮');$('tide').title=high?'干潮に切り替え':'満潮に切り替え';$('tide').setAttribute('aria-label',$('tide').title)}
 $('time').onclick=()=>{mode=(mode+2)%3;light(mode);notice(['夕暮れ','昼','夜'][mode])}
 function dialog(title:string,html:string){
  tour(false);keys.clear();$('content').innerHTML='<div class="eyebrow">MONT SAINT-MICHEL</div><h2>'+title+'</h2>'+html;panel.showModal()
 }
 $('info').onclick=()=>dialog('島の歩き方',`
 <p>湾からはドラッグで島を回転し、ホイールやピンチ操作で拡大できます。左右のボタンか散策マップで、歩き始めたい地点に移動してください。</p>
 <p>「ドローン」で湾から門の屋根を越え、店先を通って修道院の上空へ昇る${stamp(flightSeconds).replace(":","分")}秒のツアーが始まります。矢印で区間を移動し、スライダーで好きな位置に停止できます。「元に戻る」または Esc で出発地点に戻ります。</p>
 <p>音符はオリジナル曲「湾のひかりのワルツ」、スピーカーは波風の音です。ドローンの初回再生では曲が流れます。音符で選んだオン・オフは、画面を開いている間は優先されます。</p>
 <p>道では W / S または ↑ / ↓ で前進・後退、A / D で左右に移動します。ドラッグで周囲を見渡せます。タッチ画面では上下のボタンを長押ししてください。スペースキーで自動ツアーを再生・停止できます。</p>
 <p>自動ツアーは橋から大階段まで進み、西テラスと城壁の道に切り替わります。波のボタンで干潮と満潮、太陽のボタンで昼・夕暮れ・夜を切り替えられます。</p>
 <p>Blender × Three.js による屋外の再構成です。散策マップの「お店」から、実在する店の前に移動できます。「窓を見上げる」で上階に視線を移し、窓割りの参考にした店を表示します。店の位置、窓割り、看板は地図や写真、映像から復元した概略です。屋根、植生、潮位、光にも推定や演出を含みます。</p><p>店舗位置 © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>（ODbL）</p>
 <p class="credits">作者　<a href="https://x.com/mshk" target="_blank" rel="noopener noreferrer"><svg class="x-symbol" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M2 2h6.2l5.1 7L19.4 2h2.2l-7.3 8.36L22.7 22h-6.2l-5.63-7.73L4.12 22H1.9l7.94-9.11L2 2Zm3.25 1.62 12.04 16.76h2.2L7.42 3.62H5.25Z"/></svg>@mshk  ↗</a><br>クレジット　Codex Astra 6.3<br>音楽　湾のひかりのワルツ / Lumière sur la baie – Valse<br>${repository}</p>
 <p><a href="https://geoservices.ign.fr/" target="_blank" rel="noopener">IGN</a> · BD TOPO®, BD ORTHO®, LiDAR HD<br>取得 2026.12.13 ／ Licence Ouverte 2.0<br>空と建材 · <a href="https://polyhaven.com/" target="_blank" rel="noopener">Poly Haven</a> ／ CC0</p>`)
 function visit(k:number){
  const store=stores[k]
  const [x,z,y,a,b]=data.signs[store.id]
  go(store.point<1262?2:store.point<1610?3:4)
  index=store.point-(({18:4,5:2,77:6,80:-4,35:4,72:6,32:6,15:8,40:7,57:7,28:7,66:5} as Record<number,number>)[store.id]??6)
  const dir=at(0,index+10).sub(at(0,index-4))
  const ang=Math.atan2(dir.x,-dir.z),p=at(0,index)
  lateral=Math.sign((p.x-x)*Math.cos(ang)+(p.z-z)*Math.sin(ang))*(Math.abs(index-1310)<18||Math.abs(index-1662)<18?.44:.715)
  p.x+=lateral*Math.cos(ang);p.z+=lateral*Math.sin(ang)
  const dx=x-b*.22-p.x,dz=z+a*.22-p.z
  const delta=Math.atan2(dx,-dz)-ang
  yaw=Math.atan2(Math.sin(delta),Math.cos(delta))
  tilt=Math.atan2(y-p.y-1.655+.30,Math.hypot(dx,dz))-Math.atan2(dir.y,Math.hypot(dir.x,dir.z))*.69
  looking=true;low=tilt;highAngle=Math.min(1.2,tilt+(store.id===32?.40:.57))
  const match=layouts.find(r=>r.bays.some(id=>id===store.id))
  if(match){
   // Aim at the actual opening above the selected bay, even on a steep street.
   const first=match.openings.filter(q=>q.level===0)
   const upper=match.openings.some(q=>q.level>0)
   if(first.length){
    const distance=(q:typeof first[number])=>Math.hypot(q.center[0]-x,q.center[1]-z)
    const q=first.sort((a,b)=>distance(a)-distance(b))[0]
    const rise=q.sill+.5*q.h+(upper?.73:0)-p.y-1.655
    highAngle=clamp(Math.atan2(rise,Math.hypot(x-p.x,z-p.z))-Math.atan2(dir.y,Math.hypot(dir.x,dir.z))*.69,tilt+.17,1.23)
   }else highAngle=tilt+.20
  }
  shopLabel=store.ja
  windowLabel=match?(match.source?'窓の推定元　'+match.source:'軒が低いため上階の窓なし'):'写真を参考に個別に再現'
  facade.hidden=false;lookLabel()
  $('name').textContent=store.name
  document.body.classList.add('at-store')
 }
 function directory(shops=false){
  const tabs='<div class="map-tabs"><button id="routes" aria-pressed="'+!shops+'">散策地点</button><button id="stores" aria-pressed="'+shops+'">お店　'+stores.length+'</button></div>'
  const entries=shops?stores.map(({name,ja},i)=>'<button class="place store"><em>'+pad(i+1)+'</em><span>'+name+'</span><small>'+ja+'</small></button>').join(''):
   places.map(([ja,fr],i)=>'<button class="place '+(selected===i?'active':'')+'" data-id="'+i+'"><em>'+pad(i+1)+'</em>'+ja+'<small>'+fr+'</small></button>').join('')
  dialog('散策マップ',tabs+(shops?'<p class="route-note">村の入口から修道院へ。店名を選ぶと店先に移動します。</p>':'')+entries)
  panel.scrollTop=0
  $('stores').onclick=()=>directory(true)
  $('routes').onclick=()=>directory(false)
  document.querySelectorAll<HTMLButtonElement>('.place').forEach((el,i)=>el.onclick=()=>{if(shops)visit(i);else go(i);panel.close()})
 }
 $('map').onclick=()=>directory()
 const ctx=$<HTMLCanvasElement>('mini').getContext('2d')!
 function map(){
  const c=ctx;c.clearRect(0,0,540,540);c.save()
  c.beginPath();c.arc(270,270,249,0,Math.PI*2);c.strokeStyle='#eed9aa36';c.lineWidth=1.5;c.stroke()
  for(let j=0;j<60;j++){
   const a=j*Math.PI/30;c.beginPath();c.moveTo(270+Math.cos(a)*250,270+Math.sin(a)*250);c.lineTo(270+Math.cos(a)*(j%5?244:238),270+Math.sin(a)*(j%5?244:238));c.stroke()
  }
  c.fillStyle='#ffebc4';c.font='26px Georgia';c.textAlign='center';c.fillText('N',270,62)
  if(route===-2){c.translate(270,168);c.scale(.685,.685)}
  else{c.translate(264,217);c.scale(1.26,1.26)}
  const outline=new Path2D('M-129 -51 Q-77 -108 -10 -106 Q85 -119 100 -62 L144 -42 L140 40 Q125 128 29 126 L-44 110 Q-103 92 -115 49 Q-149 12 -129 -51Z')
  c.strokeStyle='#f4e4c680';c.lineWidth=1.6;c.fillStyle='#f4d99d16';c.fill(outline);c.stroke(outline)
  for(let i=1;i<7;i++){c.save();c.scale(1-i*.082,1-i*.082);c.strokeStyle='#e9dab138';c.stroke(outline);c.restore()}
  c.fillStyle='#ffebbb47';c.strokeStyle='#ffedc933';c.lineWidth=.75
  for(const poly of data.outline){
   c.beginPath();for(const [x,z] of poly)c.lineTo(x,z);c.fill();c.stroke()
  }
  if(route===-2){
   c.beginPath()
   for(let j=0;j<=flightSeconds;j+=.5){
    const [x,,z]=flightAt(j);c.lineTo(x,z)
   }
   c.strokeStyle='#ffd081';c.lineWidth=5;c.setLineDash([9,8]);c.stroke();c.setLineDash([])
  }else for(const [i,path] of routes.entries()){
   c.beginPath()
   for(const p of path)if(p.z<153)c.lineTo(p.x,p.z)
   c.strokeStyle=i===route||route===-1&&i===0?'#ffcf77':'#fff5d285';c.lineWidth=3.6;c.stroke()
  }
  for(const [,,r,k] of places.slice(1)){
   const f=r!==2?at(r,k):new T.Vector3(-46,0,10)
   c.beginPath();c.arc(f.x,Math.min(151,f.z),4.3,0,7);c.fillStyle='#fff3dc';c.fill()
  }
  const p=route===-1?new T.Vector3(0,0,151):camera.position
  if(route===-2){c.translate(p.x,p.z);c.scale(1.95,1.95)}
  else c.translate(p.z>151?0:p.x,Math.min(p.z,151))
  c.beginPath();c.arc(0,0,14,0,7);c.fillStyle='#fdc96f66';c.fill()
  c.beginPath();c.arc(0,0,7.5,0,7);c.fillStyle='#ffbf62';c.fill();c.strokeStyle='#fff';c.lineWidth=2.7;c.stroke();c.restore()
 }
 window.addEventListener('keydown',e=>{
  if(panel.open||e.target instanceof Element&&e.target.closest('.repository'))return
  if(e.code==='Space'){e.preventDefault();if(!e.repeat)toggle();return}
  if(['ArrowLeft','ArrowRight'].includes(e.code)&&!e.repeat){advance(e.code==='ArrowRight'?1:-1);return}
  if(!['KeyW','KeyS','KeyA','KeyD','ArrowUp','ArrowDown','ShiftLeft','ShiftRight'].includes(e.code))return
  e.preventDefault()
  if(route===-2){
   if(auto)tour(false)
   jumpFlight((index+(['KeyW','ArrowUp','KeyD'].includes(e.code)?2:-2)+flightSeconds)%flightSeconds);return
  }
  if(route<0)go(1);if(auto)toggle();keys.add(e.code)
 })
 window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',()=>keys.clear())
 for(const [button,key] of [['up','KeyW'],['down','KeyS']]){
  $(button).onpointerdown=e=>{e.preventDefault();$(button).setPointerCapture(e.pointerId);tour(false);keys.add(key)}
  $(button).onlostpointercapture=()=>keys.delete(key)
 }
 const touches=new Map<number,T.Vector2>()
 function magnify(f:number){zoom=clamp(zoom*f,route<0?.63:.78,route<0?1.75:1.46);elev=Math.max(elev,-.10*zoom/Math.max(1,1.14/camera.aspect))}
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,new T.Vector2(e.clientX,e.clientY))}
 canvas.onlostpointercapture=e=>touches.delete(e.pointerId)
 canvas.onpointermove=e=>{
  const point=touches.get(e.pointerId);if(!point)return
  const {clientX:x,clientY:y}=e
  const other=[...touches.values()].find(a=>a!==point)
  if(other)magnify(other.distanceTo(new T.Vector2(x,y))/Math.max(1,point.distanceTo(other)))
  else if(route===-1){orbit-=(x-point.x)*.005;elev=clamp(elev+(y-point.y)*.004,-.10*zoom/Math.max(1,1.14/camera.aspect),1.41)}
  else{aim=null;yaw-=(x-point.x)*.005;tilt=clamp(tilt+(y-point.y)*.004,-1.19,1.26)}
  point.set(x,y)
 }
 canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.0013))}
 const pressed=(...codes:string[])=>Number(codes.some(k=>keys.has(k)))
 let last=performance.now(),mapTime=-1,elapsed=0
 function frame(now:number){
  const delta=(now-last)/1000,dt=Math.min(delta,.08);last=now;elapsed+=dt
  const speed=auto?(route===0&&index<1050?3.35:1.72):pressed('ShiftLeft','ShiftRight')?5.8:2.4
  const forward=auto?1:pressed('KeyW','ArrowUp')-pressed('KeyS','ArrowDown')
  const side=pressed('KeyD')-pressed('KeyA')
  if(route===-2){
   if(auto&&!document.hidden)index=(sound.flightTime()??(index+Math.min(.24,Math.max(0,delta))))%flightSeconds
   if(auto&&!touches.size){yaw*=Math.exp(-dt*1.7);tilt*=Math.exp(-dt*1.7)}
   fly(camera,index,zoom,yaw,tilt);updateFlight()
  }else if(route===-1){
   const radius=470/zoom*Math.max(1,1.14/camera.aspect)
   camera.position.set(radius*Math.sin(orbit)*Math.cos(elev),63+radius*Math.sin(elev),radius*Math.cos(orbit)*Math.cos(elev))
   camera.lookAt(0,55,0);camera.fov=32.8
  }else{
   camera.fov=68/zoom
   if(route===2){
    if(auto){yaw-=dt*.36;delay+=dt;if(delay>10){go(7,true);requestAnimationFrame(frame);return}}
    if(!auto)tx=clamp(tx+dt*speed*(forward*Math.sin(yaw)+side*Math.cos(yaw)),-53,-35)
    if(!auto)tz=clamp(tz+dt*speed*(-forward*Math.cos(yaw)+side*Math.sin(yaw)),3,19)
    camera.position.set(tx,81.68,tz);camera.rotation.set(tilt,-yaw,0,'YXZ')
   }else{
    if(aim!==null){
     tilt+=(aim-tilt)*(1-Math.exp(-dt*6))
     if(Math.abs(aim-tilt)<.001){tilt=aim;aim=null}
    }
    if(forward&&looking){
     unfocus()
     yaw*=Math.exp(-dt*6);tilt+=(.11-tilt)*(1-Math.exp(-dt*6))
     if(Math.abs(yaw)<.005)looking=false
    }
    const max=routes[route].length-1
    index=clamp(index+forward*dt*speed/.33,0,max)
    const margin=route===0?.79-.31*Math.max(0,1-Math.min(Math.abs(index-1310),Math.abs(index-1662))/18):.79
    lateral=clamp(lateral+side*dt*1.45,-margin,margin)
    if(route===0){
     const id=index<1044?1:index<1262?2:index<1610?3:index<1870?4:5
     if(!looking&&id!==selected)caption(id)
     const gateName=index<1135?["前哨門","PORTE DE L’AVANCÉE"]:index<1169?["大通りの門","PORTE DU BOULEVARD"]:["王の門","PORTE DU ROY"]
     if(!looking&&id===2&&$('name').textContent!==gateName[0]){$('name').textContent=gateName[0];$('french').textContent=gateName[1]}
    }
    const p=at(route,index),a=at(route,index-4),b=at(route,index+10),dir=b.clone().sub(a)
    p.y=(at(route,index-1).y+2*p.y+at(route,index+1).y)*.25+1.655+.014*Math.sin(index*1.54)
    const angle=Math.atan2(dir.x,-dir.z)+(auto&&route===0&&index<813?.38*clamp((813-index)/41,0,1):0)
    camera.position.copy(p);camera.position.x+=lateral*Math.cos(angle);camera.position.z+=lateral*Math.sin(angle)
    const pitch=Math.atan2(dir.y,Math.hypot(dir.x,dir.z))
    camera.rotation.set((auto&&route===0?tourPitch(index)+tilt-.09:tilt)+pitch*.69,-angle-yaw,0,'YXZ')
    if(index===max&&auto){delay+=dt;if(delay>1.9){if(route===0)go(6,true);else{go(0);notice('自動ツアーが終了しました')}}}
   }
  }
  // A larger near plane keeps the depth precision high over the open bay.
  camera.near=route===-1?1.25:route===-2?.07+1.18*T.MathUtils.smoothstep(camera.position.y,42,85):.08
  camera.updateProjectionMatrix();draw(elapsed)
  if(elapsed-mapTime>.12){map();mapTime=elapsed}
  requestAnimationFrame(frame)
 }
 go(0);frame(performance.now())
 $('loading').style.opacity='0';$('loading').style.pointerEvents='none';setTimeout(()=>$('loading').remove(),800)
 Object.assign(window,{walkthrough:{go,at,camera,draw,routes,flightAt,get state(){return {route,index,selected,auto}},setPosition(r:number,i:number){go(r===0?1:7);index=i}}})
}
init().catch(error=>{console.error(error);$('loading').querySelector('p')!.textContent='読み込みに失敗しました。WebGL 2 対応ブラウザーで再度お試しください。'})
