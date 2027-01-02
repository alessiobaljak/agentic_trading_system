"""Prova 63: controlli dei dati e tre operazioni a caso rifatte a mano dai minuti, poi confrontate con il motore."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_063 import motore as M
from forex.ricerca.prova_063.schemi import leggi_tk, schemi, valuta
from forex.ricerca.prova_063.segnale import cambi, fine_mese


def minuto_1030(c, giorno):
    d = dati.minuti(c, [giorno.year])
    t = pd.Timestamp(f"{giorno.date()} 10:30").tz_localize(M.NY).tz_convert("UTC").tz_localize(None)
    x = d.loc[t:]
    return x.index[0], float(x["o"].iloc[0])


def controllo_dati(P, cal):
    """I cambi della Banca centrale europea contro i minuti, alle 14:15 di Francoforte di ogni fine mese del segnale."""
    ecb = fine_mese().loc["2015-12-31":]
    righe = []
    for v in ecb.columns:
        c, rovescio = M.coppia_in_dollari(v)
        if c is None:
            continue
        d = dati.minuti(c)
        t = M.us(d.index)
        ist = M.us(M.ora_locale(ecb.index[ecb.index >= "2016-01-01"], "14:15", "Europe/Berlin"))
        i = np.searchsorted(t, ist, side="right") - 1
        buoni = (ist - t[i]) <= 10 * M.MINUTO
        p = d["c"].to_numpy()[i]
        p = 1 / p if rovescio else p
        scarto = np.abs(p / ecb.loc["2016-01-01":, v].to_numpy() - 1)[buoni]
        righe.append((v, int(buoni.sum()), float(np.median(scarto)), float(np.quantile(scarto, 0.99)), float(scarto.max())))
    r = pd.DataFrame(righe, columns="valuta confronti mediana q99 massimo".split())
    r.to_csv(M.QUI / "controllo_dati.csv", index=False, float_format="%.5f")
    print("cambi contro minuti: mediana peggiore", round(r["mediana"].max(), 5), "| massimo", round(r["massimo"].max(), 4), r.loc[r["massimo"].idxmax(), "valuta"])
    mesi = cal.to_period("M")
    primo = np.where(np.r_[True, mesi[1:] != mesi[:-1]])[0]
    man = [(c, str(cal[k].date())) for c in TUTTE for k in primo if not P[c]["trovato"][k]]
    rit = [(c, str(cal[k].date())) for c in TUTTE for k in primo if P[c]["trovato"][k] and P[c]["quando"][k] - M.us(M.ora_locale([cal[k]], "10:30", M.NY))[0] > 5 * M.MINUTO]
    print("primi del mese:", len(primo), "| coppie-mese senza prezzo dalle 10:30:", len(man), man[:4], "| primo prezzo oltre 10:35:", len(rit), rit[:4])


def main():
    cal = dati.calendario()
    P = M.tutti_i_punti(cal, "sviluppo")
    controllo_dati(P, cal)
    S = schemi(leggi_tk(M.DATI / "tk.csv"))
    tutte = [(m, c, lato) for m, piano in sorted(S["A"].items()) if m < pd.Period("2024-12", "M") for c, (lato, _) in sorted(piano.items())]
    rng = np.random.default_rng(63)
    while True:
        scelte = [tutte[i] for i in rng.choice(len(tutte), 3, replace=False)]
        if {s[2] for s in scelte} == {1, -1} and any(s[1].startswith("USD") for s in scelte) and any(s[1].endswith("USD") for s in scelte):
            break
    righe = []
    for m, c, lato in scelte:
        g0 = cal[cal.to_period("M") == m][0]
        g1 = cal[cal.to_period("M") == m + 1][0]
        t0, p0 = minuto_1030(c, g0)
        t1, p1 = minuto_1030(c, g1)
        s = spese.scarto(c)
        t_buy = t0 if lato == 1 else t1
        d = float(spese.differenza(c, [t_buy])[0])
        entra = p0 * (1 + d + s) if lato == 1 else p0 * (1 - s)
        esce = p1 * (1 - s) if lato == 1 else p1 * (1 + d + s)
        fx0 = 1.0 if c.endswith("USD") else 1 / p0
        fx1 = 1.0 if c.endswith("USD") else 1 / p1
        unita = 10_000 / (p0 * fx0)
        prezzo_usd = lato * unita * (esce - entra) * fx1
        gg = cal[(cal >= g0) & (cal < g1)]
        tas = spese.tassi().reindex(gg, method="ffill")
        diff_tassi = (tas[c[:3]] - tas[c[3:]]).to_numpy()
        g_ = dati.giorni(c)["c"].reindex(cal).ffill()
        interessi, notti_tot = 0.0, 0
        for i, g in enumerate(gg):
            notti = 3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1
            ps = float(g_.loc[g])
            v = unita * ps * (1.0 if c.endswith("USD") else 1 / ps)
            interessi += (lato * diff_tassi[i] - 0.0075) / 360 * notti * v
            notti_tot += notti
        totale = (prezzo_usd + interessi) / 10_000
        quali = (cal >= g0) & (cal <= g1)
        parte = {x: {k: v[quali] for k, v in P[x].items()} for x in TUTTE}     # i punti vanno tagliati sullo stesso calendario
        r = M.conto({m: {c: (lato, 1.0)}}, [c], parte, cal[quali], chiusura=False)
        motore = r["E"].iloc[-1] / 10_000 - 1
        print(f"{c} {'comprata' if lato == 1 else 'venduta'} | entra {g0.date()} 10:30 NY = {t0:%H:%M} UTC, esce {g1.date()} = {t1:%H:%M} UTC | prezzi (solo a schermo) {p0} {p1}")
        print(f"  movimento {lato * (p1 / p0 - 1):+.6f} | differenza {d:.6f} all'{'entrata' if lato == 1 else 'uscita'} | scarto 2x{s:.6f} | notti {notti_tot}, interessi {interessi / 10_000:+.6f} | netto a mano {totale:+.6f} | motore {motore:+.6f} | scarto {totale - motore:+.2e}")
        righe.append((c, "comprata" if lato == 1 else "venduta", f"{t0:%Y-%m-%d %H:%M}", f"{t1:%Y-%m-%d %H:%M}", lato * (p1 / p0 - 1), d, s, notti_tot, interessi / 10_000, totale, motore))
    pd.DataFrame(righe, columns="coppia lato entrata_utc uscita_utc movimento differenza scarto_per_ordine notti interessi netto_a_mano netto_motore".split()).to_csv(M.QUI / "controllo_mano.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    main()
