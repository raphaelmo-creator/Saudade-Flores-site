const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,mode,a,b,step]=process.argv;const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/reel.html');const w=await p.evaluate(()=>ready);if(mode=='still')console.log('largos',JSON.stringify(w));
const dir=__dirname+'/'+(mode=='still'?'st':'fr');fs.mkdirSync(dir,{recursive:true});
if(mode=='still'){let i=0;for(const t of a.split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`${dir}/${String(i++).padStart(2,'0')}.jpg`,type:'jpeg',quality:85})}}
else for(let f=+a;f<1395;f+=+b){if(fs.existsSync(`${dir}/${String(f).padStart(4,'0')}.jpg`))continue;await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:`${dir}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}
await br.close()})()
