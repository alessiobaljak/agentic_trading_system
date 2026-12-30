"""Prova 234: il titolo estero in America contro il prezzo di casa. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_234.prova conta|calcola"""
import csv, hashlib, json, math, sys, warnings
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from stock.ricerca import contanti, giudizio, vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_162.scarica import CORTE
from stock.ricerca.prova_234.comune import QUI, D, CASA, AREA, AREE, FX, VALUTE

COMM, PRESTITO, DEBITO, BASE, SEME = 0.0043, 0.03, 0.0675, 10000.0, 234
CHIUSURE = {".L": ("Europe/London", "16:30", "12:30"), ".PA": ("Europe/Paris", "17:30", "14:05"), ".AS": ("Europe/Amsterdam", "17:30", "14:05"),
            ".BR": ("Europe/Brussels", "17:30", "14:05"), ".DE": ("Europe/Berlin", "17:30", None), ".MC": ("Europe/Madrid", "17:30", "14:00"),
            ".MI": ("Europe/Rome", "17:30", None), ".SW": ("Europe/Zurich", "17:30", None), ".CO": ("Europe/Copenhagen", "17:00", None), ".HE": ("Europe/Helsinki", "18:30", None)}
NY = ZoneInfo("America/New_York")


def yahoo(s):
    f = D / "yahoo" / f"{s}.csv"
    if not f.exists(): return None
    return vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))


def stacchi(d):
    if d is None: return set()
    m = pd.Series(False, index=d.index)
    for c in ("Dividends", "Stock Splits"):
        if c in d: m |= d[c].fillna(0) != 0
    return set(d.index[m])


def carica():
    G = {}
    for adj in ("raw", "split", "all"):
        x = pd.read_parquet(D / f"giorni_{adj}.parquet"); x["g"] = pd.to_datetime(x.g); x = x[x.v > 0]
        G[adj] = {k: x.pivot(index="g", columns="sim", values=k) for k in ("o", "c", "v")}
    cal = vault.taglia(G["raw"]["c"]["SPY"].dropna()).index
    for adj in G: G[adj] = {k: v.reindex(cal) for k, v in G[adj].items()}
    q = pd.concat([pd.read_parquet(D / f"quarti_{a}.parquet") for a in range(2016, 2025)])
    spyq = {g: (x["min"].to_numpy(), x.c.to_numpy()) for g, x in q[q.sim == "SPY"].sort_values("min").groupby("g")}
    u = q[(q.sim != "SPY") & (q["min"] >= 840)].drop_duplicates(["sim", "g"], keep="last").pivot(index="g", columns="sim", values="c").reindex(cal)
    a = pd.concat([pd.read_parquet(f) for f in D.glob("aste_*.parquet")]); a["g"] = pd.to_datetime(a.g); a = a.drop_duplicates(["sim", "g"], keep="last")
    A = {k: a.pivot(index="g", columns="sim", values=k).reindex(cal) for k in ("ap", "ch")}
    return G, cal, spyq, u, A


def spy_a(spyq, g, minuto):
    m, c = spyq[g]; i = np.searchsorted(m, minuto - 15, side="right")
    return float(c[i - 1]) if i else np.nan


def prepara():
    G, cal, spyq, u, A = carica(); raw, spl, tot = (G[k] for k in ("raw", "split", "all"))
    corte = pd.DatetimeIndex(CORTE)
    ys = yahoo("SPY"); divspy = ys["Dividends"].reindex(cal).fillna(0.0)
    chspy = A["ch"]["SPY"].fillna(raw["c"]["SPY"]); apspy = A["ap"]["SPY"].fillna(raw["o"]["SPY"])
    p1545 = pd.Series({g: spy_a(spyq, g, 945) for g in cal})
    righe, E_, conta = [], {}, {}
    for s, casa in CASA.items():
        h = yahoo(casa); fx = FX[s]
        if h is None or s not in raw["c"].columns or s not in u.columns: conta[s] = (0, 0); continue
        h = h[(h.Close > 0) & (h.Volume > 0)]
        P = u[s].where(~cal.isin(corte)); split = spl["c"][s] / raw["c"][s]
        cambio = u[fx] if fx else pd.Series(1.0, index=cal)
        d = np.log(P * split) - np.log(h.Close.reindex(cal)) - np.log(cambio)
        ent = A["ch"][s].fillna(raw["c"][s]); ape = A["ap"][s].fillna(raw["o"][s]) if s in A["ap"] else raw["o"][s]
        dati = d.notna() & ent.notna() & ape.shift(-1).notna()
        conta[s] = int(dati.sum()), dati
        suf = next((k for k in CHIUSURE if casa.endswith(k)), None)
        m = pd.Series(np.nan, index=cal)
        for i, g in enumerate(cal):
            if not np.isfinite(d.iat[i]) or i == 0: continue
            if suf:
                tz, ora, mezza = CHIUSURE[suf]
                if mezza and g.month == 12 and g.day in (24, 31): ora = mezza
                t = datetime(g.year, g.month, g.day, int(ora[:2]), int(ora[3:]), tzinfo=ZoneInfo(tz)).astimezone(NY)
                m.iat[i] = math.log(p1545.iat[i] / spy_a(spyq, g, t.hour * 60 + t.minute))
            else:
                m.iat[i] = math.log((p1545.iat[i] + divspy.iat[i]) / chspy.iat[i - 1])
        # scarto: tutto con giorni fino a t-1 più i valori di oggi
        v = np.flatnonzero((d.notna() & m.notna()).to_numpy()); dv, mv = d.to_numpy()[v], m.to_numpy()[v]
        dm, mm, finestra, prec = [], [], [], None
        e = np.full(len(cal), np.nan); sospetti = 0
        for j, i in enumerate(v):
            ok, val = True, np.nan
            if len(dm) >= 120 and len(finestra) >= 60:
                y, x = np.array(dm[-250:]), np.array(mm[-250:]); x = x - x.mean()
                b = float(x @ (y - y.mean()) / (x @ x))
                w = finestra[-60:]; val = dv[j] - b * mv[j] - np.median(dv[w] - b * mv[w])
                if abs(val) > 0.20: ok = False
            if ok:
                e[i] = val
                if prec is not None and abs(dv[j] - dv[prec]) <= 0.20: dm.append(dv[j] - dv[prec]); mm.append(mv[j])
                finestra.append(j); prec = j
            else: finestra = []; sospetti += 1
        # ammissione
        vol = (raw["c"][s] * raw["v"][s]).rolling(60, min_periods=40).median().shift(1)
        f = (tot["c"][s] / raw["c"][s]).ffill(); salto = cal[((f / f.shift(1) - 1).abs() > 2e-3).to_numpy()]
        ex = set(salto) | stacchi(h) | stacchi(yahoo(s)) | stacchi(yahoo(casa))
        pos = cal.searchsorted(pd.DatetimeIndex(sorted(ex))) if ex else np.array([], int)          # primo giorno americano dalla data di stacco
        fuori = np.zeros(len(cal), bool)
        for p in pos:
            for k in (p, p - 1):
                if 0 <= k < len(cal): fuori[k] = True
        amm = np.isfinite(e) & (vol >= 5e6).to_numpy() & (raw["c"][s].notna() & (u[s] >= 5)).to_numpy() & ~fuori
        succ = ape.shift(-1)
        for i in np.flatnonzero(amm):
            if i + 1 >= len(cal): continue
            x = succ.iat[i]; fk = f.iat[i + 1] / f.iat[i]; fk = fk if abs(fk - 1) > 2e-3 else 1.0
            righe.append((i, s, e[i], u[s].iat[i], ent.iat[i], x if np.isfinite(x) else ent.iat[i], fk, A["ch"][s].isna().iat[i], A["ap"][s].isna().iat[i + 1], not np.isfinite(x),
                          abs(ent.iat[i] / raw["c"][s].iat[i] - 1) > 0.05 or (np.isfinite(x) and abs(x / raw["o"][s].iat[i + 1] - 1) > 0.05)))
        E_[s] = sospetti
    T = pd.DataFrame(righe, columns=["i", "sim", "e", "p", "ent", "usc", "k", "no_ch", "no_ap", "sparito", "lontana"])
    spy = dict(p=p1545.to_numpy(), ch=chspy.to_numpy(), ap=apspy.to_numpy(), div=divspy.to_numpy(), adj=ys["Adj Close"].reindex(cal).to_numpy(),
               senza_ch=int(A["ch"]["SPY"].isna().sum()), senza_ap=int(A["ap"]["SPY"].isna().sum()))
    return cal, T, spy, conta, E_


def conta():
    cal, T, spy, C, sosp = prepara()
    n = {s: C[s][0] for s in CASA}; utili = [s for s in CASA if n[s] >= 500]
    tutti = sum(C[s][1].astype(int) for s in CASA if n[s] > 0)
    am = T.groupby("i").size()
    pd.DataFrame({"sim": list(n), "casa": [CASA[s] for s in n], "giorni_con_dati": list(n.values()), "giorni_ammessi": [int((T.sim == s).sum()) for s in n],
                  "sospetti": [sosp.get(s, 0) for s in n]}).to_csv(QUI / "conteggio.csv", index=False)
    r = dict(coppie=len(CASA), utili_500=len(utili), giorni=len(cal), giorni_30_con_dati=int((tutti >= 30).sum()), giorni_30_ammesse=int((am >= 30).sum()),
             senza_dati=[s for s in n if n[s] == 0], sotto_500=[s for s in n if 0 < n[s] < 500], mediana_ammesse=float(am.median()), spy_senza_aste=(spy["senza_ch"], spy["senza_ap"]))
    print(json.dumps(r, default=str)); return r


def costo_vendita(q, prezzo): return q * prezzo * 20.60e-6 + min(q * 0.000166, 8.30) + q * COMM


def notti(T, facili):
    N = {}
    for i, x in T.groupby("i"):
        if len(x) < 30: continue
        N[i] = dict(sim=x.sim.to_numpy(), e=x.e.to_numpy(), p=x.p.to_numpy(), ent=x.ent.to_numpy(), usc=x.usc.to_numpy(), k=x.k.to_numpy(), facile=x.sim.isin(facili).to_numpy())
    return N


def simula(ver, cal, N, spy, scarto=0.0, scarto_usc=None, p1558=None, rng=None, extra=None):
    """ver V1/V2/V3. Rende la serie giornaliera (dal secondo giorno) e i conteggi."""
    cassa, q, n = BASE, 0, len(cal); prec = BASE; r = np.zeros(n); aperte = []
    spy_sc = 0.0002 if scarto and p1558 is None else 0.0; su_ = scarto if scarto_usc is None else scarto_usc; area = {k: 0.0 for k in AREE}; info = dict(notti=0, posizioni=0, lunghi=0, corti=0, lordo=0.0, spese=0.0, debito=0.0, margine=0, sotto_zero=0, senza_1558=0, vuoti_zero=0)

    def spy_ordine(nuovo, prezzo):
        nonlocal cassa, q
        dq = nuovo - q
        if dq > 0: cassa -= dq * prezzo * (1 + spy_sc) + dq * COMM
        elif dq < 0: cassa += -dq * prezzo * (1 - spy_sc) - costo_vendita(-dq, prezzo)
        q = nuovo

    for t in range(n):
        cassa += q * spy["div"][t] if t else 0.0
        if aperte:                                                                   # apertura: si esce
            for lato, m, s, usc_eff, ent in aperte:
                v = m * usc_eff
                if lato > 0:
                    netto = v * (1 - su_) - costo_vendita(m, usc_eff); cassa += netto; g = netto - m * ent
                else:
                    paga = v * (1 + su_) + m * COMM; cassa -= paga; g = -paga + m * ent
                area[AREA[s]] += g; info["lordo"] += lato * m * (usc_eff - ent)
            aperte = []
            if ver == "V3": spy_ordine(int(cassa / spy["ap"][t]), spy["ap"][t])
            if cassa + q * spy["ap"][t] <= 0: info["sotto_zero"] += 1
        # chiusura
        x = N.get(t) if t + 1 < n else None
        stima = cassa + q * spy["p"][t]; scelte = []
        if x is not None:
            e = x["e"] if rng is None else rng.permutation(x["e"])
            giu = [j for j in np.argsort(e, kind="stable") if e[j] <= -0.005][:10]
            su = [] if ver == "V3" else [j for j in np.argsort(-e, kind="stable") if e[j] >= 0.005 and x["facile"][j]][:10]
            peso = 0.05 if ver == "V1" else 0.10
            for lato, L in ((1, giu), (-1, su)):
                for j in L:
                    ent, usc = x["ent"][j], x["usc"][j]
                    if p1558 is not None:
                        v = p1558.get((t, x["sim"][j]))
                        if v is None: info["senza_1558"] += 1
                        else: ent = v
                    m = int(peso * stima / x["p"][j])
                    if m > 0: scelte.append((lato, m, x["sim"][j], ent, usc * x["k"][j]))
                    else: info["vuoti_zero"] += 1
        if ver == "V1": spy_ordine(int(stima / spy["p"][t]), spy["ch"][t])
        elif ver == "V3": spy_ordine(0 if scelte else int(stima / spy["p"][t]), spy["ch"][t])
        lunghi = corti = 0.0; richiesta = 0.30 * q * spy["ch"][t]
        for lato, m, s, ent, usc in scelte:
            val = m * ent
            if lato > 0:
                pagato = val * (1 + scarto) + m * COMM; cassa -= pagato; lunghi += val; richiesta += 0.25 * val
            else:
                incasso = val * (1 - scarto) - costo_vendita(m, ent); cassa += incasso; corti += val; richiesta += max(5.0 * m, 0.30 * val)
            # il conto dell'area parte dal prezzo d'entrata: i costi d'entrata si tolgono subito
            area[AREA[s]] -= (val * scarto + m * COMM) if lato > 0 else (val * scarto + costo_vendita(m, ent))
            info["spese"] += val * scarto + (m * COMM if lato > 0 else costo_vendita(m, ent))
            aperte.append((lato, m, s, usc, ent))
        if scelte:
            giorni = (cal[t + 1] - cal[t]).days
            conto_ora = cassa + q * spy["ch"][t] + lunghi - corti
            interessi = max(0.0, q * spy["ch"][t] + lunghi - conto_ora) * DEBITO * giorni / 360; presto = corti * PRESTITO * giorni / 360
            cassa -= interessi + presto; info["debito"] += interessi
            for lato, m, s, usc, ent in aperte:
                if lato < 0: area[AREA[s]] -= m * ent * PRESTITO * giorni / 360
            info["notti"] += 1; info["posizioni"] += len(scelte); info["lunghi"] += sum(a[0] > 0 for a in scelte); info["corti"] += sum(a[0] < 0 for a in scelte)
        conto = cassa + q * spy["ch"][t] + lunghi - corti
        if scelte and conto < richiesta: info["margine"] += 1
        r[t] = conto / prec - 1; prec = conto
    info["finale"] = prec
    return pd.Series(r[1:], index=cal[1:]), info, area


def quadro(x, rf, sp):
    eq = (1 + x).cumprod(); eq = pd.concat([pd.Series([1.0]), eq]); 
    ecc = (1 + x).groupby(x.index.year).prod() - (1 + rf).groupby(x.index.year).prod()
    return dict(annuo=float(eq.iloc[-1] ** (252 / len(x)) - 1), discesa=float((eq / eq.cummax() - 1).min()), sharpe=E.sharpe(x - rf),
                perdita_composta=[int(a) for a, v in ecc.items() if v <= 0])


def criterio(q, qs): return bool(q["annuo"] > qs["annuo"] and q["discesa"] >= qs["discesa"])


def calcola():
    warnings.filterwarnings("ignore", message="esame senza lo sconto")
    cal, T, spy, C, _ = prepara()
    el = pd.read_csv(QUI.parent / "dati" / "titoli_alpaca.csv", keep_default_na=False)
    facili = set(el[el.facile_prestito.astype(str) == "True"].simbolo)
    N = notti(T, facili)
    sp = pd.Series(spy["adj"], index=cal).pct_change().iloc[1:]; rf = contanti.contanti_giornalieri(sp.index); qs = quadro(sp, rf, sp)
    S, I, A = {}, {}, {}
    for v in ("V1", "V2", "V3"): S[v], I[v], A[v] = simula(v, cal, N, spy)
    sh = [E.sharpe(S[v] - rf) for v in S]; shd = [E.sharpe(S[v] - sp) for v in S]
    out = dict(spy=qs, periodo=[str(cal[0].date()), str(cal[-1].date()), len(cal)], notti_30=len(N))
    for v in S:
        es = E.esame(S[v], confronto=sp, contanti=rf, sharpe_versioni=sh, n_versioni=3)
        dif = E.esame(S[v] - sp, sharpe_versioni=shd, n_versioni=3)
        gi = giudizio.giudizio(es); q = quadro(S[v], rf, sp)
        meta = {}
        for nome, sel in (("2016-giu2020", S[v].index < "2020-07-01"), ("lug2020-2024", S[v].index >= "2020-07-01")):
            meta[nome] = [quadro(S[v][sel], rf[sel], sp[sel])["annuo"], quadro(sp[sel], rf[sel], sp[sel])["annuo"]]
        anni = {int(a): [float((1 + g).prod() - 1), float((1 + sp[g.index]).prod() - 1), float((1 + rf[g.index]).prod() - 1)] for a, g in S[v].groupby(S[v].index.year)}
        out[v] = dict(q, criterio=criterio(q, qs), prob_sharpe=es["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe_piu_alto=es["confronto_spy"]["sharpe_piu_alto"],
                      prob_differenza=dif["esame"]["sconto"]["probabilita"], t=es["in_vigore"]["t_robusto"], prob_esame=es["esame"]["sconto"]["probabilita"],
                      anni_perdita=gi["anni_in_perdita"], scritta=gi["scritta"], metà=meta, anni=anni, info=I[v], aree=A[v])
    # segnale rimescolato
    rng = np.random.default_rng(SEME); R = []
    for _ in range(100):
        x = simula("V1", cal, N, spy, rng=rng)[0]; R.append(quadro(x, rf, sp))
    out["rimescolato"] = dict(passano=sum(criterio(q, qs) for q in R), annuo_mediano=float(np.median([q["annuo"] for q in R])), annuo_max=float(max(q["annuo"] for q in R)))
    # informazione
    m = pd.concat([pd.read_parquet(D / f"m1558_{a}.parquet") for a in range(2016, 2025)]); m["i"] = cal.get_indexer(pd.to_datetime(m.g))
    P58 = {(i, s): c for i, s, c in zip(m.i, m.sim, m.c)}
    for nome, kw in (("V1_scarto", dict(scarto=0.0005)), ("V1_1558", dict(scarto=0.0005, scarto_usc=0.0, p1558=P58))):
        x, inf, _ = simula("V1", cal, N, spy, **kw); S[nome] = x; q = quadro(x, rf, sp); out[nome] = dict(q, criterio=criterio(q, qs), info=inf)
    # corti non apribili
    tot = nof = zero = 0
    conto = BASE * (1 + S["V1"]).cumprod()
    for t, x in N.items():
        c = [j for j in np.argsort(-x["e"], kind="stable") if x["e"][j] >= 0.005][:10]; tot += len(c)
        eq = float(conto.iloc[t - 1]) if t else BASE
        nof += sum(not x["facile"][j] for j in c); zero += sum(bool(x["facile"][j]) and int(0.05 * eq / x["p"][j]) == 0 for j in c)
    out["corti"] = dict(candidati=tot, non_facili=nof, zero_quote=zero)
    out["dati"] = dict(righe=len(T), no_asta_chiusura=int(T.no_ch.sum()), no_asta_apertura=int(T.no_ap.sum()), spariti=int(T.sparito.sum()), asta_lontana_5=int(T.lontana.sum()))
    # guadagno e spese per posizione, sulle entrate vere
    T["mossa"] = np.log(T.usc * T.k / T.ent)
    buy = T[T.e <= -0.005].sort_values(["i", "e"]).groupby("i").head(10); sel = T[(T.e >= 0.005) & T.sim.isin(facili)].sort_values(["i", "e"], ascending=[True, False]).groupby("i").head(10)
    buy, sel = buy[buy.i.isin(N)], sel[sel.i.isin(N)]
    out["lordo_bp"] = dict(comprati=float(buy.mossa.mean() * 1e4), venduti=float(-sel.mossa.mean() * 1e4), tutti_ammessi=float(T[T.i.isin(N)].mossa.mean() * 1e4))
    serie = pd.DataFrame(dict(S, SPY=sp)); vault.controlla_serie(serie); serie.to_csv(QUI / "serie.csv", index_label="data")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc prova variante parametri impronta scala seme giorni annuo discesa sharpe_oltre_contanti t prob_sharpe_spy prob_differenza posizioni esito note".split())
        for v in ("V1", "V2", "V3", "V1_scarto", "V1_1558"):
            o = out[v]; par = json.dumps({"versione": v, "n": 10, "soglia": 0.005, "finestre": [250, 120, 60]}, sort_keys=True)
            w.writerow([ora, 234, v, par, hashlib.sha1(par.encode()).hexdigest()[:10], "giornaliera (notte)", SEME, len(S[v]), round(o["annuo"], 5), round(o["discesa"], 5), round(o["sharpe"], 3),
                        round(o["t"], 3) if "t" in o else "", round(o["prob_sharpe"], 3) if "prob_sharpe" in o else "", round(o["prob_differenza"], 3) if "prob_differenza" in o else "",
                        o["info"]["posizioni"], o.get("scritta", "solo informazione"), "criterio " + ("passa" if o["criterio"] else "no")])
    for k in ("spy", "V1", "V2", "V3"):
        o = out[k]; print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in o.items() if a in ("annuo", "discesa", "sharpe", "criterio", "prob_sharpe", "prob_differenza", "t", "prob_esame", "anni_perdita", "perdita_composta")})
    print("rim", out["rimescolato"], "corti", out["corti"]); print(out["V1"]["scritta"])
    print("scarto", round(out["V1_scarto"]["annuo"], 4), "1558", round(out["V1_1558"]["annuo"], 4), out["dati"], {k: round(v, 1) for k, v in out["lordo_bp"].items()})


if __name__ == "__main__":
    dict(conta=conta, calcola=calcola)[sys.argv[1]]()
