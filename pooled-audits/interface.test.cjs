// Numerical checks for the self-contained interface using only Node built-ins.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, 'index.html'),'utf8');
const events = {};
const nodes = {};
for (const [,id] of html.matchAll(/ id="([^"]+)"/g)) {
  assert(!nodes[id]);
  nodes[id]={classList:{toggle(){}},addEventListener(k,f){events[id+':'+k]=f}};
}
nodes.gap.value='0';
nodes.amounts.value='generated';
nodes.limit.value='free';
nodes.world.value='same';
nodes.cap.value='0';
const document={getElementById:id=>nodes[id],querySelectorAll:()=>[]};
const sandbox={document};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],sandbox);
for(const [v,m] of [[-40,'€580.00'],[0,'€190.00'],[40,'−€200.00']]) {
  nodes.gap.value=String(v);
  events['gap:input']();
  assert.equal(nodes.net.textContent,m);
}
events['reset:click']();
assert.equal(nodes.net.textContent,'€190.00');
for(const [k,m] of [['critical','−€3.01'],['same','€26.28'],['ordinary','€55.57']]){
  nodes.world.value=k;
  events['world:change']();
  assert(nodes.aRows.innerHTML.includes(m));
}
for(const [data,limit,amount] of [['generated','free','€87.87'],['generated','0','€3.56'],['payments','free','£130.73'],['payments','0','£0.73']]){
  nodes.amounts.value=data;
  nodes.limit.value=limit;
  events['limit:change']();
  assert.equal(nodes.value.textContent,amount);
}
assert(nodes.tiers.textContent.includes('2 to 15'));

assert.equal(nodes.meanGain.textContent,'€20.35');
assert.equal(nodes.numberChanged.textContent,'162 / 4,000');
assert.equal(nodes.numberWorse.textContent,'0 / 162 (0.0%)');
assert(nodes.pairNote.innerHTML.includes('€17.61'));
for (const [key,n,w] of [['bands5',1097,477],['bands10',107,25],['bands20',1,0],['omit',0,0],['full',17,0],['coupled',162,0]]) {
 sandbox.selectModel(key);
 assert.equal(nodes.numberChanged.textContent, n.toLocaleString('en-GB')+' / 4,000');
 assert(n ? nodes.numberWorse.textContent.startsWith(w+' / ') : nodes.numberWorse.textContent==='No revisions');
}
sandbox.selectModel('bands5');
assert(nodes.numberWorse.textContent.includes('43.5%'));
nodes.cap.value='100'; events['cap:change']();
assert(nodes.verdict.textContent.includes('meets the selected limit'));
events['reset:click']();
assert(nodes.verdict.textContent.includes('Keep the current list'));
nodes.limit.value='free'; events['limit:change']();
for(const m of ['£130.73','£133.18','£132.82'])assert(nodes.global.textContent.includes(m));
console.log('PASS: six risk models, paired effect, limits, audit scenarios, one exchange, reset and tier optimization.');
