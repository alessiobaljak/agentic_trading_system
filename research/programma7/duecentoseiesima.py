"""Prova 206 (DUECENTOSEIESIMA.md): F5 con il lato venduto ridotto (A: meta', B: zero) quando Bitcoin e' sopra la media dei 100 giorni.
Solo sviluppo (research/VAULT.md). Motore = quello della 174 (come la 186). Uso: python3 -m research.programma7.duecentoseiesima [cancello|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoseiesima"
SEME = 206
ID = "duecentoseiesima"
FIN = 100


def anni_di(idx):
    return pd.to_datetime(np.asarray(idx) * 86400, unit="s").year


def prepara():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    # regime: chiusura di Bitcoin della domenica (giorno lunedi'-1) sopra la media semplice delle 100 chiusure fino a quella compresa
    j = list(ps["simboli"]).index("BTCUSDT")
    c = pan["close"][:, j]
    Reg = np.zeros(len(lun), dtype=bool)
    for k, l in enumerate(lun):
        d = int(l) - 1
        if d - FIN + 1 >= 0:
            w = c[d - FIN + 1:d + 1]
            if np.isfinite(w).all():
                Reg[k] = bool(c[d] > w.mean())
    return pan, ps, ctx, Reg, j, se, sc, te


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, Reg, jb, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    r = Reg[righe]
    # ---------- cancello 0 ----------
    canc = {"quota_R1_totale": float(r.mean()), "settimane": len(righe),
            "quota_R1_per_anno": {int(a): float(r[an == a].mean()) for a in np.unique(an)},
            "cambi_per_anno": {int(a): int((np.diff(Reg[righe][an == a].astype(int)) != 0).sum()) for a in np.unique(an)},
            "cambi_totali_dal_primo_lunedi": int((np.diff(r.astype(int)) != 0).sum())}
    canc["esito"] = "FERMA" if (canc["quota_R1_totale"] < 0.2 or canc["quota_R1_totale"] > 0.8) else "passa"
    canc["cambi_oltre_10_in_un_anno"] = bool(max(canc["cambi_per_anno"].values()) > 10)
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log(f"[cancello 0] {canc}")
    if modo == "cancello" or canc["esito"] == "FERMA":
        return 0
    W = {"riferimento": ctx["W5"], "A": np.where((ctx["W5"] < 0) & Reg[:, None], ctx["W5"] * 0.5, ctx["W5"]),
         "B": np.where((ctx["W5"] < 0) & Reg[:, None], 0.0, ctx["W5"])}
    pc = {"m": 1.0, "esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "pesi": "inverso volatilita 30 giorni",
          "spese": "a limite (0,02%) poi a mercato (0,05%)", "regime": "chiusura BTC domenica > media semplice 100 chiusure giornaliere", "periodo": "2021-01-04..2024 (sviluppo)"}
    par = {"riferimento": pc | {"lato_venduto": "x1 (F5)"}, "A": pc | {"lato_venduto": "x0,5 con R=1"}, "B": pc | {"lato_venduto": "x0 con R=1"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, tab, info = {}, {}, {}
    btc = pd.Series(ps["R"][righe, jb], index=lg)
    for nome in ("riferimento", "A", "B"):
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=W[nome]), 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome], tab[nome] = x, d
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "guadagno_medio_btc_sopra_5": float(x[btc.to_numpy() > 0.05].mean()), "n_btc_sopra_5": int((btc > 0.05).sum()),
                  "guadagno_medio_btc_sotto_m5": float(x[btc.to_numpy() < -0.05].mean()), "n_btc_sotto_m5": int((btc < -0.05).sum()),
                  "guadagno_medio_R1": float(x[r].mean()), "guadagno_medio_R0": float(x[~r].mean()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    ex = ast.esame({"206 A": ser["A"], "206 B": ser["B"]}, {"206 A": mis("A"), "206 B": mis("B")}, base=(serie_m, soli))
    exr = ast.esame({"206 F5": ser["riferimento"]}, {"206 F5": mis("riferimento")}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"A_B": {k: v for k, v in ex.items() if k != "gruppi"}, "F5": {k: v for k, v in exr.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["206 F5"]["in_vigore"]
    # ---------- contro F5 ----------
    rif = ser["riferimento"]
    confr, esiti = {}, {}
    for nome in ("A", "B"):
        v = ser[nome]
        diff = (v - rif).to_numpy()
        i = int(np.argmax(diff))
        ma = np.ones(len(v), bool)
        ma[i] = False
        comp_senza = float(np.prod(1 + v.to_numpy()[ma]) - 1)
        comp_rif_senza = float(np.prod(1 + rif.to_numpy()[ma]) - 1)
        per_anno_diff = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
        iv = ex["candidate"][f"206 {nome}"]["in_vigore"]
        mi, mr = info[nome], info["riferimento"]
        c1 = mi["sharpe_52"] >= mr["sharpe_52"] + 0.10
        c2 = mi["discesa_max"] >= mr["discesa_max"] - 1e-12
        c3 = mi["guadagno_medio_btc_sopra_5"] > mr["guadagno_medio_btc_sopra_5"]
        c4 = mi["guadagno_medio_btc_sotto_m5"] >= 0.70 * mr["guadagno_medio_btc_sotto_m5"]
        c5 = mi["annuo_composto"] >= 0.90 * mr["annuo_composto"]
        s186 = mi["composto_senza_settimana_migliore"] > mr["composto_senza_settimana_migliore"]
        s_diff = comp_senza > comp_rif_senza
        anni_pos = sum(1 for x in per_anno_diff.values() if x > 0)
        c6 = bool(s186 and s_diff and anni_pos >= 3)
        confr[nome] = {"condizioni": {"1_sharpe_piu_0,10": bool(c1), "2_discesa_non_piu_profonda": bool(c2), "3_btc_sopra_5_sale": bool(c3), "4_btc_sotto_m5_ge_70%": bool(c4),
                                      "5_annuo_ge_90%": bool(c5), "6_diff_positiva_senza_migliore_e_3_anni": c6},
                       "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()), "settimana_max_diff": int(lg[i]),
                       "composto_senza_max_diff": comp_senza, "composto_rif_senza_max_diff": comp_rif_senza, "senza_migliore_186": bool(s186), "senza_max_diff": bool(s_diff),
                       "diff_per_anno_composto": per_anno_diff, "anni_con_diff_positiva": anni_pos,
                       "esame_in_vigore": {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                       "esame_F5_da_sola": {k: ivr[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}}
        confr[nome]["promettente"] = all(confr[nome]["condizioni"].values())
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in ("riferimento", "A", "B"):
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                   "composto_senza_settimana_migliore", "guadagno_medio_btc_sopra_5", "guadagno_medio_btc_sotto_m5", "guadagno_medio_R1", "guadagno_medio_R0")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome != "riferimento":
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "t_differenza": confr[nome]["t_robusto_differenza"],
                     "condizioni": confr[nome]["condizioni"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti}, indent=1, default=b.conv))
    for nome in ("A", "B"):
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} t {c['t_robusto_differenza']:.2f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
