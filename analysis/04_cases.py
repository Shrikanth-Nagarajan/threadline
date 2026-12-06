import pandas as pd, numpy as np, re, json, networkx as nx
B=pd.read_pickle('out/scored_B.pkl')
t=pd.read_pickle('out/trans.pkl'); t=t[t.ts<'2022-09-02'].copy(); t['h']=(t.ts-t.ts.min()).dt.total_seconds()/3600
acc=pd.read_csv('data/HI-Small_accounts.csv',dtype=str)
acc['key']=acc['Bank ID'].astype(int).astype(str)+'_'+acc['Account Number']
amap=acc.set_index('key')[['Bank Name','Entity Name']].to_dict('index')
def ainfo(a):
    b,n=a.split('_'); d=amap.get(str(int(b))+'_'+n,{})
    ent=re.sub(r'\s*#\d+','',d.get('Entity Name','Unknown entity')); return ent, d.get('Bank Name','Unknown bank')
neg=B[B.y==0]; th_hi=np.quantile(neg.s_graph,0.995); th_w=np.quantile(neg.s_graph,0.95); th_r=np.quantile(neg.s_rules,0.995)
x=t[t.cur_p!=t.cur_r]; 
rate={'US Dollar':1.0}
a_=x[x.cur_r=='US Dollar']; rate.update((a_.amt_r/a_.amt_p).groupby(a_.cur_p).median().to_dict())
b_=x[x.cur_p=='US Dollar']
for k_,v_ in (b_.amt_p/b_.amt_r).groupby(b_.cur_r).median().items(): rate.setdefault(k_,v_)
t['usd']=t.amt_p*t.cur_p.map(rate)
bad_day=set(t[t.y==1].src)|set(t[t.y==1].dst)
seedsB=set(t[(t.y==1)&(t.h<13)].src)|set(t[(t.y==1)&(t.h<13)].dst)
inst=[];cur=None
for line in open('data/HI-Small_Patterns.txt'):
    m=re.match(r'BEGIN LAUNDERING ATTEMPT - ([A-Z\-]+)(.*)',line)
    if m: cur={'typ':m.group(1).title(),'desc':m.group(2).strip(' :\n'),'acc':[]};continue
    if line.startswith('END'):
        if cur: inst.append(cur)
        cur=None;continue
    p=line.strip().split(',')
    if cur and len(p)>=5: cur['acc']+=[p[1]+'_'+p[2],p[3]+'_'+p[4]]
def fmt_usd(v): return f"${v/1e6:.1f}m" if v>=1e6 else (f"${v/1e3:.0f}k" if v>=1e4 else f"${v:,.0f}")
def reasons(a):
    if a not in B.index: return []
    r=B.loc[a]; o=[]
    if r.dist_bad==1: o.append(f"Directly linked to {int(r.bad_nbrs)} account{'s' if r.bad_nbrs>1 else ''} confirmed earlier today")
    elif r.dist_bad==2: o.append("Two steps from an account confirmed earlier today")
    if r.usd_from_bad>0: o.append(f"Received {fmt_usd(r.usd_from_bad)} from confirmed accounts")
    if r.cyc2 or r.cyc3: o.append("Sits on a short money loop (money comes back within 2 or 3 hops)")
    if r.cp_in>=5: o.append(f"Received from {int(r.cp_in)} different accounts")
    if r.cp_out>=5: o.append(f"Paid {int(r.cp_out)} different accounts")
    if r.usd_in>0 and r['pass']>=.8: o.append(f"Sent on {min(100,round(r['pass']*100))}% of what it received")
    if r.n_cur>=3: o.append(f"Moved money in {int(r.n_cur)} currencies")
    if r.fmt_ACH>=.5: o.append(f"{round(r.fmt_ACH*100)}% of its payments were ACH, the format this dataset's launderers favour")
    if r.nbr_deg_max>=500: o.append("Trades with a very highly connected account")
    return o[:4] or ["No strong network signals"]
picks=[(4,'Gather-scatter: many payers, then spread out','Thirteen accounts feed one collector, which then pays out across currencies.'),
       (3,'Stack: layers of pass-through accounts','Money moves through parallel layers of accounts, each passing it on within hours.'),
       (9,'Bipartite: two groups paying across','One set of accounts pays a second set, with no obvious business reason.'),
       (6,'Cycle: money comes back to where it started','Funds hop across banks and currencies and return to the first account.'),
       (26,'Fan-out the model missed','One account pays many others. The model scored it low, and so did the rules.')]
cases=[]
for k,title,how in picks:
    I=inst[k]; pa=list(dict.fromkeys(I['acc']))
    e=t[(t.src.isin(pa))|(t.dst.isin(pa))]
    lau=e[(e.y==1)]
    core=set(lau.src)|set(lau.dst)
    nodes=[a for a in pa if a in core]
    # context: up to 4 normal counterparties of the top-scoring account
    sc={a:(B.s_graph.get(a,np.nan)) for a in nodes}
    top=max(nodes,key=lambda a: (0 if np.isnan(sc[a]) else sc[a]))
    ctx=t[((t.src==top)|(t.dst==top))&(t.y==0)&(t.src!=t.dst)]
    cps=list(dict.fromkeys(list(ctx.src)+list(ctx.dst)))
    cps=[c for c in cps if c!=top and c not in nodes][:4]
    nodes=nodes[:16]+cps
    E=t[(t.src.isin(nodes))&(t.dst.isin(nodes))&(t.src!=t.dst)]
    E=E[(E.y==1)|(E.src==top)|(E.dst==top)]
    G=nx.Graph(); G.add_nodes_from(nodes); G.add_edges_from(zip(E.src,E.dst))
    nodes=[n for n in nodes if G.degree(n)>0]; G=G.subgraph(nodes)
    pos=nx.kamada_kawai_layout(G) if len(nodes)>2 else {n:(i,0) for i,n in enumerate(nodes)}
    xs=np.array([p[0] for p in pos.values()]); ys=np.array([p[1] for p in pos.values()])
    def sc01(v,lo,hi): return 6+88*(v-lo)/(hi-lo if hi>lo else 1)
    N=[]
    for n in nodes:
        ent,bank=ainfo(n); inb=n in B.index
        s=float(B.s_graph[n]) if inb else None
        st='confirmed' if n in seedsB else ('scored' if inb else 'unscored')
        N.append({'id':'A'+n.split('_')[1][-4:],'key':n,'ent':ent,'bank':bank,'x':round(sc01(pos[n][0],xs.min(),xs.max()),1),'y':round(sc01(pos[n][1],ys.min(),ys.max()),1),
                  'score':None if s is None else round(s,3),'truth':int(n in bad_day),'status':st,'rule':bool(inb and B.s_rules[n]>th_r),
                  'band':None if s is None else ('high' if s>th_hi else 'watch' if s>th_w else 'low'),'why':reasons(n) if inb else [],'io':[round(float(B.usd_in[n])),round(float(B.usd_out[n])),int(B.cp_in[n]),int(B.cp_out[n])] if inb else None})
    idmap={n['key']:n['id'] for n in N}
    EE=[[idmap[a],idmap[b],round(float(u)),round(float(h),1),f,int(y)] for a,b,u,h,f,y in zip(E.src,E.dst,E.usd,E.h,E.fmt,E.y) if a in idmap and b in idmap]
    sc_=[n for n in N if n['status']=='scored' and n['truth']]
    cases.append({'typ':I['typ'],'title':title,'how':how,'nodes':[{k2:v for k2,v in n.items() if k2!='key'} for n in N],'edges':EE,
        'caught':sum(1 for n in sc_ if n['band']=='high'),'bad':len(sc_),'rules':sum(1 for n in sc_ if n['rule']),'fp':sum(1 for n in N if n['status']=='scored' and not n['truth'] and n['band']=='high')})
    print(title,len(N),len(EE),cases[-1]['caught'],cases[-1]['bad'],cases[-1]['rules'],cases[-1]['fp'])
json.dump({'cases':cases,'thr':[th_hi,th_w]},open('results/cases.json','w'))
