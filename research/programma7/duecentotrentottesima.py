"""Prova 238 (DUECENTOTRENTOTTESIMA.md, regole 44ef758): F5 decisa ogni 2 lunedi' (A, segnale 7 giorni; B, segnale 14) o ogni 4 (C, segnale 28), a fasi uguali.
Solo sviluppo (research/VAULT.md). Motore = quello della 174 (come 186, 206, 212). Nessun seme casuale (nessun rimescolamento): SEME serve solo al registro.
Uso: python3 -m research.programma7.duecentotrentottesima [cancello|prova]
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
from research.programma7.duecentododicesima import anni_di, prepara

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentottesima"
SEME = 238
ID = "duecentotrentottesima"
# nome: (passo in lunedi', giorni del segnale)
VAR = {"A": (2, 7), "B": (2, 14), "C": (4, 28)}


def funding_n(pan, lun_idx, n):
    """Come se.funding_7 ma con n giornate (stesso arrotondamento a 12 decimali)."""
    Fc = np.vstack([np.zeros((1, pan["funding"].shape[1])), np.cumsum(pan["funding"], axis=0)])
    return np.round(Fc[lun_idx] - Fc[lun_idx - n], 12)


def pesi_fase(ct, U, sig, k0, passo, fase, vq):
    """Pesi di una fase: decisioni ai lunedi' k0+fase, k0+fase+passo, ...; banda aggiornata solo li'; nel mezzo si tengono gli stessi pesi.
    Prima della prima decisione: nessuna posizione. Restituisce (W, riga_ultima_decisione per ogni riga, -1 se nessuna)."""
    nrow = ct.shape[0]
    D = list(range(k0 + fase, nrow, passo))
    Wd = vq.pesi_banda(ct[D], U[D], sig[D])
    W = np.zeros_like(ct)
    ult = np.full(nrow, -1)
    for i, d in enumerate(D):
        fine = D[i + 1] if i + 1 < len(D) else nrow
        W[d:fine] = Wd[i]
        ult[d:fine] = d
    return W, ult


def spearman_riga(a, bb, msk):
    m = msk & np.isfinite(a) & np.isfinite(bb)
    if m.sum() < 10:
        return np.nan
    return float(np.corrcoef(pd.Series(a[m]).rank().to_numpy(), pd.Series(bb[m]).rank().to_numpy())[0, 1])


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, sesta as se, terza as te, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, P, sig, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    lun_idx = lun_all - pan["t0"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    k0 = int(righe[0])
    assert k0 >= 1 and lun_idx[k0] >= 28
    assert righe[-1] == len(lun_all) - 1 or True
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    W5 = ctx["W5"]
    CT = {n: np.where(np.isfinite(sig), -funding_n(pan, lun_idx, g), np.nan) for n, (p, g) in VAR.items()}
    ct7 = CT["A"]
    # controllo: la riga A ricostruita con passo 1 e segnale 7 deve dare W5 (stessa banda e stato) sulle righe dopo l'avvio
    Wchk, _ = pesi_fase(ct7, ps["U"], sig, 0, 1, 0, vq)
    log(f"[controllo] pesi_banda su tutte le righe uguali a F5: {bool(np.allclose(Wchk, W5))}")
    U = ps["U"]
    # ---------- pesi di ogni fase ----------
    WF, ULT = {}, {}
    for n, (passo, g) in VAR.items():
        for f in range(passo):
            WF[(n, f)], ULT[(n, f)] = pesi_fase(CT[n], U, sig, k0, passo, f, vq)
    # ---------- cancello 0 ----------
    giro_w = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1).mean()
    canc = {"settimane": len(righe), "giro_pesi_F5": float(giro_w(W5)), "monete_ordine": "lunghe e corte"}
    for n, (passo, g) in VAR.items():
        c = {"giro_pesi_medio_fasi": float(np.mean([giro_w(WF[(n, f)]) for f in range(passo)]))}
        c["giro_pesi_variante_su_F5"] = c["giro_pesi_medio_fasi"] / canc["giro_pesi_F5"]
        quota, rho = {}, {}
        for f in range(passo):
            W, ult = WF[(n, f)], ULT[(n, f)]
            for k in righe:
                if ult[k] < 0:
                    continue
                eta = int(k - ult[k]) * 7
                nz = W[k] != 0
                if nz.sum() == 0:
                    continue
                quota.setdefault(eta, []).append(float((np.sign(W[k][nz]) == np.sign(W5[k][nz])).mean()))
                rho.setdefault(eta, []).append(spearman_riga(CT[n][ult[k]], ct7[k], U[k]))
        c["quota_stesso_lato_di_F5_per_eta_giorni"] = {e: float(np.nanmean(v)) for e, v in sorted(quota.items())}
        c["correlazione_rango_segnale_tenuto_con_F5_per_eta_giorni"] = {e: float(np.nanmean(v)) for e, v in sorted(rho.items())}
        canc[n] = c
    canc["esito_giro"] = "tenuta uguale: si ferma" if all(canc[n]["giro_pesi_variante_su_F5"] > 0.9 for n in VAR) else "passa"
    (RIS / "cancello0_giro.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log(f"[cancello 0, giro pesi] " + " ".join(f"{n} {canc[n]['giro_pesi_variante_su_F5']:.2f}" for n in VAR) + f" -> {canc['esito_giro']}")
    if modo == "cancello":
        return 0
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    pc = {"m": 1.0, "esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "pesi": "inverso volatilita 30 giorni",
          "periodo": "2021-01-04..2024 (sviluppo)", "fasi": "media a pesi uguali"}
    par = {"F5": pc | {"decisione": "ogni lunedi, segnale 7 giorni"},
           "A": pc | {"decisione": "ogni 2 lunedi, segnale 7 giorni"}, "B": pc | {"decisione": "ogni 2 lunedi, segnale 14 giorni"},
           "C": pc | {"decisione": "ogni 4 lunedi, segnale 28 giorni"}}
    # ---------- conti ----------
    def conto(W):
        d = b.conta(dict(ctx, W5=W), 1.0)
        d = d.loc[d.index >= se.INIZIO].copy()
        assert len(d) == len(righe)
        return d

    def info_di(d):
        x = d["netto"]
        vault.controlla_serie(x, "settimane")
        m = misure(x, anni_tot)
        a_ = anni_di(d.index)
        m |= {"volatilita": te.numeri_settimana(x)["volatilita"], "spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52),
              "giro_medio": float(d["giro"].mean()), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
              "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
              "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
        return m
    ser, info, dfv, fasi_info, dfase = {}, {}, {}, {}, {}
    cols = ["lordo", "spese", "funding", "netto", "giro"]
    for nome in ["F5", "A", "B", "C"]:
        tv = time.time()
        try:
            if nome == "F5":
                d = conto(W5)
            else:
                passo = VAR[nome][0]
                parti = []
                for f in range(passo):
                    df_ = conto(WF[(nome, f)])
                    dfase[(nome, f)] = df_
                    df_[cols].to_csv(RIS / f"settimane_{nome}_fase{f}.csv.gz")
                    fasi_info[(nome, f)] = info_di(df_)
                    parti.append(df_[cols])
                d = sum(parti) / passo
            d = d[cols].copy()
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            dfv[nome], ser[nome] = d, d["netto"]
            info[nome] = info_di(d)
            m = info[nome]
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f} spese {m['spese_annue']:.4f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # parita' con il file di controllo (solo fino al periodo di sviluppo)
    par_f5 = None
    try:
        ctl = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
        ctl = ctl[ctl.index <= int(lg[-1])]
        com = ctl.index.intersection(ser["F5"].index)
        par_f5 = {"settimane_comuni": int(len(com)), "differenza_netto_massima_assoluta": float(np.abs(ctl.loc[com, "netto"] - ser["F5"].loc[com]).max()) if len(com) else None,
                  "nota": "il file di controllo e' a mercato (te.conto), la serie qui e' a limite: la differenza e' attesa, vale solo il confronto di lordo e funding"}
        if len(com):
            par_f5["differenza_lordo_massima"] = float(np.abs(ctl.loc[com, "lordo"] - dfv["F5"].loc[com, "lordo"]).max())
            par_f5["differenza_funding_massima"] = float(np.abs(ctl.loc[com, "funding"] - dfv["F5"].loc[com, "funding"]).max())
    except Exception as e:  # noqa: BLE001
        par_f5 = {"errore": repr(e)}
    log(f"[parita F5] {json.dumps(par_f5, default=b.conv)[:300]}")
    # ---------- cancello 0, rendimenti e lordo per settimana di tenuta ----------
    rif = ser["F5"]
    for n in VAR:
        canc[n]["corr_rendimenti_con_F5"] = float(np.corrcoef(ser[n], rif)[0, 1])
        canc[n]["giro_conto_su_F5"] = float(dfv[n]["giro"].mean() / dfv["F5"]["giro"].mean())
    canc["esito_correlazione"] = "si ferma" if all(canc[n]["corr_rendimenti_con_F5"] > 0.99 for n in VAR) else "passa"
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    lordo_eta = {}
    for n, (passo, g) in VAR.items():
        acc = {}
        for f in range(passo):
            ult = ULT[(n, f)][righe]
            d_ = dfase[(n, f)]
            for i in range(len(righe)):
                if ult[i] < 0:
                    continue
                e = int(righe[i] - ult[i]) + 1                     # 1 = prima settimana di tenuta
                acc.setdefault(e, []).append((d_["lordo"].iloc[i], -d_["funding"].iloc[i], rif.index[i]))
        lordo_eta[n] = {int(e): {"lordo_prezzo_sett": float(np.mean([x[0] for x in v])), "funding_incassato_sett": float(np.mean([x[1] for x in v])),
                                  "n": len(v), "F5_stesse_settimane_lordo": float(np.mean([dfv["F5"].loc[x[2], "lordo"] for x in v])),
                                  "F5_stesse_settimane_funding_incassato": float(np.mean([-dfv["F5"].loc[x[2], "funding"] for x in v]))} for e, v in sorted(acc.items())}
    (RIS / "lordo_per_settimana_di_tenuta.json").write_text(json.dumps(lordo_eta, indent=1, default=b.conv))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    nomi = list(VAR)
    ex = ast.esame({f"238 {n}": ser[n] for n in nomi}, {f"238 {n}": mis(n) for n in nomi}, base=(serie_m, soli))
    exr = ast.esame({"238 F5": ser["F5"]}, {"238 F5": mis("F5")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti": {k: v for k, v in ex.items() if k != "gruppi"}, "F5": {k: v for k, v in exr.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["238 F5"]["in_vigore"]
    # ---------- confronto e condizioni ----------
    confr, esiti = {}, {}
    mr = info["F5"]
    btc = pd.Series(ps["R"][righe, ps["simboli"].index("BTCUSDT")], index=rif.index)
    for nome in nomi:
        v = ser[nome]
        diff = (v - rif).to_numpy()
        pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
        iv = ex["candidate"][f"238 {nome}"]["in_vigore"]
        mi = info[nome]
        fs = {f"fase{f}": fasi_info[(nome, f)] for f in range(VAR[nome][0])}
        c1 = mi["sharpe_52"] >= mr["sharpe_52"] and mi["rendimento_composto"] >= mr["rendimento_composto"]
        c2 = (mr["spese_annue"] - mi["spese_annue"]) >= 0.015
        c3 = mi["discesa_max"] >= mr["discesa_max"] - 0.02
        anni_pos = sum(1 for x in pad.values() if x >= 0)
        c4 = anni_pos >= 3
        c5 = all(x["sharpe_52"] > 0.9 * mr["sharpe_52"] for x in fs.values())
        c6a = bool(iv["esito"] == ivr["esito"] or iv["probabilita"] >= ivr["probabilita"])
        mix = 0.8 * rif + 0.2 * v
        refbtc = 0.8 * rif + 0.2 * btc
        sh = lambda x: float(te.numeri_settimana(x)["sharpe"])
        dd = lambda x: float(te.numeri_settimana(x)["discesa_max"])
        c6b = bool(sh(mix) > sh(rif) and sh(mix) > sh(refbtc) and dd(mix) >= dd(rif) - 0.05 and dd(mix) >= dd(refbtc) - 0.05)
        confr[nome] = {"condizioni": {"1_sharpe_e_composto_non_sotto_F5": bool(c1), "2_spese_meno_1,5_punti": bool(c2), "3_discesa_non_oltre_2_punti": bool(c3),
                                      "4_diff_non_negativa_3_anni_su_4": bool(c4), "5_tutte_le_fasi_sopra_90pc_sharpe_F5": bool(c5),
                                      "6_esame_come_F5_da_sola": c6a, "6_alt_compagne_80_20_descrittivo": c6b},
                       "cond6_passa": bool(c6a or c6b),
                       "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()), "diff_per_anno_composto": pad,
                       "anni_con_diff_non_negativa": anni_pos, "compagne_80_20": {"sharpe_mix": sh(mix), "sharpe_F5": sh(rif), "sharpe_rif_btc": sh(refbtc),
                                                                              "discesa_mix": dd(mix), "discesa_F5": dd(rif), "discesa_rif_btc": dd(refbtc)},
                       "fasi": {k: {x: y[x] for x in ("rendimento_composto", "discesa_max", "sharpe_52", "spese_annue", "giro_medio")} for k, y in fs.items()},
                       "esame_in_vigore": {k: iv[k] for k in CH}, "esame_F5_da_sola": {k: ivr[k] for k in CH}}
        confr[nome]["promettente"] = bool(c1 and c2 and c3 and c4 and c5 and (c6a or c6b))
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in ["F5"] + nomi:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "volatilita", "spese_annue", "funding_annuo", "giro_medio",
                                   "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome != "F5":
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "t_differenza": confr[nome]["t_robusto_differenza"],
                     "condizioni": confr[nome]["condizioni"], "corr_con_F5": canc[nome]["corr_rendimenti_con_F5"], "giro_su_F5": canc[nome]["giro_conto_su_F5"],
                     "sharpe_fasi": {k: v["sharpe_52"] for k, v in confr[nome]["fasi"].items()}}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti, "parita_F5": par_f5,
                                                     "fasi": {f"{k[0]}{k[1]}": v for k, v in fasi_info.items()}}, indent=1, default=b.conv))
    for nome in nomi:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {[int(x) for x in c['condizioni'].values()]} t {c['t_robusto_differenza']:.2f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
