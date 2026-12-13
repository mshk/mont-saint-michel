import * as T from 'three'
import shots from '../data/flight.json'

// Uniform cubic interpolation on a closed path, eight samples per second.
// Position and target have separate tangents so the horizon stays level.
export const flightSeconds=shots.length/8
const routeMarks:[number,string,string][]=[
 [0,'湾から島へ','La baie'],[13,'島への橋','La passerelle'],
 [22,'島の玄関口','L’Avancée'],[31,'赤い日よけの宿','La Mère Poulard'],
 [38,'王の門','Porte du Roy'],[46,'グランド・リュ','Grande Rue'],
 [59,'木組みの商店街','Les boutiques'],[69,'サン・ピエールの宿','Auberge Saint-Pierre'],
 [79,'石畳の坂道','Grande Rue'],[92,'クレープの店先','La Cloche'],
 [104,'サン・ピエール教会','Saint-Pierre'],[115,'大階段へ','Grand Degré'],
 [123,'城壁の上へ','Les remparts'],[130,'北側の修道院','La Merveille'],
 [139,'尖塔と黄金の像','La flèche'],[151,'西テラス上空','Terrasse de l’Ouest'],
 [163,'島を包む海','Le large'],[178,'橋の見える湾','La passerelle']
]
// Keep chapter jumps on the same landmarks when the flight is retimed.
export const chapters=routeMarks.map(([t,ja,fr]):[number,string,string]=>
 [Math.round(t*flightSeconds/192*10)/10,ja,fr])
export function flightAt(time:number){
 const n=shots.length, s=((time*8)%n+n)%n,i=Math.floor(s),u=s-i
 const a=shots[(i+n-1)%n],b=shots[i],c=shots[(i+1)%n],d=shots[(i+2)%n]
 return b.map((v,k)=>v+.5*u*((c[k]-a[k])+u*(2*a[k]-5*v+4*c[k]-d[k]+u*(3*(v-c[k])+d[k]-a[k]))))
}
export function fly(camera:T.PerspectiveCamera,time:number,zoom:number,yaw:number,tilt:number){
 const [x,y,z,tx,ty,tz,fov]=flightAt(time)
 camera.position.set(x,y,z)
 camera.lookAt(tx,ty,tz)
 camera.rotateY(-yaw);camera.rotateX(tilt)
 const ratio=T.MathUtils.clamp(1.12/camera.aspect,1,2.22)
 camera.fov=T.MathUtils.clamp(fov*(1+(Math.sqrt(ratio)-1)*(1-T.MathUtils.smoothstep(fov,54,65)))/zoom,20,87)
}
