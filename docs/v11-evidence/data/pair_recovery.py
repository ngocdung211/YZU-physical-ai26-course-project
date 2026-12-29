"""Read two existing official JSONL files and adjacent .stages folders. Never run a simulator."""
import collections,csv,json,sys,math
from pathlib import Path
def read(path):
    header,*rows=map(json.loads,path.read_text().splitlines())
    stages=list(map(json.loads,(path.with_suffix('.stages')/'stages.jsonl').read_text().splitlines()))
    assert header['seed']==43 and len(rows)==len(stages)==100
    items={}
    for x,t in zip(rows,stages):
        k=x['episode']
        assert k==t['episode'] and k not in items and x['status']==t['status'] in ('failed','succeeded')
        items[k]=(x['instruction'],x['factors'],'success' if x['status']=='succeeded' else t['failure_stage'])
    return [header[k] for k in ['seed','num_envs','eval_sha256','action_horizon','episode_length_s']],items
def summarize(a,b):
    assert a.keys()==b.keys()
    assert all(a[k][:2]==b[k][:2] for k in a)
    c=collections.Counter((a[k][-1],b[k][-1]) for k in a)
    lost=sum(v for (i,j),v in c.items() if i=='success' and j!='success')
    gained=sum(v for (i,j),v in c.items() if i!='success' and j=='success')
    n=lost+gained
    return c,lost,gained,min(1,2*sum(math.comb(n,i) for i in range(min(lost,gained)+1))/2**n)
if __name__=='__main__':
    h,a=read(Path(sys.argv[1]));g,b=read(Path(sys.argv[2]))
    assert h==g
    keys=['success','grasp','lift','transport','placement','unknown']
    for rows,expected in [(a,[77,16,0,2,4,1]),(b,[40,51,0,1,7,1])]:
        assert collections.Counter(x[-1] for x in rows.values())=={k:v for k,v in zip(keys,expected) if v}
    c,lost,gained,p=summarize(a,b)
    print('15K only',lost,'20K only',gained,'nominal exact McNemar p',p)
    with open('data/observed_transitions.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['15K to 20K']+keys)
        for i in keys:w.writerow([i]+[c[i,j] for j in keys])
