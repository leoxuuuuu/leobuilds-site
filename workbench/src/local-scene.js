// Offline renderer for the uncompressed GLB produced by scene/build.py.
// The Vite build also supports the Three.js renderer in three-scene.js.
import {loadPhotographs} from './photography.js';
import {lakeshoreShader} from './lakeshore.js';
const stationIds = ['stem','ftc','analyzer','motiontrack','printer','bike','uwasic','livery','profile','marker','cpr'];
const vertexShader = `#version 300 es
  layout(location=0) in vec3 position;
  in vec3 normal;
  in vec2 texcoord;
  in vec4 lighting;
  uniform mat4 world,viewProjection;
  uniform vec3 flexOffset;
  uniform int flex;
  out vec3 n;
  out vec2 uv;
  out vec3 irradiance;
  out vec2 groundPosition;
  void main(){
    vec4 placed=world*vec4(position,1.);
    if(flex==1)placed.xyz+=flexOffset*(1.-smoothstep(1.35,3.55,-placed.z));
    else if(flex==2)placed.xyz+=flexOffset*(1.-smoothstep(.12,1.,distance(placed.xyz,vec3(5.06,3.25,-2.70))));
    gl_Position=viewProjection*placed;
    groundPosition=placed.xz;
    n=mat3(world)*normal;uv=texcoord;irradiance=lighting.rgb;
  }`;
const fragmentShader = `#version 300 es
  precision highp float;
  in vec3 n, irradiance;
  in vec2 uv;
  in vec2 groundPosition;
  uniform vec3 color,emission;
  uniform sampler2D image;
  uniform bool textured,baked,picking,garden,awake,painted;
  uniform float objectCode,elapsed;
  uniform int terrain;
  uniform float riderX;
  out vec4 pixel;
  ${lakeshoreShader}
  vec3 srgb(vec3 v){return pow(max(v,vec3(0.)),vec3(1./2.2));}
  void main(){
    if(picking){pixel=vec4(objectCode,0.,0.,1.);return;}
    vec3 c;
    if(garden)c=exterior(uv,elapsed,image);
    else if(textured)c=texture(image,uv).rgb*(awake?1.12:1.);
    else if(baked){
      c=srgb(irradiance);
    }else{
      vec3 normal=normalize(n);
      float light=.62+.19*normal.y+.68*max(0.,dot(normal,normalize(vec3(-.55,1.,.4))));
      c=srgb(color*light+emission*.24);
    }
    if(painted)c*=.79+.23*max(0.,dot(normalize(n),normalize(vec3(-.35,.85,.44))))+.08*max(normalize(n).y,0.);
    if(terrain==3)c=seasonalTrees(c,n,elapsed);
    else if(terrain>0)c=trailSurface(c,groundPosition,elapsed,riderX,terrain==1);
    pixel=vec4(clamp(c,0.,1.),1.);
  }`;

const identity = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
const sum = (a,b) => a.map((v,i) => v+b[i]);
const difference = (a,b) => a.map((v,i) => v-b[i]);
const mix = (a,b,t) => a.map((v,i) => v+(b[i]-v)*t);
const cross = ([a,b,c],[x,y,z]) => [b*z-c*y,c*x-a*z,a*y-b*x];
const dot = (a,b) => a.reduce((total,v,i) => total + v*b[i],0);
const unit = (a) => {
  const length = Math.hypot(...a);
  return a.map((v) => v/length);
};
const clamp = (v,a,b) => Math.max(a, Math.min(b,v));

function multiply(a,b) {
  const out = new Float32Array(16);
  for (let c=0;c<4;c++) {
    for (let r=0;r<4;r++) {
      out[c*4+r] = a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];
    }
  }
  return out;
}

function nodeMatrix(node, translation = node.translation ?? [0,0,0], rotation = node.rotation ?? [0,0,0,1]) {
  if (node.matrix) return node.matrix;
  const [x,y,z,w] = rotation;
  const [sx,sy,sz] = node.scale ?? [1,1,1];
  return [
    sx*(1-2*y*y-2*z*z), sx*2*(x*y+w*z), sx*2*(x*z-w*y),0,
    sy*2*(x*y-w*z), sy*(1-2*x*x-2*z*z), sy*2*(y*z+w*x),0,
    sz*2*(x*z+w*y), sz*2*(y*z-w*x), sz*(1-2*x*x-2*y*y),0,
    ...translation,1
  ];
}

function cameraMatrix({eye,target,lens}, aspect) {
  const halfWidth = 18/lens;
  const z = unit(difference(eye,target));
  const x = unit(cross([0,1,0],z));
  const y = cross(z,x);
  const view = [x[0],y[0],z[0],0, x[1],y[1],z[1],0, x[2],y[2],z[2],0, -dot(x,eye),-dot(y,eye),-dot(z,eye),1];
  const n=.08, f=120;
  const projection = [1/halfWidth,0,0,0, 0,aspect/halfWidth,0,0, 0,0,-(f+n)/(f-n),-1, 0,0,-2*f*n/(f-n),0];
  return multiply(projection,view);
}

function makeProgram(gl,vert=vertexShader,frag=fragmentShader) {
  const program = gl.createProgram();
  for (const [kind,source] of [[gl.VERTEX_SHADER,vert],[gl.FRAGMENT_SHADER,frag]]) {
    const shader = gl.createShader(kind);
    gl.shaderSource(shader,source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
  return program;
}

async function modelBytes(path, compressedPath) {
  if (compressedPath && typeof DecompressionStream === 'function') {
    try {
      const response = await fetch(compressedPath, {priority:'low'});
      if (response.ok && response.body) {
        const decoded = response.body.pipeThrough(new DecompressionStream('gzip'));
        return await new Response(decoded).arrayBuffer();
      }
    } catch {
      // Keep the uncompressed GLB available if the compressed response fails.
    }
  }
  const response = await fetch(path, {priority:'low'});
  if (!response.ok) throw new Error('Workshop model could not load.');
  return response.arrayBuffer();
}

async function loadModel(path, compressedPath) {
  const buffer = await modelBytes(path, compressedPath);
  const header = new DataView(buffer);
  if (header.getUint32(0,true) !== 0x46546c67 || header.getUint32(4,true) !== 2) throw new Error('Expected a GLB version 2 model.');
  const jsonLength = header.getUint32(12,true);
  const model = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,jsonLength)));
  const bin = 28+jsonLength;
  const bytes = (view) => new Uint8Array(buffer,bin+(view.byteOffset ?? 0),view.byteLength);
  return {model,bytes};
}

function stageName(name) {
  if (name?.startsWith('station_')) return name.slice(8);
  if (name?.startsWith('variant_')) return 'analyzer';
  if (name === 'print_head_mesh') return 'printer';
  if (name === 'cnc_head_mesh' || name === 'cnc_hose_flex') return 'stem';
  if (name === 'printer_feed_flex') return 'printer';
  if (name === 'outside_aircraft') return 'livery';
  if (name === 'laptop_display') return 'profile';
  return undefined;
}

export async function createScene({mount,pinNodes,path,compressedPath,choose,reduced,unavailable,resolveAsset}) {
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2',{antialias:true,alpha:false});
  if (!gl) throw new Error('WebGL 2 is unavailable.');
  const [{model,bytes},photos] = await Promise.all([loadModel(path,compressedPath),loadPhotographs(resolveAsset)]);
  const overview=photos.records.wide;
  const program = makeProgram(gl);
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  const attributes = Object.fromEntries(['position','normal','texcoord','lighting'].map((name) => [name,gl.getAttribLocation(program,name)]));
  const uniforms = Object.fromEntries(['world','viewProjection','color','emission','image','textured','picking','objectCode','garden','elapsed','baked','awake','painted','terrain','riderX','flexOffset','flex'].map((name) => [name,gl.getUniformLocation(program,name)]));
  const stageCodes = stationIds;
  const anchors = new Map();
  const vertexBuffers = new Map();
  const indexBuffers = new Map();
  const sizes = {SCALAR:1,VEC2:2,VEC3:3,VEC4:4};

  function bufferFor(index,target) {
    const cache = target === gl.ARRAY_BUFFER ? vertexBuffers : indexBuffers;
    if (!cache.has(index)) {
      const buffer = gl.createBuffer();
      gl.bindBuffer(target,buffer);
      gl.bufferData(target,bytes(model.bufferViews[index]),gl.STATIC_DRAW);
      cache.set(index,buffer);
    }
    gl.bindBuffer(target,cache.get(index));
  }

  function uploadImage(bitmap) {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.generateMipmap(gl.TEXTURE_2D);
    return texture;
  }

  const bitmaps = await Promise.all((model.images ?? []).map((image) =>
    createImageBitmap(new Blob([bytes(model.bufferViews[image.bufferView])],{type:image.mimeType}))));
  let sliceStart = performance.now();
  function yieldIfBusy() {
    if (performance.now()-sliceStart < 12) return;
    return new Promise((resolve) => setTimeout(resolve,0)).then(() => { sliceStart = performance.now(); });
  }
  const textures = [];
  for (const bitmap of bitmaps) {
    textures.push(uploadImage(bitmap));
    bitmap.close();
    await yieldIfBusy();
  }
  const draws = [];
  const rigs = new Map();
  const animatedNodes=new Set((model.animations??[]).flatMap(clip=>clip.channels.map(c=>c.target.node)));
  const branches=[];
  async function traverse(index, parent, movingParent) {
    const node = model.nodes[index];
    const local = nodeMatrix(node);
    const world = multiply(parent,local);
    if (node.name?.startsWith('hotspot_')) anchors.set(node.name.slice(8),Array.from(world.slice(12,15)));
    if (movingParent || animatedNodes.has(index)) {
      movingParent={index,node,parent,movingParent,local,current:world,rest:Array.from(world.slice(12,15)),tracks:[]};
      branches.push(movingParent);
      if(animatedNodes.has(index))rigs.set(index,movingParent);
    }
    if (node.mesh !== undefined) {
      for (const primitive of model.meshes[node.mesh].primitives) {
        const vao = gl.createVertexArray();
        gl.bindVertexArray(vao);
        for (const [semantic,attribute] of [['POSITION','position'],['NORMAL','normal'],['TEXCOORD_0','texcoord'],['COLOR_0','lighting']]) {
          const accessor = model.accessors[primitive.attributes[semantic]];
          if (!accessor || attributes[attribute]<0) continue;
          bufferFor(accessor.bufferView,gl.ARRAY_BUFFER);
          gl.enableVertexAttribArray(attributes[attribute]);
          gl.vertexAttribPointer(attributes[attribute],sizes[accessor.type],accessor.componentType,
            Boolean(accessor.normalized),model.bufferViews[accessor.bufferView].byteStride ?? 0,accessor.byteOffset ?? 0);
        }
        const indices = model.accessors[primitive.indices];
        if (indices) bufferFor(indices.bufferView,gl.ELEMENT_ARRAY_BUFFER);
        const material = model.materials?.[primitive.material] ?? {};
        const pbr = material.pbrMetallicRoughness ?? {};
        const textureSource = model.textures?.[pbr.baseColorTexture?.index ?? material.emissiveTexture?.index]?.source;
        const variant = node.name?.startsWith('variant_') ? node.name.slice(8) : undefined;
        draws.push({vao,indices,count:model.accessors[primitive.attributes.POSITION].count,mode:primitive.mode ?? gl.TRIANGLES,
          name:node.name,world,local,movingParent,variant,baked:material.name==='Baked workshop light',awake:material.name?.includes('About me on laptop'),texture:textures[textureSource],
          painted:/School livery|School gold fin/.test(material.name) && primitive.attributes.NORMAL!==undefined,
          flex:node.name==='cnc_hose_flex'?1:node.name==='printer_feed_flex'?2:0,
          terrain:node.name==='seasonal_trees'?3:node.name==='garden_grade'?(material.name==='Compacted limestone'?2:1):0,
          color:(pbr.baseColorFactor ?? [1,1,1,1]).slice(0,3),code:stageCodes.indexOf(stageName(node.name))+1,
          emission:(material.emissiveFactor ?? [0,0,0]).map((v) => v*(material.extensions?.KHR_materials_emissive_strength?.emissiveStrength ?? 1))});
        await yieldIfBusy();
      }
    }
    for (const child of node.children ?? []) await traverse(child,world,movingParent);
  }
  for (const index of model.scenes[model.scene ?? 0].nodes) await traverse(index,identity,false);
  if (anchors.size !== stageCodes.length) throw new Error('Workshop anchors are incomplete.');

  function floatAccessor(index) {
    const a = model.accessors[index];
    const raw = bytes(model.bufferViews[a.bufferView]);
    return new Float32Array(raw.buffer,raw.byteOffset+(a.byteOffset ?? 0),a.count*sizes[a.type]);
  }

  for (const clip of model.animations ?? []) {
    for(const {target,sampler:index} of clip.channels){
      if(!['translation','rotation'].includes(target.path))continue;
      const sampler=clip.samplers[index],times=floatAccessor(sampler.input);
      rigs.get(target.node).tracks.push({clip:clip.name,path:target.path,times,
        values:floatAccessor(sampler.output),step:sampler.interpolation==='STEP'});
    }
  }
  function sample(track,seconds){
    const {times,values,path,step}=track,size=path==='rotation'?4:3;
    const t=times[0]+seconds;
    let lo=0,hi=times.length-1;
    while(lo+1<hi){const m=(lo+hi)>>1;if(times[m]<=t)lo=m;else hi=m;}
    const blend=step?0:clamp((t-times[lo])/(times[hi]-times[lo]||1),0,1);
    const a=values.subarray(lo*size,(lo+1)*size),b=values.subarray(hi*size,(hi+1)*size);
    const sign=size===4 && a.reduce((sum,v,k)=>sum+v*b[k],0)<0?-1:1;
    const result=Array.from(a,(v,k)=>v*(1-blend)+b[k]*sign*blend);
    return size===4?unit(result):result;
  }
  let elapsed=0,previous,paused=false,planeOffset=11,printOffset=0,forceMotion=false;
  const flightRig=[...rigs.values()].find(rig=>rig.node.name==='livery_flyby');
  const flightPoints=(()=>{
    try{
      const raw=JSON.parse(flightRig?.node.extras?.flight_points ?? 'null');
      const gl=([x,y,z])=>[x,z,-y];
      return raw && {exhaust:raw.exhaust.map(gl),wingtip:raw.wingtip.map(gl),tail:gl(raw.tail),belly:gl(raw.belly)};
    }catch{return null;}
  })();
  const flightClock=()=>(elapsed+planeOffset)%112;
  const aircraftVisible=()=>flightClock()<=75 && !reduced.matches;
  function flightPosition(t){
    const s=clamp(t/75,0,1);
    const x=35-70*s, y=15.2-1.4*Math.sin(Math.PI*2*s), z=5.4+.25*s;
    return [x,z,-y];
  }
  function flightMatrix(t){
    const h=.25,p=flightPosition(t),a=flightPosition(t-h),b=flightPosition(t+h);
    const forward=unit(difference(b,a));
    const accel=difference(sum(a,b),p.map(v=>2*v)).map(v=>v/(h*h));
    const lateral=difference(accel,forward.map(v=>v*dot(accel,forward)));
    const lift=sum([0,1,0],lateral.map(v=>v*26));
    const up=unit(difference(lift,forward.map(v=>v*dot(lift,forward))));
    const nose=forward.map(v=>-v);
    const side=cross(nose,up);
    const [sx,sy,sz]=flightRig.node.scale ?? [1,1,1];
    return [...nose.map(v=>v*sx),0,...up.map(v=>v*sy),0,...side.map(v=>v*sz),0,...p,1];
  }
  const transform=(m,[x,y,z])=>[m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];
  const trails=flightPoints?flightPoints.exhaust.map(()=>[]):[];
  let lastTrailClock=-1;
  function recordTrails(){
    if(!flightPoints)return;
    const clock=flightClock();
    if(clock<lastTrailClock || !aircraftVisible())for(const trail of trails)trail.length=0;
    lastTrailClock=clock;
    if(!aircraftVisible())return;
    flightPoints.exhaust.forEach((point,i)=>{
      const trail=trails[i],last=trail.at(-1);
      if(!last || clock-last.time>.09)trail.push({position:transform(flightRig.current,point),time:clock});
      while(trail.length && clock-trail[0].time>7.5)trail.shift();
    });
  }
  let rideStart=0;
  function animate(){
    for(const branch of branches){
      let pos,rot;
      for(const track of branch.tracks){
        const duration=track.times.at(-1)-track.times[0];
        let t=duration>0?elapsed%duration:0;
        if(track.clip==='Lakeshore flyby')t=Math.min(duration,flightClock());
        if(track.clip==='Lakeside ride' && duration)t=((elapsed-rideStart)%duration+duration)%duration;
        if(track.clip==='Illustrative Print Pass' && duration)t=((elapsed-printOffset)*.73+duration)%duration;
        if(track.path==='rotation')rot=sample(track,t);else pos=sample(track,t);
      }
      const local=branch===flightRig?flightMatrix(Math.min(75,flightClock())):branch.tracks.length?nodeMatrix(branch.node,pos,rot):branch.local;
      branch.current=multiply(branch.movingParent?.current??branch.parent,local);
    }
    recordTrails();
  }
  const printRig=[...rigs.values()].find(rig=>rig.node.name==='print_head');
  const millRig=[...rigs.values()].find(rig=>rig.node.name==='cnc_carriage');
  const offsetOf=(rig)=>rig?[0,1,2].map(i=>rig.current[12+i]-rig.rest[i]):[0,0,0];
  const riderRig=[...rigs.values()].find(rig=>rig.node.name==='shore_cyclist');
  let camera = {...overview};
  let active;
  let variant = 'breadboard';
  let flight;
  let drag;
  let frame;
  let viewProjection = cameraMatrix(camera,1,false);
  let pixel = new Uint8Array(4);
  let dirty = true;
  const resize = new ResizeObserver(() => {
    const dpr = Math.min(devicePixelRatio,1.35,Math.sqrt(1650000/Math.max(1,mount.clientWidth*mount.clientHeight)));
    canvas.width = Math.max(1,Math.round(mount.clientWidth*dpr));
    canvas.height = Math.max(1,Math.round(mount.clientHeight*dpr));
    gl.viewport(0,0,canvas.width,canvas.height);
    dirty = true;
  });
  document.addEventListener('visibilitychange',()=>{previous=performance.now();dirty=true;});
  reduced.addEventListener('change',()=>{if(reduced.matches){elapsed=0;animate();}previous=performance.now();dirty=true;});
  resize.observe(mount);
  mount.replaceChildren(canvas);

  const effectProgram=makeProgram(gl,`#version 300 es
    layout(location=0) in vec3 position;
    layout(location=1) in vec4 tint;
    layout(location=2) in float across;
    uniform mat4 viewProjection;
    uniform float pointScale;
    out vec4 shade;out float side;
    void main(){gl_Position=viewProjection*vec4(position,1.);shade=tint;side=across;gl_PointSize=clamp(pointScale/gl_Position.w,1.5,28.);}`,
    `#version 300 es
    precision mediump float;
    in vec4 shade;in float side;
    uniform bool points;
    out vec4 pixel;
    void main(){
      float f;
      if(points){vec2 d=gl_PointCoord*2.-1.;f=max(0.,1.-dot(d,d));f*=f;}
      else f=1.-side*side;
      pixel=vec4(shade.rgb,shade.a*f);
    }`);
  const effectUniforms={viewProjection:gl.getUniformLocation(effectProgram,'viewProjection'),pointScale:gl.getUniformLocation(effectProgram,'pointScale'),points:gl.getUniformLocation(effectProgram,'points')};
  const effectBuffer=gl.createBuffer(),effectVao=gl.createVertexArray();
  gl.bindVertexArray(effectVao);gl.bindBuffer(gl.ARRAY_BUFFER,effectBuffer);
  for(const [location,size,offset] of [[0,3,0],[1,4,12],[2,1,28]]){gl.enableVertexAttribArray(location);gl.vertexAttribPointer(location,size,gl.FLOAT,false,32,offset);}
  gl.bindVertexArray(null);
  function paintFlightEffects(){
    if(!flightPoints || !aircraftVisible())return;
    const clock=flightClock(),eye=camera.eye,strips=[],lights=[];
    for(const trail of trails){
      if(trail.length<2)continue;
      const strip=[];
      trail.forEach((sample,i)=>{
        const age=clock-sample.time;
        const before=trail[Math.max(0,i-1)].position,after=trail[Math.min(trail.length-1,i+1)].position;
        const along=difference(after,before),view=difference(eye,sample.position);
        let side=cross(along,view);const length=Math.hypot(...side)||1;
        const width=.06+.13*age;side=side.map(v=>v/length*width);
        const fade=.78*Math.pow(Math.max(0,1-age/7.5),1.35)*Math.min(1,age/.3);
        const drift=[0,.018*age,0];
        const c=sum(sample.position,drift);
        strip.push([...sum(c,side),.97,.98,1,fade,-1],[...difference(c,side),.97,.98,1,fade,1]);
      });
      strips.push(strip);
    }
    const m=flightRig.current,blink=(period,on,phase=0)=>((clock+phase)%period)<on;
    const [port,starboard]=[...flightPoints.wingtip].sort((a,b)=>a[2]-b[2]);
    lights.push([...transform(m,port),1,.16,.12,.9],[...transform(m,starboard),.2,1,.4,.9]);
    if(blink(1.3,.07)||blink(1.3,.07,-.18)){
      for(const tip of flightPoints.wingtip)lights.push([...transform(m,tip),1,1,1,1]);
      lights.push([...transform(m,flightPoints.tail),1,1,1,.9]);
    }
    if(blink(1.1,.16,.4))lights.push([...transform(m,flightPoints.belly),1,.22,.1,.95]);
    gl.useProgram(effectProgram);gl.bindVertexArray(effectVao);gl.bindBuffer(gl.ARRAY_BUFFER,effectBuffer);
    gl.uniformMatrix4fv(effectUniforms.viewProjection,false,viewProjection);
    gl.enable(gl.BLEND);gl.depthMask(false);
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.uniform1i(effectUniforms.points,0);
    for(const strip of strips){
      gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(strip.flatMap(v=>[...v.slice(0,3),...v.slice(3,7),v[7]])),gl.STREAM_DRAW);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,strip.length);
    }
    if(lights.length){
      gl.blendFunc(gl.SRC_ALPHA,gl.ONE);gl.uniform1i(effectUniforms.points,1);
      gl.uniform1f(effectUniforms.pointScale,canvas.height*.028);
      gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(lights.flatMap(l=>[...l,0])),gl.STREAM_DRAW);
      gl.drawArrays(gl.POINTS,0,lights.length);
    }
    gl.depthMask(true);gl.disable(gl.BLEND);gl.bindVertexArray(null);gl.useProgram(program);
  }

  function paint(pick=false){
    gl.clearColor(...(pick?[0,0,0,1]:[.67,.74,.76,1]));
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(uniforms.viewProjection,false,viewProjection);
    gl.uniform1i(uniforms.picking,Number(pick));
    gl.uniform1f(uniforms.elapsed,elapsed);
    gl.uniform1f(uniforms.riderX,riderRig?.current[12]??-100);
    for(const d of draws){
      if(d.variant && d.variant!==variant)continue;
      if(d.name==='outside_aircraft' && !aircraftVisible())continue;
      const matrix=d.movingParent?.current??d.world;
      gl.bindVertexArray(d.vao);gl.uniformMatrix4fv(uniforms.world,false,matrix);
      gl.uniform1i(uniforms.flex,d.flex);
      if(d.flex)gl.uniform3fv(uniforms.flexOffset,offsetOf(d.flex===1?millRig:printRig));
      if(pick)gl.uniform1f(uniforms.objectCode,d.code/255);
      else{
        gl.uniform1i(uniforms.garden,Number(d.name==='landscape'));
        gl.uniform1i(uniforms.painted,Number(d.painted));
        gl.uniform1i(uniforms.terrain,d.terrain);
        gl.uniform1i(uniforms.awake,Number(d.awake && active==='profile'));
        gl.uniform1i(uniforms.baked,Number(d.baked));
        gl.uniform3fv(uniforms.color,d.color);gl.uniform3fv(uniforms.emission,d.emission);
        gl.uniform1i(uniforms.textured,Number(Boolean(d.texture)));
        gl.bindTexture(gl.TEXTURE_2D,d.texture??null);
      }
      if(d.indices)gl.drawElements(d.mode,d.indices.count,d.indices.componentType,d.indices.byteOffset??0);
      else gl.drawArrays(d.mode,0,d.count);
    }
    if(!pick)paintFlightEffects();
  }

  function projectMarkers() {
    if (active) return;
    const m = flight ? cameraMatrix(overview,canvas.width/canvas.height) : viewProjection;
    for (const [id,pin] of pinNodes) {
      const [x,y,z] = anchors.get(id);
      const clipW=m[3]*x+m[7]*y+m[11]*z+m[15];
      const u = (m[0]*x+m[4]*y+m[8]*z+m[12])/clipW;
      const v = (m[1]*x+m[5]*y+m[9]*z+m[13])/clipW;
      pin.hidden = Math.abs(u) > 1 || Math.abs(v) > 1;
      pin.style.left = ((u+1)*50)+'%';
      pin.style.top = ((1-v)*50)+'%';
    }
  }

  function drawFrame(now) {
    if (flight) {
      const t = reduced.matches ? 1 : Math.min(1,(now-flight.start)/610);
      const eased = t*t*(3-2*t);
      camera = {eye:mix(flight.from.eye,flight.to.eye,eased),target:mix(flight.from.target,flight.to.target,eased),
        lens:flight.from.lens+(flight.to.lens-flight.from.lens)*eased};
      if (t === 1) flight = undefined;
      dirty = true;
    }
    const delta=previous===undefined?0:Math.max(0,(now-previous)/1000);
    const motion=!document.hidden && !reduced.matches && !paused;
    if(motion && (delta>=1/24 || dirty || forceMotion)){
      elapsed+=delta;animate();previous=now;forceMotion=false;
      if(!dirty)paint();
    }else if(!motion || previous===undefined)previous=now;
    if(dirty && !document.hidden){
      viewProjection=cameraMatrix(camera,canvas.width/canvas.height);
      paint();projectMarkers();dirty=false;
    }
    frame = requestAnimationFrame(drawFrame);
  }
  frame = requestAnimationFrame(drawFrame);

  function focus(id,instant = false) {
    active = id;
    const destination = photos.records[id || 'wide'];
    if (instant || reduced.matches) {
      camera = {...destination};
      flight = undefined;
    } else {
      flight = {from:camera,to:destination,start:performance.now()};
    }
    dirty = true;
  }

  canvas.addEventListener('pointerdown',(event) => {
    if (active || flight || event.button !== 0) return;
    const offset = difference(camera.eye,camera.target);
    drag = {id:event.pointerId,x:event.clientX,y:event.clientY,distance:Math.hypot(...offset),
      phi:Math.acos(offset[1]/Math.hypot(...offset)),theta:Math.atan2(offset[0],offset[2]),moved:false};
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove',(event) => {
    if (drag?.id !== event.pointerId) return;
    if (event.pointerType === 'touch' && matchMedia('(max-width: 740px)').matches) return;
    const dx = event.clientX-drag.x;
    const dy = event.clientY-drag.y;
    if (!drag.moved && Math.hypot(dx,dy) < 6) return;
    drag.moved = true;
    const theta = clamp(drag.theta-dx*.0025,-.066,.336);
    const phi = clamp(drag.phi-dy*.0017,1.265,1.427);
    const r = drag.distance;
    camera = {...camera,eye:sum(camera.target,[r*Math.sin(phi)*Math.sin(theta),r*Math.cos(phi),r*Math.sin(phi)*Math.cos(theta)])};
    dirty = true;
  });
  canvas.addEventListener('pointercancel',() => {drag = undefined;});
  canvas.addEventListener('pointerup',(event) => {
    if (drag?.id !== event.pointerId) return;
    const moved = drag.moved;
    drag = undefined;
    if (moved) return;
    const rect = canvas.getBoundingClientRect();
    const x = clamp(Math.floor((event.clientX-rect.left)*canvas.width/rect.width),0,canvas.width-1);
    const y = clamp(Math.floor((rect.bottom-event.clientY)*canvas.height/rect.height),0,canvas.height-1);
    paint(true);
    gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
    paint();
    if (pixel[0]) choose(stageCodes[pixel[0]-1]);
  });
  canvas.addEventListener('webglcontextlost',(event) => {
    event.preventDefault();
    cancelAnimationFrame(frame);
    resize.disconnect();
    canvas.remove();
    unavailable();
  },{once:true});
  return {
    canPrint:Boolean(printRig?.tracks.length),
    ride(){rideStart=elapsed+1.5;focus('trail');animate();dirty=true;},
    flyby(){planeOffset=24-elapsed;forceMotion=true;dirty=true;},
    setPaused(value){paused=value;previous=performance.now();forceMotion=true;dirty=true;},
    focus,
    setVariant(next) {
      variant = next;

      dirty = true;
    },
    print() {
      if (!printRig?.tracks.length || reduced.matches || paused) return false;
      printOffset = elapsed;forceMotion=true;
      return true;
    }
  };
}
