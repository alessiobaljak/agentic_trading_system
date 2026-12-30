"""Prova 246: segnale dei clienti, portafogli, conto da 10.000 $, lettura scritta prima (REGOLE.md, AMBIGUITA.md).
Uso: python3 -m stock.ricerca.prova_246.prova   ->  risultati.json, serie.csv, segnali.csv, varianti.csv accanto al codice."""
import hashlib, json, math, re
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.legame import legame
from stock.ricerca.prova_001.esame import esame, sharpe, prob_non_fortuna
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p246"
CAPITALE, SEME, GIRI = 10000.0, 246, 100
AZIONE, SEC, FINRA, FINRA_MAX, SCARTO_FORZATO, PRESTITO, DEBITO = .0043, 20.60e-6, .000166, 8.30, .0005, .03, .0675


def carica():
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date"); y = y[(y.index >= "2016-01-04") & (y.index <= "2024-12-31")]; cal = y.index
    a, r = (pd.read_parquet(D / f"barre_{k}.parquet") for k in ("all", "raw"))
    a, r = a[a.v > 0], r[r.v > 0]
    T = lambda d, c: d.pivot(index="g", columns="sim", values=c).reindex(cal).astype("float64")
    C, O, CR, OR, V = T(a, "c"), T(a, "o"), T(r, "c"), T(r, "o"), T(r, "v")
    CR, OR, V = (x.reindex(columns=C.columns) for x in (CR, OR, V))
    C, O = correggi(C.where(C > 0), O.where(O > 0))
    CR, OR = CR.where(CR > 0), OR.where(OR > 0)
    ap = pd.read_parquet(D / "aste.parquet").pivot(index="g", columns="sim", values="ap").reindex(index=cal, columns=C.columns)
    f = C / CR
    EA, ER = (ap * f).where(ap > 0, O), ap.where(ap > 0, OR)                    # prezzo d'esecuzione corretto e grezzo
    quota = {"aperture senza asta (si usa la barra)": float((ap.isna() & OR.notna()).sum().sum() / OR.notna().sum().sum()),
             "asta lontana oltre 5% dall'apertura della barra": float(((ap / OR - 1).abs() > .05).sum().sum() / (ap.notna() & OR.notna()).sum().sum())}
    med = (CR * V).rolling(21, min_periods=10).median()
    # lo SPY (Yahoo, con dividendi) come ultima colonna
    for M, col in ((C, y["Adj Close"]), (CR, y["Close"]), (EA, y["Open"] * y["Adj Close"] / y["Close"]), (ER, y["Open"])): M["SPY_"] = col
    med["SPY_"] = np.nan; EA = EA.reindex(columns=C.columns); ER = ER.reindex(columns=C.columns)
    return cal, C, CR, EA, ER, med, quota


def date_segnale(cal, settimana):
    s = pd.Series(cal, index=cal)
    fine = s.groupby(cal.to_period("W" if settimana else "M")).max()
    primo_ingresso = cal[cal >= "2016-03-01"][0]
    lista = []
    for i in range(1, len(fine)):
        g, g0 = fine.iloc[i], fine.iloc[i - 1]
        if g >= cal[-1]: continue
        lista.append((g0, g, cal[cal.get_loc(g) + 1]))                          # (fine periodo prima, segnale, entrata)
    # si parte il 1 marzo 2016 per tutte: a settimana vale il segnale dell'ultima settimana chiusa prima di quel giorno
    primi = max(k for k, t in enumerate(lista) if t[2] <= primo_ingresso); g0, g, _ = lista[primi]
    return [(g0, g, primo_ingresso)] + lista[primi + 1:]


def segnali(cal, C, CR, med, date):
    n = pd.read_parquet(D / "legami.parquet"); n = n[n.candidati.str.len() > 0].copy()
    L = legame(); colonne = {s: i for i, s in enumerate(C.columns)}
    L = L.assign(sim=L.sim.str.split("#").str[0]); L = L[L.sim.isin(colonne)]
    I = {int(c): list(zip(x.da, x.a, x.sim)) for c, x in L.groupby("cik")}
    el = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo")
    fondi = set(el.index[el.nome.str.contains(r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|\b[23]X\b|Leveraged|Ultra\b", case=False, regex=True)])
    cand = [[int(x) for x in c] for c in n.candidati]; acc = n.acc.to_numpy(); fine_val = (n.acc + pd.DateOffset(months=15)).to_numpy(); forn = n.cik.to_numpy(); val = n.value.to_numpy()
    CV, CRV, MV = C.to_numpy(), CR.to_numpy(), med.to_numpy()
    fuori, conta = [], []
    for g0, g, d in date:
        i, i0 = cal.get_loc(g), cal.get_loc(g0); cache = {}

        def serie(cik):
            if cik not in cache:
                s = [colonne[s] for a, b, s in I.get(cik, []) if a <= g <= b and np.isfinite(CRV[i, colonne[s]])]
                cache[cik] = max(s, key=lambda j: np.nan_to_num(MV[i, j])) if s else None
            return cache[cik]
        chiusura = (g + pd.Timedelta(hours=16)).to_datetime64()
        vivi = np.flatnonzero((acc <= chiusura) & (fine_val >= np.datetime64(g)))
        coppie = {}
        for k in vivi:
            c = [x for x in cand[k] if serie(x) is not None]
            if len(c) != 1 or c[0] == forn[k]: continue
            chiave = (forn[k], c[0]); v = coppie.get(chiave)
            if v is None or (acc[k], val[k]) > v: coppie[chiave] = (acc[k], val[k])
        per = {}
        for (f, c), (_, q) in coppie.items():
            j, jc = serie(int(f)), serie(c)
            if j is None or jc == j: continue
            a, b = CV[i0, jc], CV[i, jc]
            if np.isfinite(a) and np.isfinite(b): per.setdefault(j, []).append((q, b / a - 1))
        x = []
        for j, L2 in per.items():
            s = C.columns[j]
            if s in fondi or (s in el.index and el.borsa[s] not in ("NYSE", "NASDAQ", "AMEX")): continue
            if not (CRV[i, j] >= 5 and MV[i, j] >= 1e6): continue
            w = sum(q for q, _ in L2)
            x.append((s, j, sum(q * r for q, r in L2) / w, len(L2)))
        fuori.append(x); conta.append({"segnale": g, "entrata": d, "fornitori": len(x), "coppie": sum(t[3] for t in x)})
    return fuori, pd.DataFrame(conta)


def quinti(x, segnale=None):
    s = [t[2] for t in x] if segnale is None else segnale
    ordine = sorted(range(len(x)), key=lambda k: (-s[k], x[k][0]))
    k = len(x) // 5
    return ([], []) if k < 1 else ([x[t][1] for t in ordine[:k]], [x[t][1] for t in ordine[-k:]])


def conto(M, date, scelte, versione):
    """M = (cal, C, CR, EA, ER) come matrici numpy con lo SPY in ultima colonna; scelte = [(lunghi, corti)] per ogni data."""
    cal, C, CR, EA, ER = M
    n_col = C.shape[1]; spy = n_col - 1
    u = np.zeros(n_col); cassa = CAPITALE; E_prec = CAPITALE
    ingressi = {cal.get_loc(d): (cal.get_loc(g), sc) for (_, g, d), sc in zip(date, scelte)}
    inizio = min(ingressi); R, giorni = [], []
    st = dict(spese=0.0, prestito=0.0, debito=0.0, scambiato=0.0, chiusure_forzate=0, non_aperte_lunghi=0, non_aperte_corti=0, posizioni_lunghi=0, posizioni_corti=0, sotto_zero=0, senza_prezzo=0)

    def tasse(azioni_vendute, valore_venduto):
        return SEC * valore_venduto + np.minimum(FINRA * azioni_vendute, FINRA_MAX)

    for t in range(inizio, len(cal)):
        if E_prec <= 0: st["sotto_zero"] += 1
        # interessi sulle posizioni della sera prima
        gg = (cal[t] - cal[t - 1]).days
        val = np.where(u != 0, u * C[t - 1], 0.0)
        corti, lunghi = -val[val < 0].sum(), val[val > 0].sum()
        pr, de = PRESTITO * corti * gg / 360, DEBITO * max(0.0, lunghi - E_prec) * gg / 360
        cassa -= pr + de; st["prestito"] += pr / max(E_prec, 1); st["debito"] += de / max(E_prec, 1)
        if t in ingressi and E_prec > 0:
            i, (L, K) = ingressi[t]
            pesi = {}
            if versione == "V2":
                for j in L: pesi[j] = 1.0 / len(L)
            else:
                pesi[spy] = 1.0
                for j in L: pesi[j] = pesi.get(j, 0) + .5 / len(L)
                for j in K: pesi[j] = pesi.get(j, 0) - .5 / len(K)
            st["posizioni_lunghi"] += len(L); st["posizioni_corti"] += 0 if versione == "V2" else len(K)
            tocca = set(pesi) | set(np.flatnonzero(u))
            for j in tocca:
                w = pesi.get(j, 0.0)
                n = math.copysign(math.floor(abs(w) * E_prec / CR[i, j]), w) if w else 0.0
                if w and j != spy and n == 0: st["non_aperte_lunghi" if w > 0 else "non_aperte_corti"] += 1
                pa, pg = EA[t, j], ER[t, j]
                if not (np.isfinite(pa) and np.isfinite(pg)):
                    st["senza_prezzo"] += 1
                    if u[j] == 0: continue                      # nuovo senza prezzo: non si apre
                    pa, pg, n = C[t, j], CR[t, j], 0.0          # tenuto senza prezzo: si chiude all'ultimo
                tenute = u[j] * C[i, j] / CR[i, j] if u[j] else 0.0
                delta = n - tenute
                if n != 0 and abs(delta) < .5: continue
                if n == 0: valore = -u[j] * pa; u[j] = 0.0
                else:
                    du = delta * CR[i, j] / C[i, j]; valore = du * pa; u[j] += du
                azioni = abs(valore) / pg
                costo = AZIONE * azioni + (tasse(azioni, -valore) if valore < 0 else 0.0)
                cassa -= valore + costo; st["spese"] += costo / E_prec; st["scambiato"] += abs(valore) / E_prec
        idx = np.flatnonzero(u)
        val = u[idx] * C[t, idx]; E = cassa + val.sum()
        # margine alla chiusura
        az = np.abs(u[idx]) * C[t, idx] / CR[t, idx]; prezzo = CR[t, idx]; v = np.abs(val)
        minimo = np.where(val > 0, np.where(idx == spy, .30, .25) * v, np.where(prezzo < 5, np.maximum(2.5 * az, v), np.maximum(5 * az, .30 * v))).sum()
        if len(idx) and E < minimo:
            vend = val > 0
            costo = SCARTO_FORZATO * v.sum() + AZIONE * az.sum() + SEC * v[vend].sum() + np.minimum(FINRA * az[vend], FINRA_MAX).sum()
            cassa += val.sum() - costo; u[:] = 0.0; E = cassa; st["chiusure_forzate"] += 1; st["spese"] += costo / max(E_prec, 1)
        R.append(E / E_prec - 1 if E_prec > 0 else 0.0); giorni.append(cal[t]); E_prec = E
    st["capitale_finale"] = E_prec
    return pd.Series(R, index=pd.DatetimeIndex(giorni)), st


def riassunto(x):
    eq = np.cumprod(1 + x.to_numpy())
    dd = float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())
    return {"totale": float(eq[-1] - 1), "annuo": float(eq[-1] ** (252 / len(x)) - 1), "discesa": dd, "sharpe": sharpe(x)}


def anni_composti(x, c):
    return {int(a): float((1 + s).prod() - (1 + c.reindex(s.index)).prod()) for a, s in x.groupby(x.index.year)}


if __name__ == "__main__":
    cal, C, CR, EA, ER, med, quota = carica()
    Cf, CRf = C.ffill(), CR.ffill()
    M = (cal, np.nan_to_num(Cf.to_numpy()), CRf.to_numpy(), EA.to_numpy(), ER.to_numpy())
    prima_riga = date_segnale(cal, False)
    V = {"V1": False, "V2": False, "V3": True}
    date, S, K = {}, {}, {}
    for sett in (False, True):
        date[sett] = date_segnale(cal, sett); S[sett], K[sett] = segnali(cal, C, CR, med, date[sett])
    K[False].assign(freq="mese").to_csv(QUI / "segnali.csv", index=False)
    print("fornitori per mese: min", K[False].fornitori.min(), "mediana", int(K[False].fornitori.median()), "max", K[False].fornitori.max(), "| settimana min", K[True].fornitori.min())
    if (K[False].fornitori < 5).mean() > .1: raise SystemExit("NON MISURABILE: troppi mesi con meno di 5 fornitori")
    serie, stat, quinte = {}, {}, {}
    for v, sett in V.items():
        quinte[v] = [quinti(x) for x in S[sett]]
        serie[v], stat[v] = conto(M, date[sett], quinte[v], v)
    g = serie["V1"].index
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    spy = y["Adj Close"].pct_change().reindex(g); spy.iloc[0] = y["Adj Close"][g[0]] / (y["Open"][g[0]] * y["Adj Close"][g[0]] / y["Close"][g[0]]) - 1
    for v in serie: vault.controlla_serie(serie[v], prova=246); assert serie[v].index.equals(g)
    cont = contanti_giornalieri(g)
    pd.DataFrame(dict(serie, SPY=spy, contanti=cont)).to_csv(QUI / "serie.csv")
    sh = [sharpe(serie[v] - cont) for v in V]; shd = [sharpe(serie[v] - spy) for v in V]
    ris = {"giorni": len(g), "da": str(g[0].date()), "a": str(g[-1].date()), "dati": quota, "SPY": riassunto(spy), "versioni": {}}
    for v in V:
        x = serie[v]; e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); gi = giudizio(e)
        ed = esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        iv = e["in_vigore"]; n_vero = min(iv["giorni_efficaci"], len(x)); m = e["misure"]
        comp = anni_composti(x, cont); st = stat[v]; anni = len(x) / 252
        ris["versioni"][v] = dict(riassunto(x), sharpe_oltre_contanti=m["sharpe"], t=iv["t_robusto"], prob=e["esame"]["sconto"]["probabilita"], prob_senza_sconto=iv["probabilita"],
            prob_batte_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=ed["esame"]["sconto"]["probabilita"], sharpe_differenza=ed["misure"]["sharpe"],
            giorni_efficaci=iv["giorni_efficaci"], rapporto=iv["rapporto"], t_capato=m["sharpe"] * math.sqrt(n_vero / 252),
            prob_batte_spy_capata=prob_non_fortuna(m["sharpe"], n_vero, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
            prob_differenza_giorni_efficaci=ed["in_vigore"]["giorni_efficaci"],
            anni_somma=e["per_anno"], anni_composti=comp, anni_persi_composti=[a for a, q in comp.items() if not q > 0], per_anno=e["per_anno_composto"],
            spy_per_anno={int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)}, giudizio=gi["scritta"], anni_persi=gi["anni_in_perdita"],
            costi_annui={k: st[k] / anni for k in ("spese", "prestito", "debito")}, scambiato_annuo=st["scambiato"] / anni, conto=st)
    # condizione 3: segnale rimescolato
    rng = np.random.default_rng(SEME); passa, tot = 0, []
    for _ in range(GIRI):
        sc = [quinti(x, rng.permutation([t[2] for t in x]).tolist() if x else []) for x in S[False]]
        r, _st = conto(M, date[False], sc, "V1"); a, b = riassunto(r), ris["SPY"]
        passa += bool(a["totale"] > b["totale"] and a["discesa"] >= b["discesa"]); tot.append(a["totale"])
    ris["rimescolato"] = {"giri": GIRI, "passano": passa, "totale_mediano": float(np.median(tot)), "totale_max": float(max(tot)), "quota_sotto_V1": float(np.mean(np.array(tot) < ris["versioni"]["V1"]["totale"]))}
    v1 = ris["versioni"]["V1"]; s = ris["SPY"]
    ris["lettura"] = {"1": bool(v1["totale"] > s["totale"] and v1["discesa"] >= s["discesa"]), "2": bool(v1["prob_batte_spy"] >= .8 and v1["prob_differenza"] >= .8), "3": bool(passa <= 5), "4": v1["giudizio"] == "esame intero: passa"}
    ris["lettura_passa"] = all(ris["lettura"].values())
    # informazione: corti che oggi non sono facili da prestare
    el = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo").facile_prestito.astype(str)
    corti = [C.columns[j] for _, k in quinte["V1"] for j in k]
    ris["corti"] = {"posizioni": len(corti), "oggi facili": float(np.mean([el.get(s) == "True" for s in corti])), "oggi non facili": float(np.mean([el.get(s) == "False" for s in corti])), "non in elenco": float(np.mean([s not in el.index for s in corti]))}
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
    righe = []
    for v, sett in V.items():
        p = {"versione": v, "frequenza": "settimana" if sett else "mese", "lunghi": "primo quinto", "base": "0" if v == "V2" else "100% SPY", "capitale": CAPITALE, "seme": SEME}
        q = ris["versioni"][v]; j = json.dumps(p, sort_keys=True)
        righe.append({"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "prova": 246, "variante": v, "parametri": j, "impronta": hashlib.sha1(j.encode()).hexdigest()[:12], "scala": p["frequenza"], "seme": SEME, "giorni": len(g),
                      "totale": round(q["totale"], 4), "discesa": round(q["discesa"], 4), "sharpe": round(q["sharpe"], 3), "t": round(q["t"], 2), "probabilita": round(q["prob"], 3), "esito": q["giudizio"]})
    f = QUI / "varianti.csv"; pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print("SPY", {k: round(a, 3) for k, a in ris["SPY"].items()})
    for v in V:
        q = ris["versioni"][v]
        print(v, "tot %.3f dd %.3f sh %.2f t %.2f p %.2f pSPY %.2f pdiff %.2f |" % (q["totale"], q["discesa"], q["sharpe"], q["t"], q["prob"], q["prob_batte_spy"], q["prob_differenza"]), q["giudizio"])
    print("rimescolato", ris["rimescolato"]); print("lettura", ris["lettura"]); print(quota)
