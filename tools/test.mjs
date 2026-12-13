import puppeteer from 'puppeteer-core'
const browser=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader','--disable-background-timer-throttling']})
try{
const page=await browser.newPage()
page.on('requestfailed',r=>console.log(r.url().slice(0,95),r.failure()));page.on('pageerror',e=>console.error(e));page.on('console',m=>{if(['error','warning'].includes(m.type())) console.log(m.text().slice(-900),m.location().url?.slice(0,80),m.location().lineNumber)})
await page.setViewport({width:1380,height:856})
await page.goto(process.argv.includes('dev')?'http://127.0.0.1:5173/':pathToFileURL('Mont-Saint-Michel.html').href,{timeout:90000})
await page.waitForFunction(()=>window.walkthrough&&!document.getElementById('loading'),{timeout:90000})
let last=0
for(const i of process.argv.slice(2).length?process.argv.slice(2):['0','3','1','5','6','7']){
 if(i==='dev') continue
 if(i==='mobile') {await page.setViewport({width:390,height:844,isMobile:true,hasTouch:true});await page.waitForFunction(()=>window.walkthrough&&!document.getElementById('loading'),{timeout:90000})}
 if(i==='storesCheck'){
  console.log(await page.evaluate(async()=>{
   const $=id=>document.getElementById(id),app=window.walkthrough
   const wait=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
   const set=new Set()
   for(let k=0;k<23;k++){
    $('map').click();$('stores').click()
    const rows=document.querySelectorAll('.store')
    const name=rows[k].querySelector('span').innerText
    rows[k].click();await wait()
    if($('name').innerText!==name||$('facade').hidden||$('panel').open||!Number.isFinite(app.camera.rotation.x))throw Error('shop '+name)
    set.add(name)
    const pitch=app.camera.rotation.x
    $('facade').click();await wait()
    if(app.camera.rotation.x<=pitch)throw Error('view '+name)
    $('facade').click()
   }
   if(set.size!==23)throw Error('duplicates')
   window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}));await wait()
   window.dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'}))
   if(!$('facade').hidden||document.body.classList.contains('at-store'))throw Error('exit')
   return '23 shop jumps, window angles and return to walk OK'
  }));continue
 }
 if(i==='verify'){
  const result=await page.evaluate(async()=>{
   const app=window.walkthrough,wait=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
   const click=id=>document.getElementById(id).click()
   const key=(code,kind)=>window.dispatchEvent(new KeyboardEvent(kind,{code}))
   app.go(0);click('tour');await wait()
   if(!app.state.auto||app.state.index<=655)throw Error('play')
   click('tour');const p=app.state.index;key('KeyW','keydown');await wait();key('KeyW','keyup')
   if(app.state.index<=p||app.state.auto)throw Error('walk')
   click('map');document.querySelectorAll('.place')[5].click();await wait()
   if(app.state.selected!==5)throw Error('jump')
   app.setPosition(0,2080);await wait()
   const y=app.camera.position.y
   if(Math.abs(y-51.125)>.4)throw Error('ground')
   click('tour');await new Promise(r=>setTimeout(r,4100));if(app.state.route!==2)throw Error('terrace')
   app.setPosition(1,821);click('tour');await new Promise(r=>setTimeout(r,4100));if(app.state.route!==-1)throw Error('end')
   return {y,state:app.state}
  })
  console.log(result);continue
 }
 await page.evaluate(async i=>{const a=window.walkthrough;if(i==='windows'){
  document.getElementById('facade').click()
  await new Promise(r=>setTimeout(r,1200))
 }else if(i.startsWith('shop')){
  document.getElementById('map').click()
  document.getElementById('stores').click()
  if(i!=='shops') document.querySelectorAll('.store')[Number(i.slice(4))-1].click()
 }else if(i.includes('_')){const [r,n]=i.split('_').map(Number);a.setPosition(r,n)}else if(i==='mobile')a.go(0);else if(i==='tide'){document.getElementById('tide').click()}else if(i==='sunset'){document.getElementById('time').click()}else if(i==='night'){document.getElementById('time').click();document.getElementById('time').click()}else a.go(Number(i));await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))},i)
 if(i.startsWith('shop'))last=i
 await page.screenshot({path:'.tools/view'+(i==='windows'?last+'up':i)+'.jpg',quality:93})
 console.log('saved',i)
}
}finally{
 await Promise.all((await browser.pages()).map(page=>page.close().catch(()=>{})))
 await browser.close()
}
import {pathToFileURL} from 'node:url'
