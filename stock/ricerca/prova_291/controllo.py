"""Controlli sui dati della prova 291, prima di ogni rendimento (nessun prezzo successivo viene letto, salvo l'ultimo giorno di barre per chi sparisce).
Uso: python3 -m stock.ricerca.prova_291.controllo [seme]"""
import sys
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.prova_291.dati import C, FINE, calendario


def scelte(U):
    x = U[~U.fuori_nota].sort_values(["g", "misura", "dol"], ascending=[True, False, False])
    return x.groupby("g").head(50), x.groupby("g").tail(50)


def main(seme=291):
    U = pd.read_parquet(C / "universo.parquet")
    su, giu = scelte(U)
    K = calendario().index
    b = barre(["col", "simbolo", "data", "c_r", "c_a"]); b = b[b.data <= FINE]
    vita = b.groupby("col").data.max()
    for nome, s in (("comprate", su), ("vendute_C", giu)):
        fine = s.col.map(vita)
        dopo = s.g.map({g: (K[(K.year == g.year + 1) & (K.month == 4)][-1] if g.year < 2024 else K[-1]) for g in s.g.unique()})
        sparite = s[fine < dopo]
        poi = s[fine < K[-1]]
        print(f"{nome}: scelte {len(s)} | sparite nell'anno tenuto {len(sparite)} | uscite dalla borsa (o serie finita) entro 2024 {len(poi)}")
        sparite.assign(ultimo=fine[sparite.index])[["g", "col", "cik", "nome", "c_r", "ultimo"]].to_csv(C / f"sparite_{nome}.csv", index=False)
    x = U[U.fuori_nota]
    print("fuori per la nota sul numero di azioni:", len(x), "su", len(U), "| sotto 1 milione", int(((x.azioni < 1e6) | (x.media < 1e6)).sum()),
          "| di cui sarebbero state nelle 50 alte:", int(sum((x[x.g == g].misura > su[su.g == g].misura.min()).sum() for g in su.g.unique())),
          "| senza media (tenute):", int(U.senza_media.sum()), "di cui fra le comprate", int(su.senza_media.sum()))
    x.sort_values("misura", ascending=False)[["g", "simbolo", "nome", "azioni", "media", "fonte", "misura"]].to_csv(C / "fuori_nota.csv", index=False)
    # salti di correzione non spiegati fra la data del numero e il prezzo
    k = []
    for c, y in b[b.col.isin(set(su.col))].groupby("col"):
        y = y.sort_values("data").set_index("data"); r = y.c_a / y.c_r; j = np.log(r / r.shift())
        for z in su[su.col == c].itertuples():
            w = j[(j.index > z.data_azioni) & (j.index <= z.v)]
            if (w.abs() > np.log(1.4)).any() and z.fraz == 1:
                k.append((z.g.year, z.simbolo, round(float(np.exp(w[w.abs().idxmax()])), 3)))
    print("comprate con un salto oltre 1,4 non spiegato da un frazionamento:", len(k), k[:12])
    print("comprate col numero di azioni più vecchio di 6 mesi:", int(((su.v - su.data_azioni).dt.days > 183).sum()), "| data prima del 2016:", int((su.data_azioni < "2016-01-04").sum()))
    cols = ["g", "simbolo", "nome", "form", "period", "rs", "rs_prima", "rs_escl", "in_corso", "azioni", "data_azioni", "media", "fonte", "fraz", "c_r", "valore", "misura", "sic"]
    caso = su.sample(20, random_state=seme)
    alte = su.nlargest(20, "misura")
    for nome, t in ((f"caso_{seme}", caso), ("alte", alte)):
        t = t[cols].copy(); t["g"] = t.g.dt.year
        for c in ("rs", "rs_prima", "rs_escl", "in_corso", "azioni", "media", "valore"):
            t[c] = (t[c] / 1e6).round(1)
        t["nome"] = t.nome.str[:28]; t["data_azioni"] = t.data_azioni.dt.strftime("%y%m%d"); t["misura"] = t.misura.round(3)
        t.to_csv(C / f"controllo_{nome}.csv", index=False)


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:]))
