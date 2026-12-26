"""Riaddestra una volta l'anno i modelli della notte fra azioni (176 V2 e 175 T5) per l'anno nuovo, con le stesse impostazioni di prova_176/insieme.py e prova_176/prova.py.
I dati della ricerca arrivano fino a una certa data: le notti che mancano si rifanno con lo stesso codice del paper (notte_t5.decidi) e si controllano su tre notti gia' note.
Come nella ricerca l'allenamento lascia fuori le ultime 5 notti dell'anno: per il 2027 l'ultima notte usata e' il 23/12/2026.
Uso: python3 -m stock.paper.riaddestra dati 2027 | modelli 2027 [semi, normalmente 5]      (scrive modelli/v2_2027.joblib e t5_2027.joblib, mai sopra un file che c'e')"""
import sys
from datetime import datetime
import joblib
import numpy as np, pandas as pd
from stock.paper import notte_t5 as N
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I

NOTE = 3                                                 # notti gia' note rifatte per controllo
COL = ["g", "sim", "y", "nspy"] + T.F


def file_notti(anno): return Q.DATI / f"riaddestra_{anno}.parquet"


def ultima_notte(cal, anno):
    """L'ultima notte dell'allenamento: la sesta dalla fine dell'anno prima (stessa regola della ricerca, gt[-6])."""
    x = cal[cal.year < anno]; return x[-6]


def confronto(nuove, note):
    """Quanto le righe rifatte somigliano a quelle della ricerca sulle stesse notti: quota di righe in comune e legame colonna per colonna."""
    m = nuove.merge(note, on=["g", "sim"], suffixes=("", "_r")); return {"in comune": len(m) / max(len(note), 1), **{k: float(np.corrcoef(m[k].fillna(0), m[k + "_r"].fillna(0))[0, 1]) for k in ["y"] + [c for c in T.F if m[c + "_r"].std() > 0]}}


def dati(anno):
    from stock.ricerca.vault import aperta
    assert aperta(176); note = I.leggi("chiuso"); note = note[note.y.notna()]; cal = N.calendario(N._limite(datetime.now(N.NY))).index; fine = ultima_notte(sedute(anno), anno)
    assert fine < cal[-1], f"la notte del {fine:%d/%m/%Y} non e' ancora conclusa"
    vecchie = np.sort(note.g.unique())[-NOTE:]; notti = [g for g in cal if g >= pd.Timestamp(vecchie[0]) and g <= fine]; print("notti da rifare", [f"{g:%d/%m}" for g in notti]); L = []; N.decidi(notti, datetime.now(N.NY), salva=False, tavola=L); W = L[0]; W["gr"] = (W.gruppo != "grandi").astype(int)
    c = confronto(W[W.g.isin(vecchie)][COL], note[note.g.isin(vecchie)][COL]); print("controllo sulle notti note", {k: round(v, 4) for k, v in c.items()}); assert c["in comune"] > .85 and min(v for k, v in c.items() if k != "in comune") > .95, "le righe rifatte non somigliano a quelle della ricerca"
    W = W[W.g > pd.Timestamp(vecchie[-1])]; W[COL + ["gr"]].to_parquet(file_notti(anno)); print("righe nuove", len(W), W.groupby(["g", "gr"]).size().unstack().to_string())


def sedute(anno):
    """Le sedute dell'anno prima: quelle gia' fatte piu' quelle che mancano (giorni feriali senza le feste)."""
    from stock.demo2.esegui import giorni_borsa
    return pd.DatetimeIndex([pd.Timestamp(d) for d in giorni_borsa(pd.Timestamp(f"{anno-1}-01-01").date(), pd.Timestamp(f"{anno}-01-01").date())])


def tutte(anno):
    B = pd.concat([I.leggi("sviluppo"), I.leggi("chiuso")], ignore_index=True)[COL + ["gr"]]; B = B[B.y.notna()].drop_duplicates(["g", "sim", "gr"]); X = pd.read_parquet(file_notti(anno)); fine = ultima_notte(sedute(anno), anno)
    B = pd.concat([B, X[X.g > B.g.max()]], ignore_index=True); B = B[(B.g <= fine) & B.y.notna()].reset_index(drop=True); assert B.g.max() == fine, (B.g.max(), fine); return B


def modelli(anno, semi=5):
    from sklearn.ensemble import HistGradientBoostingRegressor
    B = tutte(anno); print("righe", len(B), "fino al", B.g.max().date(), flush=True)
    for nome, D in (("v2", B), ("t5", B[B.gr == 0])):
        f = N.QUI / "modelli" / f"{nome}_{anno}.joblib"; assert not f.exists(), f"{f} c'e' gia'"
        t = (D.y - D.nspy).clip(-.05, .05).to_numpy("float32"); X = D[T.F].to_numpy("float32") if nome == "v2" else D[T.F].astype("float32")
        L = [HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t) for s in range(1, semi + 1)]; joblib.dump(L, f, compress=3); print(f.name, len(D), "righe,", len(L), "modelli", flush=True)


if __name__ == "__main__": {"dati": dati, "modelli": modelli}[sys.argv[1]](*[int(x) for x in sys.argv[2:]])
