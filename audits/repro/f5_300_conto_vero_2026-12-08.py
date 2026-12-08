"""Audit di F5 al 300% sul conto vero (8 dicembre 2026, backtest-auditor).

F5 = prova 24 con le parita' corrette; al 300% i pesi di `ventiquattresima.pesi_banda` per 1,5 (prova 174, variante A;
`bot/portafoglio/f5.py`, ``ESPOSIZIONE``), conto vero `bot/portafoglio/conto_vero.py` (somma dei pesi 3,0, 90% per moneta, stop
a -35% dal massimo con il pavimento al 65%, capitale = saldo dei future, circa 1.000 USDT).

Uso (dalla radice del repository):
  python3 -I audits/repro/f5_300_conto_vero_2026-12-08.py <parte> [--cache <cartella>]
Parti: rifai dati limiti stopmax conto esame sensi misure taglio parita tempi avanti minuti minuti2 partenze
(ordine: rifai prima, che fa le cache; minuti e minuti2 scaricano le candele da 1 minuto nella cache)
Ogni parte scrive solo `audits/repro/f5_300_conto_vero_2026-12-08_esito_<parte>.json`; le cache vanno nella cartella --cache
(mai `research/data/`). Le funzioni della prova 174 si importano e si chiamano senza il loro `main` (voce 11 del catalogo).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parte")
ARG.add_argument("--cache", default="/tmp/claude-0/s/070003159586/scratchpad/cache_f5_300_2026-12-08")
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)
assert "research/data" not in str(CACHE.resolve())

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import cinquantaseiesima as cs  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import sesta as se  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6.motore import MAKER, TAKER  # noqa: E402
from research.programma7 import centosettantaquattresima as c174  # noqa: E402
from research.programma7 import prima as pr  # noqa: E402

M = {"F5": 1.0, "A": 1.5, "B": 2.0}
H = 168
RIS174 = RADICE / "research/programma7/risultati_centosettantaquattresima"
RISCF = RADICE / "research/programma7/risultati_capitale_finale"
FILTRI = RADICE / "bot/portafoglio/filtri_conto_vero.json"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"f5_300_conto_vero_2026-12-08_esito_{parte}.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=c174.conv), encoding="utf-8")
    log("scritto", f.name)


def vecchio():
    """Lo script dell'audit del 27 novembre come modulo (le sue parti `taglio`, `parita`, `tempi`), con le uscite dirottate qui."""
    sys.argv = [sys.argv[0], "x", "--cache", str(CACHE / "vecchio")]
    spec = importlib.util.spec_from_file_location("f5vecchio", QUI / "f5_conto_vero_2026-11-27.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.salva = salva
    return m


# ---------------------------------------------------------------------------
# contesto, conti e candele orarie (una volta, in cache)
# ---------------------------------------------------------------------------
_CTX = {}


def ctx():
    if not _CTX:
        _CTX.update(c174.contesto())
    return _CTX


def righe_di(lun_all, tutte=False):
    if tutte:
        r = np.flatnonzero(lun_all >= se.INIZIO)
    else:
        r = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all < pr.FINE))
    return r


def conti(tutte=False):
    f = CACHE / f"conti_{'tutte' if tutte else '300'}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    c = ctx()
    lun_all = c["lunedi"]
    righe = righe_di(lun_all, tutte)
    nrow = int(righe[-1]) + 1
    out = {}
    for k, m in M.items():
        d = c174.conta(c, m, nrow)
        x = d.iloc[righe[0]:nrow].copy()
        x.attrs["ordini"] = d.attrs["ordini"]
        out[k] = x
    pd.to_pickle(out, f)
    return out


def orari(tutte=False):
    f = CACHE / f"orari_{'tutte' if tutte else '300'}.pkl"
    if f.exists():
        with open(f, "rb") as h:
            return pickle.load(h)
    c = ctx()
    lun_all = c["lunedi"]
    righe = righe_di(lun_all, tutte)
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(c, righe, lg, anno)
    with open(f, "wb") as h:
        pickle.dump((G, st), h)
    return G, st


def aperture(m, righe, lg):
    c = ctx()
    W5, simboli, costo = c["W5"], c["simboli"], c["costo"]
    f = CACHE / f"aperture_{m}_{len(righe)}.pkl"
    cache = pd.read_pickle(f) if f.exists() else {}

    def g(k):
        if k not in cache:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * m])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=c["ore"])
            cache[k] = float(s[1])
            pd.to_pickle(cache, f)
        return cache[k]
    return g


def simula_m(m, tutte=False, stop=True, attesa="lunedi", d=None, soglia=None):
    c = ctx()
    lun_all = c["lunedi"]
    righe = righe_di(lun_all, tutte)
    lg = lun_all[righe]
    G, _ = orari(tutte)
    if d is None:
        nrow = int(righe[-1]) + 1
        if m in M.values():
            d = conti(tutte)[[k for k, v in M.items() if v == m][0]]
        else:
            d = c174.conta(c, m, nrow).iloc[righe[0]:nrow].copy()
    vecchia = c174.SOGLIA_STOP
    if soglia is not None:
        c174.SOGLIA_STOP = soglia
    try:
        s = c174.simula(c, righe, lg, G, d, m, stop, attesa, aperture(m, righe, lg))
    finally:
        c174.SOGLIA_STOP = vecchia
    return s, righe, lg, d


# ---------------------------------------------------------------------------
# rifai: la prova 174 rifatta sui dati di oggi e il capitale finale
# ---------------------------------------------------------------------------

def parte_rifai():
    c = ctx()
    pan = c["pan"]
    out = {"pannello": [sc.data(pan["t0"]), sc.data(pan["t0"] + pan["close"].shape[0] - 1)]}
    sen = conti(False)
    for k in M:
        rif = pd.read_csv(RIS174 / f"settimane_{k}_senza_stop.csv.gz", index_col=0)["netto"]
        mio = sen[k]["netto"]
        cm = rif.index.intersection(mio.index)
        dif = (rif.loc[cm] - mio.loc[cm]).abs()
        out[f"{k}_senza_stop"] = {"settimane": [len(rif), len(mio), len(cm)], "differenza_massima": float(dif.max()),
                                 "oltre_1e-12": int((dif > 1e-12).sum()),
                                 "prime": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 1e-12].head(5).items()],
                                 "ordini_[variazioni,limite,senza_candele]": sen[k].attrs["ordini"]}
    G, stc = orari(False)
    out["candele_300"] = {k: v for k, v in stc.items() if k != "per_anno"}
    for k, m in M.items():
        s, righe, lg, d = simula_m(m)
        rif = pd.read_csv(RIS174 / f"settimane_{k}.csv.gz", index_col=0)["netto"]
        mio = pd.Series(s["rit"], index=lg)
        dif = (rif - mio.reindex(rif.index)).abs()
        out[f"{k}_con_stop"] = {"differenza_massima": float(dif.max()), "oltre_1e-12": int((dif > 1e-12).sum()),
                               "prime": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 1e-12].head(5).items()],
                               "composto": float(s["capitale"][-1] - 1), "stop": [(e["data"], e["ora"], e["conto_dopo"]) for e in s["eventi"]],
                               "liq1": len(s["liq1"]), "liq25": len(s["liq25"])}
        log(k, out[f"{k}_con_stop"]["differenza_massima"], out[f"{k}_con_stop"]["composto"])
    # le serie lunghe (fino all'ultima settimana intera del pannello di oggi) contro il capitale finale
    sen2 = conti(True)
    G2, stc2 = orari(True)
    out["candele_tutte"] = {k: v for k, v in stc2.items() if k != "per_anno"}
    for k, m in M.items():
        s, righe, lg, d = simula_m(m, tutte=True)
        mio = pd.Series(s["rit"], index=lg)
        for tipo in ("con", "senza"):
            f = RISCF / f"settimane_F5_{k}_{tipo}_stop.csv.gz"
            rif = pd.read_csv(f, index_col=0)["netto"]
            x = mio if tipo == "con" else sen2[k]["netto"]
            cm = rif.index.intersection(x.index)
            dif = (rif.loc[cm] - x.loc[cm]).abs()
            out[f"capitale_finale_{k}_{tipo}_stop"] = {
                "settimane_rif": [sc.data(int(rif.index[0])), sc.data(int(rif.index[-1])), len(rif)],
                "settimane_oggi": [sc.data(int(x.index[0])), sc.data(int(x.index[-1])), len(x)],
                "differenza_massima": float(dif.max()), "oltre_1e-12": int((dif > 1e-12).sum()),
                "prime": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 1e-12].head(8).items()],
                "capitale_da_1000_rif": float(1000 * np.prod(1 + rif.to_numpy())),
                "capitale_da_1000_oggi_stesse_settimane": float(1000 * np.prod(1 + x.loc[cm].to_numpy())),
                "capitale_da_1000_oggi_tutte": float(1000 * np.prod(1 + x.to_numpy()))}
        out[f"capitale_finale_{k}_stop_oggi"] = [(e["data"], e["ora"], e["conto_dopo"]) for e in s["eventi"]]
    salva("rifai", out)


# ---------------------------------------------------------------------------
# A. dati: buchi, funding stimato, monete ferme, candele orarie, valori anomali, dentro le settimane tenute
# ---------------------------------------------------------------------------

def parte_dati():
    c = ctx()
    pan, W5, R, simboli = c["pan"], c["W5"], c["R"], c["simboli"]
    lun_all = c["lunedi"]
    t0 = pan["t0"]
    out = {}
    for nome, tutte in (("300", False), ("tutte", True)):
        righe = righe_di(lun_all, tutte)
        Cl, Op, QV = pan["close"], pan["open"], pan["quote_volume"]
        FS = np.asarray(pan.get("funding_stimato")) if pan.get("funding_stimato") is not None else None
        buchi, ferme, stimato_segnale, stimato_tenuta, peso_st, anomalie = [], [], 0, 0, 0.0, []
        tenute = 0
        per_anno_st = {}
        for k in righe:
            g = int(lun_all[k]) - t0
            for j in np.flatnonzero(W5[k]):
                tenute += 1
                sett = slice(g, g + 7)
                if not np.isfinite(Cl[sett, j]).all() or not np.isfinite(Op[sett, j]).all():
                    buchi.append((sc.data(int(lun_all[k])), simboli[j], int((~np.isfinite(Cl[sett, j])).sum())))
                qv = QV[sett, j]
                if np.isfinite(qv).any() and (np.nan_to_num(qv, nan=1.0) == 0).any():
                    ferme.append((sc.data(int(lun_all[k])), simboli[j], int((np.nan_to_num(qv, nan=1.0) == 0).sum())))
                if FS is not None:
                    a = int(FS[g - 7:g, j].sum())
                    b_ = int(FS[sett, j].sum())
                    if a or b_:
                        anno = int(pd.to_datetime(int(lun_all[k]) * 86400, unit="s").year)
                        per_anno_st[anno] = per_anno_st.get(anno, 0) + 1
                        peso_st += abs(W5[k, j])
                    stimato_segnale += a
                    stimato_tenuta += b_
                r = R[k, j]
                if np.isfinite(r) and (r > 1.0 or r < -0.5):
                    anomalie.append((sc.data(int(lun_all[k])), simboli[j], float(W5[k, j]), float(r)))
        out[nome] = {"settimane": len(righe), "periodo": [sc.data(int(lun_all[righe[0]])), sc.data(int(lun_all[righe[-1]]))],
                     "monete_settimana_tenute": tenute,
                     "buchi_nella_settimana_tenuta": {"n": len(buchi), "elenco": buchi[:30]},
                     "giorni_a_volume_zero_tenuti": {"n": len(ferme), "elenco": ferme[:30]},
                     "funding_stimato": {"giorni_moneta_nel_segnale_7g": stimato_segnale, "giorni_moneta_nella_tenuta": stimato_tenuta,
                                         "monete_settimana_toccate_per_anno": per_anno_st,
                                         "peso_medio_per_settimana_toccato": peso_st / len(righe)},
                     "rendimenti_settimanali_anomali_(>+100%_o_<-50%)": {"n": len(anomalie), "elenco": anomalie[:40]}}
    # giorni mancanti nelle candele giornaliere per le monete mai tenute (sola lettura)
    from research.programma6 import buchi_archivio as ba
    righe = righe_di(lun_all, True)
    usate = np.flatnonzero((W5[righe] != 0).any(axis=0))
    mancanti = {}
    for j in usate:
        base, _, _ = sc.simbolo_base(simboli[j])
        try:
            gm = ba.giorni_mancanti(base, se.INIZIO - 40)
        except Exception as exc:  # noqa: BLE001
            gm = [f"errore {type(exc).__name__}"]
        if gm:
            mancanti[simboli[j]] = [sc.data(int(x)) if isinstance(x, (int, np.integer)) else x for x in gm[:10]] + ([f"... {len(gm)}"] if len(gm) > 10 else [])
    out["giorni_mancanti_candele_giornaliere"] = {"monete_tenute": int(len(usate)), "monete_con_buchi": len(mancanti), "elenco": dict(list(mancanti.items())[:40])}
    # ultima ora delle candele orarie per le monete tenute nelle ultime 6 settimane
    ult = righe[-6:]
    ore_fine = {}
    for j in np.flatnonzero((W5[ult] != 0).any(axis=0)):
        b = c["ore"](simboli[j])
        ore_fine[simboli[j]] = pd.to_datetime(int(b.index.max()) * 3600, unit="s").strftime("%Y-%m-%d %H") if not b.empty else "nessuna"
    vals = pd.Series(ore_fine)
    out["candele_orarie_ultime_6_settimane"] = {"monete": len(vals), "ultima_ora_minima": vals.min(), "ultima_ora_massima": vals.max(),
                                                "conteggio_per_ultima_ora": vals.value_counts().head(8).to_dict()}
    # orario: la chiusura dell'ora 167 contro il rendimento della settimana (UTC e ordine delle candele)
    G, stc = orari(True)
    out["chiusura_ora_167_contro_R"] = {"media": stc["differenza_chiusura_ora167_e_R_media"], "massima": stc["differenza_chiusura_ora167_e_R_massima"],
                                        "monete_settimana_senza_candele": stc["coppie"], "ore_mancanti_dentro": stc["ore_mancanti_dentro"]}
    salva("dati", out)


# ---------------------------------------------------------------------------
# C. limiti del conto vero, garanzia dentro la settimana e margine per le aperture del lunedi'
# ---------------------------------------------------------------------------

def parte_limiti():
    from bot.portafoglio import conto_vero as cv
    from bot.portafoglio import demo_binance as demo
    c = ctx()
    W5, R, simboli = c["W5"], np.nan_to_num(c["R"]), c["simboli"]
    lun_all = c["lunedi"]
    out = {"SOMMA_PESI_MASSIMA": cv.SOMMA_PESI_MASSIMA, "PESO_MASSIMO_MONETA": cv.PESO_MASSIMO_MONETA, "LEVA": cv.LEVA,
           "STOP_CONTO": cv.STOP_CONTO, "PAVIMENTO_RIPARTI": cv.PAVIMENTO_RIPARTI, "CAPITALE_MINIMO": cv.CAPITALE_MINIMO}
    for nome, m in (("A", 1.5), ("B", 2.0)):
        righe = righe_di(lun_all, True)
        rif, somme, pmax = [], [], []
        for k in righe:
            pesi = {simboli[j]: float(W5[k, j] * m) for j in np.flatnonzero(W5[k])}
            fuori = demo.pesi_fuori_dai_limiti(pesi, somma_massima=cv.SOMMA_PESI_MASSIMA, peso_massimo=cv.PESO_MASSIMO_MONETA)
            somme.append(sum(abs(v) for v in pesi.values()))
            pmax.append(max(abs(v) for v in pesi.values()))
            if fuori:
                rif.append((sc.data(int(lun_all[k])), fuori))
        out[f"{nome}_decisioni_rifiutate_dal_conto_vero"] = {"n": len(rif), "elenco": rif[:20], "somma_max": max(somme),
                                                            "somma_min": min(somme), "peso_moneta_max": max(pmax)}
    # garanzia e margine con m = 1,5 (A): a fine settimana, prima del ribilancio; aperture del lunedi'
    G, _ = orari(True)
    righe = righe_di(lun_all, True)
    m = 1.5
    fine_sett, disponibile, aperture_im, mancano, sopra100 = [], [], [], [], 0
    peggiore = []
    for q, k in enumerate(righe):
        nz, C, Lo, Hi = G[q]
        w = W5[k, nz] * m
        Vc = 1 + (C - 1) @ w
        val = C * np.abs(w)
        gar = val.sum(axis=1) / 5 / np.where(Vc > 0, Vc, np.nan)
        sopra100 += int((gar > 1).sum())
        fine_sett.append(float(gar[-1]))
        if q + 1 < len(righe):
            # posizioni alla fine della settimana (frazioni del conto a fine settimana) contro i pesi del lunedi' dopo
            pos = np.zeros(W5.shape[1])
            pos[nz] = w * C[-1] / Vc[-1]
            nuovi = W5[righe[q + 1]] * m
            aumenta = np.where(np.sign(nuovi) == np.sign(pos), np.maximum(np.abs(nuovi) - np.abs(pos), 0), np.abs(nuovi))
            aumenta = np.where(pos == 0, np.abs(nuovi), aumenta)
            im_pos = np.abs(pos).sum() / 5
            disp = 1 - im_pos
            im_ap = aumenta.sum() / 5
            disponibile.append(disp)
            aperture_im.append(im_ap)
            if im_ap > disp:
                mancano.append((sc.data(int(lun_all[righe[q + 1]])), round(float(disp), 3), round(float(im_ap), 3)))
        peggiore.append(float(gar.max()))
    fs = np.array(fine_sett)
    out["A_garanzia"] = {"a_fine_settimana_mediana": float(np.median(fs)), "a_fine_settimana_p95": float(np.quantile(fs, 0.95)),
                         "a_fine_settimana_max": float(fs.max()), "massimo_in_settimana_mediana": float(np.median(peggiore)),
                         "massimo_in_settimana_max": float(max(peggiore)), "ore_sopra_100_senza_stop": sopra100,
                         "margine_disponibile_lunedi_mediana": float(np.median(disponibile)),
                         "margine_disponibile_lunedi_min": float(np.min(disponibile)),
                         "margine_delle_aperture_mediana": float(np.median(aperture_im)),
                         "margine_delle_aperture_max": float(np.max(aperture_im)),
                         "lunedi_con_aperture_oltre_il_disponibile_se_mandate_prima_delle_riduzioni": {"n": len(mancano), "elenco": mancano[:20]},
                         "nota": "margine iniziale = valore / leva 5, in frazione del conto; ordini mandati in ordine alfabetico, tutti insieme (demo_binance.ribilancia)"}
    # liquidazione con margine di mantenimento piu' alto (5%) sul caso peggiore dell'ora, senza stop
    liq = {}
    for mm in (0.01, 0.025, 0.05, 0.10):
        n = 0
        el = []
        for q, k in enumerate(righe):
            nz, C, Lo, Hi = G[q]
            w = W5[k, nz] * m
            peg = np.where(w > 0, Lo, Hi)
            Vw = 1 + (peg - 1) @ w
            Pw = peg @ np.abs(w)
            if (Vw <= mm * Pw).any():
                n += 1
                el.append(sc.data(int(lun_all[k])))
        liq[f"{mm:.3f}"] = {"settimane": n, "elenco": el[:10]}
    out["A_liquidazione_caso_peggiore_senza_stop_capitale_del_lunedi"] = liq
    salva("limiti", out)


# ---------------------------------------------------------------------------
# stopmax: quanti stop al massimo se il bot (controllo ogni minuto) vedesse il caso peggiore dell'ora
# ---------------------------------------------------------------------------

def stop_su(Vser, cap, massimo, cap_fase, soglia=0.65):
    run_max = massimo
    for h in range(H):
        v = cap * Vser[h]
        run_max = max(run_max, v)
        if v <= max(soglia * run_max, soglia * cap_fase):
            return h, run_max
    return None, run_max


def parte_stopmax():
    """Rifa' lo stop di 174 con, per lo scatto, il valore nel caso peggiore dell'ora (minimi dei comprati e massimi dei venduti
    insieme): un limite alto degli stop che un controllo ogni minuto potrebbe vedere. Il massimo resta quello delle chiusure."""
    c = ctx()
    W5, costo = c["W5"], c["costo"]
    out = {}
    for nome, m in (("F5", 1.0), ("A", 1.5), ("B", 2.0)):
        s0, righe, lg, d = simula_m(m, tutte=True)
        G, _ = orari(True)
        lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
        ap = aperture(m, righe, lg)
        cap, massimo, cap_fase, fuori_fino, nuova = 1.0, 1.0, 1.0, -1, False
        eventi, candidate = [], []
        for k in range(len(righe)):
            if k < fuori_fino:
                continue
            if k == fuori_fino:
                cap_fase, massimo, nuova = cap, cap, True
            nz, C, Lo, Hi = G[k]
            w = W5[righe[k], nz] * m
            sp = ap(k) if (nuova and k > 0) else sp_n[k]
            nuova = False
            Vc = 1 + (C - 1) @ w - sp
            peg = np.where(w > 0, Lo, Hi)
            Vw = 1 + (peg - 1) @ w - sp
            # massimo sulle chiusure, scatto sul caso peggiore
            run_max = massimo
            h_stop = None
            for h in range(H):
                run_max = max(run_max, cap * Vc[h])
                if cap * Vw[h] <= max(0.65 * run_max, 0.65 * cap_fase):
                    h_stop = h
                    break
            hc, _ = stop_su(Vc, cap, massimo, cap_fase)
            if h_stop is not None and hc is None:
                candidate.append({"lunedi": sc.data(int(lg[k])), "ora": h_stop, "minimo_caso_peggiore_su_massimo": float(cap * Vw.min() / run_max)})
            if h_stop is None:
                cap *= 1 + lordo[k] - sp - fund[k]
                massimo = max(run_max, cap)
            else:
                # uscita prudente: al valore del caso peggiore di quell'ora
                chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
                r = (Vw[h_stop] - 1) - fund[k] * (h_stop + 1) / H - chius
                cap *= 1 + r
                D = int(lg[k]) + h_stop // 24
                fuori_fino = int(np.searchsorted(lg, c174.lun_ok(D + 3), side="left"))
                eventi.append({"lunedi": sc.data(int(lg[k])), "ora": h_stop, "conto_dopo": float(cap)})
        out[nome] = {"stop_con_le_chiusure_orarie_(174)": [(e["data"], e["ora"]) for e in s0["eventi"]],
                     "stop_sul_caso_peggiore": eventi, "n_caso_peggiore": len(eventi), "composto_caso_peggiore": float(cap - 1),
                     "composto_chiusure": float(s0["capitale"][-1] - 1),
                     "settimane_dove_solo_il_caso_peggiore_scatta": candidate[:40], "n_candidate": len(candidate)}
        log(nome, len(s0["eventi"]), len(eventi), len(candidate))
    salva("stopmax", out)


# ---------------------------------------------------------------------------
# conto: il conto vero simulato a 1.000 USDT con i filtri veri, il 300%, lo stop orario e la ripartenza della 174
# ---------------------------------------------------------------------------

def carica_filtri(simboli):
    f = json.loads(FILTRI.read_text(encoding="utf-8"))["filtri"]
    base = [sc.simbolo_base(s)[0] for s in simboli]
    vmin = np.array([float(f[b]["valore_minimo"]) if b in f else 5.0 for b in base])
    passo = np.array([float(f[b]["passo"]) if b in f else 0.0 for b in base])
    qmin = np.array([float(f[b]["quantita_minima"]) if b in f else 0.0 for b in base])
    return vmin, passo, qmin, np.array([b in f for b in base])


def ore_lunedi():
    """O00, H00, L00, O01 del lunedi' per ogni settimana e moneta (per il costo a limite), dalla stessa `es.ore_di`."""
    f = CACHE / "ore_lunedi.pkl"
    if f.exists():
        return pd.read_pickle(f)
    c = ctx()
    W5, simboli, lun = c["W5"], c["simboli"], c["lunedi"]
    S = W5.shape[1]
    Hd = {k: np.full((len(lun), S), np.nan) for k in ("O00", "H00", "L00", "O01")}
    for j in np.flatnonzero(np.abs(W5).sum(axis=0) > 0):
        b = c["ore"](simboli[j])
        if b.empty:
            continue
        for nome, ora, col in (("O00", 0, "open"), ("H00", 0, "high"), ("L00", 0, "low"), ("O01", 1, "open")):
            Hd[nome][:, j] = b[col].reindex(lun * 24 + ora).to_numpy()
    pd.to_pickle(Hd, f)
    return Hd


def simula_conto(m=1.5, capitale=1000.0, inizio=None, costi="limite", oltre=0.0, minimi=True, stop=True, fine=None,
                 soglia=0.65, filtri_scala=1.0):
    """Settimana per settimana come il conto vero: obiettivo = peso x m x valore del conto / prezzo d'apertura del lunedi'; variazione
    arrotondata verso zero al passo; saltata sotto la quantita' minima, e sotto il valore minimo salvo la chiusura intera (regola del
    bot, `demo_binance.ordine_saltato`). Costi: a limite (`cs.costo_limite` con ``oltre``), o a mercato. Dentro la settimana il valore
    ora per ora sulle chiusure delle candele a 1 ora (le monete senza candele restano ferme fino all'ora 167); stop come la 174 (65% del
    massimo delle ore o del capitale della fase), chiusura a mercato, fuori fino al primo lunedi' >= stop + 3 giorni, ripartenza dal vuoto."""
    c = ctx()
    pan, W5, simboli, costo = c["pan"], c["W5"], c["simboli"], c["costo"]
    lun = c["lunedi"]
    R = np.nan_to_num(c["R"])
    F = np.nan_to_num(c["F"])
    t0 = pan["t0"]
    S = W5.shape[1]
    vmin, passo, qmin, _ = carica_filtri(simboli)
    vmin = vmin * filtri_scala
    Hd = ore_lunedi()
    inizio = se.INIZIO if inizio is None else inizio
    righe = np.flatnonzero((lun >= inizio) & ((lun < fine) if fine is not None else True))
    prezzo = pan["open"][lun - t0]
    # candele orarie per ogni moneta usata (per lo stop)
    OH = _orari_per_moneta()
    q = np.zeros(S)
    E = float(capitale)
    massimo, cap_fase, fuori_fino = E, E, -1
    righe_out, eventi = [], []
    voluti = saltati = 0
    ripartenza = False
    for i, w in enumerate(righe):
        g = int(lun[w])
        if i < fuori_fino:
            righe_out.append({"lunedi": g, "netto": 0.0, "valore": E, "fuori": True})
            continue
        if i == fuori_fino:
            massimo, cap_fase, ripartenza = E, E, True
        p = prezzo[w]
        vivo = np.isfinite(p) & (p > 0)
        spese = 0.0
        morte = (q != 0) & ~vivo
        if morte.any():
            q[morte] = 0.0           # uscita implicita all'ultimo prezzo (gia' nel valore), costo trascurato qui
        obi = np.where(vivo, W5[w] * m * E / np.where(vivo, p, 1.0), 0.0)
        delta = obi - q
        da_fare = vivo & (np.abs(delta * np.nan_to_num(p)) > 1e-9)
        if minimi:
            qa_ = np.abs(delta)
            qr = np.where(passo > 0, np.floor(qa_ / np.where(passo > 0, passo, 1.0) + 1e-9) * passo, qa_)
            val = qr * np.nan_to_num(p)
            chiude = obi == 0
            ok = (qr > 0) & (qr >= qmin - 1e-12) & ((val >= vmin - 1e-9) | chiude)
            d = np.where(da_fare & ok, np.sign(delta) * qr, 0.0)
            # la chiusura intera chiude tutto (anche il resto sotto il passo)
            d = np.where(da_fare & ok & chiude, -q, d)
            voluti += int(da_fare.sum())
            saltati += int((da_fare & (d == 0)).sum())
        else:
            d = np.where(da_fare, delta, 0.0)
        dv = d * np.nan_to_num(p)
        if costi == "limite":
            O0, H0, L0, O1 = Hd["O00"][w], Hd["H00"][w], Hd["L00"][w], Hd["O01"][w]
            okh = np.isfinite(O0) & np.isfinite(H0) & np.isfinite(L0) & np.isfinite(O1) & (O0 > 0)
            compra = dv > 0
            with np.errstate(invalid="ignore", divide="ignore"):
                preso = np.where(compra, L0 < O0 * (1 - oltre), H0 > O0 * (1 + oltre))
                contro = np.where(compra, O1 / O0 - 1, 1 - O1 / O0)
            tasso = np.where(okh & preso, MAKER, np.where(okh, costo + np.nan_to_num(contro), costo))
        else:
            tasso = costo
        spese += float((np.abs(dv) * tasso).sum())
        q = q + d
        q = np.where(passo > 0, np.round(q / np.where(passo > 0, passo, 1.0)) * passo, q)
        q = np.where(np.abs(q * np.nan_to_num(p)) < 1e-9, 0.0, q)
        valore = np.where(vivo, q * np.nan_to_num(p), 0.0)
        tenute = np.flatnonzero(valore != 0)
        # percorso orario
        Cm = np.ones((H, len(tenute)))
        for qq, j in enumerate(tenute):
            a = OH.get(j)
            ok_ = False
            if a is not None:
                blocco = a.reindex(np.arange(g * 24, g * 24 + H)).to_numpy(float)
                o0 = blocco[0, 0]
                if np.isfinite(o0) and np.isfinite(blocco[:, 3]).any():
                    cc = pd.Series(blocco[:, 3]).ffill().fillna(o0).to_numpy()
                    Cm[:, qq] = cc / o0
                    ok_ = True
            if not ok_:
                Cm[H - 1, qq] = 1 + R[w, j]
        Vh = E - spese + (Cm - 1) @ valore[tenute]
        fund = float((valore * F[w]).sum())
        h_stop = None
        run_max = massimo
        if stop:
            for h in range(H):
                run_max = max(run_max, Vh[h])
                if Vh[h] <= max(soglia * run_max, soglia * cap_fase):
                    h_stop = h
                    break
        if h_stop is None:
            lordo = float((valore * R[w]).sum())
            netto = lordo - spese - fund
            Enew = E + netto
            # quantita' invariate; il valore del conto cambia
            massimo = max(run_max, Enew)
            righe_out.append({"lunedi": g, "netto": netto / E, "valore": Enew, "spese": spese / E, "funding": fund / E,
                              "lorda": float(np.abs(valore).sum() / E), "monete": int(len(tenute)), "fuori": False})
            E = Enew
        else:
            chius = float((np.abs(valore[tenute]) * Cm[h_stop] * costo[tenute]).sum())
            Enew = Vh[h_stop] - fund * (h_stop + 1) / H - chius
            righe_out.append({"lunedi": g, "netto": Enew / E - 1, "valore": Enew, "spese": (spese + chius) / E, "funding": fund / E,
                              "lorda": float(np.abs(valore).sum() / E), "monete": int(len(tenute)), "fuori": False})
            eventi.append({"lunedi": sc.data(g), "ora": int(h_stop), "prima": E, "dopo": Enew,
                           "pavimento_superato": bool(Vh[h_stop] < soglia * cap_fase)})
            E = Enew
            q = np.zeros(S)
            D = g + h_stop // 24
            fuori_fino = int(np.searchsorted(lun[righe], c174.lun_ok(D + 3), side="left"))
        ripartenza = False
        if E <= 0:
            break
    df = pd.DataFrame(righe_out).set_index("lunedi")
    df.attrs = {"voluti": voluti, "saltati": saltati, "eventi": eventi}
    return df


_OH = {}


def _orari_per_moneta():
    if not _OH:
        c = ctx()
        W5, simboli = c["W5"], c["simboli"]
        for j in np.flatnonzero(np.abs(W5).sum(axis=0) > 0):
            b = c["ore"](simboli[j])
            if not b.empty:
                _OH[j] = b[["open", "high", "low", "close"]]
    return _OH


def numeri(x: pd.Series) -> dict:
    v = x.astype(float).to_numpy()
    sd = v.std(ddof=1)
    eq = np.cumprod(1 + v)
    dd = eq / np.maximum.accumulate(eq) - 1
    anni = len(v) * 7 / 365.25
    return {"settimane": int(len(v)), "sharpe": float(v.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0,
            "composto": float(eq[-1] - 1), "annuo_composto": float(eq[-1] ** (1 / anni) - 1) if anni > 0 else 0.0,
            "discesa_max_fine_settimana": float(dd.min()), "peggiore": float(v.min()),
            "t": float(v.mean() / sd * math.sqrt(len(v))) if sd > 0 else 0.0}


def per_anno(x: pd.Series) -> dict:
    anni = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): round(float(np.prod(1 + x[anni == a].to_numpy()) - 1), 4) for a in sorted(set(anni))}


def parte_conto():
    out = {}
    casi = [
        ("1000_dal_2021_limite", dict(capitale=1000.0)),
        ("1000_dal_2021_limite_senza_minimi", dict(capitale=1000.0, minimi=False)),
        ("1000_dal_2021_limite_oltre_0,05%", dict(capitale=1000.0, oltre=0.0005)),
        ("1000_dal_2021_mercato", dict(capitale=1000.0, costi="mercato")),
        ("1000_dal_2021_limite_senza_stop", dict(capitale=1000.0, stop=False)),
        ("10000_dal_2021_limite", dict(capitale=10000.0)),
        ("1000_m1_dal_2021_limite", dict(capitale=1000.0, m=1.0)),
        ("1000_dal_2022_limite", dict(capitale=1000.0, inizio=sc.giorno(2022, 1, 3))),
        ("1000_dal_2024_limite", dict(capitale=1000.0, inizio=sc.giorno(2024, 1, 1))),
        ("1000_dal_2025_limite", dict(capitale=1000.0, inizio=sc.giorno(2025, 1, 6))),
        ("1000_dal_2025-09-29_limite", dict(capitale=1000.0, inizio=sc.giorno(2025, 9, 29))),
        ("1000_dal_2026_limite", dict(capitale=1000.0, inizio=sc.giorno(2026, 1, 5))),
        ("1000_dal_2026_mercato", dict(capitale=1000.0, inizio=sc.giorno(2026, 1, 5), costi="mercato")),
        ("650_dal_2026_limite", dict(capitale=650.0, inizio=sc.giorno(2026, 1, 5))),
    ]
    for nome, kw in casi:
        t = time.time()
        df = simula_conto(**kw)
        x = df["netto"]
        out[nome] = numeri(x) | {"per_anno": per_anno(x), "valore_finale": float(df["valore"].iloc[-1]),
                                 "dal": sc.data(int(df.index[0])), "al": sc.data(int(df.index[-1])),
                                 "stop": df.attrs["eventi"], "saltati_su_voluti": [df.attrs["saltati"], df.attrs["voluti"]],
                                 "spese_annue": float(df.loc[~df["fuori"], "spese"].mean() * 52) if "spese" in df else None,
                                 "lorda_media": float(df.loc[~df["fuori"], "lorda"].mean()) if "lorda" in df else None}
        if nome == "1000_dal_2021_limite":
            df.to_csv(CACHE / "conto_1000_A.csv")
        log(nome, f"{time.time() - t:.0f}s", round(out[nome]["sharpe"], 2), round(out[nome]["composto"], 2), len(df.attrs["eventi"]))
    # 300 settimane: confronto con la serie della 174 (senza minimi, stessi costi) per dire quanto costano i minimi
    salva("conto", out)


# ---------------------------------------------------------------------------
# E. esame (rifatto) e sensibilita'
# ---------------------------------------------------------------------------

def parte_esame():
    out = {}
    sett = {}
    mis = {}
    for k, m in M.items():
        s, righe, lg, d = simula_m(m)
        x = pd.Series(s["rit"], index=lg)
        anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
        sett[k] = x
        anni = len(x) * 7 / 365.25
        mis[k] = {**te.numeri_settimana(x), "annuo": float(s["capitale"][-1] ** (1 / anni) - 1),
                  "per_anno": {int(a): float(np.prod(1 + x.to_numpy()[anno == a]) - 1) for a in sorted(set(anno))}}
    ex = ast.esame({"174 A": sett["A"], "174 B": sett["B"]}, {"174 A": mis["A"], "174 B": mis["B"]})
    ex5 = ast.esame({"174 F5": sett["F5"]}, {"174 F5": mis["F5"]})
    for nome, ee, ch in (("A", ex, "174 A"), ("B", ex, "174 B"), ("F5", ex5, "174 F5")):
        out[nome] = ee["candidate"][ch]
    # i numeri committati della 174 per il confronto
    rif = json.loads((RIS174 / "esame.json").read_text())
    out["committato_A"] = rif["A_B"]["candidate"]["174 A"]["in_vigore"]
    salva("esame", out)


def parte_sensi():
    out = {}
    for m in (1.2, 1.35, 1.5, 1.65, 1.8):
        s, righe, lg, d = simula_m(m)
        x = pd.Series(s["rit"], index=lg)
        out[f"m={m}"] = numeri(x) | {"stop": len(s["eventi"]), "per_anno": per_anno(x), "liq1": len(s["liq1"])}
        log(m, out[f"m={m}"]["composto"], len(s["eventi"]))
    for soglia in (0.58, 0.615, 0.685, 0.72):
        s, righe, lg, d = simula_m(1.5, soglia=soglia)
        x = pd.Series(s["rit"], index=lg)
        out[f"A_stop_{round(1 - soglia, 3)}"] = numeri(x) | {"stop": len(s["eventi"]), "per_anno": per_anno(x)}
        log(soglia, out[f"A_stop_{round(1 - soglia, 3)}"]["composto"], len(s["eventi"]))
    for att in ("1", "28", "mai"):
        s, righe, lg, d = simula_m(1.5, attesa=att)
        x = pd.Series(s["rit"], index=lg)
        out[f"A_ripartenza_{att}"] = numeri(x) | {"stop": len(s["eventi"]), "per_anno": per_anno(x)}
    salva("sensi", out)


# ---------------------------------------------------------------------------
# D. misure: concentrazione, anni, climi, operazioni
# ---------------------------------------------------------------------------

def parte_misure():
    c = ctx()
    pan = c["pan"]
    out = {}
    btc_j = c["simboli"].index("BTCUSDT")
    for k, m in M.items():
        s, righe, lg, d = simula_m(m)
        x = pd.Series(s["rit"], index=lg)
        v = x.to_numpy()
        tot = float(np.prod(1 + v) - 1)
        logv = np.log1p(v)
        ordine = np.argsort(-v)
        top5 = float(logv[ordine[:5]].sum() / logv.sum())
        mesi = pd.Series(logv, index=pd.to_datetime(lg * 86400, unit="s")).resample("ME").sum()
        top3m = float(mesi.sort_values(ascending=False).iloc[:3].sum() / logv.sum())
        senza5 = float(np.prod(1 + np.delete(v, ordine[:5])) - 1)
        # clima di mercato: BTC delle 13 settimane prima del lunedi' (rialzo > +10%, ribasso < -10%, laterale altrimenti)
        Rb = np.nan_to_num(c["R"][:, btc_j])
        lun_all = c["lunedi"]
        clima = []
        for kk in righe:
            r13 = float(np.prod(1 + Rb[max(0, kk - 13):kk]) - 1)
            clima.append("rialzo" if r13 > 0.10 else ("ribasso" if r13 < -0.10 else "laterale"))
        clima = np.array(clima)
        per_clima = {cl: {"settimane": int((clima == cl).sum()), "media_settimana": float(v[clima == cl].mean()),
                          "sharpe": float(v[clima == cl].mean() / v[clima == cl].std(ddof=1) * math.sqrt(52))} for cl in ("rialzo", "ribasso", "laterale")}
        dn = np.minimum(v, 0)
        sortino = float(v.mean() * 52 / (math.sqrt((dn ** 2).mean()) * math.sqrt(52)))
        # durata della discesa piu' lunga (settimane sotto il massimo)
        eq = np.cumprod(1 + v)
        sotto = eq < np.maximum.accumulate(eq) - 1e-12
        lungo = cur = 0
        for z in sotto:
            cur = cur + 1 if z else 0
            lungo = max(lungo, cur)
        out[k] = numeri(x) | {"sortino": sortino, "discesa_piu_lunga_settimane": lungo, "quota_5_settimane_migliori_(log)": top5,
                              "quota_3_mesi_migliori_(log)": top3m, "composto_senza_le_5_migliori": senza5, "composto": tot,
                              "per_anno": per_anno(x), "per_clima": per_clima,
                              "spese_medie_settimana": float(s["spese"].mean()), "lordo_medio_settimana": float(d["lordo"].mean()),
                              "funding_incassato_medio_settimana": float(-d["funding"].mean()),
                              "giro_medio_settimana": float(d["giro"].mean()), "monete_medie": float(d["monete"].mean())}
    salva("misure", out)


# ---------------------------------------------------------------------------
# B e F con lo script del 27 novembre: taglio (sguardo nel futuro), parita' del bot, tempi d'entrata
# ---------------------------------------------------------------------------

def parte_taglio():
    vecchio().parte_taglio()


def parte_parita():
    vecchio().parte_parita()


def parte_tempi():
    vecchio().parte_tempi()


# ---------------------------------------------------------------------------
# avanti: la ricerca dal 26 ottobre contro il paper di F5 del bot (istantanee della macchina)
# ---------------------------------------------------------------------------

def parte_avanti():
    c = ctx()
    lun_all = c["lunedi"]
    out = {}
    da = sc.giorno(2026, 10, 26)
    righe = np.flatnonzero(lun_all >= da)
    nrow = int(righe[-1]) + 1
    for k, m in (("F5", 1.0), ("A", 1.5)):
        d = c174.conta(c, m, nrow).iloc[righe[0]:nrow]
        out[k] = {"settimane": [sc.data(int(i)) for i in d.index], "netto_limite": [round(float(v), 6) for v in d["netto"]],
                  "netto_mercato": [round(float(v), 6) for v in d["netto_mercato"]],
                  "composto_limite": float(np.prod(1 + d["netto"].to_numpy()) - 1),
                  "composto_mercato": float(np.prod(1 + d["netto_mercato"].to_numpy()) - 1),
                  "ordini_[variazioni,limite,senza_candele]": d.attrs.get("ordini")}
    pj = json.loads((RADICE / "research/programma6/paper/paper.json").read_text())
    out["paper_json_F5_settimane"] = pj.get("candidate", {}).get("F5", {}).get("settimane")
    out["nota"] = ("prima settimana con la deriva delle settimane prima (come paper.json); il bot e' partito vuoto il 26 ottobre; "
                   "paper del bot: 10.000 il 26 ottobre, 12.334,43 dopo il ribilancio del 7 dicembre (ops/results/0819-8dic-log-ribilancio-trecento.md:74), "
                   "12.069,69 l'8 dicembre 03:28 (0818)")
    salva("avanti", out)


PARTI = {"rifai": parte_rifai, "dati": parte_dati, "limiti": parte_limiti, "stopmax": parte_stopmax, "conto": parte_conto,
         "esame": parte_esame, "sensi": parte_sensi, "misure": parte_misure, "taglio": parte_taglio, "parita": parte_parita,
         "tempi": parte_tempi, "avanti": parte_avanti}


# ---------------------------------------------------------------------------
# minuti: lo stop del bot (controllo ogni minuto sul prezzo mark) nelle settimane in cui solo il caso peggiore dell'ora lo fa scattare
# ---------------------------------------------------------------------------

def _scarica_minuti(simbolo: str, giorno: str, tipo: str = "markPriceKlines"):
    """Le candele da 1 minuto di un giorno (archivio giornaliero pubblico di Binance) in una cartella della cache; None se non c'e'."""
    import io
    import urllib.request
    import zipfile
    cart = CACHE / "minuti" / tipo / simbolo
    cart.mkdir(parents=True, exist_ok=True)
    f = cart / f"{giorno}.csv"
    if f.exists():
        return pd.read_csv(f) if f.stat().st_size > 0 else None
    url = f"https://data.binance.vision/data/futures/um/daily/{tipo}/{simbolo}/1m/{simbolo}-1m-{giorno}.zip"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            dati = r.read()
    except Exception:  # noqa: BLE001
        f.write_text("")
        return None
    with zipfile.ZipFile(io.BytesIO(dati)) as z:
        testo = z.read(z.namelist()[0]).decode()
    righe = [x.split(",") for x in testo.strip().splitlines()]
    if righe and not righe[0][0].strip().lstrip("-").isdigit():
        righe = righe[1:]
    df = pd.DataFrame([[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in righe],
                      columns=["t", "open", "high", "low", "close"])
    df["t"] = np.where(df["t"] > 10 ** 14, df["t"] // 1000, df["t"])        # microsecondi dal 2025
    df.to_csv(f, index=False)
    return df


def parte_minuti():
    c = ctx()
    W5, simboli, costo = c["W5"], c["simboli"], c["costo"]
    m = 1.5
    s0, righe, lg, d = simula_m(m, tutte=True)
    G, _ = orari(True)
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    ap = aperture(m, righe, lg)
    # il percorso della 174 (stop sulle chiusure orarie), con lo stato di ogni settimana
    cap, massimo, cap_fase, fuori_fino, nuova = 1.0, 1.0, 1.0, -1, False
    candidate = []
    for k in range(len(righe)):
        if k < fuori_fino:
            continue
        if k == fuori_fino:
            cap_fase, massimo, nuova = cap, cap, True
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        sp = ap(k) if (nuova and k > 0) else sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        run, livelli, h_stop = massimo, [], None
        for h in range(H):
            run = max(run, cap * Vc[h])
            livelli.append(max(0.65 * run, 0.65 * cap_fase))
            if cap * Vc[h] <= livelli[-1]:
                h_stop = h
                break
        ultimo = H - 1 if h_stop is None else h_stop
        ore_sotto = [h for h in range(ultimo + 1) if cap * Vw[h] <= livelli[h]]
        # livello prima dell'ora (massimo delle chiusure fino all'ora prima): il controllo al minuto usa un livello almeno cosi' alto
        if ore_sotto and (h_stop is None or ore_sotto[0] < h_stop):
            candidate.append({"k": k, "lunedi": int(lg[k]), "ore": ore_sotto, "cap": cap, "massimo": massimo, "cap_fase": cap_fase,
                              "sp": float(sp), "nz": nz, "w": w, "h_stop_chiusure": h_stop})
        if h_stop is None:
            cap *= 1 + lordo[k] - sp - fund[k]
            massimo = max(run, cap)
        else:
            chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
            cap *= 1 + (Vc[h_stop] - 1) - fund[k] * (h_stop + 1) / H - chius
            D = int(lg[k]) + h_stop // 24
            fuori_fino = int(np.searchsorted(lg, c174.lun_ok(D + 3), side="left"))
    log("settimane candidate", len(candidate), [sc.data(x["lunedi"]) for x in candidate])
    out = {"candidate": []}
    for x in candidate:
        g = x["lunedi"]
        giorni = sorted({g + h // 24 for h in x["ore"]})
        # dal lunedi' 00:00 fino alla fine dell'ultimo giorno candidato: tutti i minuti (per il massimo corrente al minuto)
        tutti = list(range(g, max(giorni) + 1))
        t0 = g * 86400000
        t1 = (max(giorni) + 1) * 86400000
        minuti = np.arange(t0, t1, 60000)
        P = np.full((len(minuti), len(x["nz"])), np.nan)
        Pp = np.full((len(minuti), len(x["nz"])), np.nan)     # il caso peggiore del minuto
        fonte = {}
        for q, j in enumerate(x["nz"]):
            base = sc.simbolo_base(simboli[j])[0]
            parti = []
            usato = None
            for tipo in ("markPriceKlines", "klines"):
                parti = [_scarica_minuti(base, sc.data(gg), tipo) for gg in tutti]
                if all(p_ is not None and len(p_) for p_ in parti):
                    usato = tipo
                    break
            if usato is None:
                fonte[simboli[j]] = "nessuna"
                continue
            fonte[simboli[j]] = usato
            df = pd.concat(parti).drop_duplicates("t").set_index("t").sort_index()
            df = df.reindex(minuti).ffill()
            o0 = float(df["open"].iloc[0])
            P[:, q] = df["close"].to_numpy() / o0
            Pp[:, q] = (df["low"] if x["w"][q] > 0 else df["high"]).to_numpy() / o0
        manca = ~np.isfinite(P[0])
        # le monete senza minuti: la chiusura oraria della 174 (costante dentro l'ora)
        nz, C, Lo, Hi = G[x["k"]]
        ore_min = ((minuti - t0) // 3600000).astype(int)
        for q in np.flatnonzero(manca):
            P[:, q] = C[np.minimum(ore_min, H - 1), q]
            Pp[:, q] = P[:, q]
        V = x["cap"] * (1 + (P - 1) @ x["w"] - x["sp"])
        Vp = x["cap"] * (1 + (Pp - 1) @ x["w"] - x["sp"])
        run = np.maximum.accumulate(np.maximum(V, x["massimo"]))
        livello = np.maximum(0.65 * run, 0.65 * x["cap_fase"])
        sotto = np.flatnonzero(V <= livello)
        sotto_p = np.flatnonzero(Vp <= livello)
        primo = int(sotto[0]) if len(sotto) else None
        out["candidate"].append({
            "lunedi": sc.data(g), "ore_candidate": x["ore"][:10], "stop_sulle_chiusure_orarie_a_ora": x["h_stop_chiusure"],
            "monete": len(x["nz"]), "fonti": {k_: sum(1 for v in fonte.values() if v == k_) for k_ in ("markPriceKlines", "klines", "nessuna")},
            "peso_senza_minuti": float(np.abs(x["w"][manca]).sum()),
            "minimo_al_minuto_su_livello": float((V / livello).min()), "minuto_del_minimo": pd.to_datetime(int(minuti[int(np.argmin(V / livello))]), unit="ms").strftime("%Y-%m-%d %H:%M"),
            "stop_al_minuto": primo is not None,
            "primo_minuto_sotto": None if primo is None else pd.to_datetime(int(minuti[primo]), unit="ms").strftime("%Y-%m-%d %H:%M"),
            "valore_al_primo_minuto_sotto_su_inizio_settimana": None if primo is None else float(V[primo] / x["cap"]),
            "stop_con_il_peggiore_del_minuto": bool(len(sotto_p)),
            "minimo_peggiore_del_minuto_su_livello": float((Vp / livello).min())})
        log(out["candidate"][-1]["lunedi"], out["candidate"][-1]["stop_al_minuto"], round(out["candidate"][-1]["minimo_al_minuto_su_livello"], 3))
    out["nota"] = ("percorso della 174 (stop sulle chiusure orarie); per le settimane dove il caso peggiore dell'ora scende sotto il livello "
                   "dello stop e le chiusure no, il valore del conto minuto per minuto con il prezzo mark da 1 minuto (archivio giornaliero; "
                   "se manca, il prezzo scambiato), rapporti all'apertura del primo minuto del lunedi'; massimo corrente al minuto")
    salva("minuti", out)


PARTI["minuti"] = parte_minuti


def _percorso_minuti(g: int, giorni_fino: int, nz, w, simboli, Cora):
    """Valore (rapporto all'inizio della settimana, senza spese) minuto per minuto dal lunedi' g alle 00:00 alla fine del giorno
    ``giorni_fino``: prezzo mark da 1 minuto (o scambiato se manca), rapporti all'apertura del primo minuto; senza minuti, la chiusura
    oraria. Ritorna (minuti in ms, P (minuti x monete))."""
    t0 = g * 86400000
    t1 = (giorni_fino + 1) * 86400000
    minuti = np.arange(t0, t1, 60000)
    P = np.full((len(minuti), len(nz)), np.nan)
    for q, j in enumerate(nz):
        base = sc.simbolo_base(simboli[j])[0]
        for tipo in ("markPriceKlines", "klines"):
            parti = [_scarica_minuti(base, sc.data(gg), tipo) for gg in range(g, giorni_fino + 1)]
            if all(p_ is not None and len(p_) for p_ in parti):
                df = pd.concat(parti).drop_duplicates("t").set_index("t").sort_index().reindex(minuti).ffill()
                P[:, q] = df["close"].to_numpy() / float(df["open"].iloc[0])
                break
    ore_min = ((minuti - t0) // 3600000).astype(int)
    for q in np.flatnonzero(~np.isfinite(P[0])):
        P[:, q] = Cora[np.minimum(ore_min, H - 1), q]
    return minuti, P


def parte_minuti2():
    """Il percorso della 174 con lo stop controllato ogni minuto (come il bot) nelle settimane in cui il caso peggiore dell'ora scende
    sotto il livello: lì il valore minuto per minuto (prezzo mark), altrove le chiusure orarie. Stesse regole di uscita e ripartenza."""
    c = ctx()
    W5, simboli, costo = c["W5"], c["simboli"], c["costo"]
    out = {}
    for nome, m in (("A", 1.5), ("F5", 1.0)):
        s0, righe, lg, d = simula_m(m, tutte=True)
        G, _ = orari(True)
        lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
        ap = aperture(m, righe, lg)
        cap, massimo, cap_fase, fuori_fino, nuova = 1.0, 1.0, 1.0, -1, False
        rit = np.zeros(len(righe))
        eventi, controllate = [], []
        for k in range(len(righe)):
            if k < fuori_fino:
                continue
            if k == fuori_fino:
                cap_fase, massimo, nuova = cap, cap, True
            g = int(lg[k])
            nz, C, Lo, Hi = G[k]
            w = W5[righe[k], nz] * m
            sp = ap(k) if (nuova and k > 0) else sp_n[k]
            nuova = False
            Vc = 1 + (C - 1) @ w - sp
            peg = np.where(w > 0, Lo, Hi)
            Vw = 1 + (peg - 1) @ w - sp
            run, liv = massimo, []
            for h in range(H):
                run = max(run, cap * Vc[h])
                liv.append(max(0.65 * run, 0.65 * cap_fase))
            ore_sotto = [h for h in range(H) if cap * Vw[h] <= liv[h]]
            stop_t, stop_val, stop_P = None, None, None
            h_fin = -1
            run = massimo
            if ore_sotto:
                h_fin = max(ore_sotto) // 24 * 24 + 23
                minuti, P = _percorso_minuti(g, g + max(ore_sotto) // 24, nz, w, simboli, C)
                V = cap * (1 + (P - 1) @ w - sp)
                runm = np.maximum.accumulate(np.maximum(V, massimo))
                livm = np.maximum(0.65 * runm, 0.65 * cap_fase)
                sotto = np.flatnonzero(V <= livm)
                controllate.append({"lunedi": sc.data(g), "minimo_su_livello": float((V / livm).min()), "stop": bool(len(sotto))})
                if len(sotto):
                    i = int(sotto[0])
                    stop_t, stop_val, stop_P = int((minuti[i] - g * 86400000) // 60000), float(V[i]), P[i]
                else:
                    run = float(runm[-1])
            h_stop = None
            if stop_t is None:
                for h in range(h_fin + 1, H):
                    run = max(run, cap * Vc[h])
                    if cap * Vc[h] <= max(0.65 * run, 0.65 * cap_fase):
                        h_stop = h
                        break
            if stop_t is None and h_stop is None:
                r = lordo[k] - sp - fund[k]
                rit[k] = r
                cap *= 1 + r
                massimo = max(run, cap)
                continue
            if stop_t is not None:
                ore_dentro = stop_t / 60
                chius = float((np.abs(w) * stop_P * costo[nz]).sum())
                r = stop_val / cap - 1 - fund[k] * (ore_dentro + 1) / H - chius
                D = g + stop_t // 1440
                quando = pd.to_datetime((g * 86400 + stop_t * 60) * 1000, unit="ms").strftime("%Y-%m-%d %H:%M")
                tipo = "minuto"
            else:
                chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
                r = (Vc[h_stop] - 1) - fund[k] * (h_stop + 1) / H - chius
                D = g + h_stop // 24
                quando = pd.to_datetime((g * 86400 + h_stop * 3600) * 1000, unit="ms").strftime("%Y-%m-%d %H:00")
                tipo = "ora"
            rit[k] = r
            prima = cap
            cap *= 1 + r
            eventi.append({"quando": quando, "tipo": tipo, "prima": prima, "dopo": cap})
            fuori_fino = int(np.searchsorted(lg, c174.lun_ok(D + 3), side="left"))
            log(nome, quando, tipo, round(prima, 3), round(cap, 3))
        x = pd.Series(rit, index=lg)
        n300 = int(np.searchsorted(lg, pr.FINE, side="left"))
        x300 = x.iloc[:n300]
        out[nome] = {"stop": eventi, "n_stop": len(eventi), "composto_309": float(cap - 1), "da_1000_309": float(1000 * cap),
                     "numeri_309": numeri(x), "numeri_300": numeri(x300), "per_anno": per_anno(x),
                     "settimane_controllate_al_minuto": controllate,
                     "confronto_174_(chiusure_orarie)": {"composto_309": float(s0["capitale"][-1] - 1), "stop": [(e["data"], e["ora"]) for e in s0["eventi"]]}}
        if nome == "A":
            x.rename("netto").to_csv(CACHE / "A_stop_al_minuto.csv")
            mis = {**te.numeri_settimana(x300), "annuo": float(np.prod(1 + x300.to_numpy()) ** (1 / (300 * 7 / 365.25)) - 1),
                   "per_anno": {int(a): float(np.prod(1 + x300.to_numpy()[pd.to_datetime(x300.index.to_numpy() * 86400, unit="s").year == a]) - 1)
                                for a in sorted(set(pd.to_datetime(x300.index.to_numpy() * 86400, unit="s").year))}}
            ex = ast.esame({"174 A": x300}, {"174 A": mis})
            out["A"]["esame_300_con_lo_stop_al_minuto"] = ex["candidate"]["174 A"]["in_vigore"]
    salva("minuti2", out)


PARTI["minuti2"] = parte_minuti2


def parte_partenze():
    """Ogni lunedi' di partenza (conto nuovo a 1, massimo e capitale della fase a 1): 52 settimane con lo stop della 174 sulle chiusure
    orarie; quota di partenze con almeno uno stop, in perdita dopo un anno, mediana e peggiore."""
    c = ctx()
    out = {}
    for nome, m in (("F5", 1.0), ("A", 1.5)):
        s0, righe, lg, d = simula_m(m, tutte=True)
        G, _ = orari(True)
        ap = aperture(m, righe, lg)
        res = []
        for i0 in range(0, len(righe) - 52):
            sub = slice(i0, i0 + 52)
            s = c174.simula(c, righe[sub], lg[sub], G[sub], d.iloc[sub], m, True, "lunedi", lambda k, i0=i0: ap(k + i0))
            X = s["X"].ravel()
            X = X[np.isfinite(X)]
            res.append({"partenza": sc.data(int(lg[i0])), "stop": len(s["eventi"]), "finale": float(s["capitale"][-1]), "minimo": float(X.min())})
        df = pd.DataFrame(res)
        out[nome] = {"partenze": len(df), "quota_con_almeno_uno_stop_in_52_settimane": float((df["stop"] > 0).mean()),
                     "quota_in_perdita_dopo_52": float((df["finale"] < 1).mean()), "mediana_finale": float(df["finale"].median()),
                     "peggiore_finale": float(df["finale"].min()), "partenza_peggiore": df.loc[df["finale"].idxmin(), "partenza"],
                     "minimo_del_conto_peggiore_(chiusure_orarie)": float(df["minimo"].min())}
        log(nome, out[nome])
    salva("partenze", out)


PARTI["partenze"] = parte_partenze

if __name__ == "__main__":
    t = time.time()
    PARTI[A.parte]()
    log(f"fine {A.parte} {time.time() - t:.0f}s")
