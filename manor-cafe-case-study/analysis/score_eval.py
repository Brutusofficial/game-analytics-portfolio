"""Score labelers against Emir's human labels on the 150-review evaluation set."""
import runpy, json, glob, os, sys, warnings
import numpy as np, pandas as pd
from openpyxl import load_workbook
from sklearn.metrics import cohen_kappa_score, f1_score, precision_score, recall_score
warnings.filterwarnings('ignore')
T=[f'T{i:02d}' for i in range(1,18)]
SENT={'Olumlu':'+','Olumsuz':'-','Nötr':'0','positive':'+','negative':'-','neutral':'0'}
CH={'K':'K','O':'O','H':'H','definite':'K','possible':'O','none':'H'}
ev=pd.read_parquet('data/eval_set.parquet').set_index('eid')
ws=load_workbook('data/emir_eval150.xlsx')['Etiketle']
gold={}
for r in range(2,152):
    eid=ws.cell(r,1).value; d={}
    for c in (6,8,10):
        v=ws.cell(r,c).value
        if v: d[v[:3]]=SENT.get(ws.cell(r,c+1).value,'0')
    gold[eid]=(d,CH[ws.cell(r,12).value])
def parse_claude():
    L=runpy.run_path('data/claude_eval_labels.py')['L']; out={}
    for eid,(s,ch) in L.items():
        out[eid]=({tok[:3]:tok[3:].replace('0','0') or '0' for tok in s.split()},ch)
    return out
labelers={'Claude':parse_claude()}
for f in sorted(glob.glob('data/labels_*.jsonl')):
    name=os.path.basename(f)[7:-6]; out={}; secs=[]
    for l in open(f):
        j=json.loads(l); secs.append(j['seconds']); res=j['result'] or {'topics':[],'churn':'none'}
        out[j['eid']]=({t['id']:SENT[t['sentiment']] for t in res['topics'][:3]},CH[res['churn']])
    labelers[name]=out; labelers[name+'__secs']=secs
def score(lab, ids):
    G=np.array([[t in gold[i][0] for t in T] for i in ids]); P=np.array([[t in lab[i][0] for t in T] for i in ids])
    shared=[(gold[i][0][t],lab[i][0][t]) for i in ids for t in gold[i][0] if t in lab[i][0]]
    gc=[gold[i][1] for i in ids]; pc=[lab[i][1] for i in ids]
    return {'n':len(ids),'micro_F1':f1_score(G,P,average='micro',zero_division=0),'macro_F1':f1_score(G,P,average='macro',zero_division=0),
            'micro_P':precision_score(G,P,average='micro',zero_division=0),'micro_R':recall_score(G,P,average='micro',zero_division=0),
            'kappa_topics':cohen_kappa_score(G.ravel(),P.ravel()),'exact_set':np.mean([(g==p).all() for g,p in zip(G,P)]),
            'sentiment_acc':np.mean([a==b for a,b in shared]) if shared else np.nan,
            'churn_kappa':cohen_kappa_score(gc,pc),'churn_any_kappa':cohen_kappa_score([c!='H' for c in gc],[c!='H' for c in pc])}, G, P
rows=[]; pertopic={}
for name,lab in labelers.items():
    if name.endswith('__secs'): continue
    ids=[i for i in ev.index if i in lab]
    for subset,sel in [('All',ids),('EN',[i for i in ids if ev.loc[i,'set']=='EN']),('TR',[i for i in ids if ev.loc[i,'set']=='TR'])]:
        s,G,P=score(lab,sel); s.update(labeler=name,subset=subset)
        if name+'__secs' in labelers: s['sec_per_review']=np.median(labelers[name+'__secs'])
        rows.append(s)
        if subset=='All': pertopic[name]={t:f1_score(G[:,j],P[:,j],zero_division=0) for j,t in enumerate(T) if G[:,j].sum()>0}
res=pd.DataFrame(rows).set_index(['labeler','subset']); pd.set_option('display.width',200)
print(res.round(3).to_string())
pt=pd.DataFrame(pertopic); pt['gold_n']=[int(sum(t in gold[i][0] for i in gold)) for t in pt.index]
print(pt.round(2).to_string())
res.to_csv('data/eval_scores.csv'); pt.to_csv('data/eval_pertopic.csv')
