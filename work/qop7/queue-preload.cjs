/* In-memory instrumentation for a pinned, opt-in Qwen Code Desktop agent.
   No conversation content is persisted. It never modifies an installed bundle. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const {registerHooks}=require('node:module');
const {pathToFileURL}=require('node:url');
const expected='7c442a62a9e5c6919ec457ad99d64fc6576d03fad655c342d4bc66b354e186c8';
const key='localQwenPendingMessageObserver7';
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');
function makeQueue(session,dir) {
  const file=path.join(dir,hash(session)+'.json');
  let last,version=0;
  function change(arr) {
    const pending=arr.some(item=>item && !item.queueOnly);
    if (last===pending) return;
    const next=file+'.'+process.pid+'.'+crypto.randomUUID()+'.tmp';
    fs.writeFileSync(next,JSON.stringify({sessionHash:hash(session),pending,version:++version}),{flag:'wx',mode:0o600});
    fs.renameSync(next,file);
    last=pending;
  }
  const items=[];
  change(items);
  return new Proxy(items,{
    set(t,n,v){const ok=Reflect.set(t,n,v);change(t);return ok},
    deleteProperty(t,n){const ok=Reflect.deleteProperty(t,n);change(t);return ok}
  });
}
function attach(home,runtime){
  const dir=path.join(home,'turn-observer');
  fs.mkdirSync(dir,{recursive:true,mode:0o700});
  const file=path.join(runtime,'lib','chunks','chunk-5X4BU2Y2.js');
  const target=pathToFileURL(file).href;
  if(typeof registerHooks!=='function')throw Error('This trial requires the tested Node runtime');
  if(globalThis[key])return;
  Object.defineProperty(globalThis,key,{value:session=>makeQueue(session,dir)});
  registerHooks({
    load(url,context,next){
      const result=next(url,context);
      if(url!==target)return result;
      const data=Buffer.from(result.source);
      const before='midTurnMessageQueue:[]';
      const s=data.toString('utf8');
      if(hash(data)!==expected || s.split(before).length!==2)throw Error('Unsupported Qwen queue module. Use the standard profile.');
      return {...result,source:s.replace(before,'midTurnMessageQueue:globalThis.'+key+'(sessionId)')};
    }
  });
}
if(process.env.QWEN_TURN_TRIAL==='1' && process.env.QWEN_HOME && process.env.QWEN_DESKTOP_RUNTIME_DIR) {
  attach(process.env.QWEN_HOME,process.env.QWEN_DESKTOP_RUNTIME_DIR);
}
module.exports={makeQueue,expected};
