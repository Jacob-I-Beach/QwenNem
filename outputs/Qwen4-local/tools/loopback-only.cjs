// Network policy for the Qwen Code process started by the local launcher.
'use strict';
const net = require('node:net');
const fs = require('node:fs');
const {syncBuiltinESMExports} = require('node:module');
const isLocal = host => ['127.0.0.1', '::1', '[::1]', 'localhost'].includes(String(host).toLowerCase());
// Desktop's bundled daemon also communicates over an ephemeral loopback port.
const allowedPort = port => process.env.QWEN_LOCAL_DESKTOP === '1' || Number(port) === 8097;
function log(kind, target) {
  if (process.env.QWEN_LOCAL_ROUTE_LOG) {
    fs.appendFileSync(process.env.QWEN_LOCAL_ROUTE_LOG, JSON.stringify({time:new Date().toISOString(),kind,target})+'\n');
  }
}
function denied(target) {
  log('blocked', target);
  return new Error(process.env.QWEN_LOCAL_DESKTOP === '1'
    ? 'This local Qwen Code Desktop profile permits Node connections to loopback only'
    : 'Local Qwen Code permits model connections only to the loopback server on port 8097');
}
const connect = net.Socket.prototype.connect;
net.Socket.prototype.connect = function(...args) {
  const value = Array.isArray(args[0]) ? args[0][0] : args[0];
  let host, port;
  if (typeof value === 'object' && value !== null) {
    if (value.path && value.port === undefined) {
      if (!String(value.path).startsWith('\\\\.\\pipe\\')) throw denied('non-local socket path');
      return connect.apply(this,args);
    }
    host = value.host || value.hostname || 'localhost'; port = Number(value.port);
  } else if (typeof value==='number' || /^\d+$/.test(String(value))) {
    port=Number(value);host=typeof args[1]==='string'?args[1]:'localhost';
  } else if (typeof value==='string' && value.startsWith('\\\\.\\pipe\\')) {
    return connect.apply(this,args);
  } else throw denied('unsupported socket destination');
  if (!isLocal(host) || !allowedPort(port)) throw denied(String(host)+':'+port);
  log('local-socket',String(host)+':'+port);
  return connect.apply(this,args);
};
const originalFetch=globalThis.fetch;
if (originalFetch) {
  globalThis.fetch = function(input,init) {
    const url=new URL(typeof input==='string' || input instanceof URL ? input : input.url);
    if (url.protocol!=='http:' || !isLocal(url.hostname) || !allowedPort(url.port)) return Promise.reject(denied(url.origin));
    log('local-http',url.origin+url.pathname);
    return originalFetch.call(globalThis,input,init);
  };
}
syncBuiltinESMExports();
