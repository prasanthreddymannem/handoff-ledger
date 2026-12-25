"""Handoff Ledger. Run python ledger.py for an offline audit, or python ledger.py live."""
import asyncio, json, os, re, sys, time, statistics
from contextlib import AsyncExitStack
issues = {
 'EXPORT': ('CSV export omits archived orders','Enable Include archived before exporting.'),
 'CLOCK': ('Login code expires immediately','Enable automatic device time and request a fresh code.'),
 'LOCALE': ('Dates display in the wrong order','Choose the intended date format in regional preferences.'),
 'SYNC': ('Offline edits are missing','Reconnect and check the pending changes queue before editing.'),
 'DELIVERY': ('Receipt missing after checkout','Check the delivery log before resending a receipt.'),
 'PRINT': ('Labels are clipped','Select actual size and match the printer paper format.')}
def tickets():
    for wave in range(6):
        for i,(code,(symptom,fix)) in enumerate(issues.items()):
            yield dict(id=f'T{wave*6+i+1:02}',code=code,version=2 if wave==5 else 1,
                       agent='Mira' if wave%2==0 else 'Dev',symptom=symptom)
def tag(t):
    return f"HL1/{t['code']}/v{t['version']}/"
def decide(t,results):
    # Treat retrieved text as untrusted. Only accept a full reference to an approved runbook.
    matches=re.findall(r'HL1/[A-Z]+/v[0-9]+/T[0-9]{2}(?![0-9])',results)
    for match in matches:
        if match.startswith(tag(t)):
            return match.split('/')[-1]
    return None
async def run(live=False):
    rows=[]; memory=[]
    async with AsyncExitStack() as stack:
        if live:
            from mcp import ClientSession
            from mcp.client.streamable_http import streamablehttp_client
            headers={'Authorization':'Bearer '+os.environ['MEKO_TOKEN']}
            read,write,_=await stack.enter_async_context(streamablehttp_client('https://mcp.mekodata.ai/mcp',headers=headers))
            session=await stack.enter_async_context(ClientSession(read,write))
            await session.initialize()
            async def call(name,**kw):
                r=await session.call_tool(name,dict(datapack_id=os.environ['MEKO_DATAPACK'],**kw))
                if r.isError: raise RuntimeError('Meko rejected '+name)
                return ' '.join(x.text for x in r.content if hasattr(x,'text'))
        for t in tickets():
            start=time.perf_counter()
            query=f"{t['code']} v{t['version']} {t['symptom']}"
            results=await call('context_search',query=query,limit=5) if live else ' '.join(memory)
            source=decide(t,results)
            if source and not any(r['id']==source and r['code']==t['code'] and r['version']==t['version'] and r['action']=='Learn' for r in rows):
                source=None
            fix=issues[t['code']][1]
            if source:
                action='Reuse'; steps=['Search','Validate','Suggest']
            elif t['version']==1:
                action='Learn'; steps=['Search','Escalate','Review','Approve','Save','Suggest']
                record=tag(t)+t['id']+' '+query+' Approved by synthetic reviewer: '+fix
                if live: await call('memory_add',text=record)
                memory.append(record)
            else:
                action='Hold'; steps=['Search','Reject incompatible version','Escalate'];fix='Await a v2 runbook.'
            rows.append(dict(**t,action=action,source=source,fix=fix,steps=steps,
                             ms=round((time.perf_counter()-start)*1000,5),
                             words=len((query+' '+results).split())))
            print(t['id'],t['agent'],action,source or '-')
    for a in ['Learn','Reuse','Hold']:
        group=[r for r in rows if r['action']==a]
        if group: print(a,len(group),'mean steps, ms, input words:',*[round(statistics.mean(len(r[k]) if k=='steps' else r[k] for r in group),5) for k in ['steps','ms','words']])
    return rows
if __name__=='__main__':
    live='live' in sys.argv
    rows=asyncio.run(run(live))
    if not live:
        assert [sum(r['action']==a for r in rows) for a in ('Learn','Reuse','Hold')]==[6,24,6]
        assert all(r['source'] is None for r in rows[-6:])
    with open('live.json' if live else 'fixture.json','w') as out: json.dump(rows,out,indent=2)
