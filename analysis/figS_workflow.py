# Workflow chart: two independent readings, debate on disagreements, human decision and validation (square boxes)
from common import *
from matplotlib.patches import Rectangle, FancyArrowPatch
fig=plt.figure(figsize=mm_to_in(183,112));ax=fig.add_axes([0.01,0.01,0.98,0.98]);ax.set_xlim(0,183);ax.set_ylim(0,112);ax.axis('off')
B='#1D91C0';P='#54278F';G='#7FCDBB';O='#B30751';GR='#666666'
def box(x,y,w,h,title,lines,ec=B,fc='white',tc=None,fs=6.4):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor=ec,linewidth=1.1,zorder=2))
    ax.text(x+w/2,y+h-2.2,title,ha='center',va='top',fontsize=fs+0.9,fontweight='bold',color=tc or ec,zorder=3)
    ax.text(x+w/2,y+h-7.4,lines,ha='center',va='top',fontsize=fs,color='#222',zorder=3,linespacing=1.25)
def arr(x0,y0,x1,y1,c=GR,ls='-'):
    ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=7,lw=0.9,color=c,linestyle=ls,zorder=1,shrinkA=0,shrinkB=0))
# row 1
box(2,78,34,30,'Papers','39967 papers\n2000–2025\nfull text of each paper',ec=GR)
box(44,92,50,16,'Reading 1','Claude, same instruction sheet',ec=B)
box(44,70,50,16,'Reading 2','GPT, same instruction sheet',ec=P)
ax.plot([40,98],[89,89],color=O,lw=1.2,ls=(0,(4,2)),zorder=4);ax.text(69,89.4,'no exchange: neither model sees the record of the other',ha='center',va='bottom',fontsize=5.6,color=O,zorder=5,bbox=dict(facecolor='white',edgecolor='none',pad=0.6))
arr(36,96,44,100);arr(36,90,44,78)
box(102,92,34,16,'Program check','every quote is found\nin the text read',ec=B)
box(102,70,34,16,'Program check','every quote is found\nin the text read',ec=P)
arr(94,100,102,100,B);arr(94,78,102,78,P)
ax.text(119,89.2,'failed records return to the same model',ha='center',va='center',fontsize=5.4,color=GR,zorder=5,bbox=dict(facecolor='white',edgecolor='none',pad=0.6))
box(144,78,37,30,'Program comparison','verdict and scenario\nlist of the two records\ncompared paper by paper',ec=GR)
arr(136,100,144,97,B);arr(136,78,144,89,P)
# row 2
box(150,42,31,24,'Same result','24791 papers agree\n11052 set aside by both\nmodels at screening',ec=G,tc='#2A8C7A')
box(92,42,52,24,'Debate judged by three further models','4124 papers that differ, the two records\nshown without model names,\neach model rules alone',ec=B)
box(40,42,44,24,'Human decision','380 papers without a majority\nread and decided by two authors',ec=O)
arr(168,78,168,66,GR);arr(147,78,138,66,GR);arr(92,54,84,54,GR)
ax.text(170,72,'agree',ha='left',va='center',fontsize=5.6,color=GR);ax.text(142.5,67.5,'differ',ha='left',va='center',fontsize=5.6,color=GR)
ax.text(88,55.5,'no\nmajority',ha='center',va='bottom',fontsize=5.4,color=GR)
# row 3
box(40,10,141,18,'Final dataset','39967 papers with a verdict, 20398 scenario studies, 64214 scenarios, each with a sentence quoted from the paper',ec=GR,fs=6.6)
arr(165.5,42,165.5,28,GR);arr(118,42,118,28,GR);arr(62,42,62,28,GR)
ax.text(120,35,'majority: 3744 papers',ha='left',va='center',fontsize=5.6,color=GR)
box(2,10,32,56,'Human validation','300 papers in\nten strata\n\ntwo annotators read\nthe full text without\nseeing any model record\n\ndifferences settled\nby a third reader',ec='#2A8C7A',fc='#F3FAF8',fs=6.0)
arr(40,19,34,19,'#2A8C7A')
save(fig,'FigS1_workflow')
