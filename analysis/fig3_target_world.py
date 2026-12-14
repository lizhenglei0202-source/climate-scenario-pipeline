# Fig 3: the policy-target world in mitigation studies
from common import *
from sectors import EMIT
from scipy.stats import gaussian_kde
from matplotlib.patches import Wedge, ConnectionPatch
import gzip
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key');W=world()
M=Y[Y.domain.str.contains('mitigation')].set_index('key')
G=pd.read_pickle('work/TAG.pkl')   # labels read scenario by scenario, each target label backed by a verbatim snippet
T=['T2','T15','NZ','NDC','POL'];TL=['2 °C','1.5 °C','Net zero','NDC or pledge','Other official target']
TCOL=['#FBC4D4','#F08CAB','#B30751','#D9A9CC','#8C4A7E'];NONE='#EDEDED';LOWC='#BDBDBD'   # pink family, distinct from the blue ramp of the map
g=G.groupby('key')[T+['LOWF','BASE','target']].any();M=M.loc[M.index.intersection(g.index)]
for r in T: M['has_'+r]=g[r].reindex(M.index)
M['anyt']=g.target.reindex(M.index);M['lowonly']=g.LOWF.reindex(M.index)&~M.anyt
def first(x):
    for r in ['NZ','T15','T2','NDC','POL']:
        if x['has_'+r]: return r
    return 'LOWF' if x.lowonly else 'none'
M['tt']=M.apply(first,axis=1)
NE=dict(zip(W['ISO_A3'],W['CONTINENT']))
M['cont']=M.iso3.map(lambda x:{'EUR':'Europe','NEU':'Europe','AFR':'Africa'}.get(x) or NE.get(x))
R=M[M.year>=2016]            # published after the Paris Agreement
print('mitigation studies',len(M),'since 2016',len(R),'with target scenario %.0f%%'%(100*R.anyt.mean()))

fig=plt.figure(figsize=mm_to_in(183,205))
# ---------- a  map with call-out panels ----------
axm=fig.add_axes([0.25,0.60,0.50,0.33])
cnt=R[~R.iso3.isin(AGG)].groupby('iso3').size();w=W.merge(cnt.rename('n'),left_on='ISO_A3',right_index=True,how='left')
NORM=mpl.colors.LogNorm(1,cnt.max())
w[w.n.isna()].plot(ax=axm,color='#F1F1F1',edgecolor='white',linewidth=0.2)
w[w.n.notna()].plot(ax=axm,column='n',cmap=CMAP,norm=NORM,edgecolor='white',linewidth=0.2)
axm.set_xlim(-170,180);axm.set_ylim(-58,86);axm.set_aspect('equal');axm.axis('off')
cax=fig.add_axes([0.41,0.615,0.18,0.008]);cb=fig.colorbar(mpl.cm.ScalarMappable(norm=NORM,cmap=CMAP),cax=cax,orientation='horizontal')
cb.set_ticks([1,10,100]);cb.set_ticklabels(['1','10','100']);cb.ax.tick_params(labelsize=6.5,length=2);cb.outline.set_linewidth(0.4)
cb.ax.set_title('Map: mitigation studies per country, 2016–2025',fontsize=6.8,pad=2)
YL=[0.885,0.813,0.741,0.669,0.597]
PL=[ # name, selector, national net-zero year, anchor lon/lat, panel x,y  (the ten countries with most mitigation studies)
 ('Canada',R.iso3=='CAN',2050,(-105,58),(0.02,YL[0])),
 ('United States',R.iso3=='USA',2050,(-100,40),(0.02,YL[1])),
 ('UK',R.iso3=='GBR',2050,(-2,54),(0.02,YL[2])),
 ('Spain',R.iso3=='ESP',2050,(-4,40),(0.02,YL[3])),
 ('Brazil',R.iso3=='BRA',2050,(-52,-10),(0.02,YL[4])),
 ('Sweden',R.iso3=='SWE',2045,(15,62),(0.775,YL[0])),
 ('Finland',R.iso3=='FIN',2035,(26,63),(0.775,YL[1])),
 ('China',R.iso3=='CHN',2060,(105,35),(0.775,YL[2])),
 ('India',R.iso3=='IND',2070,(79,22),(0.775,YL[3])),
 ('Australia',R.iso3=='AUS',2050,(134,-25),(0.775,YL[4])),
 ('Global studies',R.iso3=='GLOBAL',None,None,(0.40,0.955)),
]
xs=np.linspace(2020,2105,200);PW,PH=0.205,0.064
def panel(name,sel,ty,anchor,pos):
    d=R[sel];n=len(d)
    bg=fig.add_axes([pos[0],pos[1],PW,PH]);bg.set_xticks([]);bg.set_yticks([])
    for s_ in bg.spines.values(): s_.set_linewidth(0.5);s_.set_color('#9A9A9A')
    bg.set_facecolor('#FAFAFA');bg.patch.set_alpha(0.9)
    bg.text(0.03,0.93,name,fontsize=7.3,fontweight='bold',va='top',transform=bg.transAxes)
    # ring: which policy target the study models
    ar=fig.add_axes([pos[0]+0.004,pos[1]+0.002,PH*0.72*205/183,PH*0.72]);ar.set_aspect('equal');ar.axis('off')
    a0=90
    for r,c in list(zip(T,TCOL))+[('LOWF',LOWC),('none',NONE)]:
        f=(d.tt==r).mean()*360
        if f>0: ar.add_patch(Wedge((0,0),1,a0-f,a0,width=0.42,facecolor=c,edgecolor='white',linewidth=0.5))
        a0-=f
    ar.set_xlim(-1.05,1.05);ar.set_ylim(-1.05,1.05)
    ar.text(0,0.12,f'{100*d.anyt.mean():.0f}%',ha='center',va='center',fontsize=7.2,fontweight='bold',color='#7A0A3C')
    ar.text(0,-0.3,f'n={n}',ha='center',va='center',fontsize=5.6,color='#555')
    # ridge: last simulated year
    ak=fig.add_axes([pos[0]+PW*0.40,pos[1]+PH*0.22,PW*0.57,PH*0.50]);e=d.end.dropna();e=e[(e>=2020)&(e<=2100)]
    if len(e)>4:
        k=gaussian_kde(e,bw_method=0.18)(xs);ak.fill_between(xs,0,k,color='#41B6C4',alpha=0.85,lw=0);ak.plot(xs,k,color='#1D91C0',lw=0.6)
        ak.set_ylim(0,k.max()*1.25)
    if ty:
        ak.axvline(ty,color='#B30751',lw=1.1);ak.text(ty+1.5,ak.get_ylim()[1]*0.98,f'{ty}',fontsize=5.8,color='#B30751',va='top')
        bg.text(0.97,0.92,f'{100*(e>=ty).mean():.0f}% reach it',fontsize=6.0,ha='right',va='top',color='#B30751',transform=bg.transAxes)
    ak.set_xlim(2020,2105);ak.set_xticks([2050,2100]);ak.tick_params(labelsize=5.6,length=1.5,pad=1);ak.set_yticks([])
    for s_ in ['top','right','left']: ak.spines[s_].set_visible(False)
    ak.spines['bottom'].set_linewidth(0.4);ak.patch.set_alpha(0)
    if anchor:
        side=1 if pos[0]<0.3 else 0
        fig.add_artist(ConnectionPatch(xyA=anchor,coordsA=axm.transData,xyB=(side,0.5),coordsB=bg.transAxes,color='#555',lw=0.55,zorder=20))
        axm.plot(*anchor,'o',ms=2.6,color='#333',zorder=21)
    print(name,n,round(100*d.anyt.mean()),'' if not ty else round(100*(e>=ty).mean()))
for p in PL: panel(*p)
h=[mpl.patches.Patch(color=c,label=l) for c,l in zip(TCOL,TL)]+[mpl.patches.Patch(color=LOWC,label='Low-forcing label only'),mpl.patches.Patch(color=NONE,label='None')]
fig.legend(handles=h,loc='upper center',bbox_to_anchor=(0.5,0.594),ncol=7,fontsize=6.6,frameon=False,title='Ring: policy target modelled as a scenario (centre: % of studies with any).  Curve: last simulated year.  Red line: national net-zero year',title_fontsize=6.4,columnspacing=0.9,handlelength=1.0,handletextpad=0.4)
fig.text(0.02,0.975,'a',fontsize=11,fontweight='bold')

# ---------- b  sector × target heat table ----------
axb=fig.add_axes([0.20,0.315,0.335,0.18])
secs=EMIT+['Crops','Forestry and land use'];cols=T+['anyt','lowonly'];OFF={'anyt':0.25,'lowonly':0.5};gc=lambda d,c:d[c].mean() if c in OFF else d['has_'+c].mean()
H=pd.DataFrame(index=secs,columns=cols,dtype=float);N={}
for s in secs:
    d=R[R.sectors.str.split(';').apply(lambda x:s in x)];N[s]=len(d)
    for c in cols: H.loc[s,c]=100*gc(d,c)
allr=[100*gc(R,c) for c in cols]
H=H.sort_values('anyt',ascending=False);H.loc['All mitigation studies']=allr;N['All mitigation studies']=len(R)
for i,s in enumerate(H.index):
    for j,c in enumerate(cols):
        v=H.loc[s,c];axb.add_patch(mpl.patches.Rectangle((j+0.03+OFF.get(c,0),i+0.05),0.94,0.90,facecolor=(CMAP(float(min(1,v/50))) if c!='lowonly' else mpl.cm.Greys(0.12+0.55*min(1,v/50))),edgecolor='none'))
        axb.text(j+0.5+OFF.get(c,0),i+0.5,f'{v:.0f}',ha='center',va='center',fontsize=7,color='white' if v>27 else TEXT)
axb.set_xlim(0,len(cols)+0.5);axb.set_ylim(len(H),0);axb.axhline(len(H)-1,color='#666',lw=0.6)
axb.set_yticks(np.arange(len(H))+0.5);axb.set_yticklabels([f'{s} ({N[s]})' for s in H.index],fontsize=7.2)
axb.set_xticks([0.5,1.5,2.5,3.5,4.5,5.75,7.0]);axb.set_xticklabels(['2 °C','1.5 °C','Net\nzero','NDC or\npledge','Other\nofficial','Any\ntarget','Low label\nonly'],fontsize=6.1);axb.xaxis.tick_top();axb.tick_params(length=0)
for s_ in axb.spines.values(): s_.set_visible(False)
bb=axb.get_position();cx=fig.add_axes([bb.x0+0.01,bb.y0-0.016,bb.width*0.55,0.006]);cbb=fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(0,50),cmap=CMAP),cax=cx,orientation='horizontal');cbb.set_ticks([0,25,50]);cbb.ax.tick_params(labelsize=6,length=2);cbb.outline.set_linewidth(0.4);cbb.set_label('% of the mitigation studies of the sector',fontsize=6.6,labelpad=1)
fig.text(0.02,0.525,'b',fontsize=11,fontweight='bold')

# ---------- c  rings: what is reported about each target world ----------
ON={'oE':'Emissions','oN':'Energy mix and demand','oC':'Cost and prices','oJ':'Economy and jobs','oT':'Temperature and climate','oH':'Air quality and health','oL':'Land, food and water','oR':'Carbon removal'};OC=list(ON);Dn=G[G.hasout&G.key.isin(R.index)]
order=Dn[Dn.target][OC].mean().sort_values(ascending=False).index.tolist()
RC=[CMAP(x) for x in np.linspace(1,0.05,len(order))]
kinds=['NZ','T15','T2','NDC','POL','BASE']
kl=['Net zero','1.5 °C','2 °C','NDC or pledge','Other official','Baseline']
x0,y0,wd=0.60,0.290,0.131
for q,(kd,lb) in enumerate(zip(kinds,kl)):
    ax=fig.add_axes([x0+(q%3)*wd,y0+(1-q//3)*0.112,wd*0.98,0.106]);ax.set_aspect('equal');ax.axis('off')
    d=Dn[Dn[kd]]
    for i,c in enumerate(order):
        r=1.0-i*0.105;v=100*d[c].mean()
        ax.add_patch(Wedge((0,0),r,90-270,90,width=0.075,facecolor='#EFEFEF',edgecolor='none'))
        ax.add_patch(Wedge((0,0),r,90-270*min(v,50)/50,90,width=0.075,facecolor=RC[i],edgecolor='none'))
    ax.set_xlim(-1.08,1.08);ax.set_ylim(-1.08,1.08)
    ax.text(-1.05,0.80,lb.replace('Other official','Other\nofficial').replace('NDC or pledge','NDC or\npledge'),ha='left',va='center',fontsize=6.3,fontweight='bold',linespacing=0.9);ax.text(-1.05,0.42,f'n={len(d)}',ha='left',va='center',fontsize=5.8,color='#555')
    if q==0:
        for t_,a_ in [(0,90),(25,-45),(50,-180)]:
            ax.text(1.12*np.cos(np.radians(a_)),1.12*np.sin(np.radians(a_)),f'{t_}%',fontsize=5.3,color='#777',ha='center',va='center')
hl=[mpl.patches.Patch(color=RC[i],label=ON[c]) for i,c in enumerate(order)]
fig.legend(handles=hl,loc='upper left',bbox_to_anchor=(0.575,0.292),ncol=3,fontsize=6.2,frameon=False,columnspacing=0.8,handlelength=1,title='Outcome reported (outer ring to inner ring)',title_fontsize=6.8)
fig.text(0.57,0.525,'c',fontsize=11,fontweight='bold')
print(pd.DataFrame({k:(100*Dn[Dn[k]][order].mean()).round(0) for k in kinds}).rename(index=ON).to_string(),[int(Dn[k].sum()) for k in kinds])

# ---------- d  when does the target world reach net zero ----------
rows=[]
for l in gzip.open('data/scenario_records.jsonl.gz','rt'):
    r=json.loads(l)
    for s in r.get('scenarios') or []:
        nz=s.get('net_zero')
        if isinstance(nz,dict) and nz.get('year'):
            m=re.search(r'(20\d\d|21\d\d)',str(nz['year']))
            if m: rows.append(dict(key=r['key'],y=int(m.group(1)),scope=str(nz.get('scope') or ''),gas=str(nz.get('gas') or '')))
Z=pd.DataFrame(rows);Z=Z[Z.y<=2100]
Z['sc']=np.where(Z.scope.str.contains('global|world',case=False),'Global','National, regional\nor sectoral')
Z['gs']=np.where(Z.gas.str.contains('GHG|greenhouse|CO2e|all',case=False),'All greenhouse gases',np.where(Z.gas.str.contains('CO2|carbon',case=False),'CO$_2$ only','Not stated'))
print(len(Z),Z.groupby(['sc','gs']).y.describe()[['count','25%','50%','75%']])
axd=fig.add_axes([0.22,0.05,0.75,0.14]);rng=np.random.default_rng(3);ys=np.linspace(2020,2100,300)
cats=[(a,b) for a in ['Global','National, regional\nor sectoral'] for b in ['CO$_2$ only','All greenhouse gases','Not stated']]
GC={'CO$_2$ only':'#1D91C0','All greenhouse gases':'#54278F','Not stated':'#9E9E9E'}
for i,(a,b) in enumerate(cats):
    v=Z[(Z.sc==a)&(Z.gs==b)].y.values;yy=len(cats)-1-i
    if len(v)>5:
        k=gaussian_kde(v,bw_method=0.25)(ys);k=k/k.max()*0.62;axd.fill_between(ys,yy,yy+k,color=GC[b],alpha=0.55,lw=0);axd.plot(ys,yy+k,color=GC[b],lw=0.7)
        q1,q2,q3=np.percentile(v,[25,50,75]);axd.plot([q1,q3],[yy-0.16]*2,color=GC[b],lw=2.2,solid_capstyle='round');axd.plot(q2,yy-0.16,'o',ms=4.2,mfc='white',mec=GC[b],mew=1.1,zorder=5)
        axd.text(2102,yy+0.12,f'median {q2:.0f}  (n={len(v)})',fontsize=6.6,color=GC[b],va='center')
    axd.scatter(v+rng.uniform(-0.6,0.6,len(v)),yy-0.16+rng.uniform(-0.09,0.09,len(v)),s=4,color=GC[b],alpha=0.45,lw=0,zorder=3)
axd.set_yticks(range(len(cats)));axd.set_yticklabels([b for a,b in cats][::-1],fontsize=7.2);axd.set_ylim(-0.45,len(cats)-0.25);axd.set_xlim(2020,2122);axd.set_xticks([2030,2040,2050,2060,2070,2080,2090,2100])
axd.axhline(2.42,color='#999',lw=0.5,ls='--')
axd.text(-0.255,0.76,'Global',transform=axd.transAxes,fontsize=7.5,fontweight='bold',va='center',rotation=90);axd.text(-0.255,0.25,'National,\nregional\nor sectoral',transform=axd.transAxes,fontsize=7,fontweight='bold',va='center',ha='center',rotation=90)
for yv,t,ha_ in [(2050,'USA, UK, Japan,\nBrazil and others',  'right'),(2060,'China','center'),(2070,'India','center')]:
    axd.axvline(yv,color='#B30751',lw=0.7,ls=(0,(4,2)),zorder=0);axd.text(yv+(1.5 if ha_=='right' else 0),len(cats)-0.22,t,fontsize=6,color='#B30751',ha=ha_,va='bottom')
    axd.axvline(yv,color='#B30751',lw=0.7,ls=(0,(4,2)),zorder=0);axd.text(yv,len(cats)-0.22,t,fontsize=6,color='#B30751',ha='center',va='bottom')
for s_ in ['top','right','left']: axd.spines[s_].set_visible(False)
axd.tick_params(axis='y',length=0);axd.set_xlabel('Year in which the scenario reaches net zero, as stated in the paper (dashed lines: national net-zero target years)',fontsize=7.6)
fig.text(0.02,0.215,'d',fontsize=11,fontweight='bold')
save(fig,'Fig3_target_world')
