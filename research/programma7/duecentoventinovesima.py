"""Prova 229 (SE): il selettore, ogni giorno la strategia giusta per il momento.
Regole: research/programma7/DUECENTOVENTINOVESIMA.md (commit 2834f14). Solo il periodo di sviluppo (fino al 31 dicembre 2024).
Le funzioni di calcolo (`costruisci`, `scelte_*`, `serie_variante`, `caso`) servono anche a `duecentoventinovesima_chiuso.py`, che le usa senza
cambiarle sul periodo chiuso.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentoventinovesima
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentoventinovesima"
ID = "duecentoventinovesima"
SEME = 229
GIRI = 200
STORIA = 365                       # giorni in cui si tiene F5 (e finestra dei terzili)
SPESA_CAMBIO = 0.0007              # 0,05% a mercato + 0,02% di scarto, per unita' di peso spostato
SOGLIA_BTC = -0.15                 # il Bitcoin ha perso piu' del 15% nei 7 giorni -> G1 neutra (solo A)
NOMI = ("F5", "G1", "G11", "G1N")  # l'ordine e' anche lo spareggio
MISURE = ("distacco", "velocita", "dispersione", "btc_r7", "btc_r30", "btc_v7", "btc_v30", "fund_medio")
FILE = {"F5": "research/programma6/risultati_controllo_parita/settimane_F5.csv.gz",
        "G1": "research/programma7/risultati_prima/settimane_G1.csv.gz",
        "G11": "research/programma7/risultati_tredicesima/settimane_G11.csv.gz",
        "G1N": "research/programma7/risultati_ventiseiesima/settimane_G1N.csv.gz"}
SOGLIA_PARITA = 0.10               # punti, media assoluta settimanale


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (pd.Timestamp,)):
        return str(o)
    raise TypeError(type(o))


# ---------------------------------------------------------------------------------------------------------------------------------
# le quattro strategie, giorno per giorno
# ---------------------------------------------------------------------------------------------------------------------------------

def strategie(pan: dict, ore_di, log=lambda x: None) -> dict:
    """Rendimenti netti giornalieri e pesi giornalieri di F5, G1, G11 e G1N dal codice delle loro prove (importato, non modificato)."""
    from research.programma6 import cinquantaseiesima as cs, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import prima as pr, tredicesima as t13, ventiquattresima as f5n
    t0, T = int(pan["t0"]), int(pan["close"].shape[0])
    S = pan["close"].shape[1]
    giorni = np.arange(se.INIZIO, t0 + T, dtype=np.int64)
    idx = giorni - t0
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun, U = np.asarray(ps["lunedi"]), ps["U"]
    # i lunedi' della settimana in corso (non finita): l'universo come lo darebbe `pannello_settimane`
    extra = [int(g) for g in giorni if (g + 3) % 7 == 0 and g > lun.max()]
    for g in extra:
        U = np.vstack([U, te.universo_lunedi(pan, g - t0, 0, te.N_UNIVERSO)[0][None, :]])
    lun_x = np.concatenate([lun, np.array(extra, dtype=np.int64)])
    lun_i = lun_x - t0
    costo = sc.costi_moneta(pan["simboli"])
    R_all = sc.rendimenti(pan)
    F_all = np.nan_to_num(pan["funding"])

    # --- F5: i pesi del lunedi' (banda settimanale), tenuti fino alla domenica; conto come `terza.conto`, a mercato
    sig_w = ot.sigma_30(pan, lun_i)
    Wt = vq.pesi_banda(np.where(np.isfinite(sig_w), -se.funding_7(pan, lun_i), np.nan), U, sig_w)
    lr = np.log1p(np.clip(R_all, -0.999999, None))
    cum = np.vstack([np.zeros((1, S)), np.cumsum(lr, axis=0)])
    netto5, lordo5, spese5, fund5 = (np.zeros(T) for _ in range(4))
    W5 = np.zeros((T, S))
    deriva = np.zeros(S)
    for k, m in enumerate(lun_i):
        x = Wt[k]
        d = np.abs(x - deriva)
        spesa = float((d * costo).sum())
        prec = np.zeros(S)
        lord_sett = fund_sett = 0.0
        for j in range(7):
            t = int(m) + j
            if t >= T:
                break
            c = np.expm1(cum[t + 1] - cum[m])
            lordo5[t] = float(x @ (c - prec))
            prec = c
            fund5[t] = float(x @ F_all[t])
            spese5[t] = spesa if j == 0 else 0.0
            W5[t] = x
            lord_sett += lordo5[t]
            fund_sett += fund5[t]
        netto_sett = lord_sett - spesa - fund_sett
        deriva = x * (1 + (np.expm1(cum[min(int(m) + 7, T)] - cum[m]))) / (1 + netto_sett) if 1 + netto_sett > 0 else np.zeros(S)
    netto5 = lordo5 - spese5 - fund5
    # controllo: le settimane intere sommate danno il `terza.conto` di F5
    cf = te.conto(Wt[:len(lun)], ps["R"], ps["F"], costo)["netto"].to_numpy()
    somma = np.array([netto5[int(m):int(m) + 7].sum() for m in lun_i[:len(lun)]])
    err_f5 = float(np.abs(somma - cf).max())
    assert err_f5 < 1e-9, f"F5 giornaliera non somma alla settimanale: {err_f5}"
    log(f"F5 giornaliera pronta (differenza massima dal conto settimanale {err_f5:.2e})")

    # --- G1, G11, G1N: pesi giornalieri e conto a ordine limite (come prima.py e ventiseiesima.py)
    Ud = pr.universo_del_giorno(giorni, lun_x, U)
    sig = ot.sigma_30(pan, idx)
    ok = np.isfinite(sig)
    W1 = vq.pesi_banda(np.where(ok, -se.funding_7(pan, idx), np.nan), Ud, sig)
    W11 = vq.pesi_banda(np.where(ok, t13.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    beta = f5n.beta_delle_monete(pan, Ud, idx)
    WN = f5n.scala_neutra(W1, beta)[0]
    R, F = R_all[idx], F_all[idx]

    def conto_limite(Wx):
        g = te.conto(Wx, R, F, costo)
        g["spese"] = cs.spese_a_limite(Wx, R, giorni, pan["simboli"], costo, ore_di)[0]
        g["netto"] = g["lordo"] - g["spese"] - g["funding"]
        return g["netto"].to_numpy()

    N = np.zeros((len(giorni), 4))
    N[:, 0] = netto5[idx]
    for i, (nome, Wx) in enumerate((("G1", W1), ("G11", W11), ("G1N", WN)), start=1):
        N[:, i] = conto_limite(Wx)
        log(f"{nome} giornaliera pronta")
    WW = np.stack([W5[idx], W1, W11, WN])
    return {"giorni": giorni, "idx": idx, "N": N, "WW": WW, "Ud": Ud, "ps_lunedi": lun, "t0": t0}


# ---------------------------------------------------------------------------------------------------------------------------------
# le misure del mercato (dati fino a ieri)
# ---------------------------------------------------------------------------------------------------------------------------------

def _spearman(a: np.ndarray, b: np.ndarray, u: np.ndarray) -> float:
    m = u & np.isfinite(a) & np.isfinite(b)
    if m.sum() < 20:
        return np.nan
    ra, rb = rankdata(a[m]), rankdata(b[m])
    if ra.std() == 0 or rb.std() == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def misure_mercato(pan: dict, base: dict) -> np.ndarray:
    """(giorni x 8) distacco, velocita', dispersione, Bitcoin 7 e 30 giorni, volatilita' Bitcoin 7 e 30, funding medio."""
    idx, Ud = base["idx"], base["Ud"]
    Fc = np.vstack([np.zeros((1, pan["funding"].shape[1])), np.cumsum(np.nan_to_num(pan["funding"]), axis=0)])
    C = pan["close"][:, list(pan["simboli"]).index("BTCUSDT")]
    with np.errstate(all="ignore"):
        rc = np.concatenate([[np.nan], C[1:] / C[:-1] - 1])
    X = np.full((len(idx), len(MISURE)), np.nan)
    for k, i in enumerate(idx):
        u = Ud[k]
        f1 = np.round(pan["funding"][i - 1], 12)
        m7 = np.round(Fc[i] - Fc[i - 7], 12) / 7
        m7p = np.round(Fc[i - 7] - Fc[i - 14], 12) / 7
        d = _spearman(f1, m7, u)
        v = _spearman(m7, m7p, u)
        X[k, 0] = np.nan if np.isnan(d) else 1 - d
        X[k, 1] = np.nan if np.isnan(v) else 1 - v
        mm = m7[u & np.isfinite(m7)]
        if len(mm) >= 20:
            X[k, 2] = float(mm.std(ddof=1))
            X[k, 7] = float(mm.mean())
        with np.errstate(all="ignore"):
            X[k, 3] = C[i - 1] / C[i - 8] - 1
            X[k, 4] = C[i - 1] / C[i - 31] - 1
            X[k, 5] = np.nanstd(rc[i - 7:i], ddof=1) * np.sqrt(365)
            X[k, 6] = np.nanstd(rc[i - 30:i], ddof=1) * np.sqrt(365)
    return X


def proprio(N: np.ndarray, giorni_ind: int) -> np.ndarray:
    """(giorni x 4 x 2) rendimento composto di ogni strategia nei 5 e nei 20 giorni prima (NaN se mancano)."""
    T = N.shape[0]
    out = np.full((T, 4, 2), np.nan)
    for t in range(T):
        for c, n in enumerate((5, 20)):
            if t >= n:
                out[t, :, c] = np.prod(1 + N[t - n:t], axis=0) - 1
    return out


def costruisci(pan: dict, ore_di, log=lambda x: None) -> dict:
    b = strategie(pan, ore_di, log)
    N, WW = b["N"], b["WW"]
    T = N.shape[0]
    b["X"] = misure_mercato(pan, b)
    b["P"] = proprio(N, 0)
    # costo di cambio X -> Y nel giorno t: SPESA_CAMBIO * somma |peso di Y oggi - peso di X ieri|
    CC = np.zeros((T, 4, 4))
    for x in range(4):
        for y in range(4):
            if x != y:
                CC[1:, x, y] = SPESA_CAMBIO * np.abs(WW[y, 1:] - WW[x, :-1]).sum(axis=1)
    b["CC"] = CC
    return b


# ---------------------------------------------------------------------------------------------------------------------------------
# le tre varianti
# ---------------------------------------------------------------------------------------------------------------------------------

def terzili(x: np.ndarray, t: int) -> tuple:
    """I due tagli (1/3 e 2/3) dei 365 giorni prima di t (solo valori noti)."""
    w = x[t - STORIA:t]
    w = w[np.isfinite(w)]
    if len(w) < 30:
        return np.nan, np.nan
    q = np.quantile(w, [1 / 3, 2 / 3])
    return float(q[0]), float(q[1])


def scelte_A(b: dict) -> tuple:
    """(strategia tenuta in ogni giorno, regola senza l'interruttore del Bitcoin). 0 F5, 1 G1, 2 G11, 3 G1N."""
    X = b["X"]
    dist, vel, r7 = X[:, 0], X[:, 1], X[:, 3]
    T = len(dist)
    regola = np.zeros(T, dtype=int)
    tenuta = np.zeros(T, dtype=int)
    for t in range(T):
        if t < STORIA:
            continue
        regola[t] = regola[t - 1]
        qd = terzili(dist, t)
        qv = terzili(vel, t)
        if np.isfinite(dist[t]) and np.isfinite(vel[t]) and np.isfinite(qd[1]) and np.isfinite(qv[1]):
            if dist[t] > qd[1]:
                regola[t] = 2
            elif vel[t] > qv[1]:
                regola[t] = 1
            elif vel[t] < qv[0]:
                regola[t] = 0
        tenuta[t] = 3 if (np.isfinite(r7[t]) and r7[t] < SOGLIA_BTC) else regola[t]
    return tenuta, regola


def scelte_modello(b: dict, tipo: str, mult: float = 1.0) -> np.ndarray:
    """B (ridge) e C (alberi): ogni primo del mese si stima, ogni giorno si sceglie la previsione piu' alta e si cambia solo se il guadagno
    previsto sulla tenuta supera la spesa del cambio (moltiplicata per ``mult``)."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import Ridge
    giorni, N, X, P, CC = b["giorni"], b["N"], b["X"], b["P"], b["CC"]
    T = len(giorni)
    Y = N - N.mean(axis=1, keepdims=True)
    d = pd.to_datetime(giorni * 86400, unit="s")
    chiave = (d.year * 12 + d.month).to_numpy()
    tenuta = np.zeros(T, dtype=int)
    modelli, chiave_prec = None, None
    for t in range(T):
        if t < STORIA:
            continue
        tenuta[t] = tenuta[t - 1]
        if chiave[t] != chiave_prec:
            fine_tr = int(np.flatnonzero(chiave == chiave[t])[0])        # il primo giorno del mese: si stima su tutto cio' che viene prima
            modelli = []
            for i in range(4):
                A = np.hstack([X[:fine_tr], P[:fine_tr, i]])
                ok = np.isfinite(A).all(axis=1) & np.isfinite(Y[:fine_tr, i])
                A, y = A[ok], Y[:fine_tr, i][ok]
                mu, sd = A.mean(axis=0), A.std(axis=0)
                sd = np.where(sd > 1e-12, sd, 1.0)
                if tipo == "B":
                    m = Ridge(alpha=10.0)
                else:
                    m = HistGradientBoostingRegressor(max_depth=3, max_iter=200, learning_rate=0.05, random_state=SEME, early_stopping=False)
                m.fit((A - mu) / sd, y)
                modelli.append((m, mu, sd))
            chiave_prec = chiave[t]
        previsione = np.full(4, np.nan)
        for i in range(4):
            a = np.concatenate([X[t], P[t, i]])
            if np.isfinite(a).all():
                m, mu, sd = modelli[i]
                previsione[i] = float(m.predict(((a - mu) / sd)[None, :])[0])
        if np.isfinite(previsione).all():
            migliore = int(np.argmax(previsione))
            h = int(tenuta[t - 1])
            if migliore != h and previsione[migliore] - previsione[h] > mult * CC[t, h, migliore]:
                tenuta[t] = migliore
    return tenuta


def serie_variante(b: dict, tenuta: np.ndarray, mult: float = 1.0) -> tuple:
    """(rendimento netto giornaliero, spesa del cambio di ogni giorno, numero di cambi)."""
    N, CC = b["N"], b["CC"]
    T = len(tenuta)
    r = N[np.arange(T), tenuta].copy()
    sp = np.zeros(T)
    cambi = np.flatnonzero(tenuta[1:] != tenuta[:-1]) + 1
    for t in cambi:
        sp[t] = mult * CC[t, tenuta[t - 1], tenuta[t]]
    return r - sp, sp, int(len(cambi))


def caso(b: dict, p: float, mult: float, giri: int = GIRI) -> np.ndarray:
    """Scelta a caso: dal giorno STORIA in poi, ogni giorno con probabilita' ``p`` si passa a una delle altre tre a caso. (giorni x giri)."""
    N, CC = b["N"], b["CC"]
    T = N.shape[0]
    rng = np.random.default_rng(SEME)
    cur = np.zeros(giri, dtype=int)
    out = np.zeros((T, giri))
    out[:STORIA] = N[:STORIA, [0]]
    for t in range(STORIA, T):
        passa = rng.random(giri) < p
        nuova = (cur + rng.integers(1, 4, size=giri)) % 4
        nuova = np.where(passa, nuova, cur)
        sp = np.where(passa, mult * CC[t, cur, nuova], 0.0)
        out[t] = N[t, nuova] - sp
        cur = nuova
    return out


# ---------------------------------------------------------------------------------------------------------------------------------
# misure
# ---------------------------------------------------------------------------------------------------------------------------------

def settimanale(giorni: np.ndarray, x: np.ndarray) -> pd.Series | np.ndarray:
    """Le settimane intere da lunedi' a domenica (le giornaliere sommate, come `prima.per_settimana`). Il primo giorno e' un lunedi'."""
    assert (giorni[0] + 3) % 7 == 0
    nw = len(giorni) // 7
    y = np.asarray(x, float)[:7 * nw]
    s = y.reshape(nw, 7, *y.shape[1:]).sum(axis=1)
    idx = giorni[0] + 7 * np.arange(nw)
    return pd.Series(s, index=idx) if s.ndim == 1 else s


def sharpe(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def discesa(x) -> float:
    eq = np.cumprod(1 + np.asarray(x, float))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno_c(s: pd.Series) -> dict:
    anni = pd.to_datetime(s.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in ((1 + s).groupby(anni).prod() - 1).items()}


def misure_serie(s: pd.Series, ast) -> dict:
    neg = int(sum(v < 0 for v in ast.per_anno(s).values()))
    negc = int(sum(v < 0 for v in per_anno_c(s).values()))
    return {"settimane": int(len(s)), "sharpe": sharpe(s), "annuo": float(s.mean() * 52), "composto": float(np.prod(1 + s.to_numpy()) - 1),
            "discesa": discesa(s), "anni_negativi": neg, "anni_negativi_composto": negc, "per_anno_composto": per_anno_c(s)}


def parita(base: dict, vault, ast) -> dict:
    """Le settimane composte dai giorni contro le serie settimanali delle prove (solo le settimane del periodo di sviluppo)."""
    giorni, N = base["giorni"], base["N"]
    ultimo = vault.GIORNO_FINE - 6
    out = {}
    for i, n in enumerate(NOMI):
        f = RADICE / FILE[n]
        # prima si legge solo la colonna dell'indice (giorni dall'epoca) per sapere quante righe stanno nel periodo di sviluppo
        ind = pd.read_csv(f, usecols=[0]).iloc[:, 0].to_numpy()
        nr = int((ind <= ultimo).sum())
        z = pd.read_csv(f, index_col=0, nrows=nr)
        assert z.index.max() <= ultimo
        mio = settimanale(giorni, N[:, i])
        comune = mio.index.intersection(z.index)
        comune = comune[comune <= ultimo]
        d = (mio.loc[comune] - z.loc[comune, "netto"]) * 100
        out[n] = {"settimane_in_comune": int(len(comune)), "settimane_mie": int(len(mio)), "settimane_file": int(len(z)),
                  "media_assoluta_punti": float(d.abs().mean()), "massima_punti": float(d.abs().max()),
                  "differenza_media_punti": float(d.mean()), "ok": bool(d.abs().mean() <= SOGLIA_PARITA)}
    return out


def tabella_terzili(b: dict) -> pd.DataFrame:
    """Per A: rendimento medio giornaliero di ogni strategia nei giorni di ogni terzile di distacco e di velocita' (terzili sui 365 giorni prima)."""
    X, N = b["X"], b["N"]
    T = N.shape[0]
    righe = []
    for c, nome in ((0, "distacco"), (1, "velocita")):
        x = X[:, c]
        quale = np.full(T, -1)
        for t in range(STORIA, T):
            q = terzili(x, t)
            if np.isfinite(x[t]) and np.isfinite(q[0]):
                quale[t] = 0 if x[t] < q[0] else (2 if x[t] > q[1] else 1)
        for k, tz in enumerate(("basso", "medio", "alto")):
            m = quale == k
            r = {"misura": nome, "terzile": tz, "giorni": int(m.sum())}
            for i, n in enumerate(NOMI):
                r[n] = float(N[m, i].mean()) if m.any() else np.nan
            r["migliore"] = NOMI[int(np.argmax([r[n] for n in NOMI]))] if m.any() else ""
            righe.append(r)
    return pd.DataFrame(righe)


# ---------------------------------------------------------------------------------------------------------------------------------
# main (periodo di sviluppo)
# ---------------------------------------------------------------------------------------------------------------------------------

def main(log=print):
    sys.path.insert(0, str(RADICE))
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    pan = vault.pannello_sviluppo()
    ore = vault.ore_sviluppo
    try:
        b = costruisci(pan, ore, lambda x: None)
    except Exception as e:  # noqa: BLE001
        prove.registra(ID, "costruzione", {"fase": "strategie e misure"}, "giorno", 0, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
        raise
    giorni, N = b["giorni"], b["N"]
    T = len(giorni)
    log(f"giorni {T} ({giorni[0]}..{giorni[-1]}), ultimo consentito {vault.GIORNO_FINE}")
    # --- il controllo di parita'
    par = parita(b, vault, ast)
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=conv))
    ok_par = all(v["ok"] for v in par.values())
    prove.registra(ID, "parita", {"soglia_punti": SOGLIA_PARITA}, "settimana", min(v["settimane_in_comune"] for v in par.values()),
                   {k: v["media_assoluta_punti"] for k, v in par.items()}, "ok" if ok_par else "fallita", note="media assoluta in punti, settimane dei giorni contro le serie delle prove", seme=SEME, commit=cm)
    log("parita' (punti, media assoluta): " + ", ".join(f"{k} {v['media_assoluta_punti']:.4f}" for k, v in par.items()) + (" OK" if ok_par else " NON OK"))
    if not ok_par:
        log("ARRESTO: il controllo di parita' non sta entro 0,10 punti")
        return 2
    serie_giorni = pd.DataFrame(N, index=giorni, columns=list(NOMI))
    vault.controlla_serie(serie_giorni, "giorni")
    serie_giorni.rename_axis("giorno").to_csv(RIS / "giorni_strategie.csv.gz")

    # --- i confronti
    wk = {n: settimanale(giorni, N[:, i]) for i, n in enumerate(NOMI)}
    fisse_g = N.mean(axis=1)
    perfetta_g = N.max(axis=1)
    wk["quote_fisse"], wk["perfetta"] = settimanale(giorni, fisse_g), settimanale(giorni, perfetta_g)
    for s in wk.values():
        vault.controlla_serie(s, "settimane")
    mis = {k: misure_serie(s, ast) for k, s in wk.items()}
    # le stesse misure dal giorno 365 in poi (solo da mostrare)
    giorni_dopo = giorni[STORIA:]
    primo_lun = int(giorni_dopo[0] + ((7 - (giorni_dopo[0] + 3) % 7) % 7))
    k0 = int(np.flatnonzero(giorni == primo_lun)[0])
    wk_dopo = {n: settimanale(giorni[k0:], N[k0:, i]) for i, n in enumerate(NOMI)}
    wk_dopo["quote_fisse"], wk_dopo["perfetta"] = settimanale(giorni[k0:], fisse_g[k0:]), settimanale(giorni[k0:], perfetta_g[k0:])
    mis_dopo = {k: misure_serie(s, ast) for k, s in wk_dopo.items()}
    corr = pd.DataFrame(N, columns=list(NOMI)).corr()

    # --- le varianti e le sensibilita'
    res, ser_sett, ser_giorni, tenute, casi = {}, {}, {}, {}, {}
    ultimi_modelli = {}
    for v in ("A", "B", "C"):
        for tag, mult in (("", 1.0), ("_spese_doppie", 2.0)):
            idv = v + tag
            par_v = {"variante": v, "spese_cambio": SPESA_CAMBIO * mult, "giorni": T, "storia_giorni": STORIA, "esposizione": "200% (serie fisse)",
                     "alfa_ridge": 10 if v == "B" else None, "alberi": "profondita 3, 200, passo 0,05, random_state 229" if v == "C" else None}
            try:
                if v == "A":
                    tenuta, regola = scelte_A(b)
                else:
                    tenuta = scelte_modello(b, v, mult)
                r, sp, cambi = serie_variante(b, tenuta, mult)
                x = settimanale(giorni, r)
                vault.controlla_serie(x, "settimane")
                m = misure_serie(x, ast)
                m |= {"cambi": cambi, "spese_punti_anno": float(sp.sum() / (T / 365) * 100),
                      "quota_giorni": {NOMI[i]: float((tenuta == i).mean()) for i in range(4)}}
                if tag == "":
                    p = cambi / (T - STORIA)
                    rr = caso(b, p, mult)
                    sw = settimanale(giorni, rr)
                    sh_caso = np.array([sharpe(sw[:, j]) for j in range(sw.shape[1])])
                    m["caso"] = {"p_cambio_giorno": p, "p95": float(np.percentile(sh_caso, 95)), "mediana": float(np.median(sh_caso)),
                                 "percentile_scelta": float((sh_caso < m["sharpe"]).mean() * 100)}
                    res[v] = m
                    ser_sett[v], ser_giorni[v], tenute[v] = x, (r, sp), tenuta
                    casi[v] = sh_caso
                    nome_p = "caso"
                else:
                    res[v][tag[1:]] = m
                prove.registra(ID, idv, par_v, "giorno (decisione 00:00 UTC), conti a settimana", T,
                               {k: m[k] for k in ("sharpe", "annuo", "composto", "discesa", "anni_negativi", "cambi", "spese_punti_anno")},
                               "calcolata", note="variante" if tag == "" else "sensibilita' delle spese, non per scegliere", seme=SEME, commit=cm)
            except Exception as e:  # noqa: BLE001
                prove.registra(ID, idv, par_v, "giorno", T, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
                log(f"[{idv}] FALLITA {e!r}")
                raise

    # --- l'esame in vigore (mazzo di oggi, solo sviluppo)
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: x[x.index <= vault.GIORNO_FINE - 6] for k, x in serie_m.items()}
    nuove = {f"229 {v}": ser_sett[v] for v in ser_sett}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    f5, fisse = mis["F5"], mis["quote_fisse"]
    perf = mis["perfetta"]
    for v in ser_sett:
        e = ex["candidate"][f"229 {v}"]
        rr = res[v]
        rr["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        rr["esame"]["regola_di_prima_non_ufficiale"] = e["non_ufficiali"]["regola_fino_al_27_novembre"]
        rr["esame"]["gruppo"] = e["gruppo"]
        rr["punti"] = {
            "1_esame": bool(rr["esame"]["esito"] == "PROMETTENTE"),
            "2_sharpe_0.10_sopra_F5_e_quote_fisse": bool(rr["sharpe"] >= f5["sharpe"] + 0.10 and rr["sharpe"] >= fisse["sharpe"] + 0.10),
            "3_discesa_non_piu_profonda_di_F5": bool(rr["discesa"] >= f5["discesa"]),
            "4_anni_negativi_non_piu_di_F5": bool(rr["anni_negativi"] <= f5["anni_negativi"]),
            "5_sharpe_sopra_p95_del_caso": bool(rr["sharpe"] > rr["caso"]["p95"])}
        rr["passa"] = bool(all(rr["punti"].values()))
        rr["recupero_verso_perfetta"] = {
            "annuo": float((rr["annuo"] - fisse["annuo"]) / (perf["annuo"] - fisse["annuo"])),
            "sharpe": float((rr["sharpe"] - fisse["sharpe"]) / (perf["sharpe"] - fisse["sharpe"]))}
        prove.registra(ID, f"{v}_esito", {"variante": v}, "settimana", rr["settimane"],
                       {"esame": rr["esame"]["esito"], "probabilita": rr["esame"]["probabilita"], "t": rr["esame"]["t"], "punti": rr["punti"],
                        "percentile_caso": rr["caso"]["percentile_scelta"]},
                       "passa i cinque punti" if rr["passa"] else "non passa", note="giudizio sulla variante A/B/C come da regole", seme=SEME, commit=cm)

    # --- file
    for v in ser_sett:
        ser_sett[v].rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        r, sp = ser_giorni[v]
        g = pd.DataFrame({"giorno": giorni, "scelta": [NOMI[i] for i in tenute[v]], "netto": r, "spesa_cambio": sp})
        vault.controlla_serie(g.set_index("giorno"), "giorni")
        g.to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        np.savetxt(RIS / f"caso_{v}_sharpe.csv", casi[v], header="sharpe", comments="")
    terz = tabella_terzili(b)
    terz.to_csv(RIS / "terzili_A.csv", index=False)
    righe = [{"nome": k, **{c: m[c] for c in ("sharpe", "annuo", "composto", "discesa", "anni_negativi", "anni_negativi_composto")}} for k, m in mis.items()]
    for v in res:
        rr = res[v]
        righe.append({"nome": v, **{c: rr[c] for c in ("sharpe", "annuo", "composto", "discesa", "anni_negativi", "anni_negativi_composto", "cambi", "spese_punti_anno")},
                      "probabilita": rr["esame"]["probabilita"], "t_robusto": rr["esame"]["t"], "esito_esame": rr["esame"]["esito"],
                      "caso_p95": rr["caso"]["p95"], "percentile_caso": rr["caso"]["percentile_scelta"], "passa": rr["passa"]})
    pd.DataFrame(righe).to_csv(RIS / "confronti.csv", index=False)
    # discesa giornaliera dello sviluppo per il confronto del periodo chiuso (1,5 volte)
    disc_g = {"F5": discesa(N[:, 0]), "quote_fisse": discesa(fisse_g)}
    for v in res:
        disc_g[v] = discesa(ser_giorni[v][0])
    (RIS / "risultati.json").write_text(json.dumps(
        {"commit": cm, "giorni": T, "primo_giorno": int(giorni[0]), "ultimo_giorno": int(giorni[-1]), "base": mis, "base_dal_giorno_365": mis_dopo,
         "varianti": res, "correlazione": corr.to_dict(), "discesa_giornaliera_sviluppo": disc_g, "parita": par}, indent=1, default=conv))
    log("F5 sh {sharpe:.2f} dd {discesa:.3f} neg {anni_negativi} | fisse sh {s2:.2f} | perfetta sh {s3:.2f}".format(**f5, s2=fisse["sharpe"], s3=perf["sharpe"]))
    for v in res:
        rr = res[v]
        log(f"{v}: sh {rr['sharpe']:.2f} dd {rr['discesa']:.3f} neg {rr['anni_negativi']} cambi {rr['cambi']} sp {rr['spese_punti_anno']:.2f}pt/anno "
            f"{rr['esame']['esito'][:12]} p {rr['esame']['probabilita']:.2f} t {rr['esame']['t']:.2f} perc {rr['caso']['percentile_scelta']:.0f} punti {sum(rr['punti'].values())}/5")
    return 0


if __name__ == "__main__":
    sys.exit(main())
