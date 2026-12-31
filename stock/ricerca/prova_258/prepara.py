"""Prova 258: ricostruisce le righe sul conto (codice della 188), controllo 1, e salva le matrici di allenamento.
Uso: python3 -m stock.ricerca.prova_258.prepara"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_258 import comune as co
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_188 import prova as P8


def allenamento():
    B = I.leggi("sviluppo")
    assert B.g.max() <= co.FINE, "allenamento oltre il 2024"
    np.save(co.D / "tr_X.npy", B[T.F].to_numpy("float32"))
    np.save(co.D / "tr_t.npy", (B.y - B.nspy).clip(-.05, .05).to_numpy("float32"))
    np.save(co.D / "tr_ok.npy", B.y.notna().to_numpy())
    np.save(co.D / "tr_g.npy", B.g.to_numpy("datetime64[ns]"))
    print("allenamento: righe", len(B), B.g.min().date(), B.g.max().date())


def righe():
    X = P8.pannello_completo()
    assert X["K"].max() <= co.FINE, "calendario oltre il 2024"
    pd.Series(X["K"]).to_frame("g").to_parquet(co.D / "calendario.parquet")
    vol = X["P"]["Volume"]
    L = []
    for gr in (500, 1500):
        z = P8.righe(X, gr)
        mi = pd.MultiIndex.from_frame(z[["g", "sim"]])
        L.append(z.assign(volume=vol.stack().reindex(mi).to_numpy(), gr=gr))
    Z = pd.concat(L, ignore_index=True)
    assert Z.g.max() <= co.FINE, "righe oltre il 2024"
    Z.to_parquet(co.D / "righe.parquet")
    return Z


def controllo1(Z):
    V = pd.read_parquet(co.DATI / "p176d" / "tavola.parquet", columns=["g", "sim"])
    ok = len(V) == len(Z) and bool((V.g.to_numpy() == Z.g.to_numpy()).all() and (V.sim.to_numpy() == Z.sim.to_numpy()).all())
    pd.DataFrame([dict(righe_tavola=len(V), righe_ricostruite=len(Z), stessi_giorni_titoli_ordine=ok)]).to_csv(co.RIS / "controllo1.csv", index=False)
    print("controllo 1:", len(V), len(Z), ok)
    assert ok, "controllo 1 FALLITO"


if __name__ == "__main__":
    controllo1(righe())
    allenamento()
