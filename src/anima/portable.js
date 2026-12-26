'use strict';
let portableConfig;
function setupPortable(config){
  portableConfig=config;
  $('homePath').textContent=config.home;
  $('openHome').onclick=()=>api('open-home').catch(e=>warn($('preferences'),e));
  $('pictureTargets').hidden=false;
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
