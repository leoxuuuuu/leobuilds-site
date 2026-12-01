import {readFile, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const here = fileURLToPath(new URL('.',import.meta.url));
const at = (path) => resolve(here,path);
const read = (path) => readFile(at(path),'utf8');
const [template,styles,main,renderer,photography,lakeshore,projectText] = await Promise.all(
  ['index.html','src/style.css','src/main.js','src/local-scene.js','src/photography.js','src/lakeshore.js','public/projects.json'].map(read));
const {projects,profile} = JSON.parse(projectText);
const paths = new Set(['./projects.json','./assets/hotspots.json','./assets/workshop.glb','./assets/cameras.json']);
for (const key of Object.keys(JSON.parse(await read('public/assets/cameras.json')))) {
  if(key!=='overview') paths.add('./assets/view-'+key+'.jpg');
}
for (const {links,media,sections} of [...projects,profile]) {
  for (const {src,poster} of [...(media ?? []),...(sections ?? []).flatMap(section=>section.media ?? [])]) {
    if (src.startsWith('./')) paths.add(src);
    if (poster?.startsWith('./')) paths.add(poster);
  }
  for (const {url} of links ?? []) if (url.startsWith('./')) paths.add(url);
}
const mime = {json:'application/json',glb:'model/gltf-binary',png:'image/png',jpg:'image/jpeg',pdf:'application/pdf',mp4:'video/mp4',stl:'model/stl',f3d:'application/octet-stream'};
const assets = Object.fromEntries(await Promise.all([...paths].map(async (path) => {
  const bytes = await readFile(at('public/' + path.slice(2)));
  return [path,[mime[path.split('.').at(-1)],bytes.toString('base64')]];
})));
const bootstrap = `
const files = ${JSON.stringify(assets)};
const urls = new Map();
globalThis.workbenchAsset = (path) => {
  if (!Object.hasOwn(files,path)) return undefined;
  if (!urls.has(path)) {
    const [type,encoded] = files[path];
    const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) : Uint8Array.from(atob(encoded),c => c.charCodeAt(0));
    urls.set(path,URL.createObjectURL(new Blob([bytes],{type})));
  }
  return urls.get(path);
};
globalThis.workbenchRenderer = (() => {
${photography.replaceAll('export ','')}
${lakeshore.replaceAll('export ','')}
${renderer.replace(/^import [^;]+;/gm,'').replace('export async function createScene','async function createScene')}
return {createScene};
})();
${main}`;
const cover = 'data:image/jpeg;base64,'+assets['./assets/view-wide.jpg'][1];
const html = template.replace('<link rel="stylesheet" href="./src/style.css">',() =>
  '<meta name="offline-workbench" content="true">\n<style>\n' + styles + '\n</style>')
  .replace('<script type="module" src="./src/main.js"></script>','')
  .replace('src="./assets/view-wide.jpg"',() => 'src="' + cover + '"')
  .replace('</body>',() => '<script type="module">\n' + bootstrap.replaceAll('</script','<\\/script') + '\n</script>\n</body>');
const target = process.argv[2] ? resolve(process.argv[2]) : at('Open-Workbench.html');
await writeFile(target,html);
console.log('Wrote ' + target);
