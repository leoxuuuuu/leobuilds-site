import {createServer} from 'node:http';
import {createReadStream, readFileSync, statSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {extname, resolve, sep} from 'node:path';

const root = fileURLToPath(new URL('.', import.meta.url));
const publicRoot = resolve(root, 'public');
const index = readFileSync(resolve(root,'index.html'),'utf8')
  .replace('</head>','<meta name="offline-workbench" content="true"></head>');
const mime = {
  '.html':'text/html; charset=utf-8', '.js':'text/javascript; charset=utf-8',
  '.css':'text/css; charset=utf-8', '.json':'application/json', '.png':'image/png',
  '.jpg':'image/jpeg', '.glb':'model/gltf-binary', '.pdf':'application/pdf', '.mp4':'video/mp4'
};

export const server = createServer((request, response) => {
  let pathname;
  try {
    pathname = decodeURIComponent(new URL(request.url,'http://127.0.0.1').pathname);
  } catch {
    response.writeHead(400).end();
    return;
  }
  if (pathname === '/' || pathname === '/index.html') {
    response.writeHead(200,{'content-type':mime['.html']}).end(request.method === 'HEAD' ? undefined : index);
    return;
  }
  const base = /^\/(assets\/|projects\.json$)/.test(pathname) ? publicRoot : resolve(root);
  const path = resolve(base, '.' + pathname);
  let stats;
  try {
    if (!path.startsWith(base + sep)) throw new Error();
    stats = statSync(path);
    if (!stats.isFile()) throw new Error();
  } catch {
    response.writeHead(404).end('File not found');
    return;
  }
  const headers = {'content-type':mime[extname(path)] || 'application/octet-stream','accept-ranges':'bytes'};
  const range = request.headers.range?.match(/^bytes=(\d+)-(\d*)$/);
  const start = range ? Number(range[1]) : 0;
  const end = range && range[2] ? Math.min(Number(range[2]), stats.size-1) : stats.size-1;
  if (start > end) {
    response.writeHead(416,{'content-range':'bytes */' + stats.size}).end();
    return;
  }
  headers['content-length'] = end-start+1;
  if (range) headers['content-range'] = 'bytes ' + start + '-' + end + '/' + stats.size;
  response.writeHead(range ? 206 : 200, headers);
  if (request.method === 'HEAD') response.end();
  else createReadStream(path,{start,end}).pipe(response);
});

const port = Number(process.env.WORKBENCH_PORT || 4173);
server.listen(port,'127.0.0.1',() => console.log('Workbench at http://127.0.0.1:' + server.address().port));
