import duckdb,numpy as np,matplotlib.pyplot as p
from matplotlib.colors import LinearSegmentedColormap
rows=duckdb.sql("""select "object_position.blue_cup","object_position.pink_cup" from 'data/file-000.parquet' where frame_index=0 order by episode_index""").fetchall()
print(rows[0],len(rows))
grid=np.zeros((16,16),int)
def cell(v,lo):
 x,y=v[:2]
 if lo<=x<=lo+.2 and 6.38<=y<=6.58:return min(int((x-lo)/.05),3)+4*min(int((y-6.38)/.05),3)
for b,r in rows:
 i,j=cell(b,8.8),cell(r,9.)
 if i!=None and j!=None:grid[i,j]+=1
print(grid.sum(),(grid>0).sum(),grid.max())
np.savetxt('data/joint.csv',grid,fmt='%d',delimiter=',')
f,a=p.subplots(figsize=(6,4.3))
im=a.imshow(grid,origin='lower',cmap=LinearSegmentedColormap.from_list('c',['#edf0f3','#7dcac4','#006962','#102e46']))
a.set(xticks=range(0,16,2),yticks=range(0,16,2),xlabel='Pink cup cell',ylabel='Blue cup cell')
f.colorbar(im,label='Recorded starts',ticks=range(grid.max()+1));f.tight_layout();f.savefig('figures/joint.pdf',bbox_inches='tight')
