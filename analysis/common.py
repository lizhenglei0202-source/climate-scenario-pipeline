import sys,re,json
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as pe
import os
os.makedirs('figures',exist_ok=True)
from figure_style import apply_nature_style, mm_to_in, WIDTH_MM, TEXT, GREY_NEUTRAL
apply_nature_style()
mpl.rcParams.update({'font.size':8,'axes.labelsize':8.5,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7})
GBP=[(0.00,'#C7E9B4'),(0.25,'#7FCDBB'),(0.50,'#41B6C4'),(0.70,'#1D91C0'),(0.85,'#225EA8'),(1.00,'#54278F')]
CMAP=LinearSegmentedColormap.from_list('gbp',GBP)
PINK=['#B30751','#E879A0','#F8BBD0','#9E9E9E']
# ramp colours for categories (green-teal-blue-purple)
C5=['#C7E9B4','#7FCDBB','#41B6C4','#225EA8','#54278F']
def plabel(ax,l,x=-0.12,y=1.02,fs=11):
    ax.text(x,y,l,transform=ax.transAxes,fontsize=fs,fontweight='bold',ha='left',va='bottom',color=TEXT)
FS=1.22
def save(fig,name):
    for t in fig.findobj(mpl.text.Text): t.set_fontsize(t.get_fontsize()*FS)
    fig.savefig(f'figures/{name}.png',dpi=300,bbox_inches='tight',facecolor='white')
    fig.savefig(f'figures/{name}.svg',bbox_inches='tight',facecolor='white')
    plt.close(fig);print('wrote',name)
def load():
    P=pd.read_pickle('work/P.pkl');S=pd.read_pickle('work/S.pkl')
    P.loc[(P.iso3=='OTHER')&P.location.str.contains(r'\bUSA\b|U\.S\.',na=False),'iso3']='USA'
    P.loc[(P.iso3=='OTHER')&P.location.str.contains(r'Korean Peninsula',na=False),'iso3']='KOR'
    P.loc[(P.iso3=='OTHER')&P.location.str.contains(r'T[uü]rkiye',na=False),'iso3']='TUR'
    Y=P[P.verdict.isin(['yes','borderline'])].copy()
    for g in ['SSP','RCP','SRES']: Y['g_'+g]=Y.gens.str.split(';').apply(lambda x:g in x)
    Y['std']=Y.g_SSP|Y.g_RCP|Y.g_SRES|Y.gens.str.contains('IS92')
    for l in ['1.9','2.6','3.4','4.5','6.0','7.0','8.5']: Y['l_'+l]=Y.levels.str.split(';').apply(lambda x:l in x)
    Y['rcpssp']=Y.g_SSP|Y.g_RCP
    return P,Y,S
AGG={'GLOBAL','OTHER','EUR','ASIA','AFR','NAM','SAM','SEA','CAR','PAC','ANT','ARC','MEA','CAM','NEU'}
def world():
    import geopandas as gpd
    w=gpd.read_file('data/ne_110m_countries.gpkg')
    w.loc[w['NAME']=='France','ISO_A3']='FRA';w.loc[w['NAME']=='Norway','ISO_A3']='NOR'
    return w[(w['ISO_A3']!='-99')&(w['NAME']!='Antarctica')]
