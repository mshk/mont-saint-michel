// Share the audio device, with independent controls and gain envelopes.
export function soundscape(notice:(s:string)=>void,icon:(s:string)=>string){
 const music=document.getElementById('music') as HTMLButtonElement
 const surf=document.getElementById('sound') as HTMLButtonElement
 let audio:AudioContext|undefined,wind:GainNode|undefined
 let song:Promise<AudioBuffer>|undefined
 let player:AudioBufferSourceNode|undefined,level:GainNode|undefined
 let flightOffset=0
 let requested=false,waves=false,manual=false,version=0,started=0,offset=0
 function context(){
  if(!audio)audio=new AudioContext()
  return audio
 }
 function label(button:HTMLButtonElement,on:boolean,name:string){
  button.setAttribute('aria-pressed',String(on))
  button.title=name+(on?'をオフ':'をオン')
  button.setAttribute('aria-label',button.title)
 }
 function change(g:GainNode,to:number,duration:number){
  const now=g.context.currentTime
  g.gain.cancelScheduledValues(now)
  g.gain.setValueAtTime(g.gain.value,now)
  g.gain.linearRampToValueAtTime(to,now+duration)
 }
 function idle(){
  window.setTimeout(()=>{if(!requested&&!waves&&audio?.state==='running')void audio.suspend()},800)
 }
 function buildWind(ctx:AudioContext){
  const wind=ctx.createGain();wind.gain.value=0;wind.connect(ctx.destination)
  const buf=ctx.createBuffer(1,ctx.sampleRate*7,ctx.sampleRate),samples=buf.getChannelData(0)
  for(let i=0;i<samples.length;i++)samples[i]=Math.random()*2-1
  for(const [hz,rate,gain] of [[370,.103,.14],[1250,.164,.038],[176,.062,.165]]){
   const src=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),volume=ctx.createGain(),osc=ctx.createOscillator(),depth=ctx.createGain()
   src.buffer=buf;src.loop=true;filter.frequency.value=hz;volume.gain.value=gain;depth.gain.value=gain*.61
   osc.frequency.value=rate;osc.connect(depth).connect(volume.gain);src.connect(filter).connect(volume).connect(wind)
   osc.start();src.start(0,rate*6)
  }
  return wind
 }
 function balance(){
  if(wind)change(wind,waves?(requested?.40:.72):0,.48)
 }
 surf.onclick=async()=>{
  const ctx=context();await ctx.resume();wind??=buildWind(ctx)
  waves=!waves;balance();label(surf,waves,'環境音');surf.innerHTML=icon(waves?'on':'sound')
  idle()
 }
 async function decode(ctx:AudioContext){
  const uri=(window as any).assets?.['baie.mp3']||'./baie.mp3'
  const buffer=await ctx.decodeAudioData(await (await fetch(uri)).arrayBuffer())
  // The MP3 includes one extra second of the previous and next pass. Blend
  // corresponding samples so even a decoder with extra delay has no seam.
  const n=buffer.sampleRate,cut=97*n,fade=Math.round(n*.32)
  if(buffer.length<cut+fade)throw Error('Incomplete music loop')
  for(let c=0;c<buffer.numberOfChannels;c++){
   const a=buffer.getChannelData(c)
   for(let i=0;i<fade;i++){
    const w=.5-.5*Math.cos(i*Math.PI/(fade-1))
    a[n+i]=a[cut+i]*(1-w)+a[n+i]*w
   }
  }
  return buffer
 }
 async function play(on:boolean){
  const id=++version
  requested=on;label(music,on,'BGM');balance()
  if(!on){
   if(player&&level&&audio){
    offset=(offset+audio.currentTime-started)%96
    change(level,0,.48);player.stop(audio.currentTime+.5);player=undefined
   }
   idle();return
  }
  try{
   const ctx=context()
   await ctx.resume()
   if(id!==version)return
   const buffer=await (song??=decode(ctx))
   if(id!==version)return
   player=ctx.createBufferSource();player.buffer=buffer
   player.loopStart=1;player.loopEnd=97;player.loop=true
   level=ctx.createGain();level.gain.value=0
   player.connect(level).connect(ctx.destination)
   started=ctx.currentTime;player.start(started,1+offset)
   change(level,.49,.65)
  }catch(e){
   if(id===version){console.error(e);song=undefined;void play(false);notice('BGMを再生できませんでした')}
  }
 }
 label(music,false,'BGM');label(surf,false,'環境音')
 music.onclick=()=>{manual=true;void play(!requested);notice(requested?'♪　湾のひかりのワルツ':'BGM オフ')}
 return {
  drone(active:boolean,time=0){
   if(manual)return
   if(active){flightOffset=time;offset=time%96;void play(true)}else if(requested)void play(false)
  },
  flightTime(){
   if(manual||!requested||!audio||!player)return undefined
   return flightOffset+Math.max(0,audio.currentTime-started)
  }
 }
}
