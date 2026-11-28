"""Rebuild the figure and every plotted value offline from the versioned input tables."""
from pathlib import Path
import re, unicodedata
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

ROOT=Path(__file__).resolve().parent
RAW=ROOT/'data/raw'; OUT=ROOT/'data/derived'; FIG=ROOT/'figures'
OUT.mkdir(parents=True,exist_ok=True); FIG.mkdir(exist_ok=True)
CATS=['C','W','M','B','S','U']
LABELS={'C':'Clean-shaven','W':'Side-whiskers ± moustache','M':'Moustache only','B':'Chin beard','S':'Stubble','U':'Other / unspecified hair'}
COLORS={'C':'#D5DEE6','W':'#648C79','M':'#E1AE52','B':'#355777','S':'#B97469','U':'#8E939E'}
# No imputation; a row with an observed composition represents the pooled interval, not every individual year.
# Ancient objects and later sitters are separate observation units.
def normalize(s):
    return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()).strip()

def roman():
    items=[]
    for line in (RAW/'ripd_ids.psv').read_text().splitlines():
        start,c,u=line.split('|')
        for code,ids in [('C',c),('U',u)]:
            items.extend((i,int(start),code) for i in ids.split(',') if i)
    d=pd.DataFrame(items,columns=['ripd_id','bin_start','style'])
    assert len(d)==639 and d.ripd_id.is_unique
    tokens=[t for i in d.ripd_id for t in re.findall(r'\d+',i)]
    assert len(tokens)==len(set(tokens))
    # Cross-check against separately exported aggregate counts.
    sens=pd.read_csv(RAW/'ripd_emperor_sensitivity.csv').set_index('start')
    for b,g in d.groupby('bin_start'):
        assert len(g)==sens.loc[b,'n_objects'] and (g['style']=='U').sum()==sens.loc[b,'n_facial_hair']
    d.to_csv(OUT/'ripd_selected_objects.csv',index=False)
    return d

def pilot():
    d=pd.read_csv(RAW/'portrait_pilot.csv',keep_default_na=False)
    d['included_v3']=False; d['reason_v3']=''
    d['subject_key']=d.subject.map(normalize)
    # Unidentified generic names do not establish identity. Deduplicate exact works instead.
    anon=d.subject_key.str.contains(r'^(?:unknown|anonymous|unidentified)\b',regex=True)
    d.loc[anon,'subject_key']='anon:'+d.loc[anon,'work'].map(normalize)+'|'+d.loc[anon,'region'].map(normalize)
    d['work_key']=d.work.map(normalize)+'|'+d.subject_key
    d['style_v3']=d['style'].replace({'MW':'W','O':'U'})
    rank={'Image or description checked':0,'Gallery / provisional':1,'Provisional catalogue lead':2}
    d['verification_rank']=d.verification.map(rank).fillna(9)
    seen_subject=set();seen_work=set()
    # Prefer previously checked image/description, then gallery, then provisional; ties earliest dated depiction, then ID.
    for i,r in d.sort_values(['verification_rank','year','id']).iterrows():
        if r.year<500: reason='Superseded by RIPD; excluded from historical pilot'
        elif r.year>=1842: reason='Outside pilot date range'
        elif not r.included: reason='Prior exclusion: '+r.exclusion_reason
        elif r.style_v3 not in CATS: reason='Unclassifiable style'
        elif r.subject_key in seen_subject or r.work_key in seen_work: reason='Repeated subject or work'
        else:
            reason='';d.loc[i,'included_v3']=True;seen_subject.add(r.subject_key);seen_work.add(r.work_key)
        d.loc[i,'reason_v3']=reason
    assert d.loc[d.included_v3,'subject_key'].is_unique
    d.to_csv(OUT/'portrait_audit.csv',index=False)
    return d[d.included_v3].copy()

def make_rows(rom,p,strict=False):
    rows=[]
    def add(source,start,end,c,n,checked=None,threshold=1,unit='objects',**extra):
        total=sum(c.values())
        assert abs(total-(n if unit!='weighted survey percentage' else 100))<1e-5,(source,start,total,n)
        rows.append(dict(source=source,start=start,end_exclusive=end,n=n,unit=unit,n_source_checked=checked,plotted=bool(n>=threshold) if unit!='weighted survey percentage' else True,**extra,**{x+'_count':c.get(x,0) if unit!='weighted survey percentage' else np.nan for x in CATS},**{x+'_pct':100*c.get(x,0)/total if total else np.nan for x in CATS}))
    def count(series): return {x:int((series==x).sum()) for x in CATS}
    for b in range(-25,375,25):
        q=rom[rom.bin_start==b]; add('RIPD',b,b+25,count(q['style']),len(q),threshold=4)
    if strict: p=p[p.verification=='Image or description checked']
    # Pre-declared fixed boundaries; wider medieval bins reflect sparse evidence.
    edges=[500,750,900,1000,1100,1300,1400,1450,1500,*range(1525,1801,25),1820,1842]
    for a,b in zip(edges,edges[1:]):
        q=p[(p.year>=a)&(p.year<b)]; add('Medieval portrait pilot' if a<1400 else 'Portrait pilot',a,b,count(q.style_v3),len(q),int((q.verification=='Image or description checked').sum()),threshold=3,unit='distinct named sitters / unidentified works')
    iln=pd.read_csv(RAW/'robinson_annual.csv')
    cols=['clean','moustache','whiskers','combination','beard']
    discrepancies=pd.DataFrame({k:abs(100*iln[k]/iln.n_reported-iln[k+'_printed_pct']) for k in cols}).max(axis=1)
    keep=(iln[cols].sum(axis=1)==iln.n_reported)&(discrepancies<=1.5)
    assert keep.equals(iln.included), 'Robinson source audit mismatch'
    iln=iln[keep].copy()
    assert iln.year.is_unique and int(iln.n_reported.sum())==24808 and len(iln)==124
    for a in range(1840,1973,5):
        q=iln[iln.year.between(a,a+4)]
        c=dict(C=int(q.clean.sum()),W=int(q.whiskers.sum()+q.combination.sum()),M=int(q.moustache.sum()),B=int(q.beard.sum()))
        add('Illustrated London News',max(1842,a),min(1973,a+5),c,int(q.n_reported.sum()),unit='published appearances',years_included=','.join(map(str,q.year)))
    yg=pd.read_csv(RAW/'yougov.csv')
    assert yg.year.is_unique
    for _,r in yg.iterrows():
        a=r.any_facial_hair_pct/100
        c=dict(C=r.no_facial_hair_pct,W=0,M=a*r.moustache_only_cond_pct,B=a*(r.beard_and_moustache_cond_pct+r.beard_only_cond_pct),S=a*r.stubble_cond_pct)
        c['U']=100-sum(c.values())
        assert np.allclose([c['C'],c['M'],c['B'],c['S'],c['U']],[r.clean,r.moustache,r.beard,r.stubble,r.other])
        # Survey markers are displayed with a fixed 2-year visual width, not an interval estimate.
        add('YouGov',int(r.year),int(r.year)+1,c,r.male_n_unweighted,unit='weighted survey percentage')
    df=pd.DataFrame(rows)
    assert np.allclose(df.loc[df.plotted,[x+'_pct' for x in CATS]].sum(axis=1),100)
    df.to_csv(OUT/('strict_bins.csv' if strict else 'figure_bins.csv'),index=False,float_format='%.8f')
    return df

def chart(df,strict=False):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','axes.facecolor':'white','text.color':'#1C2C3B','axes.labelcolor':'#1C2C3B','xtick.color':'#334554','ytick.color':'#334554','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(14,8.8))
    gs=fig.add_gridspec(3,2,left=.07,right=.97,bottom=.09,top=.77,hspace=.57,wspace=.09,width_ratios=[1,1.1])
    ax0=fig.add_subplot(gs[0,0]);ax1=fig.add_subplot(gs[0,1]);ax2=fig.add_subplot(gs[1,:]);ax3=fig.add_subplot(gs[2,:])
    title='Men’s facial hair in Western Europe, 25 BCE–2023' if not strict else 'Men’s facial hair: source-checked historical evidence'
    fig.text(.07,.953,title,fontsize=25,fontweight='bold',ha='left',va='top')
    handles=[Patch(facecolor=COLORS[k],edgecolor='none',label=LABELS[k]) for k in CATS]
    fig.legend(handles=handles,loc='upper left',bbox_to_anchor=(.065,.893),ncol=6,frameon=False,fontsize=11,handlelength=1.4,columnspacing=1.5,labelspacing=.5,borderaxespad=0)
    def style(ax,lim,ticks,labels=None,ylabels=True):
        ax.set_xlim(*lim);ax.set_ylim(0,100);ax.set_xticks(ticks,labels if labels is not None else [str(i) for i in ticks]);ax.set_yticks([0,25,50,75,100]);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{int(x)}%'));ax.tick_params(axis='both',length=0,pad=5,labelsize=10);ax.tick_params(axis='y',labelleft=ylabels);ax.set_axisbelow(True);ax.grid(axis='y',color='#E4E9ED',linewidth=.65);ax.set_clip_on(False)
    def draw(ax,sources):
        for _,r in df[df.source.isin(sources)&df.plotted].iterrows():
            if r.source=='YouGov': x=r.start-1.0;w=2.0
            else: x=r.start;w=r.end_exclusive-r.start
            base=0
            for k in CATS:
                v=r[k+'_pct']
                if v>0: ax.bar(x,v,width=w,bottom=base,align='edge',color=COLORS[k],edgecolor='none',linewidth=0,antialiased=False,zorder=3)
                base+=v
    def head(ax,label):
        ax.text(0,1.125,label,transform=ax.transAxes,fontsize=11.5,fontweight='semibold',ha='left',va='bottom',clip_on=False)
    draw(ax0,['RIPD']);style(ax0,(-25,500),[-25,100,200,300,400,500],['25 BCE','100','200','300','400','500']);head(ax0,'Roman imperial sculpture  |  RIPD')
    draw(ax1,['Medieval portrait pilot']);style(ax1,(500,1400),[500,700,900,1100,1300,1400],ylabels=False);head(ax1,'Medieval portrait pilot  |  500–1399')
    draw(ax2,['Portrait pilot']);style(ax2,(1400,1842),[1400,1450,1500,1550,1600,1650,1700,1750,1800,1842]);head(ax2,'Portrait pilot  |  1400–1841')
    draw(ax3,['Illustrated London News','YouGov']);style(ax3,(1842,2025),[1842,1860,1880,1900,1920,1940,1960,1973,1990,2011,2016,2023]);head(ax3,'Illustrated London News  |  1842–1972');ax3.text((2011-1842)/(2025-1842),1.125,'YouGov',transform=ax3.transAxes,fontsize=11.5,fontweight='semibold',ha='left',va='bottom',clip_on=False)
    # Exact survey years appear on the axis, not as an artificially continuous interval.
    for label in ax3.get_xticklabels():
        if label.get_text() in {'2011','2016','2023'}: label.set_fontsize(8.5)
    fig.text(.07,.029,'Proportions within each source sample.',fontsize=9,color='#5E6C77')
    name='facial_hair_source_checked' if strict else 'facial_hair_history'
    for ext in ['png','svg','pdf']:
        fig.savefig(FIG/f'{name}.{ext}',dpi=300,metadata={'Creator':'facial-hair-history reproducible analysis'})
    plt.close(fig)

if __name__=='__main__':
    r=roman(); p=pilot(); d=make_rows(r,p); chart(d); chart(make_rows(r,p,strict=True),strict=True)
    print(f'Roman: {len(r)} unique object IDs; pilot: {len(p)} unique sitter/work keys; source checked: {(p.verification=="Image or description checked").sum()}; ILN: 24,808 appearances.')
