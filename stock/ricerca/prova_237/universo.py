"""Prova 237: i 30 di ogni anno (somma di chiusura grezza x volume dell'anno prima, barre a volume zero buttate, almeno 200 giorni) e le serie delle società scelte.
Una società che cambia simbolo si riconosce perché le barre grezze sono identiche. Uso: python3 -m stock.ricerca.prova_237.universo"""
import numpy as np
import pandas as pd
from pathlib import Path
from stock.ricerca.dati_comuni import DATI, elenco_titoli
from stock.ricerca.prova_237.fondi import e_fondo

QUI = Path(__file__).parent; P = DATI / "p237"


def leggi(y):
    d = pd.read_parquet(P / f"giorni_{y}.parquet"); d = d[d.v > 0]; d["giorno"] = pd.to_datetime(d.giorno)
    r = {s: g.set_index("giorno").sort_index()[["o", "h", "l", "c", "v"]] for s, g in d[d.tipo == "raw"].groupby("simbolo")}
    a = {s: g.set_index("giorno").sort_index()[["o", "h", "l", "c", "v"]] for s, g in d[d.tipo == "all"].groupby("simbolo")}
    return r, a


def stessa(x, z):
    j = x[["c", "v"]].join(z[["c", "v"]], how="inner", lsuffix="1", rsuffix="2")
    return len(j) > 40 and ((j.c1 == j.c2) & (j.v1 == j.v2)).mean() > .9


def scegli():
    nomi = elenco_titoli().set_index("simbolo").nome.to_dict(); attivi = set(elenco_titoli().query("stato=='active'").simbolo)
    E, societa, righe = [], [], []                      # societa: [simboli, raw, all]
    for y in range(2016, 2024):
        r, a = leggi(y); C = []
        for s, x in r.items():
            z = x[x.index.year == y]
            if len(z) >= 200 and not e_fondo(s): C.append((float((z.c * z.v).sum()), s in attivi, s, len(z)))
        C.sort(reverse=True); scelti = []
        for dollari, _, s, n in C:
            if any(stessa(r[s][r[s].index.year == y], r[t][r[t].index.year == y]) for t in scelti): continue
            scelti.append(s)
            if len(scelti) == 30: break
        for k, s in enumerate(scelti):
            trovata = next((i for i, S in enumerate(societa) if stessa(S[1], r[s])), None)
            if trovata is None: societa.append([{s}, r[s], a[s]]); trovata = len(societa) - 1
            else:
                S = societa[trovata]; S[0].add(s)
                if len(r[s]) >= len(S[1]): S[1], S[2] = r[s], a[s]
            z = r[s][r[s].index.year == y]
            righe.append((y + 1, k + 1, trovata, s, nomi.get(s, ""), float((z.c * z.v).sum()) / 1e9, len(z)))
    e = pd.DataFrame(righe, columns=["anno", "posto", "id", "simbolo", "nome", "miliardi_anno_prima", "giorni"])
    ultimo = e.sort_values("anno").groupby("id").simbolo.last().to_dict()
    e["societa"] = e.id.map(ultimo)
    assert len(set(ultimo.values())) == len(ultimo), "due società con lo stesso simbolo"
    S = {ultimo[i]: {"simboli": x[0], "raw": x[1], "all": x[2]} for i, x in enumerate(societa) if i in ultimo}
    return e, S


if __name__ == "__main__":
    e, S = scegli(); e.drop(columns="id").to_csv(QUI / "elenco.csv", index=False, float_format="%.1f")
    for y, g in e.groupby("anno"): print(y, " ".join(g.simbolo))
    print("società:", len(S), "| minimo del 30esimo (mld):", e.groupby("anno").miliardi_anno_prima.min().round(0).to_dict())
