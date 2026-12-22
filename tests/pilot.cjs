const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const env = {window:{}};
vm.runInNewContext(read('assets/flow.js'),env);
const {exampleFee,hasContact} = env.window.NMUFlow;
for(const [amount,fee] of [[0,0],[500,12.5],[2500,62.5],[5000,125],[10000,200],[25000,425],[50000,612.5],[100000,987.5]]){
  assert.equal(exampleFee(amount*100),fee*100);
}
assert.equal(exampleFee(100800),2520);
assert.throws(()=>exampleFee(-1));
assert.throws(()=>exampleFee(5.5));
for(const s of ['test@example.org','bedrijf.nl','+31 6 12345678','06-12345678','www.example.com','https://example.test'])assert(hasContact(s),s);
for(const s of ['Al 6082','100 x 125 x 0,25 mm','Ø90 H7','50 beugels, revisie B','A-120-2026.step'])assert(!hasContact(s),s);
const main=read('index.html');
const dashboard=read('mijn-nmu.html');
const data=JSON.parse(dashboard.match(/const examples=(.+);/)[1]);
const parts=JSON.parse(main.match(/const sampleParts=(.+);/)[1]);
for(const request of data[0].requests) {
  assert.equal(request.parts.length,1,'Handle multi-part orders before adding more sample lines');
  for(const p of request.parts) {
    const dims=[p.x,p.y,...(p.tech==='CNC draaien'?[]:[p.z/100])].join(' × ');
    assert.deepEqual(parts[p.id],[p.tech,p.item,p.revision,p.material,p.qty,dims,p.specs]);
  }
}
assert(!main.match(/<nav id="menu"[^]*?<\/nav>/)[0].includes('href="#flex"'));
assert(!/prijscheck/i.test(main+dashboard));
assert.equal((main.split('<form id="quote"')[1].split('</form>')[0].match(/class="step"/g)||[]).length,2);
assert(main.includes('Kan jouw maakwerk voordeliger?'));
// The same version of the stylesheet and translator must reach every entry point.
const hash = require('node:crypto').createHash;
for (const asset of ['platform.css','assets/language.js']) {
  const version = hash('sha256').update(read(asset)).digest('hex').slice(0,10);
  for (const file of fs.readdirSync(path.join(__dirname,'..')).filter(f=>f.endsWith('.html'))) {
    assert(read(file).includes(asset+'?v='+version),file+' has a stale reference to '+asset);
  }
}
// Run the translation rules without mounting the page or changing browser storage.
const dictionary = read('assets/language.js').split('window.nmuText=translate;')[0];
const context = {localStorage:{getItem:()=> 'en'}};
vm.runInNewContext(dictionary+'globalThis.tr = translate;})();',context);
for (const [source,expected] of [
  ['Bekijk de stappen','See the steps'],
  ['Naar Mijn NMU','Go to My NMU'],
  ['1 passende fabrikant beschikbaar','1 matching manufacturer available'],
  ['3 passende fabrikanten beschikbaar','3 matching manufacturers available'],
  ['Voorbeeld bewaard in dit tabblad.','Example saved in this tab.'],
  ['Voorbeeld verwijderd.','Example removed.']
]) assert.equal(context.tr(source),expected);
// Home, capacity preview and price comparison must describe the same batch.
const sampleData=vm.runInNewContext(
  main.slice(main.indexOf('const makers=['),main.indexOf('function previewFit()'))+
  main.slice(main.indexOf('const projects=['),main.indexOf("options($('#exampleTech')"))+
  '({makers,examples,projects})',
  {displayTech:x=>x,techs:[]}
);
assert.equal(sampleData.projects.length,4);
sampleData.examples.forEach(([part,metal,dims,qty],method)=>{
  const p=sampleData.projects[method];
  assert.equal(p.part,part);
  assert.equal(p.qty,qty);
  const candidates=sampleData.makers.filter(m=>m.method===method && m.metal.includes(metal) && dims.every((v,i)=>v<=m.size[i]));
  assert.equal(candidates.map(m=>m.id).sort().join(''),Array.from(p.ids).sort().join(''));
  assert(candidates.every(m=>m.max>=qty));
  assert.equal(p.prices.length,p.ids.length);
  assert(p.prices.every(n=>n>0));
  if(!method)assert.equal(candidates.filter(m=>m.max>=600).map(m=>m.id).join(''),'C');
});
assert(main.includes('id="showFit" aria-haspopup="dialog"'));
assert(main.includes("$('#proofQuotes').hidden=!fixed"));
assert.equal(context.tr('Peildatum pilot'),'Pilot reference date');
for(const file of ['assets/turn.js','assets/viewer.js']){
 const key=hash('sha256').update(read(file)).digest('hex').slice(0,10);
 assert(main.includes(file+'?v='+key),'Refresh the cache key for '+file);
}
const previewMaterials=vm.runInNewContext(main.match(/,materials=(\[[^;]+\]);/)[1]);
sampleData.projects.forEach(({metal},index)=>{
 assert.equal(previewMaterials[index],metal);
 const thumb='identiteit/mini'+index+'.webp';
 assert(main.includes('src="'+thumb+'"'));
 assert(fs.statSync(path.join(__dirname,'..',thumb)).size<20000,'Check thumbnail size');
 assert(main.includes('loading="lazy" decoding="async" src="identiteit/voorbeeld'+index+'.webp"'));
});
assert(main.includes("'Materiaal':projects[slide].metal"));
assert.equal(context.tr('Staal S235'),'S235 steel');
assert.equal(context.tr('Rvs 304'),'304 stainless steel');
console.log('Pilot checks passed');
