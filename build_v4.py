"""Rebuild v0.4 from the v0.3 data and the new image annotation audits."""
import build as b
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

ROOT=b.ROOT; RAW=b.RAW; OUT=b.OUT; FIG=b.FIG
CATS=['C','W','M','B','S','A','O']
COLORS={**b.COLORS,'A':'#54616E','O':'#AAA3B2'}
LABELS={'C':'Clean / no visible hair','W':'Side-whiskers','M':'Moustache only','B':'Chin beard','S':'Stubble','A':'Any hair (RIPD binary)','O':'Other / survey residual'}

def make_data():
    rom=b.roman(); p=b.pilot(); old=b.make_rows(rom,p).copy()
    # Preserve the binary information in RIPD, rather than incorrectly classifying it as a beard.
    for suffix in ['_pct','_count']:
        old['A'+suffix]=np.where(old.source.eq('RIPD'),old['U'+suffix],0)
        old['O'+suffix]=np.where(old.source.eq('RIPD'),0,old['U'+suffix])
    old=old.drop(columns=['U_count','U_pct'])
    new=[]
    def add(source,start,end,group,label,unit):
        n=len(group); c=group['style'].value_counts(); assert n and set(c.index)<=set(CATS)
        new.append(dict(source=source,start=start,end_exclusive=end,n=n,unit=unit,plotted=True,display_label=label,**{k+'_count':int(c.get(k,0)) for k in CATS},**{k+'_pct':100*c.get(k,0)/n for k in CATS}))
    coin=pd.read_csv(RAW/'late_roman_coin_annotations.csv');assert len(coin)==19 and coin.catalogue_no.is_unique
    late=coin[coin.included_in_gap_series].copy();assert late.subject_catalogue.is_unique and len(late)==3
    add('Late Roman coin pilot',375,500,late,'375–499','Distinct catalogued male ruler portraits, coin obverses')
    sc=pd.read_csv(RAW/'early_medieval_coin_annotations.csv');assert len(sc)==44 and sc.specimen_no.is_unique
    for (a,z),g in sc[sc.included_in_type_summary].groupby(['date_start_approx','date_end_approx']):
        assert g.type_as_catalogued_or_group.is_unique
        add('Early coin type pilot',a,z,g,f'{a}–{z-1}','Distinct readable design types, not distinct identified men')
    pan=pd.read_csv(RAW/'panini_full_image_annotations.csv');assert pan.id.is_unique and len(pan)==221 and pan.included.sum()==200
    assert not pan.duplicated(['year','group_locator','position']).any()
    assert pan.included.eq(pan['style'].ne('X')).all()
    for yr,g in pan[pan.included].groupby('year'):
        add('German football sticker pilot',yr,yr+1,g,str(yr),'Visible player portraits in original album scans or team card sheets')
    df=pd.concat([old,pd.DataFrame(new)],ignore_index=True)
    assert np.allclose(df.loc[df.plotted,[k+'_pct' for k in CATS]].sum(axis=1),100)
    df.to_csv(OUT/'figure_bins_v4.csv',index=False,float_format='%.8f')
    audit=pan.groupby('year').agg(n_candidates=('id','size'),n_included=('included','sum')).reset_index()
    audit['n_uncertain']=audit.n_candidates-audit.n_included
    audit.to_csv(OUT/'panini_wave_audit.csv',index=False)
    return df

def plot(df):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','axes.facecolor':'white','text.color':'#1C2C3B','axes.labelcolor':'#1C2C3B','xtick.color':'#334554','ytick.color':'#334554','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(15.3,10.0)); main=fig.add_gridspec(3,1,left=.062,right=.972,bottom=.11,top=.82,hspace=.57)
    top=main[0].subgridspec(1,3,width_ratios=[4.2,2.6,4.4],wspace=.18)
    bot=main[2].subgridspec(1,3,width_ratios=[5.6,4.5,1.8],wspace=.17)
    ax0,axc,axm=[fig.add_subplot(top[0,i]) for i in range(3)]
    axp=fig.add_subplot(main[1]); axi,axf,axy=[fig.add_subplot(bot[0,i]) for i in range(3)]
    fig.text(.062,.956,'Men’s facial hair in Western Europe, 25 BCE–2023',fontsize=25,fontweight='bold',ha='left',va='top')
    handles=[Patch(facecolor=COLORS[k],edgecolor='none',label=LABELS[k]) for k in CATS]
    fig.legend(handles=handles,loc='upper left',bbox_to_anchor=(.057,.902),ncol=7,frameon=False,fontsize=10.2,handlelength=1.3,columnspacing=1.1,borderaxespad=0)
    def style(ax,lim,ticks,labels=None,ylabels=True):
        ax.set_xlim(*lim);ax.set_ylim(0,100);ax.set_xticks(ticks,labels if labels is not None else [str(t) for t in ticks]);ax.set_yticks([0,25,50,75,100]);ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.tick_params(axis='both',length=0,pad=5,labelsize=9.3);ax.tick_params(axis='y',labelleft=ylabels);ax.set_axisbelow(True);ax.grid(axis='y',color='#E5E9ED',linewidth=.6)
    def head(ax,title,sub=None):
        ax.text(0,1.09,title,transform=ax.transAxes,fontsize=11,fontweight='semibold',ha='left',va='bottom',clip_on=False)
        if sub: pass
    def draw(ax,sources,category=False,nlabels=False):
        d=df[df.source.isin(sources)&df.plotted].sort_values('start'); ticks=[];labs=[]
        for i,(_,r) in enumerate(d.iterrows()):
            if category:x=i-.44;w=.88;ticks.append(i);labs.append(r.display_label if pd.notna(r.display_label) else str(int(r.start)))
            else:x=r.start;w=r.end_exclusive-r.start
            base=0.
            for k in CATS:
                v=r[k+'_pct'];
                if v>0:ax.bar(x,v,width=w,bottom=base,align='edge',color=COLORS[k],edgecolor='none',linewidth=0,antialiased=False,zorder=3)
                base+=v
            if nlabels:ax.text(i,97,f'n={int(r.n)}',fontsize=8,ha='center',va='top',color='#334554',zorder=4)
        return ticks,labs
    draw(ax0,['RIPD']);style(ax0,(-25,375),[-25,50,150,250,350],['25 BCE','50','150','250','350']);head(ax0,'Roman sculpture · RIPD')
    ticks,labs=draw(axc,['Late Roman coin pilot','Early coin type pilot'],True,True);style(axc,(-.5,2.5),ticks,labs,False);head(axc,'Coin iconography pilot')
    draw(axm,['Medieval portrait pilot']);style(axm,(500,1400),[500,700,900,1100,1300,1400],ylabels=False);head(axm,'Medieval portrait pilot')
    draw(axp,['Portrait pilot']);style(axp,(1400,1842),[1400,1450,1500,1550,1600,1650,1700,1750,1800,1842]);head(axp,'Early modern portrait pilot')
    draw(axi,['Illustrated London News']);style(axi,(1842,1973),[1842,1860,1880,1900,1920,1940,1960,1973]);head(axi,'Illustrated London News · 1842–1972')
    ticks,labs=draw(axf,['German football sticker pilot'],True);style(axf,(-.5,len(ticks)-.5),ticks,labs,False);axf.tick_params(axis='x',labelrotation=55,labelsize=8);head(axf,'German football portraits · 1970–2022')
    ticks,labs=draw(axy,['YouGov'],True);style(axy,(-.5,2.5),ticks,labs,False);head(axy,'YouGov · GB men')
    fig.text(.062,.035,'Proportions within each source sample  |  Exploratory v0.4',fontsize=9,color='#5D6F7D')
    for ext in ['png','svg','pdf']:
        fig.savefig(FIG/f'facial_hair_history_v4.{ext}',dpi=300,metadata={'Creator':'facial-hair-history v0.4 reproducible analysis'})
    plt.close(fig)

if __name__=='__main__':
    data=make_data();plot(data);print('Built v0.4, all plotted compositions sum to 100%.')
