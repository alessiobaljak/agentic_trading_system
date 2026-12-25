"""Controllo dei dati (non è una versione): le mensili rifatte con le sole barre al posto delle aste, per vedere quanto pesano i prezzi d'asta lontani dalla barra.
Uso: python3 -m stock.ricerca.prova_187.bis_controllo_barre"""
import shutil
import numpy as np, pandas as pd
from stock.ricerca.prova_184 import prova as P
from stock.ricerca.prova_187 import bis_prova as BP


def main():
    vero = BP.prezzi_partenza
    def barre():
        px = vero(); C = px["chiusure"].reindex(px["cal"]); r = C / C.shift(1) - 1
        px["notte"], px["giorno"] = r, r * 0; return px
    BP.prezzi_partenza = barre; dest = BP.RIS; tmp = BP.D / "barre"; tmp.mkdir(exist_ok=True); BP.RIS = tmp; BP.mensili(); BP.RIS = dest
    a = pd.read_csv(dest / "serie_mensili.csv.gz", index_col=0, parse_dates=True); b = pd.read_csv(tmp / "serie_mensili.csv.gz", index_col=0, parse_dates=True)
    R = pd.DataFrame([dict(serie=c, annuo_aste=P.annuo(a[c].dropna()), annuo_barre=P.annuo(b[c].dropna()), discesa_aste=P.discesa(a[c].dropna()), discesa_barre=P.discesa(b[c].dropna()), giorno_piu_diverso=float((a[c] - b[c]).abs().max())) for c in a])
    R.to_csv(dest / "controllo_barre.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False)); shutil.rmtree(tmp)


if __name__ == "__main__": main()
