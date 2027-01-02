# cambiando l'ultimo anno le serie di prima restano identiche? (come succedera' nel giudizio)
import shutil, numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
vera=ar.FINE; ar.FINE=pd.Timestamp("2019-12-31"); ar.DOPO=ar.FINE+pd.Timedelta(days=1); ar.ANNI,ar.STORIA=range(2016,2020),range(2013,2020)
from forex.ricerca.prova_087 import flussi, prezzi, ricette
flussi.CARTELLA=ar.DATI/"p087"/"flussi_2020"; prezzi.CARTELLA=ar.DATI/"p087"/"mio"/"prezzi_prova"; shutil.rmtree(prezzi.CARTELLA,ignore_errors=True)
for n in (1,2,3):
    y=ricette.calcola(n)["serie"]; v=pd.read_csv(ricette.CARTELLA/f"serie_ricetta_{n}.csv",index_col=0,parse_dates=True)["netto"]; print(n,"fine",y.index[-1].date(),"differenza massima sul 2016-2019",f"{np.abs(y-v.reindex(y.index)).max():.1e}",flush=True)
shutil.rmtree(prezzi.CARTELLA)
