'use strict';
let saveTimer,indexTimer,folderChoice,triggerFile,compareA,compareB;
const flags=['suggest','daily','embed','remember','autoFormat'];
const dictLabels={main:'タグ辞書',ja:'日本語翻訳',artist:'アーティスト',character:'キャラクター'};
const namesOf=ids=>ids.map(k=>tr(dictLabels[k])).join(isEnglish()?', ':'・');
function saveDraft(leaving=false){
  clearTimeout(saveTimer);
  if(!initialized||!prefs.remember||!$('config').checkValidity()&&promptField.value.trim())return;
  const data=snapshot();
  if(!data.prompt.trim()&&Object.values(data).some(v=>Number.isNaN(v)))return;
  if(leaving)navigator.sendBeacon('draft',new Blob([JSON.stringify(data)],{type:'application/json'}));
  else api('draft',data).catch(failure);
}
function saveLater(){
  clearTimeout(saveTimer);
  if(initialized&&prefs.remember)saveTimer=setTimeout(()=>saveDraft(),650);
}
$('batch').onchange=()=>{setFormat($('format').value);saveLater();};
$('format').addEventListener('change',saveLater);
for(const box of document.querySelectorAll('dialog.popup')){
  box.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>box.close());
  box.onclick=e=>{
    if(e.target!==box)return;
    const r=box.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)box.close();
  };
}
function warn(dialog,e){
  let el=dialog.querySelector('.alert');
  if(!el){el=document.createElement('p');el.className='alert';el.role='alert';dialog.append(el);}
  el.textContent=e.message;
}
function openPanel(box){
  box.querySelector('.alert')?.remove();box.showModal();
}
async function prepareIndex(action='tags-prepare',force=false){
  clearTimeout(indexTimer);
  const enabled=Object.keys(dictLabels).filter(k=>prefs.dictionaries[k]);
  const help=$('promptHelp');
  if(!prefs.suggest||!enabled.length){
    help.textContent=tr('英語・タグを直接入力');$('dictState').textContent=tr('補完はオフです。');return;
  }
  try{
    const state=await api(action,{force});
    const missing=enabled.filter(k=>state.failed[k]),pending=state.pending.filter(k=>enabled.includes(k));
    const activeCount=enabled.filter(k=>state.ready.includes(k)).length;
    const title=prefs.dictionaries.ja?tr('日本語でタグ検索'):tr('英語でタグ検索');
    help.textContent=pending.length?tr('辞書を準備中…'):activeCount?title+tr(' ・ Tabで確定'):tr('辞書なし ・ 直接入力できます');
    $('dictState').textContent=pending.length?tr('準備中　')+namesOf(pending):missing.length?
      namesOf(missing)+tr('の辞書を確認してください。'):activeCount+tr('種類の辞書を使用中');
    if(pending.length)indexTimer=setTimeout(()=>prepareIndex('tags-status'),450);
    else if(document.activeElement===promptField)suggest();
  }catch{
    help.textContent=tr('英語・タグを直接入力');$('dictState').textContent=tr('辞書の読み込みに失敗しました。');
  }
}
function startTools(){
  $('output').title=isEnglish()?'Open '+(prefs.folder||defaultFolder):(prefs.folder||defaultFolder)+' を開く';
  prepareIndex();
}
function showFolder(path){
  folderChoice=path;$('destination').textContent=$('destination').title=path||defaultFolder;
}
$('settings').onclick=()=>{
  for(const k of flags)$(k).checked=prefs[k];
  for(const k in dictLabels)$('dict-'+k).checked=prefs.dictionaries[k];
  $('idle').value=prefs.idle;$('rows').value=prefs.rows;showFolder(prefs.folder);
  $('storage').checked=storageOn;
  openPanel($('preferences'));
};
$('pick').onclick=async()=>{
  $('pick').disabled=true;
  try{const r=await api('pick-folder');if(r.folder)showFolder(r.folder);}
  catch(e){warn($('preferences'),e);}
  finally{$('pick').disabled=false;}
};
$('dictFolder').onclick=()=>api('tags-open').catch(e=>warn($('preferences'),e));
$('rebuild').onclick=()=>prepareIndex('tags-prepare',true);
$('resetFolder').onclick=()=>showFolder('');
$('savePrefs').onclick=async()=>{
  const data={dictionaries:{},rows:+$('rows').value,idle:+$('idle').value,folder:folderChoice,resetFolder:!folderChoice};
  for(const k of flags)data[k]=$(k).checked;
  for(const k in dictLabels)data.dictionaries[k]=$('dict-'+k).checked;
  const old=prefs;
  try{
    if(portableConfig.portable&&folderChoice===portableConfig.pictures)data.pictures=true;
    const change=storageOn!==$('storage').checked;
    if(change)storageOn=(await api('portable-storage',{portable:$('storage').checked})).portable;
    prefs=await api('preferences',data);
    if(old.idle!==prefs.idle){
      $('hold').checked=!!prefs.idle;
      await api('release');
    }
    if(old.folder!==prefs.folder){
      library.history=await api('history');current.history=0;
      switchLibrary(group);
    }
    $('preferences').close();startTools();update();saveDraft();notify(change?tr('保存先の切り替えは次回起動時に反映されます。'):tr('設定を保存しました。'));
  }catch(e){warn($('preferences'),e);}
};
function button(label,action){
  const b=document.createElement('button');b.type='button';b.textContent=label;b.onclick=action;
  return b;
}
function refreshFavorites(){
  const list=$('favList');
  list.replaceChildren();
  if(!Object.keys(favorites).length){
    list.textContent=tr('登録したプロンプトと生成設定がここに並びます。');return;
  }
  for(const [title,data] of Object.entries(favorites)){
    const row=document.createElement('div'),heading=document.createElement('h3'),desc=document.createElement('p');
    heading.textContent=title;desc.textContent=desc.title=data.prompt;
    const remove=button(tr('削除'),async()=>{
      if(!confirm(isEnglish()?'Remove “'+title+'” from favorites?':'「'+title+'」をお気に入りから削除しますか？'))return;
      try{favorites=await api('favorite',{title,remove:true});refreshFavorites();}
      catch(e){warn($('favDialog'),e);}
    });
    row.append(heading,desc,button(tr('追記'),()=>{$('favDialog').close();appendPrompt(data.prompt);}),
      button(tr('設定ごと使う'),()=>{$('favDialog').close();undo=snapshot();restore(data);}),remove);
    list.append(row);
  }
}
$('favorites').onclick=()=>{$('favName').value='';refreshFavorites();openPanel($('favDialog'));};
$('saveFav').onclick=async()=>{
  const title=$('favName').value.trim();
  if(Object.hasOwn(favorites,title)&&!confirm(isEnglish()?'Overwrite “'+title+'”?':'「'+title+'」を上書きしますか？'))return;
  try{
    favorites=await api('favorite',{title,data:read()});$('favName').value='';
    $('favDialog').querySelector('.alert')?.remove();refreshFavorites();
  }catch(e){warn($('favDialog'),e);}
};
$('favName').onkeydown=e=>{if(!e.isComposing&&e.key==='Enter')$('saveFav').click();};
function showTrigger(r){
  $('triggerText').value=r.text;
  $('triggerSource').textContent=r.manual?tr('手動登録済み。空欄で登録すると解除できます。'):
    r.text?tr('ファイルのメタデータから取得しました。'):tr('指定語がないため、必要な場合は手動で登録できます。');
}
for(const id of slots)$('trigger'+id).onclick=async()=>{
  const name=$('lora'+id).value;
  try{
    const result=await api('trigger',{name});
    if(busy||$('lora'+id).value!==name)return;
    triggerFile=name;$('triggerName').textContent=name;
    showTrigger(result);openPanel($('triggerDialog'));
  }catch(e){failure(e);}
};
$('registerTrigger').onclick=async()=>{
  try{showTrigger(await api('trigger',{name:triggerFile,text:$('triggerText').value}));}
  catch(e){warn($('triggerDialog'),e);}
};
$('insertTrigger').onclick=()=>{
  const text=$('triggerText').value.trim();
  if(!text)return $('triggerText').focus();
  $('triggerDialog').close();appendPrompt(text);
};
function canDrop(e){return e.dataTransfer.types.includes('Files');}
let dragDepth=0;
document.addEventListener('dragenter',e=>{
  if(canDrop(e)){
    e.preventDefault();dragDepth++;
    if(!busy&&!document.querySelector('dialog[open]'))$('dropHint').hidden=false;
  }
});
document.addEventListener('dragover',e=>{if(canDrop(e))e.preventDefault();});
document.addEventListener('dragleave',e=>{
  if(canDrop(e)&&--dragDepth<=0){dragDepth=0;$('dropHint').hidden=true;}
});
document.addEventListener('drop',async e=>{
  if(!canDrop(e))return;
  e.preventDefault();dragDepth=0;$('dropHint').hidden=true;
  if(busy||document.querySelector('dialog[open]'))return;
  const file=e.dataTransfer.files[0];
  if(!file)return;
  const before=JSON.stringify(snapshot());
  try{
    const res=await fetch('import',{method:'POST',body:file});
    if(!res.ok)throw Error(res.status===413?tr('画像が大きすぎます（最大64 MiB）。'):tr('画像を読み込めませんでした。'));
    const data=await res.json();
    if(data.error)throw Error(data.error);
    if(busy||JSON.stringify(snapshot())!==before)return;
    undo=snapshot();restore(data);
  }catch(e){failure(e);}
});
function describePair(a){
  return [a.width&&a.width+'×'+a.height,a.seed!==undefined?tr('シード ')+a.seed:'',a.name?'LoRA '+a.strength:'',a.name2?'LoRA '+a.strength2:'',a.steps?a.steps+tr(' ステップ'):'',a.cfg?'CFG '+a.cfg:''].filter(Boolean).join(' · ')||imageTitle(a);
}
function drawPair(){
  for(const [side,item,n] of [['leftPic',compareA,'A'],['rightPic',compareB,'B']]){
    $(side).src='image/'+item.id;
    $('label'+n).textContent=n+'　'+describePair(item);
    $('label'+n).title=imageTitle(item)+'\n'+(item.prompt||'');
  }
  for(const b of $('pairStrip').children){
    b.disabled=b.dataset.id===compareA.id;
    b.setAttribute('aria-pressed',b.dataset.id===compareB.id);
  }
}
function compareMode(split){
  $('sideBySide').setAttribute('aria-pressed',!split);$('splitView').setAttribute('aria-pressed',split);
  $('pair').classList.toggle('split',split);$('reveal').hidden=!split;
}
$('compare').onclick=()=>{
  const list=[...library[group],...library[group==='samples'?'history':'samples']];
  compareA=active;compareB=list.find(a=>a!==compareA);
  if(!compareB)return;
  $('pairStrip').replaceChildren(...list.map(item=>{
    const b=button('',()=>{compareB=item;drawPair();}),pic=document.createElement('img');
    b.title=imageTitle(item);b.dataset.id=item.id;pic.alt=imageTitle(item);pic.loading='lazy';pic.src='thumb/'+item.id;
    b.append(pic);return b;
  }));
  $('reveal').value=50;$('reveal').oninput();
  compareMode(false);drawPair();openPanel($('comparison'));
};
$('swapPair').onclick=()=>{[compareA,compareB]=[compareB,compareA];drawPair();};
$('sideBySide').onclick=()=>compareMode(false);
$('splitView').onclick=()=>compareMode(true);
$('reveal').oninput=()=>{$('pair').style.setProperty('--split',$('reveal').value+'%');};
$('comparison').onclose=()=>{$('pairStrip').replaceChildren();$('leftPic').removeAttribute('src');$('rightPic').removeAttribute('src');};

