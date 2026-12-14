from common import *
from matplotlib.patches import Wedge, Rectangle
P,Y,S=load(); W=world()
VMAX=np.log10(2600); NORM=mpl.colors.Normalize(0,VMAX)
def pie(ax,cx,cy,sh,cols,r):
    t=sum(sh); st=90.
    if t<=0: return
    for s,c in zip(sh,cols):
        if s<=0: continue
        a=360*s/t; ax.add_patch(Wedge((cx,cy),r,st-a,st,facecolor=c,edgecolor='white',linewidth=0.5,zorder=5)); st-=a
def draw(ax,df,piecols,cols,names,letter):
    cnt=df[~df.iso3.isin(AGG)&df.iso3.notna()].groupby('iso3').size().rename('count').reset_index()
    w=W.merge(cnt,left_on='ISO_A3',right_on='iso3',how='left')
    w['lg']=np.log10(w['count'].fillna(0)+1)
    w[w['count'].notna()].plot(ax=ax,column='lg',cmap=CMAP,norm=NORM,edgecolor='white',linewidth=0.2)
    w[w['count'].isna()].plot(ax=ax,color='#F2F2F2',edgecolor='white',linewidth=0.2)
    ax.set_xlim(-180,180);ax.set_ylim(-60,90);ax.set_aspect('equal')
    lt=list(range(-180,181,60));la=list(range(-60,91,30))
    for x in lt: ax.axvline(x,color=GREY_NEUTRAL,lw=0.25,alpha=0.4,zorder=1)
    for y in la: ax.axhline(y,color=GREY_NEUTRAL,lw=0.25,alpha=0.4,zorder=1)
    ax.set_xticks(lt);ax.set_yticks(la)
    ax.set_xticklabels([f"{abs(t)}°{'E' if t>0 else ('W' if t<0 else '')}" for t in lt],fontsize=7)
    ax.set_yticklabels([f"{abs(t)}°{'N' if t>0 else ('S' if t<0 else '')}" for t in la],fontsize=7)
    ax.xaxis.tick_top();ax.tick_params(axis='x',pad=1,length=2,color=GREY_NEUTRAL);ax.tick_params(axis='y',pad=1,length=2,color=GREY_NEUTRAL)
    for sp in ax.spines.values(): sp.set_linewidth(0.4);sp.set_edgecolor(GREY_NEUTRAL)
    top=cnt.sort_values('count',ascending=False).head(10)
    for _,r in top.iterrows():
        row=W[W['ISO_A3']==r['iso3']]
        if not len(row): continue
        c=row.geometry.representative_point().iloc[0]
        d=df[df.iso3==r['iso3']]
        rad=4+5*np.sqrt(r['count']/top['count'].max())
        pie(ax,c.x,c.y,[d[k].sum() for k in piecols],cols,rad)
    g=df[df.iso3=='GLOBAL']
    pie(ax,-133,-49,[g[k].sum() for k in piecols],cols,9.5)
    ax.text(-133,-38,f"Global\n(n = {len(g)})",ha='center',va='bottom',fontsize=7,fontweight='bold',path_effects=[pe.withStroke(linewidth=1.2,foreground='white')])
    for i,n in enumerate(names):
        ax.add_patch(Rectangle((-175,8-i*8),5,4.5,facecolor=cols[i],edgecolor='white',lw=0.3,zorder=4))
        ax.text(-168,10.2-i*8,n,fontsize=7,va='center',fontweight='bold',zorder=4)
    ax.set_ylabel('');ax.set_xlabel('')
    plabel(ax,letter,x=-0.075,y=1.0)
    return cnt
def marg(fig,ax,df):
    d=df.dropna(subset=['lat','lon']);lat=(d.lat//5*5).value_counts().sort_index();lon=(d.lon//5*5).value_counts().sort_index()
    from scipy.ndimage import gaussian_filter1d as gf
    la=np.arange(-60,90,5);lo=np.arange(-180,180,5);vla=gf(lat.reindex(la).fillna(0).values.astype(float),0.8);vlo=gf(lon.reindex(lo).fillna(0).values.astype(float),0.8)
    b=ax.get_position()
    a1=fig.add_axes([b.x1+0.004,b.y0,0.095,b.height]);a1.fill_betweenx(la+2.5,0,vla,color='#41B6C4',alpha=0.85,lw=0);a1.plot(vla,la+2.5,color='#225EA8',lw=0.7)
    a1.set_ylim(-60,90);a1.set_xlim(0,None);a1.tick_params(axis='y',left=False,labelleft=False);a1.tick_params(axis='x',labelsize=7,pad=1,length=2);a1.set_xlabel('Studies\nby latitude',fontsize=7.5)
    for s in ['top','right']: a1.spines[s].set_visible(False)
    a2=fig.add_axes([b.x0,b.y0-0.075,b.width,0.07]);a2.fill_between(lo+2.5,0,vlo,color='#41B6C4',alpha=0.85,lw=0);a2.plot(lo+2.5,vlo,color='#225EA8',lw=0.7)
    a2.set_xlim(-180,180);a2.set_ylim(vlo.max()*1.05,0);a2.set_yticks([500]);a2.tick_params(axis='x',bottom=False,labelbottom=False);a2.tick_params(axis='y',labelsize=7,pad=1,length=2);a2.set_ylabel('Studies by\nlongitude',fontsize=7.5)
    for s in ['top','right','bottom']: a2.spines[s].set_visible(False)
fig=plt.figure(figsize=mm_to_in(183,215))
gs=fig.add_gridspec(3,1,height_ratios=[1,0.38,0.36],hspace=0.36,left=0.08,right=0.87,top=0.97,bottom=0.05)
Y['own_only']=~Y['std']
axa=fig.add_subplot(gs[0]);ca=draw(axa,Y,['g_SSP','g_RCP','g_SRES','own_only'],PINK,['SSP','RCP','SRES','Study-specific'],'a');marg(fig,axa,Y)
ci=axa.inset_axes([0.56,0.055,0.30,0.022]);sm=mpl.cm.ScalarMappable(cmap=CMAP,norm=NORM);sm.set_array([])
c=fig.colorbar(sm,cax=ci,orientation='horizontal',ticks=[0,1,2,3]);c.ax.set_xticklabels(['1','10','100','1000'],fontsize=7);c.ax.set_title('Studies per country',fontsize=7.5,pad=2);c.outline.set_linewidth(0.4)
KS=['g_SRES','g_RCP','g_SSP','own_only'];KC=['#7FCDBB','#1D91C0','#54278F','#C9C9C9'];KL=['SRES','RCP','SSP','Study-specific']
yy=np.arange(2005,2026)
def series(d):
    T=d[(d.year>=2004)&(d.year<=2025)];st=[]
    for k in KS:
        v=T.groupby('year')[k].sum().reindex(np.arange(2004,2026)).fillna(0);st.append(v.rolling(3,center=True,min_periods=1).mean().reindex(yy).values)
    return st
# b: all papers
axb=fig.add_subplot(gs[1]);axb.stackplot(yy,*series(Y),colors=KC,labels=KL,edgecolor='white',linewidth=0.4)
axb.set_xlim(2005,2025);axb.set_xticks([2005,2010,2015,2020,2025]);axb.set_xlabel('Publication year',fontsize=8.5);axb.set_ylabel('Studies per year',fontsize=8.5);axb.legend(loc='upper left',fontsize=7.5)
for s_ in ['top','right']: axb.spines[s_].set_visible(False)
plabel(axb,'b',x=-0.075)
# c: the ten countries with most studies
names=dict(zip(W['ISO_A3'],W['NAME']));names.update({'USA':'United States','GBR':'United Kingdom','KOR':'South Korea'})
top=ca.sort_values('count',ascending=False).head(10)
places=[(names.get(i,i),Y[Y.iso3==i]) for i in top.iso3]
sg=gs[2].subgridspec(2,5,wspace=0.14,hspace=0.5)
for q,(nm,d) in enumerate(places):
    ax=fig.add_subplot(sg[q//5,q%5]);ax.stackplot(yy,*series(d),colors=KC,edgecolor='white',linewidth=0.25)
    ax.set_xlim(2005,2025);ax.set_ylim(0,None);ax.set_yticks([]);ax.set_xticks([2005,2015,2025]);ax.set_xticklabels(['2005','2015','2025'] if q//5==1 else [],fontsize=6.3);[t.set_ha(h) for t,h in zip(ax.get_xticklabels(),['left','center','right'])];ax.tick_params(length=2,pad=1)
    for s_ in ['top','right','left']: ax.spines[s_].set_visible(False)
    ax.set_title(nm,fontsize=7.3,fontweight='bold',loc='left',pad=2);ax.text(0.03,0.95,f'n = {len(d)}',transform=ax.transAxes,fontsize=6.8,va='top',color='#444')
    if q==0: plabel(ax,'c',x=-0.375,y=1.15)
save(fig,'Fig1_spatiotemporal')
