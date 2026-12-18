import {FlpBridge} from './bridge.js';
const $=id=>document.getElementById(id);
let state={delay:400,count:0},events=[],sequence=0,paused=true,running=false,saveBusy=false,bridge;
function status(text){$('status').textContent=text}
function paint(){ $('count').textContent=state.count;$('delay').value=state.delay;$('delayValue').textContent=state.delay;$('run').disabled=paused||running||saveBusy||!!bridge?.unsureSave;$('save').disabled=!bridge?.port||running||saveBusy;$('delay').disabled=paused||running||saveBusy||!!bridge?.unsureSave; }
function event(eventType,payload){events.push({eventId:crypto.randomUUID(),sequence:++sequence,eventType,taskId:'protocol-practice',itemId:`sample-${state.count}`,runId:`run-${state.count}`,payload})}
async function save(){saveBusy=true;paint();try{const result=await bridge.save({state,progress:{level:'basic',completedTaskIds:[]},events});events=events.filter(e=>!result.eventIds.includes(e.eventId));status(`已保存修订 ${result.revision}`);return result;}catch(e){status(e.message);throw e;}finally{saveBusy=false;paint()}}
async function waitRun(){while(running)await new Promise(r=>setTimeout(r,30))}
async function prepareExit(){
  paused=true;paint();await waitRun();
  // Recover the exact earlier request before taking the final snapshot. Its
  // ACK may have been lost even though the host already persisted that revision.
  if(bridge.saving||bridge.unsureSave)await save();
  // Always make a new checkpoint for this exit; a replayed old ACK is not proof
  // that the final state was captured after host.prepareExit.
  await save();
}
try{
  bridge=new FlpBridge({onStatus:status,onRestore:r=>{if(r.state){if(!Number.isInteger(r.state.count)||!Number.isInteger(r.state.delay)||r.state.count<0||r.state.delay<100||r.state.delay>1500)throw new Error('练习存档不符合预期');state=r.state;}paint()},onStart:()=>{paused=false;paint()},onPause:async()=>{paused=true;await waitRun();paint()},onResume:()=>{paused=false;paint()},onExit:prepareExit,});
}catch(e){status(e.message)}
$('delay').addEventListener('input',e=>{const old=state.delay;state.delay=Number(e.target.value);event('parameter.changed',{name:'delay',before:old,after:state.delay});paint()});
$('run').addEventListener('click',async()=>{running=true;paint();status('工件正在经过传感器……');await new Promise(r=>setTimeout(r,state.delay));state.count++;event('run.finished',{sensorTriggered:true,simulation:true,aiUsed:false});running=false;paint();status('传感器已触发。这个练习未使用 AI。')});
$('save').addEventListener('click',()=>save().catch(()=>{}));
window.addEventListener('pagehide',()=>bridge?.close());
