"""Chains, turn bands and the star-schema CSVs for Power BI."""
import pandas as pd,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor
W,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True)
D=pd.read_pickle(W+'/all.pkl')
F=pd.read_pickle(W+'/flown.pkl')[['leg','legs','joined','turn','prev']]
D=D.join(F); D['leg']=D.leg.fillna(0).astype(int); j=D.joined.fillna(False).astype(bool)
aff=D.late|D.alate; kn=D.late&j&(D.prev>=15)
D['Type']=np.select([D.Cancelled==1,kn,aff],['Cancelled','Knock-on','Fresh'],'On time')
# a knock-on flight belongs to the chain of the flight before it
flown=D[D.leg>0]; root=np.where(flown.Type=='Knock-on',np.nan,flown.index); D.loc[flown.index,'root']=pd.Series(root,flown.index).ffill()
kids=D[D.Type=='Knock-on'].groupby('root').size(); D['Caused']=0; D.loc[kids.index.astype(int),'Caused']=kids.values
assert D.Caused.sum()==(D.Type=='Knock-on').sum() and (D.Type[kids.index.astype(int)]=='Fresh').all()
fr=D[D.Type=='Fresh']; print(D.Type.value_counts().to_dict()); print('fresh that caused 1+',(fr.Caused>0).mean().round(4),'mean',fr.Caused.mean().round(4),'max',fr.Caused.max())
print('fresh by hour',fr.groupby(fr.dep//180*3).Caused.agg(['size','mean']).round(3).to_dict())
x=fr.groupby('Origin').Caused.agg(['size','sum','mean']).sort_values('sum',ascending=False); print(x.head(8).round(2))
D['TurnBand']=np.where(j&(D.turn>0),pd.cut(D.turn,[0,40,50,60,75,90,120,99999],labels=['Up to 40','41-50','51-60','61-75','76-90','91-120','Over 120']).astype(object),'None')
first=D[D.leg==1].set_index(['Tail_Number','opday']).late; D['FirstLate']=pd.MultiIndex.from_arrays([D.Tail_Number,D.opday]).map(first.to_dict()); D['FirstLate']=D.FirstLate.map({True:'Late',False:'On time'}).fillna('Unknown')
al=sorted(D.Reporting_Airline.unique()); ap=pd.concat([D[['Origin','OriginCityName','OriginState']].set_axis(['Airport','City','State'],axis=1),D[['Dest','DestCityName','DestState']].set_axis(['Airport','City','State'],axis=1)]).drop_duplicates('Airport').sort_values('Airport').reset_index(drop=True); print('airlines',al,'airports',len(ap),'tails',D.Tail_Number.nunique())
ap.insert(0,'AirportId',ap.index+1); ap.to_csv(O+'/Airports.csv',index=False); m=ap.set_index('Airport').AirportId
# aircraft-days with a long chain, for the aircraft page
lg=fr[fr.Caused>=6].sort_values('Caused',ascending=False).drop_duplicates(['Tail_Number','opday']); print('long chains',len(lg),lg.Caused.value_counts().to_dict())
lg=lg.reset_index(drop=True); lg['DayId']=lg.index+1; dt=D.FlightDate.min()+pd.to_timedelta(lg.opday,'D')
lg['Label']=lg.Caused.astype(str)+' flights, '+lg.Tail_Number.astype(str)+', '+dt.dt.strftime('%d %b %Y')
lg['Start']=lg.Origin; lg[['DayId','Label','Caused','Start']].to_csv(O+'/AircraftDays.csv',index=False)
D['DayId']=pd.MultiIndex.from_arrays([D.Tail_Number,D.opday]).map(lg.set_index(['Tail_Number','opday']).DayId.to_dict()); D['DayId']=D.DayId.fillna(0).astype(int)
z=D[D.DayId==1]; print(lg.head(3)[['Label','Start']].to_string()); print(z[['leg','Origin','Dest','CRSDepTime','DepDelay','ArrDelay','Type','LateAircraftDelay']].to_string())
c=['CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']; I=lambda s:s.round().astype('Int32')
T=pd.DataFrame({'Date':D.FlightDate.dt.strftime('%Y-%m-%d'),'Airline':D.Reporting_Airline,'OriginId':D.Origin.map(m),'DestId':D.Dest.map(m),'From':D.Origin,'To':D.Dest,'DayId':D.DayId,'Tail':D.Tail_Number,'FlightNo':D.Flight_Number_Reporting_Airline,'DepHour':D.dep//60%24,'DepTime':D.CRSDepTime,'Leg':D.leg,'DepDelay':I(D.DepDelay),'ArrDelay':I(D.ArrDelay),'Type':D.Type,'Caused':D.Caused,'InboundLate':np.where(~j,'None',np.where(D.prev>=15,'Late','On time')),'TurnBand':D.TurnBand,'FirstLate':D.FirstLate,'CancelCode':D.CancellationCode,**{k:I(D[k].where(D[k]>0)) for k in c}})
ym=T.Date.str[:7]
with ThreadPoolExecutor(4) as p: list(p.map(lambda g:g[1].to_csv(f'{O}/Flights_{g[0]}.csv',index=False),list(T.groupby(ym))))
print(len(T),sum(os.path.getsize(O+'/'+f) for f in os.listdir(O))//10**6,'MB')
