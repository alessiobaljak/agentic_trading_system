"""Prova 265 (DUECENTOSESSANTACINQUESIMA.md, regole 68ffaa0): F5 al 300% con il funding di rango = media di Binance e Bybit.
Motore della 257 (importato senza cambiarlo: periodi_F5, simula, metriche), stop del conto vero, fino al 29 dicembre 2024.
Cambia una cosa sola: il funding con cui F5 ordina le monete (somma di 7 giorni prima del lunedi'). Il funding pagato e' quello di Binance.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosessantacinquesima
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantacinquesima"
ID = "duecentosessantacinquesima"
SEME = 265
BYBIT = QUI.parents[1] / "ops" / "results" / "bybit"
ANNI_BYBIT = (2020, 2021, 2022, 2023, 2024)       # 2025 e 2026 sono il periodo chiuso: non si aprono


def funding_bybit(pan):
    """Somma del funding di Bybit per giorno di tenuta come quello di Binance nel pannello ((ts_minuti - 1) // 1440), e se quel giorno
    la moneta ha almeno un regolamento a Bybit. Solo i file 2020-2024; i giorni oltre il pannello di sviluppo si scartano."""
    t0, T = pan["t0"], pan["funding"].shape[0]
    col = {s: j for j, s in enumerate(pan["simboli"])}
    B = np.zeros(pan["funding"].shape)
    H = np.zeros(pan["funding"].shape, dtype=bool)
    stat = {"righe": 0, "scartate_1970": 0, "simboli_senza_colonna": 0, "righe_fuori_pannello": 0}
    for a in ANNI_BYBIT:
        d = pd.read_csv(BYBIT / f"funding_{a}.csv.gz")
        stat["righe"] += len(d)
        brutte = d["ts"] < 86_400_000          # l'ora 0 del 1970 di LDOUSDT
        stat["scartate_1970"] += int(brutte.sum())
        d = d[~brutte]
        j = d["simbolo"].map(col)
        stat["simboli_senza_colonna"] += int(j.isna().sum())
        d = d[j.notna()].assign(j=j[j.notna()].astype(int))
        g = (d["ts"].to_numpy(np.int64) // 60_000 - 1) // 1440 - t0
        ok = (g >= 0) & (g < T)
        stat["righe_fuori_pannello"] += int((~ok).sum())
        np.add.at(B, (g[ok], d["j"].to_numpy()[ok]), d["tasso"].to_numpy(float)[ok])
        H[g[ok], d["j"].to_numpy()[ok]] = True
    return B, H, stat


def contesto_F5(funding_rango):
    """Come `contesto()` della 257 per F5 (stesse scelte della 174), ma con il funding del rango dato (None = quello del pannello)."""
    from research.programma6 import esecuzione as es, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    pan_r = pan if funding_rango is None else {**pan, "funding": funding_rango}
    S7 = se.funding_7(pan_r, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -S7, np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    return {"pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "ctx5": ctx5, "W5": W5}


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma7 import duecentocinquantasettesima as c257
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = c257.commit()
    log = lambda x: print(x, flush=True)

    # ---- F5 con il funding di Binance (controllo) e con la media
    cx0 = contesto_F5(None)
    pan = cx0["pan"]
    B, H, stat = funding_bybit(pan)
    Fb = pan["funding"]
    Fm = np.where(H, (Fb + B) / 2.0, Fb)
    stat["giorni_moneta_con_bybit"] = int(H.sum())
    stat["giorni_moneta_con_bybit_e_binance_zero"] = int((H & (Fb == 0)).sum())
    log(f"[bybit] {time.time() - t0:.0f}s {stat}")
    cxA = contesto_F5(Fm)
    P0, PA = c257.periodi_F5(cx0), c257.periodi_F5(cxA)
    giorni = (P0["day0"][0] + np.arange(208 * 7)).astype(np.int64)
    assert giorni[-1] == 20086
    s0, sA = c257.simula(P0, None, True), c257.simula(PA, None, True)
    m0, r0, w0 = c257.metriche(s0, giorni, None)
    mA, rA, wA = c257.metriche(sA, giorni, None)

    # ---- controllo del motore: Binance da solo = base_F5 della 257
    rif = pd.read_csv(c257.RIS / "base_F5.csv.gz")
    assert (rif["giorno"].to_numpy() == giorni).all()
    dif = float(np.abs(s0["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max())
    ctrl = {"differenza_relativa_massima_con_base_F5_257": dif, "equity_finale_mio": float(s0["E"][-1]),
            "equity_finale_257": float(rif["capitale_fine_giorno"].iloc[-1]), "regge": bool(dif < 1e-9)}
    prove.registra(ID, "controllo_F5_Binance_da_solo_contro_257", {"controllo": "F5 con il funding di Binance da solo contro base_F5 della 257"},
                   "settimanale con candele a 1 ora", 1456, ctrl, "regge" if ctrl["regge"] else "NON regge", note="controllo, non variante",
                   seme=SEME, commit=cm)
    log(f"[controllo] differenza massima con base_F5 della 257: {dif:.2e} (finale {ctrl['equity_finale_mio']:.4f} contro {ctrl['equity_finale_257']:.4f})")
    if not ctrl["regge"]:
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo")
        return 1

    # ---- quota delle monete uguali a F5
    from research.programma6 import sesta as se
    righe = np.flatnonzero(cx0["ps"]["lunedi"] >= se.INIZIO)
    W0, WA = cx0["W5"][righe], cxA["W5"][righe]
    sel0, selA = W0 != 0, WA != 0
    q = {"settimane": int(len(righe)), "scelte_F5": int(sel0.sum()), "scelte_A": int(selA.sum()),
         "uguali_moneta": int((sel0 & selA).sum()), "uguali_moneta_e_lato": int((sel0 & selA & (np.sign(W0) == np.sign(WA))).sum())}
    q["quota_monete_di_F5_ritrovate"] = q["uguali_moneta"] / q["scelte_F5"]
    q["quota_moneta_e_lato"] = q["uguali_moneta_e_lato"] / q["scelte_F5"]
    q["settimane_con_scelte_identiche"] = int(((sel0 == selA).all(axis=1) & (np.sign(W0) == np.sign(WA)).all(axis=1)).sum())
    q["quota_peso_uguale"] = float(np.minimum(np.abs(W0), np.abs(WA)).sum() / np.abs(W0).sum())
    log(f"[quota] {q}")

    # ---- esame e differenza settimana per settimana
    lunedi = (giorni[0] + 7 * np.arange(len(wA))).astype(np.int64)
    nuove = {"265 A": pd.Series(wA, index=lunedi)}
    cand = {"265 A": {**te.numeri_settimana(nuove["265 A"]), "annuo": float(mA["rendimento_composto"]), "per_anno": mA["per_anno_composto"]}}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=c257.conv))
    iv = ex["candidate"]["265 A"]["in_vigore"]
    diff = pd.Series(wA - w0)
    neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
    sdv = diff.std(ddof=1)
    tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
    p1 = bool(mA["sharpe_365"] >= m0["sharpe_365"] + 0.10 and mA["rendimento_composto"] > m0["rendimento_composto"])
    p2 = bool(mA["discesa_con_chiusure_orarie"] >= m0["discesa_con_chiusure_orarie"] - 1e-12)
    p3 = bool(all(x > 0 for x in mA["per_anno_composto"].values()))
    p4 = bool(iv["esito"] == "PROMETTENTE")
    p5 = bool(tt >= 2)
    esito = "promettente" if (p1 and p2 and p3 and p4 and p5) else "non promettente"
    riga = {"variante": "A", "p1_sharpe_e_guadagno": p1, "p2_discesa": p2, "p3_anni": p3, "p4_esame": p4, "p5_t_differenza": p5, "esito": esito,
            "A": {k: mA[k] for k in ("rendimento_composto", "sharpe_365", "discesa_con_chiusure_orarie", "discesa_fine_giorno", "per_anno_composto",
                                     "costo_annuo_punti", "stop_scatti", "giorno_peggiore")},
            "F5": {k: m0[k] for k in ("rendimento_composto", "sharpe_365", "discesa_con_chiusure_orarie", "discesa_fine_giorno", "per_anno_composto",
                                      "costo_annuo_punti", "stop_scatti", "giorno_peggiore")},
            "esame_in_vigore": iv, "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt, "diff_settimane_efficaci": float(neff),
            "quota": q, "bybit": stat, "controllo": ctrl, "stop_A": sA["eventi"], "stop_F5": s0["eventi"]}
    prove.registra(ID, "A", {"strategia": "F5", "m": c257.MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29",
                             "funding_rango": "media Binance e Bybit del giorno (solo Binance se Bybit non ha la moneta quel giorno)",
                             "bybit_anni": list(ANNI_BYBIT)}, "settimanale con candele a 1 ora", len(rA), riga, esito, seme=SEME, commit=cm)
    for nome, s, r in (("A", sA, rA), ("F5", s0, r0)):
        ds = pd.Series(r, index=giorni)
        vault.controlla_serie(ds, "giorni")
        pd.DataFrame({"giorno": giorni, "rendimento": r, "capitale_fine_giorno": s["E"]}).to_csv(RIS / ("giorni_A.csv.gz" if nome == "A" else "base_F5.csv.gz"), index=False)
    (RIS / "tabella.json").write_text(json.dumps(riga, indent=1, default=c257.conv))
    a, b = mA, m0
    log(f"F5   comp {b['rendimento_composto']:+.2f} sharpe {b['sharpe_365']:.2f} disc {b['discesa_con_chiusure_orarie']:.3f} anni {b['per_anno_composto']}")
    log(f"A    comp {a['rendimento_composto']:+.2f} sharpe {a['sharpe_365']:.2f} disc {a['discesa_con_chiusure_orarie']:.3f} anni {a['per_anno_composto']}")
    log(f"t differenza {tt:.2f} (settimane efficaci {neff:.0f}, media {diff.mean():+.5f}); esame {iv['esito']} prob {iv.get('probabilita')} t {iv.get('t')}")
    log(f"punti {int(p1)}{int(p2)}{int(p3)}{int(p4)}{int(p5)} -> {esito}; FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
