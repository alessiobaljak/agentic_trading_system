"""Prova 144: confronto dei soli PREZZI (nessun rendimento) fra la serie Alpaca per simbolo e le fonti che hanno confermato il simbolo:
archivio della 134 (chiusura in D) e «fails» (prezzo del giorno prima). Lancio: python3 -B -W ignore -m stock.ricerca.prova_144.controllo_dati"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_144 import copertura as C, eventi as EV


def main():
    cal = EV.P70.calendario()
    ev = EV.prepara(cal)
    serie, cal134 = C.serie_134({e["simbolo"] for e in ev if e["simbolo"]})
    ftd = C.leggi_ftd()
    per_s = {s: g for s, g in ftd.groupby("simbolo")}
    righe = []
    for e in ev:
        if e["sym"] is None:
            continue
        s, g = e["simbolo"], cal[e["D"]]
        a = e["sym"]["Cr"][e["D"]]
        D134 = int(cal134.searchsorted(g))
        rap = []
        for p, c in serie.get(s, []):
            i = int(np.searchsorted(p, D134))
            if i < len(p) and p[i] == D134:
                rap.append(float(a / c[i]))
        sc134 = min((abs(r - 1) for r in rap), default=np.nan)
        scf = np.nan
        h = per_s.get(s)
        if h is not None:
            h = h[(h["data"] <= g) & (h["data"] > g - pd.Timedelta(days=90))].dropna(subset=["prezzo"])
            x = []
            for d, q in zip(h["data"], h["prezzo"]):
                i = int(np.searchsorted(e["sym"]["pos"], cal.searchsorted(d))) - 1
                if i >= 0 and q > 0:
                    x.append(abs(e["sym"]["Cr"][e["sym"]["pos"][i]] / q - 1))
            scf = float(np.median(x)) if x else np.nan
        righe.append((e["nome"], s, g.date(), e["inchiodato"], round(float(a), 3), sc134, scf))
    d = pd.DataFrame(righe, columns=["societa", "simbolo", "D", "inchiodato", "chiusura_D", "scarto_134", "scarto_fails"])
    d.to_csv(C.QUI / "risultati" / "confronto_prezzi.csv", index=False)
    print("eventi coperti", sum(bool(e["simbolo"]) for e in ev), "validi", len(d), "inchiodati", int(d.inchiodato.sum()))
    print(pd.Series([e["scartato"] for e in ev if e["simbolo"] and e["scartato"]]).value_counts().to_string())
    print("senza confronto 134", int(d.scarto_134.isna().sum()), "senza fails", int(d.scarto_fails.isna().sum()),
          "senza nessuno", int((d.scarto_134.isna() & d.scarto_fails.isna()).sum()))
    male = d[~((d.scarto_134 <= 0.05) | (d.scarto_fails <= 0.05)) & ~(d.scarto_134.isna() & d.scarto_fails.isna())]
    print("nessuna fonte entro 5%:", len(male), "di cui inchiodati", int(male.inchiodato.sum()))
    print(male.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
