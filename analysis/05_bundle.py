"""Bundle results into the prototype and write index.html."""
import json
r = json.load(open('results/results.json')); ci = json.load(open('results/ci.json')); c = json.load(open('results/cases.json'))
data = {'fprs': r['fprs'], 'n': {'rows': r['rows'], 'lt': r['laund_tx'], 'acc': r['test_accounts'], 'pos': r['test_pos'], 'tracc': r['train_accounts'], 'trpos': r['train_pos'], 'graphsecs': r['graph_secs_test']},
        'm': {k: {'curve': v['curve'], 'pr': v['pr_auc'], 'roc': v['roc_auc'], 'fit': v['fit_s'], 'at': v['at']} for k, v in r['methods'].items()},
        'ci': {'rules': ci['s_rules'], 'behaviour': ci['s_beh'], 'graph': ci['s_graph'], 'neighbourhood': ci['s_nb']},
        'typ': r['typology'], 'imp': r['importance'], 'cases': c['cases']}
page = open('prototype/page.html').read().replace('/*ENGINE*/', open('prototype/engine.js').read()).replace('/*REAL*/', json.dumps(data, separators=(',', ':')))
open('index.html', 'w').write(page); print('index.html written')
