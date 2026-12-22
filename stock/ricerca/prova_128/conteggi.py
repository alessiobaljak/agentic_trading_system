"""Prova 128, verifica: SOLO conteggi dei segnali (nessun rendimento). Serve a vedere se il tetto di 30 posizioni lavora sempre,
cioè se le due letture del tetto danno portafogli diversi. Lanciare dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.conteggi"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.prova_128.scarica_prezzi import DATI, acquisti_con_carica

MAX = 30


def universo():
    b = pd.read_csv(DATI / "barre_raw.csv.gz", dtype={"simbolo": str}, keep_default_na=False, parse_dates=["data"])
    cal = pd.DatetimeIndex(sorted(b["data"].unique()))
    close = b.pivot(index="data", columns="simbolo", values="chiusura").reindex(cal).astype(float)
    b["dollari"] = b["chiusura"].astype(float) * b["volume"].astype(float)
    dol = b.pivot(index="data", columns="simbolo", values="dollari").reindex(cal)
    ok = (close >= 5) & (dol.rolling(20, min_periods=20).median() >= 2e6)
    return cal, ok


def eventi(d, tipo):
    out = []
    for s, g in d.sort_values("fd").groupby("simbolo"):
        giorno, nomi, val, fd, tit = g["giorno"].to_numpy(), g["Insider Name"].to_numpy(), g["valore"].to_numpy(), g["fd"].to_numpy(), g["Title"].to_numpy()
        for x in np.unique(giorno):
            if tipo == "GRUPPO":
                m = (giorno <= x) & (giorno > x - np.timedelta64(30, "D"))
                if len(set(nomi[m])) >= 2 and val[m].sum() >= 1e5:
                    out.append((s, x, fd[giorno == x].max(), val[m].sum()))
            else:
                m = (giorno == x) & g["Title"].str.contains(r"\b(?:CEO|CFO)\b", regex=True).to_numpy()
                if m.any():
                    v = pd.Series(val[m]).groupby(nomi[m]).sum().max()
                    if v >= 5e4:
                        out.append((s, x, fd[m].max(), v))
    return pd.DataFrame(out, columns=["simbolo", "giorno", "fd", "valore"])


def main():
    cal, ok = universo()
    d = acquisti_con_carica()
    for tipo, H in (("GRUPPO", 63), ("GRUPPO", 126), ("CAPO", 63)):
        e = eventi(d, tipo)
        e = e[e["simbolo"].isin(ok.columns)].copy()
        i = cal.searchsorted(e["giorno"].to_numpy(), side="right") - 1          # ultima chiusura nota
        e["entra"] = cal.searchsorted(e["giorno"].to_numpy(), side="right")      # primo giorno di borsa dopo il deposito
        col = ok.columns.get_indexer(e["simbolo"])
        e = e[(i >= 0) & (e["entra"] < len(cal))]
        e = e[ok.to_numpy()[cal.searchsorted(e["giorno"].to_numpy(), side="right") - 1, ok.columns.get_indexer(e["simbolo"])]]
        attivi = np.zeros((len(cal), len(ok.columns)), bool)
        for r in e.itertuples():
            attivi[r.entra:r.entra + H, ok.columns.get_loc(r.simbolo)] = True
        n = pd.Series(attivi.sum(1), index=cal)[cal >= "2016-04-01"]
        anno = e["giorno"].dt.year.value_counts().sort_index()
        print(f"{tipo} H={H}: eventi nell'universo {len(e)} ({int(anno.median())} l'anno, mediana); titoli attivi al giorno: mediana "
              f"{int(n.median())}, 5° {int(n.quantile(.05))}, 95° {int(n.quantile(.95))}; giorni con più di {MAX}: {(n > MAX).mean():.0%}")
        # lettura A (i 30 depositi più recenti fra gli attivi): quanto resta in portafoglio un titolo
        ev = e.sort_values(["entra", "giorno", "valore"])
        ultimo, scelti, da = {}, set(), 0
        durate, inizio = [], {}
        k = 0; righe = list(ev.itertuples())
        for t in range(len(cal)):
            while k < len(righe) and righe[k].entra <= t:
                r = righe[k]; ultimo[r.simbolo] = (r.giorno, r.valore, r.entra); k += 1
            vivi = {s: v for s, v in ultimo.items() if t < v[2] + H}
            nuovi = set(sorted(vivi, key=lambda s: (vivi[s][0], vivi[s][1]), reverse=True)[:MAX])
            for s in nuovi - scelti:
                inizio[s] = t
            for s in scelti - nuovi:
                durate.append(t - inizio[s])
            scelti = nuovi
        print(f"    lettura A: tenuta effettiva mediana {np.median(durate):.0f} giorni (dichiarata {H})")
        # lettura B (chi è dentro resta H giorni; i posti liberi vanno ai nuovi del giorno): quota di eventi scartati
        fine, preso, perso = {}, 0, 0
        for t, g in ev.groupby("entra"):
            fine = {s: f for s, f in fine.items() if f > t}
            for r in g.sort_values(["fd", "valore"], ascending=False).itertuples():
                if r.simbolo in fine or len(fine) < MAX:
                    fine[r.simbolo] = t + H; preso += 1
                else:
                    perso += 1
        print(f"    lettura B: eventi scartati per posti pieni {perso / (perso + preso):.0%}")


if __name__ == "__main__":
    main()
