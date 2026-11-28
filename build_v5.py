"""Reproduce v0.5 from archived annotation tables. No network or model inference needed."""
import build as b
import build_v4 as v4
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
import matplotlib.patheffects as pe

RAW,OUT,FIG=b.RAW,b.OUT,b.FIG
CATS=['B','W','M','S','C']
COLORS={'C':'#C7DCE8','B':'#284B70','W':'#619584','M':'#E5AC45','S':'#B96E63'}
LABELS={'C':'No visible hair','B':'Beard','W':'Side-whiskers','M':'Moustache only','S':'Stubble'}
INK='#22384B'; COMP='#202D36'

def make_data():
    old=v4.make_data(); p=b.pilot()
    new=pd.read_csv(RAW/'manuscript_new_annotations.csv')
    new['subject_key']=new.subject.map(b.normalize); new['style_v3']=new['style'];new['verification']='Image or description checked'
    assert set(p.subject_key).isdisjoint(new.subject_key)
    assert new.subject_key.is_unique and new.id.is_unique
    pp=pd.concat([p[['id','year','subject','subject_key','style_v3','verification']],new[['id','year','subject','subject_key','style_v3','verification']]],ignore_index=True)
    assert len(pp)==200 and pp.subject_key.is_unique and pp.id.is_unique
    pp.to_csv(OUT/'portrait_included_v5.csv',index=False)
    coin=pd.read_csv(RAW/'roman_coin_montage_annotations.csv')
    assert len(coin)==91 and coin.id.is_unique and coin.subject.is_unique
    assert len(coin[coin.included])==70 and set(coin.loc[coin.included,'style'])<=set(CATS)
    rows=[]
    def add(src,start,end,g,col,unit,checked=None):
        if g.empty:return
        c=g[col].value_counts(); n=len(g);assert set(c.index)<=set(CATS)
        rows.append(dict(source=src,start=start,end_exclusive=end,n=n,unit=unit,n_source_checked=checked,**{k+'_count':int(c.get(k,0)) for k in CATS},**{k+'_pct':100*c.get(k,0)/n for k in CATS}))
    edges=[-50,0,50,100,150,200,250,300,350,400,500]
    for a,z in zip(edges,edges[1:]):
        g=coin[coin.included & coin.year_midpoint.ge(a)&coin.year_midpoint.lt(z)]
        add('Roman coin montage',a,z,g,'style','Named imperial figure, one montage coin each',len(g))
    edges=[760,900,1000,1100,1200,1300,1350,1400,1450,1500,*range(1525,1801,25),1820,1842]
    for a,z in zip(edges,edges[1:]):
        g=pp[pp.year.ge(a)&pp.year.lt(z)]
        add('Portrait pilot',a,z,g,'style_v3','Distinct named sitters / unidentified works',int(g.verification.eq('Image or description checked').sum()))
    for src in ['Early coin type pilot','Illustrated London News','German football sticker pilot','YouGov']:
        for _,r in old[(old.source==src)&old.plotted].iterrows():
            d={k:r[k] for k in ['source','start','end_exclusive','n','unit','n_source_checked']+[k+s for k in CATS for s in ['_count','_pct']]}
            if src=='YouGov':
                # Retain survey residual in raw data; conditional composition of five identified categories only.
                denom=sum(d[k+'_pct'] for k in CATS);d['survey_residual_pct']=100-denom
                for k in CATS:d[k+'_pct']*=100/denom
            rows.append(d)
    df=pd.DataFrame(rows).sort_values(['start','source']).reset_index(drop=True)
    df['display_start']=df.start.astype(float);df['display_end']=df.end_exclusive.astype(float)
    wave=df.source.isin(['German football sticker pilot','YouGov']);df.loc[wave,'display_start']=df.loc[wave,'start']-2;df.loc[wave,'display_end']=df.loc[wave,'start']+2
    df['main_stack']=~df.source.eq('YouGov')&~(df.source.eq('German football sticker pilot')&df.start.eq(1970))
    df.loc[df.source.eq('German football sticker pilot')&df.start.eq(1974),'display_start']=1973
    assert np.allclose(df[[k+'_pct' for k in CATS]].sum(axis=1),100)
    assert df[df.source.eq('Portrait pilot')].n.sum()==200
    assert df[df.source.eq('Roman coin montage')].n.sum()==70
    assert df[df.source.eq('German football sticker pilot')].n.sum()==200
    assert df[df.source.eq('Illustrated London News')].n.sum()==24808
    df.to_csv(OUT/'figure_bins_v5.csv',index=False,float_format='%.8f')
    # Independent measurements never enter the same style-count denominator.
    rip=old[old.source.eq('RIPD')&old.n.gt(0)].copy();rip['year']=(rip.start+rip.end_exclusive)/2;rip['any_hair_pct']=rip.A_pct
    yg=pd.read_csv(RAW/'yougov.csv').rename(columns={'any_facial_hair_pct':'any_hair_pct'});yg['source']='YouGov';yg['n']=yg.male_n_unweighted
    comp=pd.concat([rip[['source','start','end_exclusive','year','n','any_hair_pct']],yg[['source','year','n','any_hair_pct']]],ignore_index=True)
    comp.to_csv(OUT/'independent_any_hair_v5.csv',index=False,float_format='%.8f')
    return df,comp

def setup():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','axes.facecolor':'white','text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'savefig.facecolor':'white'})

def axes(ax,lim,ticks):
    ax.set_xlim(*lim);ax.set_ylim(0,100);ax.set_xticks(ticks,[f'{abs(t)} BCE' if t<0 else ('1 CE' if t==0 else str(t)) for t in ticks]);ax.set_yticks([0,25,50,75,100]);ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.tick_params(axis='both',length=0,pad=7,labelsize=10);ax.set_axisbelow(True);ax.grid(axis='y',color='#E4EAF0',lw=.65);ax.grid(axis='x',color='#EFF2F4',lw=.55)

def draw(ax,df):
    for _,r in df.iterrows():
        x,w=r.display_start,r.display_end-r.display_start;z=0
        for k in CATS:
            value=r[k+'_pct']
            if value>0:ax.bar(x,value,width=w,bottom=z,align='edge',color=COLORS[k],edgecolor='none',linewidth=0,antialiased=False,zorder=3)
            z+=value

def source_band(ax,a,z,label,lim,fontsize=10):
    a,z=max(a,lim[0]),min(z,lim[1]);
    if z<=a:return
    tr=ax.get_xaxis_transform();ax.plot([a,z],[1.045,1.045],transform=tr,clip_on=False,color='#8295A3',lw=.8)
    ax.text((a+z)/2,1.079,label,transform=tr,ha='center',va='bottom',fontsize=fontsize,color=INK,clip_on=False)

def save(fig,name):
    for ext in ['png','svg','pdf']:fig.savefig(FIG/f'{name}.{ext}',dpi=300,metadata={'Creator':'facial-hair-history v0.5'})
    plt.close(fig)

def legend(fig,x=.075,y=.905,comparison=False):
    hs=[Patch(facecolor=COLORS[k],edgecolor='none',label=LABELS[k]) for k in ['C','W','M','B','S']]
    if comparison:
        hs += [Line2D([0],[0],marker='o',markersize=4,color=COMP,linestyle='none',label='Roman sculpture: any hair'),Line2D([0],[0],marker='D',markersize=5,color=COMP,linestyle='none',label='YouGov: any hair')]
    fig.legend(handles=hs,loc='upper left',bbox_to_anchor=(x,y),ncol=len(hs),frameon=False,fontsize=10.2,handlelength=1.6,columnspacing=1.35,borderaxespad=0)

def main_plot(df,comp):
    setup();fig,axs=plt.subplots(3,1,figsize=(16,9.3));fig.subplots_adjust(left=.067,right=.976,bottom=.085,top=.806,hspace=.49)
    fig.text(.067,.963,'Men’s facial hair in Western Europe, 50 BCE–2023',fontsize=26,fontweight='bold',va='top')
    legend(fig,.067,.902,True)
    limits=[(-75,625),(625,1325),(1325,2025)]
    bands=[(-50,500,'Roman imperial coins'),(600,760,'Saxon coins'),(760,1842,'Portrait pilot'),(1842,1973,'ILN'),(1973,2024,'Football')]
    for i,(ax,lim) in enumerate(zip(axs,limits)):
        ticks=list(range(int(np.ceil(lim[0]/100)*100),lim[1],100));ticks=[lim[0]]+ticks+[lim[1]]
        # Row endpoints close to century ticks; show endpoints only when they are at least 45 years away.
        ticks=[t for t in ticks if t in lim or (t-lim[0]>=45 and lim[1]-t>=45)]
        axes(ax,lim,ticks);draw(ax,df[df.main_stack])
        for a,z,label in bands:
            if i==0 and label=='Saxon coins':
                source_band(ax,a,z,'Saxon',lim,fontsize=8)
            else:source_band(ax,a,z,label,lim,fontsize=8.5 if label in {'Saxon coins','Football'} else 10)
        if i==0:
            r=comp[comp.source.eq('RIPD')];ax.scatter(r.year,r.any_hair_pct,marker='o',s=24,color=COMP,edgecolor='white',linewidth=.9,zorder=5,clip_on=False)
        if i==2:
            r=comp[comp.source.eq('YouGov')];ax.scatter(r.year,r.any_hair_pct,marker='D',s=33,color=COMP,edgecolor='white',linewidth=.8,zorder=6,clip_on=False)
    fig.text(.067,.025,'Share of each source sample  |  Equal chronological scale across all three rows',fontsize=10,color='#536B7A')
    save(fig,'facial_hair_history_v5')

def modern_plot(df):
    setup();fig,axs=plt.subplots(2,1,figsize=(13,6.2),sharex=True);fig.subplots_adjust(left=.078,right=.975,top=.735,bottom=.13,hspace=.46)
    fig.text(.078,.955,'Facial hair since 1970',fontsize=24,fontweight='bold',va='top');legend(fig,.078,.86)
    for ax,src,label in zip(axs,['German football sticker pilot','YouGov'],['German football portraits','YouGov · Great Britain']):
        axes(ax,(1968,2025),list(range(1970,2025,5)));q=df[df.source.eq(src)].copy();q['display_start']=q.start-2;q['display_end']=q.start+2;draw(ax,q);ax.text(0,1.12,label,transform=ax.transAxes,fontsize=11,fontweight='semibold',ha='left',va='bottom');ax.tick_params(axis='x',labelbottom=True)
    save(fig,'modern_detail_v5')

if __name__=='__main__':
    d,c=make_data();main_plot(d,c);modern_plot(d);print(d.groupby('source').agg(bins=('start','size'),n=('n','sum')).to_string());print('Built v0.5. All plotted compositions sum to 100%.')
