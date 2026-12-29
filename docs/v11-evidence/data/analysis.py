"""Offline analysis only. From the project root: python3 data/analysis.py rollout_results.tar.gz"""
import sys,csv,tarfile,json,math,hashlib,collections
from pathlib import Path
D=Path('data')
def save(name,header,rows):
 with (D/name).open('w',newline='') as f:
  w=csv.writer(f); w.writerow(header.split());w.writerows(rows)
def wilson(x,n):
 z=1.95996398454
 m=(x+z*z/2)/(n+z*z);w=z*math.sqrt(x*(n-x)/n+z*z/4)/(n+z*z)
 return [round(100*v,2) for v in [x/n,m-w,m+w]]
def exact(b,c):
 return min(1,2*sum(math.comb(b+c,i) for i in range(min(b,c)+1))/2**(b+c))
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='bbc8ad0ebecd1ecbaafa4c1a8b1935e4c8cc5affd312e054e3fd603864c83b6d'
with tarfile.open(sys.argv[1]) as f:
 logs={x.name:list(map(json.loads,f.extractfile(x))) for x in f if 'scratch-40k' in x.name and x.name.endswith('.jsonl')}
grid=[list(map(int,r)) for r in csv.reader(open(D/'joint.csv'))]
assert sum(map(sum,grid))==344 and sum(x>0 for row in grid for x in row)==192
def cell(pos,lo):
 x,y=pos[:2];assert lo<=x<=lo+.2 and 6.38<=y<=6.58
 return min(int((x-lo)/.05),3)+4*min(int((y-6.38)/.05),3)
runs={}
for name,stages in logs.items():
 if not name.endswith('stages.jsonl'):continue
 h,*rows=logs[name.split('.stages/')[0]+'.jsonl']
 assert len(rows)==len(stages)==100
 for i,(r,t) in enumerate(zip(rows,stages)):
  assert r['episode']==t['episode']==i and r['status']==t['status']!='aborted'
  r['first']=t['failure_stage'];r['transport']='transport' in t['milestones']
 runs[h['seed'],'-te_' in name]=rows
counts=[]; samples=[]
for seed in [42,7,123]:
 c=collections.Counter()
 for a,b in zip(runs[seed,False],runs[seed,True]):
  assert a['factors']==b['factors'] and a['instruction']==b['instruction']
  c[a['status']=='succeeded',b['status']=='succeeded']+=1
  pos=b['factors']['object_position']
  i=cell(pos['blue_cup'],8.8);j=cell(pos['pink_cup'],9.)
  samples.append([seed,b['episode'],i,j,grid[i][j],int(b['status']=='succeeded'),b['first'],int(b['transport'])])
 counts.append([seed,c[1,1],c[0,1],c[1,0],c[0,0]])
save('paired_te.csv','seed both TE_only baseline_only neither',counts)
save('coverage_samples.csv','seed episode blue pink density success first_failure reached_transport',samples)
groups=[]
for label,lo,hi in [('0',0,0),('1',1,1),('2-3',2,3),('4+',4,999),('observed',1,999)]:
 sub=[r for r in samples if lo<=r[4]<=hi];n=len(sub);success=sum(r[5] for r in sub)
 grasp=sum(r[6]=='grasp' for r in sub);place=sum(r[6]=='placement' for r in sub);entered=sum(r[7] for r in sub)
 groups.append([label,n,success,*wilson(success,n),grasp,round(100*grasp/n,2),place,entered,round(100*place/entered,2)])
print(counts,groups)
save('coverage_groups.csv','density trials success pct low95 high95 grasp_fail grasp_pct placement_fail entered_placement placement_pct',groups)
a,b=list(csv.DictReader(open(D/'recovery_matched_s43.csv')))[-2:]
keys=['successes','grasp','lift','transport','placement','unknown']
assert sum(int(a[k]) for k in keys)==sum(int(b[k]) for k in keys)==100
save('transition_bounds.csv','from15K to20K min max',[[i,j,max(0,int(a[i])+int(b[j])-100),min(int(a[i]),int(b[j]))] for i in keys for j in keys])
x,y=map(lambda r:int(r['successes']),(a,b))
possible=[[k,x-k,y-k,100-x-y+k,exact(x-k,y-k)] for k in range(max(0,x+y-100),min(x,y)+1)]
print(max(r[-1] for r in possible),len(possible))
save('possible_pairs.csv','both only15K only20K neither nominal_p',possible)
sizes=[('Full',417,304726),('Diversity',371,304816),('Recovery',483,304607),('Mixed',260,194589)]
print([(s,f/n,f/n/60) for s,n,f in sizes])
save('lengths.csv','dataset episodes frames mean_frames mean_seconds',[[s,n,f,f/n,f/n/60] for s,n,f in sizes])
