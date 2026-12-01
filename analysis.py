# %% Setup and data
from pathlib import Path
import json, csv, hashlib, platform
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.sparse.csgraph import shortest_path
ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
OUT = ROOT / 'results'; OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False, 'savefig.dpi':220})
SEED=21365817
football=nx.Graph(nx.read_gml(ROOT/'data/football.gml'))
facebook=nx.read_edgelist(ROOT/'data/facebook_combined.txt.gz',nodetype=int)
graphs={'Football':football,'Facebook':facebook}
for G in graphs.values(): G.remove_edges_from(list(nx.selfloop_edges(G)))
assert [(len(g),g.number_of_edges()) for g in graphs.values()]==[(115,613),(4039,88234)]
assert all(nx.is_connected(g) for g in graphs.values())
summary={}
def savefig(name):
    plt.savefig(OUT/(name+'.pdf'),bbox_inches='tight');plt.savefig(OUT/(name+'.png'),bbox_inches='tight');plt.close()
# %% (a) Exact distributions
fig,axes=plt.subplots(2,3,figsize=(10,6))
for row,(name,G) in enumerate(graphs.items()):
    deg=np.array([d for _,d in G.degree()]); c=np.array(list(nx.clustering(G).values()))
    A=nx.to_scipy_sparse_array(G,format='csr',dtype=float)
    A.indices=A.indices.astype(np.int32);A.indptr=A.indptr.astype(np.int32)
    hist=np.zeros(len(G),dtype=np.int64)
    for start in range(0,len(G),64):
        D=shortest_path(A,directed=False,unweighted=True,indices=np.arange(start,min(start+64,len(G))))
        hist+=np.bincount(D.astype(int).ravel(),minlength=len(G))
    hist[0]=0; assert hist.sum()==len(G)*(len(G)-1)
    L=float(np.dot(np.arange(len(G)),hist)/hist.sum())
    ks,counts=np.unique(deg,return_counts=True)
    axes[row,0].scatter(ks,counts/len(G),s=13)
    if row: axes[row,0].set(xscale='log',yscale='log')
    ds=np.flatnonzero(hist);axes[row,1].bar(ds,hist[ds]/hist.sum(),color='#4878a8')
    axes[row,2].hist(c,bins=np.linspace(0,1,21),weights=np.ones(len(c))/len(c),color='#4878a8')
    for ax,x,y in zip(axes[row],['Degree k','Shortest distance d','Local clustering c'],['P(k)','P(d)','Fraction of nodes']):ax.set(xlabel=x,ylabel=y)
    axes[row,0].set_title(name)
    summary[name]={'N':len(G),'M':G.number_of_edges(),'mean_degree':float(deg.mean()),'mean_distance':L,'mean_clustering':float(c.mean()),'diameter':int(ds[-1]),'max_degree':int(deg.max()),'density':nx.density(G),'transitivity':nx.transitivity(G),'assortativity':nx.degree_assortativity_coefficient(G)}
    np.savez(OUT/(name.lower()+'_distributions.npz'),degrees=deg,clustering=c,distance_counts=hist//2)
    print(name,summary[name],flush=True)
fig.tight_layout();savefig('distributions')
# %% (b.i) Full Girvan-Newman hierarchy
hierarchy=[tuple([set(football)])];scores=[0.0]
for partition in nx.community.girvan_newman(football):
    hierarchy.append(partition);scores.append(nx.community.modularity(football,partition))
best=int(np.argmax(scores));parts=sorted(hierarchy[best],key=lambda x:(-len(x),sorted(x)))
labels={v:i for i,p in enumerate(parts) for v in p}
truth=[football.nodes[v]['value'] for v in football]
pred=[labels[v] for v in football]
# Adjusted Rand index computed directly, avoiding an extra dependency.
def ari(a,b):
    from collections import Counter
    choose=lambda n:n*(n-1)/2
    joint=Counter(zip(a,b)); ca=Counter(a);cb=Counter(b)
    x=sum(choose(v) for v in joint.values());u=sum(choose(v) for v in ca.values());v=sum(choose(v) for v in cb.values());expected=u*v/choose(len(a));return (x-expected)/((u+v)/2-expected)
summary['Football'].update(communities=len(parts),modularity=float(scores[best]),conference_ARI=ari(truth,pred))
fig,(ax,bx)=plt.subplots(1,2,figsize=(10,4.3),gridspec_kw={'width_ratios':[1.5,1]})
pos=nx.spring_layout(football,seed=SEED,iterations=250)
nx.draw_networkx(football,pos,ax=ax,node_color=pred,cmap=plt.cm.tab20,node_size=52,with_labels=False,width=.4,edge_color='#bbbbbb')
ax.set_title(f'Football: {len(parts)} communities');ax.axis('off')
bx.plot([len(p) for p in hierarchy],scores);bx.scatter([len(parts)],[scores[best]],color='crimson',zorder=3);bx.set(xlabel='Number of communities',ylabel='Modularity Q')
fig.tight_layout();savefig('football_communities')
with (OUT/'football_partition.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['team','conference','community']);w.writerows((v,football.nodes[v]['value'],labels[v]) for v in football)
# %% (b.ii) Facebook community aggregation
fbparts=sorted(nx.community.louvain_communities(facebook,seed=SEED,resolution=1),key=lambda x:(-len(x),min(x)))
fbmap={v:i for i,p in enumerate(fbparts) for v in p}; H=nx.Graph()
for i,p in enumerate(fbparts):H.add_node(i,size=len(p),internal=facebook.subgraph(p).number_of_edges())
for u,v in facebook.edges():
 a,b=fbmap[u],fbmap[v]
 if a!=b:
  if H.has_edge(a,b):H[a][b]['weight']+=1
  else:H.add_edge(a,b,weight=1)
assert sum(d['internal'] for _,d in H.nodes(data=True))+sum(d['weight'] for *_,d in H.edges(data=True))==facebook.number_of_edges()
summary['Facebook'].update(communities=len(fbparts),modularity=nx.community.modularity(facebook,fbparts),community_sizes=[len(p) for p in fbparts])
fig,ax=plt.subplots(figsize=(8,6));pos=nx.circular_layout(H)
maxinternal=max(d['internal'] for _,d in H.nodes(data=True));maxcross=max(d['weight'] for *_,d in H.edges(data=True))
nx.draw_networkx_edges(H,pos,ax=ax,width=[5*d['weight']/maxcross for *_,d in H.edges(data=True)],edge_color='#777777',alpha=.65)
nx.draw_networkx_nodes(H,pos,ax=ax,node_size=[3*d['size'] for _,d in H.nodes(data=True)],node_color=list(H),cmap=plt.cm.tab20,edgecolors='black',linewidths=[6*d['internal']/maxinternal for _,d in H.nodes(data=True)])
nx.draw_networkx_labels(H,pos,ax=ax,labels={i:str(i+1) for i in H},font_size=10)
ax.axis('off');ax.set_title('Facebook community graph')
fig.text(.05,.02,f'Area = 3n points²; border = 6m(in)/{maxinternal} pt; edge = 5m(between)/{maxcross} pt',fontsize=9)
savefig('facebook_communities')
nx.write_graphml(H,OUT/'facebook_community_graph.graphml')
with (OUT/'facebook_partition.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['node','community']);w.writerows((v,fbmap[v]+1) for v in sorted(facebook))
# %% (c) Resilience, exact after every node removal
# Reverse addition with union-find gives the largest component for a fixed removal order.
def resilience(G,order):
 n=len(G);parent={};size={};largest=0;curve=np.zeros(n+1)
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for removed,u in enumerate(reversed(order),1):
  parent[u]=u;size[u]=1
  for v in G[u]:
   if v in parent:
    a,b=find(u),find(v)
    if a!=b:
     if size[a]<size[b]:a,b=b,a
     parent[b]=a;size[a]+=size[b]
  largest=max(largest,size[find(u)]);curve[n-removed]=largest/n
 return curve
rng=np.random.default_rng(SEED);nodes=np.array(sorted(facebook));random_curves=np.array([resilience(facebook,rng.permutation(nodes)) for _ in range(50)])
# Adaptive degree attack: max current degree, ties broken by smallest original ID.
import heapq
deg=dict(facebook.degree());heap=[(-d,u) for u,d in deg.items()];heapq.heapify(heap);active=set(facebook);order=[]
while active:
 neg,u=heapq.heappop(heap)
 if u not in active or -neg!=deg[u]:continue
 active.remove(u);order.append(u)
 for v in facebook[u]:
  if v in active:deg[v]-=1;heapq.heappush(heap,(-deg[v],v))
target=resilience(facebook,order);q=np.arange(len(facebook)+1)/len(facebook);mean=random_curves.mean(0);sd=random_curves.std(0,ddof=1)
assert mean[0]==target[0]==1 and mean[-1]==target[-1]==0
assert np.all(np.diff(target)<=1e-12)
# Cross-check union-find against direct deletions at selected checkpoints.
for seq,curve in [(order,target),(list(nodes),resilience(facebook,list(nodes)))]:
 for r in [0,100,1000,3000,4039]:
  sub=facebook.subgraph(set(seq[r:]));actual=max((len(c) for c in nx.connected_components(sub)),default=0)/len(facebook)
  assert abs(actual-curve[r])<1e-12
fig,ax=plt.subplots(figsize=(7,4));ax.plot(q,mean,label='Random: mean of 50 trials');ax.fill_between(q,np.maximum(0,mean-sd),np.minimum(1,mean+sd),alpha=.2,label='Random: ±1 sample SD');ax.plot(q,target,label='Adaptive highest-degree attack',color='#c44e52');ax.set(xlabel='Removed fraction q',ylabel='Largest component / original N',xlim=(0,1),ylim=(0,1.02));ax.legend();fig.tight_layout();savefig('resilience')
np.savez(OUT/'resilience.npz',q=q,random_curves=random_curves,target=target,target_order=order)
with (OUT/'resilience.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['removed_fraction','random_mean','random_sample_sd','adaptive_degree']);w.writerows(zip(q,mean,sd,target))
summary['attack']={'trials':50,'seed':SEED,'q_half_random':float(q[np.flatnonzero(mean<=.5)[0]]),'q_half_target':float(q[np.flatnonzero(target<=.5)[0]]),'at_10_percent':{'q':float(q[404]),'random':float(mean[404]),'target':float(target[404])}}
summary['environment']={'python':platform.python_version(),'networkx':nx.__version__,'numpy':np.__version__}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
