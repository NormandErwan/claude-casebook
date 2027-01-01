"""Show, without calling a model, the blocks of the first request of the real file and of three ways to put the text in the request.

usage: variants.py   (after run-series.py pilot /root/series-1, and compare-requests.py run in /root/cmp, which leaves bench.json)
"""
import sys,os,json,subprocess,pathlib,shutil,re
R='/home/user/claude-casebook/'
sys.dont_write_bytecode=True
sys.path.insert(0,R+'plugins/ab-test-instructions/skills/ab-test-instructions/scripts')
from ab_test_instructions import dry_run as dr
case='/root/series-1/arms/rules-18/evals/first-use-asks-conventions'
saved=[];o=dr.conversation
def conv(b):
    t=o(b);saved.append(t);return t
dr.conversation=conv
def show(n):
    t=next((t for t in saved if any('Add a docstring' in x for _,x in t)),None);saved.clear()
    print('==',n); 
    if not t: print('no request');return
    for r,x in t:
        tags=[k for k in('# gitStatus','Contents of','SessionStart','OVERRIDE','Add a docstring','Check the main conventions','skills are available','environment') if k in x]
        print('  ',r,len(x),tags, re.findall(r'Contents of \S+',x)[:2], repr(x[:110]) if 'SessionStart' in x else '')
def fresh(n,md):
    w=pathlib.Path('/root/cmp')/n/'files';shutil.rmtree(w.parent,ignore_errors=True);w.mkdir(parents=True)
    subprocess.run(['bash',case+'/scaffold.sh'],cwd=w,check=True)
    if md:
        shutil.copy('/root/series-1/arms/rules-18/claude-md.txt',w/'CLAUDE.md');subprocess.run('git add . && git commit -q --amend --no-edit',shell=True,cwd=w,check=True)
    return str(w)
prompt=open(case+'/prompt.md').read().split('---\n',2)[2].strip('\n')
P=lambda p,*x:['claude','-p',p,'--model','claude-haiku-5-5','--allowedTools','Read','--strict-mcp-config',*x]
rules=next(x for _,x in o(open('/root/cmp/bench.json','rb').read()) if 'Contents of CLAUDE.md' in x)
dr.dry_run(P(prompt),cwd=fresh('a',True));show('file')
ng='{"includeGitInstructions":false}'
dr.dry_run(P(rules+'\n'+prompt,'--settings',ng),cwd=fresh('b',False));show('text, includeGitInstructions false')
dr.dry_run(P(rules+'\n'+prompt),cwd=fresh('c',False));show('text')
dr.dry_run(['env','CLAUDE_CODE_DISABLE_CLAUDE_MDS=1',*P(rules+'\n'+prompt)],cwd=fresh('d',True));show('text, file in folder, CLAUDE_MDS disabled')
