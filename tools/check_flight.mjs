import puppeteer from 'puppeteer-core'
import {pathToFileURL} from 'node:url'
const browser=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader','--mute-audio']})
const errors=[]
try{
 const page=await browser.newPage()
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-250))})
 await page.setViewport({width:1380,height:856})
 await page.evaluateOnNewDocument(()=>{
  window.sources=[]
  const start=AudioBufferSourceNode.prototype.start
  AudioBufferSourceNode.prototype.start=function(...args){window.sources.push(this);return start.apply(this,args)}
 })
 await page.goto(pathToFileURL('Mont-Saint-Michel.html').href,{timeout:90000})
 await page.waitForFunction(()=>window.walkthrough&&!document.getElementById('loading'),{timeout:90000})
 const screen=async label=>{await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.screenshot({path:'.tools/'+label+'.jpg',quality:93})}
 await screen('opening')
 await page.click('#tide');await screen('high-water')
 await page.click('#tide');await screen('low-water')
 await page.click('#drone')
 await page.waitForFunction(()=>window.sources.find(s=>s.buffer?.duration>96),{timeout:16000})
 await page.waitForFunction(()=>window.walkthrough.state.index>.08)
 console.log('music',await page.evaluate(()=>{
  const song=window.sources.find(s=>s.buffer?.duration>96)
  const a=song.buffer.getChannelData(0),sr=song.buffer.sampleRate
  if(song.playbackRate.value!==1||!song.loop||song.loopEnd-song.loopStart!==96||song.context.state!=='running')throw Error('loop')
  const step=Math.abs(a[97*sr-1]-a[sr])
  if(step>.05)throw Error('seam')
  return [sr,song.buffer.duration,step]
 }))
 await page.evaluate(async()=>{
  const $=id=>document.getElementById(id),a=window.walkthrough
  if(a.state.route!==-2||!a.state.auto||a.state.index<=0)throw Error('launch')
  if(!document.querySelector('.byline .x-symbol')||document.querySelector('.byline a').href!=='https://x.com/mshk'||!document.querySelector('.byline').innerText.includes('Codex Astra 6.3'))throw Error('author')
  $('tour').click()
  if(a.state.auto)throw Error('pause')
  if(+$('flightTime').max!==175||!$('stamp').textContent.endsWith('2:55'))throw Error('duration')
  if(a.flightAt(175).some((v,i)=>v!==a.flightAt(0)[i]))throw Error('flight loop')
  $('next').click();if(a.state.index!==11.8)throw Error('next')
  $('prev').click();if(a.state.index!==0)throw Error('previous')
  $('sound').click();$('music').click()
 })
 await page.waitForFunction(()=>window.sources.length>=5)
 await page.click('#sound')
 await page.waitForFunction(()=>getComputedStyle(document.getElementById('notice')).opacity==='0')
 for(const k of [0,9,16,22,23.5,26,30,33,37,40,42,44,49,53,56.5,59,62,65,70,83,94,101,117,124,128,132,140,144,148,157,170,180,192]){
  await page.evaluate(t=>{const s=document.getElementById('flightTime');s.value=String(t);s.dispatchEvent(new Event('input'))},Math.round(k*175/192*10)/10)
  await screen('flight'+k)
 }
 await page.click('#tour')
 await page.waitForFunction(()=>window.walkthrough.state.index<2)
 await page.click('#drone')
 await page.evaluate(()=>{
  const a=window.walkthrough
  if(a.state.route!==-1||a.state.auto)throw Error('exit')
  a.setPosition(0,1427)
 })
 await page.click('#drone');await page.keyboard.press('Escape')
 await page.evaluate(()=>{
  const a=window.walkthrough
  if(a.state.route!==0||a.state.index!==1427)throw Error('restore')
  if(document.getElementById('music').getAttribute('aria-pressed')!=='true')throw Error('music independent')
  document.getElementById('music').click()
  a.go(0)
 })
 await page.setViewport({width:390,height:844})
 await screen('mobile-opening')
 await page.click('#drone')
 await page.evaluate(()=>{const s=document.getElementById('flightTime');s.value='59.2';s.dispatchEvent(new Event('input'))})
 await screen('mobile-flight')
 for(const width of [320,365,390,425,720,768,980,1370]){
  await page.setViewport({width,height:844})
  const ok=await page.evaluate(()=>{
   const box=sel=>document.querySelector(sel).getBoundingClientRect()
   return box('.brand').right<box('nav').left&&box('#drone').right<=innerWidth&&box('.byline a').width>0&&box('.byline .x-symbol').width>0
  })
  if(!ok)errors.push('UI overflow '+width)
 }
 if(errors.length)throw Error(errors.join(' / '))
 console.log('Drone, BGM, credits and controls OK')
}finally{
 await Promise.all((await browser.pages()).map(p=>p.close().catch(()=>{})))
 await browser.close()
}
