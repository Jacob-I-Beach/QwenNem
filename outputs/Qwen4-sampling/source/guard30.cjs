// Validate parameter insertion using declarative fake packets only. Does not open a model or a port.
const assert=require("node:assert/strict"),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const f=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'preset30.js'),'utf8')+'\nsampleForeground30',{},{timeout:2000});
const req={model:'qwen4-local',reasoning_effort:'xhigh',tools:[{function:{name:'mcp__local_workbench__read_source'}}],stream:true,messages:[{role:'user',content:'Synthetic demo only'}],max_tokens:32768};
const local={baseUrl:'http://127.0.0.1:8097/v1'};
for(const field of ['temperature','top_k','top_p','min_p','presence_penalty','frequency_penalty','repeat_penalty','repetition_penalty']){
 const q={...req,[field]:0.4};assert.equal(f(q,local,true),q)
}
for(const extra of [{model:'other'},{tools:[]},{stream:false},{response_format:{type:'json_object'}},{grammar:'specified'},{tool_choice:'required'},{reasoning_effort:undefined},{messages:[{role:'user',content:[{text:'[SUGGESTION MODE: foo]'}]}]}]){
 const v={...req,...extra};assert.equal(f(v,local,true),v)
}
assert.equal(f(req,local,false),req);assert.equal(f(req,{baseUrl:'https://example.test/v1'},true),req);
for (const label of ['off','none','xhigh','high','low']) {
 const b=f({...req,reasoning_effort:label},local,true);const active=label!=='off'&&label!=='none';
 assert.equal(b.temperature,active?1:0.7);assert.equal(b.top_p,active ? .95 : .80);assert.equal(b.top_k,20);
 assert.equal(b.presence_penalty,active?0:1.5);assert.equal(b.max_tokens,32768);
 assert.equal(b.messages,req.messages);assert.equal(b.tools,req.tools);assert.equal(b.reasoning_effort,label);
}
assert.equal(f({...req,chat_template_kwargs:{enable_thinking:false}},local,true).temperature,.7);
assert.equal(req.temperature,undefined);
console.log("Preview sampler and opt-outs checked.");
