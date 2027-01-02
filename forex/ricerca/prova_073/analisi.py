"""Prova 073: dai file per coppia ai file di uscita e alle tabelle (su forex/ricerca/dati/p073/tabelle.txt)."""
from __future__ import annotations
import datetime as dt
import pickle
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.prova_073.calcolo import PASSAGGIO, QUI
from forex.ricerca.prova_073.lancia import GRIGLIA, GRUPPO, ORDINE

CAL = dati.calendario()
ANNI = len(CAL) / 260
V = (1, 2, 3)


def S(a):
    return pd.Series(a, index=CAL)


def intragiorno(E: np.ndarray, serie: pd.Series):
    """E = conto additivo al minuto. Rende la discesa massima minuto per minuto e la perdita peggiore dentro il giorno, per giorno."""
    ny = pd.DatetimeIndex(GRIGLIA.astype("datetime64[us]")).tz_localize("UTC").tz_convert("America/New_York")
    td = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    k = np.minimum(CAL.searchsorted(td, "left"), len(CAL) - 1)
    chiusure = np.concatenate([[0.0], np.cumsum(serie.to_numpy())])          # conto additivo alla fine del giorno prima
    composto = np.concatenate([[1.0], np.cumprod(1 + serie.to_numpy())])
    mosso = E - chiusure[k]
    valore = composto[k] * (1 + mosso)
    picco = np.maximum(1.0, np.maximum.accumulate(composto))[k]
    return float((valore / picco - 1).min()), pd.Series(mosso).groupby(k).min().set_axis(CAL[np.unique(k)]), td


def main():
    p = {c: pickle.loads((PASSAGGIO / f"coppia_{c}.pkl").read_bytes()) for c in ORDINE}
    somme = np.load(PASSAGGIO / "somme.npz")
    insiemi = {"24": GRUPPO, "23": [c for c in GRUPPO if c != "AUDCAD"], "48": ORDINE}
    serie = {n: {v: S(np.mean([p[c][v]["serie"] for c in cc], axis=0)) for v in V} for n, cc in insiemi.items()}
    serie["48 lira"] = {v: S(np.mean([p[c]["lira"][v] if "lira" in p[c] else p[c][v]["serie"] for c in ORDINE], axis=0)) for v in V}
    righe = []
    es = {}
    for n, d in serie.items():
        sh = [esame.sharpe(d[v]) for v in V]
        for v in V:
            es[n, v] = esame.esame(d[v], sh)
    doppia = S(np.mean([p[c]["doppia"] for c in GRUPPO], axis=0))
    es["24 doppia", 1] = esame.esame(doppia, [esame.sharpe(serie["24"][v]) for v in V])

    for v in V:
        serie["24"][v].rename("rendimento").rename_axis("giorno").to_csv(QUI / f"serie_V{v}.csv", float_format="%.9f")
    pd.DataFrame({c: S(p[c][1]["serie"]) for c in ORDINE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_V1.csv.gz", float_format="%.8f")

    sh_tutte = [esame.sharpe(p[c][v]["serie"]) for c in ORDINE for v in V]
    pc, ec = [], {}
    for c in ORDINE:
        for v in V:
            e = ec[c, v] = esame.esame(S(p[c][v]["serie"]), sh_tutte)
            r = p[c][v]["riass"]
            riga = dict(coppia=c, versione=f"V{v}", nel_gruppo=int(c in GRUPPO), rendimento_anno=e["rendimento_annuo"], sharpe=e["sharpe"], t=e["t_robusto"],
                        probabilita_144=e["probabilita"], passa=int(e["passa"]), anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), discesa=e["discesa_max"],
                        guadagno_somma=float(p[c][v]["serie"].sum()), pezzi_aperti=int(p[c][v]["conti"][0]), rifiuti=int(p[c][v]["conti"][1]),
                        lordo_richiusi=r.loc[r.stato == 1, "lordo"].sum(), lordo_obiettivo=r.loc[r.stato == 2, "lordo"].sum(), lordo_ancora_aperti=r.loc[r.stato == 3, "lordo"].sum(),
                        commissione=r["comm"].sum(), differenza_e_scarto=r["mercato"].sum(), interessi_incassati=r["incassati"].sum(),
                        interessi_pagati=(r["tasso"] - r["incassati"]).sum(), margine=r["margine"].sum())
            pc.append(riga)
    pc = pd.DataFrame(pc); pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")

    o = pd.concat([p[c][1]["riass"].assign(coppia=c) for c in ORDINE])
    o = o.rename(columns={"lato": "verso", "s": "grandezza_unita", "n": "pezzi", "mercato": "differenza_e_scarto", "tasso": "interessi_tassi", "comm": "commissione",
                          "lira": "lira_20_punti", "incassati": "di_cui_incassati", "stato": "chiuso_da"})
    o["chiuso_da"] = o["chiuso_da"].map({1: "ordine in attesa", 2: "obiettivo", 3: "ancora aperto"})
    o = o[["coppia", "anno", "mese", "soglia", "verso", "chiuso_da", "pezzi", "grandezza_unita", "lordo", "commissione", "differenza_e_scarto", "interessi_tassi",
           "di_cui_incassati", "margine", "lira_20_punti"]]
    o["soglia"] = o["soglia"].map({0: "0,25%", 1: "0,5%", 2: "1%", 3: "1,5%"})
    o.to_csv(QUI / "operazioni_V1.csv.gz", index=False, float_format="%.6g")

    T = []
    out = T.append
    for (n, v), e in es.items():
        out(f"== {n} V{v}: {e['scritta']}")
        out(f"rend/anno {e['rendimento_annuo']*100:.3f}% sharpe {e['sharpe']:.3f} t {e['t_robusto']:.3f} prob {e['probabilita']:.3f} discesa {e['discesa_max']*100:.2f}% mesi {e['mesi_in_guadagno']:.1f} giorni eff {e['giorni_efficaci']}")
        out("anni " + " ".join(f"{a}:{x*100:.2f}" for a, x in e["per_anno"].items()))
    out("== somma semplice del guadagno 2016-2024, frazione del conto, in %")
    for n, cc in insiemi.items():
        for v in V:
            r = pd.concat([p[c][v]["riass"] for c in cc]); N = len(cc)
            st = r.groupby("stato")[["n", "s", "lordo", "comm", "mercato", "tasso", "margine", "incassati"]].sum() / 1.0
            t = st.sum()
            aperte = sum(p[c][v]["conti"][0] for c in cc); rif = sum(p[c][v]["conti"][1] for c in cc)
            lordo = {k: (st.loc[k, "lordo"] / N * 100 if k in st.index else 0) for k in (1, 2, 3)}
            out(f"{n} V{v}: aperture {aperte} ({aperte/ANNI:.0f}/anno) rifiuti {rif} ({rif/(aperte+rif)*100:.2f} su 100) lordo richiusi {lordo[1]:.3f} obiettivo {lordo[2]:.3f} aperti {lordo[3]:.3f} | "
                f"commissione {t['comm']/N*100:.3f} differenza+scarto {t['mercato']/N*100:.3f} int.incassati {t['incassati']/N*100:.3f} int.pagati {(t['tasso']-t['incassati'])/N*100:.3f} margine {t['margine']/N*100:.3f} "
                f"netto {(t['lordo']-t['comm']-t['mercato']+t['tasso']+t['margine'])/N*100:.3f}")
            for k, nome in ((1, "richiusi"), (2, "obiettivo"), (3, "aperti")):
                if k in st.index:
                    a = st.loc[k]; val = a["s"] * 0.048
                    netto = a["lordo"] - a["comm"] - a["mercato"] + a["tasso"] + a["margine"]
                    out(f"   {nome}: pezzi {int(a['n'])} ({a['n']/ANNI:.0f}/anno) grandezza media {a['s']/a['n']:.3f} lordo per pezzo {a['lordo']/val*100:.4f}% netto {netto/val*100:.4f}%")
    for v in V:
        E = somme[f"E{v}"] / 24; lev = somme[f"N{v}"] * 0.025 * 0.002
        disc, giorno, td = intragiorno(E, serie["24"][v])
        aperto = (td.dayofweek < 5)
        out(f"24 V{v}: discesa minuto {disc*100:.2f}% peggiore dentro il giorno {giorno.min()*100:.2f}% del {giorno.idxmin().date()} leva media {lev[aperto].mean():.3f} massima {lev.max():.3f}")
        out("   giorni: " + "; ".join(f"{g} chiusura {serie['24'][v][g]*100:.3f}% dentro {giorno[g]*100:.3f}%" for g in ("2016-10-07", "2019-01-03", "2024-08-05")))
    for v in V:
        x = pc[pc.versione == f"V{v}"]
        ord_ = x.sort_values("rendimento_anno", ascending=False)
        out(f"coppie V{v}: in guadagno {(x.guadagno_somma > 0).sum()}/48 (composto {(x.rendimento_anno > 0).sum()}) passano {x.passa.sum()} nel gruppo in guadagno {(x[x.nel_gruppo == 1].guadagno_somma > 0).sum()}/24")
        out("   prime " + " ".join(f"{a}:{b*100:.2f}" for a, b in zip(ord_.coppia[:5], ord_.rendimento_anno[:5])))
        out("   ultime " + " ".join(f"{a}:{b*100:.2f}" for a, b in zip(ord_.coppia[-5:], ord_.rendimento_anno[-5:])))
        tot = {}; netto = {}
        for c in GRUPPO:
            for val, segno in ((c[:3], 1), (c[3:], -1)):
                tot[val] = tot.get(val, 0) + p[c][v]["serie"].sum() / 24 / 2
                netto[val] = netto.get(val, 0) + segno * p[c][v]["netto"] * 0.002
        somma = sum(tot.values())
        out("   per valuta (parte del guadagno, % del conto | quota su 100 | netta media assoluta, massima): " +
            "; ".join(f"{k} {tot[k]*100:.3f} | {tot[k]/somma*100:.0f} | {np.abs(netto[k]).mean():.3f}, {np.abs(netto[k]).max():.3f}" for k in sorted(tot)))
    for c in ("USDTRY", "EURTRY"):
        for v in V:
            a = p[c][v]["serie"].sum(); b = p[c]["lira"][v].sum()
            out(f"lira {c} V{v}: somma {a*100:.2f} con 20 punti {b*100:.2f}")
    z = pickle.loads((PASSAGGIO / "anno2015.pkl").read_bytes())
    x = pd.Series(np.mean([z["fatte"][c] for c in GRUPPO], axis=0), index=pd.bdate_range("2015-01-02", "2015-01-30"))
    E = z["E"] / 24; prima = x[:"2015-01-14"].sum()
    ny = pd.date_range("2015-01-01", "2015-01-31", freq="min", inclusive="left").tz_localize("UTC").tz_convert("America/New_York")
    m = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize() == pd.Timestamp("2015-01-15")
    out(f"2015-01-15: chiusura {x['2015-01-15']*100:.3f}% dentro {(E[m].min()-prima)*100:.3f}% ; gennaio 2015 intero {x.sum()*100:.3f}% ; coppie col franco " +
        " ".join(f"{c}:{z['fatte'][c][x.index.get_loc('2015-01-15')]*100:.2f}%" for c in GRUPPO if "CHF" in c))
    d = pd.DataFrame({c: p[c]["dati"] for c in ORDINE}).T
    out(f"dati: minuti {d.minuti.min()}-{d.minuti.max()} giorni senza prezzi in tutto {d.giorni_senza.sum()} (max {d.giorni_senza.max()}) mancanti 2023 gruppo mediana {d.loc[GRUPPO,'mancanti_2023'].median():.0f} max {d.loc[GRUPPO,'mancanti_2023'].max()} altre mediana {d.drop(GRUPPO).mancanti_2023.median():.0f} max {d.drop(GRUPPO).mancanti_2023.max()}")
    (PASSAGGIO / "tabelle.txt").write_text("\n".join(T), encoding="utf-8")

    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    v_righe = []
    for (n, v), e in es.items():
        v_righe.append(dict(ora_utc=ora, versione=f"V{v}", insieme=n, esame=e["scritta"], rendimento_anno=round(e["rendimento_annuo"], 6), sharpe=round(e["sharpe"], 4),
                            t=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 3), discesa=round(e["discesa_max"], 5), mesi_in_guadagno=round(e["mesi_in_guadagno"], 1)))
    for v in V:
        x = pc[pc.versione == f"V{v}"]
        v_righe.append(dict(ora_utc=ora, versione=f"V{v}", insieme="48 coppie da sole", esame=f"passano {x.passa.sum()} su 48"))
    f = QUI / "varianti.csv"
    pd.DataFrame(v_righe, columns=["ora_utc", "versione", "insieme", "esame", "rendimento_anno", "sharpe", "t", "probabilita", "discesa", "mesi_in_guadagno"]).to_csv(f, mode="a", header=not f.exists(), index=False)
    print("\n".join(T[:3]))


if __name__ == "__main__":
    main()
