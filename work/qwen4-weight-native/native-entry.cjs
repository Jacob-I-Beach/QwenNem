// Development runtime entry for the separate study instance of Qwen Code Desktop.
// The official desktop still creates its authenticated daemon and owns the window.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { spawn } = require('node:child_process');
const home = process.env.QWEN_FOURWAY_ROOT;
const entry = process.env.QWEN_FOURWAY_OFFICIAL_ENTRY;
if (!home || !entry || process.env.QWEN_CODE_DESKTOP !== '1' || process.argv[2] !== 'serve') {
  throw new Error('Expected the dedicated native desktop study launch');
}
const stdout = fs.openSync(path.join(home,'lab','controller.out.log'),'a');
const stderr = fs.openSync(path.join(home,'lab','controller.err.log'),'a');
const client = spawn(process.env.QWEN_FOURWAY_PYTHON, ['-u',path.join(home,'controller.py')], {
  cwd:home, env:{...process.env, QWEN_FOURWAY_DAEMON_PID:String(process.pid)},
  windowsHide:true, stdio:['ignore',stdout,stderr]
});
client.unref();
fs.closeSync(stdout); fs.closeSync(stderr);
process.argv[1]=entry;
import(pathToFileURL(entry).href).catch(error=>{console.error(error.message);process.exitCode=1;});
