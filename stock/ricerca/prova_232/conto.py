"""Prova 232: segnale, conto e costi. Le spese stanno tutte qui (vedi AMBIGUITA.md)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_232.dati import D, spy

BASE, QUOTA, NOMI = 10_000.0, 160.0, 25
COMMISSIONE, SEC, FINRA = 0.0043, 20.60e-6, 0.000166
PRESTITO, DEBITO, SCARTO_SPY = 0.03, 0.0675, 0.0002
INIZIO = "2017-01-03"


def carica():
    C, CR = (pd.read_parquet(D / f"barre_{k}.parquet").astype("float64") for k in ("C", "CR"))
    s = spy(); assert C.index.equals(s.index) and CR.columns.equals(C.columns)
    U = pd.read_parquet(D / "universo.parquet")
    a = pd.read_parquet(D / "aste.parquet").pivot(index="g", columns="col", values="a").reindex(index=C.index, columns=C.columns).astype("float64")
    rel = a / CR - 1
    info = {"aste_lontane_oltre_20%": int((rel.abs() > .2).sum().sum())}
    a = a.where(rel.abs() <= .2)
    per = C.index.to_period("M").astype(str); pos = {c: j for j, c in enumerate(C.columns)}; M, W = np.zeros(C.shape, bool), np.full(C.shape, np.nan)
    for mese, x in U.groupby("mese"):
        i = np.flatnonzero(per == mese); j = [pos[c] for c in x.col]
        M[np.ix_(i, j)] = True; W[np.ix_(i, j)] = x["med"].to_numpy()
    R = (C / C.shift(1) - 1).to_numpy()                                   # per il segnale: chiusura su chiusura
    f = C / CR                                                            # dividendi, frazionamenti e correzioni
    A = a.where(a.notna(), CR)                                            # prezzo d'asta; senza asta la barra
    E = (A * f).to_numpy(); En = pd.DataFrame(E).bfill().to_numpy()
    re = np.full_like(E, np.nan); re[1:] = En[1:] / E[:-1] - 1            # rendimento eseguito di d (entrata a d-1)
    ratio = (f / f.shift(1)).to_numpy()                                   # quote nuove per quota vecchia
    split = np.where(np.isfinite(ratio) & (np.abs(ratio - 1) > .05), ratio, 1.0)
    cal = C.index
    return dict(cal=cal, cols=C.columns, CR=CR.to_numpy(), A=A.to_numpy(), ultimo=A.ffill().to_numpy(), mancaA=a.isna().to_numpy() & CR.notna().to_numpy(), mancaB=CR.isna().to_numpy(),
                poi=np.isfinite(En), re=re, R=R, M=M, W=W, split=split, spy=s.pct_change().to_numpy(), t0=int(cal.searchsorted(pd.Timestamp(INIZIO))), info=info)


def segnali(P):
    """Rende {V1,V2,V3}: matrici giorni x titoli, riga d = segnale per il giorno d, con dati fino a d-7 di calendario."""
    cal, R = P["cal"], P["R"]; T, N = R.shape; ok = np.isfinite(R); r0 = np.where(ok, R, 0)
    S = {k: np.full((T, N), np.nan) for k in ("V1", "V2", "V3")}
    cs, cn = np.vstack([np.zeros(N), r0.cumsum(0)]), np.vstack([np.zeros(N, int), ok.cumsum(0)])
    sette = pd.Timedelta(7, "D")
    for w in range(5):
        idx = np.flatnonzero(cal.weekday == w)
        ss, nn = np.vstack([np.zeros(N), r0[idx].cumsum(0)]), np.vstack([np.zeros(N, int), ok[idx].cumsum(0)])
        for i in idx[idx >= P["t0"]]:
            fine = cal[i] - sette; k = int(cal[idx].searchsorted(fine, side="right"))          # volte con data <= d-7: idx[:k]
            for nome, L, mn in (("V1", 20, 16), ("V3", 52, 42)):
                a = max(0, k - L); n = nn[k] - nn[a]; x = np.where(n >= mn, (ss[k] - ss[a]) / np.maximum(n, 1), np.nan); S[nome][i] = x
                if nome == "V1":
                    da = int(cal.searchsorted(cal[idx[a]] - sette, side="right")); al = int(cal.searchsorted(fine, side="right"))
                    no = cn[al] - cn[da] - n; so = cs[al] - cs[da] - (ss[k] - ss[a])
                    S["V2"][i] = np.where((n >= mn) & (no >= 64), x - so / np.maximum(no, 1), np.nan)
    return S


def scelte(P, s, caso=None):
    """Quote (con segno) per ogni giorno d. caso: generatore, per la classifica rimescolata."""
    T, N = s.shape; q = np.zeros((T, N)); vuote = np.zeros((T, 2), int)
    for i in range(P["t0"], T):
        buoni = np.flatnonzero(P["M"][i] & np.isfinite(s[i]) & np.isfinite(P["CR"][i - 1]))
        assert len(buoni) >= 2 * NOMI, (P["cal"][i], len(buoni))
        if caso is None: o = buoni[np.lexsort((-P["W"][i, buoni], -s[i, buoni]))]; lunghi, corti = o[:NOMI], o[::-1][:NOMI]
        else: o = caso.permutation(buoni); lunghi, corti = o[:NOMI], o[-NOMI:]
        for lato, (j, segno) in enumerate(((lunghi, 1), (corti, -1))):
            n = np.floor(QUOTA / P["CR"][i - 1, j]); q[i, j] = segno * n; vuote[i, lato] = int((n == 0).sum())
    return q, vuote


def _costi(delta, prezzo, scarto):
    vend = np.where(delta < 0, -delta, 0)
    return np.abs(delta).sum() * COMMISSIONE + (vend * prezzo).sum() * SEC + vend.sum() * FINRA + scarto * (np.abs(delta) * prezzo).sum()


def simula(P, q, scarto_azioni=0.0):
    cal, A, re, t0 = P["cal"], P["A"], P["re"], P["t0"]; T = len(cal)
    righe = []; vecchie = np.zeros(A.shape[1])
    for i in range(t0, T):
        t = i - 1; n = q[i]; px = np.nan_to_num(A[t])
        tenute = np.round(vecchie * P["split"][t]); delta = n - tenute          # ordine netto all'asta di t
        prezzo = np.where(np.isfinite(A[t]), A[t], np.nan_to_num(P["ultimo"][t]))
        sp = _costi(delta, prezzo, scarto_azioni); scambiato = (np.abs(delta) * prezzo).sum()
        v = n * px; r = np.nan_to_num(re[i])
        lordo_l, lordo_c = v[n > 0].sum(), -v[n < 0].sum()
        pl_l, pl_c = (v * r)[n > 0].sum(), (v * r)[n < 0].sum()
        giorni = (cal[i] - cal[t]).days
        prest, debito = lordo_c * PRESTITO / 360 * giorni, lordo_l * DEBITO / 360 * giorni
        if i == T - 1:                                                          # chiusura finale di tutto
            fin = np.round(n * P["split"][i]); px1 = np.nan_to_num(P["ultimo"][i]); sp += _costi(-fin, px1, scarto_azioni); scambiato += (np.abs(fin) * px1).sum()
        ls = (pl_l + pl_c - sp - prest) / BASE
        conto = P["spy"][i] + ls - debito / BASE
        ritocco = abs(P["spy"][i] - conto) / (1 + conto); spese_spy = ritocco * SCARTO_SPY + (ritocco * SEC if conto < P["spy"][i] else 0)
        if i == t0: spese_spy += SCARTO_SPY
        conto -= spese_spy
        k = -n[n < 0]; pc = px[n < 0]                                           # margine all'entrata (t) e alla chiusura di d
        req = 0.30 + (0.25 * lordo_l + np.where(pc >= 5, np.maximum(5 * k, .30 * k * pc), np.maximum(2.5 * k, k * pc)).sum()) / BASE
        pc1 = pc * (1 + r[n < 0])
        req1 = 0.30 * (1 + P["spy"][i]) + (0.25 * (lordo_l + pl_l) + np.where(pc1 >= 5, np.maximum(5 * k, .30 * k * pc1), np.maximum(2.5 * k, k * pc1)).sum()) / BASE
        righe.append((cal[i], conto, ls, P["spy"][i], lordo_l / BASE, lordo_c / BASE, pl_l / BASE, pl_c / BASE, sp / BASE, prest / BASE, debito / BASE, spese_spy,
                      scambiato / BASE, req, req1 / (1 + conto), int((n > 0).sum()), int((n < 0).sum()),
                      int((P["mancaA"][i] & (n != 0)).sum()), int((P["mancaB"][i] & (n != 0)).sum()), int(((n != 0) & ~P["poi"][i]).sum())))
        vecchie = n
    return pd.DataFrame(righe, columns="g conto lunghi_corti spy lordo_lunghi lordo_corti pl_lunghi pl_corti spese_azioni prestito debito spese_spy scambiato margine margine_fine n_lunghi n_corti asta_mancante barra_mancante senza_piu_prezzi".split()).set_index("g")
