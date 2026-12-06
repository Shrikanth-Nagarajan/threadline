"""Load IBM HI-Small transactions into out/trans.pkl. Accepts the original Kaggle date format or an Excel-resaved one."""
import pandas as pd
t = pd.read_csv('data/HI-Small_Trans.csv', dtype=str).dropna(how='all')
t.columns = ['ts', 'fb', 'fa', 'tb', 'ta', 'amt_r', 'cur_r', 'amt_p', 'cur_p', 'fmt', 'y']
fmt = '%Y/%m/%d %H:%M' if '/' in t.ts.iloc[0][:5] and t.ts.iloc[0][4] == '/' else '%d/%m/%Y %H:%M'
t['ts'] = pd.to_datetime(t.ts, format=fmt)
t['y'] = t.y.astype(int)
for c in ['amt_r', 'amt_p']: t[c] = t[c].astype(float)
t['src'] = t.fb + '_' + t.fa; t['dst'] = t.tb + '_' + t.ta
t.to_pickle('out/trans.pkl')
print(len(t), 'transactions,', t.y.sum(), 'laundering,', t.ts.min(), 'to', t.ts.max())
