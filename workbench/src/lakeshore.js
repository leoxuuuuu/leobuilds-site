// Weather runs on the same pauseable clock as the CNC, printer and livery flyby.
export const lakeshoreShader = `
  float weatherWindow(float t,float a,float b,float fade) {
    return smoothstep(a,a+fade,t)*(1.-smoothstep(b-fade,b,t));
  }
  float seeded(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*437.5853); }
  float rainAmount(float elapsed) {
    float t=mod(elapsed,240.);
    return weatherWindow(t,14.,33.,4.)+.80*weatherWindow(t,49.,70.,5.)
      +.66*weatherWindow(t,102.,125.,6.)+.54*weatherWindow(t,132.,145.,4.);
  }
  vec3 seasonalTrees(vec3 c, vec3 normal, float elapsed) {
    float t=mod(elapsed,240.);
    float autumn=weatherWindow(t,72.,170.,22.);
    float winter=weatherWindow(t,146.,235.,25.);
    float leaf=smoothstep(.01,.15,c.g-c.r)*smoothstep(.025,.15,c.g-c.b);
    float upper=smoothstep(.05,.85,normalize(normal).y);
    c=mix(c,c*vec3(1.48,.90,.69)+vec3(.12,.02,0.),leaf*autumn);
    c=mix(c,vec3(.79,.83,.84),leaf*winter*(.25+.61*upper));
    return c*(1.-.17*rainAmount(elapsed));
  }
  vec3 trailSurface(vec3 c,vec2 xz,float elapsed,float riderX,bool meadow) {
    float t=mod(elapsed,240.);
    float autumn=weatherWindow(t,72.,170.,22.);
    float winter=weatherWindow(t,146.,235.,25.);
    float wet=rainAmount(elapsed);
    float variation=smoothstep(.18,.56,dot(c,vec3(.24,.6,.16)));
    if(meadow)c=mix(c,c*vec3(1.18,.93,.77),autumn);
    c=mix(c,vec3(.78,.83,.83),winter*(meadow?.53+.28*variation:.12+.12*variation));
    c*=1.-.14*wet;
    vec2 p=xz-vec2(riderX,-17.);
    vec2 wheels=vec2((abs(p.x)-.79)/.16,p.y/.075);
    vec2 shadow=(p-vec2(.22,-.14))/vec2(.92,.25);
    return c*(1.-.21*exp(-dot(wheels,wheels))-.14*exp(-dot(shadow,shadow)));
  }
  vec3 exterior(vec2 uv, float elapsed, sampler2D lake) {
    float t=mod(elapsed,240.);
    float autumn=weatherWindow(t,72.,170.,22.);
    float winter=weatherWindow(t,146.,235.,25.);
    float rain=rainAmount(elapsed);
    vec3 original=texture(lake,uv).rgb;
    float foliage=smoothstep(.012,.14,original.g-original.b)*smoothstep(-.04,.12,original.g-original.r);
    vec2 ripple=vec2(sin(uv.y*720.+elapsed*.82)*.00021,0.)*smoothstep(.56,.77,uv.y);
    vec3 c=texture(lake,uv+ripple).rgb;
    c=mix(c,c*vec3(1.42,.90,.65)+vec3(.022,.006,0.),autumn*foliage);
    float lum=dot(c,vec3(.26,.56,.18));
    c=mix(c,mix(vec3(lum*.82,lum*.89,lum*.97),vec3(.88,.90,.91),smoothstep(.22,.69,lum)*foliage),winter*.84);
    c=mix(c,vec3(lum*.80,lum*.89,lum*.96),rain*.46);
    vec2 pane=uv*vec2(240.,32.);
    pane.x+=pane.y*.33;
    pane.y-=elapsed*3.4;
    float drops=pow(max(0.,1.-abs(fract(pane.x)-.5)*7.),2.)*weatherWindow(fract(pane.y),.25,.72,.19)*step(.91,seeded(floor(pane)));
    c=mix(c,vec3(.79,.85,.86),rain*drops*.36);
    vec2 flakes=uv*vec2(190.,49.)+vec2(sin(elapsed*.28)*.31,-elapsed*.71);
    float snow=(1.-smoothstep(.028,.12,length(fract(flakes)-.5)))*step(.89,seeded(floor(flakes)));
    return mix(c,vec3(.92,.95,.95),snow*winter*.78);
  }`;

