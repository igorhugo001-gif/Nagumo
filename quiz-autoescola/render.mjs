// node render.mjs <dados.json> <saida.mp4|pasta> [t1,t2...]  (com tempos: gera quadros de teste)
import {createRequire} from 'module';import fs from 'fs';import {spawn} from 'child_process';
const {chromium}=createRequire(import.meta.url)('playwright');
const [,,dj,out,ts]=process.argv,d=JSON.parse(fs.readFileSync(dj)),FPS=24,b=await chromium.launch();
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+import.meta.dirname+'/pagina.html');await p.evaluate(d=>load(d),d);return p};
const shot=async(p,t)=>{await p.evaluate(t=>draw(t),t);return p.screenshot({type:'jpeg',quality:93})};
if(ts){const p=await mk();for(const t of ts.split(','))fs.writeFileSync(`${out}/${d.id}_${t}.jpg`,await shot(p,+t))}
else{const N=Math.ceil(d.tm.total*FPS),K=4,ps=await Promise.all(Array.from({length:K},mk));
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','19','-preset','fast',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<N;i+=K){const fr=await Promise.all(ps.map((p,j)=>i+j<N?shot(p,(i+j)/FPS):null));for(const f of fr)if(f&&!ff.stdin.write(f))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close();
