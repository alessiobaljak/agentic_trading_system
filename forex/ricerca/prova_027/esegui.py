"""Le versioni A, B, C, gli stili da soli, le coppie da sole e le serie da salvare.
  python3 -m forex.ricerca.prova_027.esegui"""
import csv, json, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame, vault
from forex.ricerca.prova_027 import motore, segnale as sg
from forex.ricerca.prova_027.prezzi import COPPIE, coppia_di, estrai

QUI = Path(__file__).parent
VERSIONI = {"A": (sg.G10, sg.STILI), "B": (sg.G10, ("forza", "valore")), "C": (sg.SEDICI, sg.STILI)}


def registra(riga: dict):
    f = QUI / "varianti.csv"
    campi = "ora versione tipo stato rendimento_annuo sharpe t probabilita discesa anni_in_perdita nota".split()
    nuovo = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.DictWriter(h, campi)
        if nuovo:
            w.writeheader()
        w.writerow(dict(ora=datetime.now(timezone.utc).isoformat(timespec="seconds"), **riga))


def carica():
    e = estrai()
    cal = dati.calendario()
    val = {}
    for v in sg.DICIASSETTE[1:]:
        c, s = coppia_di(v)
        x = e[c]["chiusure"]["c"]
        val[v] = x if s > 0 else 1 / x
    val["USD"] = pd.Series(1.0, index=cal)
    return e, cal, val, (sg.cambi(), sg.prezzi(), sg.tassi())


def punteggi_mensili(valute, dat, cal):
    """Un quadro di punteggi per ogni mese del calendario (segnale: fine del mese prima)."""
    seg = sg.giorni_segnale(dat[0], "2015-12-01", "2024-11-30")
    assert len(seg) == 108
    return [sg.punteggi(g, valute, *dat) for g in seg]


def eventi_di(coppie, pesi_mese, e, cal):
    """pesi_mese: mesi x coppie, col segno della coppia. L'ultima riga è la chiusura finale."""
    ev = {}
    for j, c in enumerate(coppie):
        o = e[c]["ordini"]
        for m, r in enumerate(o.itertuples()):
            w = pesi_mese[m, j] if m < len(pesi_mese) else 0.0
            ev[(cal.get_loc(r.quando), j)] = (float(w), r.prezzo, r.diff, r.scarto)
    return ev


def conto(coppie, pesi_mese, e, cal, val, doppia=False, lira=0.0):
    ch = np.column_stack([e[c]["chiusure"]["c"].to_numpy() for c in coppie])
    uq = np.column_stack([val[c[3:]].to_numpy() for c in coppie])
    ev = eventi_di(coppie, pesi_mese, e, cal)
    if doppia:
        ev = {k: (w, p, 2 * d, s) for k, (w, p, d, s) in ev.items()}
    dn, mn = motore.notti(coppie, cal, None)
    r = motore.simula(coppie, cal, ch, uq, ev, dn, mn, lira)
    return r, ev


def pesi_versione(punt, stili):
    valute = [v for v in punt[0].index if v != "USD"]
    coppie = [coppia_di(v)[0] for v in valute]
    segni = np.array([coppia_di(v)[1] for v in valute])
    w = np.array([sg.pesi(p, stili)[valute].to_numpy() for p in punt])
    return valute, coppie, w * segni, w


def serie(r, cal):
    return pd.Series(r["netto"].sum(axis=1), index=cal)


def misure(x, sharpi):
    return esame.esame(x, sharpi)


def dettagli(r, cal):
    """Per anno: pezzi del guadagno (somma dei giorni), differenza e scarto, interessi pagati e incassati."""
    t = pd.DataFrame({k: r[k].sum(axis=1) for k in ("prezzo", "differenza", "scarto", "margine", "lira", "netto")}, index=cal)
    t["incassati"] = np.where(r["tassi"] > 0, r["tassi"], 0).sum(axis=1)
    t["pagati"] = np.where(r["tassi"] < 0, r["tassi"], 0).sum(axis=1)
    return t.groupby(t.index.year).sum()


def per_valuta(nome, valute, r):
    return [dict(versione=nome, valuta=v, **{k: float(r[k][:, j].sum()) for k in ("prezzo", "tassi", "margine", "differenza", "scarto", "netto")},
                 esposizione_massima=float(np.abs(r["esposizione"][:, j]).max())) for j, v in enumerate(valute)]


def main():
    e, cal, val, dat = carica()
    punt = {"G10": punteggi_mensili(sg.G10, dat, cal), "16": punteggi_mensili(sg.SEDICI, dat, cal), "17": punteggi_mensili(sg.DICIASSETTE, dat, cal)}
    ris, righe_val, riep = {}, [], {}
    for nome, (valute, stili) in VERSIONI.items():
        try:
            p = punt["G10" if len(valute) == 10 else "16"]
            vv, coppie, wc, wv = pesi_versione(p, stili)
            r, ev = conto(coppie, wc, e, cal, val)
            rd, _ = conto(coppie, wc, e, cal, val, doppia=True)
            ris[nome] = dict(r=r, ev=ev, coppie=coppie, valute=vv, x=serie(r, cal), xd=serie(rd, cal), wv=wv)
        except Exception:
            registra(dict(versione=nome, tipo="versione", stato="errore", nota=traceback.format_exc().splitlines()[-1]))
            raise
    sharpi = [esame.sharpe(ris[n]["x"]) for n in VERSIONI]
    for nome, d in ris.items():
        m = misure(d["x"], sharpi)
        md = misure(d["xd"], sharpi)
        registra(dict(versione=nome, tipo="versione", stato="ok", rendimento_annuo=m["rendimento_annuo"], sharpe=m["sharpe"], t=m["t_robusto"],
                      probabilita=m["probabilita"], discesa=m["discesa_max"], anni_in_perdita=" ".join(map(str, m["anni_in_perdita"])), nota=m["scritta"]))
        r = d["r"]
        x = d["x"]
        vault.controlla_serie(x)
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.8g")
        motore.operazioni(d["coppie"], cal, r, d["ev"]).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.6g")
        righe_val += per_valuta(nome, d["valute"], r)
        netto_dollaro = -d["wv"].sum(axis=1)
        anni = dettagli(r, cal)
        riep[nome] = dict(esame=m, doppia=md, anni=anni.to_dict("index"), ordini=int((r["scambiato"] > 1e-9).sum()),
                          scambiato_anno=float(r["scambiato"].sum() / 9), leva_massima=float(np.abs(r["esposizione"]).sum(axis=1).max()),
                          dollaro_min=float(netto_dollaro.min()), dollaro_max=float(netto_dollaro.max()), dollaro_medio=float(netto_dollaro.mean()),
                          peso_massimo=float(np.abs(d["wv"]).max()), conto_finale=float(r["conto"][-1]),
                          per_coppia={c: float(r["netto"][:, j].sum()) for j, c in enumerate(d["coppie"])},
                          giorni_difficili={g: float(x.get(pd.Timestamp(g), np.nan)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                          mese={str(k): float(v) for k, v in ((1 + x).groupby(x.index.to_period("M")).prod() - 1).items()})
    for stile in sg.STILI:
        vv, coppie, wc, wv = pesi_versione(punt["G10"], (stile,))
        r, ev = conto(coppie, wc, e, cal, val)
        x = serie(r, cal)
        m = misure(x, [esame.sharpe(x)])
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_stile_{stile}.csv", float_format="%.8g")
        riep["stile_" + stile] = dict(esame=m, anni=dettagli(r, cal).to_dict("index"))
        registra(dict(versione="A solo " + stile, tipo="informativo", stato="ok", rendimento_annuo=m["rendimento_annuo"], sharpe=m["sharpe"], t=m["t_robusto"],
                      discesa=m["discesa_max"], anni_in_perdita=" ".join(map(str, m["anni_in_perdita"])), nota="informa, non si sceglie"))
    coppie_da_sole(e, cal, val, punt["17"])
    pd.DataFrame(righe_val).to_csv(QUI / "per_valuta.csv", index=False, float_format="%.6g")
    (sg.DATI / "riepilogo.json").write_text(json.dumps(riep, indent=1, default=float))
    for n in list(VERSIONI) + ["stile_" + s for s in sg.STILI]:
        m = riep[n]["esame"]
        print(n, f"{m['rendimento_annuo']*100:.2f}% sh {m['sharpe']:.2f} t {m['t_robusto']:.2f} p {m['probabilita']:.2f} dd {m['discesa_max']*100:.1f} mesi {m['mesi_in_guadagno']:.0f}", m["anni_in_perdita"])


def coppie_da_sole(e, cal, val, punt):
    lati = np.array([sg.lati_coppie(p, COPPIE).to_numpy() for p in punt])
    xs, extra = {}, {}
    for j, c in enumerate(COPPIE):
        r, ev = conto([c], lati[:, [j]], e, cal, val)
        xs[c] = serie(r, cal)
        extra[c] = dict(r=r)
        if c.endswith("TRY"):
            rl, _ = conto([c], lati[:, [j]], e, cal, val, lira=0.20)
            extra[c]["lira"] = serie(rl, cal)
    sharpi = [esame.sharpe(x) for x in xs.values()]
    righe = []
    for c, x in xs.items():
        m = misure(x, sharpi)
        r = extra[c]["r"]
        riga = dict(coppia=c, rendimento_annuo=m["rendimento_annuo"], sharpe=m["sharpe"], t=m["t_robusto"], probabilita=m["probabilita"],
                    discesa=m["discesa_max"], anni_in_perdita=" ".join(map(str, m["anni_in_perdita"])), passa=m["passa"],
                    mesi_in_guadagno=m["mesi_in_guadagno"], prezzo=float(r["prezzo"].sum()), tassi=float(r["tassi"].sum()), margine=float(r["margine"].sum()),
                    differenza=float(r["differenza"].sum()), scarto=float(r["scarto"].sum()), rendimento_annuo_lira20=np.nan, passa_lira20=np.nan)
        if "lira" in extra[c]:
            ml = misure(extra[c]["lira"], sharpi)
            riga.update(rendimento_annuo_lira20=ml["rendimento_annuo"], passa_lira20=ml["passa"])
        righe.append(riga)
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    tab = pd.DataFrame(xs).rename_axis("giorno")
    vault.controlla_serie(tab)
    tab.to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.6g")
    registra(dict(versione="A coppie da sole (45)", tipo="coppie", stato="ok", nota=f"passano {sum(r['passa'] for r in righe)} su {len(righe)}; vedi per_coppia.csv"))


if __name__ == "__main__":
    main()
