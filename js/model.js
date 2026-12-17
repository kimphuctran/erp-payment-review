/* Teaching adaptation of experiment.py from the research implementation.
   Kim Phuc Tran, research manuscript / working paper, 16 December 2026.
   The data are synthetic. This model allocates discretionary review only. */
(function (root) {
  'use strict';
  function values(rows, mode) {
    return rows.map(r => {
      const q = mode === 'equal' ? 0.70 : mode === 'reversed' ? (r.high ? 0.50 : 0.90) : r.q;
      const s = r.p * q;
      return {...r, q, value: s * r.loss - r.cost,
        width: (r.high ? 0.25 : 0.60) * Math.min(s, 1 - s) * r.loss};
    });
  }
  function certificate(rows, selected, gamma) {
    const changed = rows.filter(r => r.incumbent !== selected.has(r.id));
    const nominal = changed.reduce((s, r) => s + (selected.has(r.id) ? 1 : -1) * r.value, 0);
    const widths = changed.map(r => r.width).sort((a,b) => b-a);
    const whole = Math.floor(gamma);
    const penalty = widths.slice(0, whole).reduce((a,b) => a+b, 0) + (gamma-whole)*(widths[whole] || 0);
    return {nominal, penalty, bound: nominal-penalty, changed};
  }
  function solve(source, {gamma=1, maxSwaps=4, response='historical'} = {}) {
    const rows = values(source, response);
    const incumbent = new Set(rows.filter(r=>r.incumbent).map(r=>r.id));
    const groups = [
      rows.filter(r=>r.incumbent && !r.critical), rows.filter(r=>r.incumbent && r.critical),
      rows.filter(r=>!r.incumbent && !r.critical), rows.filter(r=>!r.incumbent && r.critical)
    ];
    const thresholds = [...new Set([0,...rows.map(r=>r.width)])].sort((a,b)=>a-b);
    const plans = [];
    for (let s=0;s<=maxSwaps;s++) for (let j=0;j<=s;j++) for(let h=0;h<=j;h++) {
      const count=[s-j,j,s-h,h];
      if(count.every((v,k)=>v<=groups[k].length)) plans.push({s,count});
    }
    let best={bound:0, swaps:0, selected:new Set(incumbent)}, stopping=0, unlimited=false;
    const fronts = thresholds.map(lambda => {
      const orders=groups.map((g,k)=>g.map(r=>({id:r.id,score:(k<2?-1:1)*r.value-Math.max(r.width-lambda,0)}))
        .sort((a,b)=>b.score-a.score || a.id-b.id));
      const sums=orders.map(g=>{const out=[0];for(const r of g)out.push(out[out.length-1]+r.score);return out;});
      const fs=plans.map(({count})=>count.reduce((sum,c,k)=>sum+sums[k][c],0));
      const maximum=Math.max(...fs);
      if(lambda===0 && maximum>1e-8)unlimited=true;
      if(lambda>0)stopping=Math.max(stopping,maximum/lambda);
      return {lambda,orders,fs};
    });
    // Same tie rule as the supplied Python: zero keeps the incumbent; positive ties prefer fewer exchanges.
    plans.forEach(({s,count},pi)=>fronts.forEach(({lambda,orders,fs})=>{
      const bound=fs[pi]-gamma*lambda;
      if(bound>best.bound+1e-8){
        const selected=new Set(incumbent);
        count.forEach((c,k)=>orders[k].slice(0,c).forEach(({id})=>k<2?selected.delete(id):selected.add(id)));
        best={bound,swaps:s,selected};
      }
    }));
    const details=certificate(rows,best.selected,gamma);
    const criticalBefore=rows.filter(r=>r.incumbent&&r.critical).length;
    const criticalAfter=rows.filter(r=>best.selected.has(r.id)&&r.critical).length;
    const retained=rows.filter(r=>r.incumbent&&best.selected.has(r.id)).length;
    if(best.selected.size!==8 || best.swaps>maxSwaps || criticalAfter>criticalBefore)throw new Error('Review constraint failed');
    return {...best,...details,rows,incumbent,criticalBefore,criticalAfter,retained,stopping:unlimited?Infinity:stopping,
      response,gamma,maxSwaps};
  }
  const api={values,certificate,solve};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.ERPModel=api;
})(typeof window!=='undefined'?window:globalThis);
