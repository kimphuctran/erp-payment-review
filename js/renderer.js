/* The app and its PNG export use this exact SVG renderer. No screenshot is synthesized from a separate layout. */
(function(root){
  'use strict';
  const model=typeof module!=='undefined'&&module.exports?require('./model.js'):root.ERPModel;
  const C={navy:'#142c45',teal:'#075b62',ink:'#172c43',muted:'#607286',line:'#dce4ed',bg:'#f3f6fa',white:'#ffffff',pale:'#eaf5f2',orange:'#a75431',warm:'#fff2e9'};
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
  const euro=n=>(n<0?'−':'')+'€'+Math.abs(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});
  const txt=(x,y,s,size=18,fill=C.ink,weight=400,anchor='start')=>`<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
  const rect=(x,y,w,h,fill=C.white,stroke=C.line,r=10)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}"/>`;
  const line=(x,y,x2,y2)=>`<path d="M${x} ${y}H${x2}" fill="none" stroke="${C.line}"/>`;
  function button(x,y,w,h,label,action,{active=false,small=false}={}){
    const names={'gamma-down':'Decrease uncertainty budget','gamma-up':'Increase uncertainty budget','swaps-down':'Decrease replacement limit','swaps-up':'Increase replacement limit','response-historical':'Use historical verification estimates','response-equal':'Assume verification efficacy of 70 percent in both routes','response-reversed':'Assume 90 percent efficacy in route zero and 50 percent in route one','reset':'Reset the teaching case'};
    return `<g class="control" role="button" tabindex="0" data-action="${action}" aria-label="${esc(names[action]||label)}"${action.startsWith('response-')?' aria-pressed="'+active+'"':''}>${rect(x,y,w,h,active?C.teal:C.white,active?C.teal:'#ccd8e4',7)}${txt(x+w/2,y+h/2+(small?5:6),label,small?16:18,active?'#fff':C.ink,active?700:400,'middle')}</g>`;
  }
  function render(rows,state){
    const r=model.solve(rows,state), single=model.solve(rows,{...state,maxSwaps:1});
    const positive=r.bound>1e-8;
    const changed=r.changed.sort((a,b)=>(a.incumbent?0:1)-(b.incumbent?0:1)||a.id-b.id);
    const parts=[`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="720" viewBox="0 0 1600 720" role="img" aria-labelledby="erp-title erp-desc"><title id="erp-title">ERP payment review teaching simulation</title><desc id="erp-desc">Synthetic batch 20, eight discretionary review slots. Compare the exposure-ranked current list with the constrained revised list.</desc><style>text{font-family:Inter,Arial,sans-serif;font-variant-numeric:tabular-nums}.control{cursor:pointer;outline:none}.control:hover rect,.control:focus rect{stroke:#36a3a4;stroke-width:2}.rowhit{cursor:help}</style>`,
      rect(0,0,1600,720,C.bg,C.bg,0),rect(0,0,1600,72,C.white,C.white,0),line(0,71,1600,71),
      rect(28,16,40,40,C.navy,C.navy,9),rect(38,26,8,8,'#fff','#fff',1),rect(50,26,8,8,'#fff','#fff',1),rect(38,38,8,8,'#fff','#fff',1),rect(50,38,8,8,'#58b1aa','#58b1aa',1),
      txt(82,38,'ERP REVIEW LAB',22,C.navy,700),txt(82,59,'Management Information Systems',13,C.muted),
      txt(470,42,'Business data  /  Human verification  /  Decision quality',18,C.muted),
      
      txt(28,117,'When should the ERP review list change?',31,C.ink,700),
      txt(29,145,'Batch 20 · 48 synthetic supplier records · 8 enhanced-review slots',17,C.muted),
      rect(1213,99,359,37,C.pale,'#c7e4dc',19),txt(1392.5,123,'Teaching simulation / Synthetic data',16,C.teal,700,'middle'),
      rect(28,164,1544,70),
      txt(49,205,'Uncertainty budget Γ',18,C.ink,700),
      button(260,179,34,36,'−','gamma-down'),txt(322,204,state.gamma.toFixed(2),20,C.teal,700,'middle'),button(351,179,34,36,'+','gamma-up'),
      `<path d="M410 181V217" stroke="${C.line}"/>`,txt(436,205,'Maximum replacements',18,C.ink,700),
      button(684,179,34,36,'−','swaps-down'),txt(741,204,state.maxSwaps,20,C.teal,700,'middle'),button(765,179,34,36,'+','swaps-up'),
      `<path d="M822 181V217" stroke="${C.line}"/>`,txt(846,190,'Verification response q',16,C.ink,700),txt(846,213,'Incident risk p stays fixed',13,C.muted),
      button(1050,179,173,36,'Historical estimates','response-historical',{active:state.response==='historical',small:true}),
      button(1235,179,124,36,'Both 70%','response-equal',{active:state.response==='equal',small:true}),
      button(1371,179,179,36,'Reverse the routes','response-reversed',{active:state.response==='reversed',small:true}),
      rect(28,252,1040,388),rect(1086,252,486,388),
      txt(49,283,'Current and revised review lists',21,C.ink,700),txt(1046,282,`8 slots · ${r.retained} retained`,15,C.muted,400,'end'),
      txt(49,324,'Current list',17,C.ink,700),txt(49,344,'Ranked by exposure p × L',13,C.muted),
      txt(49,373,'Revised list',17,C.teal,700),
      txt(49,393,'Net review value v = p × q × L − a',13,C.muted)
    ];
    function chips(ids,y,isCurrent){
      ids.sort((a,b)=>a-b).forEach((id,i)=>{
        const row=rows.find(z=>z.id===id), change=isCurrent?!r.selected.has(id):!r.incumbent.has(id);
        const fill=change?(isCurrent?C.warm:C.pale):'#f2f5f9',stroke=change?(isCurrent?'#eecab2':'#93cabe'):C.line;
        const color=change?(isCurrent?C.orange:C.teal):C.ink;
        parts.push(rect(306+i*91,y,79,33,fill,stroke,7),txt(345.5+i*91,y+23,String(id).padStart(2,'0')+(row.critical?'*':''),18,color,change?700:400,'middle'));
      });
    }
    chips([...r.incumbent],308,true);chips([...r.selected],357,false);
    parts.push(line(48,406,1047,406),txt(49,432,'Change',15,C.muted,700),txt(220,432,'Case',15,C.muted,700,'middle'),
      txt(397,432,'Incident risk p',15,C.muted,700,'middle'),txt(589,432,'Verification q',15,C.muted,700,'middle'),
      txt(811,432,'Net value v',15,C.muted,700,'end'),txt(1045,432,'Uncertainty w',15,C.muted,700,'end'));
    if(changed.length===0){
      parts.push(rect(49,452,997,133,'#f5f8fb','#e7edf3',8),txt(548,503,'Keep the current list',23,C.ink,700,'middle'),txt(548,537,'No feasible revision has a strictly positive model lower bound.',17,C.muted,400,'middle'));
    }else{
      const rowH=changed.length>4?Math.min(38,152/changed.length):38;
      changed.forEach((row,i)=>{
        const y=443+i*rowH,enter=!row.incumbent,ff=enter?C.teal:C.orange;
        parts.push(`<g class="rowhit"><title>Case ${row.id}: loss ${euro(row.loss)}, review charge ${euro(row.cost)}. All values are synthetic.</title>`,
          rect(49,y,997,rowH-2,enter?'#f0f8f5':'#fff7f1','none',4),txt(66,y+rowH*.68,enter?'Add to review':'Leave review',rowH<30?14:17,ff,700),
          txt(220,y+rowH*.68,String(row.id).padStart(2,'0')+(row.critical?'*':''),rowH<30?14:17,C.ink,700,'middle'),
          txt(397,y+rowH*.68,(100*row.p).toFixed(2)+'%',rowH<30?14:17,C.ink,400,'middle'),
          txt(589,y+rowH*.68,(100*row.q).toFixed(2)+'%',rowH<30?14:17,C.ink,400,'middle'),
          txt(811,y+rowH*.68,euro(row.value),rowH<30?14:17,C.ink,700,'end'),txt(1045,y+rowH*.68,euro(row.width),rowH<30?14:17,C.muted,400,'end'),'</g>');
      });
    }
    parts.push(txt(49,622,`${changed.length} changed records enter the uncertainty allowance; retained cases cancel.`,15,C.muted),txt(1046,622,'* Critical supplier',14,C.muted,400,'end'),
      txt(1108,283,'Does the revision qualify?',21,C.ink,700),
      rect(1108,300,442,36,positive?C.pale:'#edf2f7',positive?'#c7e4dc':'#d7e1eb',7),
      txt(1329,324,positive?'Revision justified within this model':'Retain the current review list',17,positive?C.teal:C.ink,700,'middle'),
      txt(1108,371,'Nominal expected gain',18,C.muted),txt(1550,372,euro(r.nominal),22,C.ink,700,'end'),
      txt(1108,412,'Uncertainty allowance',18,C.muted),txt(1550,413,'−'+euro(r.penalty),22,C.ink,700,'end'),line(1108,432,1550,432),
      txt(1108,465,'Model lower bound',18,C.ink,700),txt(1108,490,'on expected gain',17,C.muted),txt(1550,486,euro(r.bound),37,C.teal,700,'end'),
      txt(1550,512,'Conditional on the chosen uncertainty set',13,C.muted,400,'end'),line(1108,529,1550,529),
      txt(1108,557,'✓',20,C.teal,700),txt(1137,556,`${r.swaps} replacements / cap ${state.maxSwaps}`,18,C.ink),txt(1550,556,'8 / 8 slots',16,C.teal,700,'end'),
      txt(1108,589,'✓',20,C.teal,700),txt(1137,588,`Critical suppliers: ${r.criticalBefore} → ${r.criticalAfter}`,18,C.ink),
      txt(1108,622,positive&&single.bound<1e-8?'A joint change passes; no single replacement does.':positive?`Revision stops at Γ = ${Number.isFinite(r.stopping)?r.stopping.toFixed(3):'∞'}.`:'Increasing Γ can remove the case for changing.',15,C.muted),
      rect(28,657,1544,43,C.navy,C.navy,9),
      txt(48,685,'REVIEW RECOMMENDATION ONLY',15,'#fff',700),
      txt(345,685,'Mandatory controls and payment release remain with their owners.',16,'#e1ebf3'),
      button(1446,666,105,26,'Reset case','reset',{small:true}),
      '</svg>');
    return {svg:parts.join(''),result:r};
  }
  const api={render};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ERPInterface=api;
})(typeof window!=='undefined'?window:globalThis);
