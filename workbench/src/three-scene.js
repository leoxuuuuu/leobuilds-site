import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {loadPhotographs} from './photography.js';
import {lakeshoreShader} from './lakeshore.js';

const vertexShader=`precision highp float;
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;
in vec3 position,normal;in vec4 color;in vec2 uv;
out vec3 lighting;out vec3 n;out vec2 coord;out vec2 groundPosition;
void main(){lighting=color.rgb;n=mat3(modelMatrix)*normal;coord=uv;vec4 world=modelMatrix*vec4(position,1.);groundPosition=world.xz;gl_Position=projectionMatrix*viewMatrix*world;}`;
const fragmentShader=`precision highp float;
in vec3 lighting,n;in vec2 coord,groundPosition;out vec4 pixel;
uniform bool hasMap,baked,garden,awake,painted;uniform float elapsed;
uniform vec3 diffuse,emission;uniform sampler2D pattern;
uniform int terrain;uniform float riderX;
${lakeshoreShader}
void main(){vec3 c;
if(garden)c=exterior(coord,elapsed,pattern);
else if(hasMap)c=texture(pattern,coord).rgb*(awake?1.12:1.);
else if(baked)c=pow(max(lighting,vec3(0.)),vec3(1./2.2));
else {vec3 norm=normalize(n);float l=.62+.19*norm.y+.68*max(dot(norm,normalize(vec3(-.55,1.,.4))),0.);c=pow(max(diffuse*l+emission*.24,vec3(0.)),vec3(1./2.2));}
if(painted)c*=.79+.23*max(0.,dot(normalize(n),normalize(vec3(-.35,.85,.44))))+.08*max(normalize(n).y,0.);
if(terrain==3)c=seasonalTrees(c,n,elapsed);
else if(terrain>0)c=trailSurface(c,groundPosition,elapsed,riderX,terrain==1);
pixel=vec4(clamp(c,0.,1.),1.);}`;
function setLens(camera,lens,aspect){
  camera.aspect=aspect;
  camera.fov=THREE.MathUtils.radToDeg(2*Math.atan(18/lens/aspect));
  camera.updateProjectionMatrix();
}
function calibratedCamera(pose){
  const c=new THREE.PerspectiveCamera(45,pose.aspect,.08,120);
  c.position.fromArray(pose.eye);
  c.lookAt(...pose.target);
  setLens(c,pose.lens,pose.aspect);
  c.updateMatrixWorld();
  return c;
}

export async function createScene({mount,pinNodes,path,choose,reduced,unavailable,resolveAsset}){
  const [model,photographs]=await Promise.all([new GLTFLoader().loadAsync(path),loadPhotographs(resolveAsset)]);
  const {records}=photographs, start=records.wide;
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));
  renderer.setClearColor(0x9faaa4);
  const scene=new THREE.Scene();
  scene.add(model.scene);
  // The Blender cameras and studio lights are authoring objects. The browser uses its own calibrated camera.
  const camera=calibratedCamera(start);
  const controls=new OrbitControls(camera,renderer.domElement);
  controls.target.fromArray(start.target);
  controls.minAzimuthAngle=-.066;controls.maxAzimuthAngle=.336;
  controls.minPolarAngle=1.265;controls.maxPolarAngle=1.427;
  controls.enablePan=false;controls.enableZoom=false;
  controls.rotateSpeed=.36;
  controls.update();
  const touchMode=matchMedia('(max-width:740px)');
  const canOrbit=()=>!active && !touchMode.matches;
  let active,flight,width=1,height=1,lens=start.lens,dirty=true,frame,last=performance.now();
  let variant='breadboard',paused=false,elapsed=0,planeOffset=11,printOffset=0;
  controls.enabled=canOrbit();
  controls.addEventListener('change',()=>{dirty=true});
  const anchors=new Map([...pinNodes.keys()].map(k=>[k,model.scene.getObjectByName('hotspot_'+k)]));
  const stationRoots=new Map();
  const keyOf=(name)=>name.startsWith('station_')?name.slice(8):name.startsWith('variant_')?'analyzer':name==='laptop_display'?'profile':name==='print_head_mesh'?'printer':name==='cnc_head_mesh'?'stem':name==='outside_aircraft'?'livery':null;
  const sharedTime={value:0};
  const riderPosition={value:-2.1},rider=model.scene.getObjectByName('shore_cyclist');
  const screenMaterials=[];
  function variantVisibility(key){
    model.scene.getObjectByName('variant_breadboard').visible=key==='breadboard';
    model.scene.getObjectByName('variant_pcb').visible=key==='pcb';
  }
  model.scene.traverse(node=>{
    const id=keyOf(node.name);if(pinNodes.has(id))stationRoots.set(node,id);
    if(!node.isMesh)return;
    const orig=node.material,map=orig.map??orig.emissiveMap;
    if(map)map.colorSpace=THREE.NoColorSpace;
    const replacement=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader,fragmentShader,side:THREE.DoubleSide,
      uniforms:{elapsed:sharedTime,diffuse:{value:orig.color??new THREE.Color(1,1,1)},emission:{value:orig.emissive??new THREE.Color(0,0,0)},
        pattern:{value:map??null},hasMap:{value:Boolean(map)},baked:{value:orig.name==='Baked workshop light'},
        painted:{value:/School livery|School gold fin/.test(orig.name) && Boolean(node.geometry.attributes.normal)},
        terrain:{value:/^seasonal_trees(?:_|$)/.test(node.name)?3:['Meadow turf','Trail shoulder','Fine grass at trail edge'].includes(orig.name)?1:orig.name==='Compacted limestone'?2:0},riderX:riderPosition,
        garden:{value:orig.name==='Lakeshore exterior'},awake:{value:false}}});
    replacement.defaultAttributeValues={color:[1,1,1,1],uv:[0,0]};
    if(orig.name.includes('About me on laptop'))screenMaterials.push(replacement);
    node.material=replacement;
  });
  variantVisibility(variant);
  const mixer=new THREE.AnimationMixer(model.scene);
  const actions=model.animations.map(clip=>({clip,action:mixer.clipAction(clip).play()}));
  const action=actions.find(a=>a.clip.name==='Illustrative Print Pass');
  const plane=model.scene.getObjectByName('livery_flyby');
  let rideStart=0;
  function moveParts(){
    for(const {clip,action} of actions){
      const fly=clip.name==='Lakeshore flyby',print=clip.name==='Illustrative Print Pass';
      action.time=fly?Math.min(clip.duration-.001,(elapsed+planeOffset)%112):print?((elapsed-printOffset)*.73+clip.duration)%clip.duration:elapsed%clip.duration;
      if(clip.name==='Lakeside ride')action.time=((elapsed-rideStart)%clip.duration+clip.duration)%clip.duration;
    }
    mixer.update(0);sharedTime.value=elapsed;
    if(rider)riderPosition.value=rider.position.x;
    if(plane)plane.visible=!reduced.matches && (elapsed+planeOffset)%112<75;
  }
  moveParts();
  mount.replaceChildren(renderer.domElement);
  const resize=new ResizeObserver(()=>{
    width=Math.max(1,mount.clientWidth);height=Math.max(1,mount.clientHeight);
    renderer.setPixelRatio(Math.min(devicePixelRatio,1.35,Math.sqrt(1650000/(width*height))));renderer.setSize(width,height,false);setLens(camera,lens,width/height);dirty=true;
  });
  resize.observe(mount);
  const v=new THREE.Vector3(),ray=new THREE.Raycaster();
  let pointer;
  renderer.domElement.addEventListener('pointerdown',e=>{pointer=[e.clientX,e.clientY]});
  renderer.domElement.addEventListener('pointercancel',()=>{pointer=null});
  renderer.domElement.addEventListener('pointerup',e=>{
    if(active||flight||!pointer||Math.hypot(e.clientX-pointer[0],e.clientY-pointer[1])>6)return;
    const r=renderer.domElement.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera);
    const hits=ray.intersectObject(model.scene,true);
    for(const hit of hits){
      let visible=true,id;
      for(let n=hit.object;n;n=n.parent){visible&&=n.visible;id??=stationRoots.get(n)}
      if(!visible||!hit.object.isMesh)continue;
      if(id)choose(id);
      break;
    }
  });
  function markers(){
    if(active)return;
    const projection=flight?calibratedCamera({...start,aspect:width/height}):camera;
    for(const [id,pin] of pinNodes){
      anchors.get(id).getWorldPosition(v).project(projection);
      pin.hidden=Math.abs(v.x)>1||Math.abs(v.y)>1;
      pin.style.left=((1+v.x)*50)+'%';pin.style.top=((1-v.y)*50)+'%';
    }
  }
  function frameLoop(time){
    const step=Math.max(0,(time-last)/1000);
    const moving=!paused&&!reduced.matches&&!document.hidden;
    const refresh=moving&&(step>=1/24 || dirty);
    if(refresh){elapsed+=step;moveParts();last=time;}else if(!moving)last=time;
    if(flight){
      const t=reduced.matches?1:Math.min(1,(time-flight.time)/610),u=t*t*(3-2*t);
      camera.position.lerpVectors(flight.from,flight.to,u);controls.target.lerpVectors(flight.oldTarget,flight.target,u);
      lens=THREE.MathUtils.lerp(flight.oldLens,flight.lens,u);setLens(camera,lens,width/height);
      camera.lookAt(controls.target);if(t===1){flight=null;controls.enabled=canOrbit()}dirty=true;
    }
    if((dirty||refresh)&&!document.hidden){renderer.render(scene,camera);if(dirty)markers();dirty=false;}
    frame=requestAnimationFrame(frameLoop);
  }
  frame=requestAnimationFrame(frameLoop);
  function focus(id,instant=false){
    active=id;const pose=records[id||'wide'];controls.enabled=false;
    for(const mat of screenMaterials)mat.uniforms.awake.value=id==='profile';
    const eye=new THREE.Vector3(...pose.eye),target=new THREE.Vector3(...pose.target);

    if(instant||reduced.matches){flight=null;camera.position.copy(eye);controls.target.copy(target);camera.lookAt(target);lens=pose.lens;setLens(camera,lens,width/height);controls.enabled=canOrbit()}
    else flight={time:performance.now(),from:camera.position.clone(),oldTarget:controls.target.clone(),oldLens:lens,to:eye,target,lens:pose.lens};
    if(!id)markers();dirty=true;
  }
  touchMode.addEventListener('change',()=>{controls.enabled=canOrbit()});
  renderer.domElement.addEventListener('webglcontextlost',event=>{
    event.preventDefault();cancelAnimationFrame(frame);resize.disconnect();controls.dispose();renderer.domElement.remove();unavailable();
  },{once:true});
  document.addEventListener('visibilitychange',()=>{last=performance.now();dirty=true});
  reduced.addEventListener('change',()=>{if(reduced.matches){elapsed=0;moveParts()}dirty=true});
  return {focus,ride(){rideStart=elapsed+1.5;focus('trail');moveParts();dirty=true},flyby(){planeOffset=24-elapsed;moveParts();dirty=true},setPaused(value){paused=value;last=performance.now();dirty=true},canPrint:Boolean(action),setVariant(key){variant=key;variantVisibility(key);dirty=true},
    print(){if(!action||reduced.matches||paused)return false;printOffset=elapsed;moveParts();dirty=true;return true}};
}
