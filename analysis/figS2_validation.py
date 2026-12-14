from common import *
import gzip
P,Y,S=load()
fig=plt.figure(figsize=mm_to_in(183,150));gs=fig.add_gridspec(2,2,height_ratios=[0.42,1],hspace=0.45,wspace=0.75,left=0.30,right=0.97,top=0.95,bottom=0.08)
# a
ax=fig.add_subplot(gs[0,:])
d=P.decided_by.value_counts()
seg=[('Two readings agree',d['agree'],'#41B6C4'),('Set aside at screening\nby both models',d['screened_out'],'#7FCDBB'),
     ('Three-model debate',d[[k for k in d.index if k.startswith('debate')]].sum(),'#225EA8'),('Human ruling',d['human'],'#54278F')]
x=0;N=len(P)
for i,(n,v,c) in enumerate(seg):
    ax.barh(0,v,left=x,color=c,edgecolor='white',height=0.5)
    cx=x+v/2
    if v/N>0.15: ax.text(cx,0,f'{n}\n{v} ({100*v/N:.1f}%)',ha='center',va='center',fontsize=8,color='white' if i!=1 else TEXT,fontweight='bold')
    else:
        tx=N*(0.90 if i==2 else 0.955);ax.annotate(f'{n}\n{v} ({100*v/N:.1f}%)',(cx,0.25),xytext=(tx,0.78),ha='right' if i==2 else 'left',fontsize=8,color=c,fontweight='bold',arrowprops=dict(arrowstyle='-',color=c,lw=0.8))
    x+=v
ax.set_xlim(0,N*1.04);ax.set_ylim(-0.3,1.15);ax.axis('off')
ax.text(0,0.45,f'{N} papers',fontsize=9,fontweight='bold',va='bottom')
plabel(ax,'a',x=-0.40,y=0.9)
# b
ax=fig.add_subplot(gs[1,0])
ST=[('Both agree: scenario (original corpus)',50,50,49,50),('Both agree: scenario (supplement)',30,30,30,30),('Both agree: no scenario (full text)',30,29,28,29),
('Abstract screen-out, no scenario',50,48,48,48),('Both agree: borderline',20,13,13,13),('Both agree: unclear',20,0,3,0),
('Debate: Claude record',30,30,27,30),('Debate: GPT record',30,26,29,29),('Debate: either record',20,19,19,19),('Debate: no scenario',20,17,3,20)]
ST=ST[::-1];y=np.arange(len(ST))
for j,(lab,c,m) in enumerate([('Claude','#7FCDBB','s'),('GPT','#1D91C0','^'),('Final record','#54278F','o')]):
    v=[100*r[2+j]/r[1] for r in ST]
    ax.scatter(v,y+(j-1)*0.18,color=c,marker=m,s=26 if j<2 else 34,label=lab,zorder=3,edgecolor='white',linewidth=0.4)
for yy in y: ax.axhline(yy,color='#EEE',lw=0.5,zorder=0)
ax.set_yticks(y);ax.set_yticklabels([f'{r[0]}  (n={r[1]})' for r in ST],fontsize=7.2);ax.set_xlim(-4,104)
ax.set_xlabel('Agreement with human reference (%)\n(scenario study: yes or no)');ax.legend(loc='lower left',bbox_to_anchor=(0.2,0.0),fontsize=7,frameon=True,framealpha=0.9,edgecolor='none')
for s in ['top','right']: ax.spines[s].set_visible(False)
plabel(ax,'b',x=-1.35,y=1.0)
# c field coverage
ax=fig.add_subplot(gs[1,1])
recs=[json.loads(l) for l in gzip.open('data/scenario_records.jsonl.gz','rt')]
yk=set(Y.key);R=[r for r in recs if r['key'] in yk];nP=len(R);nS=len(S)
pf=[('Study location',sum(bool(r.get('study_location')) for r in R)),('Climate model named',sum(bool(r.get('climate_models')) for r in R)),
    ('Reason for scenario choice',sum(bool(r.get('scenario_choice_reason')) for r in R)),('Wording for high scenario',sum(bool(r.get('high_emission_framing')) for r in R))]
sf=[('Reported output',(S.n_out>0).sum()),('Warming level',(S.warming!='').sum()),('Carbon budget',(S.budget!='').sum()),('Net-zero year',(S.net_zero!='').sum()),('AR6 category',(S.ar6!='').sum())]
rows=[(n,100*v/nP,v,'#1D91C0') for n,v in pf]+[(n,100*v/nS,v,'#54278F') for n,v in sf];rows=rows[::-1]
ax.barh(range(len(rows)),[r[1] for r in rows],color=[r[3] for r in rows],edgecolor='white',height=0.7)
for i,r in enumerate(rows): ax.text(r[1]+1.5,i,f'{r[1]:.1f}%  ({r[2]})',va='center',fontsize=7.2)
ax.set_yticks(range(len(rows)));ax.set_yticklabels([r[0] for r in rows],fontsize=7.5);ax.set_xlim(0,128);ax.set_xticks([0,25,50,75,100])
ax.set_xlabel('Stated in the paper (%)')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color='#1D91C0',label=f'per paper (n={nP})'),Patch(color='#54278F',label=f'per scenario (n={nS})')],loc='lower right',fontsize=7)
for s in ['top','right']: ax.spines[s].set_visible(False)
plabel(ax,'c',x=-0.75,y=1.0)
save(fig,'FigS2_validation');print(rows)
