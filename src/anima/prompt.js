'use strict';
const promptField=$('prompt'), menu=$('suggestions');
let composing=false, pendingSearch, sequence=0, selection=0, candidates=[], currentToken;
const identity=s=>s.normalize('NFKC').trim().toLowerCase().replace(/[_\s]+/g,' ');
function printable(s){
  return s.replace(/\bscore_\d+\b|_/gi,m=>m==='_'?' ':m);
}
function closeSuggestions(){
  clearTimeout(pendingSearch);sequence++;
  menu.hidden=true;menu.replaceChildren();candidates=[];
  promptField.removeAttribute('aria-activedescendant');
}
function textEdit(start,end,insert,select=false){
  closeSuggestions();
  undo=snapshot();
  promptField.focus();
  promptField.setRangeText(insert,start,end,select?'select':'end');
  update();
}
function appendPrompt(value){
  const original=promptField.value;
  const prefix=original.trim()&&!/[,\n]\s*$/.test(original)?', ':original.endsWith(',')?' ':'';
  textEdit(original.length,original.length,prefix+value.trim());
}
function looksLikeJson(text){
  if(!/^\s*[\[{]/.test(text))return false;
  try{JSON.parse(text);return true;}
  catch{return /^\s*[\[{]\s*(?:"|[\[{]|$)/.test(text);}
}
function formatLine(line){
  // Only split unquoted commas at depth zero. Avoid changing prose or JSON.
  if(!line.trim()||looksLikeJson(line)||/[。！？]|[.!?](?:\s|$)/.test(line))return line;
  const parts=[];let part='',level=0,quoted='',escape=false;
  for(const c of line){
    if(escape){part+=c;escape=false;continue;}
    if(c==='\\'){part+=c;escape=true;continue;}
    if(quoted){part+=c;if(c===quoted)quoted='';continue;}
    if(c==='"'||c==='“'){quoted=c==='“'?'”':c;part+=c;continue;}
    if('([{<'.includes(c))level++;
    if(')]}>'.includes(c)&&--level<0)return line;
    if((c===','||c==='，')&&!level){parts.push(part);part='';continue;}
    if(!level&&/[ \t]/.test(c)){if(part&&!part.endsWith(' '))part+=' ';}
    else part+=c;
  }
  if(quoted||level)return line;
  parts.push(part);
  const seen=new Set(),result=[];
  for(let p of parts){
    p=p.trim();if(!p)continue;
    if(!/[\\()[\]{}<>“"]/.test(p)&&p.split(' ').length<=5){
      p=printable(p);
      const k=identity(p);
      if(seen.has(k))continue;
      seen.add(k);
    }
    result.push(p);
  }
  return result.join(', ');
}
function formatPrompt(){
  const v=promptField.value;
  if(looksLikeJson(v)){notify(tr('JSONはそのまま使用します。'));return;}
  const formatted=v.split('\n').map(formatLine).join('\n');
  if(formatted!==v){
    textEdit(0,v.length,formatted);
    notify(tr('タグを整えました。'));
  }else if(!busy)notify(tr('整形する箇所はありません。'));
}
$('tidy').onclick=formatPrompt;
function weight(delta){
  const val=promptField.value;
  let s=promptField.selectionStart,e=promptField.selectionEnd;
  if(s===e){
    while(s>0&&!/[,\n]/.test(val[s-1]))s--;
    while(e<val.length&&!/[,\n]/.test(val[e]))e++;
  }
  while(s<e&&/\s/.test(val[s]))s++;
  while(s<e&&/\s/.test(val[e-1]))e--;
  if(s===e||val.slice(s,e).includes('\n'))return;
  if(val[s-1]==='('&&/^:\d+(?:\.\d+)?\)/.test(val.slice(e))){
    s--;e+=val.slice(e).indexOf(')')+1;
  }
  const raw=val.slice(s,e),m=raw.match(/^\((.*):(\d+(?:\.\d+)?)\)$/);
  const base=m?m[1]:raw,n=Math.max(1,Math.round((m?Number(m[2]):1)*10)+delta);
  textEdit(s,e,n===10?base:'('+base+':'+(n/10).toFixed(1)+')',true);
}
function getToken(){
  const v=promptField.value,at=promptField.selectionStart;
  if(at!==promptField.selectionEnd||!at||/^\s*\{/.test(v))return null;
  const left=v.slice(0,at);
  const m=left.match(/(?:^|[,\n，。.!?()]|\[)\s*([^,，。\n.!?():<>{}"\[\]]+)$/u);
  if(!m||left.split('"').length%2===0)return null;
  const q=m[1].trimStart();
  if(!q.trim()||q.length>100||q.split(/\s+/).length>7)return null;
  const right=v.slice(at);
  // Preserve punctuation, weights and adjacent tags when completing mid-prompt.
  const suffix=right.match(/^[^\s,\n，。.!?():<>{}"\[\]]*/u)[0];
  return {s:at-q.length,e:at+suffix.length,query:q,at};
}
function placeMenu(){
  const r=promptField.getBoundingClientRect(),css=getComputedStyle(promptField);
  const mirror=document.createElement('div');
  Object.assign(mirror.style,{position:'fixed',top:'0',left:'0',width:promptField.clientWidth+'px',
    whiteSpace:'pre-wrap',overflowWrap:'break-word',visibility:'hidden',font:css.font,
    lineHeight:css.lineHeight,padding:css.padding});
  mirror.textContent=promptField.value.slice(0,promptField.selectionStart);
  const point=document.createElement('span');point.textContent='|';mirror.append(point);
  document.body.append(mirror);
  const cx=r.left+point.offsetLeft,cy=Math.max(r.top,Math.min(r.bottom,r.top+point.offsetTop-promptField.scrollTop));
  mirror.remove();
  const width=Math.min(Math.max(r.width,365),innerWidth-20);
  menu.style.width=width+'px';
  menu.style.left=Math.max(10,Math.min(cx-14,r.right-width,innerWidth-width-10))+'px';
  const below=innerHeight-cy-34,up=below<150&&cy>below;
  menu.style.maxHeight=Math.min(prefs.rows*37+10,Math.max(84,up?cy-16:below))+'px';
  menu.style.top=(up?cy-menu.offsetHeight-4:cy+24)+'px';
}
function chooseTag(i,phrase=false){
  const item=candidates[i],pos=currentToken;
  if(!item||!pos||composing||promptField.selectionStart!==pos.at)return;
  const val=promptField.value,tail=val.slice(pos.e);
  const tag=phrase&&item.phrase?item.phrase:printable(item.tag);
  const suffix=tail.trim()||/[(\[]$/.test(val.slice(0,pos.s))?'':', ';
  textEdit(pos.s,pos.e,tag+suffix);
  api('tag-used',{tag:item.tag}).catch(()=>{});
}
function selectCandidate(index){
  selection=(index+candidates.length)%candidates.length;
  const item=menu.children[selection];
  if(!item)return;
  for(const el of menu.children)el.setAttribute('aria-selected',el===item);
  promptField.setAttribute('aria-activedescendant',item.id);
  if(item.offsetTop<menu.scrollTop)menu.scrollTop=item.offsetTop;
  if(item.offsetTop+item.offsetHeight>menu.scrollTop+menu.clientHeight)
    menu.scrollTop=item.offsetTop+item.offsetHeight-menu.clientHeight;
}
function showCandidates(list,pos){
  const val=promptField.value;
  const used=new Set((val.slice(0,pos.s)+','+val.slice(pos.e)).split(/[,，\n]/).map(t=>identity(t.replace(/^\s*\((.+):[\d.]+\)\s*$/,'$1'))));
  candidates=list.filter(r=>!used.has(identity(r.tag)));
  if(!candidates.length)return;
  currentToken=pos;
  menu.replaceChildren(...candidates.map((row,i)=>{
    const option=document.createElement('div');
    option.id='tag-'+i;option.role='option';option.title=row.phrase||row.label||row.tag;
    const label=document.createElement('b'),jp=document.createElement('span'),count=document.createElement('small');
    label.textContent=printable(row.tag);jp.textContent=row.label;
    count.textContent=isEnglish()&&row.count>=1000?(row.count/1000).toFixed(1)+'k':row.count>=10000?(row.count/10000).toFixed(1)+'万':row.count||'';
    option.append(label,jp,count);
    if(row.phrase){
      const all=document.createElement('button');all.type='button';all.textContent=tr('＋外見');
      all.title=tr('キャラクター名と外見タグ一式を挿入（Shift ＋ Tab）\n')+row.phrase;
      all.onclick=e=>{e.stopPropagation();chooseTag(i,true);};
      option.append(all);
    }
    option.onclick=()=>chooseTag(i);
    return option;
  }));
  menu.hidden=false;menu.scrollTop=0;placeMenu();selectCandidate(0);
}
function suggest(){
  closeSuggestions();
  if(!initialized||composing||busy||!prefs.suggest||document.activeElement!==promptField)return;
  const pos=getToken();
  if(!pos)return;
  const token=sequence;
  pendingSearch=setTimeout(async()=>{
    try{
      const items=await api('tags',{query:pos.query});
      if(token===sequence&&document.activeElement===promptField&&promptField.selectionStart===pos.at)
        showCandidates(items,pos);
    }catch{if(token===sequence)$('promptHelp').textContent=tr('辞書を確認してください。入力と生成は可能です。');}
  },18);
}
menu.onmousedown=e=>e.preventDefault();
promptField.addEventListener('compositionstart',()=>{composing=true;closeSuggestions();});
promptField.addEventListener('compositionend',()=>{composing=false;suggest();});
promptField.oninput=e=>{if(!e.isComposing)suggest();};
promptField.onblur=promptField.onclick=promptField.onscroll=closeSuggestions;
$('editor').addEventListener('scroll',closeSuggestions);
window.addEventListener('resize',closeSuggestions);
window.addEventListener('scroll',closeSuggestions);
promptField.onkeydown=e=>{
  if(e.isComposing||composing||e.keyCode===229)return;
  if(e.ctrlKey&&['ArrowUp','ArrowDown'].includes(e.key)){
    e.preventDefault();weight(e.key==='ArrowUp'?1:-1);return;
  }
  if(!menu.hidden){
    if(['ArrowUp','ArrowDown','Tab','Escape'].includes(e.key)){
      e.preventDefault();
      if(e.key==='Tab')chooseTag(selection,e.shiftKey);
      else if(e.key==='Escape')closeSuggestions();
      else selectCandidate(selection+(e.key==='ArrowDown'?1:-1));
    }else if(['ArrowLeft','ArrowRight','Home','End','PageUp','PageDown'].includes(e.key))closeSuggestions();
  }
};
window.addEventListener('keydown',e=>{
  if(!e.isComposing&&!composing&&!busy&&!document.querySelector('dialog[open]')&&
     e.altKey&&e.shiftKey&&e.code==='KeyF'){
    e.preventDefault();formatPrompt();
  }
});

