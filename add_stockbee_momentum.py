#!/usr/bin/env python3
"""Add Stockbee Momentum to NEL workspace.html; rerunnable and reversible."""
from pathlib import Path
import sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('workspace.html')
if not p.exists(): raise SystemExit(f'Not found: {p}; run from the NEL repository root')
s=p.read_text(encoding='utf-8')
if 'stockbee-momentum-extension-v1' in s: raise SystemExit('Already installed; no changes made')
if '</body>' not in s.lower(): raise SystemExit('Expected </body> in workspace.html')
insert=r'''<!-- stockbee-momentum-extension-v1 -->
<style id="stockbee-momentum-style">
#sbm-panel{margin:20px 0;padding:22px;background:var(--surface,#121e2b);color:var(--text,#e9f0f6);border:1px solid var(--border,#344354);border-radius:14px;font:inherit}
#sbm-panel .sbm-top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
#sbm-panel h2{margin:0;font-size:23px}#sbm-panel .sbm-muted{opacity:.72;font-size:12px}
#sbm-panel .sbm-controls{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
#sbm-panel input,#sbm-panel select,#sbm-panel button{padding:9px 12px;border-radius:8px;background:#18283a;color:#e9f0f6;border:1px solid #425468;font:inherit}
#sbm-panel input{flex:1;min-width:150px}#sbm-panel button{cursor:pointer}
#sbm-panel .sbm-scroll{overflow:auto}#sbm-panel table{width:100%;border-collapse:collapse;min-width:600px}
#sbm-panel th,#sbm-panel td{text-align:left;padding:10px 12px;border-bottom:1px solid #344354;white-space:nowrap}
#sbm-panel th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;opacity:.8;cursor:pointer}
#sbm-panel .sbm-status{font-size:12px;opacity:.85;margin:12px 0}#sbm-panel a{color:#83c3ff}
#sbm-panel .sbm-chip{border-radius:12px;padding:3px 9px;border:1px solid #425468;font-size:11px}
</style>
<script id="stockbee-momentum-script">
(()=>{'use strict';
const ID='1xjbe9SF0HsxwY_Uy3NC2tT92BqK0nhArUaYU16Q0p9M',GID='1499398020';
const sheet='https://docs.google.com/spreadsheets/d/'+ID+'/edit?gid='+GID+'#gid='+GID;
const csv='https://docs.google.com/spreadsheets/d/'+ID+'/export?format=csv&gid='+GID;
let records=[],headers=[],sortColumn='',sortAscending=true;
function parseCSV(text){let rows=[],row=[],cell='',q=false;for(let i=0;i<text.length;i++){const c=text[i];if(c==='"'){if(q&&text[i+1]==='"'){cell+='"';i++}else q=!q}else if(c===','&&!q){row.push(cell);cell=''}else if((c==='\n'||c==='\r')&&!q){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell);cell='';if(row.some(x=>x.trim()))rows.push(row);row=[]}else cell+=c}row.push(cell);if(row.some(x=>x.trim()))rows.push(row);return rows}
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function numeric(v){const n=Number(String(v??'').replace(/[$,%\s]/g,''));return Number.isFinite(n)&&String(v).trim()!==''?n:null}
function panel(){let el=document.getElementById('sbm-panel');if(el)return el;el=document.createElement('section');el.id='sbm-panel';el.innerHTML=`<div class="sbm-top"><div><div class="sbm-muted">SCREENER / TREND AND STRUCTURE</div><h2>Stockbee Momentum <span class="sbm-chip">Google Sheets</span></h2><div class="sbm-muted">Live source rows, not a recalculated proprietary momentum score</div></div><div><button id="sbm-refresh" type="button">Refresh data</button> <a href="${sheet}" target="_blank" rel="noopener noreferrer">Source sheet ↗</a></div></div><div class="sbm-controls"><input id="sbm-search" type="search" placeholder="Search any column" aria-label="Search Stockbee Momentum"><select id="sbm-column" aria-label="Filter column"><option value="">All columns</option></select><button id="sbm-download" type="button">Export visible CSV</button></div><div class="sbm-status" id="sbm-status" aria-live="polite">Data not loaded yet</div><div class="sbm-scroll"><table><thead id="sbm-head"></thead><tbody id="sbm-body"></tbody></table></div>`;
const anchor=[...document.querySelectorAll('h1,h2,h3,h4,button,a,span,div')].find(n=>n.children.length===0&&/trend\s*(and|&)\s*structure/i.test(n.textContent||''));
const container=document.querySelector('#screener')||document.querySelector('[id*="screener"]')||document.querySelector('main')||document.body;
if(anchor&&anchor.closest('section')&&anchor.closest('section')!==container){anchor.closest('section').appendChild(el)}else container.appendChild(el);
el.querySelector('#sbm-refresh').addEventListener('click',load);
el.querySelector('#sbm-search').addEventListener('input',render);
el.querySelector('#sbm-column').addEventListener('change',render);
el.querySelector('#sbm-download').addEventListener('click',()=>{const q=el.querySelector('#sbm-search').value.toLowerCase(),column=el.querySelector('#sbm-column').value;const visible=filtered(q,column);const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';const text=[headers,...visible].map(r=>r.map(quote).join(',')).join('\r\n');const url=URL.createObjectURL(new Blob([text],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='stockbee_momentum.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
return el}
function filtered(q,column){let idx=headers.indexOf(column);let result=records.filter(r=>(idx<0?r:r.slice(idx,idx+1)).some(v=>String(v??'').toLowerCase().includes(q)));if(sortColumn){let col=headers.indexOf(sortColumn);result.sort((a,b)=>{let x=a[col],y=b[col],nx=numeric(x),ny=numeric(y);let c=nx!==null&&ny!==null?nx-ny:String(x??'').localeCompare(String(y??''),undefined,{numeric:true});return sortAscending?c:-c})}return result}
function render(){const el=panel(),q=el.querySelector('#sbm-search').value.toLowerCase(),column=el.querySelector('#sbm-column').value;const visible=filtered(q,column);el.querySelector('#sbm-head').innerHTML='<tr>'+headers.map(h=>'<th scope="col" data-key="'+esc(h)+'">'+esc(h)+(sortColumn===h?(sortAscending?' ▲':' ▼'):'')+'</th>').join('')+'</tr>';el.querySelectorAll('th').forEach(th=>th.addEventListener('click',()=>{let k=th.dataset.key;sortAscending=sortColumn===k?!sortAscending:true;sortColumn=k;render()}));el.querySelector('#sbm-body').innerHTML=visible.slice(0,2000).map(r=>'<tr>'+headers.map((_,i)=>'<td>'+esc(r[i])+'</td>').join('')+'</tr>').join('')||'<tr><td>No matching records</td></tr>';el.querySelector('#sbm-status').textContent=`${visible.length.toLocaleString()} matching rows${visible.length>2000?' · showing first 2,000':''} · Source: Stockbee Google Sheet · Last fetched: ${new Date().toLocaleString()}`}
async function load(){const el=panel();el.querySelector('#sbm-status').textContent='Loading source sheet…';try{const response=await fetch(csv,{cache:'no-store'});if(!response.ok)throw Error('HTTP '+response.status);const text=await response.text();if(/^\s*<!doctype|^\s*<html/i.test(text))throw Error('Google returned HTML, not a CSV');const rows=parseCSV(text);if(rows.length<2)throw Error('No tabular rows');headers=rows[0].map((h,i)=>h.trim()||'Column '+(i+1));records=rows.slice(1);const select=el.querySelector('#sbm-column');select.innerHTML='<option value="">All columns</option>'+headers.map(h=>'<option value="'+esc(h)+'">'+esc(h)+'</option>').join('');render()}catch(e){el.querySelector('#sbm-status').innerHTML='Could not load Google Sheet directly ('+esc(e.message)+'). The sheet may require publication or a same-origin server-side CSV proxy. <a href="'+sheet+'" target="_blank" rel="noopener noreferrer">Open source</a>. No data has been fabricated.'}}
function init(){panel();load();const observer=new MutationObserver(()=>{if(!document.getElementById('sbm-panel'))panel()});observer.observe(document.body,{childList:true,subtree:false})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
'''
pos=s.lower().rfind('</body>')
p.write_text(s[:pos]+insert+'\n'+s[pos:],encoding='utf-8')
print(f'Patched {p}. Commit workspace.html; workspace_data.py copies it into index.html during refresh.')
