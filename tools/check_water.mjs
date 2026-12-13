import puppeteer from 'puppeteer-core'
import {pathToFileURL} from 'node:url'
const browser=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader','--mute-audio']})
try{
 for(const file of process.argv.slice(2).concat(['Mont-Saint-Michel.html'])){
  const page=await browser.newPage()
  page.on('pageerror',e=>console.log(e.message))
  await page.setViewport({width:860,height:540})
  await page.goto(pathToFileURL(file).href,{timeout:90000})
  await page.waitForFunction(()=>window.walkthrough&&!document.getElementById('loading'),{timeout:90000})
  const results=await page.evaluate(()=>{
   const a=window.walkthrough,gl=document.getElementById('bay').getContext('webgl2')
   const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight
   const metrics=[]
   for(const moving of [false,true]){
    let prev=null,pixels=0,large=0,abs=0,max=0
    for(let i=0;i<12;i++){
     const x=312+(moving?i*.68:0)
     a.camera.position.set(x,97,374);a.camera.lookAt(x-110,2.83,330)
     a.camera.fov=29;a.camera.updateProjectionMatrix();a.draw(1+i/30)
     const cur=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,cur)
     if(prev)for(let k=0;k<cur.length;k+=4){
      const d=Math.abs(cur[k+1]-prev[k+1])
      abs+=d;pixels++;if(d>=24)large++
      max=Math.max(max,d)
     }
     prev=cur
    }
    metrics.push({moving,max,large,mean:abs/pixels})
   }
   return metrics
  })
  console.log(file,results)
  await page.close()
 }
}finally{await browser.close()}
