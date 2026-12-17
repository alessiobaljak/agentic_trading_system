"""Prova 245 (DUECENTOQUARANTACINQUESIMA.md, regole 16df908): F5 senza le monete a rischio di grande mossa (probabilita' della 242 A, codice importato).
Uso: OMP_NUM_THREADS=1 python3 -m research.programma7.duecentoquarantacinquesima"""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
from research.programma7 import duecentoquarantaduesima as m242
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantacinquesima"
ID = "duecentoquarantacinquesima"
SEME = 245
GIRI = 200
QUOTA = 0.10


def applica(W: np.ndarray, rischio: np.ndarray, v: str) -> np.ndarray:
    X = W.copy()
    if v == "C":
        X[rischio] *= 0.5
        return X
    for segno in (1, -1):
        m = np.sign(W) == segno
        prima = np.abs(np.where(m, W, 0)).sum()
        taglia = rischio & m if v == "B" and segno == -1 else (rischio & m if v == "A" else np.zeros_like(m))
        if v == "B" and segno == 1:
            continue
        X[taglia] = 0.0
        dopo = np.abs(np.where(m, X, 0)).sum()
        if dopo > 0:
            X[m] *= prima / dopo
    return X


def numeri(s: pd.Series) -> dict:
    x = s.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + x)])
    return {"composto": float(eq[-1] - 1), "discesa": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe": float(ast.sharpe(pd.Series(x)))}


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = m242.commit()
    cfg = {"quota_rischio": QUOTA, "probabilita": "242 A (p = salita + discesa)", "periodo": "2023-01-02..2024-12-29", "giri_caso": GIRI}
    pan = vault.pannello_sviluppo()
    C = m242.costruisci(pan, log=lambda x: None)
    M = m242.contesto_motore(pan, C)
    Pu, Pd, _ = m242.probabilita(C, "settimana", log=lambda x: None)
    P = Pu + Pd
    ps = M["ps"]
    lun_all = ps["lunedi"] - int(pan["t0"])
    sig = ot.sigma_30(pan, lun_all)
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, lun_all), np.nan)
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    g = C["giorni"]
    dec = np.flatnonzero(((g - m242.PRIMO_GIORNO) % 7 == 0) & (g <= 20080) & (g >= m242.primi_lunedi_del_mese()[0]))
    kk = np.searchsorted(ps["lunedi"], g[dec])
    S = P.shape[1]
    def a_righe(Wk):
        W = np.zeros(P.shape)
        W[dec] = Wk
        return W
    base_k = W5[kk]
    # insieme delle monete con la probabilita' per ogni lunedi'
    elig, n_ris = [], []
    for r, k in zip(dec, kk):
        idx = np.flatnonzero(ps["U"][k] & np.isfinite(P[r]))
        elig.append(idx)
        n_ris.append(max(1, int(round(QUOTA * len(idx)))) if len(idx) else 0)
    def rischio_da(score):
        R = np.zeros((len(dec), S), bool)
        for i, idx in enumerate(elig):
            if n_ris[i]:
                R[i, idx[np.argsort(-score(i, idx), kind="stable")[:n_ris[i]]]] = True
        return R
    rischio = rischio_da(lambda i, idx: P[dec[i], idx])
    def serie(Wk):
        d, s = m242.conto_variante(M, C, a_righe(Wk), "settimana", pan)
        return d, s
    d0, f5 = serie(base_k)
    f5file = pd.read_csv(QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz", index_col=0)["netto"].reindex(f5.index)
    controllo = float((f5 - f5file).abs().max())
    out = {"F5": numeri(f5), "controllo_F5_contro_file_max_diff": controllo, "monete_a_rischio_medie": float(np.mean(n_ris)), "settimane": int(len(f5))}
    peggiori = f5.sort_values().index[:10]
    out["F5"]["somma_10_peggiori"] = float(f5.loc[peggiori].sum())
    serie_v, ex_in = {}, {}
    for v in ("A", "B", "C"):
        try:
            Wv = np.array([applica(base_k[i], rischio[i], v) for i in range(len(dec))])
            d, s = serie(Wv)
            vault.controlla_serie(s, "settimane")
            s.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
            serie_v[v] = s
            o = numeri(s)
            o["anni"] = {int(a): float(x) for a, x in ast.per_anno_composto(s).items()}
            o["spese"] = float(d["spese"].sum()); o["funding"] = float(d["funding"].sum())
            o["somma_10_peggiori_F5"] = float(s.loc[peggiori].sum())
            o["tolto_nelle_10_peggiori_F5"] = float(s.loc[peggiori].sum() - f5.loc[peggiori].sum())
            o["guadagno_sharpe"] = o["sharpe"] - out["F5"]["sharpe"]
            o["discesa_non_piu_profonda"] = bool(o["discesa"] >= out["F5"]["discesa"])
            # caso: stesso numero di monete a rischio, scelte a caso fra l'universo
            ca = []
            for j in range(GIRI):
                rng = np.random.default_rng(SEME + j)
                Rr = rischio_da(lambda i, idx: rng.random(len(idx)))
                Wr = np.array([applica(base_k[i], Rr[i], v) for i in range(len(dec))])
                ca.append(numeri(serie(Wr)[1])["sharpe"])
            ca = np.array(ca)
            o["caso"] = {"p95": float(np.percentile(ca, 95)), "media": float(ca.mean()), "quota_giri_sotto_il_vero": float((ca < o["sharpe"]).mean())}
            o["c1"] = bool(o["guadagno_sharpe"] >= 0.10 and o["discesa_non_piu_profonda"])
            o["c2"] = bool(o["sharpe"] > o["caso"]["p95"])
            out[v] = o
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            prove.registra(ID, v, cfg | {"variante": v}, "settimanale", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=cm)
    try:
        ex = ast.esame({f"245 {v}": serie_v[v] for v in serie_v}, [f"245 {v}" for v in serie_v])
        for v in serie_v:
            iv = ex["candidate"][f"245 {v}"]["in_vigore"]
            out[v]["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci")}
    except Exception as e:  # noqa: BLE001
        out["esame_errore"] = repr(e)
    for v in serie_v:
        out[v]["passa"] = bool(out[v]["c1"] and out[v]["c2"])
        prove.registra(ID, v, cfg | {"variante": v}, "settimanale", out["settimane"],
                       {k: out[v][k] for k in ("composto", "discesa", "sharpe", "guadagno_sharpe", "tolto_nelle_10_peggiori_F5")} | {"caso_p95": out[v]["caso"]["p95"], "F5_sharpe": out["F5"]["sharpe"], "esame": out[v].get("esame", {}).get("esito")},
                       "passa" if out[v]["passa"] else "non passa", note=f"c1 {out[v]['c1']} c2 {out[v]['c2']}", seme=SEME, commit=cm)
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o), ensure_ascii=False))
    print("F5", {k: round(x, 3) for k, x in out["F5"].items()}, "controllo file", round(controllo, 6))
    for v in serie_v:
        o = out[v]
        print(v, f"comp {o['composto']:+.1%} disc {o['discesa']:.1%} sharpe {o['sharpe']:.2f} (+{o['guadagno_sharpe']:.2f}) | 10 peggiori F5: {o['somma_10_peggiori_F5']:+.2f} (tolto {o['tolto_nelle_10_peggiori_F5']:+.2f}) | caso p95 {o['caso']['p95']:.2f} | passa {o['passa']} | {o.get('esame',{}).get('esito')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
