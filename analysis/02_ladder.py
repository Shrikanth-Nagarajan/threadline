import pandas as pd, numpy as np, networkx as nx, time, json, re
import scipy.sparse as sp
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

T0 = time.time()
t = pd.read_pickle('out/trans.pkl')
t = t[t.ts < '2022-09-02'].copy()          # drop the few later-dated rows (mostly laundering, would leak)
t['h'] = (t.ts - t.ts.min()).dt.total_seconds() / 3600

# --- FX to USD from cross-currency rows
x = t[t.cur_p != t.cur_r]
rate = {'US Dollar': 1.0}
a = x[x.cur_r == 'US Dollar']; rate.update((a.amt_r / a.amt_p).groupby(a.cur_p).median().to_dict())
b = x[x.cur_p == 'US Dollar']
for k, v in (b.amt_p / b.amt_r).groupby(b.cur_r).median().items(): rate.setdefault(k, v)
missing = set(t.cur_p) - set(rate); print('fx missing', missing)
t['usd'] = t.amt_p * t.cur_p.map(rate)
t['xcur'] = (t.cur_p != t.cur_r).astype(int)
t['self'] = (t.src == t.dst).astype(int)

# --- typologies from the patterns file
pat = {}
cur = None
for line in open('data/HI-Small_Patterns.txt'):
    m = re.match(r'BEGIN LAUNDERING ATTEMPT - ([A-Z\-]+)', line)
    if m: cur = m.group(1).title(); continue
    if line.startswith('END'): cur = None; continue
    p = line.strip().split(',')
    if cur and len(p) >= 5:
        for acc in (p[1] + '_' + p[2], p[3] + '_' + p[4]): pat.setdefault(acc, cur)
print('pattern accounts', len(pat))

S, A, B = (0, 6), (6, 13), (13, 99)
def win(lo, hi): return t[(t.h >= lo) & (t.h < hi)]
def bad_in(df): d = df[df.y == 1]; return set(d.src) | set(d.dst)

FMTS = ['ACH', 'Cheque', 'Credit Card', 'Cash', 'Bitcoin', 'Wire', 'Reinvestment']

def behaviour(w):
    o = w.groupby('src').agg(n_out=('y', 'size'), usd_out=('usd', 'sum'), max_out=('usd', 'max'), cp_out=('dst', 'nunique'),
                             xcur_out=('xcur', 'mean'), self_n=('self', 'sum'), hr_out=('h', 'mean'))
    i = w.groupby('dst').agg(n_in=('y', 'size'), usd_in=('usd', 'sum'), max_in=('usd', 'max'), cp_in=('src', 'nunique'), hr_in=('h', 'mean'))
    both = pd.concat([w[['src', 'fmt', 'cur_p']].rename(columns={'src': 'acc'}), w[['dst', 'fmt', 'cur_p']].rename(columns={'dst': 'acc'})], ignore_index=True)
    f = pd.crosstab(both.acc, both.fmt, normalize='index').reindex(columns=FMTS, fill_value=0)
    f.columns = ['fmt_' + c.replace(' ', '') for c in f.columns]
    nc = both.groupby('acc').cur_p.nunique().rename('n_cur')
    X = o.join(i, how='outer').join(f, how='outer').join(nc, how='outer').fillna(0)
    X['pass'] = np.where(X.usd_in > 0, X.usd_out / X.usd_in.clip(lower=1e-9), 0).clip(0, 5)
    return X

def graph_feats(hist, accs, seeds):
    e = hist[hist.src != hist.dst].groupby(['src', 'dst']).usd.sum().reset_index()
    nodes = pd.Index(pd.unique(pd.concat([e.src, e.dst, pd.Series(list(accs))])))
    ix = {n: k for k, n in enumerate(nodes)}; N = len(nodes)
    si = e.src.map(ix).values; di = e.dst.map(ix).values
    D = sp.csr_matrix((np.ones(len(e)), (si, di)), shape=(N, N))
    U = ((D + D.T) > 0).astype(float).tocsr()
    deg = np.asarray(U.sum(1)).ravel()
    nbr_deg_mean = np.asarray(U @ deg).ravel() / np.maximum(deg, 1)
    nbr_deg_max = np.array([deg[U.indices[U.indptr[k]:U.indptr[k + 1]]].max() if deg[k] else 0 for k in range(N)])
    G = nx.DiGraph(); G.add_nodes_from(range(N)); G.add_edges_from(zip(si, di))
    pr = nx.pagerank(G, max_iter=50, tol=1e-6); prv = np.array([pr[k] for k in range(N)]) * N
    # short cycles (2 and 3 hops), degree-capped
    outs = [set(D.indices[D.indptr[k]:D.indptr[k + 1]]) for k in range(N)]
    cyc2 = np.zeros(N); cyc3 = np.zeros(N)
    for u in range(N):
        ou = outs[u]
        if not ou or len(ou) > 40: continue
        for v in ou:
            if u in outs[v]: cyc2[u] = 1
            if len(outs[v]) <= 40:
                for w2 in outs[v]:
                    if w2 != u and u in outs[w2]: cyc3[u] = 1; break
    # seed (known case) features
    sv = np.zeros(N); sl = [ix[s] for s in seeds if s in ix]; sv[sl] = 1
    bad1 = np.asarray(U @ sv).ravel()
    bad2 = np.asarray(U @ (bad1 > 0).astype(float)).ravel()
    dist = np.full(N, 9.0); dist[sl] = 0; frontier = sv > 0
    for hop in range(1, 4):
        nxt = (np.asarray(U @ frontier.astype(float)).ravel() > 0) & (dist == 9)
        dist[nxt] = hop; frontier = nxt
    Dw = sp.csr_matrix((e.usd.values, (si, di)), shape=(N, N))
    from_bad = np.asarray(Dw.T @ sv).ravel(); to_bad = np.asarray(Dw @ sv).ravel()
    out = pd.DataFrame({'deg': deg, 'nbr_deg_mean': nbr_deg_mean, 'nbr_deg_max': nbr_deg_max, 'pagerank': prv, 'cyc2': cyc2, 'cyc3': cyc3,
                        'bad_nbrs': bad1, 'bad_2hop': bad2, 'dist_bad': dist, 'usd_from_bad': from_bad, 'usd_to_bad': to_bad}, index=nodes)
    return out, U, nodes

def build(lo, hi, seeds):
    w = win(lo, hi); hist = t[t.h < hi]
    Xb = behaviour(w)
    accs = set(Xb.index)
    tg = time.time()
    Xg, U, nodes = graph_feats(hist, accs, seeds)
    # neighbourhood aggregation of behaviour features (mean over neighbours, GraphSAGE-style)
    Bf = Xb.reindex(nodes).fillna(0)[['n_out', 'n_in', 'usd_out', 'usd_in', 'cp_out', 'cp_in', 'pass', 'n_cur', 'xcur_out', 'fmt_ACH', 'fmt_Wire', 'fmt_Bitcoin']]
    Bf[['usd_out', 'usd_in']] = np.log1p(Bf[['usd_out', 'usd_in']])
    dinv = sp.diags(1 / np.maximum(np.asarray(U.sum(1)).ravel(), 1))
    agg = pd.DataFrame((dinv @ U) @ Bf.values, index=nodes, columns=['nb_' + c for c in Bf.columns])
    gtime = time.time() - tg
    X = Xb.join(Xg).join(agg)
    y = X.index.isin(bad_in(w)).astype(int)
    keep = ~X.index.isin(seeds)
    return X[keep], y[keep], gtime, len(accs)

seedsA = bad_in(win(*S)); seedsB = seedsA | bad_in(win(*A))
XA, yA, gA, nA = build(*A, seedsA)
XB, yB, gB, nB = build(*B, seedsB)
print('train', XA.shape, yA.sum(), 'test', XB.shape, yB.sum(), 'graph secs', round(gA, 1), round(gB, 1))

BEH = [c for c in XA.columns if not c.startswith('nb_') and c not in ['deg', 'nbr_deg_mean', 'nbr_deg_max', 'pagerank', 'cyc2', 'cyc3', 'bad_nbrs', 'bad_2hop', 'dist_bad', 'usd_from_bad', 'usd_to_bad']]
GRA = BEH + ['deg', 'nbr_deg_mean', 'nbr_deg_max', 'pagerank', 'cyc2', 'cyc3', 'bad_nbrs', 'bad_2hop', 'dist_bad', 'usd_from_bad', 'usd_to_bad']
AGG = GRA + [c for c in XA.columns if c.startswith('nb_')]

def rules(X):
    r = (X.cp_in >= 5).astype(int) + (X.cp_out >= 5).astype(int) + (X[['max_in', 'max_out']].max(1) >= 10000).astype(int) + ((X['pass'] >= 0.9) & (X.usd_in >= 10000)).astype(int)
    return r + np.log1p(X.usd_in + X.usd_out) / 100  # tie-break by value moved

res = {}; scores = {}
scores['rules'] = rules(XB).values; res['rules'] = {'fit_s': 0, 'score_ms_per_k': 0}
for name, cols in [('behaviour', BEH), ('graph', GRA), ('neighbourhood', AGG)]:
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, l2_regularization=1.0, class_weight='balanced', random_state=7)
    t1 = time.time(); m.fit(XA[cols], yA); fit = time.time() - t1
    t1 = time.time(); p = m.predict_proba(XB[cols])[:, 1]; sc = time.time() - t1
    scores[name] = p; res[name] = {'fit_s': round(fit, 1), 'score_ms_per_k': round(1000 * sc / len(XB), 3)}
    if name == 'graph': gmodel = m

neg = (yB == 0).sum(); pos = yB.sum()
fprs = np.round(np.geomspace(0.0005, 0.05, 41), 5)
def recall_at(s, f):
    thr = np.quantile(s[yB == 0], 1 - f)
    return float(((s > thr) & (yB == 1)).sum() / pos)
for k, s in scores.items():
    res[k].update({'pr_auc': round(average_precision_score(yB, s), 4), 'roc_auc': round(roc_auc_score(yB, s), 4),
                   'curve': [round(recall_at(s, f), 4) for f in fprs],
                   'at': {str(f): round(recall_at(s, f), 4) for f in [0.001, 0.005, 0.01, 0.02, 0.05]}})
# per typology at 1% FPR
typ = pd.Series([pat.get(a, 'Not in pattern file') for a in XB.index], index=XB.index)
ty = {}
for k in ['rules', 'behaviour', 'graph', 'neighbourhood']:
    s = scores[k]; thr = np.quantile(s[yB == 0], 0.99); hit = (s > thr) & (yB == 1)
    for tname in typ[yB == 1].unique():
        msk = (typ.values == tname) & (yB == 1)
        ty.setdefault(tname, {'n': int(msk.sum())})[k] = round(float(hit[msk].sum() / msk.sum()), 3)
# feature importance proxy: permutation on a sample
from sklearn.inspection import permutation_importance
smp = XB.sample(60000, random_state=1); ys = yB[XB.index.get_indexer(smp.index)]
pi = permutation_importance(gmodel, smp[GRA], ys, scoring='average_precision', n_repeats=3, random_state=1)
imp = sorted(zip(GRA, pi.importances_mean), key=lambda z: -z[1])[:10]
out = {'rows': int(len(t)), 'laund_tx': int(t.y.sum()), 'test_accounts': int(len(XB)), 'test_pos': int(pos), 'train_accounts': int(len(XA)), 'train_pos': int(yA.sum()),
       'seedsA': len(seedsA), 'seedsB': len(seedsB), 'graph_secs_test': round(gB, 1), 'n_accounts_graph': nB, 'fprs': fprs.tolist(), 'methods': res, 'typology': ty,
       'importance': [[a, round(b, 4)] for a, b in imp], 'runtime_s': round(time.time() - T0)}
json.dump(out, open('results/results.json', 'w'))
XB.assign(y=yB, s_graph=scores['graph'], s_rules=scores['rules'], s_beh=scores['behaviour'], s_nb=scores['neighbourhood'], typ=typ.values).to_pickle('out/scored_B.pkl')
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'curve'} for k, v in res.items()}, indent=1))
print(json.dumps(ty, indent=1)); print(imp); print('runtime', round(time.time() - T0))
