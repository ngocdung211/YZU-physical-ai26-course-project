"""Run from project root: python3 data/stages.py rollout_results.tar.gz (ref. 17)."""
import sys,tarfile,json,hashlib,csv
from collections import Counter
assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='bbc8ad0ebecd1ecbaafa4c1a8b1935e4c8cc5affd312e054e3fd603864c83b6d'
with tarfile.open(sys.argv[1]) as f:
 logs={x.name:list(map(json.loads,f.extractfile(x))) for x in f if 'scratch-40k' in x.name and x.name.endswith('.jsonl')}
runs={}
for k,rows in logs.items():
 if not k.endswith('/stages.jsonl'):continue
 h,*official=logs[k.split('.stages/')[0]+'.jsonl']
 assert len(official)==len(rows)==100
 for i,(a,b) in enumerate(zip(official,rows)):
  assert a['episode']==b['episode']==i and a['status']==b['status']!='aborted'
 runs[h['seed'],'-te_' in k]=(rows,[(a['factors'],a['instruction']) for a in official])
assert len(runs)==6
for seed in [42,7,123]:assert runs[seed,True][1]==runs[seed,False][1]
out=csv.writer(open('data/conditional.csv','w',newline=''))
out.writerow(['TE','stage','entered','first_unmet','percent'])
for flag in [False,True]:
 rows=sum([runs[s,flag][0] for s in [42,7,123]],[])
 print(flag,Counter(r['failure_stage'] for r in rows),Counter(tuple(r['milestones']) for r in rows if r['failure_stage']=='unknown'))
 prev=None
 for stage in ['approach','grasp','lift','transport','placement','release']:
  entered=[r for r in rows if prev==None or prev in r['milestones']]
  failed=sum(r['failure_stage']==stage for r in entered)
  assert failed==sum(r['failure_stage']==stage for r in rows)
  print(stage, len(entered), failed, sum(stage in r['milestones'] for r in entered),round(100*failed/len(entered),2))
  out.writerow([flag,stage,len(entered),failed,round(100*failed/len(entered),2)])
  prev=stage
print(runs[42,True][0][15])
pairs=[(a,b) for seed in [42,7,123] for a,b in zip(runs[seed,False][0],runs[seed,True][0]) if 'transport' in a['milestones'] and 'transport' in b['milestones']]
print(len(pairs),Counter((a['failure_stage']=='placement',b['failure_stage']=='placement') for a,b in pairs))
from math import comb
print('Exploratory paired p:',2*sum(comb(30,i) for i in range(12))/2**30)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(9.2,2.8))
fig.subplots_adjust(left=.155,right=.955,bottom=.23,top=.82)
c='#174d5b';r='#a14422'
for idx,y in [(0,1),(15,0)]:
 row=runs[42,True][0][idx]
 end=row['steps']/60
 ax.hlines(y,0,end,color=c,lw=2)
 for st,x in row['milestones'].items():
  if st=='placement': continue
  x/=60
  ax.scatter(x,y,color=c,s=32,zorder=4)
  ax.annotate(st.capitalize(),(x,y),xytext=(0,-18 if st=='grasp' else 10),textcoords='offset points',ha='center',size=9,color=c)
 ax.scatter(end,y,marker='s',color=c if idx==0 else r,s=44,zorder=4,clip_on=False)
 ax.annotate('Success  12.03 s' if idx==0 else 'Timeout  20 s',(end,y),xytext=(5,-17) if idx==0 else (0,10),ha='left' if idx==0 else 'right',textcoords='offset points',color=c if idx==0 else r,weight='bold',size=9)
 for x in row['drop_steps']:
  ax.scatter(x/60,y,color=r,marker='X',s=76,zorder=5)
  ax.annotate('Drop  14.17 s',(x/60,y),xytext=(0,-18),textcoords='offset points',ha='center',color=r,weight='bold',size=9)
ax.set(yticks=[0,1],yticklabels=['Episode 15','Episode 0'],ylim=(-.5,1.45),xticks=range(0,21,2),xlim=(0,20),xlabel='Simulation time (s)')
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=7)
ax.grid(axis='x',color='#e3eaeb');ax.set_axisbelow(True)
fig.savefig('figures/milestones.pdf',bbox_inches='tight',pad_inches=.09)
