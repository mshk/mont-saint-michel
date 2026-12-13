import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {mkdirSync} from 'node:fs'
import puppeteer from 'puppeteer-core'

const target=process.argv[2]||pathToFileURL('Mont-Saint-Michel.html').href
const repo='https://github.com/mshk/mont-saint-michel'
const command='git clone '+repo+'.git'
const errors=[]
mkdirSync('.tools',{recursive:true})
const browser=await puppeteer.launch({
 executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
 headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader','--mute-audio']
})
try{
 const page=await browser.newPage()
 page.on('response',r=>{if(r.status()>=400)errors.push([r.status(),r.url().slice(0,120)])})
 page.on('pageerror',err=>errors.push(err.message))
 // Capture the supplied command without modifying the system clipboard.
 await page.evaluateOnNewDocument(()=>{
  Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.copied=s}}})
  window.prompt=(_,s)=>{window.fallback=s}
 })
 await page.setViewport({width:1380,height:856})
 await page.goto(target,{timeout:120000})
 await page.waitForFunction(()=>window.walkthrough&&!document.getElementById('loading'),{timeout:120000})
 console.log('Ready',page.url())
 await page.screenshot({path:'.tools/pages.jpg',quality:92})
 assert.equal(await page.$eval('.brand .repository a',a=>a.href),repo)
 await page.click('.brand [data-clone]')
 assert.equal(await page.evaluate(()=>window.copied),command)
 await page.click('#info')
 assert.equal(await page.$eval('.credits .repository a',a=>a.href),repo)
 await page.evaluate(()=>{navigator.clipboard.writeText=async()=>{throw Error('no clipboard')}})
 await page.click('.credits [data-clone]')
 assert.equal(await page.evaluate(()=>window.fallback),command)
 await page.keyboard.press('Escape')
 for(const width of [320,365,390,440,450,640,720,768,960,961,1024,1380]){
  await page.setViewport({width,height:844})
  const ok=await page.evaluate(()=>{
   const box=s=>document.querySelector(s).getBoundingClientRect()
   const r=box('.brand .repository'),n=box('nav')
   return (r.right<n.left||r.top>n.bottom)&&r.left>=0&&r.right<=innerWidth&&box('.byline').right<n.left&&r.width>80
  })
  if(!ok)errors.push('header overflow '+width)
  if(width===390)await page.screenshot({path:'.tools/pages-mobile.jpg',quality:90})
 }
 await page.click('#drone')
 await page.waitForFunction(()=>window.walkthrough.state.index>.5)
 assert.equal(await page.$eval('#flightTime',s=>s.max),'175')
 await page.click('#tour')
 for(const [time,name] of [[36.5,'Porte-du-Roy'],[59.2,'Grande-Rue'],[131.3,'Abbaye'],[155,'Baie']]){
  await page.evaluate(t=>{const s=document.getElementById('flightTime');s.value=t;s.dispatchEvent(new Event('input'))},time)
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
  await page.screenshot({path:'.tools/pages-'+name+'.jpg',quality:92})
 }
 assert.deepEqual(errors,[])
 console.log('Clone command, fallback, header, flight and asset requests OK')
}finally{await browser.close()}
