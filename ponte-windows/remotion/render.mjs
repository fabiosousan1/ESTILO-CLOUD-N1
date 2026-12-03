import {bundle} from '@remotion/bundler';
import {selectComposition,renderMedia} from '@remotion/renderer';
import {readFile,mkdtemp,copyFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const [input,plan,output]=process.argv.slice(2);
if(!input||!plan||!output)throw Error('Usage: node render.mjs input.mp4 plan.json output.mp4');
const props=JSON.parse(await readFile(plan,'utf8'));
if(!Number.isFinite(props.duration)||props.duration<=0||!Array.isArray(props.words))throw Error('Invalid plan');
const tmp=await mkdtemp(join(tmpdir(),'remake-vision-'));
let serveUrl;
try{
 await copyFile(resolve(input),join(tmp,'input.mp4'));
 const inputProps={...props,source:'input.mp4'};
 serveUrl=await bundle({entryPoint:join(dirname(fileURLToPath(import.meta.url)),'src/index.jsx'),publicDir:tmp});
 const composition=await selectComposition({serveUrl,id:'RemakeVision',inputProps});
 await renderMedia({serveUrl,composition,inputProps,codec:'h264',outputLocation:resolve(output),concurrency:1});
}finally{await rm(tmp,{recursive:true,force:true});if(serveUrl&& !serveUrl.startsWith('http'))await rm(serveUrl,{recursive:true,force:true});}
