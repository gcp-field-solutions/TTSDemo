// Executes the real page/config functions against a minimal DOM. No browser or API credentials.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

function fixture(){
  const classes = selected => ({contains:name=>name==='selected'&&selected, toggle(){}});
  const names=['gemini','wavenet','learn','sources'];
  const nav=names.map(name=>({dataset:{page:name},disabled:false,classList:classes(false)}));
  const roots=Object.fromEntries(names.map(name=>[name,{
    id:'page-'+name, hidden:false, querySelector(selector){
      if(selector==='[data-id="dialogue"]') return name==='gemini'?{classList:classes(true)}:null;
      if(selector==='[data-voice-filter].selected') return {dataset:{voiceFilter:'female'}};
      return null;
    },
  }]));
  const context=vm.createContext({
    document:{getElementById:id=>roots[id.replace('page-','')]||(['show-guide','show-readme'].includes(id)?{}:null),querySelectorAll:selector=>selector==='.nav'?nav:Object.values(roots)},
    window:{addEventListener(){},scrollTo(){}},console,
  });
  const source=readFileSync(new URL('../static/app.js',import.meta.url),'utf8').replace(/init\(\);\s*$/,'');
  vm.runInContext(source,context);
  vm.runInContext(`catalog={workspaces:[{id:'gemini',family:'gemini'},{id:'wavenet',family:'classic'}]}; primed.add('gemini'); primed.add('wavenet'); active='gemini'; mode='dialogue';`,context);
  return {context,nav,run:code=>vm.runInContext(code,context)};
}

test('dialogue -> classic -> dialogue keeps displayed and submitted mode aligned',()=>{
  const {run}=fixture();
  run("page('wavenet')"); assert.equal(run('config().mode'),'single');
  run("page('gemini')"); assert.equal(run('config().mode'),'dialogue');
  run("page('sources'); page('gemini')"); assert.equal(run('config().mode'),'dialogue');
  run("page('wavenet'); page('gemini'); page('wavenet'); page('gemini')");
  assert.equal(run('config().mode'),'dialogue');
});

test('running request retains its workspace; documents remain available; completion restores navigation',()=>{
  const {run,nav}=fixture();
  run('setBusy(true)');
  assert.equal(nav.find(n=>n.dataset.page==='wavenet').disabled,true);
  assert.equal(nav.find(n=>n.dataset.page==='sources').disabled,false);
  run("page('wavenet')"); assert.equal(run('active'),'gemini');
  run("page('sources')"); assert.equal(run('active'),'gemini');
  run('setBusy(false)'); assert.equal(nav.find(n=>n.dataset.page==='wavenet').disabled,false);
  run("page('wavenet')"); assert.equal(run('active'),'wavenet');
});
