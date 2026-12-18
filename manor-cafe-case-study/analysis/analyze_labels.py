import json, sys, numpy as np, pandas as pd
sys.path.insert(0,'llm_eval'); from churn_rule import churn
NAMES={'T01':'Difficulty','T02':'Monetization','T03':'Game economy','T04':'Star economy','T05':'Decoration','T06':'Content availability','T07':'Story','T08':'Live ops','T09':'Technical','T10':'Ads','T11':'Social','T12':'UX','T13':'Enjoyment','T14':'Graphics','T15':'Support','T16':'Account/progress loss','T17':'Other'}
b=pd.read_parquet('data/label_batch_2023plus.parquet')
c=pd.read_parquet('data/clean_reviews.parquet')[['review_id','level_mentioned','app_version','version_major','thumbs_up']]
b=b.merge(c,on='review_id',how='left')
lab={}
for l in open('data/batch_labels.jsonl'):
    j=json.loads(l); lab[j['eid']]=j['result']
rows=[]
for _,r in b.iterrows():
    res=lab[r.eid]
    for t in res['topics']:
        rows.append({'eid':r.eid,'topic':t['id'],'sent':t['sentiment']})
T=pd.DataFrame(rows)
b['churn_llm']=b.eid.map(lambda e: lab[e]['churn'])
b['churn_rule']=b.full_text.map(churn)
b['churn_any']=(b.churn_llm!='none')|(b.churn_rule!='none')
b['year']=b.date.dt.year
for k in NAMES:
    b[k]=b.eid.isin(T[T.topic==k].eid); b[k+'_neg']=b.eid.isin(T[(T.topic==k)&(T.sent=='negative')].eid)
b.to_parquet('data/labeled_2023plus.parquet',index=False)
def wilson(k,n,z=1.96):
    if n==0: return (np.nan,np.nan)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
print('N',len(b), b.groupby('set').size().to_dict(), 'rating mean',round(b.rating.mean(),2))
print('\n== A. Topic shares (all reviews 2023+), review-weighted; EN/TR; language-weighted')
out=[]
for k,n in NAMES.items():
    s=b[k].mean(); neg=b[k+'_neg'].mean(); en=b[b.set=='EN'][k+'_neg'].mean(); tr=b[b.set=='TR'][k+'_neg'].mean()
    out.append([k,n,round(100*s,1),round(100*neg,1),round(100*en,1),round(100*tr,1),round(100*(en+tr)/2,1),round(b[b[k]].rating.mean(),2),round(100*b[b.rating<=2][k+'_neg'].mean(),1)])
A=pd.DataFrame(out,columns=['id','topic','mention%','neg%','neg%EN','neg%TR','neg%langW','avg★','share_of_1-2★%']).sort_values('neg%',ascending=False)
print(A.to_string(index=False)); A.to_csv('data/A_topic_shares.csv',index=False)
print('\n== B. Negative mention share by year (all), n per year')
print(b.groupby('year').size().to_dict())
key=['T01','T02','T03','T04','T06','T09','T16','T08']
B=b.groupby('year')[[k+'_neg' for k in key]].mean().mul(100).round(1); B.columns=[NAMES[k] for k in key]; print(B.to_string()); B.to_csv('data/B_trend.csv')
print('\n== C. Player stage (level mentioned) x negative topic share')
s=b.dropna(subset=['level_mentioned']).copy()
s['stage']=pd.cut(s.level_mentioned,[0,250,1000,3000,1e9],labels=['1–250','251–1,000','1,001–3,000','3,001+'])
C=s.groupby('stage',observed=True)[[k+'_neg' for k in ['T01','T02','T03','T04','T06']]].mean().mul(100).round(1)
C.columns=[NAMES[k] for k in ['T01','T02','T03','T04','T06']]; C['n']=s.groupby('stage',observed=True).size(); C['avg★']=s.groupby('stage',observed=True).rating.mean().round(2)
print(C.to_string()); C.to_csv('data/C_stage.csv')
for st in C.index:
    n=C.loc[st,'n']; k=round(C.loc[st,'Content availability']*n/100); lo,hi=wilson(k,n); print(' content CI',st,round(100*lo,1),round(100*hi,1))
print('\n== D. Churn intent lift by negative topic (any churn = LLM or rule)')
base=b.churn_any.mean(); print('base churn share',round(100*base,2),'% n',b.churn_any.sum(),' rule',(b.churn_rule!='none').sum(),' llm',(b.churn_llm!='none').sum(),' both',((b.churn_rule!='none')&(b.churn_llm!='none')).sum())
D=[]
for k,n in NAMES.items():
    m=b[k+'_neg']; 
    if m.sum()<30: continue
    p=b[m].churn_any.mean(); D.append([n,int(m.sum()),round(100*p,1),round(p/base,2)])
D=pd.DataFrame(D,columns=['topic(neg)','n','churn%','lift']).sort_values('lift',ascending=False); print(D.to_string(index=False)); D.to_csv('data/D_churn_lift.csv',index=False)
