"""Prova 234 (BS): l'interesse allo scoperto di Bitfinex fra le monete, a settimana come F5 (regole in `DUECENTOTRENTAQUATTRESIMA.md`,
commit 6a5ba18). Solo periodo di sviluppo (fino al 31 dicembre 2024). Dati: `scarico_bitfinex.py`.

Uso: python3 -m research.programma7.duecentotrentaquattresima fase1     (controlli di dati a-d e cancello 0, nessun rendimento)
     python3 -m research.programma7.duecentotrentaquattresima calcolo   (varianti, controlli, esame)
"""
from __future__ import annotations

import json
import pickle
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as g1
from research.programma7.scarico_bitfinex import DATI, MONETE
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentaquattresima"
ID, SEME = "duecentotrentaquattresima", 234
GIRI = 200
ULTIMO_LUN = 20080
PAV = 1e-4                       # pavimento di q nel logaritmo e nella validita'
ESP, TETTO = 1.5, 0.9            # 300% (ogni lato 150%), tetto per moneta 90%
H0 = 1614013200000 // 3600000    # prima ora dei dati (dall'epoca)
VARIANTI = {"A": {"segnale": "-L", "verso": "long L basso, short L alto"},
            "B": {"segnale": "-R", "verso": "long R basso, short R alto"},
            "C": {"segnale": "+R", "verso": "long R alto, short R basso"}}


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- dati di Bitfinex
def carica_q() -> tuple:
    """q = corti/(lunghi+corti) ogni ora (NaN dove manca uno dei due lati o la somma e' 0), per moneta; con i controlli di dati (a), (b)."""
    nh = vault.ORA_FINE - H0
    Q, L, S = {}, {}, {}
    a_righe, b_fuori = [], {}
    for cop, sim in MONETE.items():
        lat = {}
        for lato in ("long", "short"):
            f = DATI / f"{cop}_{lato}.pkl"
            if not f.exists():
                lat[lato] = None
                continue
            arr = pickle.loads(f.read_bytes())
            assert (arr[:, 0] % 3600000 == 0).all(), (cop, lato, "ms non su ore piene")
            assert arr[-1, 0] < vault.ORA_FINE * 3600000, "righe del periodo chiuso nel file"
            h = (arr[:, 0] // 3600000).astype(np.int64) - H0
            ok = (h >= 0) & (h < nh)
            v = np.full(nh, np.nan)
            v[h[ok]] = arr[ok, 1]
            lat[lato] = v
            # (a) righe, primo giorno, ore mancanti per anno (fra la prima riga e la fine del 2024)
            primo = int(h[0]) + H0
            mancanti = {}
            for anno in (2021, 2022, 2023, 2024):
                a0 = max(primo, (sc.giorno(anno, 1, 1)) * 24)
                a1 = sc.giorno(anno + 1, 1, 1) * 24
                if a1 <= a0:
                    continue
                presenti = int(np.isfinite(v[a0 - H0:a1 - H0]).sum())
                mancanti[anno] = int((a1 - a0) - presenti)
            a_righe.append({"moneta": cop, "lato": lato, "righe": int(len(arr)), "primo_giorno": sc.data(int(primo // 24)),
                            "ore_mancanti_2021": mancanti.get(2021), "ore_mancanti_2022": mancanti.get(2022),
                            "ore_mancanti_2023": mancanti.get(2023), "ore_mancanti_2024": mancanti.get(2024)})
        if lat["long"] is None or lat["short"] is None:
            continue
        lu, co = lat["long"], lat["short"]
        tot = lu + co
        with np.errstate(all="ignore"):
            q = np.where(np.isfinite(tot) & (tot > 0), co / tot, np.nan)
        # (b) q fra 0 e 1
        b_fuori[cop] = int((np.isfinite(q) & ((q < 0) | (q > 1))).sum()) + int((np.isfinite(lu) & (lu < 0)).sum() + (np.isfinite(co) & (co < 0)).sum())
        Q[cop], L[cop], S[cop] = q, lu, co
    return Q, a_righe, b_fuori


def somme_finestra(q: np.ndarray) -> tuple:
    return np.concatenate([[0.0], np.cumsum(np.nan_to_num(q))]), np.concatenate([[0], np.cumsum(np.isfinite(q))])


def segnali_lunedi(Q: dict, lunedi: np.ndarray, simboli: list) -> dict:
    """q7, q28, conteggi di ore e validita' (solo Bitfinex) per ogni lunedi' e moneta del pannello (NaN dove la moneta non c'e')."""
    W, Sn = len(lunedi), len(simboli)
    q7, q28 = np.full((W, Sn), np.nan), np.full((W, Sn), np.nan)
    n7, n28 = np.zeros((W, Sn), int), np.zeros((W, Sn), int)
    for cop, sim in MONETE.items():
        if cop not in Q or sim not in simboli:
            continue
        j = simboli.index(sim)
        cq, cn = somme_finestra(Q[cop])
        d = lunedi.astype(np.int64) * 24 - H0
        for tipo, a, b, qq, nn in (("7", d - 168, d, q7, n7), ("28", d - 840, d - 168, q28, n28)):
            a_ = np.clip(a, 0, len(Q[cop])); b_ = np.clip(b, 0, len(Q[cop]))
            s, c = cq[b_] - cq[a_], cn[b_] - cn[a_]
            with np.errstate(all="ignore"):
                qq[:, j] = np.where(c > 0, s / c, np.nan)
            nn[:, j] = c
    ok = (n7 >= 160) & (n28 >= 640) & np.isfinite(q7) & np.isfinite(q28) & (q7 >= PAV) & (q28 >= PAV)
    ok_senza_soglia = (n7 >= 160) & (n28 >= 640) & np.isfinite(q7) & np.isfinite(q28)
    with np.errstate(all="ignore"):
        R = np.log(np.maximum(q7, PAV) / np.maximum(q28, PAV))
    return {"q7": q7, "q28": q28, "n7": n7, "n28": n28, "ok": ok, "ok_senza_soglia": ok_senza_soglia, "R": R}


# ----------------------------------------------------------------------------- pesi (banda del quarto)
def pesi_bs(score: np.ndarray, valid: np.ndarray, sig: np.ndarray, minimo: int = 12, esp: float = ESP, tetto: float = TETTO):
    """Quarto = arrotondamento di n/4 (almeno 3); entra nel primo quarto per score (alto = long), resta finche' il rango non supera il 50%.
    Peso = inverso della volatilita' a 30 giorni, ogni lato `esp`, tetto per moneta `tetto`. Restituisce (W, n valide per riga, saltata)."""
    Wn, S = score.shape
    out = np.zeros((Wn, S))
    nval = np.zeros(Wn, int)
    saltata = np.zeros(Wn, bool)
    lunghi, corti = set(), set()
    for k in range(Wn):
        idx = np.flatnonzero(valid[k] & np.isfinite(score[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        n = len(idx)
        nval[k] = n
        if n < minimo:
            lunghi, corti = set(), set()
            saltata[k] = True
            continue
        kq = max(3, int(np.floor(n / 4 + 0.5)))
        ordine = idx[np.argsort(-score[k, idx], kind="stable")]
        dall_alto = {int(j): i + 1 for i, j in enumerate(ordine)}
        dal_basso = {int(j): n - i for i, j in enumerate(ordine)}
        lunghi = {j for j in lunghi if j in dall_alto and dall_alto[j] <= 0.5 * n} | {int(j) for j in ordine[:kq]}
        corti = {j for j in corti if j in dal_basso and dal_basso[j] <= 0.5 * n} | {int(j) for j in ordine[-kq:]}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * np.minimum(esp * inv / inv.sum(), tetto)
    return out, nval, saltata


def pesi_f5(fb7: np.ndarray, U: np.ndarray, sig: np.ndarray, esp: float = ESP, tetto: float = TETTO) -> np.ndarray:
    ct = np.where(np.isfinite(sig) & U, -fb7, np.nan)
    W = vq.pesi_banda(ct, U, sig)               # ogni lato al 100%
    return np.sign(W) * np.minimum(np.abs(W) * esp, tetto)


# ----------------------------------------------------------------------------- misure
def corr(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")


def serie_conto(c: dict, W: np.ndarray) -> pd.DataFrame:
    d = m.conto(W, c["R"], c["F"], c["costo"], c["dec"], c["simboli"])
    d.index = c["dec"]
    return d


def quota(W, Wr, mask) -> dict:
    out = {}
    for nome, segno in (("long", 1), ("short", -1)):
        q = []
        for k in range(W.shape[0]):
            if mask[k] is None:
                continue
            a = ((W[k] * segno) > 0) & mask[k]
            b = ((Wr[k] * segno) > 0) & mask[k]
            if a.any():
                q.append((a & b).sum() / a.sum())
        out[nome] = float(np.mean(q)) if q else float("nan")
    return out


# ----------------------------------------------------------------------------- preparazione
def prepara() -> dict:
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli, t0 = pan["simboli"], int(pan["t0"])
    assert int(ps["lunedi"][-1]) == ULTIMO_LUN and ULTIMO_LUN + 6 <= vault.GIORNO_FINE < ULTIMO_LUN + 13, int(ps["lunedi"][-1])
    kF = int(np.searchsorted(ps["lunedi"], se.INIZIO))
    lun = ps["lunedi"][kF:]
    idx = lun - t0
    costo = sc.costi_moneta(simboli)
    sig = ot.sigma_30(pan, idx)
    fb7 = se.funding_7(pan, idx)
    Q, a_righe, b_fuori = carica_q()
    sg = segnali_lunedi(Q, lun, simboli)
    tradabile = np.isfinite(sig) & (sig > 0) & np.isfinite(pan["open"][idx]) & np.isfinite(pan["close"][idx - 1])
    mancanti_pannello = [s for s in MONETE.values() if s not in simboli]
    valid = sg["ok"] & tradabile
    return {"pan": pan, "ps": ps, "kF": kF, "lun": lun, "idx": idx, "costo": costo, "sig": sig, "fb7": fb7, "Q": Q, "a": a_righe, "b": b_fuori,
            "sg": sg, "valid": valid, "tradabile": tradabile, "mancanti_pannello": mancanti_pannello, "t0": t0,
            "U": ps["U"][kF:], "R": ps["R"][kF:], "F": ps["F"][kF:], "simboli": simboli}


def segnali(P: dict) -> dict:
    sg = P["sg"]
    return {"A": -sg["q7"], "B": -sg["R"], "C": sg["R"], "A_opposto": sg["q7"]}


def operative(P: dict) -> tuple:
    nv = P["valid"].sum(axis=1)
    pos = np.flatnonzero(nv >= 12)
    k0 = int(pos[0]) if len(pos) else None
    return nv, k0


# ----------------------------------------------------------------------------- fase 1: controlli di dati e cancello 0
def fase1(log=print, informativo: bool = False) -> dict:
    """`informativo`: dopo un controllo di dati fallito calcola lo stesso il cancello 0 (nessun rendimento), scritto a parte e non ufficiale."""
    RIS.mkdir(exist_ok=True)
    P = prepara()
    nv, k0 = operative(P)
    lun = P["lun"]
    out = {"dati": {}}
    # (a)
    pd.DataFrame(P["a"]).to_csv(RIS / "controllo_a_righe_ore_mancanti.csv", index=False)
    out["dati"]["a_serie_trovate"] = len(P["a"])
    out["dati"]["monete_senza_perpetuo_nel_pannello"] = P["mancanti_pannello"]
    # (b)
    fuori = {k: v for k, v in P["b"].items() if v > 0}
    out["dati"]["b_ore_con_q_fuori_0_1_o_quantita_negative"] = fuori
    out["dati"]["b_passato"] = not fuori
    # (c) q di BTC e ETH nel febbraio 2021 (dal 24 al 28)
    c = {}
    for cop in ("tBTCUSD", "tETHUSD"):
        a0, a1 = sc.giorno(2021, 2, 24) * 24 - H0, sc.giorno(2021, 3, 1) * 24 - H0
        c[cop] = float(np.nanmean(P["Q"][cop][a0:a1]))
    out["dati"]["c_q_media_feb2021"] = c
    out["dati"]["c_passato"] = bool(0.01 <= c["tBTCUSD"] <= 0.20 and 0.01 <= c["tETHUSD"] <= 0.50)   # Ether 1%-50% (chiuso il 16/12, 8446a43)
    # (d)
    d = {sc.data(int(l)): int(n) for l, n in zip(lun[::13], nv[::13])}
    out["dati"]["d_monete_valide_ogni_13_lunedi"] = d
    out["dati"]["d_primo_lunedi_operativo"] = sc.data(int(lun[k0])) if k0 is not None else None
    pd.DataFrame({"lunedi": [sc.data(int(l)) for l in lun], "giorno": lun, "valide": nv,
                  "valide_con_serie_completa_bitfinex": P["sg"]["ok"].sum(axis=1)}).to_csv(RIS / "controllo_d_monete_per_lunedi.csv", index=False)
    # quante coppie coin-lunedi' cambierebbero se il pavimento 0,0001 non escludesse (lettura della regola)
    solo_soglia = int((P["sg"]["ok_senza_soglia"] & ~P["sg"]["ok"]).sum())
    out["dati"]["coppie_moneta_lunedi_escluse_solo_dalla_soglia_0.0001"] = solo_soglia
    if not (out["dati"]["b_passato"] and out["dati"]["c_passato"]) or k0 is None:
        out["fermata"] = "controlli di dati"
        if not informativo:
            (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
            reg("controlli_dati", {}, 0, out["dati"], "FERMATA")
            return out
    else:
        informativo = False
        reg("controlli_dati", {"controlli": "a,b,c,d"}, len(lun) - k0, {k: v for k, v in out["dati"].items() if k != "d_monete_valide_ogni_13_lunedi"}, "passato")
    sfx = "_informativo" if informativo else ""
    # ------------------------------------------------------------ cancello 0 (per ogni variante, con le liste di ogni lunedi')
    pan, sim = P["pan"], P["simboli"]
    t0, close, qv = P["t0"], pan["close"], pan["quote_volume"]
    S = segnali(P)
    # F5 e G1 liste
    Wf5 = pesi_f5(P["fb7"], P["U"], P["sig"])
    giorni = np.arange(int(lun[0]), ULTIMO_LUN + 7, dtype=np.int64)
    ig = giorni - t0
    Ug = g1.universo_del_giorno(giorni, P["ps"]["lunedi"], P["ps"]["U"])
    sg_g, fb_g = ot.sigma_30(pan, ig), se.funding_7(pan, ig)
    Wg_all = m.pesi(-fb_g, Ug, sg_g)
    Wg = Wg_all[np.searchsorted(giorni, lun)]                       # le liste di G1 del lunedi'
    idxl = P["idx"]
    with np.errstate(all="ignore"):
        r7 = close[idxl - 1] / close[idxl - 8] - 1
        r28 = close[idxl - 1] / close[idxl - 29] - 1
        vol = np.log(np.nanmean(np.stack([qv[idxl - k] for k in range(1, 31)]), axis=0))
    ctx = {}
    nrk = np.arange(len(lun))
    for v in ("A", "B", "C"):
        W, _, salt = pesi_bs(S[v], P["valid"], P["sig"])
        W[:k0] = 0
        Vr = P["valid"] & P["U"] & np.isfinite(S[v])
        conta = Vr.sum(axis=1)
        conta_ok = (conta >= 10) & (nrk >= k0)
        maschere = [Vr[k] if conta_ok[k] else None for k in range(len(lun))]
        # lettura (ii): le liste di BS rifatte dentro le sole monete valide e nell'universo di F5
        W2, _, _ = pesi_bs(S[v], Vr & (conta[:, None] >= 10), P["sig"], minimo=10)
        W2[:k0] = 0
        o = {"lunedi_operativi": int(len(lun) - k0), "lunedi_che_contano": int(conta_ok.sum()),
             "monete_in_comune_mediana": float(np.median(conta[conta_ok])) if conta_ok.any() else None}
        for nome, Wr in (("F5", Wf5), ("G1", Wg)):
            o[f"quota_stesso_lato_{nome}"] = quota(W, Wr, maschere)
            o[f"quota_stesso_lato_{nome}_lettura_ii"] = quota(W2, Wr, maschere)
        # correlazione per rango del segnale (alto = long) con il punteggio di F5 e di G1 (stesso punteggio -funding a 7 giorni al lunedi')
        Sg = np.where(Vr & conta_ok[:, None], S[v], np.nan)
        U_ = Vr & conta_ok[:, None]
        o["corr_rango_x_punteggio_F5"] = m.corr_rango(Sg, -P["fb7"], U_)
        punteggio_g1 = -fb_g[np.searchsorted(giorni, lun)]
        o["corr_rango_x_punteggio_G1"] = m.corr_rango(Sg, punteggio_g1, U_)
        o["corr_rango_x_rend7"], o["corr_rango_x_rend28"] = m.corr_rango(Sg, r7, U_), m.corr_rango(Sg, r28, U_)
        o["corr_rango_x_ln_volume30"] = m.corr_rango(Sg, vol, U_)
        o["valide_media"] = float(nv[k0:].mean())
        o["lunedi_con_lista_sotto_3"] = float(np.mean([(min((W[k] > 0).sum(), (W[k] < 0).sum()) < 3) for k in range(k0, len(lun)) if not salt[k]]))
        o["lunedi_saltati_dopo_il_primo"] = int(salt[k0:].sum())
        qq = [o[f"quota_stesso_lato_{n_}"][l] for n_ in ("F5", "G1") for l in ("long", "short")]
        stop = []
        if max(qq) > 0.35:
            stop.append("quota sullo stesso lato sopra 35%")
        for n_ in ("F5", "G1"):
            if o[f"corr_rango_x_punteggio_{n_}"] > 0.30:
                stop.append(f"correlazione con il punteggio di {n_} sopra +0,30")
            elif o[f"corr_rango_x_punteggio_{n_}"] < -0.30:
                o[f"nota_{n_}"] = f"è il contrario di {n_}"
        for k_ in ("corr_rango_x_rend7", "corr_rango_x_rend28", "corr_rango_x_ln_volume30"):
            if abs(o[k_]) > 0.6:
                stop.append(f"{k_} sopra 0,6 in valore assoluto")
        if o["valide_media"] < 12 or o["lunedi_con_lista_sotto_3"] > 0.25:
            stop.append("troppo pochi nomi")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
        reg(f"{v}_cancello0{sfx}", {**VARIANTI[v], "regola": "cancello 0 contro F5 e G1"}, o["lunedi_che_contano"],
            {k: x for k, x in o.items() if k != "motivi"}, "informativo (dati fermi: controllo c)" if informativo else ("FERMATA" if stop else "passato"), "; ".join(stop))
        if stop and not informativo:
            reg(v, VARIANTI[v], 0, {}, "non_calcolata", "fermata dal cancello 0 prima di ogni rendimento")
    (RIS / f"cancello0{sfx}.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return out


# ----------------------------------------------------------------------------- calcolo
def calcolo(log=print) -> int:
    RIS.mkdir(exist_ok=True)
    P = prepara()
    nv, k0 = operative(P)
    lun, sim, t0 = P["lun"], P["simboli"], P["t0"]
    g = json.loads((RIS / "cancello0.json").read_text())
    ferme = [v for v in ("A", "B", "C") if g.get(v, {}).get("si_ferma")]
    if ferme or "fermata" in g:
        print("cancello 0 fermo:", ferme or g.get("fermata"))
        return 1
    S = segnali(P)
    btc = pd.Series(P["R"][:, sim.index("BTCUSDT")], index=lun)
    c = {"R": P["R"], "F": P["F"], "dec": lun, "costo": P["costo"], "simboli": sim}
    ops = np.array([k for k in range(k0, len(lun)) if nv[k] >= 12])
    lun_ops = lun[ops]
    # --- riferimenti: F5 (300%), F5 ristretta, G1
    Wf5 = pesi_f5(P["fb7"], P["U"], P["sig"])
    dF5 = serie_conto(c, Wf5)
    ctl = m.controllo_veloce_spese({**c, "R": P["R"]}, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    Wf5_200 = pesi_f5(P["fb7"], P["U"], P["sig"], esp=1.0)
    d200 = serie_conto(c, Wf5_200)
    giorni = np.arange(int(lun[0]), ULTIMO_LUN + 7, dtype=np.int64)
    ig = giorni - t0
    cg = {"R": sc.rendimenti(P["pan"])[ig], "F": np.nan_to_num(P["pan"]["funding"][ig]), "dec": giorni, "costo": P["costo"], "simboli": sim}
    Ug = g1.universo_del_giorno(giorni, P["ps"]["lunedi"], P["ps"]["U"])
    Wg = m.pesi(-se.funding_7(P["pan"], ig), Ug, ot.sigma_30(P["pan"], ig))
    dg = g1.per_settimana(serie_conto(cg, Wg), giorni)
    Wr, _, _ = pesi_bs(-P["fb7"], P["valid"], P["sig"])
    Wr[:k0] = 0
    dr = serie_conto(c, Wr)
    tutto = {"F5": dF5, "F5_ristretta": dr}
    sf5 = dF5.loc[lun_ops]
    sr_ = dr.loc[lun_ops]
    sg1 = dg.reindex(lun_ops).fillna(0.0)
    for nome, s in (("F5", sf5), ("F5_ristretta", sr_)):
        vault.controlla_serie(s, "settimane")
        s.to_csv(RIS / f"settimane_{nome}.csv.gz")
    vault.controlla_serie(sg1, "settimane")
    sg1.to_csv(RIS / "settimane_G1.csv.gz")
    ref = m2.comp_ref(sf5["netto"], btc.reindex(lun_ops))
    mb = {"F5": m.misure(sf5, btc), "F5_ristretta": m.misure(sr_, btc), "G1": m.misure(sg1, btc)}
    mb["F5"]["F5_200_controllo_sharpe"] = m.sh(d200.loc[lun_ops]["netto"])
    reg("F5", {"esposizione": 3.0, "tetto": TETTO, "settimane": int(len(sf5))}, len(sf5), {k: mb["F5"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata")
    reg("F5_ristretta", {"esposizione": 3.0, "monete": "le 23 di Bitfinex valide", "quarto": "come BS"}, len(sr_),
        {k: mb["F5_ristretta"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata")
    print("F5", f"Sharpe {mb['F5']['sharpe']:.2f} annuo {100*mb['F5']['annuo']:+.1f}% | ristretta {mb['F5_ristretta']['sharpe']:.2f} | G1 {mb['G1']['sharpe']:.2f}")

    def comp_quote(s):
        cm = {}
        for q in (0.10, 0.20, 0.30):
            mix = (1 - q) * sf5["netto"] + q * s["netto"]
            x_ = {"sharpe": m.sh(mix), "discesa": m.disc(mix), "sharpe_F5": m.sh(sf5["netto"]), "discesa_F5": m.disc(sf5["netto"]),
                  "sharpe_rif_btc": m.sh(ref), "discesa_rif_btc": m.disc(ref)}
            x_["passa"] = bool(x_["sharpe"] > x_["sharpe_F5"] and x_["sharpe"] > x_["sharpe_rif_btc"] and x_["discesa"] >= x_["discesa_F5"] - 0.05
                               and x_["discesa"] >= x_["discesa_rif_btc"] - 0.05)
            cm[str(q)] = x_
        return cm, bool(all(x["passa"] for x in cm.values()))

    res, ser, pesi_v = {}, {}, {}
    for v in ("A", "B", "C"):
        try:
            W, _, _ = pesi_bs(S[v], P["valid"], P["sig"])
            W[:k0] = 0
            pesi_v[v] = W
            s = serie_conto(c, W).loc[lun_ops]
            vault.controlla_serie(s, "settimane"); s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = s
            mi = m.misure(s, btc)
            mi["sharpe_F5_stesse_settimane"], mi["sharpe_F5_ristretta"] = mb["F5"]["sharpe"], mb["F5_ristretta"]["sharpe"]
            mi["corr_F5"], mi["corr_G1"] = corr(s["netto"], sf5["netto"]), corr(s["netto"], sg1["netto"])
            mi["corr_F5_ristretta"] = corr(s["netto"], sr_["netto"])
            mi["monete_long"], mi["monete_short"] = float((W[ops] > 0).sum(1).mean()), float((W[ops] < 0).sum(1).mean())
            tot = mi["long_annuo"] + mi["short_annuo"]
            mi["quota_guadagno_long"] = float(mi["long_annuo"] / tot) if tot else None
            mi["compagne"], mi["compagne_passa"] = comp_quote(s)
            # il verso opposto del segnale (descrittivo)
            Wo, _, _ = pesi_bs(-S[v], P["valid"], P["sig"]); Wo[:k0] = 0
            so = serie_conto(c, Wo).loc[lun_ops]
            mi["verso_opposto_sharpe"], mi["verso_opposto_annuo"] = m.sh(so["netto"]), float(so["netto"].mean() * 52)
            # senza BTC e ETH
            vv = P["valid"].copy(); vv[:, [sim.index("BTCUSDT"), sim.index("ETHUSDT")]] = False
            Wn, nvn, saltn = pesi_bs(S[v], vv, P["sig"]); Wn[:k0] = 0
            sn = serie_conto(c, Wn)
            sn = sn.loc[[l for k, l in zip(range(len(lun)), lun) if k >= k0 and not saltn[k]]]
            mi["senza_BTC_ETH"] = {"settimane": int(len(sn)), "sharpe": m.sh(sn["netto"]), "annuo": float(sn["netto"].mean() * 52)}
            # senza le 3 monete che pesano di piu' nel guadagno
            contr = (W * (P["R"] - P["F"])).sum(axis=0)
            top3 = np.argsort(-contr)[:3]
            v3 = P["valid"].copy(); v3[:, top3] = False
            W3, _, salt3 = pesi_bs(S[v], v3, P["sig"]); W3[:k0] = 0
            s3 = serie_conto(c, W3)
            s3 = s3.loc[[l for k, l in zip(range(len(lun)), lun) if k >= k0 and not salt3[k]]]
            mi["senza_3_monete"] = {"monete": [sim[j] for j in top3], "settimane": int(len(s3)), "sharpe": m.sh(s3["netto"]), "annuo": float(s3["netto"].mean() * 52)}
            res[v] = mi
            reg(v, {**VARIANTI[v], "esposizione": 3.0, "banda": "entra 1o quarto, esce oltre 50%", "pesi": "inverso volatilita 30g", "tetto": TETTO}, len(s),
                {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1", "spese_annue", "funding_annuo", "giro_medio")}, "calcolata")
            print(v, f"Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% corrF5 {mi['corr_F5']:.2f} anni "
                  f"{ {a: round(100*x, 1) for a, x in mi['per_anno'].items()} } opposto {mi['verso_opposto_sharpe']:.2f} senza BTC/ETH {mi['senza_BTC_ETH']['sharpe']:.2f} "
                  f"senza3 {mi['senza_3_monete']['sharpe']:.2f} compagne {mi['compagne_passa']}")
        except Exception as e:  # noqa: BLE001
            reg(v, VARIANTI[v], 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    # --- a caso
    for v in ("A", "B", "C"):
        E = P["valid"] & np.isfinite(S[v]) & np.isfinite(P["sig"]) & (P["sig"] > 0)
        sr = []
        for i in range(GIRI):
            rng = np.random.default_rng(301 + i)
            Wm, _, sa = pesi_bs(m2.mescola(S[v], E, rng), P["valid"], P["sig"]); Wm[:k0] = 0
            si = serie_conto(c, Wm).loc[lun_ops]
            sr.append(m.sh(si["netto"]))
        res[v]["caso"] = {"p95": float(np.percentile(sr, 95)), "mediana": float(np.median(sr)),
                          "percentile_della_variante": float((np.array(sr) < res[v]["sharpe"]).mean() * 100)}
        prove.registra(ID, f"{v}_a_caso", {"giri": GIRI, "semi": "301+i"}, "settimana", GIRI, res[v]["caso"], "controllo", seme="301+i")
        print(v, "a caso", {k: round(x, 2) for k, x in res[v]["caso"].items()})
    # --- esame in vigore
    sm, soli = ast.mazzo(None)
    sm = {k: x[x.index <= ULTIMO_LUN] for k, x in sm.items()}
    nuove = {f"234 {v}": ser[v]["netto"] for v in ser}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
    for v in ser:
        e = ex["candidate"][f"234 {v}"]
        mi = res[v]
        mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = e["gruppo"]
        mi["esame_non_ufficiale"] = {k: (e.get("non_ufficiali", {}) or {}).get(k) for k in ("regola_fino_al_27_novembre",)}
        anni_ok = all(x > 0 for x in mi["per_anno"].values())
        mi["punti"] = {"1_esame_o_compagne": bool(mi["esame"]["esito"] == "PROMETTENTE" or (not anni_ok and mi["compagne_passa"])),
                       "2_sharpe_0.10_sopra_F5_e_sopra_F5_ristretta": bool(mi["sharpe"] >= mb["F5"]["sharpe"] + 0.10 and mi["sharpe"] > mb["F5_ristretta"]["sharpe"]),
                       "3_corr_F5_sotto_0.5_e_cancello0": bool(mi["corr_F5"] < 0.5 and not g[v]["si_ferma"]),
                       "4_sopra_p95_caso_e_opposto_non_meglio": bool(mi["sharpe"] > mi["caso"]["p95"] and mi["verso_opposto_sharpe"] <= mi["sharpe"])}
        mi["promettente"] = bool(all(mi["punti"].values()))
        reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": mi["punti"]}, "promettente" if mi["promettente"] else "non_promettente")
        print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f}", mi["punti"], "PROMETTENTE" if mi["promettente"] else "non promettente")
    (RIS / "risultati.json").write_text(json.dumps({"riferimenti": mb, "varianti": res, "controllo_spese": ctl,
                                                      "settimane_operative": int(len(ops)), "primo_lunedi": sc.data(int(lun_ops[0])),
                                                      "ultimo_lunedi": sc.data(int(lun_ops[-1])), "saltate_dopo_il_primo": int((nv[k0:] < 12).sum())},
                                                     indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        a = sys.argv[1:] or ["fase1"]
        if a[0] == "fase1":
            r = fase1(informativo=a[1:] == ["informativo"])
            print("FASE 1:", "FERMATA " + str(r.get("fermata", "")) if "fermata" in r else "controlli di dati passati")
            print({k: (v if not isinstance(v, dict) else "...") for k, v in r["dati"].items()})
            for v in ("A", "B", "C"):
                o = r.get(v)
                if o:
                    print(v, f"F5 {o['quota_stesso_lato_F5']} G1 {o['quota_stesso_lato_G1']} corrF5 {o['corr_rango_x_punteggio_F5']:.2f} corrG1 {o['corr_rango_x_punteggio_G1']:.2f} "
                          f"r7 {o['corr_rango_x_rend7']:.2f} r28 {o['corr_rango_x_rend28']:.2f} vol {o['corr_rango_x_ln_volume30']:.2f}", "STOP" if o["si_ferma"] else "ok", o["motivi"])
        else:
            raise SystemExit(calcolo())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
