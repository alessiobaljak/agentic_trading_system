"""Prova 236: la 35 (rimbalzo del Nasdaq) con la leva. Regole: REGOLE.md; letture: AMBIGUITA.md. Solo dati fino al 31/12/2024.
Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_236.prova"""
from __future__ import annotations
import csv, glob, hashlib, json, math, re
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca import vault, contanti as CT
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_035 import prova as P35

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"
SEME, GIRI, CAPITALE = 236, 100, 10_000.0
SEC, FINRA, FINRA_MAX = 20.60 / 1e6, 0.000166, 8.30
TASSO, MARGINE, SCARTO = 0.0675, 0.30, 0.0002
QUOTE = {"A": 2.0, "B": 1.5}


def yahoo(nome):
    d = pd.read_csv(DATI / nome, parse_dates=["Date"]).set_index("Date").rename(columns={"Adj Close": "AdjClose"})
    d = vault.taglia(d)
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    f = d["AdjClose"] / d["Close"]
    div = d["Close"].shift(1) * (1 - f.shift(1) / f)
    d["Div"] = div.where(div > 0.005, 0.0).fillna(0.0)
    return d


def contanti_tutti(idx):
    """contanti.py dal 2006; prima, stesso calcolo sul DTB3 scaricato in dati/p236."""
    c = CT.contanti_giornalieri(idx)
    v = pd.read_csv(DATI / "p236" / "fred_DTB3_1999_2005.csv")
    s = pd.to_numeric(v.iloc[:, 1], errors="coerce"); s.index = pd.to_datetime(v.iloc[:, 0]); s = s.dropna()
    t = s.reindex(s.index.union(idx)).ffill().shift(1).reindex(idx) / 100 / 252
    return c.where(idx >= pd.Timestamp("2006-01-05"), t.fillna(0.0))


def conto(q, ops, inizio, fine, quota, scarto=SCARTO, rett=False, contanti=None, entrata=None):
    """Conto in dollari. ops = [(data entrata, data uscita)]. rett=True: prezzi corretti, senza tasse né dividendi (solo controllo del motore).
    contanti = rendimento dei soldi fermi (None: niente). entrata = serie di prezzi d'acquisto diversa dall'apertura."""
    d = q.loc[inizio:fine]
    idx = d.index
    O = (d["AdjOpen"] if rett else d["Open"]).to_numpy(float)
    C = (d["AdjClose"] if rett else d["Close"]).to_numpy(float)
    L = d["Low"].to_numpy(float)
    DIV = np.zeros(len(d)) if rett else d["Div"].to_numpy(float)
    PE = O if entrata is None else entrata.reindex(idx).fillna(pd.Series(O, index=idx)).to_numpy(float)
    ci = contanti.reindex(idx).to_numpy(float) if contanti is not None else None
    ent = {e: u for e, u in ops if e >= idx[0] and e <= idx[-1]}
    cassa, quote, uscita = CAPITALE, 0.0, None
    prima, R, operazioni, notti = CAPITALE, np.zeros(len(d)), [], []
    min_marg, min_marg_low, forzate, interessi_pagati, dividendi = 9.0, 9.0, 0, 0.0, 0.0
    for t, g in enumerate(idx):
        fermo = quote == 0 and g not in ent
        if quote > 0:
            cassa += quote * DIV[t]; dividendi += quote * DIV[t]
        if g in ent:
            assert quote == 0, f"entrata con posizione aperta {g}"
            v = cassa; nozionale = quota * v
            quote = nozionale / PE[t]; cassa = v - nozionale - scarto * nozionale
            uscita = ent[g]; op = {"entrata": g, "base": prima, "pe": float(PE[t])}
        def vendi():
            nonlocal cassa, quote
            venduto = quote * C[t]
            tasse = 0.0 if rett else SEC * venduto + min(FINRA * quote, FINRA_MAX)
            cassa += venduto - scarto * venduto - tasse
            quote = 0.0
            operazioni.append({**op, "uscita": g})
        if quote > 0:
            min_marg_low = min(min_marg_low, (cassa + quote * L[t]) / (quote * L[t]))
        if quote > 0 and g >= uscita:
            vendi()
        if quote > 0:
            m = (cassa + quote * C[t]) / (quote * C[t])
            min_marg = min(min_marg, m)
            if m < MARGINE:
                forzate += 1; vendi()
        if quote > 0 and t < len(d) - 1:
            n = (idx[t + 1] - g).days
            i = max(0.0, -cassa) * TASSO * n / 360.0
            cassa -= i; interessi_pagati += i
            notti.append(g)
        if fermo and ci is not None:
            cassa *= 1 + ci[t]
        eq = cassa + quote * C[t]
        R[t] = eq / prima - 1
        if operazioni and operazioni[-1]["uscita"] == g and "rend" not in operazioni[-1]:
            operazioni[-1]["rend"] = eq / operazioni[-1]["base"] - 1
        prima = eq
    assert quote == 0 or uscita > idx[-1], "posizione rimasta aperta"
    return pd.Series(R, index=idx), {"operazioni": operazioni, "notti": notti, "margine_min_chiusura": min_marg, "margine_min_seduta": min_marg_low,
                                     "vendite_forzate": forzate, "interessi": interessi_pagati, "dividendi": dividendi}


def annuo(x):
    return float((1 + x).prod() ** (es.GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni(x, c, sp):
    out = {}
    for a, s in x.groupby(x.index.year):
        out[int(a)] = {"conto": float((1 + s).prod() - 1), "interessi": float((1 + c.reindex(s.index)).prod() - 1), "spy": float((1 + sp.reindex(s.index)).prod() - 1),
                       "scarto_medio_annuo": float((s - c.reindex(s.index)).mean() * es.GIORNI)}
    return out


def riassunto(x, c, sp):
    a = anni(x, c, sp)
    return {"annuo": annuo(x), "totale": float((1 + x).prod() - 1), "finale_dollari": float(CAPITALE * (1 + x).prod()), "discesa": discesa(x),
            "sharpe_oltre_contanti": es.sharpe(x - c), "sharpe": es.sharpe(x), "anni": a,
            "anni_perdita_composta_zero": [k for k, v in a.items() if not v["conto"] > 0],
            "anni_perdita_composta_interessi": [k for k, v in a.items() if not v["conto"] > v["interessi"]]}


def prezzi_0935(q):
    """Apertura Yahoo x (09:35 / 09:30) dalle barre al minuto; solo i file trimestrali fino al 2024."""
    r = []
    for f in sorted(glob.glob(str(DATI / "alpaca_QQQ_1Min_*_all.csv.gz"))):
        m = re.search(r"1Min_(\d{4})-(01|04|07|10)-01_(\d{4})-(01|04|07|10)-01_", f)
        if not m or int(m[1]) > 2024:
            continue
        d = pd.read_csv(f, usecols=["ora", "Open"])
        t = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
        d = pd.DataFrame({"t": t, "o": d["Open"]})
        d = d[(d.t <= "2024-12-31 23:59") & (d.t.dt.strftime("%H:%M").between("09:30", "10:30"))]
        r.append(d)
    m = pd.concat(r).drop_duplicates("t").sort_values("t")
    g = m.t.dt.normalize()
    a = m.groupby(g).o.first()
    s = m[m.t.dt.strftime("%H:%M") >= "09:35"]
    b = s.groupby(s.t.dt.normalize()).o.first()
    rap = (b / a)
    giorni = q.loc["2016-01-01":].index
    mancanti = giorni.difference(rap.dropna().index)
    assert len(mancanti) == 0, f"minuti mancanti {list(mancanti[:5])}"
    return (q["Open"].reindex(giorni) * rap.reindex(giorni)), float((rap.reindex(giorni) - 1).abs().max())


def esami(S, c, sp):
    sh = [es.sharpe(S[v] - c.reindex(S[v].index)) for v in S]
    shd = [es.sharpe(S[v] - sp) for v in S]
    out = {}
    for v, x in S.items():
        e = es.esame(x, confronto=sp, contanti=c, sharpe_versioni=sh, n_versioni=2)
        d = es.esame(x - sp, sharpe_versioni=shd, n_versioni=2)
        g = giudizio(e)
        out[v] = {"p_sharpe_sopra_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_differenza_scontata": d["esame"]["sconto"]["probabilita"],
                  "t_robusto": e["in_vigore"]["t_robusto"], "probabilita": e["esame"]["sconto"]["probabilita"], "giudizio": g,
                  "sharpe_spy_oltre_contanti": e["confronto_spy"]["misure"]["sharpe"]}
    return out


def main():
    RIS.mkdir(exist_ok=True)
    q, spy = yahoo("yahoo_QQQ.csv"), yahoo("SPY.csv")
    vault.controlla_serie(q); vault.controlla_serie(spy)
    sim = P35.simula_ibs(q, 0.10, 2)
    ops = [(q.index[o["entrata"]], q.index[o["uscita"]]) for o in sim["operazioni"]]
    out = {}
    # ---- parità
    salv = pd.read_csv(QUI.parent / "prova_035" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)["A IBS|QQQ|soglia=0.1|uscita=t+2"].dropna()
    out["parita_35"] = float((sim["netta"] - salv).abs().max())
    assert sim["netta"].index.equals(salv.index) and out["parita_35"] <= 1e-5, f"parità fallita {out['parita_35']}"
    m1, _ = conto(q, ops, "2000-01-03", "2024-12-31", 1.0, rett=True)
    out["parita_motore_conto"] = float((m1 - salv).abs().max())
    out["operazioni_a_cavallo_2015_2016"] = [str(e.date()) for e, u in ops if e < pd.Timestamp("2016-01-01") <= u]

    I, F = "2016-01-04", "2024-12-31"
    idx = q.loc[I:F].index
    sp = spy["AdjClose"].pct_change().reindex(idx); assert sp.notna().all()
    c = contanti_tutti(idx)
    S, D = {}, {}
    for v, k in QUOTE.items():
        S[v], D[v] = conto(q, ops, I, F, k)
    # sguardo avanti: con i dati tagliati a metà 2020 i rendimenti di prima non cambiano
    qt = q.loc[:"2020-06-30"]; st = P35.simula_ibs(qt, 0.10, 2)
    xt, _ = conto(qt, [(qt.index[o["entrata"]], qt.index[o["uscita"]]) for o in st["operazioni"]], I, "2020-06-30", 2.0)
    out["sguardo_avanti_scarto"] = float((xt.iloc[:-2] - S["A"].reindex(xt.index).iloc[:-2]).abs().max())
    assert out["sguardo_avanti_scarto"] < 1e-12

    E = esami(S, c, sp)
    out["SPY"] = riassunto(sp, c, sp)
    out["versioni"] = {}
    for v in S:
        ri = riassunto(S[v], c, sp)
        o = D[v]["operazioni"]
        peggio = min(o, key=lambda z: z["rend"])
        out["versioni"][v] = {**ri, **E[v], "operazioni": len(o), "giorni": len(S[v]), "notti": len(D[v]["notti"]),
                              "peggiore_operazione": [str(peggio["entrata"].date()), peggio["rend"]],
                              "margine_min_chiusura": D[v]["margine_min_chiusura"], "margine_min_seduta": D[v]["margine_min_seduta"],
                              "vendite_forzate": D[v]["vendite_forzate"], "interessi_pagati": D[v]["interessi"], "dividendi": D[v]["dividendi"],
                              "criterio1": bool(ri["annuo"] > out["SPY"]["annuo"] and ri["discesa"] >= out["SPY"]["discesa"])}
    # ---- la 35 a quota 100% (serie salvata), solo controllo, per contesto
    out["35_controllo"] = riassunto(salv.reindex(idx), c, sp)
    # ---- segnale rimescolato (A)
    A = out["versioni"]["A"]
    N, T = A["operazioni"], len(idx)
    rng = np.random.default_rng(SEME)
    giri = []
    for n in range(GIRI):
        e = np.sort(rng.choice(T - N, N, replace=False)) + np.arange(N)
        x, dd = conto(q, [(idx[i], idx[i + 1]) for i in e], I, F, 2.0)
        assert len(dd["operazioni"]) == N
        giri.append({"giro": n, "annuo": annuo(x), "discesa": discesa(x), "passa": bool(annuo(x) > out["SPY"]["annuo"] and discesa(x) >= out["SPY"]["discesa"])})
    pd.DataFrame(giri).to_csv(RIS / "rimescolato.csv", index=False)
    out["rimescolato"] = {"passano": sum(g["passa"] for g in giri), "rendono_piu_di_spy": sum(g["annuo"] > out["SPY"]["annuo"] for g in giri),
                          "discesa_non_peggiore": sum(g["discesa"] >= out["SPY"]["discesa"] for g in giri),
                          "annuo_mediano": float(np.median([g["annuo"] for g in giri])), "annuo_massimo": max(g["annuo"] for g in giri),
                          "annuo_A_battuto_in": sum(g["annuo"] >= A["annuo"] for g in giri)}
    # ---- i 5 episodi migliori
    out["senza_5_migliori"] = {}
    for v, k in QUOTE.items():
        best = sorted(D[v]["operazioni"], key=lambda z: -z["rend"])[:5]
        via = {z["entrata"] for z in best}
        x, _ = conto(q, [p for p in ops if p[0] not in via], I, F, k)
        out["senza_5_migliori"][v] = {**riassunto(x, c, sp), "tolte": [[str(z["entrata"].date()), z["rend"]] for z in best]}
    # ---- accanto
    p935, scost = prezzi_0935(q)
    out["scostamento_0935_max"] = scost
    casi = {"con_interessi": {"contanti": c}, "scarto_0,04": {"scarto": 0.0004}, "scarto_0,05": {"scarto": 0.0005}, "entrata_0935": {"entrata": p935}}
    out["accanto"] = {}
    for nome, kw in casi.items():
        X = {v: conto(q, ops, I, F, k, **kw)[0] for v, k in QUOTE.items()}
        Ex = esami(X, c, sp)
        out["accanto"][nome] = {v: {**riassunto(X[v], c, sp), **Ex[v]} for v in X}
    # peso della commissione delle aste (informazione): 0,0043 $ per quota per lato
    peso = [(z, 2 * 0.0043 * 2.0 / z["pe"]) for z in D["A"]["operazioni"]]
    out["peso_0043_annuo_A"] = float(sum(p for _, p in peso) / (len(idx) / es.GIORNI))
    # ---- crolli
    out["crolli"] = {}
    for nome, mese in (("2018-02", "2018-02"), ("2020-03", "2020-03")):
        nt = [g for g in D["A"]["notti"] if g.strftime("%Y-%m") == mese]
        oo = [(str(z["entrata"].date()), str(z["uscita"].date()), z["rend"]) for z in D["A"]["operazioni"]
              if mese in (z["entrata"].strftime("%Y-%m"), z["uscita"].strftime("%Y-%m"))]
        out["crolli"][nome] = {"notti": len(nt), "operazioni": oo, "mese_conto": float((1 + S["A"][mese]).prod() - 1), "mese_spy": float((1 + sp[mese]).prod() - 1)}
    # ---- 2000-2015, informazione
    idv = q.loc["2000-01-03":"2015-12-31"].index
    spv = spy["AdjClose"].pct_change().reindex(idv); cv = contanti_tutti(idv)
    out["2000_2015"] = {"SPY": riassunto(spv, cv, spv)}
    for v, k in QUOTE.items():
        x, d = conto(q, ops, "2000-01-03", "2015-12-31", k)
        p = min(d["operazioni"], key=lambda z: z["rend"])
        out["2000_2015"][v] = {**riassunto(x, cv, spv), "operazioni": len(d["operazioni"]), "peggiore": [str(p["entrata"].date()), p["rend"]],
                               "margine_min_chiusura": d["margine_min_chiusura"], "vendite_forzate": d["vendite_forzate"]}
    A_ = out["versioni"]["A"]
    out["lettura"] = {"1_rende_piu_e_discesa": A_["criterio1"], "2_probabilita": bool(min(A_["p_sharpe_sopra_spy"], A_["p_differenza_scontata"]) >= 0.80),
                      "3_rimescolato": out["rimescolato"]["passano"] <= 5, "4_esame": A_["giudizio"]["passa"]}
    tab = pd.DataFrame({"A": S["A"], "B": S["B"], "SPY": sp, "contanti": c}); vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_giornaliere.csv", index_label="data")
    pd.DataFrame(D["A"]["operazioni"]).drop(columns="base").to_csv(RIS / "operazioni_A.csv", index=False)
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    registra(out)
    return out


def registra(out):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    campi = "ora_utc prova variante parametri impronta scala seme commit giorni operazioni annuo discesa sharpe_oltre_contanti t prob_sharpe_spy prob_differenza esito note".split()
    righe = []
    base = {"soglia": 0.1, "uscita": "t+2", "fondo": "QQQ"}
    def riga(nome, par, m, esito, note=""):
        p = json.dumps({**base, **par}, sort_keys=True)
        righe.append({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 236, "variante": nome, "parametri": p,
                      "impronta": hashlib.sha256(p.encode()).hexdigest()[:12], "scala": "giorni", "seme": SEME, "commit": "non letto (vietato dall'incarico)",
                      "giorni": 2264, "operazioni": m.get("operazioni", ""), "annuo": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                      "sharpe_oltre_contanti": round(m["sharpe_oltre_contanti"], 3), "t": round(m["t_robusto"], 3) if "t_robusto" in m else "",
                      "prob_sharpe_spy": round(m["p_sharpe_sopra_spy"], 3) if "p_sharpe_sopra_spy" in m else "",
                      "prob_differenza": round(m["p_differenza_scontata"], 3) if "p_differenza_scontata" in m else "", "esito": esito, "note": note})
    for v, k in QUOTE.items():
        m = out["versioni"][v]
        riga(v, {"quota": k, "scarto": SCARTO}, m, m["giudizio"]["scritta"], "versione fissata" if v == "A" else "seconda versione")
    riga("controllo-35-quota-100", {"quota": 1.0, "costi": "quelli della 35"}, out["35_controllo"], "controllo di parita'", f"scarto max {out['parita_35']:.1e}")
    for nome, X in out["accanto"].items():
        for v, m in X.items():
            riga(f"{v}-accanto-{nome}", {"quota": QUOTE[v], "lettura": nome}, m, m["giudizio"]["scritta"], "lettura accanto, non e' una versione")
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=campi)
        if nuovo:
            w.writeheader()
        w.writerows(righe)


if __name__ == "__main__":
    o = main()
    print("parita", o["parita_35"], o["parita_motore_conto"], "cavallo", o["operazioni_a_cavallo_2015_2016"], "lettura", o["lettura"])
    s = o["SPY"]; print(f"SPY ann {s['annuo']:.4f} dd {s['discesa']:.4f}")
    for v, m in o["versioni"].items():
        print(v, f"ann {m['annuo']:.4f} dd {m['discesa']:.4f} sh {m['sharpe_oltre_contanti']:.3f} pS {m['p_sharpe_sopra_spy']:.3f} pD {m['p_differenza_scontata']:.3f} t {m['t_robusto']:.2f} p {m['probabilita']:.3f} op {m['operazioni']} notti {m['notti']}", m["giudizio"]["scritta"])
        print("  perdita composta zero", m["anni_perdita_composta_zero"], "interessi", m["anni_perdita_composta_interessi"], "peggiore", m["peggiore_operazione"], "marg", round(m["margine_min_chiusura"], 3))
    print("rimesc", o["rimescolato"])
