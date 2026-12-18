"""Phase 1: build a clean analysis table from the raw review export. The raw CSV is never modified."""
import re, pandas as pd, numpy as np
raw = pd.read_csv('data/raw_reviews.csv', dtype={'review_id': str, 'app_version': str}, low_memory=False)
df = raw.copy()
df['platform'] = df['store'].map({'google_play': 'Android', 'app_store': 'iOS'})
df['segment'] = np.where(df.platform == 'Android', df['lang'].str.upper(), df['country'].str.upper())  # Android = review language, iOS = storefront
df['date'] = pd.to_datetime(df['date'], utc=True, format='mixed').dt.tz_localize(None)
df['replied_at'] = pd.to_datetime(df['replied_at'], utc=True, format='mixed', errors='coerce').dt.tz_localize(None)
df['text'] = df['text'].fillna('').astype(str)
df['title'] = df['title'].fillna('').astype(str)
n0 = len(df)
df = df.drop_duplicates(subset=['store', 'review_id'])
dups = n0 - len(df)
df['full_text'] = (df['title'] + ' ' + df['text']).str.strip()
df['n_words'] = df['full_text'].str.split().str.len()
norm = df['full_text'].str.lower().str.replace(r'[^\w ]', '', regex=True).str.replace(r'\s+', ' ', regex=True).str.strip()
cnt = norm.map(norm.value_counts())
df['copy_paste'] = (cnt >= 3) & (df['n_words'] >= 8)      # identical long text posted 3+ times
df['very_short'] = df['n_words'] < 3                        # "good", "love it" ...
df['empty'] = df['full_text'] == ''
df['has_reply'] = df['reply'].notna() & (df['reply'].astype(str).str.strip() != '')
df['reply_hours'] = np.where((df.platform == 'Android') & df.has_reply & (df.replied_at >= df.date),
                             (df.replied_at - df.date).dt.total_seconds() / 3600, np.nan)
df['version_major'] = df['app_version'].str.extract(r'^(\d+\.\d+)')[0]
lv = re.compile(r'(?:level|lvl|lv|seviye|seviyesi|bölüm|nivel|nível|niveau|livello|stufe|fase)\s*(?:#|no\.?|nr\.?)?\s*(\d{1,5}(?:[.,]\d{3})?)', re.I)
lv2 = re.compile(r'(\d{1,5}(?:[.,]\d{3})?)(?:\.\s*|\s*(?:st|nd|rd|th|\'?[iıuü]nc[iıuü])\s+|\s+)(?:level\b|seviye|bölüm)', re.I)
def level(t):
    m = lv.search(t) or lv2.search(t)
    if not m: return np.nan
    v = int(re.sub(r'[.,]', '', m.group(1)))
    return v if 1 <= v <= 20000 else np.nan
df['level_mentioned'] = df['full_text'].map(level)
df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()
df['usable'] = ~(df['empty'] | df['copy_paste'])
keep = ['platform','segment','store','lang','country','review_id','date','month','rating','title','text','full_text','n_words',
        'app_version','version_major','thumbs_up','has_reply','reply','replied_at','reply_hours','level_mentioned','copy_paste','very_short','empty','usable']
df[keep].to_parquet('data/clean_reviews.parquet', index=False)
q = df.groupby(['platform','segment']).agg(raw=('review_id','size'), copy_paste=('copy_paste','sum'), very_short=('very_short','sum'),
        usable=('usable','sum'), version_cov=('app_version', lambda s: s.notna().mean()), reply_rate=('has_reply','mean'),
        level_share=('level_mentioned', lambda s: s.notna().mean()), first=('date','min'), last=('date','max')).reset_index()
q.to_csv('data/quality_table.csv', index=False)
print('duplicates removed:', dups); print(q.to_string())
