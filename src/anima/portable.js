'use strict';
let portableConfig,storageOn;
function setupPortable(config){
  portableConfig=config;storageOn=config.portable;
  $('pictureTargets').hidden=!config.portable;
  $('useUSB').onclick=()=>showFolder('');
  $('usePC').onclick=()=>showFolder(config.pictures);
}
function openSamples(index){
  if(busy||!library.samples.length)return;
  switchLibrary('samples');
  const grid=$('sampleGrid');
  function choose(i){
    index=i;
    const s=library.samples[i];
    [...grid.children].forEach((el,j)=>el.setAttribute('aria-pressed',i===j));
    $('samplePreview').src='image/'+s.id;
    $('sampleName').textContent=imageTitle(s);
    $('sampleMeta').textContent='512 × 512 · Seed '+s.seed+' · 8 steps · CFG 1 · '+(s.name?'Luc 0.6':tr('LoRA なし'));
    $('sampleText').textContent=s.prompt;
    setPreview(i);
  }
  function adopt(only){
    $('sampleBox').close();
    if(only){
      undo=snapshot();
      $('prompt').value=library.samples[index].prompt;
      update();notify(tr('プロンプトを反映しました。'));
    }else $('apply').click();
    saveLater();
  }
  grid.replaceChildren(...library.samples.map((s,i)=>{
    const b=document.createElement('button'),im=document.createElement('img');
    im.src='thumb/'+s.id;im.alt=imageTitle(s);b.title=im.alt;
    b.append(im);b.onclick=()=>choose(i);b.ondblclick=()=>adopt(false);
    return b;
  }));
  $('onlyPrompt').onclick=()=>adopt(true);
  $('useSample').onclick=()=>adopt(false);
  choose(index);openPanel($('sampleBox'));
}
(()=>{
const modes=[...document.querySelectorAll('[name=pack]')];
const pickMode=()=>modes.find(x=>x.checked).value;
let healthy=false,repairing=false,selection='',watch,working=false,phase='',stageSerial=0;
const box=$('offlineBox'),actionButton=$('packAction');
const phaseNames={scan:'ファイルを確認中',review:'作成内容の確認',download:'不足分を取得中',extract:'エンジンを展開中',copy:'コピー中',verify:'整合性を確認中',commit:'ファイルを更新中',complete:'完了',paused:'中断しました',error:'処理できませんでした'};
const readable=n=>n>=1e9?(n/1e9).toFixed(2)+' GB':n?Math.ceil(n/1e6)+' MB':'0 MB';
const hint=()=>{
  $('modeHint').textContent=repairing?tr('このアプリ内のモデルとエンジンを検査します。'):
    tr({cpu:'CPU用のエンジンだけを入れます。GPUがないPCでも使えます。',gpu:'GPU用のエンジンだけを入れます。対応するNVIDIA GPUとドライバーが必要です。',both:'標準構成です。1つのフォルダーに両方を入れ、起動後に右上でCPUとGPUを切り替えられます。'}[pickMode()]);
};
modes.forEach(el=>el.onchange=hint);
function resetPack(){
  phase='idle';healthy=false;working=false;clearTimeout(watch);stageSerial++;
  $('packOptions').hidden=repairing;
  $('packBar').removeAttribute('value');
  $('offlineChoices').hidden=false;$('packProgress').hidden=true;
  $('changePack').hidden=true;
  actionButton.textContent=tr(repairing?'検査を開始':'内容を確認');
  actionButton.disabled=!repairing&&!selection;
  hint();
}
function display(s){
  phase=s.phase;
  working=['scan','download','extract','copy','verify','commit'].includes(phase);
  healthy=repairing&&phase==='review'&&!s.changed;
  const review=phase==='review',done=phase==='complete',valid=review&&s.free>=s.required;
  $('offlineChoices').hidden=true;$('packProgress').hidden=false;
  $('changePack').hidden=working;
  $('packLabel').textContent=tr(repairing&&review?(s.changed?'修復内容の確認':'問題はありません'):phaseNames[phase]);
  const bar=$('packBar');
  bar.hidden=!working;
  const [n,total]=phase==='download'?[s.received||0,s.amount]:phase==='copy'?[s.done,s.total]:
    phase==='scan'?[s.index,s.count]:phase==='verify'?[s.index,s.changed]:[0,0];
  if(total){bar.max=total;bar.value=n||0;}else bar.removeAttribute('value');
  let lines=[];
  if(review||done){
    lines=[s.folder,tr('構成の容量')+'  '+readable(s.size),tr('変更ファイル')+'  '+s.changed+' / '+s.count+'  ·  '+readable(s.total)];
    if(!repairing)lines.splice(1,0,tr('選択した構成')+'  '+modes.find(x=>x.checked).parentElement.querySelector('b').textContent);
    if(review)lines.push(tr('追加ダウンロード')+'  '+readable(s.download),tr('必要な空き')+'  '+readable(s.required)+'   /   '+tr('空き容量')+'  '+readable(s.free));
    if(!repairing&&s.existing)lines.push(tr('既存の版を更新します。ほかのエンジンや画像は残ります。'));
    if(review&&!valid)lines.push(tr('保存先の空き容量が不足しています。'));
    if(done&&!repairing)lines.push(tr('起動ファイル')+'  Anima Lite Portable.exe');
  }else if(s.message)lines=[localMessage(s.message)];
  else if(total)lines=[['copy','download'].includes(phase)?readable(n||0)+' / '+readable(total):((n||0)+' / '+total)];
  if(phase==='copy'&&s.speed)lines.push((s.speed/1e6).toFixed(1)+' MB/s');
  $('packDetail').textContent=lines.join('\n');
  $('packFile').textContent=s.file||'';
  actionButton.disabled=phase==='commit'||(review&&!valid);
  actionButton.textContent=tr(working?'中断':review?(repairing?(s.changed?'修復する':'閉じる'):'作成開始'):done?'閉じる':'再開');
  if(working)watch=setTimeout(()=>callPack('portable-status'),400);
  if(done&&repairing && (s.mode==='both'||s.mode===$('device').value))runSetup('setup-recheck');
}
async function callPack(route,data={}){
  clearTimeout(watch);
  const stamp=++stageSerial;
  actionButton.disabled=true;
  try{
    const result=await api(route,data);
    if(stamp===stageSerial&&box.open)display(result);
  }catch(e){if(stamp===stageSerial)display({phase:'error',message:e.message});}
}
async function openPack(repair){
  repairing=repair;
  $('offlineTitle').textContent=tr(repair?'環境チェック・修復':'オフライン版を作成');
  $('hardware').hidden=!repair;
  $('includeDraft').checked=false;
  modes.find(x=>x.value===(repair?(portableConfig.mode||$('device').value):'both')).checked=true;
  resetPack();openPanel(box);
  if(repair){
    $('hardware').textContent=tr('確認中…');
    try{
      const s=await api('portable-info');
      $('hardware').textContent=[s.cpu,s.gpu?'GPU · '+s.gpu:tr('NVIDIA GPU 未検出'),s.cuda?tr('CUDA 対応'):tr('CPUを推奨'),s.home].join('\n');
    }catch(e){warn(box,e);}
  }
}
$('newPortable').onclick=()=>openPack(false);
$('doctor').onclick=()=>openPack(true);
$('changePack').onclick=resetPack;
$('chooseTarget').onclick=async()=>{
  $('chooseTarget').disabled=true;
  try{
    const r=await api('portable-pick');
    if(r.folder){selection=r.folder;$('targetPath').textContent=selection;actionButton.disabled=false;box.querySelector('.alert')?.remove();}
  }catch(e){warn(box,e);}
  finally{$('chooseTarget').disabled=false;}
};
actionButton.onclick=()=>{
  if(working)return callPack('portable-stop');
  if(phase==='complete'||healthy)return box.close();
  if(phase==='review')return callPack('portable-start',{approved:true});
  return callPack('portable-scan',{repair:repairing,mode:pickMode(),portable:$('keepPortable').checked,extra:$('includeExtra').checked,
      draft:!repairing&&$('includeDraft').checked?snapshot():null});
};
box.onclose=()=>{
  ++stageSerial;clearTimeout(watch);
  if(working)api('portable-stop').catch(failure);
};
})();
