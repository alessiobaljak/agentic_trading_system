"""Prova 84: misure del giudizio. Non cambia le ricette: le richiama e misura.
    FOREX_GIUDIZIO=84 PYTHONPATH=. python3 -m forex.ricerca.prova_084.giudizio misure N [N ...]
    FOREX_GIUDIZIO=84 PYTHONPATH=. python3 -m forex.ricerca.prova_084.giudizio esame"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_084 import motore84 as M, ricette as R

QUI = Path(__file__).parent


def serie_salvata(n): return pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]


def riga(n, caso, periodo, voce, valore): return dict(ricetta=n, caso=caso, periodo=periodo, voce=voce, valore=valore)


def sintesi(n, caso, x, out):
    for per, s in [("2016-2024", x), ("2021-2024", x["2021":]), ("2016-2020", x[:"2020"]), ("2021-2022", x["2021":"2022"]), ("2023-2024", x["2023":])]:
        k = (1 + s).cumprod(); n_ = esame.giorni_efficaci(s.to_numpy())
        for v, y in [("rendimento_annuo", k.iloc[-1] ** (260 / len(s)) - 1), ("sharpe", esame.sharpe(s)), ("t_robusto", esame.sharpe(s) * np.sqrt(n_ / 260)), ("discesa", (k / k.cummax().clip(lower=1) - 1).min()), ("mesi_in_guadagno", esame.mesi_in_guadagno(s))]:
            out.append(riga(n, caso, per, v, float(y)))
    for a, s in x.groupby(x.index.year):
        k = (1 + s).cumprod()
        for v, y in [("netto", k.iloc[-1] - 1), ("discesa", (k / k.cummax().clip(lower=1) - 1).min()), ("mesi_in_guadagno", esame.mesi_in_guadagno(s))]:
            out.append(riga(n, caso, str(a), v, float(y)))


def misure(n, out):
    r = R.ricetta(n); x, g, o = r["serie"], r["giorni"], r["ordini"]
    salvata = serie_salvata(n); out.append(riga(n, "base", "2016-2024", "distanza_dalla_serie_lanciata", float((salvata - x).abs().max())))
    sintesi(n, "base", x, out)
    anni = o["istante"].dt.year; q = o["quota"]
    for a in list(range(2016, 2025)) + ["2016-2024", "2021-2024"]:
        da, fino = (a, a) if isinstance(a, int) else map(int, a.split("-")); s = g[(g.index.year >= da) & (g.index.year <= fino)]; m = (anni >= da) & (anni <= fino); giri = q[m].sum() / 2; na = fino - da + 1
        spese = (s["differenza"] + s["scarto"] - s["interessi"]).sum()
        for v, y in [("lordo_somma", s["lordo"].sum()), ("differenza", s["differenza"].sum()), ("scarto", s["scarto"].sum()), ("interessi_netti", s["interessi"].sum()), ("interessi_incassati", s["interessi_incassati"].sum()),
                     ("interessi_pagati", s["interessi_incassati"].sum() - s["interessi"].sum()), ("netto_somma", s["netto"].sum()), ("ordini", m.sum()), ("giri", giri), ("punti_base_giro_prima", 1e4 * s["lordo"].sum() / giri), ("punti_base_giro_dopo", 1e4 * (s["lordo"].sum() - spese) / giri),
                     ("leva_media", s["leva"].mean()), ("leva_massima", s["leva"].max()), ("peggio_nel_giorno", r["minimi"][s.index].min())]:
            out.append(riga(n, "base", str(a), v, float(y)))
        out.append(riga(n, "base", str(a), "giorno_del_peggio", str(r["minimi"][s.index].idxmin().date())))
        for nome, t in (("valuta", r["per_valuta"]), ("coppia", r["per_coppia"])):
            for c, y in t[(t.index.year >= da) & (t.index.year <= fino)].sum().items(): out.append(riga(n, "base", str(a), f"lordo_{nome}_{c}", float(y)))
    for per, s in [("2016-2024", x), ("2021-2024", x["2021":])]:
        ordine = s.sort_values(ascending=False)
        for k in (5, 10):
            z = s.copy(); z[ordine.index[:k]] = 0; kk = (1 + z).cumprod()
            out.append(riga(n, "base", per, f"somma_migliori_{k}", float(ordine.iloc[:k].sum()))); out.append(riga(n, "base", per, "somma_totale", float(s.sum())))
            out.append(riga(n, "base", per, f"rendimento_senza_{k}", float(kk.iloc[-1] ** (260 / len(z)) - 1))); out.append(riga(n, "base", per, f"t_senza_{k}", float(esame.sharpe(z) * np.sqrt(esame.giorni_efficaci(z.to_numpy()) / 260))))
            out.append(riga(n, "base", per, f"anni_senza_{k}", " ".join(f"{a}:{100 * v:.1f}" for a, v in ((1 + z).groupby(z.index.year).prod() - 1).items())))
        out.append(riga(n, "base", per, "date_migliori_10", " ".join(f"{d.date()}:{100 * v:.1f}" for d, v in ordine.iloc[:10].items())))
    for d in ("2016-06-24", "2016-10-07", "2019-01-03", "2024-08-02", "2024-08-05", "2024-08-06"):
        d = pd.Timestamp(d)
        if d not in g.index: continue
        out.append(riga(n, "base", str(d.date()), "netto_giorno", float(x.get(d, np.nan)))); out.append(riga(n, "base", str(d.date()), "peggio_nel_giorno", float(r["minimi"][d])))
        for c, y in r["per_valuta"].loc[d].items(): out.append(riga(n, "base", str(d.date()), f"lordo_valuta_{c}", float(y)))
        for c, y in r["quote_valute"].shift(1).loc[d].items(): out.append(riga(n, "base", str(d.date()), f"quota_la_sera_prima_{c}", float(y)))
    volute, valute = R.voluti(n); ritardo = np.vstack([np.zeros((1, volute.shape[1])), volute[:-1]])
    for caso, y in [("differenza_doppia", R.ricetta(n, 2.0)["serie"]), ("segnale_un_giorno_dopo", M.conto(ritardo, valute, R.ORA, R.LEVA)["serie"]), ("ordini_19_31", M.conto(volute, valute, 19.5, R.LEVA)["serie"])]:
        sintesi(n, caso, y, out)


def buchi(out):
    """Giorni senza prezzo al minuto delle 19:01 (fino alle 19:05), sulle 28 coppie usate."""
    coppie = M.Strade(R.SETTE).coppie; g, T = M.tempo(); i = M.a_ora(19); cal = T.index.isin(ar.calendario())
    manca = np.stack([(i < 0) | ~np.isfinite(M.mercato(c)[0][np.maximum(i, 0)]) for c in coppie], 1)
    for a in range(2016, 2025):
        m = manca[cal & (T.index.year == a)]
        for v, y in [("giorni", len(m)), ("giorni_senza_nessuna_coppia", m.all(1).sum()), ("giorni_senza_meta_coppie", (m.mean(1) >= .5).sum()), ("giorni_con_almeno_una_mancante", m.any(1).sum()), ("coppie_giorno_mancanti_su_100", 100 * m.mean())]:
            out.append(riga(0, "prezzo_19_01", str(a), v, float(y)))


def esami():
    xx = {n: serie_salvata(n) for n in (1, 2, 3)}; sh = [esame.sharpe(x) for x in xx.values()]; out = []
    for n, x in xx.items():
        e = esame.esame(x, sh); gi = esame.giudizio(x)
        print(f"ricetta {n} | {e['scritta']} | motivi {e['motivi']}"); print(f"  t {e['t_robusto']:.2f} prob {e['probabilita']:.4f} sharpe {e['sharpe']:.2f} annuo {e['rendimento_annuo']:.3f} discesa {e['discesa_max']:.3f} mesi {e['mesi_in_guadagno']:.0f}")
        print(f"  2021-2024 motivi {gi['motivi']} prob {gi['probabilita']:.4f} sharpe {gi['sharpe']:.2f} t {gi['t_robusto']:.2f} annuo {gi['rendimento_annuo']:.3f}")
        for nome, d in (("esame", e), ("giudizio", gi)):
            for v in ("probabilita", "sharpe", "t_robusto", "rendimento_annuo"): out.append(riga(n, nome, "2016-2024" if nome == "esame" else "2021-2024", v, d[v]))
            out.append(riga(n, nome, "2016-2024" if nome == "esame" else "2021-2024", "motivi", "; ".join(d["motivi"])))
        out.append(riga(n, "esame", "2016-2024", "scritta", e["scritta"]))
    salva("esame", out)


def salva(nome, out): pd.DataFrame(out).to_csv(ar.DATI / "p084" / f"giudizio_{nome}.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "esame": esami()
    else:
        for n in map(int, sys.argv[2:]):
            out = []; misure(n, out); salva(f"misure_{n}", out); print("misure", n, "righe", len(out), flush=True)
            if n == 3: out = []; buchi(out); salva("buchi", out)
