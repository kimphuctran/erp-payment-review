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
console.log('PASS: exchange, reset, pooled scenarios, incident limits and tier sensitivity.');
