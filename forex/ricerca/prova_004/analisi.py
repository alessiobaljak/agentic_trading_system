"""Numeri accanto al giudizio, confronto con il controllo a mano e seconda contabilità indipendente. python3 -m forex.ricerca.prova_004.analisi"""
import numpy as np
import pandas as pd
from forex.ricerca import spese, dati
from forex.ricerca.esame import sharpe
from forex.ricerca.prova_004.motore import QUI, NY, PAIR, DIRETTE, NOUSD, Mercato, simula

R = pd.read_pickle(QUI.parent / "dati/p004/risultati.pkl"); M = Mercato(); out = []
def p(*a): out.append(" ".join(str(x) for x in a))

nuovo = {k: simula(M, k) for k in "ABC"}
for k, r in nuovo.items():
    assert np.allclose(r["serie"].netto, R[k]["serie"].netto), "rifatta diversa"
    s, o = r["serie"], r["ordini"]
    assert np.allclose(s[["prezzo", "int_incassati", "int_pagati", "differenza", "scarto"]].sum(axis=1), s.netto)
    # seconda contabilità: cassa degli ordini - costi + interessi ricalcolati dalle quantità
    o = o.sort_values("t", kind="stable")
    giorno = (o.t.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None) + pd.Timedelta(hours=7)).dt.normalize()
    giorno = giorno.where(o.motivo != "fine", pd.Timestamp("2025-01-01"))
    pos = o.assign(g=giorno).pivot_table(index="g", columns="valuta", values="dq", aggfunc="sum").reindex(M.allw.union(pd.DatetimeIndex(giorno).unique())).fillna(0).cumsum().reindex(M.allw)
    interessi = 0.0
    for c in pos.columns:
        pr = (dati.giorni(PAIR[c])["c"]).reindex(M.cal)
        v = (pr if c in DIRETTE else 1 / pr).ffill().reindex(M.allw).ffill()
        qq = pos[c].where(pos[c].abs() > 1e-9, 0)
        lp = np.sign(qq) * (1 if c in DIRETTE else -1)
        n = np.where(lp > 0, spese.notte(PAIR[c], M.allw, 1), spese.notte(PAIR[c], M.allw, -1))
        interessi += float(np.nansum(np.where(qq != 0, qq.abs() * v * n, 0)))
    finale = 10000 - (o.dq * o.v).sum() - o.costo_diff.sum() - o.costo_scarto.sum() + interessi
    p(k, "conto finale", round(r["finale"], 2), "rifatto a parte", round(finale, 2))

mano = pd.read_csv(QUI / "controllo_mano.csv", parse_dates=["entrata_utc", "uscita_utc"])
oa = nuovo["C"]["ordini"]
for _, h in mano.iterrows():
    c = [k for k, v in PAIR.items() if v == h.coppia][0]
    for quando, col in ((h.entrata_utc, "spesa_entrata"), (h.uscita_utc, "spesa_uscita")):
        x = oa[(oa.t == quando) & (oa.coppia == h.coppia)]
        ver = M.alle_10(c, quando.normalize())
        att = float(spese.differenza(h.coppia, [quando])[0]) / 2 * 3 + spese.scarto(h.coppia) * 3
        rapporto = 1.0 if col == "spesa_entrata" else ver[1] / M.alle_10(c, h.entrata_utc.normalize())[1]
        assert ver[0] == quando and abs(att * rapporto - h[col]) < 2e-8
        if len(x): assert np.allclose((x.costo_diff + x.costo_scarto) / (x.dq.abs() * x.v), att)
        p("mano", h.coppia, quando, "ordine del programma:", "c'è, spesa per unità uguale" if len(x) else "nessun cambio di quantità")

for k, r in nuovo.items():
    s, o, e, pc = r["serie"], r["ordini"], r["episodi"], r["percur"]
    anni = s.groupby(s.index.year)
    t = anni[["prezzo", "int_incassati", "int_pagati", "differenza", "scarto"]].sum()
    t["somma"] = anni.netto.sum(); t["composto"] = anni.netto.apply(lambda x: (1 + x).prod() - 1)
    t["sharpe"] = anni.netto.apply(sharpe); cur = (1 + s.netto).cumprod(); t["discesa"] = (cur / cur.cummax().clip(lower=1) - 1).groupby(s.index.year).min()
    t["ordini"] = o.groupby(o.t.dt.year).size(); t["sett_chiuse"] = (r["freno"].chiuso & (k != "C")).groupby(r["freno"].index.year).sum()
    p("\n== versione", k); p((t * [100, 100, 100, 100, 100, 100, 100, 1, 100, 1, 1]).round(2).to_string())
    tot = s[["prezzo", "int_incassati", "int_pagati", "differenza", "scarto", "netto"]].sum() * 100
    p("totali % del conto (somma):", tot.round(2).to_dict()); p("media annua %:", (tot / 9).round(2).to_dict())
    p("ordini", len(o), "per 3:", int((o.mult == 3).sum()), "rinviati:", int((o.motivo == "rinviato").sum()), "posizioni", len(e), "leva massima %.2f" % r["leva"], "salti", r["salti"])
    v = pc.groupby("valuta").dollari.sum().sort_values(); p("guadagno $ per valuta:", v.round(0).to_dict())
    p("quota della prima valuta sul guadagno netto: %s %.0f%%" % (v.index[-1], 100 * v.iloc[-1] / v.sum()), "| sui soli guadagni positivi: %.0f%%" % (100 * v.iloc[-1] / v[v > 0].sum()))
    vv = pc.pivot_table(index="valuta", columns="voce", values="dollari", aggfunc="sum").fillna(0); p("per valuta e voce $:"); p(vv.round(0).to_string())
    o2 = o[o.motivo != "fine"]
    lati = {}
    for c in NOUSD:
        cq = o[o.valuta == c].sort_values("t")
        lati[c] = cq.dq.cumsum()
    if k == "A":
        tt = pd.DataFrame(r["composizioni"]); p("mesi in cui ogni valuta è comprata/venduta:")
        p({c: (int(tt.comprate.str.contains(c).sum()), int(tt.vendute.str.contains(c).sum())) for c in ["USD"] + NOUSD})
    p("esposizione lorda media %.2f, giorni fermi %d" % (s.lordo.mean(), int((s.lordo == 0).sum())))
    for g in ("2016-10-07", "2019-01-03", "2024-08-05", "2016-06-24", "2016-11-09"):
        p("giorno", g, "netto %%%.2f" % (100 * s.netto[g]), "chiuso" if s.lordo[g] == 0 else "aperto")
    m = s.netto["2020-03"]; p("marzo 2020: %%%.2f, giorni senza posizioni %d su %d" % (100 * ((1 + m).prod() - 1), int((s.lordo["2020-03"] == 0).sum()), len(m)))
    p("cinque giorni peggiori:", {str(a.date()): round(100 * b, 2) for a, b in s.netto.nsmallest(5).items()})
    p("settimane chiuse", int(r["freno"].chiuso.sum()) if k != "C" else 0, "su", len(r["freno"]), "primo lunedì con freno attivo possibile", str(r["freno"][r["freno"].storia >= 60].index[0].date()))

for k, r in R.items():
    e = r["esame"]; p(k, {a: round(100 * b, 2) for a, b in e["per_anno"].items()}, "sh %.3f t %.2f p %.3f giorni eff %d" % (e["sharpe"], e["t_robusto"], e["probabilita"], e["giorni_efficaci"]))
(QUI / "analisi.txt").write_text("\n".join(out) + "\n")
print("\n".join(out[:14]))
