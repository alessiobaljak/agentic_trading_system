"""Prova 285: il conto. Base 100% SPY, corti sulle società dopo la fusione, IWM comprato per lo stesso valore dei corti. Costi: tabella in AMBIGUITA.md.
Solo dati fino al 31/12/2024."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.serie_complete import barre, attacca_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_285")
RIC = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = RIC / "p285"
FINE = pd.Timestamp("2024-12-31")
DEBITO = 0.0675


def _yahoo(nome):
    s = pd.read_csv(RIC / nome, parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


spy = _yahoo("SPY.csv")
iwm = _yahoo("yahoo_IWM.csv")
K = spy.index
N = len(K)
controlla_serie(spy)
SPYC = spy["Adj Close"].to_numpy(float)
iwm = iwm.reindex(K).ffill()
IWMC = iwm["AdjClose"].to_numpy(float)
IWMO = (iwm.AdjClose * iwm.Open / iwm.Close).to_numpy(float)
MESE_FINE = np.r_[K[1:].month != K[:-1].month, True]
GIORNI = np.r_[0, np.diff(K.to_numpy()).astype("timedelta64[D]").astype(int)]
RETT = pd.read_csv(ELENCO, keep_default_na=False)


def frazionamenti():
    """{simbolo: {giorno: fattore di prezzo atteso senza correzione (vecchie/nuove)}} dall'elenco delle operazioni societarie di Alpaca."""
    out = {}
    j = json.loads((D / "splits_tutti.json").read_text())
    for tipo in ("forward_splits", "reverse_splits"):
        for x in j.get(tipo, []):
            out.setdefault(x["symbol"], {})[pd.Timestamp(x["ex_date"])] = x["old_rate"] / x["new_rate"]
    return out


def serie(sim, b, split, conta):
    """b: colonne g, o_all, c_all, c_raw. Rende la tavola sulle sedute K fino all'uscita (primo buco oltre 20 sedute), con prezzi riparati."""
    b = b[b.g.isin(K)].drop_duplicates("g").set_index("g").sort_index()
    o, c, r = b.o_all.copy(), b.c_all.copy(), b.c_raw
    simbolo = sim.split("~")[0]
    # raggruppamenti e frazionamenti non corretti (o corretti al contrario) nella serie «all»
    for giorno, f in sorted(split.get(simbolo, {}).items()):
        if giorno not in c.index or abs(np.log(f)) < 0.3:
            continue
        prima = c.index[c.index < giorno]
        if not len(prima):
            continue
        j = np.log(c[giorno] / c[prima[-1]])
        if abs(j - np.log(f)) < 0.35 and abs(j - np.log(f)) < abs(j):
            o.loc[prima] *= f; c.loc[prima] *= f; conta.append((simbolo, str(giorno.date()), "non corretto", round(float(f), 3)))
        elif abs(j + np.log(f)) < 0.35 and abs(j) > 0.5:
            o.loc[prima] /= f; c.loc[prima] /= f; conta.append((simbolo, str(giorno.date()), "corretto al contrario", round(float(f), 3)))
    # scorpori corretti nel verso sbagliato (rettifiche.py): notte a zero
    for g in RETT[RETT.simbolo == simbolo].giorno:
        g = pd.Timestamp(g)
        if g in c.index and (c.index < g).any() and o.get(g, 0) > 0:
            prima = c.index[c.index < g]
            k = o[g] / c[prima[-1]]
            o.loc[prima] *= k; c.loc[prima] *= k; conta.append((simbolo, str(g.date()), "scorporo", round(float(k), 3)))
    i = K.get_indexer(c.index)
    buco = np.where(np.diff(i) > 20)[0]
    if len(buco):
        fine = buco[0] + 1
        i, o, c, r = i[:fine], o.iloc[:fine], c.iloc[:fine], r.iloc[:fine]
    t = pd.DataFrame(index=K)
    t["o"], t["c"], t["r"] = o.reindex(K), c.reindex(K), r.reindex(K)
    t["barra"] = t.c.notna()
    t[["c", "r"]] = t[["c", "r"]].ffill()
    return t, int(i[0]), int(i[-1])


def titolo(t, primo, ultimo, aste=None, offerta=None):
    """Vettori di un titolo: prezzi corretti e veri, prezzo eseguito in apertura e in chiusura, se è un'asta."""
    c, r = t.c.to_numpy(float), t.r.to_numpy(float)
    ap = t.o.to_numpy(float).copy(); ch = c.copy()
    a_ap = np.ones(N, bool); a_ch = np.ones(N, bool)
    if aste is not None:
        a = aste.drop_duplicates("g").set_index("g").reindex(K)
        rb = t.r.where(t.barra)
        ra = (a.ap / rb).to_numpy(float)          # asta di apertura rispetto alla chiusura vera dello stesso giorno
        rc = (a.ch / rb).to_numpy(float)
        va = np.isfinite(ra) & (np.abs(ra / (ap / c) - 1) < 0.10)
        vc = np.isfinite(rc) & (np.abs(rc - 1) < 0.10)
        ap = np.where(va, c * ra, ap); ch = np.where(vc, c * rc, ch)
        a_ap, a_ch = va, vc
    ap = np.where(np.isfinite(ap), ap, c)
    esce_offerta = None
    if offerta is not None and ultimo < N - 1:
        esce_offerta = c[ultimo] * offerta / r[ultimo]
    return dict(c=c, r=r, barra=t.barra.to_numpy(), ap=ap, ch=ch, a_ap=a_ap, a_ch=a_ch, primo=primo, ultimo=ultimo, offerta=esce_offerta)


def tasse(valore, azioni):
    return 20.6e-6 * valore + min(0.000166 * azioni, 8.30)


def conto(ordini, tenuta=252, peso=0.03, tetto=0.40, prestito=0.03, forzati=False, capitale=10000.0, compensato=False):
    # compensato=True: solo informazione (stock/README.md), il ricavato dei corti riduce il debito; fuori da esame e criterio
    """ordini: elenco di dict(T=vettori del titolo, i=seduta d'entrata, dollari, [x=seduta d'uscita]). forzati=True (segnale rimescolato):
    niente tetto, uscita nella seduta `x`. Rende (rendimenti, riepilogo, operazioni)."""
    per = {}
    for o in ordini:
        per.setdefault(o["i"], []).append(o)
    cassa, s, w = capitale, 0.0, 0.0
    cost = 0.0002 * capitale
    s = capitale / SPYC[0]; cassa -= capitale + cost
    E = cassa + s * SPYC[0]
    pos, eq, ops = [], [E], []
    st = dict(aperte=0, saltate_tetto=0, saltate_care=0, saltate_senza_barra=0, forzate=0, rientri=0, uscite_anticipate=0, offerte=0, fuori_asta=0,
              costo_prestito=0.0, costo_debito=0.0, commissioni=0.0, max_corti=0.0, max_posti=0, max_lunghi=0.0)

    def chiudi(p, d, prezzo, asta, u=None):
        nonlocal cassa
        u = p["u"] if u is None else u
        T = p["T"]
        val = u * prezzo
        azioni = u * T["c"][d] / T["r"][d]
        costo = 0.0043 * azioni if asta else 0.0005 * val
        cassa -= val + costo
        st["commissioni"] += costo
        if not asta:
            st["fuori_asta"] += 1
        p["pnl"] += -val - costo
        p["u"] -= u
        if p["u"] <= 1e-12:
            ops.append(dict(i=p["i"], x=d, dollari=p["dollari"], pnl=p["pnl"], nozionale=p["noz"], cik=p.get("cik"), sim=p.get("sim")))

    def etf(nuovo, vecchio, prezzo):
        nonlocal cassa
        v = (nuovo - vecchio) * prezzo
        costo = 0.0002 * abs(v) + (tasse(-v, abs(nuovo - vecchio)) if v < 0 else 0.0)
        cassa -= v + costo
        st["commissioni"] += costo
        return nuovo

    for d in range(1, N):
        gg = GIORNI[d]
        corti_ieri = sum(p["u"] * p["T"]["c"][d - 1] for p in pos)
        lunghi_ieri = s * SPYC[d - 1] + w * IWMC[d - 1]
        cp = prestito * gg / 360 * corti_ieri
        cd = DEBITO * gg / 360 * max(0.0, lunghi_ieri - E - (corti_ieri if compensato else 0.0))
        cassa -= cp + cd
        st["costo_prestito"] += cp; st["costo_debito"] += cd
        E_ieri = E
        entrato = False
        usato = corti_ieri
        for o in sorted(per.get(d, []), key=lambda z: -z["dollari"]):
            T = o["T"]
            if not T["barra"][d] or not T["barra"][d - 1] and not np.isfinite(T["r"][d - 1]):
                st["saltate_senza_barra"] += 1
                continue
            r_ieri = T["r"][d - 1]
            n = int(peso * E_ieri // r_ieri)
            if n < 1:
                st["saltate_care"] += 1
                continue
            if not forzati and usato + n * r_ieri > tetto * E_ieri:
                st["saltate_tetto"] += 1
                continue
            usato += n * r_ieri
            prezzo = T["ap"][d]
            r_eseguito = T["r"][d] * prezzo / T["c"][d]
            u = n * r_eseguito / prezzo
            val = u * prezzo
            asta = bool(T["a_ap"][d])
            costo = tasse(val, n) + (0.0043 * n if asta else 0.0005 * val)
            cassa += val - costo
            st["commissioni"] += costo
            st["fuori_asta"] += 0 if asta else 1
            x = o.get("x", d + tenuta - 1)
            pos.append(dict(T=T, i=d, x=x, u=u, pnl=val - costo, noz=val, dollari=o["dollari"], rientra=False, cik=o.get("cik"), sim=o.get("sim"), nuovo=True))
            st["aperte"] += 1
            entrato = True
        if entrato:
            valore = sum(p["u"] * (p["T"]["ap"][d] if p["T"]["barra"][d] else p["T"]["c"][d]) for p in pos)
            w = etf(valore / IWMO[d], w, IWMO[d])
        mosso = False
        for p in pos:
            T = p["T"]
            if d >= p["x"] and d < T["ultimo"]:
                if T["barra"][d]:
                    chiudi(p, d, T["ch"][d], bool(T["a_ch"][d])); mosso = True
            elif d >= T["ultimo"] and T["ultimo"] < N - 1:
                if T["offerta"] is not None:
                    chiudi(p, d, T["offerta"], False); st["offerte"] += 1
                else:
                    chiudi(p, d, T["c"][d], False)
                st["uscite_anticipate"] += 1 if d < p["x"] else 0
                mosso = True
            elif d >= p["x"] and T["barra"][d]:
                chiudi(p, d, T["ch"][d], bool(T["a_ch"][d])); mosso = True
            elif p["rientra"] and T["barra"][d]:
                ora = p["u"] * T["c"][d - 1] / T["r"][d - 1]
                voglio = int(peso * E_ieri // T["r"][d - 1])
                if ora > voglio:
                    chiudi(p, d, T["ch"][d], bool(T["a_ch"][d]), p["u"] * (1 - voglio / ora)); mosso = True; st["rientri"] += 1
                p["rientra"] = False
        pos = [p for p in pos if p["u"] > 1e-12]

        def corti():
            return sum(p["u"] * p["T"]["c"][d] for p in pos)

        if mosso or MESE_FINE[d]:
            w = etf(corti() / IWMC[d], w, IWMC[d])
        E = cassa + s * SPYC[d] + w * IWMC[d] - corti()
        s = etf(max(E, 0.0) / SPYC[d], s, SPYC[d])
        E = cassa + s * SPYC[d] + w * IWMC[d] - corti()
        while pos:
            minimo = 0.30 * (s * SPYC[d] + w * IWMC[d])
            for p in pos:
                T = p["T"]
                val = p["u"] * T["c"][d]
                azioni = val / T["r"][d]
                minimo += max(2.5 * azioni, val) if T["r"][d] < 5 else max(5.0 * azioni, 0.30 * val)
            if E >= minimo:
                break
            p = max(pos, key=lambda z: z["u"] * z["T"]["c"][d])
            chiudi(p, d, p["T"]["c"][d], False); st["forzate"] += 1
            pos = [q for q in pos if q is not p]
            w = etf(corti() / IWMC[d], w, IWMC[d])
            E = cassa + s * SPYC[d] + w * IWMC[d] - corti()
            s = etf(max(E, 0.0) / SPYC[d], s, SPYC[d])
            E = cassa + s * SPYC[d] + w * IWMC[d] - corti()
        for p in pos:
            p["rientra"] = p["u"] * p["T"]["c"][d] > 2 * peso * E
        assert E > 0, ("conto sotto zero", K[d])
        st["max_corti"] = max(st["max_corti"], corti() / E)
        st["max_posti"] = max(st["max_posti"], len(pos))
        st["max_lunghi"] = max(st["max_lunghi"], (s * SPYC[d] + w * IWMC[d]) / E)
        eq.append(E)
    for p in pos:      # aperte a fine 2024: valutate alla chiusura
        ops.append(dict(i=p["i"], x=N - 1, dollari=p["dollari"], pnl=p["pnl"] - p["u"] * p["T"]["c"][N - 1], nozionale=p["noz"], cik=p.get("cik"), sim=p.get("sim"), aperta=True))
    r = pd.Series(eq, index=K).pct_change()
    r.iloc[1] = eq[1] / capitale - 1          # il primo giorno porta anche il costo del primo acquisto di SPY
    r = r.iloc[1:]
    st["finale"] = eq[-1]
    return r, st, ops


SPY_R = pd.Series(SPYC, index=K).pct_change().iloc[1:]
CONTANTI = contanti_giornalieri(SPY_R.index)


def carica():
    """Gli ordini veri, dal filtro, con barre, aste e operazioni societarie."""
    f = pd.read_csv(D / "filtro.csv", parse_dates=["data", "entrata"], keep_default_na=False, na_values=[""])
    f = f[f.passa]
    B = pd.read_parquet(D / "barre_eventi.parquet")
    A = pd.read_parquet(D / "aste_eventi.parquet")
    split = frazionamenti()
    op = json.loads((D / "operazioni_societarie.json").read_text())
    offerte = [(x.get("acquiree_symbol"), pd.Timestamp(x["effective_date"]), x["rate"]) for x in op.get("cash_mergers", [])]
    conta, ordini = [], []
    for x in f.itertuples():
        t, primo, ultimo = serie(x.sim, B[B.cik == x.cik], split, conta)
        off = None
        for s, g, p in offerte:
            if s == x.sim and ultimo < N - 1 and abs((K[ultimo] - g).days) <= 10:
                off = float(p)
        T = titolo(t, primo, ultimo, A[A.cik == x.cik], off)
        ordini.append(dict(T=T, i=int(K.get_loc(x.entrata)), dollari=float(x.dollari), cik=int(x.cik), sim=x.sim))
    return ordini, conta


class Casuali:
    """I titoli fra cui pescare per il segnale rimescolato."""
    FONDI = re.compile(r"\b(ETF|ETN|ETFs|Fund|ProShares|Direxion|iShares|SPDR|Invesco DB|Index)\b", re.I)

    def __init__(self, ordini):
        e = pd.read_csv(QUI / "eventi_506.csv")
        p = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
        p = p[p.data.isin(K)]
        nomi = pd.read_csv(RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
        fondi = set(pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_272/fondi_esclusi.csv", keep_default_na=False).simbolo)
        giorni = {K[o["i"] - 1] for o in ordini}
        v = p[p.data.isin(giorni) & (p.c_r >= 5) & (p.dollari >= 1e6) & (p.dollari <= 5e7)]
        v = attacca_serie(v[["data", "col", "simbolo"]].reset_index(drop=True))
        v = v[v.cik.notna() & ~v.cik.isin(set(e.cik))]
        s = v.simbolo.map(lambda z: z.split("~")[0])
        v = v[~s.isin(fondi) & ~s.map(lambda z: bool(self.FONDI.search(str(nomi.get(z, "")))))]
        ha = set(zip(p.col, p.data))
        self.pool = {}
        for o in ordini:
            i = o["i"]
            if i not in self.pool:
                self.pool[i] = sorted(c for c in v[v.data == K[i - 1]].col if (c, K[i]) in ha)
        usati = {c for L in self.pool.values() for c in L}
        p = p[p.col.isin(usati)].rename(columns={"data": "g", "o_a": "o_all", "c_a": "c_all", "c_r": "c_raw"})
        self.gruppi = {c: x for c, x in p.groupby("col")}
        self.split, self.fatte, self.conta = frazionamenti(), {}, []

    def titolo(self, col):
        if col not in self.fatte:
            x = self.gruppi[col]
            self.fatte[col] = titolo(*serie(x.simbolo.iloc[0], x, self.split, self.conta))
        return self.fatte[col]

    def ordini(self, veri, rng):
        out = []
        for o in veri:
            L = self.pool[o["i"]]
            for _ in range(20):
                col = L[rng.integers(len(L))]
                T = self.titolo(col)
                if T["barra"][o["i"]] and T["ultimo"] >= o["i"]:
                    break
            out.append(dict(T=T, i=o["i"], x=o["x"], dollari=o["dollari"]))
        return out
