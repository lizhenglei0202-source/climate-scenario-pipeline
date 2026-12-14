# Fig 4: where the evidence is thin
from common import *
from sectors import SEC,EMIT
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key');W=world()
NE=dict(zip(W['ISO_A3'],W['CONTINENT']));AG={'EUR':'Europe','NEU':'Europe','AFR':'Africa','ASIA':'Asia','SEA':'Asia','MEA':'Asia','NAM':'North America','CAM':'North America','CAR':'North America','SAM':'South America','PAC':'Oceania','ARC':'Polar','ANT':'Polar','GLOBAL':'Global'}
Y['cont']=Y.iso3.map(lambda x:AG.get(x) or NE.get(x))
C=Y[~Y.iso3.isin(AGG)&Y.iso3.notna()]
nd=pd.read_csv('data/ndgain_country_index.csv')[['ISO3','2024']].rename(columns={'ISO3':'iso3','2024':'nd_gain'}).dropna()   # official ND-GAIN country index, year 2024
d=nd.merge(C.groupby('iso3').size().rename('n').reset_index(),on='iso3',how='left').fillna({'n':0})
# 3 x 3 classes: papers (few / some / many) x ND-GAIN (low = most vulnerable)
d['pc']=pd.cut(d.n,[-1,20,100,1e9],labels=[0,1,2]).astype(int)
q=d.nd_gain.quantile([1/3,2/3]).values;d['vc']=np.where(d.nd_gain<q[0],2,np.where(d.nd_gain<q[1],1,0))   # 2 = most vulnerable
BIV=[['#E8E8E8','#ACE4E4','#5AC8C8'],['#DFB0D6','#A5ADD3','#5698B9'],['#BE64AC','#8C62AA','#3B4994']]   # [vulnerability][papers]
d['col']=[BIV[v][p] for v,p in zip(d.vc,d.pc)]
fig=plt.figure(figsize=mm_to_in(183,190))
axm=fig.add_axes([0.02,0.50,0.96,0.47]);w=W.merge(d,left_on='ISO_A3',right_on='iso3',how='left')
w[w.col.isna()].plot(ax=axm,color='#F6F6F6',edgecolor='white',linewidth=0.2);ww=w[w.col.notna()];ww.plot(ax=axm,color=ww.col.tolist(),edgecolor='white',linewidth=0.25)
axm.set_xlim(-170,180);axm.set_ylim(-58,86);axm.set_aspect('equal');axm.axis('off')
gap=d[(d.vc==2)&(d.pc==0)].sort_values('nd_gain')
names=dict(zip(W['ISO_A3'],W['NAME']))
for iso in ['AFG','COD','YEM','HTI','PNG','MDG','AGO','MMR','MLI']:
    r=W[W.ISO_A3==iso]
    if len(r) and iso in gap.iso3.values:
        p=r.geometry.representative_point().iloc[0];n=int(d[d.iso3==iso].n.iloc[0])
        axm.annotate(f'{names[iso]} {n}',(p.x,p.y),xytext=(0,0),textcoords='offset points',fontsize=6,ha='center',va='center',fontweight='bold',color='#5A1F52',path_effects=[pe.withStroke(linewidth=1.6,foreground='white')])
lg=fig.add_axes([0.075,0.545,0.12,0.12*183/190]);
for v in range(3):
    for p in range(3): lg.add_patch(mpl.patches.Rectangle((p,v),1,1,facecolor=BIV[v][p],edgecolor='white',lw=0.6))
lg.set_xlim(0,3);lg.set_ylim(0,3);lg.set_xticks([0.5,1.5,2.5]);lg.set_xticklabels(['≤20','21–\n100','>100'],fontsize=5.6);lg.set_yticks([0.5,1.5,2.5]);lg.set_yticklabels(['Low','Mid','High'],fontsize=6)
lg.set_xlabel('Studies →',fontsize=6.8,labelpad=1);lg.set_ylabel('Vulnerability →',fontsize=6.8,labelpad=1);lg.tick_params(length=0,pad=1)
for s_ in lg.spines.values(): s_.set_visible(False)
print('most vulnerable third: countries',(d.vc==2).sum(),'with <=20 papers',((d.vc==2)&(d.pc==0)).sum(),'papers share %.1f%%'%(100*d[d.vc==2].n.sum()/d.n.sum()),'| least vulnerable third papers share %.1f%%'%(100*d[d.vc==0].n.sum()/d.n.sum()))
fig.text(0.02,0.955,'a',fontsize=11,fontweight='bold')
# b scatter
ax=fig.add_axes([0.09,0.075,0.36,0.37]);dd=d[d.n>0]
ax.scatter(dd.n,dd.nd_gain,s=26,color=dd.col.tolist(),edgecolor='#555',linewidth=0.35,zorder=3)
lx=np.log10(dd.n);k=np.polyfit(lx,dd.nd_gain,1);xx=np.linspace(0,3.5,50);ax.plot(10**xx,np.polyval(k,xx),color='#444',lw=0.8,ls='--',zorder=2)
from scipy.stats import spearmanr
rho,pv=spearmanr(dd.n,dd.nd_gain);print('scatter rho',rho,pv,len(dd));ax.text(0.97,0.04,f'Spearman ρ = {rho:.2f}, p < 0.001\n{len(dd)} countries',transform=ax.transAxes,fontsize=6.8,va='bottom',ha='right')
for iso,off in [('CHN',(-4,6)),('USA',(-4,6)),('IND',(4,-9)),('BRA',(4,-9)),('IRN',(5,-3)),('ETH',(5,-3)),('TCD',(5,-3)),('AFG',(5,-2)),('COD',(5,-3)),('NOR',(5,2)),('BGD',(5,-3)),('PAK',(5,-3))]:
    r=dd[dd.iso3==iso]
    if len(r): ax.annotate(iso,(r.n.iloc[0],r.nd_gain.iloc[0]),xytext=off,textcoords='offset points',fontsize=6,ha='left' if off[0]>0 else 'right',color='#333',path_effects=[pe.withStroke(linewidth=1.3,foreground='white')])
ax.set_xscale('log');ax.set_xlim(0.8,5000);ax.set_xlabel('Studies per country');ax.set_ylabel('ND-GAIN index, 2024\n(lower = more vulnerable, less ready)')
for s_ in ax.spines.values(): s_.set_visible(True);s_.set_linewidth(0.6)
fig.text(0.02,0.455,'b',fontsize=11,fontweight='bold')
# c heat table: region x affected sector
IMP=['Water','Ecosystems and species','Crops','Forestry and land use','Air quality','Health','Power','Heating and buildings'];CO=['Africa','Asia','South America','North America','Europe','Oceania','Global']
ax=fig.add_axes([0.66,0.075,0.32,0.33]);T=pd.DataFrame(0.0,index=IMP,columns=CO)
for n in IMP: T.loc[n]=Y[Y.sectors.str.split(';').apply(lambda x:n in x)].cont.value_counts().reindex(CO).fillna(0)
tot=Y.cont.value_counts().reindex(CO);sh=100*T/tot
for i,n in enumerate(IMP):
    for j,c in enumerate(CO):
        v=sh.loc[n,c];xj=j+(0.25 if c=='Global' else 0);ax.add_patch(mpl.patches.Rectangle((xj+0.03,i+0.05),0.94,0.90,facecolor=CMAP(float(min(1,v/32))),edgecolor='none'))
        ax.text(xj+0.5,i+0.5,f'{v:.0f}',ha='center',va='center',fontsize=6.6,color='white' if v>17 else TEXT)
ax.set_xlim(0,len(CO)+0.25);ax.set_ylim(len(IMP),0);ax.set_yticks(np.arange(len(IMP))+0.5);ax.set_yticklabels(IMP,fontsize=7.2)
ax.set_xticks([j+0.5+(0.25 if c=='Global' else 0) for j,c in enumerate(CO)]);ax.set_xticklabels([f'{c}' for c in CO],fontsize=6.8,rotation=40,ha='left');ax.xaxis.tick_top();ax.tick_params(length=0)
for s_ in ax.spines.values(): s_.set_visible(False)
bb=ax.get_position();cx=fig.add_axes([bb.x0+0.04,bb.y0-0.022,bb.width*0.6,0.009]);cb=fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(0,32),cmap=CMAP),cax=cx,orientation='horizontal');cb.set_ticks([0,10,20,30]);cb.ax.tick_params(labelsize=6.5,length=2);cb.outline.set_linewidth(0.4);cb.set_label('% of the studies of the region that address the sector',fontsize=6.8,labelpad=1)
fig.text(0.47,0.455,'c',fontsize=11,fontweight='bold')
save(fig,'Fig4_gaps');print(sh.round(0).to_string());print(tot)
