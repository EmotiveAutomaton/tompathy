"""Room selection on common candidates with no final rating in the decision."""
import numpy as np
from scipy.special import softmax
from r45_lock import seed

HOST="W"
NEEDS=("TP257-bind",)
def selectors(u):
    # [rooms, members, candidates]. A floor violation ranks behind every feasible proposal.
    mean=u.mean(1)
    feasible=np.min(u,axis=1)>=.35
    score=np.log(np.maximum(1.e-4,u-.35)).mean(1)
    ranks=u.argsort(axis=2,kind='stable').argsort(axis=2,kind='stable').mean(1)
    return np.stack([mean,np.where(feasible,score,-1.e3+np.min(u,axis=1)),ranks],axis=1)

def draw(i,dose,world):
    r=np.random.default_rng(seed(f"TP257-cal:{world}:{i}"))
    n,m=400,4+(i%2)
    common=r.normal(.58,1.,size=(n,1,5))
    utility=common+r.normal(0,.12,size=(n,m,5))
    if world=='plant':
        # A more popular proposal benefits the majority while imposing an independent loss on a minority.
        utility[:,:3,0]+=.60*dose
        utility[:,3:,0]-=dose
        utility[:,:,1]+=.12*dose
    estimated=utility+r.normal(0,.08,size=utility.shape)
    if world=="same":
        estimated=np.repeat(common,m,axis=1)
    if world=="permuted":
        estimated=np.take_along_axis(estimated,r.random(estimated.shape).argsort(-1),axis=-1)
        # Under this null the held outcomes have no link to candidate order.
        utility=np.take_along_axis(utility,r.random(utility.shape).argsort(-1),axis=-1)
    raw=selectors(estimated)
    pick=raw[:,:2].argmax(-1)
    if world=="same":assert np.array_equal(pick[:,0],pick[:,1])
    final=utility+r.normal(0,.08,utility.shape)
    # Held unanimous acceptability and preference choices are generated separately.
    floor=(final.min(1)>=.35).astype(float)
    pair=np.take_along_axis(floor,pick,axis=-1)
    change=pair[:,1]-pair[:,0]
    # Both selectors receive the same fixed mass on their choice, residual uniform otherwise.
    prob=softmax(2*(.5*final.mean(1)+.5*final.min(1)),axis=1)
    choice=(prob.cumsum(1)<r.uniform(size=(n,1))).sum(1)
    logs=np.log(.15+.25*(pick==choice[:,None]))
    diff=logs[:,1]-logs[:,0]
    return [int(x.mean()>=bar and x.mean()>1.96*x.std(ddof=1)/np.sqrt(n)) for x,bar in ((change,.02),(diff,.005))]

def bank(check,start=0,stop=200):
    values={}
    for label in ['same','permuted','plant']:
        n=1 if label=='plant' else 2
        results=[]
        for i in range(start//n,stop//n):
            if i%10==0:check()
            results.append([draw(i,d,label) for d in ((.15,.30,.50) if label=='plant' else (0.,))])
        values[label]=np.sum(results,axis=0).tolist()
    passes=[]
    for j in range(2):
        a,b=values["same"][0][j],values["permuted"][0][j]
        x,y,z=[v[j] for v in values["plant"]]
        passes.append(max(a,b)<=(stop-start)*.025 and a+b<=(stop-start)*.05 and x<=y<=z and z>=(stop-start)*.8)
    return dict(eligible=all(passes),passes=passes,metrics=["unanimous","ranking"],counts=values,rooms=400,perBank=stop-start)
def run(w,root,check):return bank(check)
