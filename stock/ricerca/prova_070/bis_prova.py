"""Prova 70 bis: decisione a D+1, ordine all'apertura di D+2, SPY 80% + accordi, 4 versioni, lettura scritta prima.
Lancio: python3 -m stock.ricerca.prova_070.bis_prova scarti   (nessun rendimento)  |  corri"""
import csv, gzip, hashlib, json, sys, traceback
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_070 import prova as P, bis_dati as B

QUI = P.QUI; RIS = B.RIS; D70B = B.D70B
ATTESI = {"SC14D9C": 30, "SC 14D9": 30, "DEFM14A": 60, "PREM14A": 100}
COMM, COMM_ALTA, COMM_SPY = 0.0007, 0.0015, 0.0001
DEBITO, PESO_MAX = 0.0675, 0.05
VERSIONI = {"V0": {"soglia": 0.10, "L": 0.80, "spy": 0.80}, "V1": {"soglia": None, "L": 0.80, "spy": 0.80},
            "V2": {"soglia": 0.20, "L": 0.80, "spy": 0.80}, "V3": {"soglia": 0.10, "L": 1.00, "spy": 0.0}}
INIZIO = pd.Timestamp("2016-01-04")


def decidi(sym: dict, D: int, offerta: float, forma: str) -> dict:
    """Usa i prezzi fino a D+1; di D+2 solo l'esistenza dell'apertura (l'ordine va lì). `motivo` vuoto = ammesso."""
    n = len(sym["C"]); r = {"motivo": "", "scarto": np.nan, "annuo": np.nan, "scambiato": np.nan, "chiusura_D1": np.nan}
    if D + 2 >= n or np.isnan(sym["Cr"][D + 1]):
        r["motivo"] = "nessun prezzo a D+1"; return r
    c = float(sym["Cr"][D + 1]); r["chiusura_D1"] = c
    val = np.nan_to_num(sym["Cr"][D - 18:D + 2] * sym["V"][D - 18:D + 2], nan=0.0); r["scambiato"] = float(np.median(val))
    r["scarto"] = offerta / c - 1; r["annuo"] = r["scarto"] * 252 / ATTESI[forma]
    if c < 3:
        r["motivo"] = "chiusura di D+1 sotto 3 dollari"
    elif r["scambiato"] < 1e6:
        r["motivo"] = "scambi sotto 1 milione"
    elif np.isnan(sym["O"][D + 2]):
        r["motivo"] = "nessuna apertura a D+2"
    return r


def compra(versione: dict, annuo: float, scarto: float) -> bool:
    return bool(scarto > 0) if versione["soglia"] is None else bool(annuo > versione["soglia"])


def piano(cand: list[dict], versione: dict, n: int) -> list[dict]:
    """cand: dict con sym, simbolo, D, scarto, annuo (ammessi). Ordine a D+2, uscita come la 70, un solo accordo aperto per simbolo."""
    tenute = []
    for e in sorted((c for c in cand if compra(versione, c["annuo"], c["scarto"])), key=lambda q: (q["D"], q["simbolo"])):
        E_ = e["D"] + 2
        X, modo, motivo = P.uscita(e["sym"], E_, False, n)
        if X <= E_:
            continue
        if any(a["simbolo"] == e["simbolo"] and a["E"] <= E_ <= a["X"] for a in tenute):
            continue
        tenute.append({**e, "E": E_, "X": X, "motivo": motivo})
    return tenute


def peso(n: int, L: float) -> float:
    return min(PESO_MAX, L / n) if n else 0.0


def simula(tenute, cal, i0, cont, spy_o, spy_c, quota_spy, L, costo_acc=COMM, debito=DEBITO) -> pd.DataFrame:
    """Capitale 1. SPY già in casa alla chiusura di i0-1. Pesi degli accordi rifatti solo quando ne entra uno."""
    n = len(cal)
    q_spy = quota_spy / spy_c[i0 - 1]
    cash = 1.0 - quota_spy - quota_spy * COMM_SPY
    eq_prec, mv_prec, quote, righe = 1.0, 0.0, {}, []
    entra, esce = {}, {}
    for k, q in enumerate(tenute):
        P.riempi(q["sym"]); entra.setdefault(q["E"], []).append(k); esce.setdefault(q["X"], []).append(k)
    for t in range(i0, n):
        giorni = (cal[t] - cal[t - 1]).days
        persi = cont[t] * (max(0.0, cash + mv_prec) - max(0.0, cash))        # solo di lettura: interessi persi sui contanti usati
        interessi = cash * cont[t] if cash >= 0 else cash * debito * giorni / 360
        cash += interessi
        debito_oggi = -min(interessi, 0.0)
        acquisti = vendite = costi = 0.0
        if t == i0:
            costi_inizio = 0.0
        mese = t > i0 and cal[t].month != cal[t - 1].month
        nuovo = t in entra
        if mese or nuovo:
            for k in entra.get(t, []):
                quote[k] = 0.0
            eq_ap = cash + q_spy * spy_o[t] + sum(v * tenute[k]["sym"]["Of"][t] for k, v in quote.items())
            scambiabili = [k for k in quote if not np.isnan(tenute[k]["sym"]["O"][t])] if nuovo else []
            w, stima = peso(len(quote), L), 0.0
            for _ in range(3):                                               # le spese escono dal valore da dividere
                d = {k: w * (eq_ap - stima) / tenute[k]["sym"]["Of"][t] - quote[k] for k in scambiabili}
                d_spy = quota_spy * (eq_ap - stima) / spy_o[t] - q_spy if mese else 0.0
                stima = sum(abs(x) * tenute[k]["sym"]["Of"][t] * costo_acc for k, x in d.items()) + abs(d_spy) * spy_o[t] * COMM_SPY
            for k, x in d.items():
                v = x * tenute[k]["sym"]["Of"][t]; c = abs(v) * costo_acc
                cash -= v + c; costi += c; quote[k] += x
                acquisti += max(v, 0.0); vendite += max(-v, 0.0)
            v = d_spy * spy_o[t]; cash -= v + abs(v) * COMM_SPY; q_spy += d_spy
        for k in esce.get(t, []):
            q = tenute[k]
            if k in quote and q["motivo"] != "fine del periodo di sviluppo":
                v = quote.pop(k) * q["sym"]["Cf"][t]
                c = 0.0 if q["motivo"] == "uscito dalla borsa" else v * costo_acc
                cash += v - c; costi += c; vendite += v
        mv = sum(v * tenute[k]["sym"]["Cf"][t] for k, v in quote.items())
        eq = cash + mv + q_spy * spy_c[t]
        accordi = mv + vendite - acquisti - mv_prec - costi - debito_oggi
        righe.append((cal[t], eq / eq_prec - 1, accordi / eq_prec, (accordi - persi) / eq_prec, len(quote), mv / eq, -min(cash, 0.0) / eq, debito_oggi / eq_prec))
        eq_prec, mv_prec = eq, mv
    return pd.DataFrame(righe, columns=["data", "netto", "accordi", "accordi_meno_interessi_persi", "aperti", "esposizione_accordi", "debito", "costo_debito"]).set_index("data")


# ------------------------------------------------------------------ dati veri
def base():
    cal = P.calendario(); i0 = int(cal.searchsorted(INIZIO))
    s = vault.taglia(pd.read_csv(B.dc.DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index().reindex(cal)
    assert s["Adj Close"].notna().all()
    spy_c = s["Adj Close"].to_numpy(float); spy_o = (s["Open"] * s["Adj Close"] / s["Close"]).to_numpy(float)
    cont_s = contanti_giornalieri(cal[i0:]); cont = contanti_giornalieri(cal).to_numpy(float)
    spy_r = s["Adj Close"].pct_change().iloc[i0:]
    return cal, i0, cont, cont_s, spy_o, spy_c, spy_r


def candidati(cal) -> tuple[list[dict], pd.DataFrame]:
    ev = B.prepara(cal); off = pd.read_csv(D70B / "offerte.csv", keep_default_na=False, na_values={"offerta": [""]}).set_index(["cik", "D"])
    cand, righe = [], []
    for e in ev:
        r = {"cik": e["cik"], "societa": e["nome"], "modulo": e["forma"], "D": str(cal[e["D"]].date()), "anno": cal[e["D"]].year, "simbolo": e["simbolo"],
             "con_prezzi": e["sym"] is not None, "offerta_letta": False, "offerta": np.nan, "motivo": e["scartato"]}
        if e["sym"] is not None:
            o = off.loc[(e["cik"], e["D"])]
            r["offerta"] = o["offerta"]
            if o["motivo"]:
                r["motivo"] = o["motivo"]
            else:
                r["offerta_letta"] = True
                d = decidi(e["sym"], e["D"], float(o["offerta"]), e["forma"]); r.update(d)
                if not d["motivo"]:
                    cand.append({"sym": e["sym"], "simbolo": e["simbolo"], "cik": e["cik"], "forma": e["forma"], "D": e["D"], "anno": r["anno"],
                                 "scarto": d["scarto"], "annuo": d["annuo"], "offerta": float(o["offerta"]), "c1": d["chiusura_D1"]})
        righe.append(r)
    return cand, pd.DataFrame(righe)


def scarti():
    cal = P.calendario(); cand, t = candidati(cal)
    print(t.motivo.replace("", "AMMESSO").value_counts().to_string())
    a = pd.Series([c["annuo"] for c in cand]); s = pd.Series([c["scarto"] for c in cand])
    print("ammessi", len(cand), "scarto>0", int((s > 0).sum()), "annuo>10%", int((a > .10).sum()), "annuo>20%", int((a > .20).sum()))
    print(s.quantile([.05, .25, .5, .75, .95]).round(3).to_dict())


# ------------------------------------------------------------------ misure
def comp(x): return float((1 + x).prod() - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def valuta(sims: dict, spy_r, cont_s) -> dict:
    """Le condizioni 1-4 per ogni versione (decide solo la V0)."""
    sh = [E.sharpe(s["netto"] - cont_s) for s in sims.values()]
    diff = {v: s["netto"] - spy_r for v, s in sims.items()}
    sh_d = [E.sharpe(d) for d in diff.values()]
    out = {}
    for v, s in sims.items():
        x, part = s["netto"], s["accordi"]
        ex = E.esame(x, spy_r, contanti=cont_s, sharpe_versioni=sh, n_versioni=10)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=10)
        anni = part.groupby(part.index.year).sum()
        senza = {a: float(part[part.index.year != a].sum()) for a in (2020, 2021)}
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        dura = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=ex["confronto_spy"]["misure"]["sharpe"] + C.soglia_sharpe(dentro, 10))
        r = {"annuo": annuo(x), "annuo_spy": annuo(spy_r), "discesa": discesa(x), "discesa_spy": discesa(spy_r), "sharpe_oltre_contanti": m["sharpe"],
             "sharpe_spy": ex["confronto_spy"]["misure"]["sharpe"], "t_robusto_esame": iv["t_robusto"], "t_differenza": ed["in_vigore"]["t_robusto"],
             "differenza_media_annua": float(diff[v].mean() * 252), "prob_esame_con_sconto": ex["esame"]["sconto"]["probabilita"],
             "prob_battere_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_differenza_con_sconto": ed["esame"]["sconto"]["probabilita"],
             "prob_battere_spy_dura": dura, "esame_intero_passa": ex["esame"]["passa_esame_e_confronto"], "motivi_esame": "; ".join(ex["esame"]["motivi"]),
             "anni_accordi_positivi": int((anni > 0).sum()), "accordi_senza_2020": senza[2020], "accordi_senza_2021": senza[2021],
             "accordi_senza_2020_e_2021": float(part[~part.index.year.isin([2020, 2021])].sum()),
             "accordi_annuo": float(part.mean() * 252), "accordi_annuo_meno_interessi_persi": float(s["accordi_meno_interessi_persi"].mean() * 252),
             "costo_debito_annuo": float(s["costo_debito"].mean() * 252)}
        r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]))
        r["c2"] = bool(r["anni_accordi_positivi"] >= 6 and senza[2020] > 0 and senza[2021] > 0)
        r["c3"] = bool(r["t_differenza"] >= 2)
        r["c4"] = bool(min(r["prob_battere_spy"], r["prob_differenza_con_sconto"]) >= 0.80)
        r["passa_1_4"] = r["c1"] and r["c2"] and r["c3"] and r["c4"]
        out[v] = r
    return out


def corsa(cand, cal, i0, cont, spy_o, spy_c, costo=COMM, debito=DEBITO, solo=None):
    piani = {v: piano(cand, p, len(cal)) for v, p in VERSIONI.items() if solo is None or v in solo}
    return piani, {v: simula(t, cal, i0, cont, spy_o, spy_c, VERSIONI[v]["spy"], VERSIONI[v]["L"], costo, debito) for v, t in piani.items()}


def per_accordo(tenute):
    r = []
    for q in tenute:
        s = P.riempi(q["sym"]); X = q["X"]; lordo = float(s["Cf"][X] / s["Of"][q["E"]] - 1)
        uscita_pagata = q["motivo"] == "tenuta"
        r.append({"cik": q["cik"], "E": q["E"], "X": X, "motivo_uscita": q["motivo"], "rend": lordo, "netto": (1 + lordo) * (1 - (COMM if uscita_pagata else 0)) / (1 + COMM) - 1,
                  "sedute": X - q["E"], "minimo": float(np.nanmin(s["Cf"][q["E"]:X + 1]) / s["Of"][q["E"]] - 1)})
    return pd.DataFrame(r)


def registra(v, misure, esito, note):
    f = RIS / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("bis_prova.py", "bis_dati.py", "bis_testi.py"))).hexdigest()[:10]
    par = {**VERSIONI[v], "peso_max": PESO_MAX, "spese_accordi": COMM, "debito": DEBITO}
    col = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit_regole", "impronta_codice", "seme", "giorni", "accordi", "misure", "esito", "note"]
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, col)
        if nuovo:
            w.writeheader()
        w.writerow({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": "70bis", "variante": v, "parametri": json.dumps(par),
                    "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
                    "scala_di_tempo": "eventi; decisione D+1, ordine all'apertura D+2, max 180 sedute; conto giornaliero", "commit_regole": "3e540f83 (dal registro)",
                    "impronta_codice": codice, "seme": "nessuno", "giorni": misure.pop("giorni", ""), "accordi": misure.pop("accordi", ""),
                    "misure": json.dumps({k: (round(x, 5) if isinstance(x, float) else x) for k, x in misure.items()}), "esito": esito, "note": note})


def corri():
    cal, i0, cont, cont_s, spy_o, spy_c, spy_r = base()
    cand, tav = candidati(cal)
    try:
        piani, sims = corsa(cand, cal, i0, cont, spy_o, spy_c)
        for s in sims.values():
            vault.controlla_serie(s)
        M = valuta(sims, spy_r, cont_s)
    except Exception:
        for v in VERSIONI:
            registra(v, {}, "FALLITA", traceback.format_exc(limit=3).replace("\n", " | ")[:400])
        raise
    for v, r in M.items():
        registra(v, {"giorni": len(spy_r), "accordi": len(piani[v]), **r}, ("passa 1-4" if r["passa_1_4"] else "non passa") if v == "V0" else "da riportare", "")
    # accanto: spese 0,15% sugli accordi; pareggio del debito
    _, alte = corsa(cand, cal, i0, cont, spy_o, spy_c, costo=COMM_ALTA)
    extra = {"alte": {v: {"annuo": annuo(s["netto"]), "discesa": discesa(s["netto"]), "accordi_annuo": float(s["accordi"].mean() * 252)} for v, s in alte.items()}}
    f = lambda t: annuo(corsa(cand, cal, i0, cont, spy_o, spy_c, debito=t, solo=["V0"])[1]["V0"]["netto"]) - annuo(spy_r)
    if f(0.0) <= 0:
        extra["pareggio_debito"] = f"sotto lo SPY anche con debito a zero ({f(0.0)*100:+.2f} punti)"
    else:
        a, b = 0.0, 1.0
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if f(m) > 0 else (a, m)
        extra["pareggio_debito"] = a
    s0 = sims["V0"]; A = per_accordo(piani["V0"])
    crisi = lambda x: x[(x.index >= "2020-02-01") & (x.index <= "2020-04-30")]
    extra["v0"] = {"comprati": len(A), "aperti_medi": float(s0.aperti.mean()), "aperti_max": int(s0.aperti.max()), "rend_medio": float(A.rend.mean()), "rend_netto_medio": float(A.netto.mean()),
                   "rend_mediano": float(A.rend.median()), "sedute_medie": float(A.sedute.mean()), "perdite_oltre_15": int((A.rend < -0.15).sum()), "perdite_di_passaggio_15": int((A.minimo < -0.15).sum()),
                   "uscite": A.motivo_uscita.value_counts().to_dict(), "discesa_feb_apr_2020": discesa(crisi(s0.netto)), "discesa_feb_apr_2020_spy": discesa(crisi(spy_r)),
                   "rend_feb_apr_2020": comp(crisi(s0.netto)), "rend_feb_apr_2020_spy": comp(crisi(spy_r)), "accordi_feb_apr_2020": float(crisi(s0.accordi).sum()),
                   "correlazione_accordi_spy": float(np.corrcoef(s0.accordi, spy_r)[0, 1]), "esposizione_accordi_media": float(s0.esposizione_accordi.mean()),
                   "esposizione_accordi_max": float(s0.esposizione_accordi.max()), "debito_medio": float(s0.debito.mean()), "quota_giorni_con_debito": float((s0.debito > 0.001).mean())}
    extra["versioni_accordi"] = {v: {"comprati": len(t), "aperti_medi": float(sims[v].aperti.mean()), "rend_medio": float(per_accordo(t).rend.mean()), "sedute_medie": float(per_accordo(t).sedute.mean()),
                                     "perdite_oltre_15": int((per_accordo(t).rend < -0.15).sum()), "esposizione_media": float(sims[v].esposizione_accordi.mean())} for v, t in piani.items()}
    anni = pd.DataFrame({v: s.netto.groupby(s.index.year).apply(comp) for v, s in sims.items()} | {"SPY": spy_r.groupby(spy_r.index.year).apply(comp), "accordi_V0": s0.accordi.groupby(s0.index.year).sum()})
    anni.to_csv(RIS / "anni.csv")
    # eventi
    chi = {v: {(q["cik"], q["D"]) for q in t} for v, t in piani.items()}
    pos = {str(d.date()): i for i, d in enumerate(cal)}
    q0 = {(q["cik"], q["D"]): q for q in piani["V0"]}; a0 = {(q["cik"], q["D"]): r for q, r in zip(piani["V0"], A.to_dict("records"))}
    for v in VERSIONI:
        tav[v] = [(c, pos[d]) in chi[v] for c, d in zip(tav.cik, tav.D)]
    for nome, fun in (("ingresso_V0", lambda k: str(cal[q0[k]["E"]].date())), ("uscita_V0", lambda k: str(cal[q0[k]["X"]].date())), ("motivo_uscita_V0", lambda k: q0[k]["motivo"]), ("rend_V0", lambda k: round(a0[k]["rend"], 5))):
        tav[nome] = [fun((c, pos[d])) if (c, pos[d]) in q0 else "" for c, d in zip(tav.cik, tav.D)]
    tav.to_csv(RIS / "eventi.csv", index=False)
    g = pd.DataFrame({"trovati": 1, "con_simbolo": tav.simbolo != "", "con_prezzi": tav.con_prezzi, "offerta_letta": tav.offerta_letta, "comprati_V0": tav.V0, "comprati_V1": tav.V1, "anno": tav.anno}).groupby("anno").sum()
    g.to_csv(RIS / "conteggi_per_anno.csv")
    serie = pd.DataFrame({v: s.netto for v, s in sims.items()} | {f"{v}_accordi": s.accordi for v, s in sims.items()} | {"V0_aperti": s0.aperti, "V0_debito": s0.debito, "SPY": spy_r, "contanti": cont_s})
    vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    json.dump({"versioni": M, **extra}, open(RIS / "misure.json", "w"), indent=1, default=float)
    print(pd.DataFrame(M).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "c1", "c2", "c3", "c4"]].to_string())
    print(g.sum().to_dict()); print(anni.round(3).to_string())


if __name__ == "__main__":
    {"scarti": scarti, "corri": corri}[sys.argv[1]]()
