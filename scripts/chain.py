"""Join months, work out UTC times from the schedule itself, order each aircraft's day, save one frame."""
import pandas as pd,numpy as np,glob,sys
from collections import defaultdict,deque
W=sys.argv[1]
L=[pd.read_pickle(f) for f in sorted(glob.glob(W+'/20*.pkl'))]
D=pd.concat([d.astype({c:'object' for c in d.select_dtypes('category')}) for d in L],ignore_index=True)
D=D.drop_duplicates(['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','CRSDepTime'])
hm=lambda s:(s//100)*60+s%100
D['dep']=hm(D.CRSDepTime); arr=hm(D.CRSArrTime)
# zone gap dest-origin, minutes, rounded to 60
g=((arr-D.dep-D.CRSElapsedTime+720)%1440-720); D['gap']=(g/60).round()*60
day=(D.FlightDate-D.FlightDate.min()).dt.days.values; D['day']=day
E=D.dropna(subset=['gap']).groupby(['day','Origin','Dest']).gap.median().reset_index()
off={}
for dd,x in E.groupby('day'):
    adj=defaultdict(list)
    for o,t,v in zip(x.Origin,x.Dest,x.gap): adj[o].append((t,v)); adj[t].append((o,-v))
    seen={'ATL':0}; q=deque(['ATL'])
    while q:
        o=q.popleft()
        for t,v in adj[o]:
            if t not in seen: seen[t]=seen[o]+v; q.append(t)
    for k,v in seen.items(): off[dd,k]=v
o=pd.Series(off); o.index.names=['day','Origin']
D=D.merge(o.rename('off').reset_index(),how='left',on=['day','Origin']); print('no zone',D.off.isna().sum())
D['off']=D.off.fillna(0); D['utc']=D.day*1440+D.dep-D.off            # Atlanta-clock minutes
D['opday']=np.where(D.dep<180,D.day-1,D.day)
D['late']=(D.DepDelay>=15); D['alate']=(D.ArrDelay>=15)
D=D.sort_values(['Tail_Number','opday','utc'],kind='stable').reset_index(drop=True)
D.to_pickle(W+'/all.pkl')
F=D[D.Tail_Number.notna()&(D.Cancelled==0)].copy(); k=[F.Tail_Number,F.opday]
F['leg']=F.groupby(k).cumcount()+1; F['legs']=F.groupby(k).leg.transform('max')
p=F.groupby(k)[['Dest','ArrDelay','utc','CRSElapsedTime']].shift()
F['joined']=(p.Dest==F.Origin); F['turn']=F.utc-p.utc-p.CRSElapsedTime; F['prev']=p.ArrDelay
n=F.leg>1; print('rows',len(D),'cancelled',D.Cancelled.mean().round(4),'no tail',D.Tail_Number.isna().sum(),'diverted',int(D.Diverted.sum()))
print('legs joined to previous destination',F.joined[n].mean().round(4)); print('turn min',F.turn[n&F.joined].quantile([.001,.01,.1,.5,.9]).to_dict())
print('dep late15',F.late.mean().round(4),'arr late15',F.alate.mean().round(4))
A=F[F.legs>=3]; f=A[A.leg==1].set_index(['Tail_Number','opday']); r=A[A.leg>1]
R=r.groupby(['Tail_Number','opday']).late.agg(['sum','mean','size']).join(f[['DepDelay','ArrDelay','late','legs']])
b=pd.cut(R.DepDelay,[-999,14.9,29.9,59.9,119.9,9999],labels=['<15','15-29','30-59','60-119','120+'])
print(R.groupby(b,observed=True).agg(days=('sum','size'),later_late=('sum','mean'),share=('mean','mean'),legs=('size','mean')).round(3))
print('any later late',R.groupby('late')['sum'].apply(lambda s:(s>0).mean()).round(3).to_dict())
A2=A[A.leg<=7]; print(A2.groupby([A2.groupby(['Tail_Number','opday']).late.transform('first'),'leg']).late.mean().unstack(0).round(3))
c=['CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']; s=F[c].sum(); print((s/s.sum()).round(3).to_dict())
q=F[n&F.joined&(F.prev>=15)]; print('next late by scheduled turn when inbound 15+ late'); print(q.groupby(pd.cut(q.turn,[0,40,50,60,75,90,120,180,600])).late.agg(['size','mean']).round(3))
F.to_pickle(W+'/flown.pkl')
