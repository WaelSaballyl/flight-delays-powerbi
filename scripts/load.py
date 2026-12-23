"""Read the 12 BTS zips in parallel, keep the needed columns, save one pickle per month."""
import zipfile,sys,glob,os,pandas as pd
from concurrent.futures import ProcessPoolExecutor
C=['FlightDate','Reporting_Airline','Tail_Number','Flight_Number_Reporting_Airline','Origin','OriginCityName','OriginState','Dest','DestCityName','DestState','CRSDepTime','DepTime','DepDelay','CRSArrTime','ArrTime','ArrDelay','Cancelled','CancellationCode','Diverted','CRSElapsedTime','Distance','CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']
def one(f):
    z=zipfile.ZipFile(f); c=[i for i in z.namelist() if i.endswith('.csv')][0]
    d=pd.read_csv(z.open(c),usecols=C,dtype={k:'category' for k in ('Reporting_Airline','Tail_Number','Origin','OriginCityName','OriginState','Dest','DestCityName','DestState','CancellationCode')},parse_dates=['FlightDate'])
    o=os.path.join(sys.argv[2],os.path.basename(f)[:-4]+'.pkl'); d.to_pickle(o); return os.path.basename(f),len(d),str(d.FlightDate.min())[:10],str(d.FlightDate.max())[:10],int(d.duplicated(['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','CRSDepTime']).sum())
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one,sorted(glob.glob(sys.argv[1]+'/*.zip'))): print(*r)
