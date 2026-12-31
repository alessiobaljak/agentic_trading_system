"""Prova 263: conto, lettura scritta prima ed esame (REGOLE.md, AMBIGUITA.md). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_263.prova controlli | conto"""
import csv, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_263 import dati as A

QUI = A.QUI; D = A.D; RIS = A.RIS
SEME, GIRI, BASE = 263, 200, 10_000.0
VERSIONI = {"V1": (0.0, 1.0, 0.0), "V2": (0.5, 0.5, 0.0), "V3": (1.0, 0.3, 0.3)}          # SPY, paniere, corti


def carica():
    T = A.tavole(); U = pd.read_parquet(D / "universo.parquet")
    spy = pd.read_csv(QUI.parent / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date"); spy = vault.taglia(spy)
    cal = T["c"].index; spy = spy.reindex(cal); assert spy["Adj Close"].notna().all(), "buchi nello SPY"
    nomi_col = ["#SPY"] + sorted(U.sid.unique())
    O = T["o"].reindex(columns=nomi_col); C = T["c"].reindex(columns=nomi_col); CR = T["cr"].reindex(columns=nomi_col)
    C["#SPY"] = spy["Adj Close"]; O["#SPY"] = spy.Open * spy["Adj Close"] / spy.Close; CR["#SPY"] = spy.Close
    ha = (O.notna() & C.notna()).to_numpy()
    Cp = C.ffill().shift(1)
    notte = np.where(ha & Cp.notna().to_numpy(), (O / Cp).to_numpy(), 1.0)
    giorno = np.where(ha, (C / O).to_numpy(), 1.0)
    crf = CR.ffill()
    ga = (O * CR / C).to_numpy(); ga = np.where(ha, ga, crf.shift(1).to_numpy()); gc = crf.to_numpy()
    col = {s: i for i, s in enumerate(nomi_col)}
    primo = int(np.argmax(cal >= pd.Timestamp("2017-01-01")))
    mesi = []
    for t, u in U.groupby("t"):
        m = pd.Period(t, "M") + 1
        d = int(np.argmax(cal.to_period("M") == m))
        u = u.sort_values(["pret", "sid"], ascending=[False, True])
        top100 = np.zeros(len(nomi_col), bool); top100[[col[s] for s in u.sid[u.rango <= 100]]] = True; top100[0] = True
        mesi.append(dict(d=d, t=t, idx=np.array([col[s] for s in u.sid]), pret=u.pret.to_numpy(), id=u["id"].to_numpy(), top100=top100))
    return dict(cal=cal, col=nomi_col, ha=ha, notte=notte, giorno=giorno, ga=ga, gc=gc, primo=primo, mesi=mesi, C=C, T=T, U=U)


def scegli(pret, idv):
    """pret, idv in ordine qualunque: posizioni delle 100 vincenti, del paniere (50) e delle perdenti continue (50)."""
    ordine = np.argsort(-pret, kind="stable")
    alti, bassi = ordine[:100], ordine[-100:]
    paniere = alti[np.lexsort((-pret[alti], idv[alti]))][:50]
    perdenti = bassi[np.lexsort((pret[bassi], idv[bassi]))][:50]
    return alti, paniere, perdenti


def spese(delta, prezzo, top100):
    """delta in dollari (positivo = compro). Scarto, tassa SEC, FINRA, registro degli scambi; per titolo."""
    a = np.abs(delta); q = a / prezzo; v = delta < 0
    return (a * np.where(top100, 0.0002, 0.0005) + 0.000003 * q + np.where(v, a * 20.60e-6 + np.minimum(0.000166 * q, 8.30), 0.0))


def simula(S, scelte, w_spy, w_lunghi, w_corti, prestito=0.03, compensato=False):
    cal = S["cal"]; N = len(S["col"]); v = np.zeros(N); cassa = BASE; prima = BASE
    ribilancio = {m["d"]: (m, s) for m, s in zip(S["mesi"], scelte)}
    top = None; ultimo_prezzo = None
    R, st = [], dict(spese=0.0, scambi=0.0, interessi=0.0, prestito=0.0, chiusure_forzate=0, corti_voluti=0, corti_impossibili=0, espo_corta=[], margine_minimo=np.inf, equita=[])
    for d in range(S["primo"], len(cal)):
        if d > S["primo"]:
            lunghi = v[v > 0].sum(); corti = -v[v < 0].sum(); eq = cassa + v.sum(); gg = (cal[d] - cal[d - 1]).days
            debito = max(0.0, lunghi - eq - (corti if compensato else 0.0))
            i1 = debito * 0.0675 * gg / 360; i2 = corti * prestito * gg / 360
            cassa -= i1 + i2; st["interessi"] += i1 / eq; st["prestito"] += i2 / eq
            v = v * S["notte"][d]
        if d in ribilancio:
            m, (lun, cor) = ribilancio[d]; top = m["top100"]; eq = cassa + v.sum(); ha = S["ha"][d]; p = S["ga"][d]
            T = np.zeros(N)
            if w_spy: T[0] = w_spy * eq
            if w_lunghi: T[lun] = w_lunghi * eq / len(lun)
            if w_corti:
                q = np.floor(w_corti * eq / len(cor) / np.where(ha[cor], p[cor], np.inf))
                T[cor] = -q * np.nan_to_num(p[cor]); st["corti_voluti"] += len(cor); st["corti_impossibili"] += int((q == 0).sum())
            T = np.where(ha, T, np.where(T != 0, v, 0.0))          # senza barra: chi resta resta com'è, chi è nuovo non entra, chi esce è venduto all'ultima chiusura
            delta = T - v; m_ = np.abs(delta) > 1e-9
            c = spese(delta[m_], p[m_], top[m_]).sum()
            cassa -= delta.sum() + c; st["spese"] += c / eq; st["scambi"] += np.abs(delta).sum() / eq; v = T
            if w_corti: st["espo_corta"].append(-v[v < 0].sum() / eq)
        v = v * S["giorno"][d]
        eq = cassa + v.sum()
        L = np.flatnonzero(v > 1e-9); K = np.flatnonzero(v < -1e-9)
        richiesta = 0.25 * v[L].sum() + (0.05 * v[0] if v[0] > 0 else 0.0)
        if len(K):
            p = S["gc"][d][K]; q = -v[K] / p
            richiesta += np.where(p < 5, np.maximum(2.5 * q, -v[K]), np.maximum(5 * q, -0.30 * v[K])).sum()
        if richiesta > 0: st["margine_minimo"] = min(st["margine_minimo"], eq / richiesta)
        if eq < richiesta:
            m_ = np.abs(v) > 1e-9
            c = spese(-v[m_], S["gc"][d][m_], top[m_]).sum(); cassa += v.sum() - c; v = np.zeros(N); eq = cassa; st["chiusure_forzate"] += 1
        assert eq > 0, "conto sotto zero"
        R.append(eq / prima - 1); prima = eq
    return pd.Series(R, index=cal[S["primo"]:]), st


def serie_spy(S):
    g, n = S["giorno"][:, 0], S["notte"][:, 0]; r = (g * n - 1)[S["primo"]:]; r[0] = g[S["primo"]] - 1
    return pd.Series(r, index=S["cal"][S["primo"]:])


def base_scelte(S):
    out = []
    for m in S["mesi"]:
        _, p, q = scegli(m["pret"], m["id"]); out.append((m["idx"][p], m["idx"][q]))
    return out


def rimescolate(S, rng, solo_id):
    out = []
    for m in S["mesi"]:
        if solo_id:
            alti, _, _ = scegli(m["pret"], m["id"]); ids = rng.permutation(m["id"][alti]); pr = m["pret"][alti]
            p = alti[np.lexsort((-pr, ids))][:50]
        else:
            perm = rng.permutation(len(m["idx"])); _, p, _ = scegli(m["pret"][perm], m["id"][perm])
        out.append((m["idx"][p], None))
    return out


def totale(r):
    eq = np.r_[1.0, np.cumprod(1 + r.to_numpy())]
    return dict(totale=float(eq[-1] - 1), annuo=float(eq[-1] ** (252 / len(r)) - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()))


def punto1(a, s):
    return a["totale"] > s["totale"] and a["discesa"] >= s["discesa"]


def controlli():
    S = carica(); cal = S["cal"]; T = S["T"]
    manca = []; fine = []; salti = []
    for m, (lun, cor) in zip(S["mesi"], base_scelte(S)):
        d = m["d"]; e = int(np.argmax(cal.to_period("M") > cal[d].to_period("M"))) or len(cal)
        for i in np.r_[lun, cor]:
            h = S["ha"][d:e, i]
            manca.append((~h).sum() / len(h))
            if not h[-1]: fine.append((str(cal[d].date()), S["col"][i]))
    sel = S["U"].sid.unique()
    r = T["r"][sel]; x = r.stack(); x = x[x.abs() > 0.6]
    x.rename("r").to_csv(RIS / "salti_oltre_60.csv")
    pd.DataFrame(fine, columns=["ingresso", "sid"]).to_csv(RIS / "spariti_nel_mese.csv", index=False)
    print(f"giorni di borsa {len(cal)} ({cal[0].date()}..{cal[-1].date()}); dal primo ingresso {len(cal) - S['primo']}; portafogli {len(S['mesi'])}")
    print(f"giorni senza barra fra i titoli scelti: {100 * np.mean(manca):.3f}%; scelti che smettono di scambiare nel mese: {len(fine)}")
    print(f"salti oltre il 60% in un giorno nelle serie dell'universo: {len(x)} (risultati/salti_oltre_60.csv)")


def registra(righe):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta", "scala_di_tempo", "commit", "seme", "giorni", "annuo_composto", "discesa_max", "sharpe_oltre_contanti", "esito", "note"])
        for nome, par, gg, m, sh, esito, note in righe:
            p = json.dumps(par)
            w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), 263, nome, p, hashlib.sha1(p.encode()).hexdigest()[:10], "giorni (ribilancio mensile)", "non salvato in git", SEME, gg,
                        f"{m['annuo']:.4f}", f"{m['discesa']:.4f}", f"{sh:.3f}", esito, note])


def conto():
    S = carica(); scelte = base_scelte(S); spy = serie_spy(S); c = contanti_giornalieri(spy.index); ms = totale(spy)
    serie, st = {}, {}
    for k, (a, b, q) in VERSIONI.items(): serie[k], st[k] = simula(S, scelte, a, b, q)
    info = {"V3 prestito zero (informazione)": simula(S, scelte, *VERSIONI["V3"], prestito=0.0)[0],
            "V3 debito compensato (informazione)": simula(S, scelte, *VERSIONI["V3"], compensato=True)[0]}
    for x in list(serie.values()) + list(info.values()): vault.controlla_serie(x)
    pd.DataFrame({**serie, **info, "SPY": spy, "contanti": c}).to_csv(RIS / "serie.csv")
    sh = [E.sharpe(x - c) for x in serie.values()]; diff = {k: x - spy for k, x in serie.items()}; shd = [E.sharpe(x) for x in diff.values()]
    out = {"SPY": {**ms, "sharpe": E.sharpe(spy - c), "discesa_oltre_contanti": E.misure(spy - c)["discesa_max"]}}
    for k, x in serie.items():
        es = E.esame(x, spy, contanti=c, sharpe_versioni=sh, n_versioni=3); g = giudizio(es)
        ed = E.esame(diff[k], sharpe_versioni=shd, n_versioni=3)
        e = x - c; m = E.misure(e); n = min(es["in_vigore"]["giorni_efficaci"], len(e))
        sc = [v for v in sh if abs(v * math.sqrt(len(e) / 252)) <= 3.0]
        composti = {int(a): float((1 + x[x.index.year == a]).prod() - (1 + c[c.index.year == a]).prod()) for a in sorted(set(x.index.year))}
        anni = {int(a): (float((1 + x[x.index.year == a]).prod() - 1), float((1 + spy[spy.index.year == a]).prod() - 1)) for a in sorted(set(x.index.year))}
        nd = min(ed["in_vigore"]["giorni_efficaci"], len(x))
        out[k] = {**totale(x), "sharpe": m["sharpe"], "giorni": len(x),
                  "spese_annue": st[k]["spese"] / len(x) * 252, "scambi_annui": st[k]["scambi"] / len(x) * 252, "prestito_annuo": st[k]["prestito"] / len(x) * 252, "interessi_annui": st[k]["interessi"] / len(x) * 252,
                  "punto1": punto1(totale(x), ms), "prob_2a": es["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_2b": ed["esame"]["sconto"]["probabilita"],
                  "diff_sharpe": shd[list(serie).index(k)], "esame": g["scritta"], "anni_in_perdita": es["esame"]["anni_non_positivi"], "per_anno_oltre_contanti": es["per_anno"],
                  "t": es["in_vigore"]["t_robusto"], "prob": es["esame"]["sconto"]["probabilita"], "prob_senza_sconto": es["in_vigore"]["probabilita"],
                  "giorni_efficaci": es["in_vigore"]["giorni_efficaci"], "t_limitato": m["sharpe"] * math.sqrt(n / 252),
                  "prob_limitata_senza_sconto": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"]),
                  "prob_2a_limitata": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=es["confronto_spy"]["misure"]["sharpe"]),
                  "prob_2b_limitata_senza_sconto": E.prob_non_fortuna(E.sharpe(diff[k]), nd, E.misure(diff[k])["asimmetria"], E.misure(diff[k])["curtosi"]),
                  "anni_composti_oltre_contanti": composti, "anni_strategia_spy": anni,
                  "anni_in_perdita_composti": [a for a, v in composti.items() if not v > 0],
                  "chiusure_forzate": st[k]["chiusure_forzate"], "margine_minimo": st[k]["margine_minimo"],
                  "corti_impossibili": (st[k]["corti_impossibili"], st[k]["corti_voluti"]), "esposizione_corta_media": float(np.mean(st[k]["espo_corta"])) if st[k]["espo_corta"] else 0.0,
                  "discesa_oltre_contanti": m["discesa_max"]}
    for k, x in info.items(): out[k] = {**totale(x), "sharpe": E.sharpe(x - c)}
    rng = np.random.default_rng(SEME)
    for nome, solo in (("rimescolato", False), ("rimescolato solo ID", True)):
        R = []
        for _ in range(GIRI):
            x, s = simula(S, rimescolate(S, rng, solo), *VERSIONI["V1"]); R.append({**totale(x), "sharpe": E.sharpe(x - c), "scambi": s["scambi"] / len(x) * 252, "spese": s["spese"] / len(x) * 252})
        R = pd.DataFrame(R); R.to_csv(RIS / f"{nome.replace(' ', '_')}.csv", index=False)
        passa = int(((R.totale > ms["totale"]) & (R.discesa >= ms["discesa"])).sum())
        out[nome] = {"giri": GIRI, "passano_punto1": passa, "annuo_mediano": float(R.annuo.median()), "annuo_95": float(R.annuo.quantile(.95)), "discesa_mediana": float(R.discesa.median()),
                     "sharpe_mediano": float(R.sharpe.median()), "quota_sotto_V1": float((R.annuo < out["V1"]["annuo"]).mean()), "scambi_annui": float(R.scambi.median()), "spese_annue": float(R.spese.median())}
    v = out["V1"]
    out["lettura"] = {"1": bool(v["punto1"]), "2a": bool(v["prob_2a"] >= 0.80 and v["sharpe"] > out["SPY"]["sharpe"]), "2b": bool(v["prob_2b"] >= 0.80),
                      "3": bool(out["rimescolato"]["passano_punto1"] <= 10), "4": v["esame"]}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    righe = [(k, {"spy": a, "paniere": b, "corti": q}, len(serie[k]), out[k], out[k]["sharpe"], out[k]["esame"], "versione scritta" + ("; fissata" if k == "V1" else "")) for k, (a, b, q) in VERSIONI.items()]
    righe += [(k, {"base": "V3"}, len(info[k]), out[k], out[k]["sharpe"], "informazione", "fuori da esame e criterio") for k in info]
    righe += [(n, {"base": "V1", "giri": GIRI}, len(spy), {"annuo": out[n]["annuo_mediano"], "discesa": out[n]["discesa_mediana"]}, out[n]["sharpe_mediano"], f"passano il punto 1: {out[n]['passano_punto1']}/{GIRI}", "mediane dei giri") for n in ("rimescolato", "rimescolato solo ID")]
    registra(righe)
    print(f"SPY annuo {ms['annuo']:.2%} discesa {ms['discesa']:.2%} sharpe {out['SPY']['sharpe']:.2f}")
    for k in VERSIONI:
        o = out[k]; print(f"{k} annuo {o['annuo']:.2%} discesa {o['discesa']:.2%} sharpe {o['sharpe']:.2f} 2a {o['prob_2a']:.2f} 2b {o['prob_2b']:.2f} t {o['t']:.2f} prob {o['prob']:.2f} anni persi {o['anni_in_perdita']} composti {o['anni_in_perdita_composti']}")
    print(out["lettura"])
    for n in ("rimescolato", "rimescolato solo ID"): print(n, {k: round(v, 3) for k, v in out[n].items()})


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    {"controlli": controlli, "conto": conto}[sys.argv[1]]()
