"""Prova 345: il cambio di tono dei dirigenti nelle telefonate sui conti. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_345.prova universo | aste | conti | rimescolato     (solo dati fino al 31/12/2024)"""
import contextlib, io, json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.rettifiche import correggi, ELENCO

QUI = Path(__file__).resolve().parent; RIC = QUI.parent; DATI = RIC / "dati"; D = DATI / "p345"; ASTE = D / "aste"
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
VERSIONI = {1: ("tutto", ("prepared", "qa", "altro")), 2: ("risposte", ("qa",)), 3: ("introduzione", ("prepared",))}
SEGNALATE = ("tiny_content", "no_speaker_labels", "no_qa_detected")


def spy():
    s = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    return s[s.index <= FINE]


def membri(giorni):
    oggi = set(pd.read_csv(D / "sp500_oggi_wikipedia.csv").Symbol)
    c = pd.read_csv(D / "sp500_cambi_wikipedia.csv", parse_dates=["data"]).sort_values("data", ascending=False)
    out, s, i, R = {}, set(oggi), 0, list(c.itertuples(index=False))
    for g in sorted(set(giorni), reverse=True):
        while i < len(R) and R[i].data > g:
            if isinstance(R[i].entra, str): s.discard(R[i].entra)
            if isinstance(R[i].esce, str): s.add(R[i].esce)
            i += 1
        out[g] = frozenset(s)
    return out


def prezzi(cols):
    B = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"], filters=[("col", "in", list(cols))])
    B = B[(B.data <= FINE) & (B.dollari > 0) & (B.c_a > 0) & (B.c_r > 0)]
    nome = B.groupby("col").simbolo.first()
    T = {k: B.pivot(index="data", columns="col", values=k) for k in ("o_a", "c_a", "c_r", "dollari")}
    sbagliati = set(pd.read_csv(ELENCO).simbolo)
    for col in nome.index[nome.isin(sbagliati)]:
        with contextlib.redirect_stdout(io.StringIO()):
            C, _ = correggi(T["c_a"][[col]].rename(columns={col: nome[col]}), T["o_a"][[col]].rename(columns={col: nome[col]}))
        T["c_a"][col] = C.iloc[:, 0]
    giorni = spy().index; giorni = giorni[giorni >= "2016-01-01"]
    return {k: v.reindex(giorni) for k, v in T.items()}, nome


def universo():
    """Tutte le telefonate valide, con società, serie di prezzo e appartenenza all'indice."""
    d = pd.concat([pd.read_parquet(D / f"conte_{i}.parquet") for i in range(4)], ignore_index=True)
    d["g"] = pd.to_datetime(d.date.str[:10]); d = d[d.g <= FINE]
    n0 = len(d)
    d = d[(d.company_check != "not_this_company") & ~d["flags"].str.contains("|".join(SEGNALATE)) & d.cik.notna()].copy()
    d["cik"] = d.cik.astype("int64"); d = d.sort_values(["cik", "g", "symbol"])
    M = membri(d.g); d["membro"] = [s in M[g] for s, g in zip(d.symbol, d.g)]
    d = d.sort_values("membro", ascending=False, kind="stable").drop_duplicates(["cik", "g"]).sort_values(["cik", "g"]).reset_index(drop=True)
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[L.cik.isin(set(d.cik))]
    P, nome = prezzi(set(L.col)); dol = P["dollari"]; giorni = dol.index
    per = {c: list(zip(x.col, x.da, x.a)) for c, x in L.groupby("cik")}
    col, prima = [], []
    for c, g in zip(d.cik, d.g):
        i = giorni.searchsorted(g); best, vol = None, 0.0
        if i > 0:
            for k, da, a in per.get(c, []):
                if da <= g <= a and k in dol.columns and not math.isnan(P["c_r"][k].iat[i - 1]):
                    v = np.nanmean(dol[k].values[max(0, i - 60):i])
                    if v > vol: best, vol = k, v
        col.append(best); prima.append(P["c_r"][best].iat[i - 1] if best else np.nan)
    d["col"], d["grezzo"] = col, prima
    d["prezzo_ok"] = d.grezzo >= 5
    # prima del 2016 i prezzi non ci sono: per il solo riferimento delle soglie valgono le altre condizioni
    d["in_universo"] = d.membro & (d.prezzo_ok | (d.g < INIZIO))
    d.to_parquet(D / "universo.parquet", index=False)
    y = d.g.dt.year
    print("telefonate lette", n0, "valide", len(d))
    print("nell'indice", d[d.membro].groupby(y).size().to_dict())
    print("con prezzo", d[d.membro & d.prezzo_ok & (d.g >= INIZIO)].groupby(y).size().to_dict())
    # società dell'indice che il file non ha sotto il simbolo di allora, a metà anno
    mm = membri([pd.Timestamp(f"{a}-06-30") for a in range(2016, 2025)])
    manca = {g.year: (len(s), len(s - set(d[(d.g > g - pd.Timedelta(days=182)) & (d.g <= g + pd.Timedelta(days=183))].symbol))) for g, s in sorted(mm.items())}
    print("indice a metà anno (membri, senza telefonata sotto quel simbolo)", manca)
    json.dump({"lette": n0, "valide": len(d), "indice_membri_e_mancanti": manca}, open(D / "universo.json", "w"))


def cambi(u, v):
    sez = VERSIONI[v][1]
    n = sum(u["n_" + s] for s in sez); x = u[n > 0].copy(); n = n[n > 0]
    x["cupo"] = (sum(x["neg_" + s] for s in sez) - sum(x["pos_" + s] for s in sez)) / n
    x = x.sort_values(["cik", "g"]); g = x.groupby("cik")
    x["cambio"] = x.cupo - g.cupo.shift(1); gap = (x.g - g.g.shift(1)).dt.days
    return x[gap.between(60, 120) & x.in_universo].sort_values(["g", "cik"]).reset_index(drop=True)


def segnali(x, cambio=None):
    """Lato (+1 compra, -1 vende, 0 niente) di ogni telefonata, con le soglie dei 90 giorni prima."""
    v = x.cambio.to_numpy() if cambio is None else cambio
    g = x.g.to_numpy(); lato = np.zeros(len(x), int); estremo = np.zeros(len(x))
    for giorno in np.unique(g):
        qui = np.nonzero(g == giorno)[0]
        if giorno < np.datetime64(INIZIO): continue
        a, b = np.searchsorted(g, giorno - np.timedelta64(90, "D"), "left"), np.searchsorted(g, giorno, "left")
        if b - a < 30: continue
        q1, q9 = np.quantile(v[a:b], [.1, .9])
        for i in qui:
            if v[i] <= q1: lato[i], estremo[i] = 1, q1 - v[i]
            elif v[i] >= q9: lato[i], estremo[i] = -1, v[i] - q9
    return lato, estremo


class Mercato:
    def __init__(self, cols, facile=None):
        P, self.nome = prezzi(cols)
        giorni = P["c_a"].index; self.giorni = giorni
        self.cols = {c: k for k, c in enumerate(P["c_a"].columns)}; self.simboli = [self.nome[c] for c in P["c_a"].columns]
        C, R = P["c_a"].to_numpy(float), P["c_r"].to_numpy(float)
        self.ultimo = np.array([np.nonzero(~np.isnan(C[:, k]))[0].max() for k in range(C.shape[1])])
        self.C, self.R = (pd.DataFrame(z).ffill().to_numpy() for z in (C, R))
        s = spy().reindex(giorni); self.spy_c = s.Close.to_numpy(float); a = spy()["Adj Close"]
        self.spy_r = a.pct_change().reindex(giorni).to_numpy(float)
        self.cassa = contanti_giornalieri(giorni).to_numpy(float)
        self.salti = np.r_[1, np.diff(giorni.values).astype("timedelta64[D]").astype(int)]
        mese = giorni.to_period("M"); self.primo = np.r_[False, mese[1:] != mese[:-1]]
        self.aste = {}

    def carica_aste(self):
        for f in ASTE.glob("*.parquet"):
            d = pd.read_parquet(f)
            i = self.giorni.get_indexer([pd.Timestamp(f.stem)])[0]
            for s, ch in zip(d.sim, d.ch):
                if ch and ch > 0: self.aste[(i, s)] = float(ch)


def conto(M, ev, prestito=.03, compensa=False, senza_difficili=None, interessi=True, usa_aste=True, richieste=None):
    """ev: {giorno di entrata: [(col, lato, estremo, cik), ...] già ordinati}. Rende la serie del conto e i conteggi."""
    C, R, nD = M.C, M.R, len(M.giorni)
    eq = 10000.0; curva = np.empty(nD); pos = {}; spy_n = 0
    S = dict(operazioni=0, chiuse=0, pieni=0, gia=0, zero=0, regola201=0, difficili=0, asta_mancante=0, asta_usata=0, sparite=0, margine=0, tagli200=0,
             commissioni=0.0, prestito=0.0, debito=0.0, interessi=0.0, lungo=0.0, corto=0.0, lordo_max=0.0, segnali=0, comprati=0, venduti=0, n_lunghe=0.0, n_corte=0.0)

    def spese(n, prezzo, vende):
        f = n * (0.0043 + 0.000003)
        if vende: f += n * prezzo * 20.60e-6 + min(8.30, 0.000166 * n)
        S["commissioni"] += f
        return f

    def prezzo_asta(i, k):
        s = M.simboli[k]; c = C[i, k]
        if richieste is not None: richieste.setdefault(i, set()).add(s)
        if usa_aste:
            a = M.aste.get((i, s))
            if a and abs(a / R[i, k] - 1) <= .05: S["asta_usata"] += 1; return a * c / R[i, k]
            S["asta_mancante"] += 1
        return c

    def scambia(i, k, dq, prezzo=None):
        """dq in unità corrette, con segno; rende l'effetto sul conto (differenza asta-chiusura meno spese)."""
        px = prezzo_asta(i, k) if prezzo is None else prezzo
        n = abs(dq) * C[i, k] / R[i, k]
        return dq * (C[i, k] - px) - spese(n, R[i, k] * px / C[i, k], dq < 0)

    def sceso(i, k):
        return any(j > 0 and C[j, k] / C[j - 1, k] - 1 <= -.10 for j in (i, i - 1))

    def valori():
        i_ = i
        L = sum(p[0] * C[i_, k] for k, p in pos.items() if p[0] > 0); Sh = -sum(p[0] * C[i_, k] for k, p in pos.items() if p[0] < 0)
        return L, Sh

    L0 = S0 = 0.0; spyv = 0.0
    for i in range(nD):
        inizio = eq
        if i:
            pnl = sum(p[0] * (C[i, k] - C[i - 1, k]) for k, p in pos.items())
            pnl += spy_n * M.spy_c[i - 1] * M.spy_r[i]
            lunghi = L0 + max(spyv, 0); corti = S0 + max(-spyv, 0)
            giorni = M.salti[i]
            cassa = M.cassa[i] * max(0.0, eq - lunghi) if interessi else 0.0
            debito = .0675 * giorni / 360 * max(0.0, lunghi - (corti if compensa else 0) - eq)
            pr = prestito * giorni / 360 * corti
            S["interessi"] += cassa; S["debito"] += debito; S["prestito"] += pr
            eq += pnl + cassa - debito - pr
        # uscite
        for k in list(pos):
            q, fine, cik = pos[k]
            sparito = i > M.ultimo[k]
            if i >= fine or sparito:
                S["sparite"] += int(sparito and i < fine); S["chiuse"] += 1
                eq += scambia(i, k, -q, C[i, k] if sparito else None); del pos[k]
        # ribilanciamento del primo del mese
        if M.primo[i]:
            for k, p in list(pos.items()):
                lato = 1 if p[0] > 0 else -1
                n = math.floor(.05 * eq / R[i, k]); q = lato * n * R[i, k] / C[i, k]
                dq = q - p[0]
                if lato < 0 and dq < 0 and sceso(i, k): S["regola201"] += 1; continue
                if abs(dq) * C[i, k] < .5 * R[i, k]: continue
                eq += scambia(i, k, dq); p[0] = q
                if n == 0: del pos[k]; S["chiuse"] += 1
        # entrate
        for col, lato, _, cik in ev.get(i, ()):
            k = M.cols[col]; S["segnali"] += 1
            if i == 0 or i > M.ultimo[k] or math.isnan(C[i - 1, k]): continue
            if k in pos or any(p[2] == cik for p in pos.values()): S["gia"] += 1; continue
            if sum(1 for p in pos.values() if p[0] * lato > 0) >= 20: S["pieni"] += 1; continue
            if lato < 0 and sceso(i, k): S["regola201"] += 1; continue
            if lato < 0 and senza_difficili and M.simboli[k] in senza_difficili: S["difficili"] += 1; continue
            rif = C[i - 1, k] * R[i, k] / C[i, k]
            Lv, Sv = valori(); posto = min(.05 * eq, max(0.0, eq - (Lv if lato > 0 else Sv)))
            n = math.floor(posto / rif)
            if n == 0: S["zero"] += 1; continue
            q = lato * n * R[i, k] / C[i, k]
            eq += scambia(i, k, q); pos[k] = [q, i + 60, cik]; S["operazioni"] += 1; S["comprati" if lato > 0 else "venduti"] += 1
        # tetto del 200%: si taglia la gamba più grande
        Lv, Sv = valori()
        for lato, v in ((1, Lv), (-1, Sv)):
            if v <= eq * 1.0001: continue
            S["tagli200"] += 1
            while v > eq:      # un'azione intera alla volta, dalla posizione più grande
                k = max((k for k, p in pos.items() if p[0] * lato > 0), key=lambda k: abs(pos[k][0]) * C[i, k])
                unita = R[i, k] / C[i, k]; dq = -lato * min(abs(pos[k][0]), unita)
                eq += scambia(i, k, dq, C[i, k]); pos[k][0] += dq; v -= abs(dq) * C[i, k]
                if abs(pos[k][0]) < 1e-9: del pos[k]; S["chiuse"] += 1
        Lv, Sv = valori()
        # copertura con lo SPY
        n = int(round((Sv - Lv) / M.spy_c[i]))
        if n != spy_n: eq -= spese(abs(n - spy_n), M.spy_c[i], n < spy_n); spy_n = n
        spyv = spy_n * M.spy_c[i]
        # margine minimo
        req = .30 * max(spyv, 0) + (max(.30 * -spyv, 5 * -spy_n) if spy_n < 0 else 0)
        for k, p in pos.items():
            v = p[0] * C[i, k]; n_ = abs(v) / R[i, k]
            req += .25 * v if v > 0 else (max(.30 * -v, 5 * n_) if R[i, k] >= 5 else max(-v, 2.5 * n_))
        if eq < req or eq <= 0:
            S["margine"] += 1
            for k, p in list(pos.items()): eq += scambia(i, k, -p[0], C[i, k]); del pos[k]
            eq -= spese(abs(spy_n), M.spy_c[i], spy_n > 0); spy_n, spyv = 0, 0.0; eq = max(eq, 0.0)
        L0, S0 = valori(); curva[i] = eq
        S["lungo"] += L0 / eq; S["corto"] += S0 / eq; S["lordo_max"] = max(S["lordo_max"], (L0 + S0 + abs(spyv)) / eq)
        S["n_lunghe"] += sum(p[0] > 0 for p in pos.values()); S["n_corte"] += sum(p[0] < 0 for p in pos.values())
    for k in ("lungo", "corto", "n_lunghe", "n_corte"): S[k] /= nD
    c = pd.Series(curva, index=M.giorni)
    return c.pct_change().fillna(curva[0] / 10000 - 1), S


def eventi(M, x, lato, estremo):
    giorni = M.giorni; ev = {}
    for g, col, l, e, cik in zip(x.g, x.col, lato, estremo, x.cik):
        if not l or g < INIZIO: continue
        i = giorni.searchsorted(g, "right")
        if i < len(giorni): ev.setdefault(i, []).append((col, int(l), float(e), int(cik)))
    for i in ev: ev[i].sort(key=lambda z: (-z[2], z[3]))
    return ev


def misure(r):
    eq = (1 + r).cumprod(); m = (1 + r).groupby(r.index.to_period("M")); ng = m.size(); mm = m.prod()[ng >= 10] - 1
    return dict(annuo=float(eq.iloc[-1] ** (252 / len(r)) - 1), discesa=float((eq / eq.cummax().clip(lower=1) - 1).min()), sharpe=float(sharpe(r)),
                mesi=float((mm > 0).mean() * 100), finale=float(eq.iloc[-1] * 10000))


def criterio(r, b):
    a, s = misure(r), misure(b)
    return a["annuo"] > s["annuo"] and a["discesa"] >= s["discesa"]


def prepara():
    u = pd.read_parquet(D / "universo.parquet")
    X = {v: cambi(u, v) for v in VERSIONI}
    cols = set().union(*[set(x.col.dropna()) for x in X.values()])
    M = Mercato(cols)
    return u, X, M


def spy_serie(M):
    return pd.Series(np.nan_to_num(M.spy_r), index=M.giorni)


def scarica_aste():
    """Aste di chiusura vere solo nei giorni e per i titoli in cui il conto scambia (al massimo 28 richieste al minuto)."""
    import requests
    u, X, M = prepara(); chiesti = {}
    for v, x in X.items():
        conto(M, eventi(M, x, *segnali(x)), usa_aste=False, richieste=chiesti)
    ASTE.mkdir(parents=True, exist_ok=True); print("giorni da chiedere", len(chiesti), flush=True)
    for n, (i, S) in enumerate(sorted(chiesti.items())):
        g = str(M.giorni[i].date()); f = ASTE / f"{g}.parquet"
        gia = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["sim", "ch"])
        manca = sorted(S - set(gia.sim))
        if not manca: continue
        R, tok = {}, None
        while True:
            p = dict(symbols=",".join(manca), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            for k in range(60):
                t0 = time.time()
                try: q = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=p, timeout=30); codice = q.status_code
                except requests.RequestException as e: q, codice = None, type(e).__name__
                time.sleep(max(0, 2.15 - (time.time() - t0)))
                if codice == 200: break
                print("risposta", codice, g, None if q is None else q.text[:150], flush=True); time.sleep(10)
            j = q.json()
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    c = [z for z in (r.get("c") or []) if z["t"][:10] == r["d"] and z.get("p", 0) > 0]
                    if r["d"] == g and c: R[s] = max(c, key=lambda z: z.get("s", 0))["p"]
            tok = j.get("next_page_token")
            if not tok: break
        nuovo = pd.DataFrame({"sim": manca, "ch": [R.get(s, np.nan) for s in manca]})
        pd.concat([gia, nuovo] if len(gia) else [nuovo]).to_parquet(f, index=False)
        if n % 100 == 0: print(n, "di", len(chiesti), flush=True)
    print("fatto", len(chiesti))


def conti():
    u, X, M = prepara(); M.carica_aste()
    b = spy_serie(M); cassa = pd.Series(M.cassa, index=M.giorni)
    facili = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    difficili = set(facili.simbolo[facili.facile_prestito.astype(str) != "True"]) | (set(M.simboli) - set(facili.simbolo))
    R = {}; serie = {}
    for v, x in X.items():
        lato, est = segnali(x); ev = eventi(M, x, lato, est)
        r, S = conto(M, ev); serie[v] = r
        R[v] = dict(nome=VERSIONI[v][0], telefonate_con_cambio=int((x.g >= INIZIO).sum()), segnali_compra=int((lato == 1).sum()), segnali_vende=int((lato == -1).sum()), conteggi=S, **misure(r))
        R[v]["accanto"] = {}
        for nome, kw in (("prestito zero", dict(prestito=0)), ("prestito 15%", dict(prestito=.15)), ("senza difficili di oggi", dict(senza_difficili=difficili)),
                         ("debito compensato", dict(compensa=True)), ("senza interessi sui contanti", dict(interessi=False)), ("prezzi delle barre", dict(usa_aste=False))):
            r2, S2 = conto(M, ev, **kw)
            R[v]["accanto"][nome] = dict(criterio=criterio(r2, b), anni_persi=[int(a) for a, z in ((r2 - cassa).groupby(r2.index.year).sum()).items() if z <= 0], **misure(r2))
    shv = [float(sharpe(serie[v] - cassa)) for v in serie]
    for v, r in serie.items():
        e = esame(r, confronto=b, contanti=cassa, sharpe_versioni=shv, n_versioni=3); g = giudizio(e)
        iv = e["in_vigore"]; T = len(r); neff = min(iv["giorni_efficaci"], T)
        from stock.ricerca.prova_001.esame import prob_non_fortuna
        x_ = r - cassa; mi = e["misure"]
        e2 = dict(t_capato=mi["sharpe"] * math.sqrt(neff / 252), p_capata=prob_non_fortuna(mi["sharpe"], neff, mi["asimmetria"], mi["curtosi"]),
                  p_spy_capata=prob_non_fortuna(mi["sharpe"], neff, mi["asimmetria"], mi["curtosi"], e["confronto_spy"]["misure"]["sharpe"]))
        comp = (1 + r).groupby(r.index.year).prod() - (1 + cassa).groupby(cassa.index.year).prod()
        R[v].update(sharpe_oltre=float(sharpe(x_)), giudizio=g["scritta"], anni_persi=g["anni_in_perdita"], anni_persi_composti=[int(a) for a, z in comp.items() if z <= 0],
                    t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], p=iv["probabilita"], p_sconto=e["esame"]["sconto"]["probabilita"],
                    p_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe_piu_alto=e["confronto_spy"]["sharpe_piu_alto"], **e2,
                    per_anno={int(a): dict(conto=float(z), spy=float((1 + b[b.index.year == a]).prod() - 1), oltre=float(e["per_anno"][a])) for a, z in ((1 + r).groupby(r.index.year).prod() - 1).items()},
                    criterio=criterio(r, b))
    R["spy"] = dict(shape=len(b), sharpe_oltre=float(sharpe(b - cassa)), **misure(b))
    pd.DataFrame({**{f"v{v}": r for v, r in serie.items()}, "spy": b, "contanti": cassa}).to_csv(QUI / "serie_giornaliere.csv.gz")
    json.dump(R, open(QUI / "risultati.json", "w"), indent=1, default=float)
    f = QUI / "varianti.csv"
    righe = [dict(ora=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), versione=v, nome=VERSIONI[v][0], operazioni=R[v]["conteggi"]["operazioni"], annuo=round(R[v]["annuo"], 4),
                  discesa=round(R[v]["discesa"], 4), sharpe=round(R[v]["sharpe"], 3), spese=round(sum(R[v]["conteggi"][k] for k in ("commissioni", "prestito", "debito")), 0),
                  spy_annuo=round(R["spy"]["annuo"], 4), spy_discesa=round(R["spy"]["discesa"], 4), criterio=R[v]["criterio"], esito=R[v]["giudizio"]) for v in VERSIONI]
    pd.DataFrame(righe).to_csv(f, mode="a", index=False, header=not f.exists())
    for v in VERSIONI:
        z = R[v]; print(v, f"op {z['conteggi']['operazioni']} annuo {z['annuo']:.4f} dd {z['discesa']:.3f} sh {z['sharpe']:.2f} t {z['t']:.2f} p {z['p']:.2f} psc {z['p_sconto']:.2f} pspy {z['p_spy']:.2f} anni {z['anni_persi']}")
    print("spy", {k: round(R['spy'][k], 3) for k in ("annuo", "discesa", "sharpe", "mesi")})


def rimescolato():
    u, X, M = prepara(); x = X[1]; b = spy_serie(M); rng = np.random.default_rng(345)
    mesi = [np.nonzero(x.g.dt.to_period("M").to_numpy() == m)[0] for m in x.g.dt.to_period("M").unique()]
    vera, _ = conto(M, eventi(M, x, *segnali(x)), usa_aste=False)
    A = []
    for giro in range(200):
        v = x.cambio.to_numpy().copy()
        for idx in mesi: v[idx] = v[rng.permutation(idx)]
        r, _ = conto(M, eventi(M, x, *segnali(x, v)), usa_aste=False)
        A.append(dict(giro=giro, criterio=criterio(r, b), **misure(r)))
        if giro % 25 == 0: print("giro", giro, flush=True)
    a = pd.DataFrame(A); a.to_csv(QUI / "rimescolato.csv", index=False); m = misure(vera)
    out = dict(passano=int(a.criterio.sum()), giri=len(a), annuo_mediano=float(a.annuo.median()), annuo_95=float(a.annuo.quantile(.95)), vera_annuo_barre=m["annuo"],
               quota_giri_sopra_la_vera=float((a.annuo >= m["annuo"]).mean()), sharpe_mediano=float(a.sharpe.median()), vera_sharpe=m["sharpe"])
    json.dump(out, open(QUI / "rimescolato.json", "w"), indent=1); print(out)


if __name__ == "__main__":
    {"universo": universo, "aste": scarica_aste, "conti": conti, "rimescolato": rimescolato}[sys.argv[1]]()
