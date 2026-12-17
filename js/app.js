let state={gamma:1,maxSwaps:4,response:'historical'};
function draw(){
  const output=ERPInterface.render(sourceRows,state);
  document.getElementById('app').innerHTML=output.svg;
  document.getElementById('live-result').textContent=`${output.result.swaps} replacements. Model lower bound ${output.result.bound.toFixed(2)} synthetic euros. ${output.result.criticalAfter} critical suppliers in the revised list.`;
}
function activate(action){
  if(action==='gamma-down')state.gamma=Math.max(0,state.gamma-0.25);
  if(action==='gamma-up')state.gamma=Math.min(8,state.gamma+0.25);
  if(action==='swaps-down')state.maxSwaps=Math.max(0,state.maxSwaps-1);
  if(action==='swaps-up')state.maxSwaps=Math.min(4,state.maxSwaps+1);
  if(action.startsWith('response-'))state.response=action.slice('response-'.length);
  if(action==='reset')state={gamma:1,maxSwaps:4,response:'historical'};
  draw();
  const focus=document.querySelector('[data-action="'+action+'"]');if(focus)focus.focus({preventScroll:true});
}
document.getElementById('app').addEventListener('click',event=>{const target=event.target.closest('[data-action]');if(target)activate(target.dataset.action);});
document.getElementById('app').addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){const target=event.target.closest('[data-action]');if(target){event.preventDefault();activate(target.dataset.action);}}});
draw();
