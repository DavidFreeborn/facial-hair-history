"""Recreate the RIPD selection from the deposited original CSV and compare with the snapshot.

Usage: python verify_ripd.py /path/to/RIPD.csv
       python verify_ripd.py --download
The download is optional; figure generation is entirely offline.
"""
from pathlib import Path
import argparse, csv, hashlib, io, math, re, urllib.request
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
URL='https://ssh.datastations.nl/api/access/datafile/21780'
SHA1='cdadb227e2a7adf1fe0b98a95d75efa440c29101'
WEST={'Italy','Gaul','Iberia','Britain','Germania'}

def natural_key(s):
    return tuple((0,int(t)) if t.isdigit() else (1,t.lower()) for t in re.split(r'(\d+)',s))

def eligible(r):
    if not (r['Province'] in WEST and r['Identity_disputed']=='FALSE' and r['Recarved']=='FALSE' and r['Emperor'].strip() and not r['Emperor'].strip().lower().startswith('unknown') and r['Beard'] in {'TRUE','FALSE'}): return False
    try: a,b=float(r['Start_date']),float(r['End_date'])
    except ValueError: return False
    return math.isfinite(a) and math.isfinite(b) and 0<=b-a<=50

def verify(raw):
    assert hashlib.sha1(raw).hexdigest()==SHA1,'Wrong version or altered source bytes; obtain the deposited version recorded in README.'
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';'))
    assert len(rows)==2151 and len({r['ID'] for r in rows})==2151
    rows=sorted(filter(eligible,rows),key=lambda r:(float(r['End_date'])-float(r['Start_date']),natural_key(r['ID'])))
    seen_id,seen_a,seen_l=set(),set(),set(); selected=[]
    for r in rows:
        ids=set(re.findall(r'\d+',r['ID']) or [r['ID']]); a,l=r['Arachne_number'],r['LSA_number']
        if ids&seen_id or (a and a in seen_a) or (l and l in seen_l): continue
        seen_id|=ids
        if a: seen_a.add(a)
        if l: seen_l.add(l)
        b=math.floor((float(r['Start_date'])+float(r['End_date']))/2/25)*25
        selected.append((r,b,'U' if r['Beard']=='TRUE' else 'C'))
    expected=set()
    for line in (ROOT/'data/raw/ripd_ids.psv').read_text().splitlines():
        b,c,u=line.split('|')
        for k,ids in [('C',c),('U',u)]: expected.update((i,int(b),k) for i in ids.split(',') if i)
    actual={(r['ID'],b,k) for r,b,k in selected}
    assert actual==expected and len(actual)==639, f'Snapshot mismatch: {actual-expected=} {expected-actual=}'
    groups=defaultdict(lambda:defaultdict(list))
    for r,b,k in selected: groups[b][r['Emperor'].strip()].append(k=='U')
    with (ROOT/'data/raw/ripd_emperor_sensitivity.csv').open() as f:
        for r in csv.DictReader(f):
            g=groups[int(r['start'])]; x=sum(sum(v)/len(v) for v in g.values())/len(g)
            assert len(g)==int(r['n_emperors']) and abs(x-float(r['equal_emperor_facial_hair_share']))<1e-7
    print('Verified original source checksum, 639 distinct selected object IDs, bin assignments, facial-hair codes and ruler-weighted sensitivity.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv',nargs='?',type=Path);p.add_argument('--download',action='store_true');a=p.parse_args()
    if a.download: raw=urllib.request.urlopen(URL,timeout=120).read()
    elif a.csv: raw=a.csv.read_bytes()
    else:p.error('provide an original CSV or --download')
    verify(raw)
