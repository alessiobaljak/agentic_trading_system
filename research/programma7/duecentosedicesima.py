"""Prova 216 (DUECENTOSEDICESIMA.md): F5 con finestra del funding, banda, volatilita' e secondo ingrediente scelti ogni lunedi'
fra 135 combinazioni con le 52 settimane prima. A = la migliore (Sharpe), B = media dei pesi delle 10 migliori.
Solo sviluppo (research/VAULT.md). Motore = quello della 213 (A) e della 174.
Uso: python3 -m research.programma7.duecentosedicesima [cancello|prova]
"""
from __future__ import annotations

import itertools
import json
import math
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7 import duecentotredicesima as d13
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosedicesima"
SEME = 216
ID = "duecentosedicesima"
N_GIRI = 200
FINESTRE = (3, 7, 14, 21, 28)
BANDE = ((0.10, 0.30), (0.20, 0.40), (0.25, 0.50))
VOLS = (14, 30, 60)
INGR = ("nessuno", "rend7", "rend28")
COMB = list(itertools.product(FINESTRE, BANDE, VOLS, INGR))      # 135, ordine dell'elenco: finestra, banda, volatilita', ingrediente
assert len(COMB) == 135
IDX_F5 = COMB.index((7, (0.20, 0.40), 30, "nessuno"))


def sigma_w(pan, lun_idx, w):
    """Come ot.sigma_30 con la finestra w; la soglia dei giorni validi (20 su 30) scala: ceil(2w/3)."""
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1
    r = np.vstack([np.full((1, C.shape[1]), np.nan), r])
    nmin = math.ceil(2 * w / 3)
    out = np.full((len(lun_idx), C.shape[1]), np.nan)
    import warnings
    for k, m in enumerate(lun_idx):
        f = r[max(0, m - w): m]
        n = np.isfinite(f).sum(axis=0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            sd = np.nanstd(f, axis=0, ddof=1)
        out[k] = np.where((n >= nmin) & (sd > 0), sd, np.nan)
    return out


def funding_w(pan, lun_idx, w, se):
    if w == 7:
        return se.funding_7(pan, lun_idx)
    Fc = np.vstack([np.zeros((1, pan["funding"].shape[1])), np.cumsum(pan["funding"], axis=0)])
    out = np.round(Fc[lun_idx] - Fc[np.maximum(lun_idx - w, 0)], 12)
    out[lun_idx - w < 0] = np.nan
    return out


def rend_w(pan, lun_idx, g):
    C = pan["close"]
    out = np.full((len(lun_idx), C.shape[1]), np.nan)
    ok = lun_idx - 1 - g >= 0
    with np.errstate(all="ignore"):
        out[ok] = C[lun_idx[ok] - 1] / C[lun_idx[ok] - 1 - g] - 1
    return out


def pesi_banda_p(ct, U, sig, entra, resta, te):
    """Identica a vq.pesi_banda (ventiquattresima.py) con ENTRA e RESTA come parametri."""
    W, S = ct.shape
    out = np.zeros((W, S))
    lunghi, corti = set(), set()
    for k in range(W):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            lunghi, corti = set(), set()
            continue
        pr = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - resta} | {j for j, p in rango.items() if p > 1 - entra}
        corti = {j for j in corti if rango.get(j, 1) <= resta} | {j for j, p in rango.items() if p <= entra}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def segnale(S, rend, sig, U):
    """ct = rango(-S)*0,5 + rango(-rendimento)*0,5 sulle monete dell'universo con tutto finito; nessuno: -S dove sig e' finita."""
    if rend is None:
        return np.where(np.isfinite(sig), -S, np.nan)
    ct = np.full(S.shape, np.nan)
    for k in range(S.shape[0]):
        idx = np.flatnonzero(U[k] & np.isfinite(S[k]) & np.isfinite(rend[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) == 0:
            continue
        r1 = pd.Series(-S[k, idx]).rank(pct=True).to_numpy()
        r2 = pd.Series(-rend[k, idx]).rank(pct=True).to_numpy()
        ct[k, idx] = 0.5 * r1 + 0.5 * r2
    return ct


def tutti_i_pesi(pan, ps, lun, se, te):
    U = ps["U"]
    sg = {w: sigma_w(pan, lun, w) for w in VOLS}
    Sw = {w: funding_w(pan, lun, w, se) for w in FINESTRE}
    rd = {"rend7": rend_w(pan, lun, 7), "rend28": rend_w(pan, lun, 28)}
    cache_ct = {}
    Wc = np.zeros((len(COMB),) + ps["R"].shape)
    for i, (w, (en, re), v, ing) in enumerate(COMB):
        key = (w, v, ing)
        if key not in cache_ct:
            cache_ct[key] = segnale(Sw[w], None if ing == "nessuno" else rd[ing], sg[v], U)
        Wc[i] = pesi_banda_p(cache_ct[key], U, sg[v], en, re, te)
    return Wc


def scelta(Gm, ha):
    """Per ogni lunedi' k >= k0: Sharpe di ogni combinazione sulle 52 settimane prima di k. k0 = primo lunedi' con almeno 52 settimane
    di posizioni di F5 prima (come la 213); prima: F5."""
    K = Gm.shape[1]
    SH = np.full((K, Gm.shape[0]), np.nan)
    k0 = None
    for k in range(K):
        if k < 52 or ha[:k].sum() < 52:
            continue
        if k0 is None:
            k0 = k
        w = Gm[:, k - 52:k]
        sd = w.std(axis=1, ddof=1)
        with np.errstate(all="ignore"):
            SH[k] = np.where(sd > 0, w.mean(axis=1) / sd, -np.inf)
    return SH, k0


def lati_a_uno(x):
    out = np.zeros_like(x)
    p, n = x.clip(min=0), x.clip(max=0)
    if p.sum() > 0:
        out += p / p.sum()
    if n.sum() < 0:
        out += n / (-n.sum())
    return out


def pesi_A(Wc, SH, k0, i_rif):
    K = Wc.shape[1]
    sc_ = np.full(K, i_rif)
    W = Wc[i_rif].copy()
    for k in range(k0, K):
        sc_[k] = int(np.argmax(SH[k]))          # a parita' la prima
        W[k] = Wc[sc_[k], k]
    return W, sc_


def pesi_B(Wc, SH, k0, i_rif):
    K = Wc.shape[1]
    W = Wc[i_rif].copy()
    for k in range(k0, K):
        top = np.argsort(-SH[k], kind="stable")[:10]
        W[k] = lati_a_uno(Wc[top, k].mean(axis=0))
    return W


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, P, sig, S7, lun, se, sc, te = d13.prepara()
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anni_tot = len(righe) * 7 / 365.25
    an = d13.anni_di(lg)
    W5 = ctx["W5"]
    Wc = tutti_i_pesi(pan, ps, lun, se, te)
    assert np.array_equal(Wc[IDX_F5], W5), "la combinazione F5 non riproduce F5"
    log(f"[pesi] 135 combinazioni, F5 identica {time.time()-t0:.0f}s")
    R, F, costo = ps["R"], ps["F"], ctx["costo"]
    Gm = np.array([te.conto(Wc[i], R, F, costo)["netto"].to_numpy() for i in range(len(COMB))])
    ha = (np.abs(W5) > 0).any(axis=1)
    SH, k0 = scelta(Gm, ha)
    log(f"[scelta] k0 riga {k0} giorno {int(lun_all[k0])}; inizio giudizio riga {int(righe[0])}; {time.time()-t0:.0f}s")
    WA, scA = pesi_A(Wc, SH, k0, IDX_F5)
    WB = pesi_B(Wc, SH, k0, IDX_F5)
    W = {"riferimento": W5, "A": WA, "B": WB}
    # ---------- cancello 0 ----------
    canc = {"settimane": len(righe), "k0": int(k0), "k0_giorno": int(lun_all[k0]), "k0_prima_del_giudizio": bool(k0 <= righe[0])}
    attive = (np.abs(W5[righe]) > 0).any(axis=1)
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    for n in ("A", "B"):
        dist = 0.5 * np.abs(W[n][righe] - W5[righe]).sum(axis=1)
        mv, m5 = W[n][righe] != 0, W5[righe] != 0
        stesso = ((np.sign(W[n][righe]) == np.sign(W5[righe])) & mv & m5).sum()
        canc[n] = {"distanza_media_da_F5_tutte_le_settimane": float(dist.mean()), "distanza_media_settimane_con_posizioni": float(dist[attive].mean()),
                   "distanza_media_dal_k0": float(dist[righe >= k0].mean()),
                   "giro_medio_settimanale_peso": float(giro(W[n]).mean()),
                   "quota_monete_stesso_lato_di_F5": float(stesso / max(1, mv.sum())), "quota_monete_di_F5_nella_variante": float((mv & m5).sum() / max(1, m5.sum()))}
    canc["F5"] = {"giro_medio_settimanale_peso": float(giro(W5).mean())}
    sg = scA[righe]
    dopo = scA[k0:]
    canc["A"]["combinazioni_diverse_scelte_dal_k0"] = int(len(np.unique(dopo)))
    canc["A"]["cambi_dal_k0"] = int((np.diff(dopo) != 0).sum())
    canc["A"]["quota_settimane_con_cambio_dal_k0"] = float((np.diff(dopo) != 0).mean())
    canc["A"]["quota_F5_scelta_dal_k0"] = float((dopo == IDX_F5).mean())
    canc["A"]["combinazioni_diverse_nel_giudizio"] = int(len(np.unique(sg)))
    sing = np.array([te.numeri_settimana(pd.Series(Gm[i][righe]))["sharpe"] for i in range(len(COMB))])
    quota = float((sing > sing[IDX_F5]).mean() * 100)
    canc["135_singole"] = {"sharpe_F5": float(sing[IDX_F5]), "percentuale_sopra_F5": quota, "F5_fra_prime_5pct": bool(quota <= 5.0),
                           "min": float(sing.min()), "p25": float(np.percentile(sing, 25)), "mediana": float(np.median(sing)), "p75": float(np.percentile(sing, 75)),
                           "p95": float(np.percentile(sing, 95)), "max": float(sing.max()), "migliore": [str(COMB[int(np.argmax(sing))])]}
    canc["somma_lati_ok"] = bool(all(np.allclose(W[n][righe][attive].clip(min=0).sum(axis=1), 1) and np.allclose(-W[n][righe][attive].clip(max=0).sum(axis=1), 1) for n in ("A", "B")))
    canc["per_variante"] = {n: ("quasi F5: si ferma" if canc[n]["distanza_media_da_F5_tutte_le_settimane"] < 0.05 else "passa") for n in ("A", "B")}
    canc["per_variante"]["A"] = canc["per_variante"]["A"] if canc["A"]["combinazioni_diverse_scelte_dal_k0"] > 1 else "sempre la stessa: si ferma"
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    pd.DataFrame({"giorno": lun_all, "combinazione_A": scA, "descrizione": [str(COMB[i]) for i in scA]}).iloc[righe].to_csv(RIS / "scelte_A.csv", index=False)
    pd.DataFrame({"combinazione": [str(c) for c in COMB], "sharpe_da_sola_sviluppo": sing}).to_csv(RIS / "sharpe_135_singole.csv", index=False)
    log(f"[cancello 0] {json.dumps(canc, default=b.conv)[:1500]}")
    if modo == "cancello":
        return 0
    nomi = [n for n in ("A", "B") if canc["per_variante"][n] == "passa"]
    pc = {"esposizione": "200%", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": "2021-01-04..2024 (sviluppo)", "combinazioni": 135,
          "selezione": "Sharpe sulle 52 settimane prima (te.conto netto), prima del k0 = F5"}
    par = {"riferimento": pc | {"pesi": "F5 (7 giorni, 20/40, sigma 30, nessuno)"},
           "A": pc | {"pesi": "la combinazione col Sharpe piu' alto"}, "B": pc | {"pesi": "media dei pesi delle 10 migliori, lati a somma 1"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, info = {}, {}
    for nome in ["riferimento"] + nomi:
        tv = time.time()
        try:
            dd = b.conta(dict(ctx, W5=W[nome]), 1.0)
            dd = dd.loc[dd.index >= se.INIZIO].copy()
            assert len(dd) == len(righe)
            x = dd["netto"]
            vault.controlla_serie(x, "settimane")
            dd.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = d13.anni_di(dd.index)
            m |= {"spese_annue": float(dd["spese"].mean() * 52), "funding_annuo": float(dd["funding"].mean() * 52), "giro_medio": float(dd["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(dd["spese"].sum() / dd["giro"].sum()),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(dd["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(dd["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controlli contro il caso ----------
    mesc = {}

    def sh_di(Wm):
        dd = b.conta(dict(ctx, W5=Wm), 1.0)
        return float(te.numeri_settimana(dd.loc[dd.index >= se.INIZIO]["netto"])["sharpe"])
    K = len(W5)
    for nome in nomi:
        sh, tv = [], time.time()
        for i in range(N_GIRI):
            rng = np.random.default_rng(SEME + i)
            Wm = Wc[IDX_F5].copy()
            for k in range(k0, K):
                if nome == "A":
                    Wm[k] = Wc[int(rng.integers(0, len(COMB))), k]
                else:
                    Wm[k] = lati_a_uno(Wc[rng.choice(len(COMB), 10, replace=False), k].mean(axis=0))
            sh.append(sh_di(Wm))
            if i % 20 == 19:
                log(f"[controlli {nome}] {i + 1}/{N_GIRI} {time.time() - tv:.0f}s")
        sh = np.array(sh)
        s = info[nome]["sharpe_52"]
        mesc[nome] = {"sharpe_controlli": sh.tolist(), "media": float(sh.mean()), "p50": float(np.percentile(sh, 50)), "p95": float(np.percentile(sh, 95)),
                      "massimo": float(sh.max()), "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s}
        (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    ex = ast.esame({f"216 {n}": ser[n] for n in nomi}, {f"216 {n}": mis(n) for n in nomi}, base=(serie_m, soli)) if nomi else None
    exr = ast.esame({"216 F5": ser["riferimento"]}, {"216 F5": mis("riferimento")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti": None if ex is None else {k: v for k, v in ex.items() if k != "gruppi"},
                                                 "F5": {k: v for k, v in exr.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["216 F5"]["in_vigore"]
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
        iv = ex["candidate"][f"216 {nome}"]["in_vigore"]
        mi, mr = info[nome], info["riferimento"]
        c1 = mi["sharpe_52"] >= mr["sharpe_52"] + 0.10
        c2 = mi["discesa_max"] >= mr["discesa_max"] - 0.03
        anni_pos = sum(1 for x in pad.values() if x > 0)
        c3 = bool(anni_pos >= 3 and comp_senza > comp_rif_senza)
        c4 = mesc[nome]["sharpe_variante"] > mesc[nome]["p95"]
        c5 = canc["per_variante"][nome] == "passa"
        confr[nome] = {"condizioni": {"1_sharpe_piu_0,10": bool(c1), "2_discesa_non_oltre_3_punti": bool(c2), "3_diff_3_anni_su_4_e_senza_migliore": c3,
                                      "4_sopra_p95_controlli": bool(c4), "5_cancello0": bool(c5)},
                       "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()),
                       "composto_senza_max_diff": comp_senza, "composto_rif_senza_max_diff": comp_rif_senza,
                       "diff_per_anno_composto": pad, "anni_con_diff_positiva": anni_pos,
                       "percentile_controlli": mesc[nome]["percentile_della_variante"],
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
                     "condizioni": confr[nome]["condizioni"], "percentile_controlli": mesc[nome]["percentile_della_variante"], "distanza_da_F5": canc[nome]["distanza_media_da_F5_tutte_le_settimane"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        if nome not in nomi:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"cancello0": canc[nome]}, "ferma_cancello0", note="cancello 0 non passato", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in nomi:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} t {c['t_robusto_differenza']:.2f} perc {c['percentile_controlli']:.0f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
