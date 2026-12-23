from base import *
import glob,os
L={}
for f in sorted(glob.glob(Q+'vint/*.csv')):
    d=pd.Timestamp(os.path.basename(f)[:-4]); e=pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0].dropna(); L[d]=(d-e.index[-1]).days
L=pd.Series(L); print(len(L)); print(pd.crosstab(L.index.year,L.clip(upper=10)).to_string())
