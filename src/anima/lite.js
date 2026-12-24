'use strict';
const $ = id => document.getElementById(id);
const icons = {
  gear:'M10 2h4l.6 2.7 2 .9 2.4-1.4 2.8 3-1.5 2.3.5 1.9 2.2 1v3l-2.8.6-1 1.8.7 2.6-3.3 1.8-1.9-2-2.4.4L11 23 7.6 22l-.1-2.9-1.9-1.4-2.6.5L1.6 15l2.1-1.9v-2L1.9 9.3l1.8-3.5 2.6.8L8.4 5ZM16 12a4 4 0 1 0-8 0 4 4 0 0 0 8 0Z',
  star:'m12 2 3.1 6.4 7 1-5.1 5 1.2 7.1L12 18.1l-6.2 3.4L7 14.4l-5.1-5 7-1Z',
  wand:'m3 18 12-12 3 3L6 21ZM12 9l3 3M6 2v6M3 5h6M19 14v6m-3-3h6M20 2v3m-1.5-1.5h3',
  key:'M13 10a5.5 5.5 0 1 1 2 3L7 21H3v-4ZM18 6h.1',
  compare:'M9 4H4Q2 4 2 6v12q0 2 2 2h5M15 4h5q2 0 2 2v12q0 2-2 2h-5M12 2v20',
  cube:'M12 2 3 7v10l9 5 9-5V7L12 2ZM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5',
  chip:'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M9 19v3m6-3v3',
  down:'m6 9 6 6 6-6',left:'m15 6-6 6 6 6',right:'m9 6 6 6-6 6',
  folder:'M2 18V6q0-2 2-2h5l2 3h9q2 0 2 2v1M2 18l3-8h17l-3 9q-.3 1-1.5 1H4q-2 0-2-2Z',
  pen:'m15 5 4 4M4 16 17 3a2 2 0 0 1 3 0l1 1a2 2 0 0 1 0 3L8 20l-5 1 1-5Zm9 5h8',
  copy:'M10 8h9q2 0 2 2v9q0 2-2 2h-9q-2 0-2-2v-9q0-2 2-2ZM15 5V4q0-1-1-1H5Q3 3 3 5v10q0 1 2 1',
  eraser:'m3 13 10-10q1-1 2 0l6 6q1 1 0 2l-9 10H9l-6-6q-1-1 0-2Zm5-5 8 8m-6 5h11',
  size:'M8 4H4v4M16 4h4v4M4 16v4h4m8 0h4v-4M8 8h8v8H8z',
  swap:'M3 7h17l-4-4M21 17H4l4 4',
  layers:'m12 3 10 5-10 5L2 8 12 3ZM2 12l10 5 10-5M2 16l10 5 10-5',
  refresh:'M3 11a9 9 0 0 1 15-6l3 3m0-5v5h-5m5 5a9 9 0 0 1-15 6l-3-3m0 5v-5h5',
  hash:'M9 3 5 21M19 3l-4 18M4 8h17M3 16h17',
  dice:'M6 3h12q3 0 3 3v12q0 3-3 3H6q-3 0-3-3V6q0-3 3-3ZM8 8h.1m7.9 0h.1M12 12h.1M8 16h.1m7.9 0h.1',
  sliders:'M3 7h3m4 0h11M3 17h11m4 0h3M6 7a2 2 0 1 0 4 0 2 2 0 0 0-4 0m8 10a2 2 0 1 0 4 0 2 2 0 0 0-4 0',
  reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
  spark:'M10 4c.9 6 2 7 8 8-6 1-7 2-8 8-1-6-2-7-8-8 6-1 7-2 8-8ZM19 2v5m-2.5-2.5h5M19 16v5m-2.5-2.5h5',
  picture:'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM3 17l5-5 4 4 4-5 5 5M14 8a1.5 1.5 0 1 0 0 .1Z',
  apply:'m3 12 7-7m-7 7 7 7m-7-7h12q6 0 6-6',
  expand:'M8 3H3v5M16 3h5v5M8 21H3v-5m13 5h5v-5',
  clock:'M12 3a9 9 0 1 1 0 18 9 9 0 1 1 0-18Zm0 4v5l3 2',
  close:'M5 5l14 14M19 5 5 19',stop:'M5 5h14v14H5Z',
};
function icon(name) {
  const el=document.createElementNS('http://www.w3.org/2000/svg','svg');
  el.setAttribute('viewBox','0 0 24 24');
  el.setAttribute('aria-hidden','true');
  const path=document.createElementNS(el.namespaceURI,'path');
  path.setAttribute('d',icons[name]);
  el.append(path);
  return el;
}
document.querySelectorAll('[data-icon]').forEach(el=>el.append(icon(el.dataset.icon)));

let library={samples:[],history:[]}, group='samples', active, undo=null, busy=false;
const current={samples:0,history:0};
const presets=[...document.querySelectorAll('[data-size]')];
const numeric=['width','height','strength','strength2','seed','steps','cfg','quality'];
const formats={webp:'WebP',png:'PNG',jpg:'JPEG',avif:'AVIF'};
const qualities={webp:70,png:70,jpg:70,avif:70};
const slots=['','2'];
let loraNames=[];
let prefs={}, favorites={}, defaultFolder='', initialized=false;
async function api(route,data={}) {
  const r=await fetch(route,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  if (!r.ok) throw Error(r.status===413?tr('入力が長すぎます。短くしてお試しください。'):tr('Anima Lite を開き直してください。'));
  const reply=await r.json();
  if (typeof reply.error==='string') throw Object.assign(Error(localMessage(reply.error)),{canUseCpu:reply.canUseCpu});
  return reply;
}
function notify(message='',error=false) {
  $('status').textContent=message;
  $('status').dataset.error=error;
  $('undo').hidden=!undo;
  $('useCpu').hidden=true;
}
function failure(e) {
  notify(e instanceof TypeError?tr('接続できません。Anima Lite を開き直してください。'):e.message,true);
  if(e.canUseCpu) $('useCpu').hidden=false;
}
$('useCpu').onclick=()=>{
  $('device').value='cpu';$('device').onchange();notify(tr('CPUに切り替えました。'));
};
function read() {
  const data={prompt:$('prompt').value,device:$('device').value,hold:$('hold').checked,
    format:$('format').value,random:$('random').checked};
  for(const id of slots) data['lora'+id]=$('enabled'+id).checked?$('lora'+id).value:'';
  for (const k of numeric) data[k]=$(k).valueAsNumber;
  return data;
}
function snapshot(){
  return {...read(),choice:$('lora').value,choice2:$('lora2').value,expanded:!$('secondLora').hidden,count:+$('batch').value};
}
function setFormat(fmt,q=qualities[fmt]) {
  const png=fmt==='png',label=png?tr('圧縮度'):tr('品質');
  $('format').value=fmt;
  $('qualityLabel').textContent=label;
  $('quality').setAttribute('aria-label',label+tr('の数値'));
  $('qualityRow').title=png?tr('0〜100の圧縮度をPNGの0〜9段階に換算。画質は変わりません。')
    :tr('1〜100で指定。大きいほど高画質になり、ファイルサイズも大きくなります。');
  $('qualitySlider').min=$('quality').min=png?0:1;
  $('qualitySlider').value=$('quality').value=qualities[fmt]=q;
  const slider=$('qualitySlider');
  slider.style.setProperty('--pct',(q-slider.min)/(100-slider.min)*100+'%');
  $('generate').title=isEnglish()?('Generate and save '+$('batch').value+' × '+formats[fmt]+' (Ctrl + Enter)'):$('batch').value+'枚生成して'+formats[fmt]+'で自動保存（Ctrl ＋ Enter）';
}
$('format').onchange=()=>{undo=null;setFormat($('format').value);notify();};
for(const box of [$('qualitySlider'),$('quality')]) box.oninput=()=>{
  undo=null;
  if(box.validity.valid) setFormat($('format').value,box.valueAsNumber);
  notify();saveLater();
};
function canReuse() {
  return $('device').value==='gpu' && +$('steps').value===8 && +$('cfg').value===1;
}
function update() {
  const w=+$('width').value,h=+$('height').value;
  for(const b of presets){
    const [x,y]=b.dataset.size.split(',').map(Number);
    b.setAttribute('aria-pressed',w>0 && h>0 && w*y===h*x);
  }
  $('length').textContent=$('prompt').value.length+tr(' 文字');
  $('seed').readOnly=$('random').checked;
  $('seed').title=$('random').checked?tr('生成のたびに新しいシードを使います'):tr('このシードで生成します');
  for(const id of slots){
    $('trigger'+id).disabled=!$('lora'+id).value;
    $('strength'+id).style.setProperty('--pct',+$('strength'+id).value*50+'%');
    $('strength'+id).disabled=$('strengthNumber'+id).disabled=$('enabled'+id).disabled;
    $('lora'+id).title=$('lora'+id).value||tr('LoRAを選択');
  }
  for(const option of $('lora2').options) option.disabled=!!option.value&&option.value===$('lora').value;
  $('enabled2').disabled=$('secondLora').hidden||!$('lora2').value;
  $('strength2').disabled=$('strengthNumber2').disabled=$('enabled2').disabled;
  $('summary').textContent=$('steps').value+tr(' ステップ　 CFG ')+Number($('cfg').value).toFixed(1);
  $('hold').disabled=!prefs.idle;
  $('holdText').textContent=!prefs.idle?tr('設定でGPUの保持時間を変更できます。'):
    canReuse()&&$('hold').checked?tr('生成後')+prefs.idle+tr('秒間保持。待機中も約2.1 GiBのVRAMを使います。')
       :tr('生成後の保持はGPU・8ステップ・CFG 1.0で使えます。');
  if(!busy) notify();
  if(initialized)saveLater();
}
function showSecond(open){
  $('secondLora').hidden=!open;
  $('firstTitle').textContent=open?'LoRA 1':'LoRA';
  $('addLora').hidden=open;
  $('needSecond').hidden=loraNames.length>=2;
  $('strengthRow2').hidden=loraNames.length<2;
  if(!open)$('lora2').value='';
  $('lora2').disabled=!open||loraNames.length<2;
  $('enabled2').disabled=$('lora2').disabled||!$('lora2').value;
  if($('enabled2').disabled) $('enabled2').checked=false;
}
function listLoRAs(names) {
  loraNames=names;
  for(const id of slots){
    const box=$('lora'+id),prev=box.value;
    const choices=names.filter(n=>!id||n!==$('lora').value);
    box.replaceChildren(...names.map(n=>new Option(n,n)));
    if(id)box.prepend(new Option(tr('None（未選択）'),''));
    else if(!choices.length) box.append(new Option(tr('LoRAがありません'),''));
    if(choices.includes(prev)) box.value=prev;
    else {
      box.value=id?'':choices[0]||'';
      $('enabled'+id).checked=false;
    }
  }
  $('noLora').hidden=!!names.length;
  $('lora').disabled=$('enabled').disabled=$('addLora').disabled=!names.length;
  showSecond(!$('secondLora').hidden && !!names.length);
  update();
}
function restore(settings) {
  const previousDevice=$('device').value;
  if(settings.prompt!==undefined) $('prompt').value=settings.prompt;
  for(const k of numeric) if(settings[k]!==undefined) $(k).value=settings[k];
  if(settings.device==='cpu'||settings.device==='gpu'&&cudaAvailable) $('device').value=settings.device;
  if([1,2,4,8].includes(settings.count))$('batch').value=settings.count;
  if(settings.hold!==undefined) $('hold').checked=settings.hold;
  const fmt=settings.format||(settings.sample?$('format').value:'webp');
  setFormat(fmt,settings.quality??qualities[fmt]);
  $('cfg').value=Number($('cfg').value).toFixed(1);
  $('random').checked=!!settings.random;
  const names=slots.map(id=>settings['lora'+id]??settings['name'+id]??'');
  const missing=[];
  showSecond(settings.expanded??!!names[1]);
  for(const [i,id] of slots.entries()){
    const box=$('lora'+id),choice=settings['choice'+id]||names[i];
    $('strength'+id).value=settings['strength'+id]??0.6;
    $('strengthNumber'+id).value=Number($('strength'+id).value).toFixed(1);
    if(loraNames.includes(choice)) box.value=choice;
    else if(id)box.value='';
    if(id)$('enabled2').disabled=!box.value||$('lora2').disabled;
    $('enabled'+id).checked=!!names[i] && box.value===names[i] && !$('enabled'+id).disabled;
    if(names[i]&&!$('enabled'+id).checked) missing.push('LoRA '+(i+1));
  }
  if($('lora').value===$('lora2').value && loraNames.length>1){
    if($('enabled2').checked)$('lora').value=loraNames.find(n=>n!==$('lora').value);
    else $('lora2').value='';
  }
  update();
  releaseIdle();
  if(initialized && previousDevice!==$('device').value)runSetup();
  if(missing.length) notify(missing.join('、')+tr('が見つからないため、該当する欄をオフにしました。'),true);
  else notify(settings.legacy?tr('旧画像のためプロンプトは変更していません。'):tr('入力欄に設定を反映しました。'));
}
$('apply').onclick=()=>{
  if(busy||!active) return;
  undo=snapshot();
  restore(active);
  $('editor').scrollTop=0;
  if(matchMedia('(max-width:745px)').matches) $('prompt').scrollIntoView({block:'center'});
};
$('undo').onclick=()=>{
  if(busy||!undo)return;
  const previous=undo;
  undo=null;
  restore(previous);
  notify(tr('変更前の設定に戻しました。'));
};
$('clear').onclick=()=>{
  undo=snapshot();
  $('prompt').value='';
  $('prompt').focus(); update();
};
$('expandPrompt').onclick=()=>{
  const el=$('expandPrompt'),expand=el.getAttribute('aria-pressed')!=='true';
  el.setAttribute('aria-pressed',expand);
  el.title=expand?tr('入力欄を元の高さに戻す'):tr('入力欄を広げる');
  el.setAttribute('aria-label',el.title);
  $('prompt').style.height='';
  $('prompt').focus();
};
$('copy').onclick=async()=>{
  try{await navigator.clipboard.writeText($('prompt').value);notify(tr('プロンプトをコピーしました。'));}
  catch{notify(tr('コピーできません。入力欄で選択してコピーしてください。'),true);}
};
$('reset').onclick=()=>{
  $('steps').value=8;$('cfg').value='1.0';$('hold').checked=true;
  update();
};
$('dice').onclick=()=>{
  $('seed').value=crypto.getRandomValues(new Uint32Array(1))[0]>>>1;
  $('random').checked=false;
  update();
};
$('swap').onclick=()=>{
  [$('width').value,$('height').value]=[$('height').value,$('width').value];update();
};
for(const b of presets) b.onclick=()=>{
  [$('width').value,$('height').value]=b.dataset.size.split(',');update();
};
for(const id of slots){
  const slider=$('strength'+id),field=$('strengthNumber'+id),toggle=$('enabled'+id);
  slider.oninput=()=>{
    field.value=Number(slider.value).toFixed(1);
    toggle.checked=+slider.value>0;
  };
  field.oninput=()=>{
    if(field.validity.valid){
      slider.value=field.value;
      toggle.checked=+slider.value>0;
    }
  };
  toggle.oninput=()=>{
    if(toggle.checked&&!+slider.value) slider.value=field.value='0.6';
  };
  $('lora'+id).oninput=()=>{
    toggle.checked=!!$('lora'+id).value;toggle.oninput();
    if(!id && $('lora2').value===$('lora').value){
      $('lora2').value='';
      $('enabled2').checked=false;
    }
  };
}
$('addLora').onclick=()=>{
  undo=null;showSecond(true);
  $('lora2').value='';$('enabled2').checked=false;
  $('strength2').value=$('strengthNumber2').value='0.6';
  update();releaseIdle();
  $('secondLora').scrollIntoView({block:'nearest'});
};
$('removeLora').onclick=()=>{
  undo=null;showSecond(false);update();$('addLora').focus();
};
$('loraFolder').onclick=()=>api('open-loras').catch(failure);
$('output').onclick=()=>api('output').catch(failure);
$('refresh').onclick=async()=>{
  try{
    const {names}=await api('loras');listLoRAs(names);
    notify(tr('LoRA一覧を更新しました（')+names.length+tr('件）。'));
  }catch(e){failure(e);}
};
$('advanced').ontoggle=()=>{
  if($('advanced').open) $('advanced').scrollIntoView({block:'nearest'});
};
$('editor').oninput=()=>{undo=null;update();};
function releaseIdle(){
  if(!prefs.idle||!$('hold').checked||!canReuse()) api('release').catch(failure);
}
$('editor').onchange=releaseIdle;
$('device').onchange=()=>{update();releaseIdle();saveLater();runSetup();};

function addInfo(type,text,title=''){
  const span=document.createElement('span');
  span.append(icon(type),text);span.title=title;
  $('info').append(span);
}
function showInfo() {
  $('info').replaceChildren();
  if(!active) return;
  const a=active;
  addInfo('size', (a.width||$('picture').naturalWidth)+' × '+(a.height||$('picture').naturalHeight));
  if(a.seed!==undefined) addInfo('hash','Seed '+a.seed);
  if(a.format) addInfo('picture',formats[a.format]+(a.quality!=null?' '+a.quality:''),
      a.format==='png'?tr('PNGの圧縮度'):tr('保存形式と品質'));
  const used=slots.filter(id=>a['name'+id]);
  if(a.name!==undefined) addInfo('layers',used.length?'LoRA '+used.map(id=>a['strength'+id]).join(' + '):tr('LoRA なし'),
    used.map(id=>a['name'+id]+(a['loraApplied'+id]?tr(' ・ ')+a['loraApplied'+id]+'/'+a['loraTotal'+id]+tr(' 項目を適用'):'')).join('\n'));
  if(a.sample)addInfo('picture',imageTitle(a),a.prompt);
  if(a.seconds) addInfo('clock',a.seconds.toFixed(1)+tr(' 秒')+(a.execution==='再利用'?tr(' · 再利用'):''),localMessage(a.execution));
}
function fit() {
  const im=$('picture');
  if(!im.naturalWidth) return;
  const factor=Math.min(($('full').clientWidth-24)/im.naturalWidth,($('full').clientHeight-24)/im.naturalHeight);
  im.style.width=Math.max(1,Math.round(im.naturalWidth*factor))+'px';
}
new ResizeObserver(fit).observe($('full'));
$('picture').onload=()=>{fit();showInfo();if($('lightbox').open) openLarge();};
$('picture').onerror=()=>{
  $('full').hidden=true;$('zoom').disabled=true;
  $('empty').hidden=false;$('empty').textContent=tr('画像を開けません。一覧を更新してください。');
};
function setPreview(index) {
  const list=library[group];
  const pos=list.length?(index+list.length)%list.length:0;
  current[group]=pos;
  active=list[pos];
  $('position').textContent=active?(pos+1)+' / '+list.length:'';
  $('badge').textContent=!active?'':active.sample?tr('作例'):active.legacy?tr('旧画像'):tr('保存済み');
  $('prev').hidden=$('next').hidden=list.length<2;
  $('full').hidden=!active;
  $('empty').hidden=!!active;
  $('empty').textContent=tr('生成した画像がここに並びます。');
  $('zoom').disabled=!active;
  $('apply').disabled=busy||!active?.width;
  $('compare').disabled=!active||library.history.length+library.samples.length<2;
  $('apply').querySelector('span').textContent=active?.legacy?tr('数値設定を使う'):active?.sample?tr('この作例を使う'):tr('この設定を使う');
  if(active){
    $('picture').alt=imageTitle(active);
    $('picture').src='image/'+active.id;
    $('full').title=imageTitle(active)+tr('　クリックで拡大');
  }
  showInfo();
  [...$('strip').children].forEach((b,i)=>b.setAttribute('aria-pressed',i===pos));
  const btn=$('strip').children[pos];
  if(btn){
    const el=$('strip');
    if(btn.offsetLeft<el.scrollLeft) el.scrollLeft=btn.offsetLeft;
    else if(btn.offsetLeft+btn.offsetWidth>el.clientWidth+el.scrollLeft)
      el.scrollLeft=btn.offsetLeft+btn.offsetWidth-el.clientWidth;
  }
}
function switchLibrary(target) {
  group=target;
  const list=library[group];
  for(const name of ['samples','history']) $(name).setAttribute('aria-pressed',group===name);
  $('reload').hidden=group!=='history';
  $('count').textContent=library.history.length;
  $('strip').replaceChildren(...list.map((item,i)=>{
    const button=document.createElement('button'),pic=document.createElement('img');
    button.title=imageTitle(item);button.setAttribute('aria-label',imageTitle(item));
    pic.alt='';pic.loading='lazy';pic.src='thumb/'+item.id;
    button.append(pic);
    button.onclick=()=>setPreview(i);
    if(item.sample)button.ondblclick=()=>{setPreview(i);$('apply').click();};
    return button;
  }));
  setPreview(Math.min(current[group],list.length-1));
}
$('samples').onclick=()=>openSamples(current.samples);
$('history').onclick=()=>switchLibrary('history');
$('reload').onclick=async()=>{
  try{
    const entries=await api('history');
    if(!busy){library.history=entries;current.history=0;switchLibrary('history');}
  }catch(e){failure(e);}
};
$('prev').onclick=()=>setPreview(current[group]-1);
$('next').onclick=()=>setPreview(current[group]+1);
$('strip').addEventListener('wheel',e=>{
  if($('strip').scrollWidth>$('strip').clientWidth && Math.abs(e.deltaY)>Math.abs(e.deltaX)){
    $('strip').scrollLeft+=e.deltaY;
    e.preventDefault();
  }
},{passive:false});
function openLarge() {
  if(!active) return;
  const im=$('picture');
  const zoom=Math.min(innerWidth*.96/im.naturalWidth,innerHeight*.96/im.naturalHeight);
  $('large').setAttribute('width',Math.round(im.naturalWidth*zoom));
  $('large').src=$('picture').src;$('large').alt=imageTitle(active);
  if(!$('lightbox').open) $('lightbox').showModal();
}
$('full').onclick=$('zoom').onclick=openLarge;
$('lightbox').onclick=e=>{
  if(e.target!==$('large')) $('lightbox').close();
};
window.addEventListener('resize',()=>{if($('lightbox').open) openLarge();});
function setBusy(flag){
  busy=flag;
  $('generate').hidden=flag;
  $('progress').hidden=$('stop').hidden=!flag;
  $('stop').disabled=false;
  $('device').disabled=$('editor').disabled=$('reload').disabled=flag;
  $('language').disabled=$('settings').disabled=$('batch').disabled=$('undo').disabled=flag;
  $('format').disabled=$('quality').disabled=$('qualitySlider').disabled=flag;
  $('apply').disabled=flag||!active?.width;
}
$('stop').onclick=()=>{
  $('stop').disabled=true;
  notify(tr('中断しています…'));
  api('stop').catch(failure);
};
$('config').onsubmit=async e=>{
  e.preventDefault();
  if(busy||!initialized||$('generate').disabled||document.querySelector('dialog[open]'))return;
  closeSuggestions();
  undo=null;
  if(prefs.autoFormat)formatPrompt();
  const data={...read(),count:+$('batch').value};
  if(!data.prompt.trim()){notify(tr('プロンプトを入力してください。'),true);$('prompt').focus();return;}
  saveDraft();setBusy(true);
  notify(data.device==='cpu'?tr('CPUで生成中です。'):tr('GPUで生成中です。'));
  let running=true,completed=0,timer;
  const receive=items=>{
    if(!items||items.length<=completed)return;
    library.history.unshift(...items.slice(completed).reverse());
    completed=items.length;current.history=0;
    switchLibrary('history');
  };
  const poll=async()=>{
    try{
      const state=await api('progress',{received:completed});
      if(running&&state.phase){
        receive(state.items);
        const label=[data.count>1?state.index+' / '+state.count+tr(' 枚'):'',localMessage(state.phase),
          state.step?state.step+' / '+state.steps+tr(' ステップ'):'',state.seconds.toFixed(1)+tr(' 秒'),
          state.free==null?'':tr('空きVRAM ')+(state.free/1024).toFixed(1)+' GiB'];
        $('elapsed').textContent=label.filter(Boolean).join('　');
        $('stepsDone').hidden=!state.step;
        $('stepsDone').max=state.steps;
        $('stepsDone').value=state.step;
      }
    }catch{}
    if(running)timer=setTimeout(poll,240);
  };
  $('elapsed').textContent=tr('準備中');$('stepsDone').hidden=true;
  timer=setTimeout(poll,100);
  try{
    const response=await api('generate',data);
    receive(response.items);
    const result=response.items?.at(-1);
    if(result&&data.random)$('seed').value=result.seed;
    if(response.cancelled){notify(completed?tr('中断しました。')+completed+tr('枚を保存しました。'):tr('生成を中断しました。'));return;}
    if(response.partialError){notify(completed+tr('枚を保存。')+localMessage(response.partialError),true);return;}
    if(!result)throw Error(tr('画像を保存できませんでした。'));
    const applied=slots.filter(id=>result['loraApplied'+id]).map(id=>result['loraApplied'+id]+'/'+result['loraTotal'+id]);
    const saved=isEnglish()
      ? 'Saved '+(completed>1?completed+' × ':'')+formats[result.format]+'.'
      : formats[result.format]+'を'+(completed>1?completed+'枚':'')+'保存しました。';
    const counts=applied.length?' · LoRA '+applied.join(', ')+tr(' 項目を適用'):'';
    notify(localMessage(response.items.find(r=>r.notice)?.notice)||saved+counts);
    if(matchMedia('(max-width:745px)').matches) document.querySelector('.workspace').scrollIntoView({block:'start'});
  }catch(err){failure(err);}
  finally{running=false;clearTimeout(timer);setBusy(false);saveLater();}
};
window.addEventListener('keydown',e=>{
  if(e.isComposing||e.defaultPrevented||document.querySelector('dialog[open]')) return;
  if(e.key==='Enter'&&e.ctrlKey&&!busy&&!$('lightbox').open){
    e.preventDefault();$('config').requestSubmit();return;
  }
  if(e.target.closest('input,textarea,select,summary')) return;
  if(['ArrowRight','ArrowLeft'].includes(e.key)&&active){
    e.preventDefault();setPreview(current[group]+(e.key==='ArrowRight'?1:-1));
    if(e.target.closest('#strip')) $('strip').children[current[group]].focus({preventScroll:true});
  }
});
let setupView=null;
let setupSeq=0,cudaAvailable=false,getting=false,review=null;
function showReview(s){
  const open=$('firstRun').open;
  review=s;
  s.available.forEach((found,i)=>$('have'+i).textContent=found?tr('検出済み'):tr('取得'));
  $('reviewEngine').textContent=tr('描画エンジン · ')+(s.device==='gpu'?'NVIDIA GPU':'CPU');
  $('haveEngine').textContent=s.engineReused?tr('検出済み'):s.cached?tr('展開のみ'):tr('取得');
  const bytes=s.total-s.done;
  $('neededSize').textContent=bytes?tr('追加取得　約')+(bytes>=1e9?(bytes/1e9).toFixed(2)+' GB':Math.ceil(bytes/1e6)+' MB'):tr('追加ダウンロードなし');
  if(!open){$('acceptTerms').checked=false;$('prepareNow').disabled=true;}
  if(!$('firstRun').open)openPanel($('firstRun'));
}
$('acceptTerms').onchange=()=>{$('prepareNow').disabled=!$('acceptTerms').checked;};
$('prepareNow').onclick=()=>{
  if(!review||!$('acceptTerms').checked)return;
  const revision=review.revision;
  $('firstRun').close();
  runSetup('setup-accept',{revision,consent:true});
};
$('reviewSource').onclick=()=>{$('firstRun').close();runSetup('setup-source');};
function paintSetup(s,refresh=false){
  setupView=s;
  const ready=s.phase==='ready' && s.device===$('device').value;
  getting=['checking','download','install'].includes(s.phase);
  $('install').hidden=ready;
  $('generate').disabled=!ready;
  $('installLabel').textContent=localMessage(s.message);
  review=s.phase==='review'?s:null;
  $('installAction').textContent=getting?tr('中断'):review?tr('利用条件を確認'):tr('再開');
  $('installBar').hidden=!getting;
  $('installBytes').textContent=s.total?(s.done/1e6).toFixed(0)+' / '+(s.total/1e6).toFixed(0)+' MB':'';
  if(s.total){$('installBar').max=s.total;$('installBar').value=s.done;}
  else $('installBar').removeAttribute('value');
  $('readyStatus').textContent=ready?tr('準備完了'):localMessage(s.message);
  $('locations').textContent=[...(s.sources||[]).map(x=>tr('参照先　')+x),...(s.models||[]),s.engine||''].filter(Boolean).join('\n');
  $('resetSource').disabled=!s.sources?.length;
  $('recheck').disabled=getting;
  if(review&&(!refresh||$('firstRun').open))showReview(s);
}
async function runSetup(action='setup-start',extra={}){
  const seq=++setupSeq;
  $('generate').disabled=true;
  try{
    if(getting && action!=='setup-status'){
      await api('setup-pause');
      for(;;){
        const s=await api('setup-status');
        if(seq!==setupSeq)return;
        if(!['checking','download','install'].includes(s.phase))break;
        await new Promise(r=>setTimeout(r,180));
      }
    }
    const s=await api(action,{device:$('device').value,...extra});
    if(seq!==setupSeq)return;
    paintSetup(s);
    if(getting)setTimeout(()=>{if(seq===setupSeq)runSetup('setup-status');},500);
    if(s.phase==='ready' && s.device!==$('device').value)runSetup();
  }catch(e){
    if(seq===setupSeq)paintSetup({phase:'failed',message:e.message});
  }
}
$('installAction').onclick=()=>review?showReview(review):runSetup(getting?'setup-pause':'setup-start');
$('useExisting').onclick=$('selectSource').onclick=()=>runSetup('setup-source');
$('resetSource').onclick=()=>runSetup('setup-clear');
$('recheck').onclick=()=>runSetup('setup-recheck');
// Changing language must leave the editor, gallery, setup and consent state intact.
for(const button of document.querySelectorAll('[data-language]'))button.onclick=async()=>{
  if(!initialized||busy)return;
  const buttons=document.querySelectorAll('[data-language]');
  buttons.forEach(b=>b.disabled=true);
  try{
    prefs=await api('preferences',{language:isEnglish()?'ja':'en'});
    setLanguage(prefs.language);
    const emptySlot=$('lora2').querySelector('option[value=""]');
    if(emptySlot)emptySlot.textContent=tr('None（未選択）');
    if(!loraNames.length&&$('lora').options.length)$('lora').options[0].textContent=tr('LoRAがありません');
    if($('quality').validity.valid)setFormat($('format').value,+$('quality').value);
    $('expandPrompt').title=$('expandPrompt').getAttribute('aria-pressed')==='true'?tr('入力欄を元の高さに戻す'):tr('入力欄を広げる');
    switchLibrary(group);
    update();
    if(setupView)paintSetup(setupView,true);
    startTools();
  }catch(e){failure(e);}
  finally{buttons.forEach(b=>b.disabled=busy);}
};
async function init(){
  const config=await api('init');
  setLanguage(config.prefs.language||(navigator.language.startsWith('ja')?'ja':'en'));
  prefs=config.prefs;favorites=config.favorites;defaultFolder=config.defaultFolder;
  library={samples:config.samples,history:config.history};
  $('model').textContent=config.model;
  if(!config.avif) $('format').querySelector('[value=avif]').disabled=true;
  setFormat('webp');
  $('editor').disabled=false;
  cudaAvailable=config.cuda;
  $('device').querySelector('[value=gpu]').disabled=!cudaAvailable;
  $('device').value=cudaAvailable && config.mode!=='cpu'?'gpu':'cpu';
  setupPortable(config);
  listLoRAs(config.names);
  if(config.names.length){
    if(config.names.includes('lora_luc_anima.safetensors'))$('lora').value='lora_luc_anima.safetensors';
    $('enabled').checked=true;
  }
  const sample=library.samples[0];
  $('prompt').value=sample?.prompt||config.example;
  $('seed').value=sample?.seed??config.seed;
  $('samples').hidden=!sample;
  switchLibrary(sample?'samples':'history');
  if(config.draft?.prompt!==undefined)restore(config.draft);
  update();
  if(config.mode==='cpu')$('device').value='cpu';
  if(config.mode==='gpu'&&cudaAvailable)$('device').value='gpu';
  initialized=true;
  if(config.mode==='gpu'&&!cudaAvailable) {
    paintSetup({phase:'failed',message:tr('GPUを使用できません。CPUを追加するには「再開」を押してください。')});
  }else runSetup();
  startTools();
  const pulse=setInterval(()=>api('ping').catch(()=>clearInterval(pulse)),20000);
  window.addEventListener('pagehide',()=>{
    saveDraft(true);
    navigator.sendBeacon('close',new Blob(['{}'],{type:'application/json'}));
  });
}
window.addEventListener('DOMContentLoaded',()=>init().catch(failure));
