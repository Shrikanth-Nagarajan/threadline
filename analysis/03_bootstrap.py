"""90% bootstrap intervals for recall at 0.5% and 1% review rates."""
import pandas as pd, numpy as np, json
B = pd.read_pickle('out/scored_B.pkl'); rng = np.random.default_rng(3); ci = {}
for k in ['s_rules', 's_beh', 's_graph', 's_nb']:
    vals = {0.005: [], 0.01: []}
    for _ in range(300):
        b = B.iloc[rng.integers(0, len(B), len(B))]
        for f in vals:
            th = np.quantile(b[b.y == 0][k], 1 - f); vals[f].append(((b[k] > th) & (b.y == 1)).sum() / b.y.sum())
    ci[k] = {str(f): [round(np.percentile(v, 5), 3), round(np.percentile(v, 95), 3)] for f, v in vals.items()}
json.dump(ci, open('results/ci.json', 'w')); print(ci)
