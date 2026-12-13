import {readFileSync as read,writeFileSync,readdirSync} from 'node:fs'
const files=readdirSync('dist/assets/')
const file=ext=>files.find(f=>f.endsWith(ext))
const inline=(name,mime)=>'data:'+mime+';base64,'+read('dist/'+name).toString('base64')
const assets={}
for(const f of readdirSync('dist'))if(/(-n|dusk|clouds|cliff|sand)\.jpg$|paths\.json|mont\.glb/.test(f))assets[f]=inline(f,f.endsWith('.jpg')?'image/jpeg':'application/octet-stream')
assets['baie.mp3']=inline('baie.mp3','audio/mpeg')
let html=read('dist/index.html','utf8')
let js=read('dist/assets/'+file('.js'),'utf8').replaceAll('</script','<\\/script')
const css=read('dist/assets/'+file('.css'),'utf8').replace('/assets/'+file('.woff2'),inline('assets/'+file('.woff2'),'font/woff2'))
html=html.replace(/<script type="module"[^>]*><\/script>/,'').replace(/<link rel="stylesheet"[^>]*>/,()=>'<style>'+css+'</style>').replace('</body>',()=>'<script>window.assets='+JSON.stringify(assets)+'</script><script type="module">'+js+'</script></body>')
const licenses=read('public/LICENSES.txt','utf8')+'\n'+read('public/credits.json','utf8')
writeFileSync('Mont-Saint-Michel.html',html.replace('</body>',()=>'<script type="text/plain" id="licenses">'+licenses+'</script></body>'))
