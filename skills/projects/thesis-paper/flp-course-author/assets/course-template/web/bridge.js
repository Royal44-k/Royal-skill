// FLP 0.1 author template adapter, not a complete production SDK.
export class FlpBridge {
  constructor({onRestore,onStart,onPause,onResume,onExit,onStatus}) {
    Object.assign(this,{onRestore,onStart,onPause,onResume,onExit,onStatus});
    this.pending=new Map();this.seen=new Map();this.revision=0;this.closed=false;
    const q=new URLSearchParams(location.search);
    this.hostOrigin=q.get('hostOrigin');this.launchId=q.get('launchId');
    if(!this.hostOrigin || !this.launchId || new URL(this.hostOrigin).origin!==this.hostOrigin || parent===window) throw new Error('请从开发宿主或平台启动此课件');
    this.initListener=e=>this.acceptInit(e);
    window.addEventListener('message',this.initListener);
    this.helloTimer=setInterval(()=>this.hello(),1000);
    this.hello();
  }
  hello(){parent.postMessage({protocol:'flp.course',type:'course.hello',launchId:this.launchId,supportedProtocolVersions:['0.1']},this.hostOrigin)}
  async acceptInit(e){
    const m=e.data;
    if(this.port || e.origin!==this.hostOrigin || e.source!==parent || !m || m.protocol!=='flp.course' || m.protocolVersion!=='0.1' || m.type!=='host.init' || m.launchId!==this.launchId || e.ports.length!==1) return;
    const p=m.payload;
    if(!p || typeof p.sessionId!=='string' || !Array.isArray(p.capabilities) || !['checkpoint','evidence'].every(v=>p.capabilities.includes(v)))return;
    this.sessionId=p.sessionId;this.port=e.ports[0];clearInterval(this.helloTimer);window.removeEventListener('message',this.initListener);
    this.port.onmessage=e=>this.receive(e.data);this.port.start();
    try{
      const r=p.restore||{revision:0,stateSchemaVersion:'1',state:null,progress:{}};
      if(r.stateSchemaVersion!=='1' || !Number.isInteger(r.revision) || r.revision<0)throw new Error('状态格式或修订号不支持');
      this.revision=r.revision;await this.onRestore(r);
      await this.request('course.ready',{revision:this.revision,stateSchemaVersion:'1',modelIds:[]});
      this.onStatus('已连接，等待开始');
    }catch(e){this.onStatus(e.message)}
  }
  envelope(type,payload,requestId=crypto.randomUUID()){return{protocol:'flp.course',protocolVersion:'0.1',sessionId:this.sessionId,requestId,type,payload}}
  post(m){if(this.closed||!this.port)throw new Error('通道未连接');this.port.postMessage(m)}
  request(type,payload,envelope=null){
    const m=envelope||this.envelope(type,payload);
    return new Promise((resolve,reject)=>{
      let retries=0;
      const timer=setInterval(()=>{
        if(++retries>2){clearInterval(timer);this.pending.delete(m.requestId);reject(new Error('等待确认超时；保存是否提交尚不确定，可重试'));return;}
        this.post(m);
      },3000);
      this.pending.set(m.requestId,{resolve,reject,timer});this.post(m);
    });
  }
  reply(m,ok,data){const result={protocol:'flp.course',protocolVersion:'0.1',sessionId:this.sessionId,replyTo:m.requestId,ok,...(ok?{data}:{error:{code:'RUNTIME_ERROR',message:String(data)}})};this.seen.set(m.requestId,result);this.post(result)}
  async receive(m){
    if(!m||m.protocol!=='flp.course'||m.protocolVersion!=='0.1'||m.sessionId!==this.sessionId)return;
    if(typeof m.replyTo==='string'){
      const job=this.pending.get(m.replyTo);if(!job)return;clearInterval(job.timer);this.pending.delete(m.replyTo);
      if(m.ok===true)job.resolve(m.data);else job.reject(new Error(m.error?.message||m.error?.code||'请求失败'));return;
    }
    if(typeof m.requestId!=='string'||!['host.start','host.pause','host.resume','host.prepareExit'].includes(m.type))return;
    if(this.seen.has(m.requestId)){const result=this.seen.get(m.requestId);if(result)this.post(result);return;}
    this.seen.set(m.requestId,null);
    try{
      if(m.type==='host.start')await this.onStart();
      if(m.type==='host.pause')await this.onPause();
      if(m.type==='host.resume')await this.onResume();
      if(m.type==='host.prepareExit'){
        await this.onExit();
        await this.request('course.exitReady',{exitRequestId:m.requestId,revision:this.revision});
      }
      this.reply(m,true,{revision:this.revision});
    }catch(e){this.reply(m,false,e.message);this.onStatus(e.message)}
  }
  save(snapshot){
    if(this.saving)return this.saving;
    // Retain exact envelope after timeout so retry cannot accidentally duplicate a commit.
    if(!this.unsureSave)this.unsureSave=this.envelope('checkpoint.save',{stateSchemaVersion:'1',baseRevision:this.revision,...structuredClone(snapshot)});
    const captured=this.unsureSave;
    this.saving=this.request('checkpoint.save',null,captured).then(data=>{
      if(!Number.isInteger(data?.revision)||data.revision<0)throw new Error('无效的保存确认');
      this.revision=data.revision;this.unsureSave=null;return{...data,eventIds:captured.payload.events.map(e=>e.eventId)};
    }).finally(()=>{this.saving=null});
    return this.saving;
  }
  close(){this.closed=true;clearInterval(this.helloTimer);window.removeEventListener('message',this.initListener);for(const p of this.pending.values()){clearInterval(p.timer);p.reject(new Error('通道已关闭'))}this.pending.clear();this.port?.close()}
}
