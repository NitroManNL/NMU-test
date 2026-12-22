// Run with node tests/models.cjs. Exercise the real asset loader without a GPU.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const read=name=>fs.readFileSync(path.join(__dirname,'..',name),'utf8');
const waitForTasks=()=>new Promise(resolve=>setImmediate(resolve));
function scene(supported){
 const events={},requests=[],uploads=[];
 const noop=()=>{};
 const gl=new Proxy({
  isContextLost:()=>false,getProgramParameter:()=>true,getShaderParameter:()=>true,
  uniform1f:(_,index)=>uploads.push(index)
 },{get:(obj,key)=>obj[key]??noop});
 const box={querySelector:()=>({removeAttribute:noop}),classList:{remove:noop}};
 const canvas={parentElement:box,dataset:{},getContext:()=>supported?gl:null,setAttribute:noop,
  addEventListener:(name,fn)=>events[name]=fn};
 const control={dataset:{},setAttribute:noop};
 const document={getElementById:id=>id==='sample3d'?canvas:control,createElement:()=>({remove:noop}),
  head:{appendChild:s=>requests.push(s)},addEventListener:(name,fn)=>events[name]=fn};
 class Observer{constructor(cb){this.cb=cb}observe(){this.cb([{isIntersecting:true}])}}
 const env={document,location:{search:''},URLSearchParams,atob,matchMedia:()=>({matches:false,addEventListener:noop}),
  IntersectionObserver:Observer,ResizeObserver:Observer,requestAnimationFrame:()=>1,cancelAnimationFrame:noop};
 env.window=env;
 vm.runInNewContext(read('assets/turn.js'),env);
 function choose(i){canvas.dataset.part=String(i);events['nmu:part']()}
 async function finish(n){
  const script=requests[n];
  vm.runInNewContext(read(script.src),{document:{currentScript:script}});
  script.onload();await waitForTasks();
 }
 return {requests,uploads,choose,finish,events};
}
(async()=>{
 const fallback=scene(false);
 fallback.choose(3);assert.equal(fallback.requests.length,0);
 const s=scene(true);
 s.choose(1);s.choose(0);
 assert.deepEqual(s.requests.map(v=>v.src),['assets/lager.js','assets/mesh1.js']);
 await s.finish(1);assert.deepEqual(s.uploads,[]);
 await s.finish(0);assert.deepEqual(s.uploads,[0]);
 s.choose(1);assert.equal(s.requests.length,2);
 s.choose(2);s.requests[2].onerror();await waitForTasks();
 s.choose(2);await s.finish(3);
 s.choose(3);await s.finish(4);
 s.events.webglcontextlost({preventDefault(){}});
 s.events.webglcontextrestored();
 assert.deepEqual(s.uploads,[0,1,2,3,3]);
 assert.equal(s.requests.length,5);
 console.log('Model loading checks passed');
})().catch(err=>{console.error(err);process.exitCode=1});
