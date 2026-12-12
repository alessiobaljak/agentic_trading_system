"""Prova 188 (CENTOTTANTOTTESIMA.md): F5 al 300% divisa in sette parti, una per giorno della settimana.
Varianti: A (sette parti, senza minimi), B (sette parti sul conto da 1.000 USDT con i minimi di Binance); riferimenti: F5 intera (R) e F5 intera
sullo stesso conto da 1.000 USDT con gli stessi minimi (RB). Motore = quello della 174 (centosettantaquattresima.py), periodo di sviluppo
(research/VAULT.md, research/src/vault.py: nessun dato dopo il 31 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.centottantottesima
Scrive in research/programma7/risultati_centottantottesima/ e in research/trials/centottantottesima.csv.
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantottesima"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
ID = "centottantottesima"
SEME = 188
M = 1.5
H = b.H
CAPITALE_USDT = 1000.0
EPS = 1e-6
FINESTRA = 52
NOMI = {"R": "riferimento (F5 intera, senza minimi)", "A": "A sette parti", "RB": "riferimento B (F5 intera, minimi su 1.000 USDT)",
        "B": "B sette parti, minimi su 1.000 USDT"}
ID_VAR = {"R": "riferimento_A", "A": "A", "RB": "riferimento_B", "B": "B"}


def lunedi_dopo(d: int) -> int:
    """Primo lunedi' con data dopo il giorno d."""
    return d + 7 - ((d + 3) % 7)


# ---------------------------------------------------------------------------------------------------------------------------
# dati: una serie per giorno della settimana (stesso calcolo del lunedi' di F5, spostato al giorno della parte)
# ---------------------------------------------------------------------------------------------------------------------------

def serie_parte(pan, p: int) -> dict:
    """Giorni di decisione (indice nel pannello), universo, rendimento a 7 giorni, funding a 7 giorni e pesi di F5 per la parte p
    (0 = lunedi', ... 6 = domenica). Stesse funzioni di `terza.pannello_settimane` e `contesto_sviluppo` della 187."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    C = pan["close"]
    T, S = C.shape
    giorni = np.arange(T) + pan["t0"]
    lun = np.flatnonzero((giorni + 3 - p) % 7 == 0)
    lun = lun[(lun >= 1) & (lun + 7 <= T)]
    r = sc.rendimenti(pan)
    lr = np.log1p(np.clip(r, -0.999999, None))
    cum = np.vstack([np.zeros((1, S)), np.cumsum(lr, axis=0)])
    R = np.expm1(cum[lun + 7] - cum[lun])
    Fc = np.vstack([np.zeros((1, S)), np.cumsum(pan["funding"], axis=0)])
    F = Fc[lun + 7] - Fc[lun]
    U = np.zeros((len(lun), S), bool)
    for k, m in enumerate(lun):
        U[k], _ = te.universo_lunedi(pan, int(m))
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), U, sig)
    return {"idx": lun, "giorni": lun + pan["t0"], "U": U, "R": R, "F": F, "W5": W5}


class Orario:
    """Rapporti orari (chiusura, minimo, massimo su apertura dell'ora 0) di una settimana per un insieme di monete: come
    `centosettantaquattresima.rapporti_orari`, riga per riga (le stesse regole per le candele mancanti)."""

    def __init__(self, ore_fn, simboli, g0: int, g_fine: int):
        self.ore_fn, self.simboli, self.g0 = ore_fn, simboli, g0
        self.oraidx = np.arange(g0 * 24, (g_fine + 1) * 24, dtype=np.int64)
        self.cache = {}

    def moneta(self, j):
        if j not in self.cache:
            bb = self.ore_fn(self.simboli[j])
            self.cache[j] = None if bb.empty else bb[["open", "high", "low", "close"]].reindex(self.oraidx).to_numpy(float)
        return self.cache[j]

    def riga(self, giorno: int, cols: np.ndarray, Rk: np.ndarray):
        n = len(cols)
        C, Lo, Hi = np.ones((H, n)), np.ones((H, n)), np.ones((H, n))
        a0 = (giorno - self.g0) * 24
        for q, j in enumerate(cols):
            a = self.moneta(int(j))
            blocco = None if a is None else a[a0:a0 + H]
            o0 = np.nan if blocco is None else blocco[0, 0]
            if blocco is None or len(blocco) < H or not np.isfinite(o0) or not np.isfinite(blocco[:, 3]).any():
                C[H - 1, q] = Lo[H - 1, q] = Hi[H - 1, q] = 1 + Rk[j]
                continue
            c = pd.Series(blocco[:, 3]).ffill().fillna(o0).to_numpy()
            hh = np.where(np.isfinite(blocco[:, 1]), blocco[:, 1], c)
            ll = np.where(np.isfinite(blocco[:, 2]), blocco[:, 2], c)
            C[:, q], Hi[:, q], Lo[:, q] = c / o0, hh / o0, ll / o0
        return C, Lo, Hi


def carica_filtri(simboli: list, quale: str = "vero"):
    """Come `ottantaseiesima.carica_filtri` (valore minimo, passo, quantita' minima; 5 USDT e nessun passo per le monete non nel listino)."""
    f = json.loads(FILTRI.read_text(encoding="utf-8"))[quale]
    vmin = np.array([f[s]["valore_minimo"] if s in f else 5.0 for s in simboli])
    passo = np.array([f[s]["passo"] if s in f else 0.0 for s in simboli])
    qmin = np.array([f[s]["quantita_minima"] if s in f else 0.0 for s in simboli])
    return vmin, passo, qmin


def esegui_minimi(obi, P, o, vmin, passo, qmin):
    """Una riga del conto con i minimi (`ottantaseiesima.conto_vero`, 'come il bot oggi': ogni variazione sotto il minimo non si fa;
    la chiusura e' sempre della posizione intera). obi, P in USDT. Ritorna (variazione eseguita, variazione voluta)."""
    delta = obi - P
    da_fare = np.abs(delta) > 1e-9
    ok_p = np.isfinite(o) & (o > 0)
    o0 = np.where(ok_p, o, 0.0)
    sv = passo * o0
    q = np.where(sv > 0, np.floor(np.abs(delta) / np.where(sv > 0, sv, 1.0) + EPS) * sv, np.abs(delta))
    q = np.where((obi == 0) & (np.abs(delta) - q < sv + 1e-12), np.abs(delta), q)
    ok = ok_p & (q > 1e-12) & (q >= qmin * o0 - 1e-12) & (q >= vmin - 1e-12)
    d = np.where(ok & da_fare, np.sign(delta) * q, 0.0)
    return d, delta, da_fare


# ---------------------------------------------------------------------------------------------------------------------------
# il simulatore del conto (n parti; con una parte e senza minimi e' il conto della 174)
# ---------------------------------------------------------------------------------------------------------------------------

class Conto:
    def __init__(self, ctx, parti_attive: list, orario: Orario, minimi: bool):
        """parti_attive: i giorni della settimana (0..6) in cui si decide; ctx['parte'][p] = serie della parte p."""
        from research.programma6 import cinquantaseiesima as cs
        self.ctx, self.parti, self.orario, self.minimi = ctx, parti_attive, orario, minimi
        self.cs = cs
        self.simboli, self.costo = ctx["simboli"], ctx["costo"]
        self.pan = ctx["pan"]
        self.riga_cache, self.ap_cache = {}, {}
        if minimi:
            self.vmin, self.passo, self.qmin = carica_filtri(self.simboli)
        self.Wm, self.R0, self.F0, self.conta = {}, {}, {}, {}
        for p in parti_attive:
            s = ctx["parte"][p]
            self.Wm[p] = s["W5"] * M
            self.R0[p] = np.nan_to_num(s["R"])
            self.F0[p] = s["F"]
        self.pos = {p: {int(g): i for i, g in enumerate(ctx["parte"][p]["giorni"])} for p in parti_attive}

    def prepara_senza_minimi(self):
        """Spese, lordo e funding di ogni riga di ogni parte, con la 174 (b.conta, ordini limite)."""
        for p in self.parti:
            s = self.ctx["parte"][p]
            c2 = dict(self.ctx, W5=self.Wm[p], R=s["R"], F=s["F"], lunedi=s["giorni"])
            tr = b.conta(c2, 1.0, None)
            self.conta[p] = {k: tr[k].to_numpy() for k in ("lordo", "funding", "spese", "giro")}

    def apertura(self, p, i):
        k = (p, i)
        if k not in self.ap_cache:
            s = self.ctx["parte"][p]
            W2 = np.vstack([np.zeros(self.Wm[p].shape[1]), self.Wm[p][i]])
            g = int(s["giorni"][i])
            sp, *_ = self.cs.spese_a_limite(W2, np.zeros_like(W2), np.array([g, g]), self.simboli, self.costo, ore_di=self.ctx["ore"])
            self.ap_cache[k] = float(sp[1])
        return self.ap_cache[k]

    def costo_riga(self, giorno, D):
        """Spese (in frazione del capitale della parte) delle variazioni D (frazioni) del giorno, a limite come `spese_a_limite`."""
        sp = 0.0
        for j in np.flatnonzero(np.abs(D) > 1e-9):
            bb = self.ctx["ore"](self.simboli[j])
            ora = int(giorno) * 24
            dw = float(D[j])
            if bb.empty or ora not in bb.index or ora + 1 not in bb.index or not np.isfinite(bb.loc[[ora, ora + 1]].to_numpy()).all():
                sp += abs(dw) * self.costo[j]
                continue
            c, _ = self.cs.costo_limite(bb.loc[ora, "open"], bb.loc[ora, "high"], bb.loc[ora, "low"], bb.loc[ora + 1, "open"], dw > 0, self.costo[j])
            sp += abs(dw) * c
        return sp

    def settimana(self, p, giorno, v_start, P, nuova):
        """La settimana di decisione della parte p: pesi tenuti, rapporti orari, spese, lordo e funding. Ritorna un dizionario."""
        i = self.pos[p][int(giorno)]
        Rk, Fk = self.R0[p][i], self.F0[p][i]
        info = {"i": i, "giorno": int(giorno), "v": v_start, "saltate": 0, "voluti": 0, "peso_saltato": 0.0}
        if not self.minimi:
            nz = np.flatnonzero(self.Wm[p][i])
            w = self.Wm[p][i, nz]
            ck = (p, i)
            if ck not in self.riga_cache:
                C, Lo, Hi = self.orario.riga(giorno, nz, Rk)
                peg = np.where(w > 0, Lo, Hi)
                self.riga_cache[ck] = (C, (C - 1) @ w, (peg - 1) @ w, peg @ np.abs(w), C @ np.abs(w))
            C, B1, Bw, Pw, gr = self.riga_cache[ck]
            sp = self.apertura(p, i) if nuova else float(self.conta[p]["spese"][i])
            info.update(nz=nz, w=w, C=C, sp=sp, lordo=float(self.conta[p]["lordo"][i]), fund=float(self.conta[p]["funding"][i]),
                        giro=float(self.conta[p]["giro"][i]))
            info.update(Vc=1 + B1 - sp, Vw=1 + Bw - sp, Pw=Pw, gr=gr)
            return info
        cap = v_start * CAPITALE_USDT
        obi = self.Wm[p][i] * cap
        o = self.pan["open"][self.ctx["parte"][p]["idx"][i]]
        d, delta, da_fare = esegui_minimi(obi, P, o, self.vmin, self.passo, self.qmin)
        info["voluti"] = int(da_fare.sum())
        info["saltate"] = int((da_fare & (d == 0)).sum())
        info["peso_saltato"] = float(np.abs(delta[da_fare & (d == 0)]).sum() / cap)
        info["giro"] = float(np.abs(d).sum() / cap)
        Pn = P + d
        nz = np.flatnonzero(np.abs(Pn) > 1e-9)
        w = Pn[nz] / cap
        sp = self.costo_riga(giorno, d / cap)
        C, Lo, Hi = self.orario.riga(giorno, nz, Rk)
        peg = np.where(w > 0, Lo, Hi)
        info.update(nz=nz, w=w, C=C, sp=sp, lordo=float(w @ Rk[nz]), fund=float(w @ Fk[nz]), Pn=Pn)
        info.update(Vc=1 + (C - 1) @ w - sp, Vw=1 + (peg - 1) @ w - sp, Pw=peg @ np.abs(w), gr=C @ np.abs(w))
        return info

    def corri(self, d0: int, d_fine: int, stop: bool = True, nuovo_inizio: bool = False, solo_primo_stop: bool = False, registra: bool = True) -> dict:
        """Dal giorno d0 (un lunedi') fino al giorno d_fine escluso (un lunedi'), ora per ora; conto iniziale 1 (= 1.000 USDT).
        Lo stop (−35% dal massimo, pavimento 65%) e la ripartenza (primo lunedi' dopo lo stop) sono sul conto intero."""
        P_ = len(self.parti)
        S = len(self.simboli)
        nd = d_fine - d0
        val = {p: 1.0 / P_ for p in self.parti}
        att = {p: None for p in self.parti}                 # settimana attiva
        Pusd = {p: np.zeros(S) for p in self.parti}        # posizioni in USDT (solo con i minimi)
        nuova = {p: (nuovo_inizio or self.minimi) for p in self.parti}
        massimo = cap_fase = 1.0
        tgt = d0
        X = np.full((nd, 25), np.nan)
        Y = np.full((nd, 25), np.nan)
        A0n = {}
        eventi, liq1, liq25 = [], [], []
        spese_g, fund_g, giro_g = np.zeros(nd), np.zeros(nd), np.zeros(nd)
        saltate = voluti = 0
        peso_saltato = 0.0
        gar = {"max": 0.0, "esposizione_max": 0.0, "ore_sopra_100": 0, "prima_sopra_100": None}
        from research.programma6 import seconda as sc

        def realizza(d):
            """Alla mezzanotte del giorno d: le parti che finiscono la settimana incassano il loro risultato netto."""
            for p in self.parti:
                a = att[p]
                if a is not None and a["giorno"] + 7 == d:
                    val[p] = a["v"] * (1 + a["lordo"] - a["sp"] - a["fund"])
                    if self.minimi:
                        Pusd[p] = a["Pn"] * (1 + self.R0[p][a["i"]])
                    att[p] = None

        def valori(d, escludi_funding=True):
            tot = 0.0
            for p in self.parti:
                a = att[p]
                if a is None:
                    tot += val[p]
                else:
                    h = (d - a["giorno"]) * 24 - 1
                    tot += a["v"] * (a["Vc"][h] - (0.0 if escludi_funding else a["fund"] * (h + 1) / H)) if h >= 0 else a["v"]
            return tot

        for d in range(d0, d_fine + 1):
            realizza(d)
            giorno_idx = d - d0
            if (d + 3) % 7 == 0:
                A0n[d] = valori(d, escludi_funding=False)
            if d == d_fine:
                break
            A0 = valori(d)
            if d == tgt and d > d0:                         # ripartenza: un settimo del conto di quel lunedi' a ogni parte
                for p in self.parti:
                    val[p] = A0 / P_
                cap_fase = massimo = A0
            massimo = max(massimo, A0)
            if d >= tgt:
                p = (d + 3) % 7
                if p in self.parti and att[p] is None:
                    att[p] = self.settimana(p, d, val[p], Pusd[p], nuova[p])
                    a = att[p]
                    nuova[p] = False
                    voluti += a["voluti"]
                    saltate += a["saltate"]
                    peso_saltato += a["peso_saltato"]
                    spese_g[giorno_idx] += a["v"] * a["sp"]
                    fund_g[giorno_idx] += a["v"] * a["fund"]
                    giro_g[giorno_idx] += a["v"] * a["giro"]
            # le 24 ore del giorno
            attivi = [p for p in self.parti if att[p] is not None]
            cash = sum(val[p] for p in self.parti if att[p] is None)
            hr = {p: (d - att[p]["giorno"]) * 24 for p in attivi}
            v = np.full(24, cash)
            vw = np.full(24, cash)
            pw = np.zeros(24)
            gr = np.zeros(24)
            for p in attivi:
                a = att[p]
                s_ = slice(hr[p], hr[p] + 24)
                v = v + a["v"] * a["Vc"][s_]
                vw = vw + a["v"] * a["Vw"][s_]
                pw = pw + a["v"] * a["Pw"][s_]
                gr = gr + a["v"] * a["gr"][s_]
            X[giorno_idx, 0] = Y[giorno_idx, 0] = A0
            h_stop = None
            if stop and attivi:
                rm = np.maximum(massimo, np.maximum.accumulate(v))
                soglia = np.maximum(b.SOGLIA_STOP * rm, b.SOGLIA_STOP * cap_fase)
                hit = np.flatnonzero(v <= soglia)
                if len(hit):
                    h_stop = int(hit[0])
            last = 23 if h_stop is None else h_stop
            if attivi:
                with np.errstate(divide="ignore", invalid="ignore"):
                    g = np.where(v[:last + 1] > 0, gr[:last + 1] / 5 / v[:last + 1], np.inf)
                    esp = np.where(v[:last + 1] > 0, gr[:last + 1] / v[:last + 1], np.inf)
                gar["max"] = max(gar["max"], float(g.max()))
                gar["esposizione_max"] = max(gar["esposizione_max"], float(esp.max()))
                so = np.flatnonzero(g > 1.0)
                gar["ore_sopra_100"] += len(so)
                if len(so) and gar["prima_sopra_100"] is None:
                    gar["prima_sopra_100"] = f"{sc.data(d)} ora {int(so[0])}"
                l1 = np.flatnonzero(vw[:last + 1] <= b.MARGINE * pw[:last + 1])
                l2 = np.flatnonzero(vw[:last + 1] <= b.MARGINE_ALTO * pw[:last + 1])
                for h in l1:
                    liq1.append((sc.data(d), int(h)))
                for h in l2:
                    liq25.append((sc.data(d), int(h)))
            X[giorno_idx, 1:last + 2] = v[:last + 1]
            Y[giorno_idx, 1:last + 2] = vw[:last + 1]
            if len(v) and last + 1 >= 1:
                massimo = max(massimo, float(v[:last + 1].max()))
            if h_stop is None:
                continue
            # lo stop: tutte le parti chiudono (a mercato, sul peso di ogni parte, senza compensare le monete fra parti)
            tot_chius = 0.0
            dopo = 0.0
            for p in self.parti:
                a = att[p]
                if a is None:
                    dopo += val[p]
                    continue
                h = hr[p] + h_stop
                chius = float((np.abs(a["w"]) * a["C"][h] * self.costo[a["nz"]]).sum())
                f = a["fund"] * (h + 1) / H
                val[p] = a["v"] * (a["Vc"][h] - f - chius)
                dopo += val[p]
                tot_chius += a["v"] * chius
                spese_g[giorno_idx] += a["v"] * chius
                fund_g[giorno_idx] += a["v"] * (f - a["fund"])         # il funding della settimana non finita e' solo fino all'ora dello stop
                att[p] = None
                Pusd[p] = np.zeros(S)
                nuova[p] = True
            X[giorno_idx, h_stop + 2:] = dopo
            Y[giorno_idx, h_stop + 2:] = dopo
            tgt = lunedi_dopo(d)
            eventi.append({"data": sc.data(d), "ora": h_stop, "conto_allo_stop": float(v[h_stop]), "livello": float(soglia[h_stop]),
                           "conto_dopo": float(dopo), "riparte": sc.data(tgt) if tgt < d_fine else "dopo la fine"})
            if solo_primo_stop:
                return {"primo_stop_giorno": d, "eventi": eventi}
        A0n_serie = np.array([A0n[k] for k in sorted(A0n)])
        lun = np.array(sorted(A0n))
        return {"A0n": A0n_serie, "lunedi": lun, "X": X, "Y": Y, "eventi": eventi, "liq1": liq1, "liq25": liq25, "spese_g": spese_g, "fund_g": fund_g,
                "giro_g": giro_g, "garanzia": gar, "voluti": voluti, "saltate": saltate, "peso_saltato": peso_saltato, "d0": d0}


def _dd(S: np.ndarray):
    S = S[np.isfinite(S)]
    picco = np.maximum.accumulate(S)
    dd = S / picco - 1
    return float(dd.min())


def _dd_caso_peggiore(X: np.ndarray, Y: np.ndarray) -> float:
    """Caso peggiore dentro la settimana: ogni punto del caso peggiore (Y) contro il massimo delle chiusure (X) fino a quel punto.
    Non e' il calcolo della 187 (serie Y a blocchi di una settimana): con una parte che cambia ogni giorno i blocchi giornalieri
    metterebbero un salto in su ogni giorno; qui riferimento e varianti hanno la stessa definizione."""
    Xf, Yf = X.ravel(), Y.ravel()
    picco = np.maximum.accumulate(np.where(np.isfinite(Xf), Xf, -np.inf))
    ok = np.isfinite(Yf)
    return float((Yf[ok] / picco[ok] - 1).min())


def misure(res: dict, anno_di) -> dict:
    """Le misure della prova (le stesse della 187) da un conto fatto dal simulatore."""
    from research.programma6 import terza as te
    cp = res["A0n"]
    rit = cp[1:] / cp[:-1] - 1
    lun = res["lunedi"][:-1]
    n = len(rit)
    anni = n * 7 / 365.25
    anno = np.array([anno_di(int(g)) for g in lun])
    ws = pd.Series(rit, index=lun)
    z = te.numeri_settimana(ws)
    z["t"] = z["sharpe"] * math.sqrt(z["settimane"] / 52)
    per_anno = {int(a): float(np.prod(1 + rit[anno == a]) - 1) for a in sorted(set(anno))}
    X, Y = res["X"], res["Y"]
    spese_sett = res["spese_g"].reshape(-1, 7).sum(axis=1)
    fund_sett = res["fund_g"].reshape(-1, 7).sum(axis=1)
    giro_sett = res["giro_g"].reshape(-1, 7).sum(axis=1)
    base = cp[:-1]
    out = {"rendimento_composto": float(cp[-1] / cp[0] - 1), "annuo_composto": float((cp[-1] / cp[0]) ** (1 / anni) - 1), "per_anno_composto": per_anno,
           "settimanale": z, "discesa_fine_settimana": _dd(cp), "discesa_dentro_chiusure_orarie": _dd(X.ravel()), "discesa_dentro_caso_peggiore": _dd_caso_peggiore(X, Y),
           "settimana_peggiore": float(rit.min()), "settimana_peggiore_data": None,
           "spese_annue_punti": float((spese_sett / base).mean() * 52), "funding_annuo_punti": float((fund_sett / base).mean() * 52),
           "costo_medio_per_unita_di_giro": float(spese_sett.sum() / max(giro_sett.sum(), 1e-12)),
           "stop_scatti": len(res["eventi"]), "stop_eventi": res["eventi"], "liquidazioni_1pc_ore": len(res["liq1"]), "liquidazioni_2_5pc_ore": len(res["liq25"]),
           "liquidazioni_1pc_giorni": len({(a) for a, _ in res["liq1"]}), "liquidazioni_2_5pc_giorni": len({(a) for a, _ in res["liq25"]}),
           "garanzia": res["garanzia"], "equity_finale": float(cp[-1] / cp[0]), "variazioni_volute": res["voluti"], "variazioni_saltate": res["saltate"],
           "peso_saltato_totale": res["peso_saltato"]}
    return out, ws, rit


def rischio_stop(conto: Conto, lun_giorni: np.ndarray, d_fine: int, **kw) -> dict:
    """Partendo da ogni lunedi' (conto 1, fase nuova, apertura dal vuoto), lo stop scatta entro FINESTRA settimane?"""
    n = len(lun_giorni)
    scatta = np.zeros(n, bool)
    primo = np.full(n, -1)
    for s, d0 in enumerate(lun_giorni):
        fine = min(int(d0) + 7 * FINESTRA, d_fine)
        r = conto.corri(int(d0), fine, nuovo_inizio=True, solo_primo_stop=True)
        if "primo_stop_giorno" in r:
            scatta[s] = True
            primo[s] = (r["primo_stop_giorno"] - int(d0)) // 7
    complete = np.array([int(d0) + 7 * FINESTRA <= d_fine for d0 in lun_giorni])
    return {"partenze_con_52_settimane_complete": int(complete.sum()), "con_stop_entro_52_complete": int((scatta & complete).sum()),
            "quota_complete": float((scatta & complete).sum() / complete.sum()), "partenze_totali": n,
            "con_stop_entro_52_o_fine_dati_tutte": int(scatta.sum()), "quota_tutte": float(scatta.mean()),
            "primo_stop_settimana_dalla_partenza_mediana": float(np.median(primo[scatta & complete])) if (scatta & complete).any() else None}


def composto_senza(x: np.ndarray, i: int) -> float:
    return float(np.prod(np.delete(1 + x, i)) - 1)


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import ottava as ot, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan = vault.pannello_sviluppo()
    simboli = list(pan["simboli"])
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    parte = {p: serie_parte(pan, p) for p in range(7)}
    ctx = {"pan": pan, "simboli": simboli, "costo": sc.costi_moneta(simboli), "ore": ore, "parte": parte}
    # controllo: la parte del lunedi' e' F5 del lunedi' della 187
    from research.programma7 import centottantasettesima as p187
    c187 = p187.contesto_sviluppo()
    k0 = {int(g): i for i, g in enumerate(parte[0]["giorni"])}
    righe187 = [k0[int(g)] for g in c187["lunedi"]]
    assert np.allclose(parte[0]["W5"][righe187], c187["W5"]) and np.allclose(parte[0]["R"][righe187], c187["R"], equal_nan=True), "parte lunedi' diversa da F5 della 187"
    log(f"[pronto] {time.time() - t0:.0f}s commit {cm}")
    d_inizio = int(se.INIZIO)
    assert (d_inizio + 3) % 7 == 0
    # la fine: tutte le parti devono avere la settimana finita entro il 31 dicembre 2024 per ogni giorno del conto
    d_fine = ((vault.GIORNO_FINE - 5) // 1)                    # ultimo giorno con una settimana finita: GIORNO_FINE - 6 (decisione); il conto arriva fino alla mezzanotte dopo
    while (d_fine + 3) % 7 != 0:
        d_fine -= 1
    lun_giorni = np.arange(d_inizio, d_fine, 7)
    anno_di = lambda g: pd.Timestamp(g * 86400, unit="s").year
    log(f"settimane {len(lun_giorni)} da {sc.data(d_inizio)} a {sc.data(int(lun_giorni[-1]))}, fine conto {sc.data(d_fine)}")
    g_fine = vault.GIORNO_FINE
    orario = Orario(ore, simboli, d_inizio, g_fine)
    scala = "giornaliera (sette parti, una decide ogni giorno, quantita' ferme per 7 giorni), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"m": M, "esposizione_lorda": 3.0, "stop": 0.35, "pavimento": 0.65, "margine": b.MARGINE, "spese": "a limite", "ripartenza": "primo lunedi' dopo lo stop",
                  "periodo": f"{sc.data(d_inizio)}..{sc.data(d_fine)} (conto fino alla mezzanotte)"}
    par = {"R": par_comune | {"variante": "riferimento A: F5 intera lunedi'", "parti": 1, "minimi": False},
           "A": par_comune | {"variante": "A: sette parti", "parti": 7, "minimi": False},
           "RB": par_comune | {"variante": "riferimento B: F5 intera, 1.000 USDT con minimi", "parti": 1, "minimi": True, "capitale_usdt": CAPITALE_USDT, "filtri": "vero, 2026-11-06"},
           "B": par_comune | {"variante": "B: sette parti, 1.000 USDT con minimi", "parti": 7, "minimi": True, "capitale_usdt": CAPITALE_USDT, "filtri": "vero, 2026-11-06"}}
    cfg = {"R": ([0], False), "A": (list(range(7)), False), "RB": ([0], True), "B": (list(range(7)), True)}
    ris, sett, rischio, resu = {}, {}, {}, {}
    for nome in ("R", "A", "RB", "B"):
        tv = time.time()
        try:
            parti, minimi = cfg[nome]
            cn = Conto(ctx, parti, orario, minimi)
            if not minimi:
                cn.prepara_senza_minimi()
            r = cn.corri(d_inizio, d_fine)
            m_, ws, rit = misure(r, anno_di)
            m_["settimana_peggiore_data"] = sc.data(int(ws.index[int(np.argmin(rit))]))
            vault.controlla_serie(ws, "settimane")
            ris[nome], sett[nome], resu[nome] = m_, ws, rit
            m_["composto_senza_settimana_migliore"] = composto_senza(rit, int(np.argmax(rit)))
            ws.rename("netto").to_csv(RIS / f"settimane_{ {'R': 'riferimento_A', 'A': 'A', 'RB': 'riferimento_B', 'B': 'B'}[nome] }.csv.gz")
            rischio[nome] = rischio_stop(cn, lun_giorni, d_fine)
            log(f"[{nome}] {time.time() - tv:.0f}s stop {m_['stop_scatti']} liq {m_['liquidazioni_1pc_ore']}/{m_['liquidazioni_2_5pc_ore']} comp {m_['rendimento_composto']:+.2f} "
                f"saltate {m_['variazioni_saltate']}/{m_['variazioni_volute']} rischio52 {rischio[nome]['quota_complete']:.2f}")
        except Exception as e:
            prove.registra(ID, ID_VAR[nome], par[nome], scala, len(lun_giorni), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise

    # ---------- esame in vigore ----------
    ultimo_lunedi = int(lun_giorni[-1])
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}

    def mis(nome):
        r = ris[nome]
        return {**te.numeri_settimana(sett[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    esami = {}
    ex_ab = ast.esame({"188 A": sett["A"], "188 B": sett["B"]}, {"188 A": mis("A"), "188 B": mis("B")}, base=(serie_m, soli))
    esami["A"], esami["B"] = ex_ab["candidate"]["188 A"]["in_vigore"], ex_ab["candidate"]["188 B"]["in_vigore"]
    for nome in ("R", "RB"):
        e_ = ast.esame({f"188 {nome}": sett[nome]}, {f"188 {nome}": mis(nome)}, base=(serie_m, soli))
        esami[nome] = e_["candidate"][f"188 {nome}"]["in_vigore"]
    (RIS / "esame.json").write_text(json.dumps(esami, indent=1, default=b.conv))
    log(f"[esame] {time.time() - t0:.0f}s")

    # ---------- contro il riferimento e condizione di promettente ----------
    confr, esito = {}, {}
    for nome, rif in (("A", "R"), ("B", "RB")):
        x, y = ris[nome], ris[rif]
        diff = resu[nome] - resu[rif]
        cond = {"zero_liquidazioni_1pc_e_2_5pc": x["liquidazioni_1pc_ore"] == 0 and x["liquidazioni_2_5pc_ore"] == 0,
                "meno_stop_oppure_discesa_dentro_piu_corta_di_3_punti": bool(x["stop_scatti"] < y["stop_scatti"] or
                                                                          x["discesa_dentro_caso_peggiore"] >= y["discesa_dentro_caso_peggiore"] + 0.03),
                "annuo_almeno_95pc_del_riferimento": x["annuo_composto"] >= 0.95 * y["annuo_composto"],
                "probabilita_esame_non_piu_bassa": esami[nome]["probabilita"] >= esami[rif]["probabilita"]}
        confr[nome] = {"riferimento": rif, "condizioni": cond, "rapporto_annuo_su_riferimento": x["annuo_composto"] / y["annuo_composto"],
                       "t_robusto_differenza_settimanale": nw_t(diff), "media_differenza_settimanale": float(diff.mean()),
                       "esame_in_vigore": {k: esami[nome][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                       "esame_riferimento": {k: esami[rif][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo")},
                       "promettente": bool(all(cond.values()))}
        esito[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in ("R", "A", "RB", "B"):
        r = ris[nome]
        misure_reg = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore",
                                        "discesa_dentro_chiusure_orarie", "stop_scatti", "liquidazioni_1pc_ore", "liquidazioni_2_5pc_ore", "spese_annue_punti",
                                        "funding_annuo_punti", "costo_medio_per_unita_di_giro", "variazioni_volute", "variazioni_saltate", "peso_saltato_totale")}
        misure_reg |= {"garanzia_max": r["garanzia"]["max"], "rischio_stop_52_settimane": rischio[nome], "t": r["settimanale"]["t"], "esame": esami[nome]["esito"],
                       "probabilita_esame": esami[nome]["probabilita"]}
        if nome in confr:
            misure_reg["condizioni"] = confr[nome]["condizioni"]
        prove.registra(ID, ID_VAR[nome], par[nome], scala, len(lun_giorni), misure_reg, esito.get(nome, "riferimento"),
                       note="riferimento, non variante" if nome in ("R", "RB") else "", seme=SEME, commit=cm)

    def pulisci(o):
        if isinstance(o, dict):
            return {k: pulisci(v) for k, v in o.items() if not str(k).startswith("_")}
        return o
    out = {"commit": cm, "periodo": par_comune["periodo"], "settimane": len(lun_giorni), "risultati": pulisci(ris), "rischio_stop": rischio, "esami": esami,
           "confronto": confr, "esito": esito}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=b.conv))
    for nome in ("R", "A", "RB", "B"):
        p = ris[nome]
        log(f"{nome} {esito.get(nome, 'rif')} comp {p['rendimento_composto']:+.2f} annuo {p['annuo_composto']:+.3f} disc {p['discesa_fine_settimana']:.3f}/{p['discesa_dentro_caso_peggiore']:.3f} "
            f"stop {p['stop_scatti']} liq {p['liquidazioni_1pc_ore']}/{p['liquidazioni_2_5pc_ore']} rischio52 {rischio[nome]['quota_complete']:.2f} esame {esami[nome]['probabilita']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
