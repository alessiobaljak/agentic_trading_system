"""Prova 365: i dati (fondi e azioni) in matrici giorno x titolo. Solo copie di casa, niente scarichi, niente dopo il 31/12/2024.
`python3 dati.py` costruisce il file delle azioni e fa i controlli obbligatori (nessun rendimento)."""
import io
import sys
import contextlib
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
sys.path.insert(0, str(QUI.parents[2]))
import motore as m

D = QUI.parent / "dati"
DP = D / "p365"
TMP = DP / "tmp"
AZ = TMP / "azioni.npz"
FINE = "2024-12-31"
PAESI = "EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split()
SETTORI = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
ALTRI = "IYZ IYR IBB OIH SOXX IGV IYT VNQ KBE KIE XBI XHB IHI ITA ITB GDX KRE XME XOP XRT".split()
FILE = {s: f"p28_yahoo_{s}.csv" for s in PAESI}
FILE.update({s: f"p213/yahoo_{s}.csv" for s in SETTORI + ALTRI})
FILE.update({s: f"p256/yahoo_{s}.csv" for s in ("DIA", "IWM")})
FILE.update({"SPY": "SPY.csv", "QQQ": "QQQ.csv", "IEF": "p224/p28_yahoo_IEF.csv", "TLT": "p224/p28_yahoo_TLT.csv", "RSP": "yahoo_RSP.csv",
             "GLD": "p28_yahoo_GLD.csv", "HYG": "p42_yahoo_HYG.csv", "DBC": "p224/p61_yahoo_DBC.csv"})
MERCATO = {"VIX": "p40c_yahoo_VIX.csv", "UUP": "p224/p61_yahoo_UUP.csv"}
FONDI = list(FILE)
TOLTI = []          # fondi con piu' del 2% di giorni mancanti (controlli)


def leggi(rel, fine=FINE):
    d = pd.read_csv(D / rel)
    d.columns = [c.lower().replace(" ", "").replace("_", "") for c in d.columns]
    d["data"] = pd.to_datetime(d["date"].astype(str).str[:10])
    d = d[(d.data >= "1999-01-04") & (d.data <= min(fine, FINE))].drop_duplicates("data").set_index("data").sort_index()
    return d


def calendario(fine=FINE):
    return leggi("SPY.csv", fine).index


def impronte():
    return {s: hashlib.sha256((D / f).read_bytes()).hexdigest() for s, f in {**FILE, **MERCATO}.items()}


def prezzi(rel, cal, fine):
    """matrice di un titolo sul calendario: O H L C corretti, volume, chiusura e apertura non corrette."""
    d = leggi(rel, fine).reindex(cal)
    c, a = d.close.to_numpy(float), d.adjclose.to_numpy(float)
    ok = (c > 0) & (a > 0)
    f = np.where(ok, a / np.where(ok, c, 1), np.nan)
    o, h, l = (np.where(ok & (d[k].to_numpy(float) > 0), d[k].to_numpy(float) * f, np.nan) for k in ("open", "high", "low"))
    v = d.volume.to_numpy(float)
    return dict(O=o, H=h, L=l, C=np.where(ok, a, np.nan), V=np.where(ok & (v > 0), v, np.nan), cr=np.where(ok, c, np.nan),
                oraw=np.where(ok, d.open.to_numpy(float), np.nan), lraw=np.where(ok, d.low.to_numpy(float), np.nan))


def prima(x):
    out = np.full_like(x, np.nan)
    out[1:] = x[:-1]
    return out


def campi(p, solo=None):
    """le foglie di un titolo o di una matrice di titoli."""
    with np.errstate(all="ignore"):
        lC, lO = np.log(p["C"]), np.log(p["O"])
        V = p["V"]
        lV = np.log(V)
        out = dict(lC=lC, lO=lO, lV=lV, lD=lC + lV, r=lC - prima(lC), notte=lO - prima(lC), giorno=lC - lO, dv=lV - prima(lV))
        if solo is None:
            H, L, O, C = p["H"], p["L"], p["O"], p["C"]
            g = H - L
            piatto = g == 0
            ok = np.isfinite(g) & np.isfinite(O) & np.isfinite(C)
            def su(num, se_piatto):
                return np.where(ok, np.where(piatto, se_piatto, num / np.where(piatto, 1, g)), np.nan)
            out.update(lH=np.log(H), lL=np.log(L), amp=np.log(H) - np.log(L), pos=su(C - L, 0.5), ombra_su=su(H - np.maximum(O, C), 0.0),
                       ombra_giu=su(np.minimum(O, C) - L, 0.0), corpo=su(C - O, 0.0))
    return {k: m.pulisci(v) for k, v in out.items() if solo is None or k in solo}


def riempi(O, C, fine_serie=1.0):
    """O*: la prima apertura disponibile dal giorno d; dopo l'ultima barra l'ultima chiusura (x fine_serie se la serie finisce
    prima del calendario). Restituisce R[t] = O*[t+2]/O*[t+1]-1, si puo' scambiare a t+1, serie finita a t+1."""
    T, N = O.shape
    oo = pd.DataFrame(O).bfill().to_numpy()
    trad = np.zeros((T, N), bool)
    morto = np.zeros((T, N), bool)
    for i in range(N):
        v = np.flatnonzero(np.isfinite(C[:, i]))
        if len(v) == 0:
            continue
        a, b = v[0], v[-1]
        oo[:a, i] = np.nan
        ult = C[b, i] * (fine_serie if b < T - 1 else 1.0)
        oo[b + 1:, i] = ult
        coda = np.isnan(oo[a:b + 1, i])
        oo[a:b + 1, i][coda] = ult
        trad[:-1, i] = np.isfinite(O[1:, i])
        if b < T - 1:
            morto[b:, i] = True
    R = np.full((T, N), np.nan)
    with np.errstate(all="ignore"):
        R[:-2] = oo[2:] / oo[1:-1] - 1
    return np.nan_to_num(R, nan=0.0, posinf=0.0, neginf=0.0), trad, morto


def sigma60(r):
    return m.mobile(r, r, 60, m.DEV, 48, 0.0)


def mercato(cal, fine):
    out = {}
    for s in m.FONTI:
        p = prezzi({**FILE, **MERCATO}[s], cal, fine)
        if s == "VIX":
            p["V"] = np.full(len(cal), np.nan)
        for k, v in campi(p).items():
            out[(s, k)] = v
    return out


def fondi(fine=FINE):
    cal = calendario(fine)
    nomi = [s for s in FONDI if s not in TOLTI]
    P = {s: prezzi(FILE[s], cal, fine) for s in nomi}
    p = {k: np.column_stack([P[s][k] for s in nomi]) for k in P[nomi[0]]}
    io_ = campi(p)
    M = np.isfinite(io_["lC"])
    R, trad, morto = riempi(p["O"], p["C"])
    sig = sigma60(io_["r"])
    with np.errstate(all="ignore"):
        q = np.where(np.isfinite(sig) & M, 0.01 / np.maximum(sig, 0.003), 0.0)
    cost = np.array([0.0002 if s in ("SPY", "QQQ", "IWM") else 0.001 if s in PAESI and s != "EWJ" else 0.0005 for s in nomi])
    return dict(azioni=False, cal=cal, nomi=nomi, io=io_, pres=M, M=M, mercato=mercato(cal, fine), R=R, trad=trad, morto=morto,
                sig=sig, q=q.astype(float), spesa=np.tile(cost, (len(cal), 1)), prezzo=np.nan_to_num(prima(p["cr"])), O=p["O"], C=p["C"])


def blocchi_fondi(d):
    cal = d["cal"]
    y = cal.year.to_numpy()
    idx = np.arange(len(cal))
    fine11 = idx[y <= 2011][-10]
    tratti = [(1999, 2002), (2003, 2007), (2008, 2011)]
    b = [(idx[(y >= a) & (y <= z) & (idx < fine11)][0], idx[(y >= a) & (y <= z) & (idx < fine11)][-1] + 1) for a, z in tratti]
    fine15 = idx[y <= 2015][-10]
    c = idx[(y >= 2012) & (y <= 2015) & (idx < fine15)]
    return b, (c[0], c[-1] + 1)


def costruisci_azioni():
    from stock.ricerca.serie_complete import attacca_serie
    from stock.ricerca.rettifiche import correggi, ELENCO
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.dollari > 0)]
    b = b[~(b.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((b.simbolo == "IBO") & (b.data <= "2018-12-31")))]
    b = b.sort_values(["col", "data"]).reset_index(drop=True)
    sbagliati = set(pd.read_csv(ELENCO).simbolo)
    corrette = 0
    for col, x in b[b.simbolo.isin(sbagliati)].groupby("col", sort=False):
        s = x.simbolo.iloc[0]
        C = pd.DataFrame({s: x.c_a.to_numpy()}, index=pd.DatetimeIndex(x.data))
        O = pd.DataFrame({s: x.o_a.to_numpy()}, index=C.index)
        with contextlib.redirect_stdout(io.StringIO()) as f:
            C2, O2 = correggi(C, O)
        n = int(f.getvalue().rsplit(":", 1)[1])
        if n:
            corrette += n
            b.loc[x.index, "c_a"], b.loc[x.index, "o_a"] = C2[s].to_numpy(), O2[s].to_numpy()
    b["med"] = b.groupby("col").dollari.transform(lambda s: s.rolling(63, min_periods=63).median())
    cal = calendario()
    cal = cal[cal >= "2016-01-04"]
    b = b[b.data.isin(cal)]
    mesi = cal.to_series().groupby(cal.to_period("M")).max()
    u = b[b.data.isin(set(mesi)) & b.med.notna() & (b.c_r > 5)][["col", "data", "med"]].reset_index(drop=True)
    L = pd.read_parquet(D / "legame_tutte.parquet")
    L = L[L.tipo.isin(["forte", "confermato"])]
    z = attacca_serie(u[["data", "col"]], L=L)
    u["cik"] = z.cik.to_numpy()
    u = u[u.cik.notna()].copy()
    u["posto"] = u.groupby("data").med.rank(ascending=False, method="first")
    u = u[u.posto <= 300].copy()
    nomi = sorted(u.col.unique())
    b = b[b.col.isin(set(nomi))]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(index=cal, columns=nomi).to_numpy(float) for k in ("o_a", "c_a", "c_r", "dollari")}
    membro = np.zeros((len(cal), len(nomi)), bool)
    posto = np.zeros((len(cal), len(nomi)), np.int16)
    j = {c: i for i, c in enumerate(nomi)}
    per = cal.to_period("M")
    for giorno, g in u.groupby("data"):
        righe = np.flatnonzero(per == giorno.to_period("M") + 1)
        cols = [j[c] for c in g.col]
        membro[np.ix_(righe, cols)] = True
        posto[np.ix_(righe, cols)] = g.posto.to_numpy(np.int16)
    np.savez(AZ, O=T["o_a"], C=T["c_a"], cr=T["c_r"], dol=T["dollari"], membro=membro, posto=posto, cal=cal.values.astype("datetime64[D]"), nomi=np.array(nomi))
    return u, corrette


def azioni(fine=FINE, fine_serie=1.0):
    z = np.load(AZ, allow_pickle=False)
    cal = pd.DatetimeIndex(z["cal"])
    n = int((cal <= fine).sum())
    cal = cal[:n]
    membro = z["membro"][:n]
    C = z["C"][:n]
    M = membro & np.isfinite(C)
    cols = np.flatnonzero(M.any(0))
    M, C = M[:, cols], C[:, cols]
    O = z["O"][:n][:, cols]
    dol = z["dol"][:n][:, cols]
    p = dict(O=np.where(O > 0, O, np.nan), C=np.where(C > 0, C, np.nan))
    p["V"] = dol[:] / p["C"]
    io_ = campi(p, solo=("lC", "lO", "lV", "lD", "r", "notte", "giorno", "dv"))
    pres = np.isfinite(io_["lC"])
    R, trad, morto = riempi(p["O"], p["C"], fine_serie)
    posto = z["posto"][:n][:, cols]
    spesa = np.where((posto > 0) & (posto <= 100), 0.0002, 0.0005)
    return dict(azioni=True, cal=cal, nomi=z["nomi"][cols], io=io_, pres=pres, M=M, mercato=mercato(cal, str(cal[-1].date())), R=R,
                trad=trad, morto=morto, sig=sigma60(io_["r"]), q=np.ones((n, len(cols))), spesa=spesa,
                prezzo=np.nan_to_num(prima(z["cr"][:n][:, cols])))


def blocchi_azioni(d):
    """impara dal 1/7/2016 alla fine del tratto, meno le ultime 10 sedute; primo 75% in tre blocchi (ultime 10 saltate), resto conferma."""
    I = np.flatnonzero(d["cal"] >= "2016-07-01")[:-10]
    k = int(round(len(I) * 0.75))
    cresce = I[:k - 10]
    b = [(x[0], x[-1] + 1) for x in np.array_split(cresce, 3)]
    return b, (I[k], I[-1] + 1)


def controlli():
    TMP.mkdir(parents=True, exist_ok=True)
    cal = calendario()
    righe = ["fondo nato mancanti% | decennio: giorni vol0 max=min aperturaUgualeChiusuraPrima barreStorte | fuori"]
    tolti = []
    for s in FONDI:
        d = leggi(FILE[s])
        att = cal[cal >= d.index.min()]
        manca = len(att.difference(d.index)) / len(att)
        d = d.reindex(att)
        x = [f"{s} {d.index.min().date()} {100 * manca:.2f}"]
        for a, z in ((1999, 2009), (2010, 2019), (2020, 2024)):
            e = d[(d.index.year >= a) & (d.index.year <= z)]
            storte = ((e.high < e[["open", "close", "low"]].max(axis=1) * 0.999) | (e.low > e[["open", "close", "high"]].min(axis=1) * 1.001)).sum()
            x.append(f"{a}: {len(e)} {int((e.volume == 0).sum())} {int((e.high == e.low).sum())} {int((e.open == e.close.shift()).sum())} {int(storte)}")
        f = (d.adjclose / d.close).dropna()
        x.append(f"| salto fattore oltre 20% {int((np.log(f).diff().abs() > .2).sum())}, rendimento giorno oltre 30% {int((d.adjclose.pct_change(fill_method=None).abs() > .3).sum())}")
        if manca > 0.02:
            tolti.append(s)
        righe.append(" ".join(x))
    u, corrette = costruisci_azioni()
    per_mese = u.groupby("data").size()
    pochi = per_mese[per_mese < 250]
    righe.append(f"\nazioni: mesi fissati {len(per_mese)} dal {per_mese.index.min().date()}, titoli per mese min/mediana/max {per_mese.min()}/{int(per_mese.median())}/{per_mese.max()}, "
                 f"mesi sotto 250: {len(pochi)}; diversi {u.col.nunique()}; giorni rettificati {corrette}")
    righe.append("per anno: " + str(u.groupby(u.data.dt.year).col.nunique().to_dict()))
    a = azioni()
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    righe.append("10 casi a caso (mese fissato, serie, nome, chiusura grezza, mediana dollari in milioni, posto, societa):")
    z = np.load(AZ)
    j = {c: i for i, c in enumerate(z["nomi"])}
    cz = pd.DatetimeIndex(z["cal"])
    for _, x in u.sample(10, random_state=365).sort_values("data").iterrows():
        t = cz.get_loc(x.data)
        s = x.col.split("~")[0]
        righe.append(f"  {x.data.date()} {x.col} {nomi.get(s, '?')[:40]} {z['cr'][t, j[x.col]]:.2f} {x.med / 1e6:.0f} {int(x.posto)} {x.cik}")
    r = a["io"]["r"]
    forti = np.abs(r) > 0.7
    righe.append(f"giorni-titolo di un membro con rendimento oltre 70% (logaritmo): {int((forti & a['M']).sum())} su {int(a['M'].sum())}")
    righe.append(f"serie di membri finite prima del 2024-12-31: {int(a['morto'][-1].sum())}")
    righe.append("fondi da togliere (oltre 2% mancanti): " + str(tolti))
    righe.append("versione C si calcola: " + str(len(pochi) <= 3))
    (QUI / "controlli_dati.txt").write_text("\n".join(righe) + "\n")
    print("\n".join(righe[-18:]))


if __name__ == "__main__":
    controlli()
