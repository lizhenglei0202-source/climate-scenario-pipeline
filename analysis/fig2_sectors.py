from common import *
from sectors import SEC,EMIT
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch, Rectangle
from scipy.stats import gaussian_kde
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key')
names=[n for n,_ in SEC];IMP=[n for n in names if n not in EMIT];order=EMIT+IMP
S['typ']=np.where(S.gen.isin(['SSP','RCP','SRES']),S.gen,'Study-specific')
DOM=[('impact','Impact'),('adaptation','Adaptation'),('land_use','Land use'),('mitigation','Mitigation'),('other','Other')]
DC={'Impact':'#41B6C4','Adaptation':'#7FCDBB','Land use':'#C7E9B4','Mitigation':'#54278F','Other':'#BDBDBD'}
TC={'SSP':'#54278F','RCP':'#1D91C0','SRES':'#7FCDBB','Study-specific':'#C9C9C9'}
SECS=order+['Not sector-specific']
# flows
f1={};f2={}
tshare=S.groupby('key').typ.value_counts(normalize=True).unstack(fill_value=0)
for r in Y.itertuples():
    ds=[l for d,l in DOM if d in r.domain.split(';')] or ['Other'];ss=[s for s in r.sectors.split(';') if s] or ['Not sector-specific']
    w=1/(len(ds)*len(ss))
    for d in ds:
        for s in ss: f1[(d,s)]=f1.get((d,s),0)+w
    if r.key in tshare.index:
        for t,v in tshare.loc[r.key].items():
            if v>0:
                for s in ss: f2[(s,t)]=f2.get((s,t),0)+v/len(ss)
fig=plt.figure(figsize=mm_to_in(183,215));gs=fig.add_gridspec(2,2,height_ratios=[1.15,1],hspace=0.20,wspace=0.06,left=0.22,right=0.97,top=0.985,bottom=0.085)
ax=fig.add_axes([0.02,gs[0,0].get_position(fig).y0,0.95,gs[0,0].get_position(fig).height]);ax.axis('off')
cols=[[l for _,l in DOM],SECS,list(TC)];X=[0,1,2];BW=0.035;GAP=0.012
tot=len(Y)
def layout(nodes,size,gap):
    T=sum(size[n] for n in nodes);sc=(1-gap*(len(nodes)-1))/T;y=1;pos={}
    for n in nodes: h=size[n]*sc;pos[n]=(y-h,y);y-=h+gap
    return pos,sc
s1={n:sum(v for (a,b),v in f1.items() if a==n) for n in cols[0]}
s2={n:sum(v for (a,b),v in f1.items() if b==n) for n in cols[1]}
s3={n:sum(v for (a,b),v in f2.items() if b==n) for n in cols[2]}
p1,c1=layout(cols[0],s1,0.03);p2,c2=layout(cols[1],s2,0.02);p3,c3=layout(cols[2],s3,0.03)
n1={l:int(Y.domain.str.split(';').apply(lambda x:d in x).sum()) for d,l in DOM};n1['Other']=int((~Y.domain.str.contains('impact|adaptation|land_use|mitigation')).sum())
n2={n:int(Y.sectors.str.split(';').apply(lambda x:n in x).sum()) for n in order};n2['Not sector-specific']=int((Y.sectors=='').sum())
def ribbon(x0,y0a,y0b,x1,y1a,y1b,c):
    xm=(x0+x1)/2
    v=[(x0,y0b),(xm,y0b),(xm,y1b),(x1,y1b),(x1,y1a),(xm,y1a),(xm,y0a),(x0,y0a),(x0,y0b)]
    cd=[MP.MOVETO,MP.CURVE4,MP.CURVE4,MP.CURVE4,MP.LINETO,MP.CURVE4,MP.CURVE4,MP.CURVE4,MP.CLOSEPOLY]
    ax.add_patch(PathPatch(MP(v,cd),facecolor=c,alpha=0.42,lw=0))
def draw(flows,pa,ca,pb,cb,xa,xb,colmap,by):
    oa={n:pa[n][1] for n in pa};ob={n:pb[n][1] for n in pb}
    for a in pa:
        for b in pb:
            v=flows.get((a,b),0)
            if v<=0: continue
            ha=v*ca;hb=v*cb
            ribbon(xa+BW,oa[a]-ha,oa[a],xb,ob[b]-hb,ob[b],colmap[a] if by==0 else colmap[b]);oa[a]-=ha;ob[b]-=hb
draw(f1,p1,c1,p2,c2,0,1,DC,0);draw(f2,p2,c2,p3,c3,1,2,TC,1)
for n,(a,b) in p1.items():
    ax.add_patch(Rectangle((0,a),BW,b-a,color=DC[n]));ax.text(-0.015,(a+b)/2,f'{n}\n{n1[n]}',ha='right',va='center',fontsize=8,fontweight='bold')
for n,(a,b) in p2.items():
    ax.add_patch(Rectangle((1,a),BW,b-a,color='#225EA8' if n in EMIT else ('#9E9E9E' if n=='Not sector-specific' else '#41B6C4')))
    kw=dict(va='center',fontsize=7.2,fontweight='bold',path_effects=[pe.withStroke(linewidth=2,foreground='white')])
    if b-a<0.035:
        i_=cols[1].index(n)
        if i_%2==0: ax.text(1-0.015,(a+b)/2,f'{n}  {n2[n]}',ha='right',**kw)
        else: ax.text(1+BW+0.015,(a+b)/2,f'{n}  {n2[n]}',ha='left',**kw)
    else: ax.text(1+BW/2,(a+b)/2,f'{n}  {n2[n]}',ha='center',**kw)
for n,(a,b) in p3.items():
    ax.add_patch(Rectangle((2,a),BW,b-a,color=TC[n]));ax.text(2+BW+0.015,(a+b)/2,f'{n}\n{100*s3[n]/sum(s3.values()):.0f}%',ha='left',va='center',fontsize=8,fontweight='bold')
for x,t in zip([0,1,2],['Type of study','Sector','Scenario family']): ax.text(x+BW/2,1.025,t,ha='center',fontsize=9,fontweight='bold')
ax.set_xlim(-0.29,2.37);ax.set_ylim(-0.01,1.06);fig.text(0.02,0.985,'a',fontsize=11,fontweight='bold',va='top')
# b heat table sector x forcing level, c ridges on the same rows
ax=fig.add_subplot(gs[1,0]);LV=['1.9','2.6','4.5','6.0','7.0','8.5']
yy=np.arange(len(order))[::-1];mat=[]
for y,n in zip(yy,order):
    d=Y[Y.sectors.str.split(';').apply(lambda x:n in x)];R_=d[d.rcpssp];row=[]
    for j,l in enumerate(LV+['own']):
        v=100*(R_['l_'+l].mean() if l!='own' else (~d['std']).mean());xj=j+(0.3 if l=='own' else 0)
        ax.add_patch(Rectangle((xj-0.47,y-0.44),0.94,0.88,facecolor=CMAP(float(min(1.0,v/90))) if l!='own' else mpl.cm.Greys(0.12+v/110),edgecolor='none'))
        ax.text(xj,y,f'{v:.0f}',ha='center',va='center',fontsize=6.6,color='white' if (v>45 and l!='own') else TEXT);row.append(round(v,1))
    mat.append(row)
ax.set_xticks(list(range(6))+[6.3]);ax.set_xticklabels(LV+['Study-\nspecific\nonly'],fontsize=7.3);ax.xaxis.tick_top();ax.set_yticks(yy);ax.set_yticklabels([f'{n}' for n in order],fontsize=7.6)
ax.set_xlim(-0.5,6.8);ax.set_ylim(-0.6,len(order)-0.15);ax.axhline(len(IMP)-0.5,color='#666',lw=0.6)
ax.set_xlabel('Radiative forcing in 2100 named by the scenario (W m$^{-2}$)',fontsize=7.2);ax.xaxis.set_label_position('top')
bb=ax.get_position();cx=fig.add_axes([bb.x0+0.01,bb.y0-0.022,bb.width*0.62,0.008]);cb=fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(0,90),cmap=CMAP),cax=cx,orientation='horizontal');cb.set_ticks([0,30,60,90]);cb.ax.tick_params(labelsize=6.5,length=2);cb.outline.set_linewidth(0.4);cb.set_label('% of the sector\'s studies that use RCPs or SSPs',fontsize=6.8,labelpad=1)
fig.text(bb.x0+bb.width*0.93,bb.y0-0.012,'% of all studies\nin the sector',fontsize=6.3,ha='center',va='top',color='#555')
for s_ in ax.spines.values(): s_.set_visible(False)
ax.tick_params(length=0);fig.text(0.02,ax.get_position().y1+0.045,'b',fontsize=11,fontweight='bold',va='top')
ax=fig.add_subplot(gs[1,1]);xs=np.linspace(2020,2105,300)
SMK={'Power':[2030,2040,2045],'Heating and buildings':[2030,2050],'Industry':[2030,2035,2050],'Road transport':[2030,2035,2050],'Shipping and aviation':[2030,2040,2050],'Livestock':[2030,2050]}
for y,n in zip(yy,order):
    d=Y[Y.sectors.str.split(';').apply(lambda x:n in x)];e=d.end.dropna();e=e[(e>=2020)].clip(upper=2100)
    k=gaussian_kde(e,bw_method=0.12)(xs);k=k/k.max()*1.25;y0=y-0.38
    ax.fill_between(xs,y0,y0+k,color='#41B6C4',alpha=0.85,lw=0,zorder=20-y);ax.plot(xs,y0+k,color='white',lw=0.8,zorder=20-y)
    for m in SMK.get(n,[]): ax.plot(m,y0-0.02,marker='^',color='#B30751',ms=4,zorder=40,mec='white',mew=0.3,clip_on=False)
    ax.text(2107,y-0.05,f'{100*(e<=2050).mean():.0f}%',fontsize=6.8,va='center')
ax.set_yticks([]);ax.set_xlim(2020,2114);ax.set_ylim(-0.6,len(order)-0.15);ax.set_xticks([2030,2050,2070,2100]);ax.set_xlabel('Last simulated year\n▲ milestone year in international sector roadmaps',fontsize=7.2)
ax.axvline(2050,color='#888',lw=0.5,ls=':',zorder=0);ax.text(2108,len(order)-0.3,'Stop by\n2050',fontsize=6.6,ha='center',va='bottom')
for s_ in ['top','right','left']: ax.spines[s_].set_visible(False)
fig.text(ax.get_position().x0-0.012,ax.get_position().y1+0.045,'c',fontsize=11,fontweight='bold',va='top')
save(fig,'Fig2_sectors');print(s1,s3);print(pd.DataFrame(mat,index=order,columns=LV+['own']))
