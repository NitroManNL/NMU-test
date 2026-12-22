(()=>{
'use strict';
const $=id=>document.getElementById(id), modal=$('viewer'),canvas=$('viewport'),ctx=canvas.getContext('2d'),cache=[];
const info=[['Lagerhuis','CNC-frezen · Aluminium 6082'],['Flensbus','CNC-draaien · Messing'],['Schijf met sleuven','Lasersnijden · Staal S235'],['Gezette beugel','Plaatbewerking · Rvs 304']];
let yaw,pitch,zoom,spin,drag,frame,last,part,mesh,depth,pixels;
function load(i){
 if(cache[i])return cache[i];
 return cache[i]=new Promise((resolve,reject)=>{
  const s=document.createElement('script');
  s.src='assets/part'+i+'.js';
  s.onerror=error=>{s.remove();reject(error)};
  s.onload=()=>{
   s.remove();
   try{
    const b=Uint8Array.from(atob(s.mesh),v=>v.charCodeAt(0)).buffer,n=new DataView(b).getUint32(0,true);
    const v=Float32Array.from(new Int16Array(b,4,n*3));
    for(let j=0;j<3;j++){
     let lo=Infinity,hi=-Infinity;
     for(let k=j;k<v.length;k+=3){lo=Math.min(lo,v[k]);hi=Math.max(hi,v[k])}
     for(let k=j;k<v.length;k+=3)v[k]-=(hi+lo)/2;
    }
    let radius=0;
    for(let j=0;j<v.length;j+=3)radius=Math.max(radius,Math.hypot(v[j],v[j+1],v[j+2]));
    resolve({v,radius,points:new Float32Array(v.length),faces:new Uint16Array(b,4+n*6)});
   }catch(e){reject(e)}
  };
  document.head.append(s);
 });
}
// Orthographic projection and depth test also work on devices without WebGL.
function draw(time){
 frame=0;
 if(!modal.open||!mesh)return;
 if(spin){yaw+=Math.min(50,time-last)*.00055;refresh()}
 last=time;
 const ratio=spin||drag?1:Math.min(2,1500/canvas.clientWidth);
 const w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
 if(!w||!h)return;
 if(!pixels||w!==canvas.width||h!==canvas.height){
  canvas.width=w;canvas.height=h;pixels=ctx.createImageData(w,h);depth=new Float32Array(w*h);
 }
 const rgba=pixels.data,{v,points:p,faces:f,radius}=mesh;
 rgba.fill(0);depth.fill(-Infinity);
 const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.sin(pitch),b=Math.cos(pitch),scale=Math.min(w,h)*.51*zoom/radius;
 for(let j=0;j<v.length;j+=3){
  const x=v[j],y=v[j+1],z=v[j+2],t=y*c-x*s;
  p[j]=w/2+(x*c+y*s)*scale;p[j+1]=h/2-(t*a+z*b)*scale;p[j+2]=(z*a-t*b)*scale;
 }
 for(let i=0;i<f.length;i+=3){
  const k=f[i]*3,l=f[i+1]*3,m=f[i+2]*3,x=p[k],y=p[k+1],z=p[k+2];
  const u=p[l]-x,vv=p[l+1]-y,d=p[l+2]-z,r=p[m]-x,t=p[m+1]-y,e=p[m+2]-z,det=u*t-r*vv;
  if(Math.abs(det)<.00001)continue;
  const nx=(vv*e-d*t)/det,ny=(d*r-u*e)/det,nz=1/Math.sqrt(1+nx*nx+ny*ny);
  const X=nx*nz,Y=ny*nz;
  const light=96+95*(-.43*X-.72*Y+.52*nz)+32*(1-nz)+85*Math.exp(-90*(X+.34)**2)+70*Math.exp(-140*(X-.76)**2);
  const x1=Math.max(0,Math.ceil(Math.min(x,p[l],p[m]))),x2=Math.min(w-1,Math.floor(Math.max(x,p[l],p[m])));
  const y1=Math.max(0,Math.ceil(Math.min(y,p[l+1],p[m+1]))),y2=Math.min(h-1,Math.floor(Math.max(y,p[l+1],p[m+1])));
  for(let j=y1;j<=y2;j++){
   let A=((x1-x)*t-(j-y)*r)/det,B=((j-y)*u-(x1-x)*vv)/det;
   for(let q=x1;q<=x2;q++,A+=t/det,B-=vv/det){
    if(A<-.00001||B<-.00001||A+B>1.00001)continue;
    const Z=z+A*d+B*e,id=j*w+q;
    if(Z<=depth[id])continue;
    depth[id]=Z;
    const L=Math.max(22,light+26*Z/h+17*Math.cos(8*q/w+3*j/h)),at=id*4;
    rgba[at]=part===1?L*1.21:L*.94;rgba[at+1]=part===1?L*.91:L;rgba[at+2]=part===1?L*.53:L*1.09+6;rgba[at+3]=255;
   }
  }
 }
 ctx.putImageData(pixels,0,0);
}
function refresh(){if(!frame&&modal.open)frame=requestAnimationFrame(draw)}
function auto(value){spin=value;last=performance.now();$('spin').setAttribute('aria-pressed',String(value));refresh()}
function reset(){yaw=.54;pitch=.62;zoom=1;auto(false)}
function magnify(k){zoom=Math.max(.5,Math.min(3,zoom*k));refresh()}
$('viewModel').onclick=async ev=>{
 part=Number(ev.currentTarget.dataset.index||0);
 const selected=part;
 $('modelName').textContent=info[part][0];$('modelMaterial').textContent=info[part][1];
 $('modelNotice').textContent='Onderdeel laden…';
 modal.showModal();reset();
 try{const data=await load(selected);if(selected!==part||!modal.open)return;mesh=data;$('modelNotice').textContent='';refresh()}
 catch{cache[selected]=null;if(selected===part)$('modelNotice').textContent='Laden mislukt. Sluit dit venster en probeer het opnieuw.'}
};
$('closeView').onclick=()=>modal.close();
modal.onclose=()=>{cancelAnimationFrame(frame);frame=0;mesh=pixels=depth=drag=null;canvas.width=1};
window.addEventListener('hashchange',()=>modal.close());
$('spin').onclick=()=>auto(!spin);$('zoomIn').onclick=()=>magnify(1.2);$('zoomOut').onclick=()=>magnify(1/1.2);$('resetView').onclick=reset;
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=e;auto(false)};
canvas.onpointermove=e=>{if(drag&&drag.pointerId===e.pointerId){yaw+=(e.clientX-drag.clientX)*.012;pitch+=(e.clientY-drag.clientY)*.012;drag=e;refresh()}};
canvas.onlostpointercapture=()=>{drag=null;refresh()};
canvas.onkeydown=e=>{
 switch(e.key){
 case 'ArrowRight':yaw+=.15;break;case 'ArrowLeft':yaw-=.15;break;
 case 'ArrowUp':pitch-=.15;break;case 'ArrowDown':pitch+=.15;break;
 case '+':case '=':magnify(1.2);break;case '-':magnify(1/1.2);break;default:return;
 }
 e.preventDefault();auto(false);
};
new ResizeObserver(refresh).observe(canvas);
})();
