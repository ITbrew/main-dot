// Explicit, on-demand owner messages to the Garden application orchestrator.
// No server startup, session impersonation, background polling, or automatic sends.
import { readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
const home = process.env.MAIN_DOT_HOME || join(process.env.LOCALAPPDATA || join(homedir(),'AppData','Local'),'MainDot');
const config = JSON.parse(readFileSync(join(home,'garden.json'),'utf8'));
if (!config.session_id || !config.cwd || !config.owner_key_file) throw new Error('Configure session_id, cwd and owner_key_file in local garden.json.');
const endpoint = new URL(config.endpoint || 'ws://127.0.0.1:5178/ws');
if (endpoint.protocol !== 'ws:' || !['127.0.0.1','localhost','[::1]'].includes(endpoint.hostname)) throw new Error('Only a local Garden endpoint is allowed.');
const target = config.session_id;
const args = process.argv.slice(2);
const check = args.length === 1 && args[0] === '--check';
const reading = args.length === 1 && args[0] === '--read';
const sending = args.length === 2 && args[0] === '--file';
if (!check && !sending && !reading) throw new Error('Use --check, --read, or --file <explicitly requested message file>.');
const text = sending ? readFileSync(args[1], 'utf8').trim() : null;
if (sending && !text) throw new Error('Message is empty. Nothing sent.');
// Use Garden's documented local owner authentication without printing/copying the key.
const key = readFileSync(config.owner_key_file, 'utf8').trim();
const ws = new WebSocket(endpoint);
let owner = false;
let handled = false;
const timeout = setTimeout(() => finish({ok:false,error:'Garden did not respond. Nothing confirmed.'},1),10000);
function finish(result,code=0) {
  clearTimeout(timeout);
  console.log(JSON.stringify(result));
  ws.close();
  process.exitCode=code;
}
ws.addEventListener('open',()=>ws.send(JSON.stringify({t:'hello',key})));
ws.addEventListener('error',()=>finish({ok:false,error:'Cannot connect to Garden. Start it manually if needed.'},1));
ws.addEventListener('message',event=>{
  const msg=JSON.parse(event.data);
  if(msg.t==='hello.ok') {
    owner=msg.identity==='owner';
    if(!owner) finish({ok:false,error:'Garden did not authenticate the owner connection. Nothing sent.'},1);
  }
  if(msg.t==='agent.chat' && owner && reading && msg.sessionId===target) {
    return finish({ok:true,id:target,turns:msg.turns.slice(-4),cursor:msg.cursor});
  }
  if(msg.t!=='state'||!owner||handled) return;
  handled=true;
  const card=msg.sessions?.find(s=>s.id===target);
  if(!card||card.closedAt||card.adapterId!=='claude'||card.cwd.replaceAll('\\','/').toLowerCase()!==config.cwd.replaceAll('\\','/').toLowerCase()) {
    return finish({ok:false,error:'The configured Claude Garden orchestrator no longer matches. Nothing sent.'},1);
  }
  if(reading) {
    ws.send(JSON.stringify({t:'agent.chat',sessionId:target}));
    return;
  }
  if(check) return finish({ok:true,id:target,title:card.title,cwd:card.cwd,status:card.status,authenticated:true,sent:false});
  if(['stopped','exited','starting'].includes(card.status)) {
    return finish({ok:false,error:'Orchestrator is not ready. No automatic start and nothing sent.'},1);
  }
  ws.send(JSON.stringify({t:'session.line',sessionId:target,text}));
  // This route queues a line but has no delivery acknowledgement. Never call it delivered.
  setTimeout(()=>finish({ok:true,id:target,status:'submitted',deliveryConfirmed:false}),300);
});
