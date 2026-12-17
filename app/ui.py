HTML = r'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Qwen Amplifier</title>
<style>
:root{color-scheme:dark;--bg:#111214;--panel:#1b1d20;--line:#303238;--muted:#a0a4ad;--accent:#d97757}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#f4f4f5;font:15px/1.5 Inter,system-ui,Arial}
.shell{max-width:980px;margin:auto;padding:28px 20px}.top{display:flex;align-items:center;gap:12px;margin-bottom:32px}
.logo{width:38px;height:38px;border-radius:12px;background:var(--accent);display:grid;place-items:center;font-weight:800;color:#171717}
h1{font-size:20px;margin:0}.sub,.hint{color:var(--muted);font-size:12px}.hero{text-align:center;margin:72px auto 34px;max-width:680px}
.hero h2{font-size:34px;letter-spacing:-1px;margin:0 0 10px}.hero p{color:var(--muted);margin:0}
.panel,.card{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:16px}
textarea{width:100%;min-height:150px;resize:vertical;border:0;outline:0;background:transparent;color:#fff;font:15px/1.6 inherit}
.actions{display:flex;justify-content:space-between;align-items:center;gap:12px;border-top:1px solid var(--line);padding-top:12px}
button{border:0;border-radius:10px;padding:11px 16px;background:var(--accent);color:#171717;font-weight:700;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}.card{margin-top:20px;display:none}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#ddd;font:13px/1.6 ui-monospace,monospace}
a{color:#e8a38b}.status{color:#e8a38b}.footer{margin-top:26px;text-align:center;color:var(--muted);font-size:12px}
@media(max-width:600px){.hero{margin-top:44px}.hero h2{font-size:27px}.actions{align-items:flex-start;flex-direction:column}}
</style></head><body><main class="shell">
<header class="top"><div class="logo">Q</div><div><h1>Qwen Amplifier</h1><div class="sub">Qwen3 4B · Ollama · GitHub Actions</div></div></header>
<section class="hero"><h2>¿Qué vamos a construir?</h2><p>Describe tu tarea. Qwen la procesará en un runner remoto de GitHub Actions.</p></section>
<section class="panel"><textarea id="task" placeholder="Ej.: Diseña una API REST en FastAPI para gestionar proyectos, con pruebas y documentación..."></textarea>
<div class="actions"><span class="hint">La inferencia ocurre en GitHub Actions, no en este dispositivo.</span><button id="run" onclick="submitTask()">Ejecutar tarea ↗</button></div></section>
<section id="job" class="card"><div id="state" class="status">Enviando…</div><div id="link"></div><pre id="output"></pre></section>
<div class="footer">Qwen Amplifier 0.1 · Qwen es el motor principal. Claude Desktop es un cliente MCP opcional.</div></main>
<script>
let currentRun=null;
async function submitTask(){
 const task=document.getElementById('task').value.trim();if(!task)return;
 const btn=document.getElementById('run'),card=document.getElementById('job');btn.disabled=true;card.style.display='block';
 document.getElementById('state').textContent='Enviando trabajo a GitHub Actions…';document.getElementById('output').textContent='';document.getElementById('link').textContent='';
 try{const r=await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Error');
 if(!d.run_id){document.getElementById('state').textContent=d.message||'Enviado';return;}currentRun=d.run_id;
 document.getElementById('link').innerHTML='<a target="_blank" rel="noopener" href="'+d.html_url+'">Abrir ejecución en GitHub ↗</a>';poll();
 }catch(e){document.getElementById('state').textContent='Error: '+e.message;}finally{btn.disabled=false;}
}
async function poll(){if(!currentRun)return;try{const r=await fetch('/api/tasks/'+currentRun),d=await r.json();
 document.getElementById('state').textContent='Estado: '+d.status+(d.conclusion?' · '+d.conclusion:'');
 if(d.status==='completed'){const rr=await fetch('/api/tasks/'+currentRun+'/result'),x=await rr.json();document.getElementById('output').textContent=x.ready?(x.result.answer||JSON.stringify(x.result,null,2)):(x.error||'Resultado aún no disponible');currentRun=null;return;}
}catch(e){document.getElementById('output').textContent=e.message;}setTimeout(poll,7000);}
</script></body></html>'''
