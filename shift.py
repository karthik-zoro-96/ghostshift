import repair
import json, subprocess as sp, sys, urllib.request, time, tempfile, os
from pathlib import Path
root=Path(__file__).resolve().parent
state=root/'runs'
state.mkdir(exist_ok=True)
file=state/'latest.json'
def save():
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(data,indent=2))
    temp.replace(file)
def event(msg):
    data['events'].append([time.strftime('%H:%M:%S'),msg])
    save()
    print(msg,flush=True)
def git(*args):
    return sp.check_output(['git',*args],cwd=repo,text=True,stderr=sp.STDOUT).strip()
def test(name):
    p=sp.run([sys.executable,'-B','-m','unittest',name],cwd=repo,text=True,capture_output=True)
    return p.returncode,p.stderr
cases=[
(41,'P1','Free shipping misses the exact threshold','shipping','total','total > 500',['total >= 500','total < 500'],[(499.99,False),(500,True),(501,True)]),
(42,'P2','Coupon codes fail with surrounding spaces','coupon','code','code.upper()',['code.lower()','code.strip().upper()'],[(' save ','SAVE'),('Hi','HI'),(' X','X')]),
(43,'P1','Partial cartons disappear from order totals','cartons','units','units // 12',['(units + 11) // 12','units // 12 + 1'],[(0,0),(1,1),(12,1),(13,2)])]
def choose(title,src,choices,log):
    if os.getenv('GHOST_OFFLINE'): return [0,1]
    prompt=f'Python bug: {title}. {src}. Failed test: {log}. Select best replacement expression by zero-based index: {list(enumerate(choices))}. Return JSON with integer choice.'
    body=dict(model='gemma3:4b',prompt=prompt,stream=False,format=dict(type='object',properties=dict(choice=dict(type='integer',enum=[0,1])),required=['choice']),options=dict(temperature=0,num_predict=40))
    try:
        req=urllib.request.Request('http://127.0.0.1:11434/api/generate',json.dumps(body).encode(),{'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=45) as r: i=json.loads(json.load(r)['response'])['choice']
        if type(i)!=int or i not in (0,1): raise ValueError()
        event(f'Gemma selected candidate {i+1}')
        return [i,1-i]
    except Exception:
        event('Model unavailable · testing candidates in order')
        return [0,1]
cmd=sys.argv[1]
if cmd=='start':
    repo=Path(tempfile.mkdtemp(dir=state,prefix='shop-'))
    data=dict(repo=repo.name,events=[],jobs=[],status='Running')
    git('init','-q','-b','main')
    git('config','user.name','GhostShift')
    git('config','user.email','ghost@example.invalid')
    tests='import unittest, shop\nclass Shop(unittest.TestCase):\n'
    code=''
    for n,p,title,name,arg,old,choices,checks in cases:
        code+=f'def {name}({arg}):\n    return {old}\n\n'
        for k,(v,w) in enumerate(checks):
            tests+=f'    def test_{name}_{k}(self): self.assertEqual(shop.{name}({v!r}), {w!r})\n'
        data['jobs'].append(dict(id=n,priority=p,title=title,status='Queued',name=name))
    (repo/'shop.py').write_text(code)
    (repo/'test_shop.py').write_text(tests)
    git('add','.')
    git('commit','-qm','Seed checkout regressions')
    if os.environ.get('GHOST_GITHUB'):
        items=repair.issues()
        for j in data['jobs']:
            issue=items[j['name']]
            j.update(id=issue['number'],title=issue['title'],description=issue['body'])
        data['github']=True
        for name in ('shop.py','test_shop.py'):
            if (repo/name).read_bytes()!=(root/'example'/name).read_bytes(): raise ValueError('Fixture mismatch')
    data['jobs'].sort(key=lambda j:j['priority'])
    event('shop / main · 3 issues prioritized')
    sys.exit()
data=json.loads(file.read_text())
repo=state/data['repo']
if cmd=='publish':
    repair.publish(data,repo)
    sys.exit()
if cmd=='status':
    print(data['status'],repo)
    for j in data['jobs']: print(j['id'],j['status'],j['title'])
    sys.exit()
if cmd=='next':
    job=next(j for j in data['jobs'] if j['status']=='Queued')
    n,p,title,name,arg,old,choices,checks=next(c for c in cases if c[3]==job['name'])
    n=job['id']
    branch=f'fix/{n}-{name}'
    git('switch','-c',branch,'main')
    job.update(status='Testing',branch=branch)
    event(f'#{n} · created {branch}')
    target='test_shop.Shop.test_'+name+'_1' if name!='coupon' else 'test_shop.Shop.test_coupon_0'
    fail,log=test(target)
    if not fail or 'AssertionError' not in log: raise RuntimeError(log)
    job['before']=log
    event(f'#{n} · reproduced assertion failure')
    src=(repo/'shop.py').read_text()
    feedback=log
    for i in (range(3) if data.get('github') else choose(title,src,choices,log)):
        try:
            expr=repair.generate(job,arg,old,feedback+" Required input-output pairs: "+repr(checks)) if data.get('github') else choices[i]
        except (ValueError,SyntaxError,KeyError) as error:
            feedback=str(error)
            event(f'#{n} · invalid expression, retrying')
            continue
        if data.get('github'): event(f'#{n} · Gemma proposed {expr}')
        (repo/'shop.py').write_text(src.replace(old,expr))
        results=[test(f'test_shop.Shop.test_{name}_{k}') for k in range(len(checks))]
        if not any(r[0] for r in results): break
        feedback=expr+' failed: '+next(log for rc,log in results if rc)
        event(f'#{n} · rejected candidate {i+1}, retrying')
    else:
        data["status"]="Failed"
        event(f"#{n} · no verified fix")
        raise RuntimeError("No safe fix")
    patch=git('diff')
    git('commit','-qam',f'Fix #{n} · {title}')
    job.update(status='Review',diff=patch,passed=len(checks),commit=git('rev-parse','--short','HEAD'))
    (repo.parent/f'{repo.name}-{n}.md').write_text(f'# Fix #{n} · {title}\n\nBranch `{branch}` against main. {len(checks)} focused tests passed.\n\n```diff\n{patch}\n```\n')
    git('switch','main')
    event(f'#{n} · {len(checks)} checks passed · draft ready')
elif cmd=='finish':
    if not all(j['status']=='Review' for j in data['jobs']): raise RuntimeError('Incomplete queue')
    git('switch','-c','integration','main')
    for j in data['jobs']: git('cherry-pick',j['commit'])
    rc,log=test('test_shop')
    data['suite']=log
    data['status']='Ready for review' if not rc else 'Failed'
    event('Integration suite · '+data['status'])
    sys.exit(rc)
else: sys.exit('Unknown command')
