"""Prova 317: vendere lo SPY nei giorni in cui il Tesoro incassa molto contante. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso, dalla radice del repository (dopo scarica.py): python3 -m stock.ricerca.prova_317.prova"""
import csv, json, math, subprocess, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
SEME, GIRI = 317, 1000
SEC, FINRA, FINRA_MAX, AZIONE, PRESTITO = 20.60e-6, 0.000166, 8.30, 0.0043, 0.03
VERSIONI = {"A": ("SPY", -1), "B": ("QQQ", -1), "C": ("SPY", 1)}


def yahoo(s):
    return pd.read_csv(DATI / f"{s}.csv", index_col=0, parse_dates=True).loc["2014-01-01":"2024-12-31"]


def segnale():
    y = yahoo("SPY"); S = y.index
    feste = USFederalHolidayCalendar().holidays("2013-01-01", "2026-01-31")
    banca = np.busdaycalendar(holidays=feste.values.astype("datetime64[D]"))
    d = pd.read_csv(DATI / "p317" / "emissioni.csv.gz", na_values=["null"], parse_dates=["issue_date", "maturity_date", "auction_date", "announcemt_date"])
    d["accettato"] = d.total_accepted.fillna(d.offering_amt)
    d = d[d.maturity_date >= "2013-01-01"].copy()
    pag = np.busday_offset(d.maturity_date.values.astype("datetime64[D]"), 0, roll="forward", busdaycal=banca)

    def seduta(v):
        i = S.searchsorted(pd.DatetimeIndex(v))
        return np.where(i < len(S), i, -1)
    d["e"], d["s"] = seduta(d.issue_date), seduta(pag)
    noto = np.zeros(len(S)); vero = np.zeros(len(S))
    for col, segno in (("e", 1.0), ("s", -1.0)):
        x = d[d[col] >= 1]
        prima = S[x[col].values - 1]                                                # la seduta prima di D
        annunciato = x.announcemt_date.values <= prima.values
        importo = np.where(x.auction_date.values <= prima.values, x.accettato, x.offering_amt) if segno > 0 else x.accettato.values
        np.add.at(noto, x[col].values, segno * importo * annunciato)
        np.add.at(vero, x[col].values, segno * x.accettato.values)
    soglia = np.full(len(S), np.nan)
    for t in range(252, len(S)):
        w = vero[t - 252:t]
        soglia[t] = np.percentile(w[w > 0], 75)
    return pd.DataFrame({"netto_noto": noto, "netto_vero": vero, "soglia": soglia, "segnale": noto > soglia}, index=S)


def prezzi():
    c = pd.read_csv(DATI / "p317" / "chiusure.csv", parse_dates=["g"]).dropna(subset=["ch"])
    out = {}
    for s in ("SPY", "QQQ"):
        y = yahoo(s); f = y["Adj Close"] / y.Close
        div = y.Close.shift(1) * (1 - f.shift(1) / f)
        div = div.where(div > 0.02, 0.0).fillna(0.0)
        if s == "QQQ": div.loc["2020-09-21"] = 0.388
        p = c[c.sim == s].set_index("g").ch
        idx = y.loc["2016-01-04":].index
        assert p.reindex(idx).notna().all(), f"mancano aste di {s}"
        out[s] = pd.DataFrame({"p": p.reindex(idx), "div": div.reindex(idx)})
    return out


def simula(P, lato, tieni, cassa, notti, prestito=PRESTITO):
    """P = (prezzi, dividendi); tieni[t] vero = posizione dalla chiusura di t-1 a quella di t; lato -1 venduto, +1 comprato."""
    p, div = P; n = len(p); conto = 10000.0; q = 0; contante = 0.0
    r = np.zeros(n); spese = 0.0; prestiti = 0.0; op = 0; quote = []; margine = np.inf
    for t in range(1, n):
        inizio = conto
        if tieni[t] and q == 0:
            q = int(conto // p[t - 1]); op += 1; quote.append(q * p[t - 1] / conto)
            v = q * p[t - 1]; c = q * AZIONE + ((v * SEC + min(q * FINRA, FINRA_MAX)) if lato < 0 else 0.0)
            conto -= c; spese += c; contante = conto - v
        if tieni[t]:
            interesse = (inizio if lato < 0 else max(contante, 0.0)) * cassa[t]
            costo = q * p[t - 1] * prestito * notti[t] / 360 if lato < 0 else 0.0
            conto += lato * q * (p[t] - p[t - 1] + div[t]) + interesse - costo
            spese += costo; prestiti += costo; contante += lato * q * div[t] + interesse
            if lato < 0 and q: margine = min(margine, conto / (q * p[t]))
            if t == n - 1 or not tieni[t + 1]:
                c = q * AZIONE + ((q * p[t] * SEC + min(q * FINRA, FINRA_MAX)) if lato > 0 else 0.0)
                conto -= c; spese += c; q = 0
        else:
            conto += inizio * cassa[t]
        r[t] = conto / inizio - 1
    return {"r": r[1:], "spese": spese, "prestito": prestiti, "operazioni": op, "venduto_medio": float(np.mean(quote)), "venduto_minimo": float(np.min(quote)),
            "margine_min": None if not np.isfinite(margine) else float(margine), "finale": conto, "giorni_dentro": int(np.sum(tieni[1:]))}


def annuo(r):
    return float(np.prod(1 + r) ** (252 / len(r)) - 1)


def discesa(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r)])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def registra(riga):
    f = QUI / "varianti.csv"
    campi = ["quando", "commit", "seme", "variante", "giorni", "giorni_dentro", "operazioni", "annuo", "discesa", "sharpe_252", "spese", "criterio", "p_spy", "p_diff", "p_esame", "t",
             "anni_in_perdita", "rimescolato_su_1000", "esito", "note"]
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, campi)
        if nuovo: w.writeheader()
        w.writerow(riga)


def main():
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    base = lambda n: {"quando": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "commit": commit, "seme": SEME, "variante": n}
    try:
        S, P = segnale(), prezzi()
        idx = P["SPY"].index; g = idx[1:]
        assert idx.equals(P["QQQ"].index)
        sig = S.segnale.reindex(idx).to_numpy(bool)
        cs = contanti_giornalieri(idx); cassa = cs.to_numpy(float); c = cs.iloc[1:]
        notti = np.concatenate([[0], np.diff(idx.values).astype("timedelta64[D]").astype(int)])
        X = {s: (P[s].p.to_numpy(float), P[s]["div"].to_numpy(float)) for s in P}
        tieni = {n: (sig if lato < 0 else ~sig) for n, (_, lato) in VERSIONI.items()}
        sim = {n: simula(X[s], lato, tieni[n], cassa, notti) for n, (s, lato) in VERSIONI.items()}
        p, d = X["SPY"]
        spy = pd.Series((p[1:] + d[1:]) / p[:-1] - 1, index=g)
        R = {n: pd.Series(sim[n]["r"], index=g) for n in sim}
        sv = [E.sharpe(R[n] - c) for n in VERSIONI]; sd = [E.sharpe(R[n] - spy) for n in VERSIONI]
        out = {}
        for n, (s, lato) in VERSIONI.items():
            x = R[n]; es = E.esame(x, spy, contanti=c, sharpe_versioni=sv, n_versioni=3)
            ed = E.esame(x - spy, sharpe_versioni=sd, n_versioni=3)
            iv, m, mb = es["in_vigore"], es["misure"], es["confronto_spy"]["misure"]
            tetto = min(iv["giorni_efficaci"], len(x))
            comp = {int(a): float((1 + v).prod() - (1 + c[v.index]).prod()) for a, v in x.groupby(x.index.year)}
            G = giudizio(es)
            v = {k: sim[n][k] for k in sim[n] if k != "r"}
            v.update(giorni=len(x), annuo=annuo(x.values), discesa=discesa(x.values), sharpe_252=E.sharpe(x), sharpe_oltre=m["sharpe"],
                     spy_annuo=annuo(spy.values), spy_discesa=discesa(spy.values), spy_sharpe_252=E.sharpe(spy), spy_sharpe_oltre=mb["sharpe"],
                     p_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"],
                     p_spy_tetto=E.prob_non_fortuna(m["sharpe"], tetto, m["asimmetria"], m["curtosi"], soglia_annua=mb["sharpe"]),
                     p_diff=ed["esame"]["sconto"]["probabilita"], p_esame=es["esame"]["sconto"]["probabilita"], t=iv["t_robusto"],
                     t_tetto=m["sharpe"] * math.sqrt(tetto / 252), n_eff=iv["giorni_efficaci"], anni_somma=es["per_anno"], anni_composto_oltre=comp,
                     anni_perdita_composto=[a for a, q in comp.items() if not q > 0], giudizio=G,
                     anni_conto={int(a): float((1 + q).prod() - 1) for a, q in x.groupby(x.index.year)},
                     anni_spy={int(a): float((1 + q).prod() - 1) for a, q in spy.groupby(spy.index.year)},
                     giorni_dentro_anno={int(a): int(q) for a, q in pd.Series(tieni[n][1:], index=g).groupby(g.year).sum().items()})
            v["criterio"] = bool(v["annuo"] > v["spy_annuo"] and v["discesa"] >= v["spy_discesa"])
            out[n] = v
        # segnale rimescolato (versione A, lo stesso per le altre come informazione sulla A)
        rng = np.random.default_rng(SEME); strati = {}
        for t in range(1, len(idx)):
            strati.setdefault((idx[t].year, idx[t].dayofweek), []).append(t)
        passati = superati = 0; ann = []
        for _ in range(GIRI):
            m2 = np.zeros(len(idx), bool)
            for ii in strati.values():
                m2[rng.choice(ii, int(sig[ii].sum()), replace=False)] = True
            r = simula(X["SPY"], -1, m2, cassa, notti)["r"]; a = annuo(r); ann.append(a)
            passati += int(a > out["A"]["spy_annuo"] and discesa(r) >= out["A"]["spy_discesa"]); superati += int(a > out["A"]["annuo"])
        out["A"].update(rimescolato=passati, rimescolato_superano_A=superati, rimescolato_annuo_mediano=float(np.median(ann)))
        # informazioni, fuori dall'esame
        info = {}
        for k, q in (("prestito zero", 0.0), ("prestito 15%", 0.15)):
            for n in ("A", "B"):
                s, lato = VERSIONI[n]; z = pd.Series(simula(X[s], lato, tieni[n], cassa, notti, prestito=q)["r"], index=g)
                e = E.esame(z, spy, contanti=c, sharpe_versioni=sv, n_versioni=3)
                info[f"{n} {k}"] = {"annuo": annuo(z.values), "discesa": discesa(z.values), "giudizio": giudizio(e)["scritta"]}
        lordo = pd.Series(np.where(sig[1:], -spy.values, 0.0), index=g)
        info["SPY nei giorni del segnale"] = {"giorni": int(sig[1:].sum()), "media": float(spy[sig[1:]].mean()), "media_altri": float(spy[~sig[1:]].mean()), "somma_annua_venduto_senza_spese": float(lordo.mean() * 252)}
        out["informazioni"] = info
    except Exception:
        for n in VERSIONI:
            registra({**base(n), "esito": "FALLITA", "note": traceback.format_exc(limit=2).replace("\n", " | ")[:300]})
        raise
    for n in VERSIONI:
        v = out[n]
        registra({**base(n), **{k: (round(v[k], 4) if isinstance(v[k], float) else v[k]) for k in ("giorni", "giorni_dentro", "operazioni", "annuo", "discesa", "sharpe_252", "spese", "criterio", "p_spy", "p_diff", "p_esame", "t")},
                  "anni_in_perdita": " ".join(map(str, v["giudizio"]["anni_in_perdita"])), "rimescolato_su_1000": v.get("rimescolato", ""), "esito": v["giudizio"]["scritta"], "note": "fissata" if n == "A" else ""})
    pd.DataFrame({**R, "SPY": spy, "contanti": c}).to_csv(QUI / "rendimenti_giornalieri.csv")
    S.loc[idx].to_csv(QUI / "segnale.csv")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    for n in VERSIONI:
        v = out[n]
        print(f"{n}: op {v['operazioni']} gg {v['giorni_dentro']} annuo {v['annuo']:.2%} disc {v['discesa']:.1%} sh {v['sharpe_252']:.2f} spese {v['spese']:.0f} | SPY {v['spy_annuo']:.2%} {v['spy_discesa']:.1%} {v['spy_sharpe_252']:.2f}")
        print(f"   crit {v['criterio']} pspy {v['p_spy']:.3f}/{v['p_spy_tetto']:.3f} pdiff {v['p_diff']:.3f} pes {v['p_esame']:.3f} t {v['t']:.2f}/{v['t_tetto']:.2f} mesc {v.get('rimescolato')}/{v.get('rimescolato_superano_A')}")
        print("  ", v["giudizio"]["scritta"], "| composto", v["anni_perdita_composto"], "| quota", round(v["venduto_medio"], 3), round(v["venduto_minimo"], 3), "margine", v["margine_min"])
        print("   anni", {a: round(q * 100, 1) for a, q in v["anni_conto"].items()})
    print(json.dumps(out["informazioni"]))


if __name__ == "__main__":
    main()
