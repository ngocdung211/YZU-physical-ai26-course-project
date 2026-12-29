import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as p,numpy as n
x,y,m=n.genfromtxt('data/T05_scratch_40k_loss.csv',delimiter=',',skip_header=1).T
assert len(x)==400
f,(a,b)=p.subplots(1,2,figsize=(10,3.25),gridspec_kw={'width_ratios':[1.35,1]})
f.subplots_adjust(left=.085,right=.98,bottom=.2,top=.84,wspace=.32)
t='#00776b';g='#35516a'
for ax,title in zip([a,b],['A   Training on full V11','B   Rollouts at 40K updates']):
 ax.set_title(title,loc='left',weight='bold',color=g,pad=11)
 ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',color='#dee6eb');ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
a.semilogy(x/1000,y,color='#97b2c7',label='100-update interval')
a.semilogy(x/1000,m,color=t,lw=2,label='1K moving average')
a.set(xlabel='Optimizer updates (thousands)',ylabel='Training loss (log scale)',xlim=(0,41))
a.legend(frameon=False)
for j,(c,v) in enumerate([(g,[78,84,87,83]),(t,[87,90,93,90])]):
 xx=n.arange(4)+.2*j
 b.scatter(xx,v,s=42,color=c,label=['TE off','TE on'][j])
 for h,k in zip(xx,v):b.text(h,k+1,str(k)+'%',ha='center',size=9,color=c,weight='bold')
b.axvspan(2.6,3.5,color='#ecf6f3',zorder=-2)
b.set(xticks=n.arange(4)+.1,xticklabels=['42','7','123','All'],ylabel='Success (%)',ylim=(74,101),xlim=(-.4,3.6),xlabel='Evaluation seed')
b.legend(ncol=2,loc='upper left',frameon=False,fontsize=9)
f.savefig('figures/V11.pdf')
