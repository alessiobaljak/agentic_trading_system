"""Prova 213 (REGOLE.md, letture in AMBIGUITA.md): stagionalità dello stesso mese fra fondi (V1) e fra azioni (V2). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_213.prova   (seme 213; scrive risultati/, aggiunge righe a varianti.csv)"""
import contextlib, datetime as dt, hashlib, io, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.legame import attacca
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_213.scarica import FONDI, D
from stock.ricerca.prova_140.comune import FUORI     # non azioni passate dal filtro dell'elenco (ETN, ETF, collaudo)

QUI = Path(__file__).resolve().parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
INIZIO = pd.Timestamp("2016-01-01"); SEC, FINRA, ASTA = 20.60e-6, 0.000166, 0.0043; SEME, GIRI = 213, 1000


def spy_alpaca():
    """Chiusure SPY di Alpaca (rettificate); il prezzo per azione, che serve solo alle tasse per azione, viene dalla chiusura Yahoo."""
    d = pd.read_csv(DATI / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz", usecols=["ora", "Close"])
    y = pd.read_csv(D / "yahoo_SPY.csv", index_col=0, parse_dates=True)
    return [pd.Series(d.Close.to_numpy(float), index=pd.to_datetime(d.ora.str[:10])), y.Close]


def azioni():
    """Barre delle azioni -> dizionario di tavole giorni x serie (colonne = simbolo~tratto)."""
    b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "ent", "simbolo", "data", "o_a", "c_a", "c_r", "dollari", "v_a"])
    zero = int((b.v_a == 0).sum()); b = b[(b.v_a > 0) & (b.data <= vault.FINE_SVILUPPO)]
    info = b.drop_duplicates("col").set_index("col")[["ent", "simbolo"]]
    P = {k: b.pivot(index="data", columns="col", values=k) for k in ("c_a", "o_a", "c_r", "dollari")}
    cols = P["c_a"].columns; info = info.reindex(cols)
    toccati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo); n = 0
    for c, s in info.simbolo.items():
        if s not in toccati: continue
        x, o = (P[k][[c]].rename(columns={c: s}) for k in ("c_a", "o_a"))
        with contextlib.redirect_stdout(io.StringIO()) as detto: y, oy = correggi(x, o)
        n += int(detto.getvalue().split()[-1]); P["c_a"][c] = y[s]; P["o_a"][c] = oy[s]
    return P, info, zero, n


# ------------------------------------------------------------------ simulazione mensile
def simula(mesi, pesi, prezzi, grezzi, tasse, cal, sparizioni=None, extra=0.0):
    """mesi: (i0, i1) posizioni di calendario: si compra alla chiusura i0, si tiene fino alla chiusura i1. pesi[k] = (colonne, pesi).
    prezzi: matrice giorni x titoli (NaN = non scambia). grezzi: prezzo per azione. tasse[k] = spesa per lato per le colonne di pesi[k] e di prima."""
    r = np.zeros(len(cal)); vecchi = {}; spese = 0.0; scambi = 0.0; spariti = []
    for k, (i0, i1) in enumerate(mesi):
        cols, w = pesi[k]; nuovi = dict(zip(cols.tolist(), w.tolist())); costo = 0.0
        for c in set(vecchi) | set(nuovi):
            d = nuovi.get(c, 0.0) - vecchi.get(c, 0.0)
            if abs(d) < 1e-12: continue
            px = grezzi[i0, c]
            if not px > 0:                                        # sparito prima della fine del mese: il valore è già fermo in contanti
                if nuovi.get(c, 0.0) == 0: continue
                raise ValueError("compro un titolo senza prezzo")
            t = tasse[k][c] + ASTA / px + (SEC + FINRA / px if d < 0 else 0.0)
            costo += abs(d) * t; scambi += abs(d)
        spese += costo
        if i0 > 0 and cal[i0] >= INIZIO: r[i0] = (1 + r[i0]) * (1 - costo) - 1; costo_primo = 0.0
        else: costo_primo = costo
        T = prezzi[i0:i1 + 1][:, cols] / prezzi[i0, cols]
        assert np.isfinite(T[0]).all()
        fine_oss = np.array([np.flatnonzero(np.isfinite(T[:, q]))[-1] for q in range(len(cols))])
        T = pd.DataFrame(T).ffill().to_numpy()
        for q in np.flatnonzero(fine_oss < len(T) - 1):
            c = int(cols[q]); s = None if sparizioni is None else sparizioni.get((c, i0 + int(fine_oss[q])))
            spariti.append((c, i0 + int(fine_oss[q]), s is not None, float(w[q])))
            if s is not None: T[min(s[0] - i0, len(T) - 1):, q] *= s[1]
            elif extra: T[fine_oss[q] + 1:, q] *= 1 + extra
        V = T @ w + (1 - w.sum()); rg = V[1:] / V[:-1] - 1
        if costo_primo: rg[0] = (1 + rg[0]) * (1 - costo_primo) - 1
        r[i0 + 1:i1 + 1] = rg
        fine = T[-1] * w / V[-1]; vecchi = dict(zip(cols.tolist(), fine.tolist()))
    return pd.Series(r, index=cal), spese, scambi, spariti


def calendario_mesi(cal, mesi):
    """Per ogni mese da tenere: (ultima seduta del mese prima, ultima seduta del mese)."""
    ultimo = pd.Series(np.arange(len(cal)), index=cal).groupby(cal.to_period("M")).max()
    return [(int(ultimo[m - 1]), int(ultimo[m])) for m in mesi]


# ------------------------------------------------------------------ V1
class Fondi:
    def __init__(self):
        d = {s: pd.read_csv(D / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in FONDI + ["SPY"]}
        d = {s: vault.taglia(x) for s, x in d.items()}
        cal = d["SPY"].index; cal = cal[cal >= "1995-01-01"]
        self.cal = cal; self.nomi = sorted(FONDI)
        self.P = np.column_stack([d[s].AdjClose.reindex(cal).to_numpy() for s in self.nomi])
        self.G = np.column_stack([d[s].Close.reindex(cal).to_numpy() for s in self.nomi])
        self.spy = d["SPY"].AdjClose.reindex(cal).pct_change()
        dol = pd.DataFrame({s: d[s].Close * d[s].Volume for s in self.nomi}).reindex(cal)
        self.dol12 = dol.groupby(cal.to_period("M")).sum().rolling(12, min_periods=1).sum()
        fine = pd.DataFrame(self.P, index=cal, columns=self.nomi).groupby(cal.to_period("M")).tail(1); fine.index = fine.index.to_period("M")
        R = fine / fine.shift(1) - 1; self.X = R.sub(R.mean(axis=1), axis=0)

    def segnale(self, m, k, altri=False):
        """Media degli scarti del mese di calendario k negli anni prima di m.year (al massimo 10, almeno 5); altri=True: gli altri 11 mesi."""
        out = np.full(len(self.nomi), np.nan)
        base = self.X[(self.X.index.month == k) & (self.X.index.year < m.year)]
        for j, s in enumerate(self.nomi):
            v = base[s].dropna().iloc[-10:]
            if len(v) < 5: continue
            if altri:
                anni = v.index.year; w = self.X[s][(self.X.index.year >= anni.min()) & (self.X.index.year < m.year) & (self.X.index.month != k)].dropna()
                out[j] = w.mean()
            else: out[j] = v.mean()
        return out


def versione_v1(F, S, mesi_p, soglia100, i_mesi):
    """S[m, k] = segnale per il mese m ordinato col calendario k (vettore già scelto). Rende pesi e spese."""
    pesi, tasse = [], []
    for n, m in enumerate(mesi_p):
        s = S[n]; ok = np.flatnonzero(np.isfinite(s)); scelti = ok[np.lexsort((ok, -s[ok]))][:5]
        pesi.append((scelti, np.full(len(scelti), 0.2))); tasse.append(soglia100[n])
    return simula(i_mesi, pesi, F.P, F.G, tasse, F.cal)


# ------------------------------------------------------------------ V2
class Azioni:
    def __init__(self):
        P, info, self.zero, self.n_corr = azioni()
        spy_a, spy_r = spy_alpaca(); cal = spy_a.index; cal = cal[(cal >= INIZIO) & (cal <= vault.FINE_SVILUPPO)]
        assert P["c_a"].index.isin(cal).all()
        self.cal = cal; cols = P["c_a"].columns; self.cols = cols; self.info = info; n = len(cols)
        self.spy = spy_a.reindex(cal).pct_change()
        self.P = np.column_stack([P["c_a"].reindex(cal).to_numpy(), spy_a.reindex(cal).to_numpy()])
        self.G = np.column_stack([P["c_r"].reindex(cal).to_numpy(), spy_r.reindex(cal).to_numpy()]); self.i_spy = n
        per = cal.to_period("M"); self.mesi_tutti = per.unique()
        dol12 = P["dollari"].reindex(cal).groupby(per).sum().rolling(12, min_periods=1).sum(); self.dol_tutti = dol12
        ultimi = pd.Series(cal, index=cal).groupby(per).max()
        chius = P["c_a"].reindex(ultimi.values); chius.index = ultimi.index; grezze = P["c_r"].reindex(ultimi.values); grezze.index = ultimi.index
        R = chius / chius.shift(1) - 1
        primo = P["o_a"].reindex(cal)[per == per[0]].bfill().iloc[0]; R.iloc[0] = chius.iloc[0] / primo - 1
        # società: legame.py al giorno di fine mese, riportata nella stessa serie
        visto = P["c_a"].reindex(cal).notna().groupby(per).any()
        t = visto.stack(); t = t[t].index.to_frame(index=False); t.columns = ["m", "col"]; t["g"] = ultimi.reindex(t.m).values; t["sim"] = info.simbolo.reindex(t.col).values
        t = attacca(t, g="g", sim="sim").sort_values(["col", "m"])
        t["cik"] = t.groupby("col").cik.ffill(); t["cik"] = t.groupby("col").cik.bfill()
        nomi = pd.read_csv(QUI.parent / "prova_134" / "dati" / "entita.csv", keep_default_na=False).set_index("ent").nome
        nm = nomi.reindex(info.ent.reindex(t.col).values).fillna("")
        dep = nm.str.contains(r"Depositary|\bADRs?\b|\bADSs?\b|Registry Shares", case=False, regex=True).to_numpy()
        est = nm.str.contains(r"\bplc\b|N\.V\.|S\.A\.|\bAG\b|\bSE\b|\bLtd\b|\bLimited\b|Ordinary Shares", case=False, regex=True).to_numpy()
        t["fuori"] = dep | (est & t.cik.isna().to_numpy()) | t.sim.isin(FUORI).to_numpy()
        t["ident"] = np.where(t.cik.notna(), "c" + t.cik.astype(str), t.col)
        j = cols.get_indexer(t.col); im = self.mesi_tutti.get_indexer(t.m)
        t["j"] = j; t["im"] = im; t["dol12"] = dol12.to_numpy()[im, j]; t["px"] = grezze.reindex(self.mesi_tutti).to_numpy()[im, j]; t["R"] = R.reindex(self.mesi_tutti).to_numpy()[im, j]
        self.esclusi = int(t.col[t.fuori].nunique())
        # lista di fine mese
        ok = t[~t.fuori & (t.px >= 5)].sort_values(["im", "dol12", "col"], ascending=[True, False, True]).drop_duplicates(["im", "ident"])
        liste = {i: g.head(500) for i, g in ok.groupby("im")}
        self.lista = {self.mesi_tutti[i] + 1: g for i, g in liste.items()}      # lista per il mese tenuto
        self.lista[self.mesi_tutti[0]] = liste[0]
        self.senza_cik = float(pd.concat(liste.values()).cik.isna().mean())
        # storia degli scarti per società
        dd = t[~t.fuori & t.R.notna()].sort_values(["im", "dol12"], ascending=[True, False]).drop_duplicates(["im", "ident"])
        W = dd.pivot(index="m", columns="ident", values="R").reindex(self.mesi_tutti)
        mu = np.array([np.nanmean(W.loc[m].reindex(self.lista[m].ident).to_numpy()) for m in self.mesi_tutti])
        self.X = W.to_numpy() - mu[:, None]; self.ident = W.columns
        self.anno = np.array([m.year for m in self.mesi_tutti]); self.mese = np.array([m.month for m in self.mesi_tutti])
        self.cache = {}
        # titoli spariti che ricompaiono entro 21 sedute (stessa società)
        A = np.isfinite(self.P[:, :n]); prima = np.where(A.any(0), A.argmax(0), -1); ultima = len(cal) - 1 - A[::-1].argmax(0)
        self.riprese = {}
        for ent, g in info.assign(j=np.arange(n)).groupby("ent"):
            if len(g) < 2: continue
            for a in g.j:
                dopo = [(prima[b], b) for b in g.j if b != a and 0 < prima[b] - ultima[a] <= 21]
                if dopo:
                    i1, b = min(dopo); self.riprese[(int(a), int(ultima[a]))] = (int(i1), float(self.G[i1, b] / self.G[ultima[a], a]))

    def segnale(self, m, k):
        """(colonne, segnale) sulla lista del mese m, col calendario k, anni prima di m.year, almeno 3."""
        if (m.year, k) not in self.cache:
            x = self.X[(self.mese == k) & (self.anno < m.year)]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); v = np.nanmean(x, axis=0) if len(x) else np.full(self.X.shape[1], np.nan)
            v = np.where(np.isfinite(x).sum(0) >= 3, v, np.nan)
            self.cache[(m.year, k)] = pd.Series(v, index=self.ident)
        L = self.lista[m]; return L.j.to_numpy(), self.cache[(m.year, k)].reindex(L.ident).to_numpy()

    def corsa(self, perm=None, extra=0.0):
        mesi = pd.period_range("2016-02", "2024-12", freq="M"); pesi, tasse = [], []; n_elig = []
        base = np.full(len(self.cols) + 1, 0.0005); base[self.i_spy] = 0.0002
        for m in mesi:
            t = base.copy(); top = np.argsort(-self.dol_tutti.loc[m - 1].to_numpy(), kind="stable")[:100]; t[top] = 0.0002
            if m.year < 2019: pesi.append((np.array([self.i_spy]), np.array([1.0])))
            else:
                j, s = self.segnale(m, m.month if perm is None else perm[m.month - 1] + 1)
                ok = np.flatnonzero(np.isfinite(s)); sc = ok[np.lexsort((j[ok], -s[ok]))][:50]; assert len(sc) == 50; n_elig.append(len(ok))
                pesi.append((np.r_[self.i_spy, j[sc]], np.r_[0.7, np.full(50, 0.006)]))
            tasse.append(t)
        i_mesi = [(0, int(np.flatnonzero(self.cal.to_period("M") == mesi[0] - 1)[-1]))]      # gennaio 2016: SPY dalla prima chiusura
        i_mesi += calendario_mesi(self.cal, mesi)
        pesi = [(np.array([self.i_spy]), np.array([1.0]))] + pesi; tasse = [base] + tasse
        r, spese, scambi, spariti = simula(i_mesi, pesi, self.P, self.G, tasse, self.cal, self.riprese, extra)
        return r.iloc[1:], spese, scambi, spariti, n_elig


# ------------------------------------------------------------------ lettura
def composto(x): return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)
def discesa(x):
    q = np.r_[1.0, np.cumprod(1 + x.to_numpy())]; return float((q / np.maximum.accumulate(q) - 1).min())


def lettura(x, spy, altre):
    """x, spy: serie di V1 (o V2) e SPY sugli stessi giorni; altre = [(x, spy) di V1 e V2] per gli Sharpe delle versioni."""
    spy = spy.reindex(x.index); con = contanti_giornalieri(x.index)
    sh = [E.sharpe(a - contanti_giornalieri(a.index)) for a, _ in altre]; shd = [E.sharpe(a - b.reindex(a.index)) for a, b in altre]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ex = E.esame(x, confronto=spy, contanti=con, sharpe_versioni=sh, n_versioni=2)
        exd = E.esame(x - spy, sharpe_versioni=shd, n_versioni=2)
    m = ex["misure"]; iv = ex["in_vigore"]; sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
    dentro = [v for v in sh if abs(v * math.sqrt(len(x) / 252)) <= E.SOGLIA_T]; dentro = dentro if len(dentro) >= 2 else sh
    p2 = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, 2))
    p3 = exd["esame"]["sconto"]["probabilita"]
    o = dict(giorni=len(x), annuo=composto(x), spy_annuo=composto(spy), discesa=discesa(x), spy_discesa=discesa(spy), sharpe_oltre_contanti=m["sharpe"], spy_sharpe=sh_spy,
             sharpe_365=float(x.mean() / x.std() * math.sqrt(252)), prob_sopra_spy_con_sconto=p2, prob_sopra_spy_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
             prob_sharpe_positivo_con_sconto=ex["esame"]["sconto"]["probabilita"], prob_differenza_con_sconto=p3, t_robusto=iv["t_robusto"],
             anni_non_positivi=ex["esame"]["anni_non_positivi"], passa_esame=ex["esame"]["passa_esame_e_confronto"], motivi=ex["esame"]["motivi"],
             per_anno={int(a): [float((1 + g).prod() - 1), float((1 + spy[g.index]).prod() - 1)] for a, g in x.groupby(x.index.year)})
    o["c1"] = bool(o["annuo"] > o["spy_annuo"] and o["discesa"] >= o["spy_discesa"]); o["c2"] = bool(p2 >= 0.8); o["c3"] = bool(p3 >= 0.8)
    return o


def registra(versione, par, o, esito, note):
    f = QUI / "varianti.csv"
    riga = dict(ora_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), prova=213, versione=versione, parametri=json.dumps(par, ensure_ascii=False),
                impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12], scala="mensile, serie giornaliera", seme=SEME,
                giorni=o.get("giorni"), annuo=o.get("annuo"), spy_annuo=o.get("spy_annuo"), discesa=o.get("discesa"), spy_discesa=o.get("spy_discesa"),
                sharpe_oltre_contanti=o.get("sharpe_oltre_contanti"), prob_sopra_spy=o.get("prob_sopra_spy_con_sconto"), prob_differenza=o.get("prob_differenza_con_sconto"), esito=esito, note=note + "; corsa rifatta senza UWTI e DWTI (AMBIGUITA.md, correzione)")
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    RIS.mkdir(exist_ok=True)
    F = Fondi(); A = Azioni()
    mesi1 = pd.period_range("2016-01", "2024-12", freq="M"); i1 = calendario_mesi(F.cal, mesi1)
    # soglia dei 100 più scambiati per i fondi (azioni + fondo stesso)
    tasse1 = []
    for m in mesi1:
        a = A.dol_tutti.loc[max(m - 1, A.mesi_tutti[0])].to_numpy(); f = F.dol12.loc[m - 1].reindex(F.nomi).to_numpy()
        rango = np.array([(a > v).sum() + (f > v).sum() + 1 for v in f]); tasse1.append(np.where(rango <= 100, 0.0002, 0.0005))
    S = np.array([[F.segnale(m, k) for k in range(1, 13)] for m in mesi1])           # mesi x calendario x fondi
    cal_m = np.array([m.month - 1 for m in mesi1]); ix = np.arange(len(mesi1))

    def v1(S_scelto):
        r, spese, scambi, _ = versione_v1(F, S_scelto, mesi1, tasse1, i1); return r[r.index >= INIZIO], spese, scambi

    x1, sp1, sc1 = v1(S[ix, cal_m]); spy1 = F.spy.reindex(x1.index)
    x2, sp2, sc2, spariti, n_elig = A.corsa(); spy2 = A.spy.reindex(x2.index)
    assert x1.index.max() <= vault.FINE_SVILUPPO and x2.index.max() <= vault.FINE_SVILUPPO and x1.notna().all() and x2.notna().all()
    altre = [(x1, spy1), (x2, spy2)]
    L1, L2 = lettura(x1, spy1, altre), lettura(x2, spy2, altre)
    for o, sp, sc, x in ((L1, sp1, sc1, x1), (L2, sp2, sc2, x2)):
        o["spese_annue"] = sp / (len(x) / 252); o["scambio_annuo_per_lato"] = sc / (len(x) / 252)
    pd.DataFrame({"V1": x1, "SPY_yahoo": spy1, "V2": x2.reindex(x1.index), "SPY_alpaca": spy2.reindex(x1.index)}).to_csv(RIS / "serie.csv")
    # scelte mese per mese
    righe = []
    for n, m in enumerate(mesi1):
        s = S[n, cal_m[n]]; ok = np.flatnonzero(np.isfinite(s)); righe.append((str(m), len(ok), " ".join(F.nomi[j] for j in ok[np.lexsort((ok, -s[ok]))][:5])))
    pd.DataFrame(righe, columns=["mese", "ammessi", "fondi"]).to_csv(RIS / "scelte_v1.csv", index=False)
    righe = []
    for m in pd.period_range("2019-01", "2024-12", freq="M"):
        j, s = A.segnale(m, m.month); ok = np.flatnonzero(np.isfinite(s)); sc = ok[np.lexsort((j[ok], -s[ok]))][:50]
        righe.append((str(m), len(A.lista[m]), len(ok), " ".join(A.info.simbolo.iloc[j[sc]])))
    pd.DataFrame(righe, columns=["mese", "lista", "ammesse", "scelte"]).to_csv(RIS / "scelte_v2.csv", index=False)
    # controllo: altri 11 mesi
    S11 = np.array([F.segnale(m, m.month, altri=True) for m in mesi1]); x11, _, _ = v1(S11)
    L11 = lettura(x11, spy1, altre)
    # informazione: -30% sui titoli spariti
    x2b = A.corsa(extra=-0.30)[0]; L2b = lettura(x2b, spy2, [(x1, spy1), (x2b, spy2)])
    # segnale rimescolato
    rng = np.random.default_rng(SEME); righe = []
    for g in range(GIRI):
        while True:
            p = rng.permutation(12)
            if (p != np.arange(12)).all(): break
        a, _, _ = v1(S[ix, p[cal_m]]); b = A.corsa(perm=p)[0]
        o = lettura(a, spy1, [(a, spy1), (b, spy2)])
        righe.append(dict(giro=g, perm=" ".join(map(str, p + 1)), annuo=o["annuo"], discesa=o["discesa"], annuo_v2=composto(b), c1=o["c1"], c2=o["c2"], c3=o["c3"]))
    G = pd.DataFrame(righe); G.to_csv(RIS / "rimescolato.csv", index=False)
    n1, n123 = int(G.c1.sum()), int((G.c1 & G.c2 & G.c3).sum())
    c4 = n1 <= 0.05 * GIRI; passa = bool(L1["c1"] and L1["c2"] and L1["c3"] and c4)
    nom = pd.Series(list(A.cols)); sp = [(str(nom.iloc[c]), str(A.cal[i].date()), bool(r), w) for c, i, r, w in spariti]
    pd.DataFrame(sp, columns=["serie", "ultimo_giorno", "ripresa", "peso"]).to_csv(RIS / "spariti_v2.csv", index=False)
    conti = dict(volume_zero=A.zero, correzioni_rettifiche=A.n_corr, serie_escluse_estere=A.esclusi, quota_lista_senza_cik=A.senza_cik,
                 ammesse_v2_min=min(n_elig), ammesse_v2_max=max(n_elig), spariti_tenuti=len(sp), spariti_con_ripresa=sum(x[2] for x in sp))
    out = dict(V1=L1, V2=L2, controllo_altri11=L11, V2_spariti_meno30=L2b, rimescolato=dict(giri=GIRI, passa_c1=n1, passa_c123=n123, c4=bool(c4),
               quota_giri_con_annuo_sopra_V1=float((G.annuo >= L1["annuo"]).mean()), annuo_mediano=float(G.annuo.median())), passa=passa, conti=conti)
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    registra("V1", dict(universo="29 fondi", anni="5-10", scelti=5, fissata=True), L1, "passa" if passa else "non passa", f"rimescolato c1 {n1}/1000, c123 {n123}/1000")
    registra("V2", dict(universo="500 azioni", anni="3+", scelti=50, spy=0.7), L2, "riportata", "non decide la lettura")
    registra("controllo_V1_altri11", dict(universo="29 fondi", segnale="altri 11 mesi"), L11, "controllo", "fuori dall'esame")
    for n, o in (("V1", L1), ("V2", L2), ("altri11", L11), ("V2 -30%", L2b)):
        print(f"{n}: annuo {o['annuo']:.4f} spy {o['spy_annuo']:.4f} disc {o['discesa']:.3f}/{o['spy_discesa']:.3f} sh {o['sharpe_oltre_contanti']:.3f}/{o['spy_sharpe']:.3f} p2 {o['prob_sopra_spy_con_sconto']:.3f} p3 {o['prob_differenza_con_sconto']:.3f} t {o['t_robusto']:.2f} neg {o['anni_non_positivi']}")
    print("rimescolato", out["rimescolato"]); print("passa", passa, L1["c1"], L1["c2"], L1["c3"], c4); print(conti)


if __name__ == "__main__":
    main()
