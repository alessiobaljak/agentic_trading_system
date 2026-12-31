"""Revisione della prova 285: motore del revisore, scritto da zero dal testo di REGOLE.md e AMBIGUITA.md (non importa niente da prova_285).
Conto in dollari: ogni corto è un numero di azioni VERE (non corrette); i frazionamenti e i dividendi entrano dal rapporto fra prezzo corretto e prezzo vero.
Solo dati fino al 31/12/2024. Stampa soltanto, non scrive file."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd

RIC = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = RIC / "p285"
FINE = pd.Timestamp("2024-12-31")


def yahoo(nome, col):
    t = pd.read_csv(RIC / nome, parse_dates=["Date"]).set_index("Date")
    t = t[(t.index >= "2016-01-01") & (t.index <= FINE)]
    return pd.DataFrame(dict(c=t[col], o=t[col] * t.Open / t.Close))


SPY = yahoo("SPY.csv", "Adj Close")
K = SPY.index
N = len(K)
IWM = yahoo("yahoo_IWM.csv", "AdjClose").reindex(K)
assert IWM.notna().all().all()
GG = np.r_[0, (K[1:] - K[:-1]).days]
MESE = np.r_[K[1:].month != K[:-1].month, True]


def eventi():
    """Gli eventi dal file della ricerca SEC e dai depositi: ora di accettazione in ora di New York, seduta del deposito."""
    e = pd.read_csv(D / "eventi_trust.csv", parse_dates=["data"], keep_default_na=False, na_values=[""])
    t = pd.to_datetime(e.accettato, utc=True).dt.tz_convert("America/New_York")
    g0 = []
    for x, d in zip(t, e.data):
        if pd.isna(x):
            g0.append(int(K.searchsorted(d, side="right")))
            continue
        giorno = pd.Timestamp(x.date())
        lato = "right" if x.hour >= 16 else "left"
        g0.append(int(K.searchsorted(giorno, side=lato)))
    e["ora_ny"], e["g0"] = t, g0
    s = pd.read_csv(D / "eventi_simboli.csv", keep_default_na=False, na_values=[""]).set_index("cik")
    e["sim"] = e.cik.map(s.sim)
    return e


def barre():
    b = pd.read_parquet(D / "barre_eventi.parquet")
    b = b[(b.v_raw > 0) & (b.g <= FINE)].drop_duplicates(["cik", "g"])
    return {c: x.set_index("g").sort_index() for c, x in b.groupby("cik")}


def aste():
    a = pd.read_parquet(D / "aste_eventi.parquet").drop_duplicates(["cik", "g"])
    return {c: x.set_index("g").sort_index() for c, x in a.groupby("cik")}


def passano(e, B, prezzo=5.0, dollari=1e6):
    """Filtro alla chiusura della quarta seduta dopo il deposito; entrata alla quinta."""
    R = []
    for x in e.itertuples():
        if x.cik not in B or x.g0 + 5 >= N:
            continue
        b = B[x.cik]
        cinque = b.reindex(K[x.g0: x.g0 + 5])
        p = cinque.c_raw.iloc[-1]
        dol = float((cinque.v_raw * cinque.vw_raw).fillna(0).median())
        if p >= prezzo and dol >= dollari and K[x.g0 + 5] in b.index:
            R.append(dict(cik=x.cik, sim=x.sim, nome=x.nome, i=x.g0 + 5, prezzo=float(p), dollari=dol))
    f = pd.DataFrame(R).sort_values(["i", "dollari"], ascending=[True, False])
    return f.drop_duplicates(["sim", "prezzo", "dollari"]).reset_index(drop=True)


def scheda(cik, B, A, uscite_contanti=None):
    """Prezzi di un titolo sulle sedute: vero, fattore corretto/vero, aste ufficiali. Finisce al primo buco oltre 20 sedute."""
    b = B[cik]
    pos = K.get_indexer(b.index)
    b = b[pos >= 0]; pos = pos[pos >= 0]
    salti = np.where(np.diff(pos) > 20)[0]
    ultimo = int(pos[salti[0]] if len(salti) else pos[-1])
    b = b.reindex(K)
    b.loc[K[ultimo + 1:]] = np.nan if ultimo + 1 < N else b.loc[K[ultimo + 1:]]
    c = b.c_raw.ffill().to_numpy(float); ca = b.c_all.ffill().to_numpy(float)
    f = ca / c                                               # fattore corretto/vero
    ha = b.c_raw.notna().to_numpy()
    o = b.o_raw.to_numpy(float)
    ap = np.where(np.isfinite(o), o, c); ch = c.copy(); ok_a = np.zeros(N, bool); ok_c = np.zeros(N, bool)
    if A is not None and cik in A:
        a = A[cik].reindex(K)
        x = a.ap.to_numpy(float); y = a.ch.to_numpy(float)
        ok_a = np.isfinite(x) & ha & (np.abs(x / ap - 1) < 0.10); ap = np.where(ok_a, x, ap)
        ok_c = np.isfinite(y) & ha & (np.abs(y / c - 1) < 0.10); ch = np.where(ok_c, y, ch)
    return dict(c=c, f=f, ap=ap, ch=ch, ok_a=ok_a, ok_c=ok_c, ha=ha, ultimo=ultimo, offerta=(uscite_contanti or {}).get(cik))


def offerte(f):
    """Prezzo dell'offerta in contanti vicino all'ultimo giorno (elenco di Alpaca), solo per i simboli che passano."""
    op = json.loads((D / "operazioni_societarie.json").read_text())
    return [(x["acquiree_symbol"], pd.Timestamp(x["effective_date"]), float(x["rate"])) for x in op.get("cash_mergers", [])]


def tassa(valore, azioni):
    return valore * 20.60 / 1e6 + min(8.30, 0.000166 * azioni)


def conto(ordini, schede, tenuta=252, peso=0.03, tetto=0.40, prestito=0.03, debito=0.0675, base=10000.0, scarto_asta=0.0, copertura=True, prestito_di=None, rientro=True):
    """ordini: tavola con cik, i, dollari. scarto_asta: scarto aggiuntivo in percentuale su ogni scambio dei titoli. prestito_di: {cik: tasso} se diverso."""
    per = {i: g.sort_values("dollari", ascending=False) for i, g in ordini.groupby("i")}
    qs = base / SPY.c.iloc[0]
    contanti = -base * 0.0002
    qi = 0.0
    E = base + contanti
    corti, eq, ops = [], [E], []
    info = dict(aperte=0, tetto=0, care=0, forzate=0, rientri=0, max_corti=0.0, max_lunghi=0.0, prestito=0.0, debito=0.0)
    sc, so, ic, io = SPY.c.to_numpy(), SPY.o.to_numpy(), IWM.c.to_numpy(), IWM.o.to_numpy()

    def scambia_fondo(q_nuova, q_vecchia, p):
        v = (q_nuova - q_vecchia) * p
        spesa = 0.0002 * abs(v) + (tassa(-v, q_vecchia - q_nuova) if v < 0 else 0)
        return -v - spesa

    def ricompra(p, azioni, prezzo, asta, d):
        """azioni vere; rende il movimento di contanti."""
        v = azioni * prezzo
        spesa = (0.0043 * azioni if asta else 0.0005 * v) + scarto_asta * v
        p["az"] -= azioni; p["pnl"] -= v + spesa
        if p["az"] < 1e-9:
            p["az"] = 0.0
            ops.append(dict(cik=p["cik"], sim=p["sim"], i=p["i"], x=d, pnl=p["pnl"], noz=p["noz"], mot=p.get("mot", "tenuta")))
        return -v - spesa

    for d in range(1, N):
        # il numero di azioni vere cambia con frazionamenti e dividendi (reinvestiti nella posizione corta, come un prezzo corretto)
        val_ieri = 0.0; costo_p = 0.0
        for p in corti:
            S = schede[p["cik"]]
            v = p["az"] * S["c"][d - 1]
            val_ieri += v
            costo_p += v * (prestito if prestito_di is None else prestito_di.get(p["cik"], prestito)) * GG[d] / 360
            p["az"] *= S["f"][d] / S["f"][d - 1]
        lunghi = qs * sc[d - 1] + qi * ic[d - 1]
        costo_d = max(0.0, lunghi - E) * debito * GG[d] / 360
        contanti -= costo_p + costo_d
        info["prestito"] += costo_p; info["debito"] += costo_d
        E0, usato, entra = E, val_ieri, False
        if d in per:
            for x in per[d].itertuples():
                S = schede[x.cik]
                if not S["ha"][d]:
                    continue
                n = math.floor(peso * E0 / S["c"][d - 1])
                if n == 0:
                    info["care"] += 1; continue
                if usato + n * S["c"][d - 1] > tetto * E0:
                    info["tetto"] += 1; continue
                usato += n * S["c"][d - 1]
                # azioni vere vendute oggi (se oggi c'è un raggruppamento il numero di ieri si converte)
                az = n * (S["f"][d] / S["f"][d - 1] if abs(math.log(S["f"][d] / S["f"][d - 1])) > 0.3 else 1.0)
                v = az * S["ap"][d]
                spesa = tassa(v, az) + (0.0043 * az if S["ok_a"][d] else 0.0005 * v) + scarto_asta * v
                contanti += v - spesa
                corti.append(dict(cik=x.cik, sim=x.sim, i=d, az=az, pnl=v - spesa, noz=v, giu=False, x=d + tenuta - 1))
                info["aperte"] += 1; entra = True
        if entra and copertura:
            v = sum(p["az"] * (schede[p["cik"]]["ap"][d] if schede[p["cik"]]["ha"][d] else schede[p["cik"]]["c"][d]) for p in corti)
            q = v / io[d]; contanti += scambia_fondo(q, qi, io[d]); qi = q
        mosso = False
        for p in corti:
            S = schede[p["cik"]]
            if S["ultimo"] <= d and S["ultimo"] < N - 1:           # uscito dalla borsa: ultimo prezzo vero o prezzo dell'offerta
                p["mot"] = "uscito"
                contanti += ricompra(p, p["az"], S["offerta"] if S["offerta"] else S["c"][d], False, d); mosso = True
            elif d >= p["x"] and S["ha"][d]:
                contanti += ricompra(p, p["az"], S["ch"][d], S["ok_c"][d], d); mosso = True
            elif p["giu"] and S["ha"][d]:
                voglio = math.floor(peso * E0 / S["c"][d - 1]) * S["f"][d] / S["f"][d - 1]
                if p["az"] > voglio:
                    contanti += ricompra(p, p["az"] - voglio, S["ch"][d], S["ok_c"][d], d); mosso = True; info["rientri"] += 1
                p["giu"] = False
        corti = [p for p in corti if p["az"] > 0]

        def valore():
            return sum(p["az"] * schede[p["cik"]]["c"][d] for p in corti)

        while True:
            if (mosso or MESE[d]) and copertura:
                q = valore() / ic[d]; contanti += scambia_fondo(q, qi, ic[d]); qi = q
            E = contanti + qs * sc[d] + qi * ic[d] - valore()
            q = max(E, 0) / sc[d]; contanti += scambia_fondo(q, qs, sc[d]); qs = q
            E = contanti + qs * sc[d] + qi * ic[d] - valore()
            minimo = 0.30 * (qs * sc[d] + qi * ic[d])
            for p in corti:
                c = schede[p["cik"]]["c"][d]; v = p["az"] * c
                minimo += max(2.5 * p["az"], v) if c < 5 else max(5 * p["az"], 0.30 * v)
            if E >= minimo or not corti:
                break
            p = max(corti, key=lambda z: z["az"] * schede[z["cik"]]["c"][d]); p["mot"] = "margine"
            contanti += ricompra(p, p["az"], schede[p["cik"]]["c"][d], False, d); info["forzate"] += 1; mosso = True
            corti = [p for p in corti if p["az"] > 0]
        assert E > 0
        for p in corti:
            p["giu"] = rientro and p["az"] * schede[p["cik"]]["c"][d] > 2 * peso * E
        info["max_corti"] = max(info["max_corti"], valore() / E); info["max_lunghi"] = max(info["max_lunghi"], (qs * sc[d] + qi * ic[d]) / E)
        eq.append(E)
    for p in corti:
        ops.append(dict(cik=p["cik"], sim=p["sim"], i=p["i"], x=N - 1, pnl=p["pnl"] - p["az"] * schede[p["cik"]]["c"][-1], noz=p["noz"], mot="aperta"))
    e = pd.Series(eq, index=K)
    r = e.pct_change(); r.iloc[1] = e.iloc[1] / base - 1
    info["finale"] = E
    return r.iloc[1:], info, pd.DataFrame(ops)


SPY_R = SPY.c.pct_change().iloc[1:]


def contanti():
    t = pd.read_csv(RIC / "fred_DTB3.csv") if (RIC / "fred_DTB3.csv").exists() else pd.read_csv(RIC / "p61_fred_DTB3.csv")
    t.columns = ["d", "v"]
    s = pd.to_numeric(t.v, errors="coerce"); s.index = pd.to_datetime(t.d); s = s[s.index <= FINE].dropna()
    s = s.reindex(s.index.union(K)).ffill().shift(1)
    return (s.reindex(SPY_R.index) / 100 / 252).fillna(0.0)


def sintesi(r):
    e = (1 + r).cumprod()
    e0 = np.r_[1.0, e.to_numpy()]
    return dict(annuo=float(e.iloc[-1] ** (252 / len(r)) - 1), discesa=float((e / e.cummax() - 1).min()), discesa_da_partenza=float((e0 / np.maximum.accumulate(e0) - 1).min()),
                sharpe=float(r.mean() / r.std() * math.sqrt(252)))


def prepara():
    e = eventi(); B = barre(); A = aste()
    f = passano(e, B)
    S = {c: scheda(c, B, A) for c in f.cik}
    of = offerte(f)
    for x in f.itertuples():
        u = S[x.cik]["ultimo"]
        for s, g, p in of:
            if s == x.sim and u < N - 1 and abs((K[u] - g).days) <= 10:
                S[x.cik]["offerta"] = p
    return e, B, A, f, S
