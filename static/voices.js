'use strict';
const $=id=>document.getElementById(id);let items=[],next='',busy=false,url='',intent=0,listEpoch=0,currentTask=null;
function status(s,error=false,state=error?'error':'loading'){
  $('status').textContent=s;$('status').classList.toggle('error',error);
  if(currentTask)window.DemoTasks.update(currentTask,{state,summary:s});
}
function begin(title){currentTask=window.DemoTasks.start({workspace:'voices',title});}
function finish(){currentTask=null;busy=false;controls();}
window.addEventListener('demo:open-task',event=>{if(event.detail.workspace==='voices')status('当前结果仅在本页保留。新测试不会重新载入先前试听，请从声库明确选择声音。');});
async function api(path='',method='GET',body){const r=await fetch('/api/voices'+path,{method,headers:body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined});const d=await r.json();if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:'请求失败，请检查输入。');return d;}
function controls(){
  for(const id of ['create','speak']){$(id).classList.toggle('busy',busy&&!!currentTask);$(id).setAttribute('aria-busy',String(busy&&!!currentTask));}
  $('status').setAttribute('aria-busy',String(busy&&!!currentTask));$('new-test').disabled=busy;
for(const id of ['source','search','voice'])$(id).disabled=busy;document.querySelectorAll('#form input,#form select,#form textarea').forEach(el=>el.disabled=busy);for(const id of ['create','speak','preview','load','remix-selected'])$(id).disabled=busy;$('more').disabled=busy||!next;$('delete').disabled=busy||$('source').value!=='mine'||!$('voice').value;}
function stop(){++intent;$('audio').pause();$('audio').removeAttribute('src');$('audio').load();if(url)URL.revokeObjectURL(url);url='';$('download').hidden=true;}
function show(d,token){if(token!==intent)return;const raw=Uint8Array.from(atob(d.audio),c=>c.charCodeAt(0));url=URL.createObjectURL(new Blob([raw],{type:d.mime}));$('audio').src=url;$('download').href=url;$('download').hidden=false;$('audio').play().catch(()=>{});}
function selection(){stop();const v=items.find(v=>v.id===$('voice').value);$('description').textContent=v?[v.language,v.gender,v.description].filter(Boolean).join(' · '):'未找到声音，可更换关键词或继续加载。';controls();}
async function load(more=false){const listRun=++listEpoch,source=$('source').value,search=$('search').value;busy=true;controls();try{const d=await api('?'+new URLSearchParams({source,search,page_token:more?next:''}));if(listRun!==listEpoch)return;items=more?items.concat(d.voices):d.voices;next=d.next_page_token;$('voice').replaceChildren(...items.map(v=>new Option(`${v.name} · ${v.language||v.type}`,v.id)));if(items.length&& !$('voice').value)$('voice').selectedIndex=0;selection();status(`已载入 ${items.length} 个声音。${next?'可继续加载下一页。':''}`);}catch(e){if(listRun===listEpoch)status(e.message,true);}finally{if(listRun===listEpoch){busy=false;controls();}}}
$('load').onclick=()=>load();$('more').onclick=()=>load(true);$('source').onchange=()=>load();$('voice').onchange=selection;
function mode(){const clone=$('mode').value==='replicate';$('prompt-fields').hidden=clone;$('base-box').hidden=$('mode').value!=='remix';$('replicate-fields').hidden=!clone;}
$('mode').onchange=mode;$('remix-selected').onclick=()=>{if(!$('voice').value)return;stop();$('mode').value='remix';$('base').value=$('voice').value;mode();$('prompt').focus();};
async function read(file,max){if(!file)throw Error('请同时提供本人参考与授权声明录音。');if(file.size>max)throw Error('录音过大，请检查 WAV 规格和时长。');return new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.onerror=()=>reject(Error('录音读取失败。'));r.readAsDataURL(file);});}
async function body(){const r={mode:$('mode').value,name:$('name').value,description:$('prompt').value,base_voice:$('base').value,language:$('language').value};if(r.mode==='replicate'){r.adult_owner_consent=$('confirmed').checked;if(!r.adult_owner_consent)throw Error('请先确认你是录音中的成年声音所有者并同意创建合成声音。');r.source_audio=await read($('reference').files[0],9_000_000);r.consent_audio=await read($('consent').files[0],4_500_000);}return r;}
$('preview').onclick=async()=>{try{$('payload').textContent=JSON.stringify(await api('/preview','POST',await body()),null,2);$('payload').parentElement.open=true;}catch(e){status(e.message,true);}};
$('form').onsubmit=async e=>{e.preventDefault();if(busy)return;stop();const token=intent;begin('创建原创声音');busy=true;controls();status('正在创建声音，通常需要数秒至一分钟…');try{const d=await api('','POST',await body());show(d,token);$('base').value=d.id;status('声音已创建，可试听、下载或在「我的声音」里继续使用。',false,'ok');}catch(e){status(e.message,true);}finally{finish();}};
$('speak').onclick=async()=>{if(busy)return;stop();const token=intent;begin('所选声音朗读');busy=true;controls();status('正在用所选声音朗读…');try{if(!$('voice').value)throw Error('请先选择一个声音。');const d=await api('/speak','POST',{voice:$('voice').value,text:$('text').value,style:$('style').value,model:$('model').value});show(d,token);status('语音已完成。',false,'ok');}catch(e){status(e.message,true);}finally{finish();}};
$('delete').onclick=async()=>{if(busy||!$('voice').value)return;if(!confirm('永久删除这个云端自定义声音？已有下载文件不受影响，之后将无法用这个声音 ID 合成。'))return;busy=true;controls();try{await api('/'+encodeURIComponent($('voice').value),'DELETE');await load();}catch(e){status(e.message,true);}finally{finish();}};
window.addEventListener('pagehide',stop);mode();api('/session').then(d=>{if(!d.configured)throw Error('服务端尚未配置 Cloud 项目。');return load();}).catch(e=>status(e.message,true));

$('new-test').onclick=()=>{if(busy)return;stop();$('form').reset();$('text').value=$('text').defaultValue;$('style').value=$('style').defaultValue;$('payload').textContent='';mode();status('已开始新测试。云端声音保留，可从声库重新选择。');try{sessionStorage.removeItem('demo-voices-draft');}catch(_){}};
const draftFields=['text','style','model','mode','name','prompt','language','base'];
try{const saved=JSON.parse(sessionStorage.getItem('demo-voices-draft')||'null');if(saved)for(const id of draftFields)if(typeof saved[id]==='string')$(id).value=saved[id];mode();}catch(_){}
window.addEventListener('pagehide',()=>{try{sessionStorage.setItem('demo-voices-draft',JSON.stringify(Object.fromEntries(draftFields.map(id=>[id,$(id).value]))));}catch(_){}});
