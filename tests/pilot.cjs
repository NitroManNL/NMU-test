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
console.log('Pilot checks passed');
