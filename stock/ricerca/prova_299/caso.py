"""Prova 299: segnale rimescolato, 100 giri (V2). Stessi giorni t dei segnali veri, serie a caso con mediana degli scambi di almeno 2 milioni e chiusura non corretta fra 5 e 15 $.
Uso: python3 -m stock.ricerca.prova_299.caso"""
import json
import numpy as np, pandas as pd
from stock.ricerca.prova_299 import casi as Z
from stock.ricerca.prova_299 import motore as Mo
from stock.ricerca.prova_299.prova import Acquisti, numeri, criterio, registra


def main():
    M = Mo.Mercato(); A = Acquisti(M)
    seg = pd.read_csv(Z.D / "segnali.csv", parse_dates=["data"])
    b = M.b
    u = b[b.data.isin(set(seg.data)) & (b.dv >= 2e6) & (b.c_r >= 5) & (b.c_r <= 15)][["col", "simbolo", "data", "dv"]].reset_index(drop=True)
    u = Z.classifica(u); u = u[u.motivo == ""][["col", "data", "dv"]].reset_index(drop=True)
    quanti = seg.data.value_counts().sort_index()
    gruppi = {d: x.index.to_numpy() for d, x in u.groupby("data")}
    K = M.K[121:]; spy = M.spy.iloc[121:]; cont = pd.Series(M.cont[121:], index=K)
    rng = np.random.default_rng(299); R = []
    registra("V2-rimescolato", 5, 20, 5, "avviata", "100 giri, seme 299")
    for giro in range(100):
        scelti = np.concatenate([rng.choice(gruppi[d], size=min(n, len(gruppi[d])), replace=False) for d, n in quanti.items()])
        r, c, _ = Mo.simula(M, u.loc[scelti], 5, 20, A)
        m = numeri(r, spy, cont)
        R.append(dict(giro=giro, annuo=m["annuo"], totale=m["totale"], discesa=m["discesa"], criterio=criterio(m), operazioni=c["operazioni"], finite=c["finite"]))
    d = pd.DataFrame(R); d.to_csv(Z.QUI / "rimescolato.csv", index=False)
    vero = json.loads((Z.QUI / "esiti.json").read_text())["V2"]["numeri"]
    registra("V2-rimescolato", 5, 20, 5, "calcolata", f"criterio passa {int(d.criterio.sum())} su 100")
    print("candidati", len(u), "minimo per giorno", min(len(g) for g in gruppi.values()), "passa", int(d.criterio.sum()))
    print(d.annuo.describe().round(4).to_dict()); print("giri sotto la V2 vera", int((d.annuo < vero["annuo"]).sum()), "discesa mediana", round(d.discesa.median(), 4))


if __name__ == "__main__":
    main()
