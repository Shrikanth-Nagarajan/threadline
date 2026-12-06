const SC=[
{id:'mule',title:'Mule ring receiving scam money',short:'Mule ring',team:'Fraud',typ:'APP scam mules (receiving side)',maxDay:5,
 high:'Hold outbound payments and review the ring',
 nodes:[
 {id:'V1',t:'ext',name:'Victim payer, Bank A',x:4,y:8},{id:'V2',t:'ext',name:'Victim payer, Bank B',x:4,y:30},{id:'V3',t:'ext',name:'Victim payer, Bank C',x:4,y:52},{id:'V4',t:'ext',name:'Victim payer, Bank D',x:4,y:74},{id:'V5',t:'ext',name:'Victim payer, Bank E',x:4,y:94},
 {id:'M1',t:'acct',name:'Account 4471, opened 9 days ago',x:28,y:16,truth:'bad',conf:3,why:'scam claim from Bank A'},
 {id:'M2',t:'acct',name:'Account 5108, opened 6 days ago',x:28,y:52,truth:'bad'},
 {id:'M3',t:'acct',name:'Account 5530, opened 5 days ago',x:28,y:86,truth:'bad'},
 {id:'D1',t:'dev',name:'Android phone, device 9f2c',x:47,y:52},
 {id:'M4',t:'acct',name:'Account 6012, opened today',x:52,y:86,truth:'bad'},
 {id:'A1',t:'addr',name:'Flat 2, 14 Mill Road',x:68,y:94},
 {id:'G1',t:'acct',name:'Account 1187, customer since 2021',x:86,y:94,truth:'good'},
 {id:'M5',t:'acct',name:'Account 3390, second-layer mule',x:66,y:22,truth:'bad'},
 {id:'M6',t:'acct',name:'Account 3417, second-layer mule',x:68,y:62,truth:'bad'},
 {id:'C1',t:'payee',name:'Crypto exchange payee',x:94,y:40}],
 edges:[['M1','D1','dev',0],['M2','D1','dev',0],['M3','D1','dev',1],['M4','A1','addr',0],['G1','A1','addr',0],
 ['V1','M1','pay',1,950],['V2','M1','pay',1,1200],['V3','M1','pay',2,2400],['V4','M2','pay',2,1800],['V2','M2','pay',3,600],['V5','M3','pay',3,3100],
 ['M1','M5','pay',2,4300],['M2','M5','pay',3,2300],['M3','M6','pay',3,3000],['M5','C1','pay',4,6400],['M6','C1','pay',4,2900],['M4','D1','dev',4]]},
{id:'synth',title:'Synthetic identity farm at sign-up',short:'Identity farm',team:'Onboarding',typ:'Synthetic identities',maxDay:6,
 high:'Step up verification before first payment',
 nodes:[
 {id:'S1',t:'acct',name:'Applicant "J. Okafor"',x:8,y:10,truth:'bad'},{id:'S2',t:'acct',name:'Applicant "M. Reyes"',x:8,y:46,truth:'bad',conf:5,why:'identity theft reported by the real person'},
 {id:'S3',t:'acct',name:'Applicant "A. Kowalski"',x:34,y:6,truth:'bad'},{id:'S4',t:'acct',name:'Applicant "D. Hart"',x:40,y:44,truth:'bad'},
 {id:'D1',t:'dev',name:'Android phone, device a71e',x:24,y:28},
 {id:'T1',t:'doc',name:'Passport image, background hash 3be0',x:56,y:52},
 {id:'D2',t:'dev',name:'Laptop, device 77c1',x:76,y:24},
 {id:'S5',t:'acct',name:'Applicant "R. Silva"',x:64,y:6,truth:'bad'},{id:'S6',t:'acct',name:'Applicant "K. Brandt"',x:92,y:10,truth:'bad'},
 {id:'S7',t:'acct',name:'Applicant "L. Moreau"',x:78,y:76,truth:'bad'},{id:'D3',t:'dev',name:'iPhone, device 0d4b',x:95,y:92},
 {id:'A1',t:'addr',name:'Unit 9, Canal Wharf (student block)',x:34,y:82},
 {id:'L1',t:'acct',name:'Applicant "P. Shah", student',x:12,y:94,truth:'good'}],
 edges:[['S1','D1','dev',0],['S1','T1','doc',0],['S2','D1','dev',1],['S2','T1','doc',1],['S2','A1','addr',1],['L1','A1','addr',1],
 ['S3','D1','dev',2],['S3','T1','doc',2],['S4','D1','dev',3],['S5','D2','dev',3],['S5','T1','doc',3],['S6','D2','dev',4],['S6','T1','doc',4],
 ['S7','D3','dev',5],['S7','T1','doc',5],['S7','A1','addr',5]]},
{id:'loop',title:'Cross-border layering loop',short:'Layering loop',team:'AML',typ:'Layering across corridors',maxDay:7,
 high:'Raise an AML alert and draft a suspicious activity report',
 nodes:[
 {id:'S0',t:'ext',name:'Inbound from unknown overseas bank',x:3,y:50},
 {id:'B1',t:'biz',name:'Harbour Trading Ltd (GBP)',x:20,y:50,truth:'bad',cur:'GBP'},
 {id:'P1',t:'acct',name:'Personal account (EUR)',x:40,y:12,truth:'bad',cur:'EUR'},
 {id:'P2',t:'acct',name:'Personal account (EUR)',x:68,y:12,truth:'bad',cur:'EUR'},
 {id:'H1',t:'biz',name:'Lotus Import Co (HKD)',x:88,y:50,truth:'bad',cur:'HKD',conf:6,why:'law enforcement production order'},
 {id:'U1',t:'acct',name:'Personal account (USD)',x:68,y:88,truth:'bad',cur:'USD'},
 {id:'P3',t:'acct',name:'Personal account (PLN)',x:40,y:88,truth:'bad',cur:'PLN'},
 {id:'Q1',t:'acct',name:'Tenant paying rent',x:90,y:6,truth:'good',cur:'EUR'},
 {id:'X1',t:'payee',name:'Property escrow payee',x:97,y:84}],
 edges:[['S0','B1','pay',0,48000],['B1','P1','pay',1,9400],['P1','P2','pay',2,9200],['Q1','P2','pay',2,1200],['P2','H1','pay',3,9100],['H1','U1','pay',4,9600],['U1','P3','pay',5,9300],['P3','B1','pay',5,9000],['H1','X1','pay',7,38000]]},
{id:'shell',title:'Shell business web applying for credit',short:'Shell web',team:'Credit',typ:'Linked business exposure',maxDay:6,
 high:'Cap group exposure and apply enhanced due diligence',
 nodes:[
 {id:'K1',t:'biz',name:'Northgate Logistics Ltd',x:12,y:20,truth:'bad',conf:2,why:'defaulted on a working-capital loan',limit:50000},
 {id:'R1',t:'dir',name:'Director: T. Vance',x:30,y:8},
 {id:'K2',t:'biz',name:'Northgate Freight Ltd',x:46,y:22,truth:'bad',limit:40000},
 {id:'K3',t:'biz',name:'Eastline Haulage Ltd',x:26,y:50,truth:'bad',limit:25000},
 {id:'BK',t:'bank',name:'Shared payout bank details ending 0912',x:66,y:40},
 {id:'K4',t:'biz',name:'Brightway Couriers Ltd',x:84,y:22,truth:'bad',limit:60000},
 {id:'R2',t:'dir',name:'Director: S. Mills',x:90,y:58},
 {id:'K5',t:'biz',name:'Mills Transport Ltd',x:76,y:84,truth:'bad',limit:35000},
 {id:'A1',t:'addr',name:'Formation agent address, 4 Bell Yard',x:34,y:80},
 {id:'L1',t:'biz',name:'Fernleaf Design Ltd',x:8,y:94,truth:'good',limit:15000},{id:'L2',t:'biz',name:'Orbit Bakery Ltd',x:54,y:96,truth:'good',limit:20000}],
 edges:[['K1','R1','dir',0],['K2','R1','dir',0],['K3','R1','dir',1],['K3','A1','addr',1],['L1','A1','addr',0],['L2','A1','addr',2],
 ['K2','BK','bank',3],['K4','BK','bank',4],['K4','R2','dir',4],['K5','R2','dir',5],['K5','A1','addr',5],['K5','BK','bank',6]]}
];
const W8={dev:.8,doc:.8,addr:.45,dir:.8,bank:.9};const ENT=t=>t in W8;
const HI=.55,MID=.35,SCORED=t=>t==='acct'||t==='biz';
function scc(ids,out){let i=0;const idx={},low={},on={},st=[],res={};
 const go=v=>{idx[v]=low[v]=i++;st.push(v);on[v]=1;for(const w of out[v]){if(idx[w]==null){go(w);low[v]=Math.min(low[v],low[w])}else if(on[w])low[v]=Math.min(low[v],idx[w])}
  if(low[v]===idx[v]){const c=[];let w;do{w=st.pop();on[w]=0;c.push(w)}while(w!==v);c.forEach(x=>res[x]=c)}};
 ids.forEach(v=>{if(idx[v]==null)go(v)});return res}
function run(sc,day,labels){
 const N={};sc.nodes.forEach(n=>N[n.id]={...n,adj:[],inAmt:0,outAmt:0,payers:new Set(),maxIn:0,f:{}});
 const E=sc.edges.filter(e=>e[3]<=day);
 E.forEach(([a,b,t,d,amt])=>{N[a].adj.push({u:b,t,d:'out',amt});N[b].adj.push({u:a,t,d:'in',amt});
  if(t==='pay'){N[a].outAmt+=amt;N[b].inAmt+=amt;N[b].payers.add(a);N[b].maxIn=Math.max(N[b].maxIn,amt)}});
 const ids=Object.keys(N).filter(k=>N[k].adj.length);
 const out={};ids.forEach(k=>out[k]=N[k].adj.filter(a=>a.t==='pay'&&a.d==='out').map(a=>a.u));
 const comp=scc(ids,out);
 const seed=k=>labels[k]==='bad'||(N[k].conf!=null&&N[k].conf<=day&&labels[k]!=='clear');
 const clear=k=>labels[k]==='clear';
 ids.forEach(k=>{const n=N[k],f=n.f;if(!SCORED(n.t))return;
  const share=typ=>Math.max(0,...n.adj.filter(a=>a.t===typ).map(a=>N[a.u].adj.filter(b=>SCORED(N[b.u].t)).length));
  f.dev=share('dev');f.doc=share('doc');f.fanIn=n.payers.size;f.pass=n.inAmt?n.outAmt/n.inAmt:0;
  const c=comp[k];f.loop=c&&c.length>1?c:null;
  f.dirShare=n.t==='biz'&&n.adj.some(a=>a.t==='dir'&&N[a.u].adj.length>1);
  const cs=[];if(f.dev>=3)cs.push(.25+.05*(f.dev-3));if(f.doc>=3)cs.push(.3);if(f.fanIn>=3)cs.push(.2);
  if(n.inAmt&&f.pass>=.8)cs.push(.2);if(f.loop)cs.push(.45);if(f.dirShare)cs.push(.1);
  n.base=1-cs.reduce((p,c)=>p*(1-c),1);
  n.rule=f.dev>=3||f.fanIn>=3||n.maxIn>=10000||(n.t==='biz'&&n.adj.some(a=>a.t==='dir'&&N[a.u].adj.some(b=>b.u!==k&&seed(b.u))));});
 let s={};ids.forEach(k=>s[k]=seed(k)?1:clear(k)?.03:(N[k].base||0));const par={};
 for(let it=0;it<8;it++){const ns={};ids.forEach(k=>{const n=N[k];
  if(ENT(n.t)||n.t==='ext')return;if(seed(k)){ns[k]=1;return}if(clear(k)){ns[k]=.03;return}
  let best=0,bp=null;const tryc=(u,c,via,t)=>{if(clear(u)||N[u].t==='ext'||u===k)return;if(c>best){best=c;bp={u,via,t}}};
  n.adj.forEach(a=>{if(a.t==='pay')tryc(a.u,s[a.u]*(a.d==='in'?.85:.5)*.9,null,a.d==='in'?'paid by':'paid');
   else N[a.u].adj.forEach(b=>tryc(b.u,s[b.u]*W8[a.t]*.9,a.u,a.t))});
  par[k]=bp;ns[k]=1-(1-(n.base||0))*(1-best)});
  ids.forEach(k=>{if(ENT(N[k].t))ns[k]=Math.max(0,...N[k].adj.filter(a=>!clear(a.u)).map(a=>ns[a.u]||0))});s=ns}
 const dist={};const q=ids.filter(seed);q.forEach(k=>dist[k]=0);for(let i=0;i<q.length;i++){const v=q[i];N[v].adj.forEach(a=>{if(dist[a.u]==null){dist[a.u]=dist[v]+1;q.push(a.u)}})}
 const cand=ids.filter(k=>SCORED(N[k].t)&&!seed(k));
 const tally=fl=>({caught:cand.filter(k=>N[k].truth==='bad'&&fl(k)).length,bad:cand.filter(k=>N[k].truth==='bad').length,fp:cand.filter(k=>N[k].truth==='good'&&fl(k)).length});
 return{N,E,ids,s,par,dist,seed,clear,graph:tally(k=>s[k]>=HI&&!clear(k)),rules:tally(k=>N[k].rule)}}
