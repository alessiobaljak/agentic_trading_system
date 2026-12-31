"""Prova 281: prezzi, aste e conto giornaliero da 10.000 $. Niente dopo il 31/12/2024."""
import glob, io, time, contextlib
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_280.comune import D, FINE, sedute
from stock.ricerca.serie_complete import barre
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.scarica_aste import scegli

OUT = D / "p281"
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_281")
CASSA = 10000.0


def yahoo(nome, K):
    s = pd.read_csv(D / nome, parse_dates=["Date"]).set_index("Date")
    s = s[s.index <= FINE]
    col = "AdjClose" if "AdjClose" in s.columns else "Adj Close"
    a, c = s[col].reindex(K), s["Close"].reindex(K)
    assert a.notna().all() and c.notna().all(), nome
    return a.to_numpy(float), c.to_numpy(float)


def carica():
    U = pd.read_parquet(OUT / "universo.parquet")
    K = sedute()
    cols = sorted(set(U.col))
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r"])
    b = b[(b.data <= FINE) & b.col.isin(cols)]
    nome = b.drop_duplicates("col").set_index("col").simbolo
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=K, columns=cols) for k in ("o_a", "c_a", "c_r")}
    del b
    R = pd.read_csv(ELENCO, keep_default_na=False)
    tocchi = 0
    giorni_sbagliati = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g <= FINE and g in K:
            giorni_sbagliati.setdefault(s, []).append(g)
    for col in cols:
        s = nome[col].split("~")[0]
        s = {"RTX": "UTX"}.get(s, s) if "UTX" in giorni_sbagliati and s == "RTX" else s
        if s not in giorni_sbagliati or not any(T["c_r"].at[g, col] > 0 for g in giorni_sbagliati[s]):
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            cc, oo = correggi(pd.DataFrame({s: T["c_a"][col]}), pd.DataFrame({s: T["o_a"][col]}))
        T["c_a"][col] = cc[s]; T["o_a"][col] = oo[s]; tocchi += 1
    adj = T["c_a"].to_numpy(float).copy(); raw = T["c_r"].to_numpy(float).copy()
    adj[~(adj > 0)] = np.nan; raw[~(raw > 0)] = np.nan
    ha = ~np.isnan(adj) & ~np.isnan(raw)
    ultimo = np.where(ha.any(0), len(K) - 1 - np.argmax(ha[::-1], 0), -1)
    P = dict(K=K, cols=cols, ix={c: j for j, c in enumerate(cols)}, nome=nome, ha=ha, ultimo=ultimo, tocchi=tocchi,
             adj=pd.DataFrame(np.where(ha, adj, np.nan)).ffill().to_numpy(), raw=pd.DataFrame(np.where(ha, raw, np.nan)).ffill().to_numpy(),
             spy=yahoo("SPY.csv", K), iwm=yahoo("yahoo_IWM.csv", K))
    return U, P


def selezioni(U):
    """Per ogni ribilanciamento: {versione: [col]} e, per il rimescolato, (col, quinto)."""
    S, prima = [], None
    for g, u in U.groupby("giorno"):
        u = u.sort_values("posto")
        pos = u[u.posto > 0]
        A = list(pos.col[pos.posto <= 10]); B = list(pos.col[pos.posto <= 20])
        C = [c for c, p in zip(pos.col, pos.posto) if p <= 50 and prima is not None and c in prima][:10]
        S.append((pd.Timestamp(g), {"A": A, "B": B, "C": C}, u))
        prima = set(pos.col[pos.posto <= 50])
    return S


def aste_casa(sim):
    L = []
    for c in ("aste500", "aste1500"):
        for f in glob.glob(str(D / c / "*.parquet")):
            d = pd.read_parquet(f, columns=["sim", "g", "ch"]); L.append(d[d.sim.isin(sim) & (d.g <= FINE)])
    for f in sorted(glob.glob(str(D / "p253" / "aste_20*.parquet"))):
        d = pd.read_parquet(f, columns=["sim", "g", "ch"]); L.append(d[d.sim.isin(sim) & (d.g <= FINE)])
    f = OUT / "aste_281.parquet"
    if f.exists():
        d = pd.read_parquet(f); L.append(d[d.ch.notna() & d.sim.isin(sim)])
    d = pd.concat(L).dropna(subset=["ch"])
    d = d[d.ch > 0]; d["g"] = pd.to_datetime(d.g)
    return d


def aste(P):
    """Matrice giorni x serie dell'asta di chiusura grezza; vale solo entro il 10% della barra."""
    sim = [P["nome"][c] for c in P["cols"]]
    d = aste_casa(set(sim))
    M = np.full((len(P["K"]), len(P["cols"])), np.nan)
    per = {}
    for j, s in enumerate(sim):
        per.setdefault(s, []).append(j)
    righe = P["K"].get_indexer(d.g)
    for i, s, p in zip(righe, d.sim, d.ch):
        if i < 0:
            continue
        for j in per[s]:
            if P["ha"][i, j] and abs(p / P["raw"][i, j] - 1) <= 0.10:
                M[i, j] = p
    return M


def scarica_mancanti(P, S):
    """Le aste che mancano per ingressi e uscite di A, B, C. Al massimo circa 17 richieste al minuto."""
    from stock.ricerca.scarica_opzioni import chiedi
    M = aste(P); servono = {}; prima = {}
    for g, sel, _ in S:
        i = P["K"].get_loc(g)
        for v in "ABC":
            for c in set(sel[v]) | set(prima.get(v, [])):
                j = P["ix"][c]
                if P["ha"][i, j] and np.isnan(M[i, j]):
                    servono.setdefault(g, set()).add(P["nome"][c])
            prima[v] = sel[v]
    f = OUT / "aste_281.parquet"
    vecchie = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["sim", "g", "ch"])
    fatte = set(zip(vecchie.g, vecchie.sim))
    R = list(vecchie.itertuples(index=False, name=None)); n = 0
    for g, sims in sorted(servono.items()):
        sims = sorted(s for s in sims if (g, s) not in fatte)
        if not sims:
            continue
        trovate = {}
        for asof in (False, True):
            manca = [s for s in sims if s not in trovate and s.replace(".", "").isalnum()]
            if not manca:
                break
            par = dict(symbols=",".join(manca), start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip")
            if asof:
                par["asof"] = f"{g:%Y-%m-%d}"
            tok = None
            while True:
                time.sleep(3.5); n += 1
                try:
                    j = chiedi("v2/stocks/auctions", {**par, **({"page_token": tok} if tok else {})})
                except RuntimeError as e:
                    print("richiesta rifiutata", str(g.date()), str(e)[:60]); break
                for s, L in (j.get("auctions") or {}).items():
                    for r in L:
                        p = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                        if p and r["d"] == f"{g:%Y-%m-%d}":
                            trovate[s] = p
                tok = j.get("next_page_token")
                if not tok:
                    break
        R += [(s, g, trovate.get(s, np.nan)) for s in sims]
        pd.DataFrame(R, columns=["sim", "g", "ch"]).to_parquet(f, index=False)
    print("aste: giorni con mancanti", len(servono), "| richieste fatte", n)


def conto(P, ordini, M, prestito=0.03, lato=0.0, compensato=False, togli=None, dettaglio=False):
    """ordini: {indice del giorno: (lista di col, quota per posto)}. togli: {(indice, col)} da non avere (lista delle soglie)."""
    K = P["K"]; adj, raw, ha, ult = P["adj"], P["raw"], P["ha"], P["ultimo"]; ix = P["ix"]
    spy_a, spy_c = P["spy"]; iwm_a, iwm_c = P["iwm"]
    n = len(K)
    eq = np.empty(n); gamba = np.zeros(n)
    spy = 0.0; cash = CASSA; pos = {}     # col -> [j, valore del corto, prezzo corretto, valore IWM, quote]
    C = dict(uscite=0, non_apribili=0, senza_barra=0, margine=0, aperti=0, chiusi=0, senza_asta=0, asta=0, posti=0, ribil=0, spese=0.0, prestito=0.0, debito=0.0)
    titoli, peggiore_giorno, peggiore_pos = {}, (0.0, "", None), (0.0, "", None)

    def costo(valore, quote, vendita):
        c = 0.0043 * quote + lato * valore
        if vendita:
            c += 20.6e-6 * valore + min(0.000166 * quote, 8.30)
        C["spese"] += c
        return c

    def prezzo(i, j):
        """prezzo d'ordine corretto e grezzo: asta di chiusura, se manca la barra."""
        if ha[i, j] and M[i, j] > 0:
            C["asta"] += 1
            return adj[i, j] * M[i, j] / raw[i, j], M[i, j]
        C["senza_asta"] += 1
        return adj[i, j], raw[i, j]

    def chiudi(col, i, pa, pr):
        nonlocal cash, pg
        j, v, p0, h, q, v0 = pos.pop(col)
        nuovo = v * pa / p0
        d = -(nuovo - v)
        quote = max(1, round(nuovo / pr))
        k = costo(nuovo, quote, False)
        cash -= nuovo + k
        c_iwm = costo(h, h / iwm_c[i], True)
        cash += h - c_iwm
        pg += d - k - c_iwm
        titoli[col] = titoli.get(col, 0.0) + (d - k) / base
        C["chiusi"] += 1

    for i in range(n):
        pg = 0.0
        base = eq[i - 1] if i else CASSA
        if i:
            giorni = (K[i] - K[i - 1]).days
            lunghi = spy + sum(x[3] for x in pos.values()); corti = sum(x[1] for x in pos.values())
            debito = max(0.0, lunghi - base - (corti if compensato else 0.0))
            a = corti * prestito * giorni / 360; b = debito * 0.0675 * giorni / 360
            cash -= a + b; C["prestito"] += a; C["debito"] += b; pg -= a + b
            spy *= spy_a[i] / spy_a[i - 1]
            r_iwm = iwm_a[i] / iwm_a[i - 1]
            for col, x in pos.items():
                j = x[0]
                nuovo = x[1] * adj[i, j] / x[2]
                d = -(nuovo - x[1]); x[1] = nuovo; x[2] = adj[i, j]
                di = x[3] * (r_iwm - 1); x[3] += di
                pg += d + di
                titoli[col] = titoli.get(col, 0.0) + d / base
                if d / base < peggiore_giorno[0]:
                    peggiore_giorno = (d / base, P["nome"][col], str(K[i].date()))
                perdita = -(nuovo - x[5]) / base
                if perdita < peggiore_pos[0]:
                    peggiore_pos = (perdita, P["nome"][col], str(K[i].date()))
        # serie finite
        for col in [c for c, x in pos.items() if ult[x[0]] < i]:
            j = pos[col][0]
            C["uscite"] += 1
            chiudi(col, i, pos[col][2], raw[ult[j], j])
        if i in ordini:
            lista, quota = ordini[i]
            if togli:
                lista = [c for c in lista if (i, c) not in togli]
            C["ribil"] += 1
            for col in [c for c in pos if c not in lista]:
                j = pos[col][0]
                pa, pr = prezzo(i, j) if ha[i, j] else (adj[i, j], raw[i, j])
                # la posizione e' valutata alla chiusura della barra: la differenza con l'asta entra qui
                chiudi(col, i, pa, pr)
            equity = cash + spy + sum(x[3] - x[1] for x in pos.values())
            for col in lista:
                if col in pos:
                    continue
                j = ix[col]
                if not ha[i, j]:
                    C["senza_barra"] += 1; continue
                pa, pr = prezzo(i, j)
                q = int(quota * equity // pr)
                if q < 1:
                    C["non_apribili"] += 1; continue
                v = q * pr
                k = costo(v, q, True)
                c_iwm = costo(v, v / iwm_c[i], False)
                cash += v - k - v - c_iwm
                fine = v * adj[i, j] / pa            # valore alla chiusura della barra
                d = -(fine - v)
                pos[col] = [j, fine, adj[i, j], v, q, v]
                pg += d - k - c_iwm
                titoli[col] = titoli.get(col, 0.0) + (d - k) / base
                C["aperti"] += 1
            C["posti"] += len(pos)
            equity = cash + spy + sum(x[3] - x[1] for x in pos.values())
            delta = equity - spy
            k = costo(abs(delta), abs(delta) / spy_c[i], delta < 0)
            cash -= delta + k; spy += delta
        elif i == 0:
            k = costo(CASSA, CASSA / spy_c[0], False)
            spy = CASSA - k; cash = 0.0
        equity = cash + spy + sum(x[3] - x[1] for x in pos.values())
        richiesto = 0.30 * (spy + sum(x[3] for x in pos.values()))
        for x in pos.values():
            j = x[0]; pr = raw[i, j]; q = x[1] / pr
            richiesto += max(2.5 * q, x[1]) if pr < 5 else max(5 * q, 0.30 * x[1])
        if equity < richiesto - 1e-9:
            C["margine"] += 1
            for col in list(pos):
                j = pos[col][0]
                chiudi(col, i, adj[i, j], raw[i, j])
            equity = cash + spy
            if equity < 0.30 * spy:
                v = spy - max(equity, 0) / 0.30
                k = costo(v, v / spy_c[i], True); spy -= v; cash += v - k
            equity = cash + spy
        eq[i] = equity
        gamba[i] = pg / base
    s = pd.Series(eq, index=K).pct_change()
    s.iloc[1] = eq[1] / CASSA - 1
    s = s.iloc[1:]
    C["posti_medi"] = C["posti"] / max(1, C["ribil"])
    out = dict(serie=s, gamba=pd.Series(gamba, index=K).iloc[1:], C=C, finale=float(eq[-1]))
    if dettaglio:
        w = min(titoli.items(), key=lambda z: z[1]) if titoli else ("", 0.0)
        out.update(peggior_titolo=(P["nome"].get(w[0], ""), w[1]), peggior_giorno=peggiore_giorno, peggior_posizione=peggiore_pos,
                   titoli=pd.Series(titoli).sort_values())
    return out
