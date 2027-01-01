"""Capture the first request of each way for the case of A2, without calling a model, to compare them with `diff`.

usage: compare-requests.py   (after run-series.py pilot /root/series-1; writes bench.txt and real.txt in the current folder)
"""
import sys,os,json,subprocess,pathlib,shutil
R='/home/user/claude-casebook/'
sys.dont_write_bytecode=True
sys.path.insert(0,R+'plugins/ab-test-instructions/skills/ab-test-instructions/scripts')
from ab_test_instructions import dry_run as dr, arm_copy, claude_md
saved=[]
orig=dr.conversation
def conv(b): 
    saved.append(b); return orig(b)
dr.conversation=conv
F=["--model","claude-haiku-5-5","--judge-model","claude-haiku-5-5","--scaffold","--trust-plugin","--no-publish","--allow-tools","Read","Glob","Grep","Edit","Write"]
with arm_copy.ready_arm('preflight','/root/series-1/arms/rules-18','first-use-asks-conventions',F): pass
case='/root/series-1/arms/rules-18/evals/first-use-asks-conventions'
ask='Add a docstring to apply_discount'
bench=[b for b in saved if ask.encode() in b]; saved.clear()
w=pathlib.Path('/root/cmp/proj/files'); shutil.rmtree(w.parent,ignore_errors=True); w.mkdir(parents=True)
subprocess.run(['bash',case+'/scaffold.sh'],cwd=w,check=True); shutil.copy('/root/series-1/arms/rules-18/claude-md.txt',w/'CLAUDE.md')
subprocess.run('git add CLAUDE.md && git commit -q --amend --no-edit',shell=True,cwd=w,check=True)
prompt=open(case+'/prompt.md').read().split('---\n',2)[2].strip('\n')
T='Task,Edit,Glob,Grep,NotebookEdit,Read,Skill,TaskStop,ToolSearch,Write'
dr.dry_run(['claude','-p',prompt,'--model','claude-haiku-5-5','--max-turns','30','--tools',T,'--allowedTools','Read,Glob,Grep,Edit,Write','--permission-mode','dontAsk','--strict-mcp-config','--output-format','stream-json','--verbose'],cwd=str(w))
real=[b for b in saved if ask.encode() in b]
print(len(bench),len(real))
for n,bs in(('bench',bench),('real',real)):
    q=json.loads(bs[0]); json.dump(q,open(n+'.json','w'),indent=1)
    out=[]
    sy=q['system']; out.append('## SYSTEM\n'+('\n'.join(x['text'] for x in sy) if isinstance(sy,list) else sy))
    for m in q['messages']:
        c=m['content']
        for b in([{'type':'text','text':c}] if isinstance(c,str) else c): out.append(f"## {m['role']} block\n"+b.get('text',str(b)))
    open(n+'.txt','w').write('\n'.join(out)); print(n,[k for k in q if k not in('messages','system','tools')],{k:q[k] for k in q if k in('thinking','max_tokens','temperature','output_config','effort')},[t['name'] for t in q['tools']])
