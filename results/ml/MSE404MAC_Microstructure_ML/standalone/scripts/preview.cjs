// Optional review with Chromium, Playwright and sharp. No external assets.
const {chromium}=require('playwright'), sharp=require('sharp'), fs=require('fs'),path=require('path');
const {pathToFileURL}=require('url');
const q=path.resolve(process.argv[2]);
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-sync']});
try{
 for (const loc of ['figures','EBSD/W01','EBSD/W03','EBSD/W05']){
 const p=path.resolve(__dirname,'..',loc);
 for (let f of fs.readdirSync(p).filter(f=>f.endsWith('.svg'))){
   let pg=await b.newPage({viewport:{width:990,height:950},deviceScaleFactor:1.48});
   await pg.route('**/*',r=>r.request().url().startsWith('file:')?r.continue():r.abort());
   await pg.goto(pathToFileURL(path.join(p,f)).href);await pg.evaluate(()=>document.fonts.ready);
   await pg.locator('svg').screenshot({path:path.join(q,'svg'+f.slice(0,f.startsWith('W')?6:2)+'.png')});await pg.close();
   let src=path.join(p,f.replace('.svg','.png')),meta=await sharp(src).metadata();
   if(meta.density<300)throw Error('resolution');console.log(f,meta.width,meta.height,meta.density);
   await sharp(src).resize(920).png().toFile(path.join(q,'png'+f.slice(0,f.startsWith('W')?6:2)+'.png'));
 }
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
