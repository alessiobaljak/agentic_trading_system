"""Prova 205, periodo chiuso (aperto il 12 dicembre 2026, research/vault/aperture.json). Stessa logica di duecentocinquesima.py
(quota, misure importate da li'); cambia solo la lettura dei dati: pannello_aperto(205) e ore_aperte(205, simbolo).
F5 = la serie «riferimento» della 186 (stesso codice: pesi_banda su -S7, conta con ordini a limite), ricalcolata sul pannello intero.
Uso:  python3 -m research.programma7.duecentocinquesima_vault
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc, sesta as se, terza as te, ottava as ot, ventiquattresima as vq
from research.programma7 import centosettantaquattresima as b, centottantaseiesima as c186
from research.programma7 import duecentocinquesima as d205
from research.src import prove, vault

PROVA = 205
RIS = d205.RIS


def main() -> int:
    pan = vault.pannello_aperto(PROVA)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    t0 = int(pan["t0"])
    lun = ps["lunedi"] - t0
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_aperte(PROVA, s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    W = vq.pesi_banda(c186.segnali(ctx, S7, sig)["riferimento"], ps["U"], sig)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    d = b.conta(dict(ctx, W5=W), 1.0)
    d = d.loc[d.index >= se.INIZIO].copy()
    f5_tutta = d["netto"]
    # controllo: la serie ricalcolata coincide con quella dello sviluppo gia' salvata (stesso codice, stessi dati)
    dev = pd.read_csv(RIS.parent / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    dev = dev[dev.index <= vault.GIORNO_FINE - 6]
    diff = float((f5_tutta.reindex(dev.index) - dev).abs().max())
    ultimo_dato = int(np.flatnonzero(np.isfinite(pan["close"][:, 0]))[-1]) + t0
    primo = int((np.datetime64("2025-01-06") - np.datetime64("1970-01-01")).astype(int))
    f5 = f5_tutta[(f5_tutta.index >= primo) & (f5_tutta.index + 6 <= ultimo_dato)]
    d.loc[f5.index].to_csv(RIS / "vault_F5.csv.gz")
    print(f"controllo F5 ricalcolata vs sviluppo: max diff {diff:.2e} su {len(dev)} settimane; chiuso {len(f5)} settimane, {f5.index[0]}..{f5.index[-1]} (ultimo giorno dati {ultimo_dato})")
    cm = prove._commit()
    qs = {"A": d205.quota(pan, f5.index, False), "B": d205.quota(pan, f5.index, True)}
    ser = {"F5": f5} | {n: d205.PESO_F5 * f5 + (1 - d205.PESO_F5) * q for n, q in qs.items()}
    for n in qs:
        ser[n].rename("netto").to_frame().to_csv(RIS / f"vault_settimane_{n}.csv.gz")
    c = pan["close"][:, list(pan["simboli"]).index("BTCUSDT")]
    mov = pd.Series([c[d_ + 6 - t0] / c[d_ - 1 - t0] - 1 for d_ in f5.index], index=f5.index)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}
    tab = {n: {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()) if m.any() else None} for g, m in gruppi.items()} for n, s in ser.items()}
    info = {n: d205.misure(s) for n, s in ser.items()}
    info |= {f"quota_{n}": d205.misure(q) for n, q in qs.items()}
    cond = {}
    for n in qs:
        meglio = qs[n].idxmax()
        senza = f5.index != meglio
        sh = lambda s: te.numeri_settimana(s[senza])["sharpe"]
        cond[n] = {"1_sharpe_sopra_di_0_10": info[n]["sharpe_52"] - info["F5"]["sharpe_52"] >= 0.10,
                   "2_discesa_non_piu_profonda": info[n]["discesa_max"] >= info["F5"]["discesa_max"],
                   "3_rialzo_oltre_5_sale": tab[n]["rialzo_oltre_5"]["guadagno_medio"] > tab["F5"]["rialzo_oltre_5"]["guadagno_medio"],
                   "4_annuo_almeno_80_per_cento": info[n]["annuo_composto"] >= 0.8 * info["F5"]["annuo_composto"],
                   "5_ogni_anno_positivo": all(v > 0 for v in info[n]["per_anno_composto"].values()),
                   "6_senza_settimana_migliore_sopra_F5": sh(ser[n]) > sh(f5)}
        cond[n]["tutte"] = all(cond[n].values())
    corr = {n: float(np.corrcoef(f5, q)[0, 1]) for n, q in qs.items()}
    scala = f"settimanale (lunedi' - domenica), PERIODO CHIUSO {f5.index[0]}..{f5.index[-1]} (giorni dall'epoca)"
    for n in ser:
        par = {"periodo": "CHIUSO", "peso_F5": 1.0 if n == "F5" else d205.PESO_F5, "quota_bitcoin": 0.0 if n == "F5" else 1 - d205.PESO_F5,
               "interruttore_media_giorni": 100 if n == "B" else None, "ribilancio": "ogni lunedi'", "dati": "pannello_aperto(205)"}
        m = {k: info[n][k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")}
        m |= {"guadagno_rialzo": tab[n]["rialzo_oltre_5"]["guadagno_medio"], "guadagno_ribasso": tab[n]["ribasso_oltre_5"]["guadagno_medio"]}
        prove.registra(d205.ID, ("F5_riferimento" if n == "F5" else n) + "_PERIODO_CHIUSO", par, scala, len(f5), m,
                       "riferimento" if n == "F5" else ("condizioni tutte valide" if cond[n]["tutte"] else "condizioni non tutte valide"),
                       note="PERIODO CHIUSO aperto il 2026-12-12; stesso codice dello sviluppo; F5 ricalcolata col codice della 186 su pannello intero", seme=d205.SEME, commit=cm)
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "vault_risultati.json").write_text(json.dumps({"commit": cm, "settimane": len(f5), "primo_lunedi": int(f5.index[0]), "ultimo_lunedi": int(f5.index[-1]),
        "ultimo_giorno_dati": ultimo_dato, "controllo_F5_vs_sviluppo_max_diff": diff, "misure": info, "tabella_bitcoin": tab, "condizioni": cond,
        "correlazione_F5_quota": corr}, indent=1, default=dj))
    for n in ser:
        i = info[n]
        print(f"{n}: comp {i['rendimento_composto']:+.3f} annuo {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} anni {({a: round(v, 3) for a, v in i['per_anno_composto'].items()})} "
              f"su {tab[n]['rialzo_oltre_5']['settimane']} {tab[n]['rialzo_oltre_5']['guadagno_medio']:+.4f} giu {tab[n]['ribasso_oltre_5']['settimane']} {tab[n]['ribasso_oltre_5']['guadagno_medio']:+.4f}")
    for n in qs:
        print(n, cond[n], "corr", round(corr[n], 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
