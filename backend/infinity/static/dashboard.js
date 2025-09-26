
async function api(path, method='GET', body=null){
  const opts = {method, headers:{'Content-Type':'application/json'}};
  if(body) opts.body = JSON.stringify(body);
  const r = await fetch(path, opts);
  return await r.json();
}

async function refreshSources(){
  const data = await api('/api/auto/sources');
  document.getElementById('sources').textContent = JSON.stringify(data, null, 2);
}

async function refreshLogs(){
  const r = await fetch('/api/auto/logs');
  document.getElementById('logs').textContent = await r.text();
}

async function refreshScheduler(){
  const r = await api('/api/auto/enable','POST',{});
  document.getElementById('scheduler-status').textContent = r.enabled ? 'Scheduler running ✅' : 'Scheduler disabled (enable in .env)';
}

document.getElementById('add').onclick = async () => {
  const kind = document.getElementById('kind').value;
  const value = document.getElementById('value').value;
  const res = await api('/api/auto/add','POST',{kind,value});
  await refreshSources();
};

document.getElementById('refresh').onclick = refreshSources;
document.getElementById('run').onclick = async () => {
  const res = await api('/api/auto/run','POST',{});
  document.getElementById('run-result').textContent = JSON.stringify(res, null, 2);
  await refreshLogs();
};
document.getElementById('enable-btn').onclick = refreshScheduler;

refreshScheduler();
refreshSources();
refreshLogs();
