"""Prova 039: operazioni a caso (seme fisso) rifatte a mano dai minuti, senza le funzioni di prova_039. Stampa solo a schermo."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_039 import prova_039 as p

NY = "America/New_York"
SCELTE = [("EURUSD", "A", 1, None), ("GBPJPY", "A", -1, None), ("EURUSD", "A", None, "protezione"), ("GBPJPY", "B", None, "notte")]


def utc(x):
    return pd.Timestamp(np.datetime64(int(x), "m"))


def ny(x):
    return utc(x).tz_localize("UTC").tz_convert(NY)


def main():
    sorte = np.random.default_rng(39)
    for coppia, versione, lato, tipo in SCELTE:
        t = pd.read_pickle(p.CASA / f"casi_{coppia}.pkl")
        t = t[(t["stato"] == "eseguito") & (t["versione"] == versione) & (t["molt"] == 1)]
        if lato:
            t = t[t["lato"] == lato]
        if tipo == "protezione":
            t = t[t["esito"] == "protezione"]
        if tipo == "notte":
            t = t[t["notte_pagata"] < 0]
        r = t.iloc[int(sorte.integers(len(t)))]
        m = dati.minuti(coppia)
        ore = 1 if versione == "A" else 4
        fine = utc(r["fine"])
        l = ny(r["fine"]).tz_localize(None)
        # le tre candele: dalle (fine - 3 passi) alla fine
        print(f"== {coppia} {versione} lato {int(r['lato'])} segnale fine {ny(r['fine']):%a %d/%m/%Y %H:%M} NY")
        c3 = []
        for k in (3, 2, 1):
            a = (l - pd.Timedelta(hours=k * ore)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
            f = m[(m.index >= a) & (m.index < a + pd.Timedelta(hours=ore))]
            c3.append((f["o"].iloc[0], f["h"].max(), f["l"].min(), f["c"].iloc[-1], len(f)))
            print("  candela o h l c minuti:", " ".join(f"{v:.5f}" for v in c3[-1][:4]), c3[-1][4])
        # le 20 candele valide prima della seconda
        ind = m.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
        h = m.groupby(ind.floor("h")).agg({"h": "max", "l": "min", "o": "size"})
        if ore == 4:
            h = h.assign(n=(h["o"] >= 15).astype(int)).groupby(h.index.floor("4h")).agg({"h": "max", "l": "min", "n": "sum"})
            h = h[h["n"] == 4]
        else:
            h = h[h["o"] >= 15]
        inizio2 = l - pd.Timedelta(hours=2 * ore) + pd.Timedelta(hours=7)
        media = (h["h"] - h["l"])[h.index < inizio2].iloc[-20:].mean()
        su = r["lato"] == 1
        c1, c2, cc = c3
        livello = (c1[1] + cc[2]) / 2 if su else (cc[1] + c1[2]) / 2
        prot = c1[2] - 0.1 * media if su else c1[1] + 0.1 * media
        meta = livello + 2 * (livello - prot)
        vuoto = (cc[2] - c1[1]) if su else (c1[2] - cc[1])
        print(f"  m {media:.5f} forza {(c2[1]-c2[2])/media:.2f} vuoto {vuoto/media:.2f} metà {livello:.5f} protezione {prot:.5f} obiettivo {meta:.5f}")
        entra = utc(r["entrata"])
        d = float(spese.differenza(coppia, [entra])[0])
        prima = m[(m.index >= fine + pd.Timedelta(minutes=5)) & (m.index <= entra)]
        if su:
            soglia = livello * (1 - spese.scarto(coppia)) / (1 + d)
            print(f"  ordine dalle {prima.index[0]:%H:%M} UTC; vendita deve scendere a {soglia:.5f}; minimi prima: {prima['l'].iloc[:-1].min():.5f}, nel minuto {entra:%d/%m %H:%M}: {prima['l'].iloc[-1]:.5f}; differenza {d:.6f}")
        else:
            soglia = livello * (1 + spese.scarto(coppia))
            print(f"  ordine dalle {prima.index[0]:%H:%M} UTC; vendita deve salire a {soglia:.5f}; massimi prima: {prima['h'].iloc[:-1].max():.5f}, nel minuto {entra:%d/%m %H:%M}: {prima['h'].iloc[-1]:.5f}; differenza all'entrata {d:.6f}")
        esce = utc(r["uscita"])
        riga = m.loc[esce]
        dx = float(spese.differenza(coppia, [esce])[0])
        tenuta = m[(m.index >= entra) & (m.index < esce)]
        toccata = (tenuta["l"] <= prot).any() if su else (tenuta["h"] * (1 + dx) >= prot).any()
        print(f"  uscita {ny(r['uscita']):%d/%m %H:%M} NY esito {r['esito']}; minuto o h l {riga['o']:.5f} {riga['h']:.5f} {riga['l']:.5f}; protezione toccata prima: {bool(toccata)}")
        s = spese.scarto(coppia)
        if r["esito"] == "obiettivo":
            prezzo = meta
        elif r["esito"] == "protezione":
            prezzo = min(prot, riga["o"]) * (1 - s) if su else max(prot, riga["o"] * (1 + dx)) * (1 + s)
        else:
            prezzo = riga["o"] * (1 - s) if su else riga["o"] * (1 + dx) * (1 + s)
        netto = int(r["lato"]) * (prezzo / livello - 1)
        print(f"  netto a mano {netto:.7f}, programma {r['netto_prezzo']:.7f} (scarto per 3 non applicato a mano)")
        a, b = ny(r["entrata"]) + pd.Timedelta(hours=7), ny(r["uscita"]) + pd.Timedelta(hours=7)
        g = pd.bdate_range(a.date(), b.date())[:-1] if a.date() != b.date() else pd.DatetimeIndex([])
        if len(g):
            tassi = spese.tassi().reindex(g, method="ffill")
            margine = max(spese.MARGINE.get(coppia[:3], 0.0075), spese.MARGINE.get(coppia[3:], 0.0075))
            quante = np.where(g.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
            v = (int(r["lato"]) * (tassi[coppia[:3]] - tassi[coppia[3:]]).to_numpy() - margine) / 360 * quante
            print(f"  notti {[str(x.date())[5:] for x in g]} quante {list(quante)}; tassi {coppia[:3]} {tassi[coppia[:3]].iloc[0]:.4f} {coppia[3:]} {tassi[coppia[3:]].iloc[0]:.4f}; a mano {v.sum():.7f}, programma {r['notte_pagata'] + r['notte_incassata']:.7f}")


if __name__ == "__main__":
    main()
