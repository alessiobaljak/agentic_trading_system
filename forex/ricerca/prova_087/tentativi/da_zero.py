# rifaccio tutto da una cartella vuota, come fara' chi giudica: scarico, prezzi, conto; confronto con le serie salvate
import shutil, pandas as pd, numpy as np
from forex.ricerca.prova_087 import flussi, prezzi, ricette
flussi.CARTELLA=flussi.ar.DATI/"p087"/"mio"/"zero_flussi"; prezzi.CARTELLA=flussi.ar.DATI/"p087"/"mio"/"zero_prezzi"
for c in (flussi.CARTELLA,prezzi.CARTELLA): shutil.rmtree(c,ignore_errors=True)
for n in (1,2,3):
    y=ricette.calcola(n)["serie"]; v=pd.read_csv(ricette.CARTELLA/f"serie_ricetta_{n}.csv",index_col=0,parse_dates=True)["netto"]; print(n,"differenza massima",float(np.abs(y.to_numpy()-v.to_numpy()).max()),"giorni",len(y),"file scaricati",len(list(flussi.CARTELLA.glob("*.gz"))),flush=True)
shutil.rmtree(prezzi.CARTELLA); shutil.rmtree(flussi.CARTELLA)
