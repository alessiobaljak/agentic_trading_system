"""Prova 230 (GT): il gestore di tutte le strategie provate, ogni settimana quelle giuste per il mercato.
Regole: research/programma7/DUECENTOTRENTESIMA.md (commit 8697d59). Solo il periodo di sviluppo (fino al 31 dicembre 2024).
Le letture delle regole che ho dovuto scegliere sono elencate in RISULTATI_DUECENTOTRENTESIMA.md ("Chiuso prima del calcolo")."""
from __future__ import annotations

import json
import sys
import traceback
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentotrentesima"
ID = "duecentotrentesima"
SEME = 230
GIRI = 200
SPESA = 0.0014                       # per unita' di |peso nuovo - peso vecchio|
SOGLIA_CORR = 0.8
NSCELTE = 5
MIN_PRIMA = 26
MIN_SETT = 150
INI = (date(2021, 1, 4) - date(1970, 1, 1)).days            # primo lunedi' del 2021 (riscaldamento)
PROVA_DA = (date(2022, 1, 3) - date(1970, 1, 1)).days       # primo lunedi' del 2022
FILE = {"F5": "research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz",
        "G1": "research/programma7/risultati_prima/settimane_G1.csv.gz",
        "G11": "research/programma7/risultati_tredicesima/settimane_G11.csv.gz",
        "G1N": "research/programma7/risultati_ventiseiesima/settimane_G1N.csv.gz"}
QUATTRO = ("F5", "G1", "G11", "G1N")
MISURE = ("btc_r4", "btc_r13", "btc_v4", "btc_v13", "alt_meno_btc4", "fund_medio", "fund_disp", "fund_vel", "ampiezza")


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def sharpe(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def discesa(x) -> float:
    eq = np.cumprod(1 + np.asarray(x, float))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


# ------------------------------------------------------------------ dati
def biblioteca(vault, ast):
    """Matrice S (settimane x strategie) dal 4 gennaio 2021 all'ultima settimana finita entro il 31 dicembre 2024."""
    ult = vault.GIORNO_FINE - 6
    lun = np.arange(INI, ult + 1, 7)
    nuove = ast.serie_nuove()
    tot = len(nuove)
    nomi, cols = [], []
    for k, x in nuove.items():
        if k in ast.BOCCIATE_DAL_REVISORE:
            continue
        x = x[(x.index >= INI) & (x.index <= ult)].astype(float)
        if x.notna().sum() < MIN_SETT:
            continue
        nomi.append(k)
        cols.append(x.reindex(lun).to_numpy())
    S = np.column_stack(cols)
    return lun, nomi, S, tot


def quattro(lun, vault):
    ult = vault.GIORNO_FINE - 6
    out = {}
    for n in QUATTRO:
        z = pd.read_csv(RADICE / FILE[n], index_col=0)
        z = z[(z.index >= INI) & (z.index <= ult)]
        assert ((z.index.to_numpy() + 3) % 7 == 0).all()
        out[n] = z["netto"].astype(float).reindex(lun).to_numpy()
    return out


def misure_mercato(vault, lun):
    """Le nove misure di ogni lunedi', solo con dati fino alla domenica prima (e l'apertura del lunedi')."""
    from research.programma6 import sesta as se, terza as te
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    pos = {int(m): i for i, m in enumerate(ps["lunedi"])}
    O, C = pan["open"], pan["close"]
    t0 = int(pan["t0"])
    b = pan["simboli"].index("BTCUSDT")
    ap = O[:, b]
    rg = ap[1:] / ap[:-1] - 1                                # rg[d] = rendimento del giorno d (apertura -> apertura dopo)
    Fc = np.vstack([np.zeros((1, pan["funding"].shape[1])), np.cumsum(pan["funding"], axis=0)])
    assert np.isfinite(pan["funding"]).all()
    M = np.full((len(lun), len(MISURE)), np.nan)
    for w, m in enumerate(lun):
        i = int(m) - t0
        U = ps["U"][pos[int(m)]].copy()
        r4 = ap[i] / ap[i - 28] - 1
        r13 = ap[i] / ap[i - 91] - 1
        v4 = np.std(rg[i - 28:i], ddof=1) * np.sqrt(365)
        v13 = np.std(rg[i - 91:i], ddof=1) * np.sqrt(365)
        Ua = U.copy()
        Ua[b] = False
        ra = O[i, Ua] / O[i - 28, Ua] - 1
        alt = np.nanmean(ra[np.isfinite(ra)]) - r4
        f7 = np.round(Fc[i] - Fc[i - 7], 12) / 7
        fp = np.round(Fc[i - 7] - Fc[i - 14], 12) / 7
        fu, fpu = f7[U], fp[U]
        vel = 1 - pd.Series(fu).rank().corr(pd.Series(fpu).rank())
        c50 = C[i - 50:i][:, U]
        okc = np.isfinite(c50).all(axis=0)
        amp = float((C[i - 1, U][okc] > c50[:, okc].mean(axis=0)).mean())
        M[w] = (r4, r13, v4, v13, alt, fu.mean(), fu.std(ddof=1), vel, amp)
    assert np.isfinite(M).all(), "misure del mercato con valori mancanti"
    # rendimento settimanale del Bitcoin (solo per le correlazioni delle caratteristiche di B): apertura lunedi' -> apertura lunedi' dopo
    btcw = np.array([ap[int(m) - t0 + 7] / ap[int(m) - t0] - 1 for m in lun])
    return M, btcw


# ------------------------------------------------------------------ scelta
def eleggibili(S):
    fin = np.isfinite(S)
    prima = np.vstack([np.zeros((1, S.shape[1])), np.cumsum(fin, axis=0)])[:-1]     # valori nelle settimane prima
    return fin & (prima >= MIN_PRIMA)


class Corr:
    def __init__(self, S):
        self.S, self.c = S, {}

    def __call__(self, w):
        if w not in self.c:
            self.c[w] = pd.DataFrame(self.S[w - 52:w]).corr().to_numpy()
        return self.c[w]


def prendi(ordine, C, F5):
    """Le prime 5 della lista saltando chi ha correlazione sopra 0,8 con una gia' scelta; il resto a F5. Restituisce il vettore dei pesi."""
    K = C.shape[0]
    sc = []
    for k in ordine:
        if len(sc) == NSCELTE:
            break
        if sc:
            cc = C[k, sc]
            if np.any(cc[np.isfinite(cc)] > SOGLIA_CORR):
                continue
        sc.append(int(k))
    w = np.zeros(K + 1)
    for k in sc:
        w[k] += 1 / NSCELTE
    w[K] += (NSCELTE - len(sc)) / NSCELTE
    return w


def a_mercato_simile(S, E, M, w, C):
    mu, sd = M[:w].mean(axis=0), M[:w].std(axis=0, ddof=1)
    Z = (M[:w] - mu) / sd
    d = np.sqrt(((Z - (M[w] - mu) / sd) ** 2).sum(axis=1))
    vic = np.argsort(d, kind="stable")[:52]
    with np.errstate(all="ignore"):
        sc = np.nanmean(np.where(np.isfinite(S[vic]), S[vic], np.nan), axis=0)
    cand = np.flatnonzero(E[w] & np.isfinite(sc) & (sc > 0))
    cand = cand[np.argsort(-sc[cand], kind="stable")]
    return prendi(cand, C, None)


def caratteristiche(S, M, btcw, f5, w):
    """Per ogni strategia le sette caratteristiche (della strategia) alla settimana w, con i dati delle settimane finite prima."""
    K = S.shape[1]
    out = np.full((K, 6), np.nan)
    for j, n in enumerate((4, 13, 26)):
        blocco = S[w - n:w]
        ok = np.isfinite(blocco).all(axis=0)
        out[ok, j] = np.prod(1 + blocco[:, ok], axis=0) - 1
    b26 = S[w - 26:w]
    ok = np.isfinite(b26).all(axis=0)
    out[ok, 3] = b26[:, ok].std(axis=0, ddof=1) * np.sqrt(52)
    for kk, ref in ((4, btcw[w - 26:w]), (5, f5[w - 26:w])):
        x = b26[:, ok]
        xc = x - x.mean(axis=0)
        rc = ref - ref.mean()
        den = np.sqrt((xc ** 2).sum(axis=0) * (rc ** 2).sum())
        out[ok, kk] = (xc * rc[:, None]).sum(axis=0) / den
    return out


def b_alberi(S, E, M, btcw, f5, lun, C, ini_w, fine_w):
    from sklearn.ensemble import HistGradientBoostingRegressor
    K = S.shape[1]
    X_w = {}
    for w in range(26, fine_w + 1):
        X_w[w] = caratteristiche(S, M, btcw, f5, w)
    med = np.full(len(lun), np.nan)
    for w in range(len(lun)):
        v = S[w][E[w]]
        if len(v):
            med[w] = np.median(v)

    def righe(w):
        k = np.flatnonzero(E[w])
        return np.hstack([np.repeat(M[w][None, :], len(k), axis=0), X_w[w][k]]), k

    pesi = np.zeros((fine_w + 1, K + 1))
    modello, tr_w = None, None
    info = []
    for w in range(ini_w, fine_w + 1):
        d = date(1970, 1, 1).toordinal() + int(lun[w])
        dd = date.fromordinal(d)
        if dd.month in (1, 4, 7, 10) and dd.day <= 7 or modello is None:
            Xs, ys = [], []
            for s in range(26, w):                       # settimane finite prima di oggi (la settimana s e' finita se s <= w - 1)
                X, k = righe(s)
                y = S[s, k] - med[s]
                ok = np.isfinite(y)
                Xs.append(X[ok]); ys.append(y[ok])
            Xt, yt = np.vstack(Xs), np.concatenate(ys)
            modello = HistGradientBoostingRegressor(max_depth=3, max_iter=300, learning_rate=0.05, random_state=SEME, early_stopping=False)
            modello.fit(Xt, yt)
            info.append({"lunedi": int(lun[w]), "righe": int(len(yt))})
        X, k = righe(w)
        p = modello.predict(X)
        ordine = k[np.argsort(-p, kind="stable")]
        pesi[w] = prendi(ordine, C(w), None)
    return pesi, info


def cap_norm(x, tetto=0.20):
    x = x / x.sum()
    for _ in range(200):
        sopra = x > tetto + 1e-15
        if not sopra.any():
            break
        eccesso = (x[sopra] - tetto).sum()
        x[sopra] = tetto
        sotto = (~sopra) & (x > 0)
        x[sotto] += eccesso * x[sotto] / x[sotto].sum()
    return x


def c_hedge(S, E, ini_w, fine_w):
    K = S.shape[1]
    pesi = np.zeros((fine_w + 1, K + 1))
    st = None
    for w in range(fine_w + 1):
        el = E[w]
        if not el.any():
            continue
        if st is None:
            st = np.where(el, 1.0, 0.0)
            st = st / st.sum()
        else:
            att = st > 0
            r = S[w - 1]
            mult = np.where(att & np.isfinite(r), np.exp(10 * np.where(np.isfinite(r), r, 0.0)), 1.0)
            nuovo = np.where(att, st * mult, 0.0)
            nuovo = nuovo / nuovo.sum()
            nuovo = np.where(att & el, nuovo, 0.0)           # chi esce dalle disponibili cade
            nuovo = nuovo / nuovo.sum()
            entra = el & ~att
            medio = nuovo[nuovo > 0].mean()
            nuovo = np.where(entra, medio, nuovo)
            st = cap_norm(nuovo / nuovo.sum())
        if w >= ini_w:
            pesi[w, :K] = st
    return pesi


def costo(pesi, ini_w, fine_w, K):
    """Spese del cambio per ogni settimana da ini_w: 0,14% x somma |peso nuovo - peso vecchio| (prima: tutto in F5)."""
    vecchio = np.zeros(K + 1)
    vecchio[K] = 1.0
    c = np.zeros(fine_w + 1)
    for w in range(ini_w, fine_w + 1):
        c[w] = SPESA * np.abs(pesi[w] - vecchio).sum()
        vecchio = pesi[w]
    return c


def rend_lordo(pesi, S, f5):
    K = S.shape[1]
    return np.nansum(np.where(pesi[:, :K] > 0, pesi[:, :K] * S[:len(pesi)], 0.0), axis=1) + pesi[:, K] * f5[:len(pesi)]


def main(log=print):
    sys.path.insert(0, str(RADICE))
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    lun, nomi, S, tot = biblioteca(vault, ast)
    K = S.shape[1]
    q = quattro(lun, vault)
    f5 = q["F5"]
    assert np.isfinite(f5).all()
    ini_w = int((PROVA_DA - INI) // 7)
    fine_w = len(lun) - 1
    n = fine_w - ini_w + 1
    idx = lun[ini_w:]
    E = eleggibili(S)
    log(f"biblioteca {K} strategie (su {tot} serie, meno le bocciate); settimane {len(lun)}; prova {n} settimane dal {int(idx[0])} al {int(idx[-1])}")
    anni = pd.to_datetime(idx * 86400, unit="s").year.to_numpy()

    def neg_anni(x):
        return int(sum(v < 0 for v in ast.per_anno(pd.Series(np.asarray(x), index=idx)).values()))

    def per_anno_c(x):
        return {int(a): float(v) for a, v in ((1 + pd.Series(np.asarray(x), index=idx)).groupby(anni).prod() - 1).items()}

    def mis(x, extra=None):
        x = np.asarray(x, float)
        m = {"sharpe": sharpe(x), "annuo": float(x.mean() * 52), "composto": float(np.prod(1 + x) - 1), "discesa": discesa(x),
             "anni_negativi": neg_anni(x), "per_anno_composto": per_anno_c(x)}
        return {**m, **(extra or {})}

    # ---- confronti fissi
    base = {"F5": f5[ini_w:], "quote_fisse": np.mean([q[k][ini_w:] for k in QUATTRO], axis=0)}
    for k in QUATTRO[1:]:
        base[k] = q[k][ini_w:]
    ok4 = np.isfinite(np.column_stack([q[k][ini_w:] for k in QUATTRO])).all()
    assert ok4, "una delle quattro ha settimane mancanti nella prova"
    misure_base = {k: mis(v) for k, v in base.items()}

    M, btcw = misure_mercato(vault, lun)
    C = Corr(S)
    pesi, res, ser, par_varianti = {}, {}, {}, {}
    info_b = []
    for v in ("A", "B", "C"):
        par = {"variante": v, "biblioteca": K, "settimane": n, "spesa": SPESA, "corr_max": SOGLIA_CORR, "scelte": NSCELTE, "prova_da": int(idx[0])}
        par_varianti[v] = par
        try:
            if v == "A":
                P = np.zeros((fine_w + 1, K + 1))
                for w in range(ini_w, fine_w + 1):
                    P[w] = a_mercato_simile(S, E, M, w, C(w))
            elif v == "B":
                P, info_b = b_alberi(S, E, M, btcw, f5, lun, C, ini_w, fine_w)
            else:
                P = c_hedge(S, E, ini_w, fine_w)
                P[ini_w:, K] = 0.0
            # ogni riga dei pesi deve sommare a 1
            assert np.allclose(P[ini_w:].sum(axis=1), 1.0), "pesi che non sommano a 1"
            lordo = rend_lordo(P, S, f5)[ini_w:]
            cst = costo(P, ini_w, fine_w, K)[ini_w:]
            r = lordo - cst
            x = pd.Series(r, index=idx)
            vault.controlla_serie(x, "settimane")
            pesi[v] = P[ini_w:]
            ser[v] = x
            tr = np.abs(np.diff(np.vstack([np.eye(K + 1)[K], P[ini_w:]]), axis=0)).sum(axis=1)
            m = mis(r, {"spese_punti_anno": float(cst.sum() / n * 52 * 100), "ricambio_medio_settimana": float(tr.mean()),
                        "lordo_annuo": float(lordo.mean() * 52)})
            m_dop = mis(lordo - 2 * cst)
            res[v] = {**m, "spese_doppie": m_dop}
            prove.registra(ID, v, par, "settimana", n, m, "calcolata", note="variante", seme=SEME, commit=cm)
            prove.registra(ID, v + "_spese_doppie", {**par, "spesa": 2 * SPESA}, "settimana", n, m_dop, "calcolata",
                           note="sensibilita' delle spese, non per scegliere", seme=SEME, commit=cm)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, v, par, "settimana", n, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{v}] FALLITA {e!r}")
            raise

    # ---- confronti: tutte a pesi uguali, scelta a caso (200 giri), scelta perfetta
    try:
        Pu = np.zeros((fine_w + 1, K + 1))
        Pt = np.zeros((fine_w + 1, K + 1))
        for w in range(ini_w, fine_w + 1):
            k = np.flatnonzero(E[w])
            Pu[w, k] = 1 / len(k)
            top = k[np.argsort(-S[w, k], kind="stable")[:NSCELTE]]
            Pt[w, top] = 1 / NSCELTE
        lu = rend_lordo(Pu, S, f5)[ini_w:]
        cu = costo(Pu, ini_w, fine_w, K)[ini_w:]
        lt = rend_lordo(Pt, S, f5)[ini_w:]
        ct = costo(Pt, ini_w, fine_w, K)[ini_w:]
        misure_base["tutte_pesi_uguali"] = mis(lu - cu, {"lordo": mis(lu)})
        misure_base["scelta_perfetta_tetto"] = mis(lt, {"netto_spese": mis(lt - ct)})
        for nome in ("tutte_pesi_uguali", "scelta_perfetta_tetto"):
            prove.registra(ID, nome, {"confronto": nome, "settimane": n}, "settimana", n, {k: v for k, v in misure_base[nome].items() if k != "per_anno_composto"},
                           "calcolata", note="confronto", seme=SEME, commit=cm)
        rng = np.random.default_rng(SEME)
        sh_caso = np.zeros(GIRI)
        for g in range(GIRI):
            P = np.zeros((fine_w + 1, K + 1))
            for w in range(ini_w, fine_w + 1):
                k = np.flatnonzero(E[w])
                P[w] = prendi(rng.permutation(k), C(w), None)
            r = rend_lordo(P, S, f5)[ini_w:] - costo(P, ini_w, fine_w, K)[ini_w:]
            sh_caso[g] = sharpe(r)
        caso = {"p95": float(np.percentile(sh_caso, 95)), "mediana": float(np.median(sh_caso)), "media": float(sh_caso.mean())}
        prove.registra(ID, "caso", {"giri": GIRI, "settimane": n}, "settimana", n, caso, "calcolata", note="scelta a caso, stesso filtro e spese", seme=SEME, commit=cm)
        np.savetxt(RIS / "caso_sharpe.csv", sh_caso, header="sharpe", comments="")
    except Exception as e:  # noqa: BLE001
        prove.registra(ID, "confronti", {"settimane": n}, "settimana", n, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
        log(f"[confronti] FALLITI {e!r}")
        raise

    # ---- esame in vigore (mazzo di oggi, solo sviluppo)
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: x[x.index <= vault.GIORNO_FINE - 6] for k, x in serie_m.items()}
    nuove = {f"230 {v}": ser[v] for v in ser}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    for v in ser:
        e = ex["candidate"][f"230 {v}"]
        rr = res[v]
        rr["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        rr["esame"]["regola_di_prima_non_ufficiale"] = e["non_ufficiali"]["regola_fino_al_27_novembre"]
        rr["caso"] = {**caso, "percentile_scelta": float((sh_caso < rr["sharpe"]).mean() * 100)}
        F5m, QFm = misure_base["F5"], misure_base["quote_fisse"]
        rr["punti"] = {
            "1_esame": bool(rr["esame"]["esito"] == "PROMETTENTE"),
            "2_sharpe_0.10_sopra_F5_e_quote_fisse": bool(rr["sharpe"] >= F5m["sharpe"] + 0.10 and rr["sharpe"] >= QFm["sharpe"] + 0.10),
            "3_discesa_non_piu_profonda_di_F5": bool(rr["discesa"] >= F5m["discesa"]),
            "4_anni_negativi_non_piu_di_F5": bool(rr["anni_negativi"] <= F5m["anni_negativi"]),
            "5_sharpe_sopra_p95_del_caso": bool(rr["sharpe"] > caso["p95"])}
        rr["passa"] = bool(all(rr["punti"].values()))
        # quanto della distanza fra le quattro a quote fisse e la scelta perfetta si recupera
        perf = misure_base["scelta_perfetta_tetto"]
        rr["distanza_recuperata"] = {"su_rendimento_annuo": float((rr["annuo"] - QFm["annuo"]) / (perf["annuo"] - QFm["annuo"])),
                                     "su_sharpe": float((rr["sharpe"] - QFm["sharpe"]) / (perf["sharpe"] - QFm["sharpe"]))}
        prove.registra(ID, f"{v}_esito", {"variante": v}, "settimana", n, {"punti": rr["punti"], "passa": rr["passa"], "esame": rr["esame"]["esito"],
                       "probabilita": rr["esame"]["probabilita"], "t": rr["esame"]["t"], "percentile_caso": rr["caso"]["percentile_scelta"]},
                       "passa" if rr["passa"] else "non passa", note="esame e cinque punti", seme=SEME, commit=cm)

    # ---- descrittivo
    t3 = lambda x: np.quantile(x, [1 / 3, 2 / 3])
    Mi = M[ini_w:]
    reg = {}
    q13, qf = t3(Mi[:, 1]), t3(Mi[:, 5])
    gruppi = {"btc_discesa": Mi[:, 1] <= q13[0], "btc_fermo": (Mi[:, 1] > q13[0]) & (Mi[:, 1] < q13[1]), "btc_salita": Mi[:, 1] >= q13[1],
              "funding_basso": Mi[:, 5] <= qf[0], "funding_medio": (Mi[:, 5] > qf[0]) & (Mi[:, 5] < qf[1]), "funding_alto": Mi[:, 5] >= qf[1]}
    for v in ("A", "B"):
        d = ser[v].to_numpy() - base["F5"]
        reg[v] = {g: {"settimane": int(m.sum()), "media_meno_F5_settimana": float(d[m].mean()), "quota_settimane_meglio_di_F5": float((d[m] > 0).mean()),
                      "media_variante": float(ser[v].to_numpy()[m].mean()), "media_F5": float(base["F5"][m].mean())} for g, m in gruppi.items()}
    scelte = {}
    for v in ser:
        P = pesi[v][:, :K]
        ordine = np.argsort(-(P > 0).mean(axis=0), kind="stable")[:20] if v != "C" else np.argsort(-P.mean(axis=0), kind="stable")[:20]
        scelte[v] = {"prime_20": [{"strategia": nomi[k], "quota_settimane": float((P[:, k] > 0).mean()), "peso_medio": float(P[:, k].mean())} for k in ordine],
                     "strategie_diverse": int((P > 0).any(axis=0).sum()), "con_peso_mai_sopra_5pc": int((P > 0.05).any(axis=0).sum()),
                     "quota_F5_riempimento": float(pesi[v][:, K].mean())}
        res[v]["per_anno_composto"] = per_anno_c(ser[v].to_numpy())
    # ---- salvataggi
    for v in ser:
        vault.controlla_serie(ser[v], "settimane")
        ser[v].to_frame("netto").to_csv(RIS / f"settimane_{v}.csv.gz")
    righe = [{"nome": k, **{c: m[c] for c in ("sharpe", "annuo", "composto", "discesa", "anni_negativi")}} for k, m in misure_base.items()]
    for v in ser:
        rr = res[v]
        righe.append({"nome": v, **{c: rr[c] for c in ("sharpe", "annuo", "composto", "discesa", "anni_negativi", "spese_punti_anno", "ricambio_medio_settimana")},
                      "sharpe_spese_doppie": rr["spese_doppie"]["sharpe"], "probabilita": rr["esame"]["probabilita"], "t_robusto": rr["esame"]["t"],
                      "esito_esame": rr["esame"]["esito"], "caso_p95": caso["p95"], "percentile_caso": rr["caso"]["percentile_scelta"],
                      "distanza_recuperata_annuo": rr["distanza_recuperata"]["su_rendimento_annuo"], "passa": rr["passa"]})
    pd.DataFrame(righe).to_csv(RIS / "confronti.csv", index=False)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "biblioteca": K, "serie_totali": tot, "nomi": nomi, "settimane": n, "primo_lunedi": int(idx[0]),
                                                    "ultimo_lunedi": int(idx[-1]), "base": misure_base, "varianti": res, "scelte": scelte,
                                                    "regimi": reg, "soglie_regimi": {"btc_r13_terzili": q13, "fund_medio_terzili": qf},
                                                    "addestramenti_B": info_b, "caso": caso},
                                                   indent=1, default=conv))
    F5m = misure_base["F5"]
    log("F5 sh {:.2f} dd {:.3f} neg {} | fisse sh {:.2f} | tutte uguali sh {:.2f} | perfetta sh {:.2f}".format(
        F5m["sharpe"], F5m["discesa"], F5m["anni_negativi"], misure_base["quote_fisse"]["sharpe"], misure_base["tutte_pesi_uguali"]["sharpe"],
        misure_base["scelta_perfetta_tetto"]["sharpe"]))
    log(f"caso: p95 {caso['p95']:.2f} mediana {caso['mediana']:.2f}")
    for v in ser:
        rr = res[v]
        log(f"{v}: sh {rr['sharpe']:.2f} dd {rr['discesa']:.3f} neg {rr['anni_negativi']} sp {rr['spese_punti_anno']:.2f}pt/anno ric {rr['ricambio_medio_settimana']:.2f} "
            f"esame {rr['esame']['esito']} p {rr['esame']['probabilita']:.2f} t {rr['esame']['t']:.2f} perc {rr['caso']['percentile_scelta']:.0f} "
            f"punti {sum(rr['punti'].values())}/5")


if __name__ == "__main__":
    main()
