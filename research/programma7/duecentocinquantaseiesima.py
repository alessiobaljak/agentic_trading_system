"""Prova 256 (RP): la parita' di rischio fra le strategie in corso. Regole: DUECENTOCINQUANTASEIESIMA.md (commit 8216417).
Sviluppo 2021-2024; il 2025-2026 solo se una variante passa. Uso: python3 -m research.programma7.duecentocinquantaseiesima"""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

from research.programma6 import asticella as ast
from research.programma7 import duecentoventottesima as p228
from research.programma7.duecentoventiquattresima import sharpe, disc, comp, CONF0
from research.programma7.duecentotrentanovesima import miscela
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantaseiesima"
ID = "duecentocinquantaseiesima"
SEME = 256
GIRI = 200
SPESA = 0.0014
NOMI = p228.NOMI
VOL_N, COV_N = 26, 52
# come scritto nelle regole di 256: F5 dalle parita' corrette (la 228 usava risultati_ventiquattresima)
p228.FILE = {**p228.FILE, "F5": "research/programma6/risultati_controllo_parita/settimane_F5.csv.gz"}


def pesi_A(W: np.ndarray) -> np.ndarray:
    v = W.std(axis=0, ddof=1)
    w = 1 / v
    return w / w.sum()


def pesi_B(W: np.ndarray) -> np.ndarray:
    lw = LedoitWolf().fit(W)
    S = lw.covariance_
    n = S.shape[0]
    w0 = 1 / np.sqrt(np.diag(S))
    w0 /= w0.sum()

    def f(w):
        c = w * (S @ w)
        return float(((c / c.sum() - 1 / n) ** 2).sum()) * 1e4

    r = minimize(f, w0, method="SLSQP", bounds=[(1e-6, 1)] * n, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
                 options={"ftol": 1e-14, "maxiter": 500})
    assert r.success, r.message
    w = np.clip(r.x, 0, None)
    return w / w.sum(), lw.shrinkage_


def serie_pesi(R: np.ndarray, kind: str):
    n, m = R.shape
    P = np.full((n, m), 1 / m)
    ridu = []
    for k in range(n):
        if kind == "A" and k >= VOL_N:
            P[k] = pesi_A(R[k - VOL_N:k])
        elif kind == "B" and k >= COV_N:
            P[k], s = pesi_B(R[k - COV_N:k])
            ridu.append(s)
    return P, ridu


def rend(R, P, spesa=SPESA):
    r = (R * P).sum(axis=1)
    sp = np.zeros(len(R))
    sp[1:] = spesa * np.abs(P[1:] - P[:-1]).sum(axis=1)
    return r - sp, sp


def per_anno(x, idx):
    anni = pd.to_datetime(idx.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in ((1 + pd.Series(np.asarray(x), index=idx)).groupby(anni).prod() - 1).items()}


def misure(x, idx):
    pa = per_anno(x, idx)
    return {"sharpe": sharpe(x), "composto": comp(x), "discesa": disc(x), "annuo": float(np.mean(x) * 52),
            "anni_negativi_composto": int(sum(v < 0 for v in pa.values())),
            "anni_negativi_media": int(sum(v < 0 for v in ast.per_anno(pd.Series(np.asarray(x), index=idx)).values())), "per_anno_composto": pa}


def carica_conf():
    s = {}
    for n in NOMI:
        z = pd.read_csv(p228.RADICE / p228.FILE[n], index_col=0)["netto"].astype(float)
        s[n] = z
    df = pd.DataFrame(s).dropna()
    assert (np.diff(df.index.to_numpy()) == 7).all()
    return df


def main(log=print):
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    df = p228.carica(vault)
    R, idx, n = df[list(NOMI)].to_numpy(), df.index, len(df)
    log(f"settimane {n}, lunedi' {idx[0]}..{idx[-1]}")
    eq4, f5, mezzo = R.mean(axis=1), R[:, 0], 0.5 * R[:, 0] + 0.5 * R[:, 2]
    base = {"F5": misure(f5, idx), "quote_uguali_4": misure(eq4, idx), "F5_G11_meta": misure(mezzo, idx)}
    out = {"commit": cm, "settimane": n, "base": base, "varianti": {}, "correlazione": pd.DataFrame(R, columns=NOMI).corr().to_dict()}
    serie, pesi, P_all = {}, {}, {}
    for v in ("A", "B"):
        par = {"vol_settimane": VOL_N, "cov_settimane": COV_N, "spesa": SPESA, "esposizione": "200% (serie fisse)", "settimane": n}
        try:
            P, ridu = serie_pesi(R, v)
            r, sp = rend(R, P)
            x = pd.Series(r, index=idx)
            vault.controlla_serie(x, "settimane")
            m = misure(r, idx)
            m["spese_punti_anno"] = float(sp.sum() * 100 / n * 52)
            m["pesi_medi"] = dict(zip(NOMI, P.mean(axis=0).round(4).tolist()))
            m["pesi_min_max"] = {k: [float(P[:, i].min()), float(P[:, i].max())] for i, k in enumerate(NOMI)}
            if ridu:
                m["riduzione_media"] = float(np.mean(ridu))
            # il caso
            rng = np.random.default_rng(SEME)
            primo = VOL_N if v == "A" else COV_N
            sh = []
            for _ in range(GIRI):
                Pc = np.full((n, 4), 0.25)
                Pc[primo:] = rng.dirichlet(np.ones(4), size=n - primo)
                sh.append(sharpe(rend(R, Pc)[0]))
            sh = np.array(sh)
            m["caso"] = {"p95": float(np.percentile(sh, 95)), "mediana": float(np.median(sh)), "percentile_vero": float((sh < m["sharpe"]).mean() * 100)}
            serie[v], P_all[v] = x, P
            np.savetxt(RIS / f"caso_{v}_sharpe.csv", sh, header="sharpe", comments="")
            out["varianti"][v] = m
            prove.registra(ID, v, par, "settimana", n, {k: m[k] for k in ("sharpe", "composto", "discesa", "anni_negativi_composto", "spese_punti_anno")},
                           "calcolata", note="variante", seme=SEME, commit=cm)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, v, par, "settimana", n, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            raise
    for v in serie:
        serie[v].rename("netto").to_frame().to_csv(RIS / f"miscela_{v}.csv.gz")
    # esame in vigore, solo da mostrare
    ex = None
    try:
        serie_m, soli = ast.mazzo(None)
        serie_m = {k: x[x.index <= vault.GIORNO_FINE - 6] for k, x in serie_m.items()}
        nuove = {f"256 {v}": serie[v] for v in serie}
        ex = ast.esame(nuove, {k: None for k in nuove}, base=(serie_m, soli))
        for v in serie:
            e = ex["candidate"][f"256 {v}"]
            out["varianti"][v]["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo")}
    except Exception as e:  # noqa: BLE001
        out["esame_errore"] = repr(e)
        log(f"esame: {e!r}")
    for v in serie:
        m = out["varianti"][v]
        m["punti"] = {"1_sharpe_0.10_sopra_quote_uguali_e_F5": bool(m["sharpe"] >= base["quote_uguali_4"]["sharpe"] + 0.10 and m["sharpe"] >= base["F5"]["sharpe"] + 0.10),
                      "2_discesa_non_piu_profonda_quote_uguali": bool(m["discesa"] >= base["quote_uguali_4"]["discesa"]),
                      "3_nessun_anno_negativo": bool(m["anni_negativi_composto"] == 0 and m["anni_negativi_media"] == 0),
                      "4_sopra_p95_caso": bool(m["sharpe"] > m["caso"]["p95"])}
        m["passa"] = all(m["punti"].values())
        # conferma 2025-2026 solo se passa
        if m["passa"]:
            dc = carica_conf()
            Rc = dc[list(NOMI)].to_numpy()
            Pc, _ = serie_pesi(Rc, v)
            rc = rend(Rc, Pc)[0]
            sel = dc.index >= CONF0
            ic = dc.index[sel]
            eqc, f5c = Rc.mean(axis=1)[sel], Rc[sel, 0]
            m["conferma"] = {"settimane": int(sel.sum()), "variante": misure(rc[sel], ic), "quote_uguali": misure(eqc, ic), "F5": misure(f5c, ic)}
    pd.DataFrame([{"nome": k, **{c: b[c] for c in ("sharpe", "composto", "discesa", "anni_negativi_composto", "anni_negativi_media")}} for k, b in base.items()] +
                 [{"nome": v, **{c: out["varianti"][v][c] for c in ("sharpe", "composto", "discesa", "anni_negativi_composto", "anni_negativi_media", "spese_punti_anno")},
                   "p95_caso": out["varianti"][v]["caso"]["p95"], "passa": out["varianti"][v]["passa"]} for v in serie]).to_csv(RIS / "confronti.csv", index=False)
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for k, b in base.items():
        log(f"{k}: sh {b['sharpe']:.2f} comp {b['composto']:.2f} dd {b['discesa']:.3f} neg {b['anni_negativi_composto']}")
    for v in serie:
        m = out["varianti"][v]
        log(f"{v}: sh {m['sharpe']:.2f} comp {m['composto']:.2f} dd {m['discesa']:.3f} neg {m['anni_negativi_composto']}/{m['anni_negativi_media']} sp {m['spese_punti_anno']:.2f} "
            f"p95 {m['caso']['p95']:.2f} perc {m['caso']['percentile_vero']:.0f} punti {list(m['punti'].values())} passa {m['passa']} esame {m.get('esame', {}).get('esito')}")
        log(f"   pesi medi {m['pesi_medi']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
