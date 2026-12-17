'use strict';
const assert = require('node:assert/strict');
const model = require('../js/model.js');
const renderer = require('../js/renderer.js');
const rows = require('../js/example.js');
const near=(x,y)=>assert.ok(Math.abs(x-y)<0.005);
assert.equal(rows.length,48);
const r=model.solve(rows);
near(r.nominal,549.36); near(r.penalty,452.52); near(r.bound,96.84);
assert.deepEqual(r.changed.map(x=>x.id),[11,16,24,38]);
assert.equal(r.criticalBefore,r.criticalAfter);
assert.equal(model.solve(rows,{maxSwaps:1}).bound,0);
for(const gamma of [0,.5,1,1.5,2,4,8]){
 for(const maxSwaps of [0,1,2,3,4]){
  for(const response of ['historical','equal','reversed']){
   const x=model.solve(rows,{gamma,maxSwaps,response});
   assert.equal(x.selected.size,8);assert.ok(x.swaps<=maxSwaps);
   assert.ok(x.criticalAfter<=x.criticalBefore);assert.ok(x.bound>=-1e-8);
  }
 }
}
assert.match(renderer.render(rows,{gamma:1,maxSwaps:4,response:'historical'}).svg,/96\.84/);
console.log('PASS: ERP default result, 105 parameter combinations and renderer.');
