from reportlab.pdfgen.canvas import Canvas
import json,textwrap,sys
rows=json.load(open('fixture.json'))
c=Canvas('demo.pdf',pagesize=(960,540))
for i in [0,6,30]:
 r=rows[i]
 def label(x,y,s,n=20,color='#16443F',font='Helvetica'):
  c.setFillColor(color); c.setFont(font,n);c.drawString(x,y,s)
 c.setFillColor('#F4F2E9');c.rect(0,0,960,540,fill=1,stroke=0)
 label(55,478,'HANDOFF LEDGER     /     OFFLINE REPLAY                                      SYNTHETIC TICKETS',16,'#166B60','Courier-Bold')
 label(55,398,['A new issue arrives','Another agent gets the same issue','A new release changes the decision'][[0,6,30].index(i)],44,'#153D3D','Times-Bold')
 label(55,338,f"{r['id']}     /     {r['agent']}     /     {r['code']}     /     v{r['version']}",18)
 label(55,290,r['symptom'],26)
 c.setFillColor('#15443F');c.roundRect(55,150,850,105,12,fill=1,stroke=0)
 label(80,214,r['action'].upper()+'    '+('From '+r['source'] if r['source'] else ''),18,'#9FEBC9','Helvetica-Bold')
 label(80,178,r['fix'],21,'#FFFFFF')
 label(55,105,'  >  '.join(r['steps']),17)
 label(55,45,{0:'A simulated reviewer approves the fix for version 1.',6:'The issue and release match the approved record from Mira.',30:'Version 1 evidence cannot authorize a version 2 fix.'}[i],18)
 c.showPage()
c.save()
html="""<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Handoff Ledger</title>
<style>body{max-width:850px;margin:6% auto;background:#f4f2e9;color:#15443f;font:19px/1.5 system-ui;padding:18px}h1{font:48px Georgia}article{background:#15443f;color:white;border-radius:16px;padding:25px;margin:24px 0}strong{color:#9febc9}input{width:100%;accent-color:#15443f}button{padding:12px;margin:4px;background:white;color:#15443f;border:1px solid;border-radius:9px;cursor:pointer}small{font:16px monospace}</style>
<small>HANDOFF LEDGER / OFFLINE REPLAY</small><h1>When should a fix travel?</h1>
<button onclick="show(0)">First report</button><button onclick="show(6)">Different agent</button><button onclick="show(30)">Version change</button>
<article id="card"></article><input type=range id="slider" min=0 max=35 aria-label="Inspect ticket" oninput="show(+this.value)">
<p>36 synthetic tickets · 6 simulated approvals · 24 reuses · 6 escalations</p>
<script>const rows=ROWS;
function show(i){const r=rows[i];document.getElementById('slider').value=i;
document.getElementById('card').innerHTML='<small>'+r.id+' / '+r.agent+' / '+r.code+' v'+r.version+'</small><h2>'+r.symptom+'</h2><strong>'+r.action+(r.source?' via '+r.source:'')+'</strong><p>'+r.fix+'</p><small>'+r.steps.join(' → ')+'</small>'}show(0)</script>"""
open('index.html','w').write(html.replace('ROWS',json.dumps(rows)))
