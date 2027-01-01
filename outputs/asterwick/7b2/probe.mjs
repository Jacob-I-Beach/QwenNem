/** Recompute every intervention without a model. Run on Node 20+ locally. */
import {studioObservation} from './observation.mjs'
import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const read=file=>JSON.parse(readFileSync(new URL(file,import.meta.url),'utf8'))
const states=read('states.json'), cases=read('panel.json')
for(const {id,tool,result,args} of cases) {
 const raw=JSON.stringify(result)
 const note=studioObservation(tool,raw,args,false,'qwen4-local')
 assert(note&&note.length<180)
 assert.equal('\n[Asterwick observation] '+note,states.find(v=>v.id===id).note)
}
const search='mcp__local_workbench__search_sources'
const unavailable=JSON.stringify({status:'providers_unavailable',providers:[['Example','unavailable']],evidence:false,results:[]})
const empty=JSON.stringify({status:'no_results',providers:[['Example',0]],evidence:false,results:[]})
assert.notEqual(studioObservation(search,empty,{},false),studioObservation(search,unavailable,{},false))
assert.notEqual(studioObservation(search,empty,{},true),studioObservation(search,empty,{},false))
assert.equal(studioObservation(search,'Tool execution cancelled.',{},true),'')
assert.equal(studioObservation('unrecognized',empty,{},false),'')
assert.equal(studioObservation('write_file','Successfully overwrote file: item.txt.',{file_path:'other.txt'},false),'')
assert.match(studioObservation('edit','Tool call cancelled by user.',{},true),/unconfirmed/)
console.log('Regenerated 24 scope notes and checked error and action controls.')
