// Optional maintainer tool; install Playwright + Chromium before regenerating PNG files.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const {chromium}=await import(process.env.PLAYWRIGHT_PACKAGE||'playwright');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const input=path.join(root,'theme/vector-sources'),output=path.join(root,'theme/es-theme-switch2-personal/assets');
const browser=await chromium.launch({headless:true});const page=await browser.newPage();
for(const name of fs.readdirSync(input).filter(x=>x.endsWith('.svg'))){
 const data=fs.readFileSync(path.join(input,name)).toString('base64');
 const png=await page.evaluate(async(data)=>{const im=new Image();im.src='data:image/svg+xml;base64,'+data;await im.decode();const canvas=document.createElement('canvas');canvas.width=im.naturalWidth;canvas.height=im.naturalHeight;canvas.getContext('2d').drawImage(im,0,0);return canvas.toDataURL('image/png').split(',')[1];},data);
 fs.writeFileSync(path.join(output,name.replace('.svg','.png')),Buffer.from(png,'base64'));
}
await browser.close();
