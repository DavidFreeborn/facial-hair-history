"""Reproduce v0.6 from archived records. No network or inference required."""
import build_v5 as v5
import build as b
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import Patch

RAW, OUT, FIG = b.RAW,b.OUT,b.FIG
CATS=v5.CATS

def make_data():
    old,comp=v5.make_data()
    p=pd.read_csv(OUT/'portrait_included_v5.csv')
    v=pd.read_csv(RAW/'portrait_verifications_v6.csv')
    assert v.id.is_unique and set(v.id)<=set(p.id)
    for r in v.itertuples():
        assert p.loc[p.id==r.id,'subject'].iloc[0]==r.subject
        p.loc[p.id==r.id,'style_v3']=r.revised_style
        p.loc[p.id==r.id,'verification']='Image or description checked'
    p=p[p.style_v3.ne('X')].copy()
    ef=pd.read_csv(RAW/'medieval_art_pilot_v6.csv'); ef=ef[ef.included].copy()
    ef['subject_key']=ef.subject.map(b.normalize); ef['year']=ef.year_midpoint;ef['style_v3']=ef['style'];ef['verification']='Image or description checked'
    assert set(ef.subject_key).isdisjoint(p.subject_key)
    p=pd.concat([p,ef[p.columns]],ignore_index=True)
    assert p.subject_key.is_unique and p.id.is_unique
    p.to_csv(OUT/'portrait_included_v6.csv',index=False)
    c=pd.read_csv(RAW/'european_coin_pilot_v6.csv'); c=c[c.included].copy();c['subject_key']=c.subject.map(b.normalize);c['year']=c.year_midpoint
    c['style_v3']=c['style'];c['verification']='Image or description checked'
    assert c.subject_key.is_unique and set(c.subject_key).isdisjoint(p.subject_key)
    assert c.year.between(476,899.9999).all()
    roman=pd.read_csv(RAW/'roman_coin_montage_annotations.csv');roman=roman[roman.included].copy()
    assert roman.year_midpoint.lt(476).all()
    assert set(roman.subject.map(b.normalize)).isdisjoint(c.subject_key)
    assert set(roman.subject.map(b.normalize)).isdisjoint(p.subject_key)
    rows=[]
    def add(src,a,z,g,col,unit):
        if not len(g):return
        counts=g[col].value_counts();n=len(g);assert set(counts.index)<=set(CATS)
        checked=len(g) if 'verification' not in g else g.verification.eq('Image or description checked').sum()
        rows.append(dict(source=src,start=a,end_exclusive=z,display_start=a,display_end=z,n=n,unit=unit,n_source_checked=int(checked),main_stack=True,**{k+'_count':int(counts.get(k,0)) for k in CATS},**{k+'_pct':100*counts.get(k,0)/n for k in CATS}))
    edges=[-50,0,50,100,150,200,250,300,350,400,450,476]
    for a,z in zip(edges,edges[1:]):
        add('Roman imperial coins',a,z,roman[roman.year_midpoint.ge(a)&roman.year_midpoint.lt(z)],'style','One coin portrait per named imperial figure')
    early=p[p.year.lt(900)]
    mix=pd.concat([c[p.columns],early],ignore_index=True)
    edges=[476,525,550,600,650,700,750,800,825,850,900]
    for a,z in zip(edges,edges[1:]):
        add('Early medieval coins and portraits',a,z,mix[mix.year.ge(a)&mix.year.lt(z)],'style_v3','Distinct named rulers, coin/medallion or other dated depiction')
    edges=[900,950,1000,1050,1100,1200,1250,1300,1350,1400,1450,1500,*range(1525,1801,25),1820,1842]
    for a,z in zip(edges,edges[1:]):
        add('Portrait pilot',a,z,p[p.year.ge(a)&p.year.lt(z)],'style_v3','Distinct named sitters / unidentified works')
    for r in old[old.source.isin(['Early coin type pilot','Illustrated London News','German football sticker pilot','YouGov'])].to_dict('records'):
        if r['source']=='Early coin type pilot':
            r['source']='Anglo-Saxon and continental sceatta types';r['main_stack']=False
        rows.append(r)
    df=pd.DataFrame(rows).sort_values(['start','source']).reset_index(drop=True)
    assert np.allclose(df[[k+'_pct' for k in CATS]].sum(axis=1),100)
    assert df[df.source.eq('Portrait pilot')].n.sum()+len(early)==len(p)
    assert df[df.source.eq('Early medieval coins and portraits')].n.sum()==len(c)+len(early)
    assert df[df.source.eq('Roman imperial coins')].n.sum()==70
    main=df[df.main_stack].sort_values('display_start')
    assert np.all(main.display_start.to_numpy()[1:]>=main.display_end.to_numpy()[:-1]-1e-8), 'Overlapping main bins'
    df.to_csv(OUT/'figure_bins_v6.csv',index=False,float_format='%.8f')
    # Comparable binary observations, retained separately.
    co=df[df.source.eq('Roman imperial coins')].copy();co['any_hair_pct']=100-co.C_pct;co['year']=(co.start+co.end_exclusive)/2
    binary=pd.concat([co[['source','start','end_exclusive','year','n','any_hair_pct']],comp],ignore_index=True)
    binary.to_csv(OUT/'independent_any_hair_v6.csv',index=False,float_format='%.8f')
    return df,binary,p,c

def save(fig,name):
    for ext in ['png','pdf','svg']:
        fig.savefig(FIG/f'{name}.{ext}',dpi=350,metadata={'Creator':'facial-hair-history v0.6'})
    plt.close(fig)

def main_plot(df):
    v5.setup();fig,axs=plt.subplots(3,1,figsize=(16,9.3));fig.subplots_adjust(left=.067,right=.976,bottom=.085,top=.806,hspace=.49)
    fig.text(.067,.963,'Men’s facial hair in Western European records, 50 BCE–2022',fontsize=23,fontweight='bold',va='top')
    v5.legend(fig,.067,.902,False)
    limits=[(-75,625),(625,1325),(1325,2025)]
    bands=[(-50,476,'Roman imperial coins'),(476,900,'Early medieval coins & portraits'),(900,1842,'Portrait pilot'),(1842,1973,'ILN'),(1973,2024,'Football')]
    for i,(ax,lim) in enumerate(zip(axs,limits)):
        ticks=[lim[0]]+list(range(int(np.ceil(lim[0]/100)*100),lim[1],100))+[lim[1]]
        ticks=[t for t in ticks if t in lim or (t-lim[0]>=45 and lim[1]-t>=45)]
        v5.axes(ax,lim,ticks);v5.draw(ax,df[df.main_stack])
        for a,z,label in bands:
            if i==0 and label=='Early medieval coins & portraits':label='Medieval evidence'
            v5.source_band(ax,a,z,label,lim,fontsize=8.5 if label in {'Football','Medieval evidence','Early medieval coins & portraits'} else 10)
    fig.text(.067,.025,'Equal chronological scale in all three rows  |  Share of each source sample; survey comparison in supplementary figure',fontsize=10,color='#536B7A')
    save(fig,'facial_hair_history_v6')

def roman_plot(binary):
    v5.setup();fig,axs=plt.subplots(2,1,figsize=(13,6.5),sharex=True);fig.subplots_adjust(left=.085,right=.97,top=.71,bottom=.125,hspace=.52)
    fig.text(.085,.95,'Roman imperial facial hair: two separate samples',fontsize=23,fontweight='bold',va='top')
    fig.legend(handles=[Patch(facecolor=v5.COLORS['B'],label='Any facial hair'),Patch(facecolor=v5.COLORS['C'],label='No recorded / visible facial hair')],loc='upper left',bbox_to_anchor=(.085,.875),ncol=2,frameon=False)
    for ax,src,label in zip(axs,['Roman imperial coins','RIPD'],['Coin montage · one portrait per named imperial figure (n = 70)','RIPD · distinct sculpture objects (n = 639)']):
        v5.axes(ax,(-50,500),list(range(-50,501,50)));q=binary[binary.source.eq(src)]
        for r in q.itertuples():
            ax.bar(r.start,r.any_hair_pct,width=r.end_exclusive-r.start,align='edge',color=v5.COLORS['B'],edgecolor='none',linewidth=0,zorder=3)
            ax.bar(r.start,100-r.any_hair_pct,bottom=r.any_hair_pct,width=r.end_exclusive-r.start,align='edge',color=v5.COLORS['C'],edgecolor='none',linewidth=0,zorder=3)
            ax.text((r.start+r.end_exclusive)/2,102,str(int(r.n)),ha='center',va='bottom',fontsize=8,color='#536B7A',clip_on=False)
        ax.text(0,1.20,label,transform=ax.transAxes,fontsize=11,fontweight='semibold',va='bottom');ax.tick_params(axis='x',labelbottom=True)
    fig.text(.085,.035,'Counts above bars are sample sizes. Different sampling units and date bins; samples are not pooled.',fontsize=10,color='#536B7A')
    save(fig,'roman_comparison_v6')

def early_plot(df,p,c):
    v5.setup();fig,axs=plt.subplots(4,1,figsize=(14,10.5),sharex=True);fig.subplots_adjust(left=.075,right=.975,top=.79,bottom=.08,hspace=.58)
    fig.text(.075,.955,'Early medieval facial hair, 475–1100 CE',fontsize=24,fontweight='bold',va='top');v5.legend(fig,.075,.887)
    # Separate named rulers by medium to expose tiny sample sizes and avoid treating anonymous types as people.
    def make(g,edges):
        rs=[]
        for a,z in zip(edges,edges[1:]):
            x=g[g.year.ge(a)&g.year.lt(z)];n=len(x)
            if n:rs.append(dict(display_start=a,display_end=z,n=n,**{k+'_pct':100*x.style_v3.eq(k).sum()/n for k in CATS}))
        return pd.DataFrame(rs)
    edges=[475,525,550,600,650,700,750,800,825,850,900,950,1000,1050,1100]
    rings=pd.read_csv(RAW/'lombard_seal_rings_v6.csv'); assert len(rings)==9 and rings.id.is_unique and rings['style'].eq('B').all()
    ring_bar=pd.DataFrame([dict(display_start=625,display_end=800,n=len(rings),**{k+'_pct':100*float(rings['style'].eq(k).mean()) for k in CATS})])
    groups=[make(c,edges),df[df.source.eq('Anglo-Saxon and continental sceatta types')],ring_bar,make(p[p.year.lt(1100)],edges)]
    for ax,q,label in zip(axs,groups,['Named rulers on coins and medallions','Anglo-Saxon and continental sceatta designs (anonymous types)','Lombard seal-ring imagery · published illustrative group','Historical portrait pilot · manuscripts and metalwork']):
        v5.axes(ax,(475,1100),list(range(500,1101,50)));v5.draw(ax,q)
        for r in q.itertuples():ax.text((r.display_start+r.display_end)/2,102,str(int(r.n)),ha='center',va='bottom',fontsize=9,color='#536B7A',clip_on=False)
        ax.text(0,1.21,label,transform=ax.transAxes,fontsize=11,fontweight='semibold',va='bottom');ax.tick_params(axis='x',labelbottom=True)
    fig.text(.075,.025,'Counts above bars are sample sizes; blank intervals have no accepted observations. Seal rings may depict repeated sitters.',fontsize=10,color='#536B7A')
    save(fig,'early_medieval_detail_v6')

if __name__=='__main__':
    d,bi,p,c=make_data();main_plot(d);roman_plot(bi);early_plot(d,p,c);v5.modern_plot(d)
    print(d.groupby('source').agg(bins=('start','size'),n=('n','sum')).to_string());print('Portrait verification:',p.verification.value_counts().to_dict());print('New coins:',len(c))
