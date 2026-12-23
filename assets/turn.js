(()=>{
 'use strict';
 const canvas=document.getElementById('sample3d'),box=canvas.parentElement;
 if(new URLSearchParams(location.search).has('klein'))return;
 const control=document.getElementById('turnControl'), reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const poster=box.querySelector('img');
 let gl,program,spin=!reduced.matches,rotation,count,seen=false,ready=false,loading=false;
 let pitch=0,angle=.61,drag=null,frame=0,last=0,model=0,vertices,indices,generation=0;
 const names=['lager','mesh1','mesh2','mesh3'],meshes=[],pending=[];
 function swap(){
  const index=Number(canvas.dataset.part||0);
  if(model===index){if(seen&&!document.hidden)load();return}
  model=index;pitch=0;angle=.61;drag=null;last=0;generation++;
  fallback();
  if(seen&&!document.hidden)load();
 }
 document.addEventListener('nmu:part',swap);
 const schedule=()=>{
  if(ready&&seen&&!document.hidden&&!frame)frame=requestAnimationFrame(draw);
 };
 function draw(t){
  frame=0;
  if(!ready||!seen||document.hidden)return;
  if(spin&&last&&t-last<1000/32){schedule();return}
  if(spin&&last)angle+=Math.min(80,t-last)*.000107;
  last=t;
  const w=Math.min(1392,Math.ceil(canvas.clientWidth*Math.min(devicePixelRatio||1,2.4)));
  if(!w)return;
  if(canvas.width!==w){canvas.width=w;canvas.height=Math.round(w*60/87)}
  gl.viewport(0,0,canvas.width,canvas.height);
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.uniform2f(rotation,angle,[.5,.44,.7,.5][model]+pitch);
  gl.uniform1i(gl.getUniformLocation(program,'finish'),Number(canvas.dataset.finish)||0);
  gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0);
  if(!box.classList.contains('ready')){
   if(gl.getError()!==gl.NO_ERROR){fallback();return}
   box.classList.add('ready');canvas.tabIndex=0;
   canvas.removeAttribute('aria-hidden');poster.setAttribute('aria-hidden','true');
   control.hidden=false;
  }
  if(spin)schedule();
 }
 function fallback(){
  cancelAnimationFrame(frame);frame=0;ready=false;loading=false;
  box.classList.remove('ready');control.hidden=true;canvas.tabIndex=-1;
  canvas.setAttribute('aria-hidden','true');poster.removeAttribute('aria-hidden');
 }
 function toggle(on){
  spin=on;last=0;
  control.setAttribute('aria-label',on?'Draaien pauzeren':'Draaien starten');
  control.dataset.playing=String(on);schedule();
 }
 function initialize(data){
  if(!program){
  
  program=gl.createProgram();
  function add(type,src){
   const shader=gl.createShader(type);
   gl.shaderSource(shader,src);gl.compileShader(shader);
   if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error('GLSL');
   gl.attachShader(program,shader);gl.deleteShader(shader);
  }
  add(gl.VERTEX_SHADER,`precision highp float;
attribute vec3 vertex;
attribute vec3 normal;
uniform vec2 rotation;
uniform float model;
varying vec3 P;
varying vec3 N;
varying vec3 V;
varying vec3 localN;
vec3 camera(vec3 p){
 float c=cos(rotation.x),s=sin(rotation.x),a=sin(rotation.y),b=cos(rotation.y);
 float t=p.y*c-p.x*s;
 return vec3(p.x*c+p.y*s,t*a+p.z*b,p.z*a-t*b);
}
void main(){
 P=vertex*.01;
 localN=normal;
 N=camera(normal);
 float center=model<.5?16.:(model<1.5?23.:(model<2.5?3.:25.));
 float scale=model<.5?1.:(model<1.5?1.14:(model<2.5?1.24:.96));
 V=camera(P-vec3(0.,0.,center))*scale;
 gl_Position=vec4(V.x/87.,V.y/60.,-V.z/115.,1.);
}
`);
  add(gl.FRAGMENT_SHADER,`precision highp float;
uniform float model;
varying vec3 P;
varying vec3 N;
varying vec3 V;
varying vec3 localN;
float soft(float v,float w){return exp(-v*v/(w*w));}
uniform int finish;
float grain(vec2 seed){
 vec3 v=fract(vec3(seed.xyx)*vec3(.1031,.1030,.0973));
 v+=dot(v,v.yzx+33.33);
 return fract((v.x+v.y)*v.z);
}
void main(){
 vec3 n=normalize(N);
 vec3 d=normalize(localN);
 float r=length(P.xy);
 vec3 view=normalize(vec3(0.,0.,420.)-V);
 vec3 R=reflect(-view,n);
 float a=atan(R.x,R.z+.00001);
 float u=a+.0015*V.x+.0018*V.y;
 float l=.18+.49*soft(u+.8,.22)+.39*soft(u-1.6,.41)+.7*soft(u-.25,.26)
 +.52*soft(u+2.42,.24)+.36*soft(u-2.85,.16)+.27*soft(u+1.5,.51);
 l+=.14*R.y+.095*abs(n.y)+.08*smoothstep(-60.,65.,V.x);
 float top=smoothstep(.90,.98,d.z);
 float plate=.76+.12*sin(V.x*.053+V.y*.021)+.1*cos(V.y*.057)+.07*sin(V.y*.1+V.x*.075);
 float lathe=.72+.16*sin(2.*atan(V.y*.7+12.,V.x+.001)+.8)+.065*cos(V.x*.09);
 l=mix(l,mix(plate,lathe,1.-smoothstep(41.,42.,r)),top);
 l+=.17*(1.-smoothstep(.0,.45,abs(n.z)))+.14*smoothstep(.25,.68,abs(d.z))*(1.-top);
 float ambient=1.;
 if(model<.5){
 if(r<27.7&&P.z<39.96)ambient*=.31+.52*smoothstep(18.,40.,P.z);
 if(r<41.6&&P.z>24.&&P.z<35.1&&r>34.&&r<40.95)ambient*=.41+.48*smoothstep(31.,35.,P.z);
 if(P.z<24.1&&r>41.)ambient*=1.-.26*exp(-abs(r-41.)*.26);
 vec2 m=abs(P.xy)-vec2(52.,37.);
 if(length(m)<8.6&&P.z<23.9)ambient*=.24+.64*smoothstep(9.,24.,P.z);
 if(length(vec2(m.x-1.,max(0.,abs(P.y)-14.)))<6.25&&P.z<23.9)ambient*=.16+.63*smoothstep(6.,24.,P.z);
 if(P.z<24.&&r<40.&&r>34.)ambient*=.24;
 if(abs(abs(P.x)-38.)<3.25&&abs(P.z-12.)<3.25&&abs(P.y)<49.7&&abs(P.y)>37.)ambient*=.22;
 }else if(model<1.5){
  if(r<18.4)ambient=.22+.66*smoothstep(29.,63.,P.z);
  if(r<45.5&&r>31.&&P.z<15.95)ambient=.35+.44*smoothstep(9.,16.,P.z);
  if(P.z<16.1&&r>30.)ambient*=1.-.39*exp(-abs(r-30.)*.21);
  if(P.z>48.5&&P.z<55.25&&r<24.)ambient*=.60;
  l=mix(l,lathe,top);
 }else if(model<2.5){
  if(r<60.&&P.z<5.7)ambient=.42+.31*smoothstep(0.,6.,P.z);
  l*=.87;
 }else{
  if(abs(P.y)>34.&&abs(P.y)<37.95&&P.z>5.&&abs(d.y)<.2&&abs(P.x)<53.)ambient=.44;
  if(P.z<=4.2&&abs(P.x)<58.&&abs(P.y)<35.)ambient*=.87-.26*smoothstep(20.,34.,abs(P.y));
  if(abs(P.y)<34.&&P.z>4.)ambient*=.55+.36*smoothstep(6.,48.,P.z);
 }
 float brushing=mix(P.z*3.,mix(P.y*3.,r*3.,1.-step(41.,r)),top);
 l+=.04*(grain(vec2(floor(brushing),8.))-.5)+.028*(grain(floor((P.xy+P.zz)*6.))-.5);
 l=clamp(l*ambient,.065,1.);
 vec3 col=vec3(l*.986,l*1.012,l*1.052)+vec3(-.018,.002,.033)*(1.-l);
 if(finish==1)col=mix(col,vec3(l),.45)*1.045;
 if(finish==3)col=mix(col,vec3(l),.38);
 if(finish==4)col*=.84;
 if(finish==2||(finish==0&&model>.5&&model<1.5))col=vec3(l*1.18,l*.90,l*.49)+vec3(0.,.04,.24)*smoothstep(.73,1.,l);
 gl_FragColor=vec4(col,1.);
}
`);
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('Link');
  gl.useProgram(program);
  rotation=gl.getUniformLocation(program,'rotation');
  vertices=gl.createBuffer();indices=gl.createBuffer();
  }
  gl.uniform1f(gl.getUniformLocation(program,'model'),model);
  const length=new DataView(data.buffer).getUint32(0,true);
  const end=4+length*12;
  gl.bindBuffer(gl.ARRAY_BUFFER,vertices);
  gl.bufferData(gl.ARRAY_BUFFER,data.subarray(4,end),gl.STATIC_DRAW);
  ['vertex','normal'].forEach((name,i)=>{
   const a=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.SHORT,i===1,12,6*i);
  });
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,data.subarray(end),gl.STATIC_DRAW);
  count=(data.byteLength-end)/2;
  gl.enable(gl.DEPTH_TEST);
  gl.clearColor(0,0,0,0);ready=true;loading=false;toggle(spin);
 }
 // Share one download per part, even if the visitor switches back while it is loading.
 function meshFor(index){
  if(pending[index])return pending[index];
  const script=document.createElement('script');
  script.src='assets/'+names[index]+'.js';
  const task=new Promise((resolve,reject)=>{
   script.onerror=reject;
   script.onload=()=>{
    try{
     const raw=atob(script.mesh),data=new Uint8Array(raw.length);
     for(let i=0;i<raw.length;i++)data[i]=raw.charCodeAt(i);
     meshes[index]=data;
     resolve(data);
    }catch(error){reject(error)}
   };
   document.head.appendChild(script);
  });
  return pending[index]=task.finally(()=>{script.remove();pending[index]=null});
 }
 async function load(){
  if(loading||ready)return;
  loading=true;
  const token=++generation,target=model;
  try{
   // Keep the poster on devices without WebGL. Do not fetch an unusable mesh.
   if(!gl)gl=canvas.getContext('webgl',{antialias:true,alpha:true,premultipliedAlpha:true,powerPreference:'low-power'});
   if(!gl||gl.isContextLost()){fallback();return}
   const data=meshes[target]||await meshFor(target);
   if(token===generation)initialize(data);
  }catch{
   if(token!==generation)return;
   program=null;meshes[target]=null;fallback();
  }
 }
 control.onclick=()=>toggle(!spin);
 reduced.addEventListener('change',()=>toggle(!reduced.matches));
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();generation++;program=null;fallback()});
 canvas.addEventListener('webglcontextrestored',()=>{if(seen)load()});
 canvas.onpointerdown=e=>{
  if(!ready||!e.isPrimary||e.button!==0)return;
  drag={x:e.clientX,y:e.clientY,pitch,angle,id:e.pointerId};
  canvas.setPointerCapture(e.pointerId);
 };
 canvas.onpointermove=e=>{
  if(!drag||e.pointerId!==drag.id)return;
  const dx=e.clientX-drag.x;
  const dy=e.clientY-drag.y;
  if(Math.hypot(dx,dy)<3&&spin)return;
  pitch=drag.pitch+dy*3/canvas.clientHeight;
  if(spin)toggle(false);
  angle=drag.angle+dx*4/canvas.clientWidth;schedule();
 };
 canvas.onlostpointercapture=()=>{drag=null};
 canvas.onkeydown=e=>{
  if(e.key==='ArrowUp'||e.key==='ArrowDown'){
   e.preventDefault();pitch+=(e.key==='ArrowUp'?-1:1)*Math.PI/12;toggle(false)
  }else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   e.preventDefault();angle+=(e.key==='ArrowRight'?1:-1)*Math.PI/12;toggle(false)
  }else if(e.key===' '||e.key==='Enter'){e.preventDefault();toggle(!spin)}
 };
 function resume(){last=0;if(!seen||document.hidden){cancelAnimationFrame(frame);frame=0;return}load();schedule()}
 document.addEventListener('nmu:finish',schedule);
 document.addEventListener('nmu:reset',()=>{angle=.61;pitch=0;toggle(false);schedule()});
 document.addEventListener('visibilitychange',resume);
 if(!window.ResizeObserver||!window.IntersectionObserver)return;
 swap();
 new ResizeObserver(schedule).observe(canvas);
 new IntersectionObserver(([entry])=>{seen=entry.isIntersecting;resume()},{threshold:.01}).observe(canvas);
})();
