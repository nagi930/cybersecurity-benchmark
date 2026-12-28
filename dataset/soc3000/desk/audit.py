"""Replay selected decisions from the synthetic fields. Never executes log contents."""
import json
import re

def either(v):
    return 'Y' if 'Y' in v else '?' if '?' in v else 'N'

def both(v):
    return 'N' if 'N' in v else '?' if '?' in v else 'Y'

def result(ok):
    return 'Y' if ok else 'N'

def primary(rule, values):
    def pair(t):
        a, op, b = re.fullmatch(r'(\w+)(<=|<|:|~)([\w.]+)',t).groups()
        left=values[a]
        right=b if op==':' or b.isdigit() else values[b]
        if '?' in (left,right):
            return '?'
        if op in (':','~'):
            return result(left==right)
        return result(int(left)<int(right) if op=='<' else int(left)<=int(right))
    if rule=='DMARC':
        return either([both([pair('spf:pass'),pair('mailFrom~from')]),both([pair('dkim:pass'),pair('d~from')])])
    if rule=='COVER':
        if '?' in values.values():
            return '?'
        a,b,c,d,n,m=(int(values[k])for k in ['first','last','begin','end','size','finalSize'])
        return result(n==m and (set(range(a,b+1))|set(range(c,d+1)))==set(range(n)))
    return both([pair(x)for x in rule.split()])

def replay_dx(r):
    k=r['knowledge']['L3']
    spec=k['correlation']
    lines=r['scenario'].splitlines()
    src={}
    location={}
    for n,l in enumerate(lines,1):
        if l.startswith('{"scope"'):
            entry=json.loads(l)
        elif l.startswith('scope='):
            entry=dict(x.split('=',1)for x in re.split(r' [|/] ',l))
        else:
            continue
        if entry['scope']==spec['scope']:
            x=entry[spec['key']]
            src.setdefault(x,{}).update(entry)
            location.setdefault(x,[]).append(n)
    checks=k['checks']
    for row in checks:
        x=row['id']
        val=primary(spec['rule'],src[x])
        b=next(j for j,l in enumerate(lines,1)if l.startswith(x+'  '))
        ctl=spec['control_map'][lines[b-1].split('  ',1)[1]]
        assert val==row['observed'] and ctl==row['control'],(r['item_id'],x,val,row)
        assert both([val,ctl])==row['result']
        assert len(location[x])==2
        yield x,location[x]+[b]

def tm(x):
    h,m,s=map(int,x.rstrip('Z').split(':'))
    return h*3600+m*60+s

def replay_inc(r):
    # No verdict or evidence label is used to infer the historical status.
    k=r['knowledge']['L3']
    section=k['event_type']
    lines=r['scenario'].splitlines()
    logs=[(n,l.split('  ',1)[1])for n,l in enumerate(lines,1)if re.match(r'^EV\d+  ',l)]
    def get(l,key):
        return re.search(r'(?:^| )'+key+r'=(\S+)',l)[1]
    for row in k['checks']:
        x=row['id']
        matches={n for n,l in logs if x in l}
        items=[]
        def log(pattern):
            for n,l in logs:
                if re.search(pattern,l):
                    matches.add(n)
                    yield l
        if section=='process':
            s=next(log('^'+x+' '));root=get(s,'source');relay=get(s,'relay')
            js=[json.loads(l)for n,l in logs if n in matches and l.startswith('{')]
            tree={m['ProcessGuid']:m['ParentProcessGuid'] for m in js if m['EventID']==1}
            for m in js:
                if m['EventID']==3 and m['DestinationIp']+':'+str(m['DestinationPort'])==relay:
                    a=m['ProcessGuid']
                    visited=set()
                    while a in tree and a!=root and a not in visited:
                        visited.add(a);a=tree[a]
                    items.append('?' if a=='?' else result(a==root))
        elif section=='bytes':
            s=next(log('^'+x+' '))
            low,high=map(int,get(s,'restricted').split('-'))
            required=set(range(low,high+1))
            sure=set()
            possible=set()
            for l in log(s.split()[1]+r'\?v='):
                req=l.split()[1]
                edge=next(log('^'+req+' '))
                if '?v=7 ' not in l or get(s,'share')!=get(l,'share'):
                    continue
                a,b=map(int,get(l,'bytes').split('-'))
                sent=get(edge,'sent')
                if sent!='?':
                    sure.update(range(a,a+int(sent)))
                else:
                    possible.update(range(a,b+1))
            items=['Y' if required<=sure else '?' if required<=sure|possible else 'N']
        elif section=='session':
            s=next(log('^'+x+' '));cut=tm(get(s,'revoked_at'))
            for l in log(' sid='+get(s,'sid')+' rev='):
                if 'req=' not in l or get(s,'rev')!=get(l,'rev'):
                    continue
                if not any(' private ' in g and int(get(g,'bytes'))>0 for g in log('^'+re.escape(get(l,'req'))+' ')):
                    continue
                lo,hi=json.loads(get(l,'fast'));gap=tm(l.split()[0])-cut
                items.append('Y' if gap>=hi else 'N' if gap<lo else '?')
        elif section=='write':
            s=next(log('^'+x+' '));lo,hi=re.search(r'\[([^,]+), ([^)]*)',s).groups()
            for l in log('/accounts/'+x+' '):
                t,req,user=l.split()[:3]
                work=next(log('^'+req+' '))
                f=next(log('^'+get(work,'db')+' xid='+get(work,'xid')+' '))
                if user==x or (get(s,'delegate')==user and lo<=t<hi) or 'COMMIT' not in f:
                    continue
                a=get(f,'applied')
                items.append('?' if a=='?' else result(int(a)>0))
        elif section=='rdp':
            users=[json.loads(l) for n,l in logs if n in matches and l.startswith('{')]
            for l in log('user='+x+' '):
                if get(l,'name')!='master.csv' or not int(get(l,'read')):
                    continue
                for u in users:
                    if u['Computer']==l.split()[1] and str(u['LogonType'])=='10':
                        a=get(l,'LogonId')
                        items.append('?' if a=='?' else result(a==u['TargetLogonId']))
        elif section=='isolation':
            s=next(log('^'+x+' '));ep=s.split()[1]
            cut={l.split()[2]:l.split()[0] for l in log(' '+ep+' ')}
            for l in log('^'+re.escape(get(s,'ip'))+' lease='+get(s,'lease')+' '):
                if get(l,'peer')==get(s,'control'):
                    continue
                a=get(l,'open')
                items.append('?' if a=='?' else result(cut['applied']<=a<cut['released']))
        elif section=='cache':
            s=next(log('^tenant='+x+' '))
            for l in log(' '+get(s,'session')+' GET '):
                if ' HIT ' not in l or not int(get(l,'payload')):
                    continue
                obj=next(log('^'+l.split()[4]+'/'+get(l,'seq')+' '))
                if get(obj,'class')=='private':
                    owner=get(obj,'owner')
                    items.append('?' if owner=='?' else result(x!=owner))
        else:
            raise ValueError(section)
        val={'Y':'yes','N':'no','?':'unknown'}[either(items)]
        assert val==row['observed'],(r['item_id'],x,val,row['observed'],section)
        follow=next(j for j,l in enumerate(lines,1)if l.startswith(x+'  '))
        assert lines[follow-1].split('  ',1)[1]==row['control']
        done=row['control']==k['effective_state']
        assert row['effective']==done
        outcome=('유지' if done else '요청') if val=='yes' or section=='bytes' else ('조사' if val=='unknown' else '제외')
        assert outcome==row['action']
        yield x,sorted(matches|{follow})

