const $=id=>document.getElementById(id),origin='http://127.0.0.1:46501',key='flp-protocol-practice-1.0.1';
let iframe,port,sessionId,launchId,save={revision:0,stateSchemaVersion:'1',state:null,progress:{},events:[]},paused=false,exitRequestId=null;
let ledger=new Map(),pending=new Map();
const show=t=>$('status').textContent=t;
function envelope(type,payload={}){return{protocol:'flp.course',protocolVersion:'0.1',sessionId,requestId:crypto.randomUUID(),type,payload}}
function send(type,payload={}){const m=envelope(type,payload);pending.set(m.requestId,m.type);port.postMessage(m);return m.requestId}
function reply(m,ok,data){const r={protocol:'flp.course',protocolVersion:'0.1',sessionId,replyTo:m.requestId,ok,...(ok?{data}:{error:{code:'DEV_HOST_ERROR',message:String(data)}})};ledger.set(m.requestId,{input:JSON.stringify(m),response:r});port.postMessage(r)}
function close(){port?.close();port=null;iframe?.remove();iframe=null;$('pause').disabled=true;$('exit').disabled=true;show('已退出；可重新打开恢复最近存档')}
function receive(m){
  if(!m||m.protocol!=='flp.course'||m.protocolVersion!=='0.1'||m.sessionId!==sessionId)return;
  if(m.replyTo){if(!m.ok)$('error').textContent=m.error?.message||'控制请求失败';pending.delete(m.replyTo);return;}
  if(typeof m.requestId!=='string')return;
  const old=ledger.get(m.requestId);
  if(old){if(old.input===JSON.stringify(m))port.postMessage(old.response);else reply(m,false,'REQUEST_ID_REUSED');return}
  try{
    if(m.type==='course.ready'){reply(m,true,{});send('host.start');$('pause').disabled=false;$('exit').disabled=false;show('已启动协议练习');}
    else if(m.type==='checkpoint.save'){
      const p=m.payload;
      if(p?.stateSchemaVersion!=='1'||p.baseRevision!==save.revision||!p.state||!Array.isArray(p.events)||!p.progress)throw Error('状态无效或 REVISION_CONFLICT');
      if(new TextEncoder().encode(JSON.stringify(p)).length>2097152)throw Error('QUOTA_EXCEEDED');
      const all=new Map(save.events.map(e=>[e.eventId,e]));
      for(const e of p.events){if(typeof e.eventId!=='string')throw Error('eventId 缺失');if(all.has(e.eventId)&&JSON.stringify(all.get(e.eventId))!==JSON.stringify(e))throw Error('EVENT_ID_REUSED');all.set(e.eventId,e)}
      const next={revision:save.revision+1,stateSchemaVersion:'1',state:p.state,progress:p.progress,events:[...all.values()]};
      localStorage.setItem(key,JSON.stringify(next));save=next;reply(m,true,{revision:save.revision,savedAt:new Date().toISOString()});show(`已保存修订 ${save.revision}`);
    }else if(m.type==='course.exitReady'){
      if(!exitRequestId||m.payload?.exitRequestId!==exitRequestId||m.payload.revision!==save.revision)throw Error('退出确认不匹配');
      reply(m,true,{});setTimeout(close,50);
    }else if(m.type==='state.load')reply(m,true,save);
    else reply(m,false,'此开发宿主不支持该消息');
  }catch(e){reply(m,false,e.message);$('error').textContent=e.message}
}
window.addEventListener('message',e=>{
  const m=e.data;if(port||!iframe||e.origin!==origin||e.source!==iframe.contentWindow||m?.protocol!=='flp.course'||m.type!=='course.hello'||m.launchId!==launchId||!m.supportedProtocolVersions?.includes('0.1'))return;
  const channel=new MessageChannel();port=channel.port1;port.onmessage=e=>receive(e.data);port.start();
  iframe.contentWindow.postMessage({protocol:'flp.course',protocolVersion:'0.1',type:'host.init',launchId,payload:{sessionId,attemptId:'anonymous-dev-practice',capabilities:['checkpoint','evidence'],restore:save}},origin,[channel.port2]);
});
$('open').addEventListener('click',()=>{
  close();ledger.clear();pending.clear();exitRequestId=null;$('error').textContent='';
  try{save=JSON.parse(localStorage.getItem(key)||'null')||{revision:0,stateSchemaVersion:'1',state:null,progress:{},events:[]}}catch(e){$('error').textContent='本地存档损坏，请在浏览器中清除此练习数据';return}
  launchId=crypto.randomUUID();sessionId=crypto.randomUUID();paused=false;$('pause').textContent='暂停';
  iframe=document.createElement('iframe');iframe.title='独立课件协议练习';iframe.setAttribute('sandbox','allow-scripts allow-same-origin');
  iframe.src=`${origin}/web/index.html?hostOrigin=${encodeURIComponent(location.origin)}&launchId=${launchId}`;$('mount').append(iframe);show('连接中……');
});
$('pause').addEventListener('click',()=>{paused=!paused;send(paused?'host.pause':'host.resume');$('pause').textContent=paused?'继续':'暂停'});
$('exit').addEventListener('click',()=>{exitRequestId=send('host.prepareExit');show('等待最终保存……')});
$('full').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if($('runner').requestFullscreen)await $('runner').requestFullscreen();else throw Error('浏览器不支持全屏，请使用窗口最大化');}catch(e){$('error').textContent=e.message}});
document.addEventListener('fullscreenchange',()=>{$('full').textContent=document.fullscreenElement?'退出全屏':'全屏体验'});
