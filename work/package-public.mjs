import { readFile, writeFile, mkdir, copyFile, stat } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { createHash } from 'node:crypto';
import { gzip } from 'node:zlib';
import { promisify } from 'node:util';
const project = resolve('workbench');
const dist = resolve('sites/leo-xu-workbench/dist');
await mkdir(dist, {recursive: true});
const read = path => readFile(resolve(project,path),'utf8');
const model = await readFile(resolve(project,'public/assets/workshop.glb'));
const version = createHash('sha256').update(model).update(await read('src/main.js'))
  .update(await read('src/local-scene.js')).update(await read('src/style.css')).update(await read('public/projects.json')).update(await read('public/employers.json').catch(()=>'')).digest('hex').slice(0,12);
const entry = (await read('index.html'))
  .replace('href="./src/style.css"', `href="./src/style.css?v=${version}"`)
  .replace('src="./assets/view-wide.jpg"', `src="./assets/view-wide.jpg?v=${version}"`)
  .replace('<script type="module" src="./src/main.js"></script>', `<meta name="offline-workbench" content="true">\n  <meta name="workbench-compressed" content="${version}">\n  <script type="module" src="./src/main.js?v=${version}"></script>`);
await writeFile(resolve(dist,'index.html'),entry);
const config = JSON.parse(await read('public/projects.json'));
const cameras = JSON.parse(await read('public/assets/cameras.json'));
const assets = new Set(['./assets/workshop.glb','./assets/workshop.png','./assets/hotspots.json','./assets/cameras.json']);
for(const key of Object.keys(cameras)) if(key!=='overview') assets.add('./assets/view-'+key+'.jpg');
for(const project of [...config.projects,config.profile]){
  const media = [...(project.media ?? []),...(project.sections ?? []).flatMap(section=>section.media ?? [])];
  for(const item of media) for(const path of [item.src,item.poster]) if(path?.startsWith('./')) assets.add(path);
  for(const link of project.links ?? []) if(link.url.startsWith('./')) assets.add(link.url);
}
let employers = {};
try { employers = JSON.parse(await read('public/employers.json')); } catch {}
const projectText = new Map(config.projects.map(p => [p.id, [p.summary,p.role,p.team,p.result].filter(Boolean).join('\n').toLowerCase()]));
for (const [code, entry] of Object.entries(employers)) {
  for (const id of entry.projects ?? []) if (!projectText.has(id.replace(/^project-/,''))) console.warn(`Warning: employer "${code}" lists unknown project ${id}`);
  for (const [id, phrases] of Object.entries(entry.highlights ?? {})) for (const phrase of phrases)
    if (!(projectText.get(id.replace(/^project-/,'')) ?? '').includes(phrase.toLowerCase())) console.warn(`Warning: employer "${code}" highlight not found in ${id}: "${phrase}"`);
}
const files = ['projects.json','employers.json','privacy.html',...assets];
for(const path of files){
  const target = resolve(dist,path);
  await mkdir(dirname(target),{recursive:true});
  await copyFile(resolve(project,'public',path),target);
  if((await stat(target)).size > 25*1024*1024) throw Error('Oversize asset '+path);
}
const modelPath = resolve(dist,'assets/workshop.glb');
const compressed = await promisify(gzip)(model,{level:9});
await writeFile(modelPath+'.gz',compressed);
console.log('Compressed model:', compressed.length, 'bytes.');
await mkdir(resolve(dist,'src'),{recursive:true});
for(const name of ['style.css','main.js','local-scene.js','lakeshore.js','photography.js']){
  await copyFile(resolve(project,'src',name), resolve(dist,'src',name));
}
console.log('Prepared',config.projects.length,'projects and',assets.size,'public assets.');
