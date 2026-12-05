"""Prova 173 (G1_VOL_BERSAGLIO.md, regole scritte il 5 dicembre 2026 alle 01:50): G1 con la volatilita' a bersaglio.
W_variante = m(D) * W di G1, m = clip(arrotondato a 0,1 (bersaglio / volatilita' dei 20 giorni prima), 0,3, 1).

Uso (dalla radice del repo):  python3 -m research.programma7.g1_vol_bersaglio
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_g1_vol_bersaglio"
SEME = 173
FINESTRA = 20
VARIANTI = {"A": 0.25, "B": 0.20}


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def nw_t(d: np.ndarray, lag: int = 7) -> float:
    n = len(d)
    e = d - d.mean()
    s = e @ e / n
    for l in range(1, lag + 1):
        s += 2 * (1 - l / (lag + 1)) * (e[l:] @ e[:-l] / n)
    return float(d.mean() / math.sqrt(s / n))


def t_semplice(d: np.ndarray) -> float:
    return float(d.mean() / (d.std(ddof=1) / math.sqrt(len(d))))


def numeri_giorni(x: np.ndarray, giorni: np.ndarray) -> dict:
    eq = np.cumprod(1 + x)
    anno = pd.to_datetime(giorni * 86400, unit="s").year
    return {"giorni": int(len(x)), "annuo_365": float(x.mean() * 365), "sharpe_365": float(x.mean() / x.std(ddof=1) * math.sqrt(365)),
            "t_giornaliero": t_semplice(x), "discesa_giornaliera": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "per_anno": {int(a): float(x[anno == a].mean() * 365) for a in sorted(set(anno))},
            "giorni_per_anno": {int(a): int((anno == a).sum()) for a in sorted(set(anno))}}


def main():
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, sesta as se, terza as te
    from research.programma6 import ottava as ot, ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    giorni = np.arange(se.INIZIO, pr.FINE, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    costo = sc.costi_moneta(pan["simboli"])
    print(f"[pronto] {time.time() - t0:.0f}s", flush=True)

    def conta(m: np.ndarray) -> pd.DataFrame:
        Wv = W * m[:, None]
        d = te.conto(Wv, R, F, costo)
        spese, n_tot, n_lim, n_senza = cs.spese_a_limite(Wv, R, giorni, pan["simboli"], costo)
        d["spese"] = spese
        d["netto"] = d["lordo"] - d["spese"] - d["funding"]
        d.attrs["ordini"] = [n_tot, n_lim, n_senza]
        return d

    # --- 1. parita' obbligatoria (m = 1) ---
    g1 = conta(np.ones(len(giorni)))
    rif = pd.read_csv(pr.RIS / "giorni_G1.csv.gz")
    stesso_giorno = bool((rif["giorno"].to_numpy() == giorni).all())
    ok_g = giorni < sc.giorno(2026, 9, 30)
    cols = ("lordo", "spese", "funding", "netto", "giro", "monete")
    dc = {c: np.abs(g1[c].to_numpy().astype(float) - rif[c].to_numpy().astype(float)) for c in cols}
    par = {"righe": [len(g1), len(rif)], "stessi_giorni": stesso_giorno,
           "differenza_massima_fino_29_settembre": {c: float(dc[c][ok_g].max()) for c in cols},
           "differenze_ultimi_giorni": {sc.data(int(g)): {c: float(dc[c][k]) for c in cols} for k, g in enumerate(giorni) if not ok_g[k] and any(dc[c][k] > 1e-12 for c in cols)},
           "giorni_con_differenza_dopo_29_settembre": int(sum(any(dc[c][k] > 1e-12 for c in cols) for k in range(len(giorni)) if not ok_g[k]))}
    par["coincide"] = bool(stesso_giorno and len(g1) == len(rif) and all(par["differenza_massima_fino_29_settembre"][c] < 1e-12 for c in ("lordo", "funding", "giro", "monete")))   # spese e netto: causa verificata (1255f47)
    par["spese_giorni_diversi_fino_29_settembre"] = int((dc["spese"][ok_g] > 1e-12).sum())
    par["somma_spese_oggi_e_riferimento"] = [float(g1["spese"].sum()), float(rif["spese"].sum())]
    
    (RIS / "parita.json").write_text(json.dumps(par, indent=1))
    prove.registra("g1_vol_bersaglio", "G1_parita", {"m": 1, "controllo": "parita su lordo, funding, giro, monete fino al 29 settembre 2026 (regola di G1_VOL_BERSAGLIO.md)"}, "giornaliera",
                   len(g1), par, "parita ok" if par["coincide"] else "parita NON ok (non blocca, vedi correzione)", note="controllo, non variante", seme=SEME, commit=cm)
    anno_g = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    dif_l = dc["lordo"] > 1e-12
    par["giorni_con_lordo_diverso_per_anno"] = {int(a): int(dif_l[anno_g == a].sum()) for a in sorted(set(anno_g))}
    xo, xr_ = g1["netto"].to_numpy(), rif["netto"].to_numpy()
    par["sharpe_giorni_oggi_contro_riferimento"] = [float(xo.mean() / xo.std(ddof=1) * math.sqrt(365)), float(xr_.mean() / xr_.std(ddof=1) * math.sqrt(365))]
    par["nota"] = "non blocca: motore cambiato il 27 novembre (732047e8); correzione scritta in G1_VOL_BERSAGLIO.md prima dei numeri delle varianti"
    (RIS / "parita.json").write_text(json.dumps(par, indent=1))
    print("[parita non bloccante]", par["giorni_con_lordo_diverso_per_anno"], par["sharpe_giorni_oggi_contro_riferimento"], flush=True)

    # --- 2. fattore m: volatilita' dei 20 giorni prima di G1 non scalata ---
    x1 = g1["netto"].to_numpy()
    nd = len(giorni)

    def fattore(bers: float, ritardo: int = 0) -> tuple:
        m = np.ones(nd)
        sg = np.full(nd, np.nan)
        for k in range(FINESTRA + ritardo, nd):
            w = x1[k - FINESTRA - ritardo:k - ritardo]
            sg[k] = w.std(ddof=1) * math.sqrt(365)
            m[k] = min(1.0, max(0.3, round(bers / sg[k] + 1e-12, 1)))
        return m, sg

    primo_k = FINESTRA
    sel = np.arange(nd) >= primo_k
    primo = int(giorni[primo_k])
    lun = pr.lunedi_del_giorno(giorni)
    prima_lun = primo + (7 - ((primo + 3) % 7)) % 7
    selw = giorni >= prima_lun

    def sett(dd: pd.Series) -> pd.Series:
        return dd[selw].groupby(lun[selw]).sum()

    def esame(nome: str, d: pd.DataFrame, m: np.ndarray) -> tuple:
        x = d["netto"].to_numpy()
        r = numeri_giorni(x[sel], giorni[sel])
        w = sett(pd.Series(x, index=giorni))
        z = te.numeri_settimana(w)
        z["t"] = z["sharpe"] * math.sqrt(z["settimane"] / 52)
        r["settimanale"] = z
        r["volatilita_annua"] = float(x[sel].std(ddof=1) * math.sqrt(365))
        r["giorno_peggiore"] = float(x[sel].min())
        r["spese_annue"] = float(d["spese"].to_numpy()[sel].mean() * 365)
        r["funding_annuo"] = float(d["funding"].to_numpy()[sel].mean() * 365)
        r["giro_medio_giorno"] = float(d["giro"].to_numpy()[sel].mean())
        r["ordini_variazioni_limite_senza_candele"] = d.attrs.get("ordini")
        r["m_medio"] = float(m[sel].mean())
        r["giorni_con_m_sotto_1"] = int((m[sel] < 1).sum())
        anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
        r["quota_m_sotto_1_per_anno"] = {int(a): float((m[sel & (anno == a)] < 1).mean()) for a in sorted(set(anno[sel]))}
        pd.DataFrame({"giorno": giorni, "netto": x, "lordo": d["lordo"], "spese": d["spese"], "funding": d["funding"], "m": m}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)
        return r, w, x

    ris, serie, nett = {}, {}, {}
    ris["G1"], serie["G1"], nett["G1"] = esame("G1", g1, np.ones(nd))
    ms = {}
    ordine = []
    for v, b in VARIANTI.items():
        try:
            m, sg = fattore(b)
            ms[v] = m
            ris[v], serie[v], nett[v] = esame(v, conta(m), m)
            ordine.append(v)
        except Exception as ex:
            ris[v] = {"errore": repr(ex)}
        print(f"[{v}] {time.time() - t0:.0f}s", flush=True)
    sensib = {}
    for v, b in VARIANTI.items():
        try:
            m2, _ = fattore(b, ritardo=1)
            d2 = conta(m2)
            x2 = d2["netto"].to_numpy()
            sensib[v] = {"con_un_giorno_di_ritardo": numeri_giorni(x2[sel], giorni[sel])}
        except Exception as ex:
            sensib[v] = {"errore": repr(ex)}
    # G1 dentro e fuori i giorni con m < 1
    xs = nett["G1"][sel]
    for v in ordine:
        s_ = ms[v][sel] < 1
        ris[v]["G1_nei_giorni_con_m_sotto_1"] = {"giorni": int(s_.sum()), "annuo_365": float(xs[s_].mean() * 365) if s_.any() else None,
                                                 "annuo_365_altri": float(xs[~s_].mean() * 365) if (~s_).any() else None}
    # differenza con G1 (giorni e settimane)
    for v in ordine:
        d = nett[v][sel] - xs
        dw = pd.Series(nett[v][selw] - nett["G1"][selw]).groupby(lun[selw]).sum().to_numpy()
        ris[v]["differenza_con_G1"] = {"media_giorno": float(d.mean()), "annuo_365": float(d.mean() * 365), "t_semplice_giorni": t_semplice(d),
                                       "t_settimanale": t_semplice(dw), "t_robusto_newey_west_7": nw_t(d), "settimane": int(len(dw))}
        ris[v]["correlazione_giornaliera_con_G1"] = float(np.corrcoef(nett[v][sel], xs)[0, 1])
    # Sharpe corretto con le famiglie + esame in vigore
    cand = {f"173 {v}": {k: ris[v]["settimanale"][k] for k in ("sharpe", "settimane", "asimmetria", "curtosi")} for v in ordine}
    cand["173 G1 stessi giorni"] = {k: ris["G1"]["settimanale"][k] for k in ("sharpe", "settimane", "asimmetria", "curtosi")}
    corr_f, esame_vigore = {}, {}
    if ordine:
        nuove = {f"173 {v}": serie[v] for v in ordine}
        cf = ast.corretto_famiglie(nuove, cand)
        corr_f = {k: cf[k] for k in ("serie", "senza_serie", "famiglie", "in_v", "deviazione_v", "taglio")}
        for k, v in cf["candidate"].items():
            corr_f[k] = v
        for v in ordine:
            ris[v]["sharpe_corretto_famiglie"] = cf["candidate"][f"173 {v}"]
        ris["G1"]["sharpe_corretto_famiglie"] = cf["candidate"]["173 G1 stessi giorni"]
        try:
            ev = ast.esame(nuove, list(nuove))
            esame_vigore = json.loads(json.dumps(ev, default=str))
        except Exception as ex:
            esame_vigore = {"errore": repr(ex)}
    esito = {}
    for v in VARIANTI:
        r = ris[v]
        if "errore" in r:
            esito[v] = "errore"
            continue
        dg, g = r["differenza_con_G1"], ris["G1"]
        e = {"netto_positivo": r["annuo_365"] > 0, "ogni_anno_positivo": all(a > 0 for a in r["per_anno"].values()),
             "t_almeno_3": r["settimanale"]["t"] >= 3, "sharpe_corretto_almeno_0.80": r["sharpe_corretto_famiglie"]["corretto"] >= 0.80,
             "sharpe_sopra_G1": r["settimanale"]["sharpe"] > g["settimanale"]["sharpe"] and r["sharpe_365"] > g["sharpe_365"],
             "differenza_t_almeno_2": dg["t_semplice_giorni"] >= 2, "discesa_piu_bassa": r["discesa_giornaliera"] > g["discesa_giornaliera"]}
        r["esame"] = e
        esito[v] = "promettente" if all(e.values()) else "non promettente"
    for v in VARIANTI:
        r = ris[v]
        if "errore" in r:
            misure, n = {}, 0
        else:
            misure = {k: r[k] for k in ("annuo_365", "sharpe_365", "volatilita_annua", "discesa_giornaliera", "per_anno", "spese_annue", "differenza_con_G1", "esame", "m_medio")}
            misure["t_sett"] = r["settimanale"]["t"]
            misure["sharpe_corretto"] = r["sharpe_corretto_famiglie"]["corretto"]
            n = r["giorni"]
        prove.registra("g1_vol_bersaglio", v, {"variante": v, "bersaglio_annuo": VARIANTI[v], "finestra_giorni": FINESTRA, "tetto_m": 1.0, "minimo_m": 0.3,
                       "passo_m": 0.1, "periodo": f"{sc.data(primo)}..{sc.data(int(giorni[-1]))}"}, "giornaliera (settimane per lo Sharpe)", n,
                       misure, esito[v], note=r.get("errore", ""), seme=SEME, commit=cm)
    out = {"commit": cm, "parita": par, "risultati": ris, "sensibilita": sensib, "famiglie": corr_f, "esame_in_vigore": esame_vigore, "esito": esito,
           "primo_giorno": sc.data(primo)}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=str))
    for v in ["G1"] + list(VARIANTI):
        r = ris[v]
        if "errore" in r:
            print(v, "ERRORE", r["errore"]); continue
        print(v, esito.get(v, ""), f"annuo {r['annuo_365']:.3f} vol {r['volatilita_annua']:.3f} sharpe {r['sharpe_365']:.2f} t {r['settimanale']['t']:.2f} disc {r['discesa_giornaliera']:.3f}",
              f"corr {r['sharpe_corretto_famiglie']['corretto']:.2f}", "peggior_anno", f"{min(r['per_anno'].values()):.3f}", flush=True)
    print("FINITA", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
