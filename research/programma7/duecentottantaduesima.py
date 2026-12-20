"""Prova 282 (DUECENTOTTANTADUESIMA.md + verifica_duecentottantaduesima.md, commit regole 02469a9): F5 con la tendenza (F5T = T1_s della 278), con lo stop
controllato al minuto sul prezzo mark e con un tetto per moneta (50% e 30% del capitale).
Il motore orario e le misure si importano dalla 257 (duecentocinquantasettesima.py), dalla 275 e dalla 278, che non si toccano; qui si copiano
`periodi` (con minimo e massimo orari) e `simula_m` (la `simula` della 257 con lo stop orario o al minuto). Il metodo dei giorni a rischio e della
lettura del mark a 1 minuto e' copiato da audits/repro/prova278_2026-12-19.py (non importato).
Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024 (ultimo giorno 20086).   Uso:  python3 -m research.programma7.duecentottantaduesima
"""
from __future__ import annotations

import datetime as dt
import io
import json
import math
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7.duecentocinquantasettesima import MM, SOGLIA_STOP, commit, conv, lun_ok, metriche
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantaduesima"
MARK = RIS / "mark_1m"
ID = "duecentottantaduesima"
SEME = 0
SCALA = "settimanale con candele a 1 ora; stop al minuto sul prezzo mark nei giorni a rischio"
ULTIMO_GIORNO = 20086                       # 29 dicembre 2024; i minuti dal 1 gennaio 2025 non si scaricano mai
MARGINE_RISCHIO = 1.03                      # verifica punto 1: 3 punti di margine sulla soglia
QUOTA_MANCANTE = 0.05                       # verifica punto 3
MAX_GIORNI, MAX_FILE = 450, 20000        # alzati il 20 dicembre 2026 (DUECENTOTTANTADUESIMA.md, commit 28fe914)
H, ND = 168, 7
URL = "https://data.binance.vision/data/futures/um/daily/markPriceKlines/{s}/1m/{s}-1m-{d}.zip"
LOGF = None


def log(*a):
    r = " ".join(str(x) for x in a)
    if LOGF:
        with open(LOGF, "a") as f:
            f.write(r + "\n")


class Fermati(Exception):
    pass


# =====================================================================================================================================
# Il tetto per moneta (verifica punti 8, 9, 10)
# =====================================================================================================================================
def tetto(Wv, c):
    """Wv in scala W5 (somma dei lati 1); il tetto vale sul peso di capitale w = Wv * MM. Restituisce (Wv con tetto, contanti per riga e per lato [lunghi, corti])."""
    X = Wv * MM
    out = X.copy()
    cont = np.zeros((len(X), 2))
    for r in range(len(X)):
        for lato, sel in enumerate((X[r] > 0, X[r] < 0)):
            idx = np.flatnonzero(sel)
            if len(idx) == 0:
                continue
            x = np.abs(X[r, idx])
            tot = x.sum()
            a_tetto = np.zeros(len(idx), bool)
            for _ in range(len(idx) + 1):
                sopra = (x > c + 1e-12) & ~a_tetto
                if not sopra.any():
                    break
                ecc = float((x[sopra] - c).sum())
                x[sopra] = c
                a_tetto |= sopra
                libere = ~a_tetto
                if not libere.any() or x[libere].sum() <= 0:
                    break                                   # l'eccesso resta in contanti
                x[libere] += ecc * x[libere] / x[libere].sum()
            out[r, idx] = (1.0 if lato == 0 else -1.0) * x
            cont[r, lato] = float(tot - x.sum())
    return out / MM, cont


# =====================================================================================================================================
# I periodi settimanali con minimo e massimo orari (copia di d257.periodi_F5 piu' Lo e Hi; i buchi riempiti col minimo e massimo del giorno come nell'audit 278)
# =====================================================================================================================================
def periodi(cx, Wv):
    from research.programma6 import cinquantaseiesima as cs, sesta as se
    from research.programma7 import centosettantaquattresima as c174
    ctx = {**cx["ctx5"], "W5": Wv}
    pan, ps = cx["pan"], cx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    assert len(righe) == 208 and righe[0] + 207 == righe[-1]
    tronc = c174.conta(ctx, MM, nrow)
    sen = tronc.iloc[righe[0]:nrow]
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(ctx, righe, lg, anno)
    t0 = int(pan["t0"])
    Hd, Ld, Od = pan["high"], pan["low"], pan["open"]
    fill = 0
    GG = []
    for k, (nz, C, Lo, Hi) in enumerate(G):
        Lo, Hi = Lo.copy(), Hi.copy()
        i = int(lg[k] - t0)
        for q, j in enumerate(nz):
            if np.all(C[:-1, q] == 1.0) and np.all(Lo[:-1, q] == 1.0):          # moneta senza candele orarie in quella settimana
                o0 = Od[i, j]
                if np.isfinite(o0) and o0 > 0:
                    for dd in range(7):
                        lo_, hi_ = Ld[i + dd, j], Hd[i + dd, j]
                        if np.isfinite(lo_) and np.isfinite(hi_):
                            Lo[dd * 24:(dd + 1) * 24, q] = lo_ / o0
                            Hi[dd * 24:(dd + 1) * 24, q] = hi_ / o0
                            fill += 1
        GG.append((nz, C, Lo, Hi))
    ap = {}
    W5, simboli, costo, ore = ctx["W5"], ctx["simboli"], ctx["costo"], ctx["ore"]

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": "F5", "H": H, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in GG], "C": [g[1] for g in GG], "Lo": [g[2] for g in GG],
            "Hi": [g[3] for g in GG], "w": [W5[righe[k], GG[k][0]] * MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(),
            "lordo": sen["lordo"].to_numpy(), "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura, "simboli": simboli,
            "giorni_riempiti_dal_pannello": fill}


# =====================================================================================================================================
# I minuti del mark (data.binance.vision, solo script, solo giorni fino al 29 dicembre 2024)
# =====================================================================================================================================
class Mark:
    def __init__(self):
        MARK.mkdir(parents=True, exist_ok=True)
        self.cache = {}                       # (simbolo, giorno) -> (o0, chiusure[1440]) oppure None
        self.richiesti = set()                # (simbolo, giorno) chiesti
        self.giorni = set()
        self.scaricati = 0
        self.assenti = 0                      # 404 (file che non esiste)
        self.errori_rete = 0

    def _scarica(self, simb, data):
        """Scarica lo zip, ne tiene solo (apertura del minuto 0, chiusure dei 1.440 minuti) in un .npz compatto e cancella lo zip. Restituisce (o0, chiusure) o None."""
        import shutil
        fn = MARK / f"{simb}-1m-{data}.npz"
        nd = MARK / f"{simb}-1m-{data}.assente"
        if fn.exists():
            z = np.load(fn)
            return float(z["o0"]), z["c"]
        if nd.exists():
            return None
        if shutil.disk_usage(MARK).free < 2 * 1024 ** 3:
            raise Fermati("spazio libero sotto 2 GB")
        import requests
        for prova in range(4):
            try:
                r = requests.get(URL.format(s=simb, d=data), timeout=60)
                if r.status_code == 200:
                    self.scaricati += 1
                    return self._compatta(r.content, fn)
                if r.status_code == 404:
                    nd.write_text("404")
                    self.assenti += 1
                    return None
            except Fermati:
                raise
            except Exception:
                pass
            time.sleep(1.5 * (prova + 1))
        self.errori_rete += 1
        return None

    @staticmethod
    def _compatta(contenuto, fn):
        try:
            with zipfile.ZipFile(io.BytesIO(contenuto)) as z:
                with z.open(z.namelist()[0]) as fh:
                    y = pd.read_csv(fh, header=None, usecols=[0, 1, 2, 3, 4])
            y = y[pd.to_numeric(y[0], errors="coerce").notna()].astype(float)
            tt = y[0].to_numpy(np.int64)
            if len(tt) and tt.max() > 1e14:
                tt = tt // 1000
            mi = (tt // 60000) % 1440
            o = pd.DataFrame({"o": y[1].to_numpy(), "c": y[4].to_numpy()}, index=mi)
            o = o[~o.index.duplicated()].reindex(np.arange(1440)).ffill().bfill()
            if np.isfinite(o.to_numpy()).all() and (o["o"].iloc[0] > 0):
                np.savez_compressed(fn, o0=np.float64(o["o"].iloc[0]), c=o["c"].to_numpy())
                return float(o["o"].iloc[0]), o["c"].to_numpy()
        except Exception:
            pass
        return None

    def leggi(self, simb, giorno):
        from research.programma6 import seconda as sc
        simb = sc.simbolo_base(simb)[0]
        if giorno > ULTIMO_GIORNO:
            raise Fermati(f"guardia: giorno {giorno} oltre il 29 dicembre 2024 (periodo chiuso)")
        ch = (simb, giorno)
        self.richiesti.add(ch)
        self.giorni.add(giorno)
        if len(self.giorni) > MAX_GIORNI or len(self.richiesti) > MAX_FILE:
            raise Fermati(f"limite superato: {len(self.giorni)} giorni, {len(self.richiesti)} file (limiti {MAX_GIORNI} e {MAX_FILE})")
        if ch in self.cache:
            return self.cache[ch]
        data = (dt.date(1970, 1, 1) + dt.timedelta(days=int(giorno))).isoformat()
        res = self._scarica(simb, data)
        self.cache[ch] = res
        return res


# =====================================================================================================================================
# Il motore: la simula della 257 con lo stop orario ("ora") o al minuto nei giorni a rischio ("minuto"). Regola None: start = 0 sempre.
# =====================================================================================================================================
def simula_m(P, modo, mark=None):
    assert modo in ("ora", "minuto")
    n = P["n"]
    day0, costo, simboli = P["day0"], P["costo"], P["simboli"]
    cap, massimo, cap_fase, fuori_fino, piatto, ecc = 1.0, 1.0, 1.0, -1, False, 1.0
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = 0.0
    eventi, chiusure = [], []
    rischio = []                              # (k, d) giorni a rischio nelle settimane in mercato
    seg = {}                                  # (k, d) -> 1440 valori del conto al minuto (giorni letti)
    st = {"giorni_letti": 0, "giorni_non_letti_per_monete_mancanti": [], "stop_orari_non_confermati": 0, "stop_al_minuto_senza_stop_orario": 0,
          "stop_al_minuto": 0, "stop_orari_nei_giorni_non_letti": 0, "monete_mancanti_sotto_5": 0, "scarto_mark_ora23": []}
    peso_lun, peso_sett = np.zeros(n), np.zeros(n)
    peso_sett_moneta = [None] * n
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k * ND:(k + 1) * ND] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
            ecc = cap
        nz, C, Lo, Hi, w = P["nz"][k], P["C"][k], P["Lo"][k], P["Hi"][k], P["w"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        ecc = max(ecc, massimo)
        capS = cap
        V = 1 + (C - 1) @ w - spseg
        spese_tot += spseg
        Xh[base:base + H] = capS * V
        # --- il filtro dei giorni a rischio (verifica punto 1)
        Xw, Xb = np.where(w > 0, Lo, Hi), np.where(w > 0, Hi, Lo)
        Vp = capS * (1 + (Xw - 1) @ w - spseg)
        Vb = capS * (1 + (Xb - 1) @ w - spseg)
        ecc_t = np.maximum.accumulate(np.maximum(ecc, np.maximum(Vb, capS * V)))
        a_rischio_h = Vp <= MARGINE_RISCHIO * np.maximum(SOGLIA_STOP * ecc_t, SOGLIA_STOP * cap_fase)
        a_rischio = a_rischio_h.reshape(7, 24).any(axis=1)
        peso_lun[k] = float(np.abs(w).max()) if len(w) else 0.0
        ev = None                                         # ("stop", t, m) con m = minuto dentro l'ora (None se orario)
        riga_ev = None
        for d in range(7):
            if a_rischio[d]:
                rischio.append((k, d))
            letto = False
            if modo == "minuto" and a_rischio[d]:
                giorno = int(day0[k]) + d
                rel = np.zeros((1440, len(nz)))
                mancano = 0.0
                nomanca = []
                for q, j in enumerate(nz):
                    rr = mark.leggi(simboli[j], giorno)
                    A = C[d * 24 - 1, q] if d > 0 else 1.0
                    if rr is None:
                        mancano += abs(w[q])
                        nomanca.append(simboli[j])
                        rel[:, q] = np.repeat(C[d * 24:(d + 1) * 24, q], 60)
                    else:
                        rel[:, q] = A * rr[1] / rr[0]
                quota = mancano / np.abs(w).sum()
                if quota > QUOTA_MANCANTE:
                    st["giorni_non_letti_per_monete_mancanti"].append({"giorno": giorno, "monete": nomanca, "quota_peso": float(quota)})
                else:
                    letto = True
                    st["giorni_letti"] += 1
                    if nomanca:
                        st["monete_mancanti_sotto_5"] += len(nomanca)
                    ok = [q for q, j in enumerate(nz) if simboli[j] not in nomanca]
                    if ok:
                        st["scarto_mark_ora23"].append(float(np.abs(rel[1439, ok] - C[d * 24 + 23, ok]).max()))
                    Vm = 1 + (rel - 1) @ w - spseg
                    vm = capS * Vm
                    # il controllo orario di confronto (conta gli stop orari non confermati)
                    vh = capS * V[d * 24:(d + 1) * 24]
                    rh = np.maximum.accumulate(np.maximum(run_max, vh))
                    orario_scatterebbe = bool((vh <= np.maximum(SOGLIA_STOP * rh, SOGLIA_STOP * cap_fase)).any())
                    rm = np.maximum.accumulate(np.maximum(run_max, vm))
                    colpo = vm <= np.maximum(SOGLIA_STOP * rm, SOGLIA_STOP * cap_fase)
                    if colpo.any():
                        m = int(np.argmax(colpo))
                        t = d * 24 + m // 60
                        ev = ("stop", t, m % 60)
                        st["stop_al_minuto"] += 1
                        if not orario_scatterebbe:
                            st["stop_al_minuto_senza_stop_orario"] += 1
                        chius = float((np.abs(w) * rel[m] * costo[nz]).sum())
                        f = P["fund"][k] * (t + (m % 60 + 1) / 60) / H
                        r = (Vm[m] - 1) - f - chius
                        spese_tot += chius
                        valore = float(vm[m])
                        cap = capS * (1 + r)
                        v2 = vm.copy()
                        v2[m + 1:] = cap
                        seg[(k, d)] = v2
                        riga_ev = (valore, t, m % 60)
                        break
                    if orario_scatterebbe:
                        st["stop_orari_non_confermati"] += 1
                    run_max = max(run_max, float(vm.max()))
                    seg[(k, d)] = vm
            if letto:
                continue
            # --- controllo orario (come la simula della 257)
            for t in range(d * 24, d * 24 + 24):
                v = capS * V[t]
                run_max = max(run_max, v)
                if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    if not a_rischio[d]:
                        raise Fermati(f"il filtro dei giorni a rischio non e' sicuro: stop orario fuori da un giorno a rischio (settimana {k}, giorno {d}, ora {t % 24})")
                    ev = ("stop", t, None)
                    if modo == "minuto":
                        st["stop_orari_nei_giorni_non_letti"] += 1
                    chius = float((np.abs(w) * C[t] * costo[nz]).sum())
                    f = P["fund"][k] * (t + 1) / H
                    r = (V[t] - 1) - f - chius
                    spese_tot += chius
                    riga_ev = (float(v), t, None)
                    cap = capS * (1 + r)
                    break
            if ev is not None:
                break
        fine_t = (H - 1) if ev is None else ev[1]
        for dday in range(0, fine_t // 24):
            E[k * ND + dday] = capS * (V[24 * dday + 23] - P["fund"][k] * (24 * dday + 24) / H)
        # peso massimo della settimana (fino allo stop incluso)
        tfin = fine_t + 1
        Vt = np.maximum(V[:tfin], 1e-9)
        pm = np.abs(w[None, :] * C[:tfin]) / Vt[:, None]
        peso_sett[k] = float(pm.max()) if pm.size else 0.0
        peso_sett_moneta[k] = (simboli[nz[int(np.unravel_index(pm.argmax(), pm.shape)[1])]], peso_sett[k]) if pm.size else None
        if ev is None:
            r = P["lordo"][k] - spseg - P["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            ecc = max(ecc, float(ecc_t.max()), massimo)
            E[k * ND + ND - 1] = cap
            continue
        t = ev[1]
        E[k * ND + t // 24:(k + 1) * ND] = cap
        Xh[base + t + 1:base + H] = cap
        D = int(day0[k]) + t // 24
        fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
        eventi.append({"giorno": D, "ora": t % 24, "minuto": ev[2], "valore_conto": riga_ev[0], "riparte_periodo": int(fuori_fino), "conto_dopo": float(cap)})
    return {"E": E, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "eventi": eventi, "chiusure": chiusure, "cap": cap, "rischio": rischio, "seg": seg, "stat": st,
            "peso_lun": peso_lun, "peso_sett": peso_sett, "peso_sett_moneta": peso_sett_moneta}


def discese_minuto(s, n, anno_giorni):
    """Discesa sulla serie dei valori: ore del motore, con i giorni letti sostituiti dai 1.440 minuti. Restituisce (2021-2024, 2022-2024)."""
    Xh, seg = s["Xh"], s["seg"]
    pezzi, pos = [], 0
    h22 = (int(np.flatnonzero(anno_giorni == 2022)[0])) * 24
    for (k, d) in sorted(seg):
        a = k * H + 24 * d
        pezzi.append(Xh[pos:a])
        pezzi.append(seg[(k, d)])
        pos = a + 24
    pezzi.append(Xh[pos:])
    X = np.concatenate([[1.0], np.concatenate(pezzi)])
    dd = float((X / np.maximum.accumulate(X) - 1).min())
    # 2022-2024: il punto di partenza e' la prima ora del 2022 nella serie
    extra = sum(1416 for (k, d) in seg if k * H + 24 * d + 24 <= h22)
    p22 = 1 + h22 + extra
    Y = X[p22:]
    dd22 = float((Y / np.maximum.accumulate(Y) - 1).min())
    return dd, dd22


def main() -> int:
    global LOGF
    from research.programma6 import asticella as ast, sesta as se, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    LOGF = RIS / "log.txt"
    t0 = time.time()
    cm = commit()
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    from research.programma6 import ottava as ot
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    assert len(righe) == 208 and len(ps["lunedi"]) == 260
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == se.INIZIO and giorni_F[-1] == ULTIMO_GIORNO
    anno_g = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    lun_s = (int(giorni_F[0]) + 7 * np.arange(208)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    W5 = cx["W5"]
    tend = d278.tendenze278(pan, lun)["T1"]
    WT = pesi_sm(W5, sig_s, tend, "s")[0]
    assert WT.shape == W5.shape
    log(f"[pronto] {time.time() - t0:.0f}s")
    # ---- le serie: R (F5 com'e'), A (F5T), B (F5T tetto 50%), C (F5T tetto 30%)
    cap_info = {}
    Wv = {"R": W5, "A": WT}
    for nome, c in (("B", 0.50), ("C", 0.30)):
        Wc, cont = tetto(WT, c)
        Wv[nome] = Wc
        X = np.abs(Wc * MM)
        assert X.max() <= c + 1e-9, (nome, X.max())
        r = righe
        an_r = pd.to_datetime(ps["lunedi"][r] * 86400, unit="s").year.to_numpy()
        cap_info[nome] = {"tetto": c, "contanti_medi_lunghi": float(cont[r, 0].mean()), "contanti_medi_corti": float(cont[r, 1].mean()),
                          "contanti_medi_per_anno": {int(a): {"lunghi": float(cont[r][an_r == a, 0].mean()), "corti": float(cont[r][an_r == a, 1].mean())} for a in sorted(set(an_r))},
                          "righe_con_contanti": int((cont[r].sum(axis=1) > 1e-9).sum()), "peso_massimo_lunedi": float(X[r].max())}
    log("tetto:", json.dumps(cap_info, default=conv))
    P = {nome: periodi(cx, W) for nome, W in Wv.items()}
    log(f"[periodi] {time.time() - t0:.0f}s riempiti dal pannello: " + str({k: v["giorni_riempiti_dal_pannello"] for k, v in P.items()}))
    simboli = cx["simboli"]

    # ------------------------------------------------ prima passata: le 4 serie con lo stop orario (senza scaricare) e i giorni a rischio
    ora = {}
    for nome in ("R", "A", "B", "C"):
        try:
            ora[nome] = simula_m(P[nome], "ora")
        except Fermati as e:
            log("FERMATO nella passata orario", nome, e)
            prove.registra(ID, f"{nome}_ora", {"serie": nome, "stop": "orario"}, SCALA, 0, {"errore": str(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"FERMATO ({nome}, stop orario): {e}")
            return 1
    # controllo: la mia versione "ora" ridà la simula della 257 identica
    for nome in ("R", "A"):
        s257 = d257.simula({**P[nome]}, None, True, "giusto")
        assert np.allclose(s257["E"], ora[nome]["E"], rtol=1e-12, atol=0), f"{nome}: la simula orario di questo file non ridà la 257"
    giorni_rischio = {}
    file_tot = set()
    for nome in ora:
        gl = sorted({int(P[nome]["day0"][k]) + d for k, d in ora[nome]["rischio"]})
        giorni_rischio[nome] = gl
        for k, d in ora[nome]["rischio"]:
            for j in P[nome]["nz"][k]:
                file_tot.add((simboli[j], int(P[nome]["day0"][k]) + d))
    distinti = sorted(set().union(*[set(v) for v in giorni_rischio.values()]))
    pri = {"giorni_a_rischio_per_serie_orario": {k: len(v) for k, v in giorni_rischio.items()}, "giorni_distinti": len(distinti), "file_da_leggere": len(file_tot),
           "limiti": {"giorni": MAX_GIORNI, "file": MAX_FILE}, "date": [(dt.date(1970, 1, 1) + dt.timedelta(days=g)).isoformat() for g in distinti],
           "nota": "prima passata: giorni a rischio delle 4 serie con il percorso orario (senza scaricare); le serie al minuto possono aggiungerne dopo uno stop diverso"}
    (RIS / "giorni_a_rischio.json").write_text(json.dumps(pri, indent=1, default=conv))
    log(f"[prima passata] giorni a rischio distinti {len(distinti)}, file {len(file_tot)}")
    if len(distinti) > MAX_GIORNI or len(file_tot) > MAX_FILE:
        print(f"FERMATO: giorni a rischio {len(distinti)} (limite {MAX_GIORNI}) o file {len(file_tot)} (limite {MAX_FILE}); elenco in {RIS / 'giorni_a_rischio.json'}")
        return 1

    # ------------------------------------------------ controlli delle basi
    controlli = {}
    base_rif = pd.read_csv(d257.RIS / "base_F5.csv.gz")
    assert (base_rif["giorno"].to_numpy() == giorni_F).all()
    cf = base_rif["capitale_fine_giorno"].to_numpy()
    d1 = float(abs(ora["R"]["E"][-1] / cf[-1] - 1))
    controlli["R_ora_contro_base_F5_257"] = {"finale_mio": float(ora["R"]["E"][-1]), "finale_257": float(cf[-1]), "differenza_finale": d1, "differenza_massima_giornaliera": float(np.abs(ora["R"]["E"] / cf - 1).max()),
                                             "regge": bool(d1 < 1e-3)}
    r278 = pd.read_csv(d278.RIS / "giorni_F5_T1_s.csv.gz")
    assert (r278["giorno"].to_numpy() == giorni_F).all()
    c278 = r278["capitale_fine_giorno"].to_numpy()
    d2 = float(abs(ora["A"]["E"][-1] / c278[-1] - 1))
    Ea = np.concatenate([[1.0], ora["A"]["E"]])
    fermi_mio = sorted(int(g) for g in giorni_F[(Ea[1:] / Ea[:-1] - 1) == 0])
    rend278 = r278["rendimento"].to_numpy()
    fermi_278 = sorted(int(g) for g in giorni_F[rend278 == 0])
    controlli["A_ora_contro_F5_T1_s_278"] = {"finale_mio": float(ora["A"]["E"][-1]), "finale_278": float(c278[-1]), "differenza_finale": d2,
                                             "differenza_massima_giornaliera": float(np.abs(ora["A"]["E"] / c278 - 1).max()), "stop_miei": [(e["giorno"], e["ora"]) for e in ora["A"]["eventi"]],
                                             "stessi_giorni_fermi": fermi_mio == fermi_278, "regge": bool(d2 < 1e-3 and fermi_mio == fermi_278)}
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
    for nome, cc in controlli.items():
        prove.registra(ID, f"controllo_{nome}", {"controllo": nome, "soglia": 0.001}, SCALA, 208, cc, "regge" if cc["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log("controlli", json.dumps({k: v["regge"] for k, v in controlli.items()}), {k: v["differenza_finale"] for k, v in controlli.items()})
    if not all(c["regge"] for c in controlli.values()):
        print("CONTROLLO DELLE BASI NON PASSA: mi fermo", {k: v["differenza_finale"] for k, v in controlli.items()})
        return 1

    # ------------------------------------------------ le serie al minuto
    mark = Mark()
    from concurrent.futures import ThreadPoolExecutor
    from research.programma6 import seconda as sc_
    def _pre(ch):
        if ch[1] > ULTIMO_GIORNO:
            raise Fermati("guardia periodo chiuso")
        mark._scarica(sc_.simbolo_base(ch[0])[0], (dt.date(1970, 1, 1) + dt.timedelta(days=int(ch[1]))).isoformat())
    with ThreadPoolExecutor(12) as ex_:                      # solo accelerazione dello scarico dei file della prima passata (stessi file, stessa cache)
        list(ex_.map(_pre, sorted(file_tot)))
    log(f"[precarica] {time.time() - t0:.0f}s scaricati {mark.scaricati} assenti {mark.assenti} errori {mark.errori_rete}")
    ser = {}
    ordine = [("R", "ora"), ("A", "ora"), ("B", "ora"), ("C", "ora"), ("R", "minuto"), ("A", "minuto"), ("B", "minuto"), ("C", "minuto")]
    for nome, modo in ordine:
        idn = f"{nome}_{modo}"
        parm = {"serie": nome, "tendenza": "T1_s" if nome != "R" else "nessuna", "tetto": {"R": None, "A": None, "B": 0.50, "C": 0.30}[nome], "m": MM, "stop": 0.35,
                "stop_controllo": modo, "restart": "giusto", "periodo": "2021-01-04..2024-12-29"}
        try:
            s = ora[nome] if modo == "ora" else simula_m(P[nome], "minuto", mark)
            mt, rg, wk = metriche(s, giorni_F, None)
            if modo == "minuto":
                dd_min, dd_min22 = discese_minuto(s, 208, anno_g)
                mt["discesa_al_minuto_dove_letto"] = dd_min
                mt["discesa_al_minuto_2022_2024"] = dd_min22
            else:
                X = np.concatenate([[1.0], s["Xh"]])
                h22 = int(np.flatnonzero(anno_g == 2022)[0]) * 24
                Y = X[1 + h22:]
                mt["discesa_oraria_2022_2024"] = float((Y / np.maximum.accumulate(Y) - 1).min())
            m22 = anno_g >= 2022
            i21 = int(np.flatnonzero(anno_g == 2021)[-1])
            mt["composto_2022_2024"] = float(s["E"][-1] / s["E"][i21] - 1)
            mt["sharpe_2022_2024"] = float(rg[m22].mean() / rg[m22].std(ddof=1) * math.sqrt(365))
            mt["guadagno_anno_2021_2024"] = float((1 + mt["rendimento_composto"]) ** (1 / 4) - 1)
            mt["guadagno_anno_2022_2024"] = float((1 + mt["composto_2022_2024"]) ** (1 / 3) - 1)
            mt["stop"] = [(e["giorno"], e["ora"], e["minuto"]) for e in s["eventi"]]
            mt["peso_massimo_lunedi"] = float(s["peso_lun"].max())
            mt["peso_massimo_settimana"] = float(s["peso_sett"].max())
            mt["settimane_oltre_90"] = int((s["peso_sett"] > 0.9).sum())
            kk = int(np.argmax(s["peso_sett"]))
            mt["peso_massimo_settimana_moneta_e_data"] = [s["peso_sett_moneta"][kk][0], (dt.date(1970, 1, 1) + dt.timedelta(days=int(P[nome]["day0"][kk]))).isoformat()]
            mt["statistiche_minuti"] = {k: v for k, v in s["stat"].items() if k != "scarto_mark_ora23"} | {
                "scarto_mark_ora23_mediana": float(np.median(s["stat"]["scarto_mark_ora23"])) if s["stat"]["scarto_mark_ora23"] else None,
                "scarto_mark_ora23_massimo": float(max(s["stat"]["scarto_mark_ora23"])) if s["stat"]["scarto_mark_ora23"] else None}
            ser[idn] = {"s": s, "m": mt, "rg": rg, "wk": wk, "parm": parm}
            if modo == "minuto" or nome in ("R", "A"):
                pd.DataFrame({"giorno": giorni_F, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(
                    RIS / (f"giorni_F5T_{nome}.csv.gz" if (nome != "R" and modo == "minuto") else f"giorni_{'F5' if nome == 'R' else 'F5T'}_{nome}_{modo}.csv.gz"), index=False)
            if modo == "minuto":
                vault.controlla_serie(pd.Series(rg, index=giorni_F), "giorni")
            esito, nota = ("calcolata", "esito dei 5 punti nel rapporto (tabella.json)") if (modo == "minuto" and nome in ("A", "B", "C")) else ("riferimento", "riferimento, non variante")
            prove.registra(ID, idn, parm, SCALA, len(rg), {k: v for k, v in mt.items() if k not in ("per_anno_composto",)} | {"per_anno_composto": mt["per_anno_composto"]}, esito, note=nota, seme=SEME, commit=cm)
            log(f"[{idn}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f} stop {len(s['eventi'])} giorni letti {s['stat']['giorni_letti']} file {len(mark.richiesti)} scaricati {mark.scaricati}")
        except Fermati as e:
            prove.registra(ID, idn, parm, SCALA, 0, {"errore": str(e)}, "ERRORE", seme=SEME, commit=cm)
            log("FERMATO", idn, e)
            (RIS / "minuti_letti.json").write_text(json.dumps({"giorni": len(mark.giorni), "file": len(mark.richiesti), "fermato": str(e)}, indent=1))
            print(f"FERMATO ({idn}): {e}")
            return 1
        except Exception as e:  # anche fallita si registra
            prove.registra(ID, idn, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log("ERRORE", idn, repr(e))
            raise
    (RIS / "minuti_letti.json").write_text(json.dumps({"giorni_distinti": len(mark.giorni), "file_chiesti": len(mark.richiesti), "scaricati_ora": mark.scaricati, "file_assenti_404": mark.assenti,
                                                       "errori_di_rete": mark.errori_rete, "limiti": {"giorni": MAX_GIORNI, "file": MAX_FILE}}, indent=1))

    # ------------------------------------------------ misure, i 5 punti, l'esame
    sh = lambda rg: float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))

    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)

    nuove = {f"F5T_{x}_282": pd.Series(ser[f"{x}_minuto"]["wk"], index=lun_s) for x in ("A", "B", "C")}
    cand = {}
    for x in ("B", "C"):
        nome = f"F5T_{x}_282"
        mt = ser[f"{x}_minuto"]["m"]
        cand[nome] = {**te.numeri_settimana(nuove[nome]), "annuo": float(mt["rendimento_composto"]), "per_anno": mt["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    R = ser["R_minuto"]
    A = ser["A_minuto"]
    tab = {}
    for x in ("A", "B", "C"):
        v = ser[f"{x}_minuto"]
        mt = v["m"]
        diff = v["wk"] - R["wk"]
        d_all, d22 = tdiff(diff), tdiff(diff[sett22])
        riga = {"composto_2021_2024": mt["rendimento_composto"], "composto_2022_2024": mt["composto_2022_2024"], "per_anno": mt["per_anno_composto"], "sharpe_2022_2024": mt["sharpe_2022_2024"],
                "sharpe_2021_2024": mt["sharpe_365"], "discesa_al_minuto": mt["discesa_al_minuto_dove_letto"], "discesa_al_minuto_2022_2024": mt["discesa_al_minuto_2022_2024"],
                "costo_annuo_punti": mt["costo_annuo_punti"], "stop": mt["stop"], "peso_massimo_lunedi": mt["peso_massimo_lunedi"], "peso_massimo_settimana": mt["peso_massimo_settimana"],
                "diff_contro_R_2021_2024": {"media": d_all[0], "t_efficaci": d_all[1], "settimane_efficaci": d_all[2]}, "diff_contro_R_2022_2024": {"media": d22[0], "t_efficaci": d22[1], "settimane_efficaci": d22[2]}}
        if x in ("B", "C"):
            pa, pr_ = mt["per_anno_composto"], R["m"]["per_anno_composto"]
            ar = A["m"]["composto_2022_2024"] - R["m"]["composto_2022_2024"]
            vant = (mt["composto_2022_2024"] - R["m"]["composto_2022_2024"]) / ar if ar > 0 else None
            la = math.log(1 + A["m"]["composto_2022_2024"]) - math.log(1 + R["m"]["composto_2022_2024"])
            vant_log = (math.log(1 + mt["composto_2022_2024"]) - math.log(1 + R["m"]["composto_2022_2024"])) / la if la > 0 else None
            iv = ex["candidate"][f"F5T_{x}_282"]["in_vigore"]
            riga["p1_composto_e_2_anni_su_3"] = bool(mt["composto_2022_2024"] > R["m"]["composto_2022_2024"] and sum(pa[a] > pr_[a] for a in (2022, 2023, 2024)) >= 2)
            riga["p2_sharpe"] = bool(mt["sharpe_2022_2024"] >= R["m"]["sharpe_2022_2024"])
            riga["p3_discesa"] = bool(mt["discesa_al_minuto_dove_letto"] >= R["m"]["discesa_al_minuto_dove_letto"] - 0.03)
            riga["p4_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(z > 0 for z in pa.values()))
            riga["p5_vantaggio"] = {"rapporto_composto": vant, "rapporto_logaritmo": vant_log, "A_meno_R": ar, "passa": bool(vant is not None and vant >= 0.70)}
            riga["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}
            riga["esito"] = "promettente" if (riga["p1_composto_e_2_anni_su_3"] and riga["p2_sharpe"] and riga["p3_discesa"] and riga["p4_esame"] and riga["p5_vantaggio"]["passa"]) else "non promettente"
            prove.registra(ID, f"esito_{x}", ser[f"{x}_minuto"]["parm"], SCALA, 1456, {k: z for k, z in riga.items() if k != "esame"} | {"esame_sintesi": {k: riga["esame"].get(k) for k in ("esito", "probabilita", "t", "N")}},
                           riga["esito"], note="riga di sintesi dei 5 punti, non variante (stessa impronta della variante)", seme=SEME, commit=cm)
        tab[x] = riga
    base22 = {"R_minuto": {k: R["m"][k] for k in ("rendimento_composto", "composto_2022_2024", "per_anno_composto", "sharpe_2022_2024", "discesa_al_minuto_dove_letto", "costo_annuo_punti")}}
    ora_riep = {f"{x}_ora": {k: ser[f"{x}_ora"]["m"].get(k) for k in ("rendimento_composto", "composto_2022_2024", "per_anno_composto", "sharpe_2022_2024", "discesa_con_chiusure_orarie", "stop",
                                                                   "peso_massimo_lunedi", "peso_massimo_settimana", "costo_annuo_punti")} for x in ("R", "A", "B", "C")}
    # quanti stop cambiano fra orario e minuto
    cambi = {}
    for x in ("R", "A", "B", "C"):
        so = {(e["giorno"], e["ora"]) for e in ser[f"{x}_ora"]["s"]["eventi"]}
        sm = {(e["giorno"], e["ora"], e["minuto"]) for e in ser[f"{x}_minuto"]["s"]["eventi"]}
        gm = {g for g, *_ in sm}
        go = {g for g, _ in so}
        cambi[x] = {"stop_orario": len(so), "stop_minuto": len(sm), "stessi_giorni": len(gm & go), "solo_minuto": sorted(gm - go), "solo_orario": sorted(go - gm),
                    "statistiche": ser[f"{x}_minuto"]["s"]["stat"] | {"scarto_mark_ora23": None}}
    (RIS / "tabella.json").write_text(json.dumps({"base_minuto": base22, "riferimenti_orario": ora_riep, "tabella": tab, "tetto": cap_info, "cambi_orario_minuto": cambi,
                                                  "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")}}, indent=1, default=conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    # riepilogo a schermo (al massimo 20 righe)
    print(f"FINITA {time.time() - t0:.0f}s; giorni distinti letti {len(mark.giorni)}, file {len(mark.richiesti)}, scaricati {mark.scaricati}, assenti {mark.assenti}")
    for nome in ("R", "A", "B", "C"):
        o, m_ = ser[f"{nome}_ora"]["m"], ser[f"{nome}_minuto"]["m"]
        print(f"{nome}: composto 21-24 orario {o['rendimento_composto']:+.3f} minuto {m_['rendimento_composto']:+.3f}; 22-24 {o['composto_2022_2024']:+.3f}/{m_['composto_2022_2024']:+.3f}; stop {len(o['stop'])}/{len(m_['stop'])}; "
              f"disc minuto {m_['discesa_al_minuto_dove_letto']:.3f}; sharpe22-24 {m_['sharpe_2022_2024']:.2f}")
    for x in ("B", "C"):
        print(f"{x}: {tab[x]['esito']} punti {int(tab[x]['p1_composto_e_2_anni_su_3'])}{int(tab[x]['p2_sharpe'])}{int(tab[x]['p3_discesa'])}{int(tab[x]['p4_esame'])}{int(tab[x]['p5_vantaggio']['passa'])} vantaggio {tab[x]['p5_vantaggio']['rapporto_composto']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
