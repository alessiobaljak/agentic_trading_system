"""Prova 212 (DUECENTODODICESIMA.md, regole 3f40965): F5 con piu' peso sulle monete dove il segnale e' piu' forte (A tre livelli, B continua).
Solo sviluppo (research/VAULT.md). Motore = quello della 174 (come la 186 e la 206).
Uso: python3 -m research.programma7.duecentododicesima [cancello|prova]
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
RIS = QUI / "risultati_duecentododicesima"
SEME = 212
ID = "duecentododicesima"
N_MESC = 200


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
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    # rango percentuale p di ct fra le monete dell'universo del lunedi' (stesso insieme e stesso rank di pesi_banda)
    P = np.full(ct.shape, np.nan)
    for k in range(ct.shape[0]):
        idx = np.flatnonzero(ps["U"][k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            continue
        P[k, idx] = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return pan, ps, ctx, P, sig, se, sc, te


def pesi_variante(W5, P, sig, nome, rng=None):
    """Pesi di A o B. Con rng: la forza si mescola fra le monete di ogni lato (controllo contro il caso)."""
    out = np.zeros_like(W5)
    for k in range(W5.shape[0]):
        for segno in (1.0, -1.0):
            lato = np.flatnonzero(W5[k] * segno > 0)      # ordine dei simboli
            if len(lato) == 0:
                continue
            forza = segno * (P[k, lato] - 0.5)
            w5 = np.abs(W5[k, lato])
            if rng is not None:
                forza = forza[rng.permutation(len(lato))]
            if nome == "A":
                if len(lato) < 3:
                    w = w5
                else:
                    ordine = np.argsort(forza, kind="stable")          # crescente, a parita' ordine dei simboli
                    mol = np.empty(len(lato))
                    for parte, m in zip(np.array_split(ordine, 3), (0.5, 1.0, 1.5)):
                        mol[parte] = m
                    w = w5 * mol
            else:
                w = forza / sig[k, lato]
            out[k, lato] = segno * w / w.sum()
    return out


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, P, sig, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    W5 = ctx["W5"]
    W = {"riferimento": W5, "A": pesi_variante(W5, P, sig, "A"), "B": pesi_variante(W5, P, sig, "B")}
    # ---------- cancello 0 ----------
    canc = {"settimane": len(righe)}
    attive = (np.abs(W5[righe]) > 0).any(axis=1)
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    for n in ("A", "B"):
        dist = 0.5 * np.abs(W[n][righe] - W5[righe]).sum(axis=1)
        canc[n] = {"distanza_media_da_F5_tutte_le_settimane": float(dist.mean()), "distanza_media_settimane_con_posizioni": float(dist[attive].mean()),
                   "monete_lungo_medie": float((W[n][righe] > 0).sum(axis=1)[attive].mean()), "monete_corto_medie": float((W[n][righe] < 0).sum(axis=1)[attive].mean()),
                   "giro_medio_settimanale_peso": float(giro(W[n]).mean())}
    canc["F5"] = {"monete_lungo_medie": float((W5[righe] > 0).sum(axis=1)[attive].mean()), "monete_corto_medie": float((W5[righe] < 0).sum(axis=1)[attive].mean()),
                  "giro_medio_settimanale_peso": float(giro(W5).mean())}
    canc["somma_lati_ok"] = bool(all(np.allclose(W[n][righe][attive].clip(min=0).sum(axis=1), 1) and np.allclose(-W[n][righe][attive].clip(max=0).sum(axis=1), 1) for n in ("A", "B")))
    canc["stesse_monete_di_F5"] = bool(all(((W[n] != 0) == (W5 != 0)).all() for n in ("A", "B")))
    canc["esito"] = "FERMA" if min(canc["A"]["distanza_media_da_F5_tutte_le_settimane"], canc["B"]["distanza_media_da_F5_tutte_le_settimane"]) < 0.05 else "passa"
    canc["nota"] = "esito FERMA se almeno una variante e' sotto il 5%; sotto, esito per variante"
    canc["per_variante"] = {n: ("quasi F5: si ferma" if canc[n]["distanza_media_da_F5_tutte_le_settimane"] < 0.05 else "passa") for n in ("A", "B")}
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log(f"[cancello 0] {json.dumps(canc, default=b.conv)[:900]}")
    if modo == "cancello":
        return 0
    nomi = [n for n in ("A", "B") if canc["per_variante"][n] == "passa"]
    pc = {"m": 1.0, "esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "spese": "a limite (0,02%) poi a mercato (0,05%)",
          "periodo": "2021-01-04..2024 (sviluppo)"}
    par = {"riferimento": pc | {"pesi": "inverso volatilita 30 giorni (F5)"},
           "A": pc | {"pesi": "F5 x0,5/x1/x1,5 per terzi di forza, lato a somma 1"},
           "B": pc | {"pesi": "forza (p-0,5 o 0,5-p) / volatilita 30 giorni, lato a somma 1"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, info = {}, {}
    for nome in ["riferimento"] + nomi:
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=W[nome]), 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controllo contro il caso: 200 rimescolamenti per variante ----------
    mesc = {}
    for nome in nomi:
        rng = np.random.default_rng(SEME)
        sh = []
        tv = time.time()
        for i in range(N_MESC):
            Wm = pesi_variante(W5, P, sig, nome, rng)
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            d = d.loc[d.index >= se.INIZIO]
            sh.append(float(te.numeri_settimana(d["netto"])["sharpe"]))
            if i % 20 == 19:
                log(f"[mescolati {nome}] {i + 1}/{N_MESC} {time.time() - tv:.0f}s")
        sh = np.array(sh)
        s = info[nome]["sharpe_52"]
        mesc[nome] = {"sharpe_mescolati": sh.tolist(), "media": float(sh.mean()), "p95": float(np.percentile(sh, 95)),
                      "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s}
        (RIS / "mescolamenti.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    ex = ast.esame({f"212 {n}": ser[n] for n in nomi}, {f"212 {n}": mis(n) for n in nomi}, base=(serie_m, soli)) if nomi else None
    exr = ast.esame({"212 F5": ser["riferimento"]}, {"212 F5": mis("riferimento")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti": None if ex is None else {k: v for k, v in ex.items() if k != "gruppi"},
                                                 "F5": {k: v for k, v in exr.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["212 F5"]["in_vigore"]
    # ---------- contro F5 e condizioni ----------
    rif = ser["riferimento"]
    confr, esiti = {}, {}
    for nome in nomi:
        v = ser[nome]
        diff = (v - rif).to_numpy()
        ma = np.ones(len(v), bool)
        ma[int(np.argmax(diff))] = False
        comp_senza = float(np.prod(1 + v.to_numpy()[ma]) - 1)
        comp_rif_senza = float(np.prod(1 + rif.to_numpy()[ma]) - 1)
        pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
        iv = ex["candidate"][f"212 {nome}"]["in_vigore"]
        mi, mr = info[nome], info["riferimento"]
        c1 = mi["sharpe_52"] >= mr["sharpe_52"] + 0.10
        c2 = mi["discesa_max"] >= mr["discesa_max"] - 0.03
        anni_pos = sum(1 for x in pad.values() if x > 0)
        senza_diff = comp_senza > comp_rif_senza
        c3 = bool(anni_pos >= 3 and senza_diff)
        c4 = mesc[nome]["sharpe_variante"] > mesc[nome]["p95"]
        confr[nome] = {"condizioni": {"1_sharpe_piu_0,10": bool(c1), "2_discesa_non_oltre_3_punti": bool(c2), "3_diff_3_anni_su_4_e_senza_migliore": c3,
                                      "4_sopra_p95_mescolati": bool(c4)},
                       "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()),
                       "composto_senza_max_diff": comp_senza, "composto_rif_senza_max_diff": comp_rif_senza,
                       "diff_per_anno_composto": pad, "anni_con_diff_positiva": anni_pos,
                       "percentile_mescolati": mesc[nome]["percentile_della_variante"],
                       "esame_in_vigore": {k: iv[k] for k in CH}, "esame_F5_da_sola": {k: ivr[k] for k in CH}}
        confr[nome]["promettente"] = all(confr[nome]["condizioni"].values())
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in ["riferimento"] + nomi:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                   "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome != "riferimento":
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "t_differenza": confr[nome]["t_robusto_differenza"],
                     "condizioni": confr[nome]["condizioni"], "percentile_mescolati": mesc[nome]["percentile_della_variante"], "distanza_da_F5": canc[nome]["distanza_media_da_F5_tutte_le_settimane"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        if nome not in nomi:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"cancello0": canc[nome]}, "ferma_cancello0", note="sotto il 5% da F5", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti,
                                                     "mescolati": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_mescolati"} for n in mesc}}, indent=1, default=b.conv))
    for nome in nomi:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} t {c['t_robusto_differenza']:.2f} perc {c['percentile_mescolati']:.0f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
