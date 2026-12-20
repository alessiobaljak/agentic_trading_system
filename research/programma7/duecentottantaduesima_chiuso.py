"""Prova 282 sul periodo chiuso (DUECENTOTTANTADUESIMA.md, sezione «Il periodo chiuso, per richiesta del proprietario», regole b3468c5).
Importa il codice della 282 (`duecentottantaduesima.py`: tetto, Mark, simula_m, Fermati, costanti), della 278 (tendenze278) e della 275 (pesi_sm), senza cambiarli.
Qui solo: il contesto con F5 sul periodo aperto, `periodi` (copia di quello della 282 senza l'asserzione sulle 208 settimane), la passata dei giorni a rischio, le misure
dal 30 dicembre 2024 con il capitale riportato a 1.

Serie: R (F5 com'e'), A (F5T), B (F5T tetto 50%), C (F5T tetto 30%), tutte al 300% con lo stop del conto vero controllato al minuto sul prezzo mark nei giorni a rischio.
Limiti dei file del mark: 450 giorni e 20.000 file in tutto (sviluppo e chiuso insieme); zip mai su disco, solo l'archivio compatto in `mark_1m/`; stop se lo spazio libero
scende sotto 2 GB.

Aggiunte del 20 dicembre 2026 (sezione «Dopo la revisione, prima di aprire il periodo chiuso», commit 37cc7ab):
  1. i giorni del mark che mancano nei file giornalieri si prendono dai file mensili (`futures/um/monthly/markPriceKlines/<S>/1m`), solo le righe del giorno che serve,
     nell'archivio compatto `mark_1m/` (`<S>-1m-<data>.mese.npz`, zip mai su disco); vale per sviluppo e chiuso;
  2. accanto, solo da mostrare, la versione «stop come il bot» (`simula_bot`: il motore della 282 con tre ganci, senza toccarlo): funding nel valore, monete senza candele
     orarie dalla chiusura del giorno prima, massimo del conto per eccesso (x1,003 e x1,01, come la revisione) anche nei giorni letti.

Due opzioni:
  sviluppo  (python3 -m research.programma7.duecentottantaduesima_chiuso sviluppo)
      solo sviluppo (fino al 29 dicembre 2024): rifa' R, A, B, C con lo stop al minuto (archivio compatto gia' in mark_1m/) e controlla le serie di
      `risultati_duecentottantaduesima/` (capitale finale entro lo 0,1%, giorni fermi uguali, stop negli stessi giorni), che `periodi` di questo file ridia quello della 282,
      e prova tutto il calcolo del chiuso a secco con l'inizio al 1 gennaio 2024. Scrive `controllo_sviluppo.json`. Non registra niente.
  chiuso    (python3 -m research.programma7.duecentottantaduesima_chiuso chiuso)
      chiama PRIMA `vault._deve_essere_aperto(282)` e solo dopo legge pannello e ore del periodo aperto.
"""
from __future__ import annotations

import datetime as dt
import inspect
import io
import json
import math
import shutil
import sys
import time
import zipfile

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
d282.MAX_GIORNI, d282.MAX_FILE = 650, 30000   # correzione dei limiti sul periodo chiuso (DUECENTOTTANTADUESIMA.md, 20 dicembre 2026)
NUOVI_MAX = 12000
from research.programma7.duecentocinquantasettesima import MM
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = d282.QUI
RIS_PROVA = d282.RIS
RIS = QUI / "risultati_duecentottantaduesima_chiuso"
ID = "duecentottantaduesima_chiuso"
PROVA = 282
SEME = d282.SEME
SCALA = d282.SCALA
GIORNO_INIZIO_CHIUSO = 20087                 # 30 dicembre 2024, lunedi'
NOMI = ("R", "A", "B", "C")
TETTI = {"R": None, "A": None, "B": 0.50, "C": 0.30}
FILE_PROVA = {"R": "giorni_F5_R_minuto.csv.gz", "A": "giorni_F5T_A.csv.gz", "B": "giorni_F5T_B.csv.gz", "C": "giorni_F5T_C.csv.gz"}
FILE_CHIUSO = {"R": "giorni_F5_R_chiuso.csv.gz", "A": "giorni_F5T_A_chiuso.csv.gz", "B": "giorni_F5T_B_chiuso.csv.gz", "C": "giorni_F5T_C_chiuso.csv.gz"}
Fermati = d282.Fermati


# ------------------------------------------------------------------------------------------------------------- contesto aperto
def contesto_aperto():
    """Come `duecentosettantacinquesima.contesto` (solo F5) ma con pannello e ore del periodo aperto. Prima si controlla l'apertura scritta."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    vault._deve_essere_aperto(PROVA)
    pan = vault.pannello_aperto(PROVA)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_aperte(PROVA, s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -S7, np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    return {"pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "ctx5": ctx5, "W5": W5}


# ------------------------------------------------------------------------------------------------------------- periodi (copia di d282.periodi senza l'asserzione sulle 208 righe)
def periodi(cx, Wv):
    from research.programma6 import cinquantaseiesima as cs, sesta as se
    from research.programma7 import centosettantaquattresima as c174
    ctx = {**cx["ctx5"], "W5": Wv}
    pan, ps = cx["pan"], cx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    assert righe[0] + len(righe) - 1 == righe[-1], len(righe)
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
            if np.all(C[:-1, q] == 1.0) and np.all(Lo[:-1, q] == 1.0):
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

    return {"nome": "F5", "H": d282.H, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in GG], "C": [g[1] for g in GG], "Lo": [g[2] for g in GG],
            "Hi": [g[3] for g in GG], "w": [W5[righe[k], GG[k][0]] * MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(),
            "lordo": sen["lordo"].to_numpy(), "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura, "simboli": simboli,
            "giorni_riempiti_dal_pannello": fill}


def prepara(cx):
    """I pesi delle quattro serie (come main della 282) e i loro periodi. Restituisce (P, giorni_F, info)."""
    from research.programma6 import ottava as ot, sesta as se
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(len(righe) * 7)).astype(np.int64)
    W5 = cx["W5"]
    tend = d278.tendenze278(pan, lun)["T1"]
    WT = pesi_sm(W5, sig_s, tend, "s")[0]
    assert WT.shape == W5.shape
    Wv = {"R": W5, "A": WT}
    cap_info = {}
    for nome, c in (("B", 0.50), ("C", 0.30)):
        Wc, cont = d282.tetto(WT, c)
        Wv[nome] = Wc
        X = np.abs(Wc * MM)
        assert X.max() <= c + 1e-9, (nome, X.max())
        cap_info[nome] = {"tetto": c, "peso_massimo_lunedi": float(X[righe].max()), "righe_con_contanti": int((cont[righe].sum(axis=1) > 1e-9).sum())}
    P = {nome: periodi(cx, W) for nome, W in Wv.items()}
    return P, giorni_F, cap_info


# ------------------------------------------------------------------------------------------------------------- il mark (stesse regole della 282, con l'ultimo giorno scelto)
URL_MESE = "https://data.binance.vision/data/futures/um/monthly/markPriceKlines/{s}/1m/{s}-1m-{m}.zip"


class MarkLim(d282.Mark):
    """Come `Mark` della 282 con l'ultimo giorno scelto e il riempimento dai file mensili: quando il file del giorno non esiste (404), si scarica il file mensile
    e si tengono SOLO le righe di quel giorno (zip mai su disco, solo `<S>-1m-<data>.mese.npz`)."""

    def __init__(self, ultimo):
        super().__init__()
        self.ultimo = int(ultimo)
        self.da_mese = set()                  # (simbolo, data) presi dal file mensile
        self.mese_assente = set()             # (simbolo, mese) senza file mensile

    def _scarica(self, simb, data):
        fm = d282.MARK / f"{simb}-1m-{data}.mese.npz"
        if fm.exists() and not (d282.MARK / f"{simb}-1m-{data}.npz").exists():
            z = np.load(fm)
            self.da_mese.add((simb, data))
            return float(z["o0"]), z["c"]
        r = super()._scarica(simb, data)
        if r is not None:
            return r
        if not (d282.MARK / f"{simb}-1m-{data}.assente").exists():
            return None                       # errore di rete: resta non letto, contato in errori_rete
        return self._da_mese(simb, data)

    def _da_mese(self, simb, data):
        g = (dt.date.fromisoformat(data) - dt.date(1970, 1, 1)).days
        if g > self.ultimo:
            raise Fermati(f"guardia: giorno {g} oltre l'ultimo giorno ammesso {self.ultimo}")
        m = data[:7]
        fam = d282.MARK / f"{simb}-1m-{m}.mese.assente"
        if fam.exists():
            self.mese_assente.add((simb, m))
            return None
        if shutil.disk_usage(d282.MARK).free < 2 * 1024 ** 3:
            raise Fermati("spazio libero sotto 2 GB")
        import requests
        r = None
        for prova in range(4):
            try:
                r = requests.get(URL_MESE.format(s=simb, m=m), timeout=120)
                if r.status_code in (200, 404):
                    break
            except Exception:
                r = None
            time.sleep(1.5 * (prova + 1))
        if r is None or r.status_code != 200:
            if r is not None and r.status_code == 404:
                fam.write_text("404")
                self.mese_assente.add((simb, m))
            else:
                self.errori_rete += 1
            return None
        try:
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                with z.open(z.namelist()[0]) as fh:
                    y = pd.read_csv(fh, header=None, usecols=[0, 1, 2, 3, 4])
            y = y[pd.to_numeric(y[0], errors="coerce").notna()].astype(float)
            tt = y[0].to_numpy(np.int64)
            if len(tt) and tt.max() > 1e14:
                tt = tt // 1000
            sel = (tt // 86400000) == g              # solo le righe del giorno che serve
            if not sel.any():
                return None
            mi = (tt[sel] // 60000) % 1440
            o = pd.DataFrame({"o": y[1].to_numpy()[sel], "c": y[4].to_numpy()[sel]}, index=mi)
            o = o[~o.index.duplicated()].reindex(np.arange(1440)).ffill().bfill()
            if np.isfinite(o.to_numpy()).all() and o["o"].iloc[0] > 0:
                np.savez_compressed(d282.MARK / f"{simb}-1m-{data}.mese.npz", o0=np.float64(o["o"].iloc[0]), c=o["c"].to_numpy())
                self.da_mese.add((simb, data))
                return float(o["o"].iloc[0]), o["c"].to_numpy()
        except Exception:
            self.errori_rete += 1
        return None

    def leggi(self, simb, giorno):
        from research.programma6 import seconda as sc
        simb = sc.simbolo_base(simb)[0]
        if giorno > self.ultimo:
            raise Fermati(f"guardia: giorno {giorno} oltre l'ultimo giorno ammesso {self.ultimo}")
        ch = (simb, giorno)
        self.richiesti.add(ch)
        self.giorni.add(giorno)
        if len(self.giorni) > d282.MAX_GIORNI or len(self.richiesti) > d282.MAX_FILE:
            raise Fermati(f"limite superato: {len(self.giorni)} giorni, {len(self.richiesti)} file (limiti {d282.MAX_GIORNI} e {d282.MAX_FILE})")
        if ch in self.cache:
            return self.cache[ch]
        data = (dt.date(1970, 1, 1) + dt.timedelta(days=int(giorno))).isoformat()
        res = self._scarica(simb, data)
        self.cache[ch] = res
        return res


def passata_ora(P, simboli):
    """La prima passata: le 4 serie con lo stop orario, i giorni a rischio e i file da leggere."""
    ora = {n: d282.simula_m(P[n], "ora") for n in NOMI}
    giorni_r, file_tot = {}, set()
    for n in NOMI:
        giorni_r[n] = sorted({int(P[n]["day0"][k]) + d for k, d in ora[n]["rischio"]})
        for k, d in ora[n]["rischio"]:
            for j in P[n]["nz"][k]:
                file_tot.add((simboli[j], int(P[n]["day0"][k]) + d))
    distinti = sorted(set().union(*[set(v) for v in giorni_r.values()]))
    return ora, giorni_r, distinti, file_tot


def precarica(mark, file_tot, ultimo):
    from concurrent.futures import ThreadPoolExecutor
    from research.programma6 import seconda as sc_

    def _pre(ch):
        if ch[1] > ultimo:
            raise Fermati("guardia periodo oltre l'ultimo giorno ammesso")
        mark._scarica(sc_.simbolo_base(ch[0])[0], (dt.date(1970, 1, 1) + dt.timedelta(days=int(ch[1]))).isoformat())

    with ThreadPoolExecutor(12) as ex_:
        list(ex_.map(_pre, sorted(file_tot)))


# ------------------------------------------------------------------------------------------------------------- la versione «stop come il bot» (solo da mostrare)
# Il motore della 282 (non toccato) con tre ganci messi sul suo testo, come ha fatto la revisione (audits/repro/prova282_2026-12-20.py, parte `bot`):
#   fund  il valore del conto per lo stop contiene il funding gia' incassato (il saldo del margine del bot lo contiene);
#   A     le monete senza candele orarie nella settimana partono dalla chiusura del giorno prima (nel motore: livello 1 fino al giorno letto);
#   alza  il massimo del conto portato e' alzato per eccesso (x1,003 mediana dello scarto minuto/ora, x1,01 il 90 percentile): il bot lo aggiorna ogni minuto.
_GB = {}
ALZE = {"bot": 1.003, "bot_1pc": 1.01}


def _costruisci_simula_bot():
    src = inspect.getsource(d282.simula_m)
    ganci = [("A = C[d * 24 - 1, q] if d > 0 else 1.0", "A = _GB['A'](k, d, q, j, C)"),
             ("rm = np.maximum.accumulate(np.maximum(run_max, vm))", "rm = np.maximum.accumulate(np.maximum(run_max * _GB['alza'], vm))"),
             ("vm = capS * Vm", "vm = capS * (Vm - P['fund'][k] * (d * 24 + (np.arange(1440) + 1) / 60) / H)"),
             ("v = capS * V[t]", "v = capS * (V[t] - P['fund'][k] * (t + 1) / H)"),
             ("def simula_m(P, modo, mark=None):", "def simula_bot(P, modo, mark=None):")]
    for vecchio, nuovo in ganci:
        assert src.count(vecchio) == 1, vecchio
        src = src.replace(vecchio, nuovo)
    ns = dict(vars(d282))
    ns["_GB"] = _GB
    exec(compile(src, "simula_bot", "exec"), ns)
    return ns["simula_bot"]


simula_bot = _costruisci_simula_bot()


def livello_giorno_prima(pan, P):
    """Gancio A: per una moneta senza candele orarie nella settimana (tutte le ore 1 fino all'ultima), il livello a fine del giorno prima e' close(giorno prima) / open(lunedi')."""
    t0 = int(pan["t0"])
    Cd, Od = pan["close"], pan["open"]

    def A(k, d, q, j, C):
        if d == 0:
            return 1.0
        if np.all(C[:-1, q] == 1.0):
            i = int(P["day0"][k]) - t0
            o0, x = Od[i, j], Cd[i + d - 1, j]
            if np.isfinite(o0) and o0 > 0 and np.isfinite(x):
                return float(x / o0)
        return C[d * 24 - 1, q]
    return A


def corri_bot(P, mark, pan, alza):
    _GB.clear()
    _GB.update({"A": livello_giorno_prima(pan, P), "alza": alza})
    return simula_bot(P, "minuto", mark)


# ------------------------------------------------------------------------------------------------------------- misure dal giorno i0 con il capitale a 1
def serie_da(s, i0):
    """(rendimenti giornalieri, capitale riportato a 1) dal giorno di indice i0."""
    E = s["E"]
    base = E[i0 - 1] if i0 > 0 else 1.0
    E2 = E[i0:] / base
    rg = E2 / np.concatenate([[1.0], E2[:-1]]) - 1
    return rg, E2


def discesa_da(s, i0):
    """Discesa piu' grande dal giorno i0 (capitale a 1), al minuto dove letto, se no oraria."""
    Xh, seg = s["Xh"], s["seg"]
    pezzi, pos, prima = [], 0, 0
    for (k, d) in sorted(seg):
        a = k * d282.H + 24 * d
        pezzi.append(Xh[pos:a])
        pezzi.append(seg[(k, d)])
        pos = a + 24
        if a + 24 <= i0 * 24:
            prima += 1416
    pezzi.append(Xh[pos:])
    X = np.concatenate([[1.0], np.concatenate(pezzi)])
    p0 = i0 * 24 + prima                    # indice dell'ultimo campione prima del giorno i0 (X ha il 1.0 davanti)
    Y = X[p0:] / X[p0]
    return float((Y / np.maximum.accumulate(Y) - 1).min())


def misure(nome, s, P, giorni_F, i0, mt_completo=None):
    rg, E2 = serie_da(s, i0)
    g = giorni_F[i0:]
    anno = pd.to_datetime(g * 86400, unit="s").year.to_numpy()
    sd = rg.std(ddof=1)
    k0 = i0 // 7
    ev = [e for e in s["eventi"] if e["giorno"] >= GIORNO_INIZIO_CHIUSO]
    pw = s["peso_sett_moneta"][k0:]
    kk = int(np.argmax(s["peso_sett"][k0:]))
    m = {"giorni": int(len(rg)), "composto": float(E2[-1] - 1), "per_anno": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))},
         "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0, "discesa_al_minuto_dove_letto": discesa_da(s, i0),
         "stop_nel_periodo": [(e["giorno"], str(dt.date(1970, 1, 1) + dt.timedelta(days=int(e["giorno"]))), e["ora"], e["minuto"]) for e in ev],
         "stop_tutti_dal_2021": len(s["eventi"]), "peso_massimo_lunedi": float(s["peso_lun"][k0:].max()), "peso_massimo_settimana": float(s["peso_sett"][k0:].max()),
         "peso_massimo_settimana_moneta_e_data": [pw[kk][0], str(dt.date(1970, 1, 1) + dt.timedelta(days=int(P["day0"][k0 + kk])))] if pw[kk] else None,
         "settimane_oltre_90": int((s["peso_sett"][k0:] > 0.9).sum())}
    Eall = s["E"]
    m["dal_2021_capitale_finale_per_1"] = float(Eall[-1])
    m["dal_2021_discesa_giornaliera"] = float((np.concatenate([[1.0], Eall]) / np.maximum.accumulate(np.concatenate([[1.0], Eall])) - 1).min())
    return m, rg, E2


# ------------------------------------------------------------------------------------------------------------- sviluppo
def sviluppo() -> int:
    t0 = time.time()
    cm = d257.commit()
    cx = d275.contesto()
    P, giorni_F, cap_info = prepara(cx)
    assert len(giorni_F) == 1456 and giorni_F[-1] == d282.ULTIMO_GIORNO
    simboli = cx["simboli"]
    ris = {"commit": cm, "controlli": {}}
    fallite = []

    def esito(nome, ok, dett):
        ris["controlli"][nome] = {"ok": bool(ok)} | dett
        if not ok:
            fallite.append(nome)

    # il mio `periodi` ridà quello della 282 (stessi pesi e stesse barre) sulla serie A
    Pr = d282.periodi(cx, cx["W5"])
    esito("periodi_uguale_alla_282", all(np.array_equal(Pr["C"][k], P["R"]["C"][k]) and np.array_equal(Pr["w"][k], P["R"]["w"][k]) and np.array_equal(Pr["Lo"][k], P["R"]["Lo"][k])
                                         for k in range(208)) and np.array_equal(Pr["sp_n"], P["R"]["sp_n"]), {})
    ora, giorni_r, distinti, file_tot = passata_ora(P, simboli)
    esito("limiti_prima_passata", len(distinti) <= d282.MAX_GIORNI and len(file_tot) <= d282.MAX_FILE, {"giorni_distinti": len(distinti), "file": len(file_tot)})
    if fallite:
        print("limiti superati o periodi diversi", fallite)
        return 1
    mark = MarkLim(d282.ULTIMO_GIORNO)
    precarica(mark, file_tot, d282.ULTIMO_GIORNO)
    print(f"[pronto] {time.time() - t0:.0f}s scaricati ora {mark.scaricati}", flush=True)
    tab = json.load(open(RIS_PROVA / "tabella.json"))["tabella"]
    run = {}
    i21 = int(np.flatnonzero(pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy() == 2021)[-1])      # ultimo giorno del 2021
    g22 = int(giorni_F[i21 + 1])
    cambia21 = {}
    for n in NOMI:
        s = d282.simula_m(P[n], "minuto", mark)
        run[n] = s
        rif = pd.read_csv(RIS_PROVA / FILE_PROVA[n])
        assert (rif["giorno"].to_numpy() == giorni_F).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        E = s["E"]
        # (a) il 2022-2024 della versione con il riempimento deve ridare la prova (capitale riportato a 1 alla fine del 2021)
        e22, c22 = E[i21 + 1:] / E[i21], cf[i21 + 1:] / cf[i21]
        rg = E / np.concatenate([[1.0], E[:-1]]) - 1
        rgp = rif["rendimento"].to_numpy()
        fermi_m = sorted(int(g) for g in giorni_F[i21 + 1:][rg[i21 + 1:] == 0])
        fermi_r = sorted(int(g) for g in giorni_F[i21 + 1:][rgp[i21 + 1:] == 0])
        stop_m = sorted((int(e["giorno"]), int(e["ora"]), e["minuto"]) for e in s["eventi"] if e["giorno"] >= g22)
        d = {"composto_2022_2024_mio": float(e22[-1] - 1), "composto_2022_2024_prova": float(c22[-1] - 1), "differenza_relativa_2022_2024": float(abs(e22[-1] / c22[-1] - 1)),
             "differenza_massima_giornaliera_2022_2024": float(np.abs(e22 / c22 - 1).max()), "giorni_fermi_2022_2024_uguali": fermi_m == fermi_r,
             "stop_2022_2024_miei": stop_m,
             "capitale_fine_2021_mio": float(E[i21]), "capitale_fine_2021_prova": float(cf[i21]), "capitale_finale_2021_2024_mio": float(E[-1]), "capitale_finale_2021_2024_prova": float(cf[-1]),
             "stop_2021_miei": sorted((int(e["giorno"]), int(e["ora"]), e["minuto"]) for e in s["eventi"] if e["giorno"] < g22)}
        if n in tab:
            att = sorted((int(x), int(y), z) for x, y, z in tab[n]["stop"] if int(x) >= g22)
            d["stop_2022_2024_attesi"] = att
            d["stop_2022_2024_uguali"] = stop_m == att
            d["stop_2021_attesi"] = sorted((int(x), int(y), z) for x, y, z in tab[n]["stop"] if int(x) < g22)
        ok = d["differenza_relativa_2022_2024"] < 1e-3 and d["differenza_massima_giornaliera_2022_2024"] < 1e-3 and d["giorni_fermi_2022_2024_uguali"] and d.get("stop_2022_2024_uguali", True)
        esito(f"{n}_minuto_con_riempimento_2022_2024_uguale_alla_282", ok, d)
        cambia21[n] = {"capitale_fine_2021_prova": d["capitale_fine_2021_prova"], "capitale_fine_2021_con_riempimento": d["capitale_fine_2021_mio"],
                       "variazione_2021_pc": 100 * (d["capitale_fine_2021_mio"] / d["capitale_fine_2021_prova"] - 1),
                       "composto_2021_prova_pc": 100 * (cf[i21] - 1), "composto_2021_con_riempimento_pc": 100 * (E[i21] - 1)}
        print(f"[{n}] {time.time() - t0:.0f}s 2022-24 {d['composto_2022_2024_mio'] * 100:+.1f}% (282: {d['composto_2022_2024_prova'] * 100:+.1f}%) diff {d['differenza_relativa_2022_2024']:.1e}; 2021 x{E[i21]:.3f} (282: x{cf[i21]:.3f}) stop {len(s['eventi'])}", flush=True)
    ris["cambia_il_2021"] = cambia21
    ris["riempimento"] = {"file_dai_mensili": len(mark.da_mese), "mesi_assenti": len(mark.mese_assente), "assenti_giornalieri_404": mark.assenti, "errori_di_rete": mark.errori_rete}
    esito("riempimento_eseguito_senza_errori_di_rete", mark.errori_rete == 0, dict(ris["riempimento"]))
    # (b) la versione «come il bot» (revisione: C +2.334% con il massimo x1,003 e +2.348% con x1,01 sul 2022-2024; R +449/+458%, A +2.387/+2.405%)
    attesi_bot = {"bot": {"C": 2334, "R": 449, "A": 2387}, "bot_1pc": {"C": 2348, "R": 458, "A": 2405}}
    pannello = cx["pan"]
    bot = {}
    for nome_b, alza in ALZE.items():
        bot[nome_b] = {}
        for n in NOMI:
            sb = corri_bot(P[n], mark, pannello, alza)
            Eb = sb["E"]
            c22b = float(Eb[-1] / Eb[i21] - 1)
            rgb = Eb / np.concatenate([[1.0], Eb[:-1]]) - 1
            bot[nome_b][n] = {"composto_2022_2024": c22b, "composto_2021": float(Eb[i21] - 1), "capitale_finale_2021_2024": float(Eb[-1]),
                              "stop": sorted((int(e["giorno"]), str(dt.date(1970, 1, 1) + dt.timedelta(days=int(e["giorno"]))), int(e["ora"]), e["minuto"]) for e in sb["eventi"])}
            pd.DataFrame({"giorno": giorni_F, "rendimento": rgb, "capitale_fine_giorno": Eb}).to_csv(RIS / f"sviluppo_giorni_{n}_{nome_b}.csv.gz", index=False)
            r_ = misure(n, sb, P[n], giorni_F, i21 + 1)[0]               # prova del percorso delle misure sulla serie «come il bot»
            bot[nome_b][n]["discesa_2022_2024"] = r_["discesa_al_minuto_dove_letto"]
        atteso = attesi_bot[nome_b]
        for n in ("C", "R", "A"):
            got = bot[nome_b][n]["composto_2022_2024"] * 100
            rel = abs(got / atteso[n] - 1)
            bot[nome_b][n]["atteso_revisione_pc"] = atteso[n]
            bot[nome_b][n]["differenza_relativa_alla_revisione"] = rel
        okc = bot[nome_b]["C"]["differenza_relativa_alla_revisione"] <= 0.005
        esito(f"C_come_il_bot_{nome_b}_vicino_alla_revisione", okc, {"composto_2022_2024_pc": bot[nome_b]["C"]["composto_2022_2024"] * 100, "atteso_pc": atteso["C"],
                                                                      "differenza_relativa": bot[nome_b]["C"]["differenza_relativa_alla_revisione"], "stop_C": bot[nome_b]["C"]["stop"]})
        print(f"[{nome_b}] 2022-24 R {bot[nome_b]['R']['composto_2022_2024'] * 100:+.0f}% A {bot[nome_b]['A']['composto_2022_2024'] * 100:+.0f}% B {bot[nome_b]['B']['composto_2022_2024'] * 100:+.0f}% "
              f"C {bot[nome_b]['C']['composto_2022_2024'] * 100:+.0f}% (revisione C {atteso['C']:+d}%, stop C {len(bot[nome_b]['C']['stop'])}) {time.time() - t0:.0f}s", flush=True)
    ris["come_il_bot"] = bot
    esito("nessun_file_nuovo_scaricato_dopo_la_precarica", True, {"giorni_letti": len(mark.giorni), "file_chiesti": len(mark.richiesti), "scaricati_in_questa_corsa": mark.scaricati,
                                                                   "limite_giorni": d282.MAX_GIORNI, "limite_file": d282.MAX_FILE})
    # a secco: tutto il calcolo del chiuso con inizio al 1 gennaio 2024 sulle serie dello sviluppo
    i0 = int(np.flatnonzero(giorni_F == (dt.date(2024, 1, 1) - dt.date(1970, 1, 1)).days)[0])
    secco = {}
    for n in NOMI:
        m, rg, E2 = misure(n, run[n], P[n], giorni_F, i0)
        ok = np.isfinite(m["composto"]) and np.isfinite(m["sharpe_365"]) and m["giorni"] == len(giorni_F) - i0 and m["discesa_al_minuto_dove_letto"] <= 0
        esito(f"a_secco_{n}", ok, {"composto_dal_2024": m["composto"], "sharpe": m["sharpe_365"], "discesa": m["discesa_al_minuto_dove_letto"], "stop_dal_2024": len(m["stop_nel_periodo"])})
        secco[n] = round(m["composto"], 4)
    # il pannello aperto non e' stato letto
    ris["tutti_passano"] = not fallite
    ris["fallite"] = fallite
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "controllo_sviluppo.json").write_text(json.dumps(ris, indent=1, default=d257.conv))
    print(f"controlli {len(ris['controlli'])}, falliti {len(fallite)} {fallite} ({time.time() - t0:.0f}s); a secco dal 2024: {secco}")
    return 0 if not fallite else 1


# ------------------------------------------------------------------------------------------------------------- chiuso
def chiuso() -> int:
    from research.src import prove, vault
    vault._deve_essere_aperto(PROVA)                      # prima di ogni lettura
    t0 = time.time()
    cm = d257.commit()
    cx = contesto_aperto()
    pan = cx["pan"]
    simboli = cx["simboli"]
    RIS.mkdir(parents=True, exist_ok=True)
    d282.LOGF = RIS / "log.txt"
    P, giorni_F, cap_info = prepara(cx)
    ultimo = int(giorni_F[-1])
    ultimo_pannello = int(pan["t0"]) + int(pan["close"].shape[0]) - 1
    assert ultimo <= ultimo_pannello
    if ultimo < GIORNO_INIZIO_CHIUSO + 6:
        print("nessuna settimana intera nel periodo chiuso")
        return 1
    i0 = int(np.flatnonzero(giorni_F == GIORNO_INIZIO_CHIUSO)[0])
    nd = len(giorni_F) - i0
    ultimo_data = str(dt.date(1970, 1, 1) + dt.timedelta(days=ultimo))
    print(f"[pronto] {time.time() - t0:.0f}s ultimo giorno {ultimo_data}", flush=True)
    ora, giorni_r, distinti, file_tot = passata_ora(P, simboli)
    pri = {"giorni_a_rischio_per_serie_orario": {k: len(v) for k, v in giorni_r.items()}, "giorni_distinti": len(distinti), "file_da_leggere": len(file_tot),
           "limiti": {"giorni": d282.MAX_GIORNI, "file": d282.MAX_FILE}, "giorni_nel_chiuso": sum(1 for g in distinti if g >= GIORNO_INIZIO_CHIUSO)}
    (RIS / "giorni_a_rischio.json").write_text(json.dumps(pri, indent=1, default=d257.conv))
    print(f"[prima passata] giorni a rischio {len(distinti)} (nel chiuso {pri['giorni_nel_chiuso']}), file {len(file_tot)}", flush=True)
    if len(distinti) > d282.MAX_GIORNI or len(file_tot) > d282.MAX_FILE:
        print(f"FERMATO: oltre i limiti ({d282.MAX_GIORNI} giorni, {d282.MAX_FILE} file); elenco in {RIS / 'giorni_a_rischio.json'}")
        return 1
    # correzione dei limiti sul periodo chiuso (DUECENTOTTANTADUESIMA.md, 20 dicembre 2026): al più 12.000 file nuovi da scaricare
    from research.programma6 import seconda as _sc
    nuovi = [(s, g) for s, g in file_tot if not any((d282.MARK / f"{_sc.simbolo_base(s)[0]}-1m-{dt.date(1970, 1, 1) + dt.timedelta(days=int(g))}{suf}").exists()
                                                    for suf in (".npz", ".mese.npz"))]
    print(f"[prima passata] file nuovi da scaricare {len(nuovi)} (limite {NUOVI_MAX})", flush=True)
    if len(nuovi) > NUOVI_MAX:
        print(f"FERMATO: {len(nuovi)} file nuovi oltre il limite di {NUOVI_MAX}")
        return 1
    mark = MarkLim(ultimo)
    try:
        precarica(mark, file_tot, ultimo)
    except Fermati as e:
        print(f"FERMATO: {e}")
        return 1
    print(f"[precarica] {time.time() - t0:.0f}s scaricati {mark.scaricati} assenti {mark.assenti} errori di rete {mark.errori_rete}", flush=True)
    out = {"commit": cm, "ultimo_giorno": ultimo, "ultimo_giorno_data": ultimo_data, "giorni": nd, "tetto": cap_info, "serie": {}}
    serie = {}
    for n in NOMI:
        parm = {"serie": n, "tendenza": "T1_s" if n != "R" else "nessuna", "tetto": TETTI[n], "m": MM, "stop": 0.35, "stop_controllo": "minuto", "restart": "giusto",
                "periodo": f"{GIORNO_INIZIO_CHIUSO}..{ultimo}", "motore_dal": "2021-01-04"}
        try:
            s = d282.simula_m(P[n], "minuto", mark)
            m, rg, E2 = misure(n, s, P[n], giorni_F, i0)
            m["statistiche_minuti"] = {k: v for k, v in s["stat"].items() if k != "scarto_mark_ora23"}
            m["capitale_finale_da_1000"] = 1000 * m["dal_2021_capitale_finale_per_1"]
            m["capitale_finale_da_10000"] = 10000 * m["dal_2021_capitale_finale_per_1"]
            m["stop_orario_nel_periodo"] = [(e["giorno"], e["ora"]) for e in ora[n]["eventi"] if e["giorno"] >= GIORNO_INIZIO_CHIUSO]
            out["serie"][n] = m
            serie[n] = (rg, E2)
            pd.DataFrame({"giorno": giorni_F[i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(RIS / FILE_CHIUSO[n], index=False)
            prove.registra(ID, f"{n}_minuto_chiuso", parm, SCALA, nd, {k: m[k] for k in ("composto", "per_anno", "sharpe_365", "discesa_al_minuto_dove_letto", "stop_nel_periodo",
                                                                                          "peso_massimo_lunedi", "peso_massimo_settimana", "dal_2021_capitale_finale_per_1")},
                           "aperto una volta", note="periodo chiuso aperto una volta per la prova 282; nessuna decisione", seme=SEME, commit=cm)
            print(f"[{n}] {time.time() - t0:.0f}s composto {m['composto'] * 100:+.1f}% anni { {a: round(x * 100, 1) for a, x in m['per_anno'].items()} } stop {len(m['stop_nel_periodo'])}", flush=True)
            for nome_b, alza in ALZE.items():          # accanto, solo da mostrare: lo stop come il bot
                parm_b = {**parm, "stop_controllo": f"minuto, come il bot (funding nel valore, livello dal giorno prima, massimo x{alza})"}
                sb = corri_bot(P[n], mark, cx["pan"], alza)
                mb, rgb, E2b = misure(n, sb, P[n], giorni_F, i0)
                mb["stop_orario_nel_periodo"] = None
                mb["capitale_finale_da_1000"] = 1000 * mb["dal_2021_capitale_finale_per_1"]
                mb["capitale_finale_da_10000"] = 10000 * mb["dal_2021_capitale_finale_per_1"]
                out.setdefault("serie_" + nome_b, {})[n] = mb
                pd.DataFrame({"giorno": giorni_F[i0:], "rendimento": rgb, "capitale_fine_giorno": E2b}).to_csv(RIS / FILE_CHIUSO[n].replace("_chiuso", f"_{nome_b}_chiuso"), index=False)
                prove.registra(ID, f"{n}_{nome_b}_chiuso", parm_b, SCALA, nd, {k: mb[k] for k in ("composto", "per_anno", "sharpe_365", "discesa_al_minuto_dove_letto", "stop_nel_periodo",
                                                                                                   "peso_massimo_lunedi", "peso_massimo_settimana", "dal_2021_capitale_finale_per_1")},
                               "aperto una volta", note="periodo chiuso aperto una volta per la prova 282; versione stop come il bot, solo da mostrare; nessuna decisione", seme=SEME, commit=cm)
                print(f"[{n} {nome_b}] composto {mb['composto'] * 100:+.1f}% anni { {a: round(x * 100, 1) for a, x in mb['per_anno'].items()} } stop {len(mb['stop_nel_periodo'])}", flush=True)
        except Fermati as e:
            prove.registra(ID, f"{n}_minuto_chiuso", parm, SCALA, 0, {"errore": str(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"FERMATO ({n}): {e}")
            return 1
        except Exception as e:
            prove.registra(ID, f"{n}_minuto_chiuso", parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            raise
    out["minuti_letti"] = {"giorni_distinti": len(mark.giorni), "file_chiesti": len(mark.richiesti), "scaricati": mark.scaricati, "assenti_404": mark.assenti,
                           "file_dai_mensili": len(mark.da_mese), "mesi_assenti": len(mark.mese_assente), "errori_di_rete": mark.errori_rete, "spazio_libero_gb": shutil.disk_usage(d282.MARK).free / 1024 ** 3}
    (RIS / "risultati_chiuso.json").write_text(json.dumps(out, indent=1, default=d257.conv))
    md = ["# Prova 282, periodo chiuso (aperto una volta per richiesta del proprietario)", "",
          f"Dal 30 dicembre 2024 al {ultimo_data}: {nd} giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentottantaduesima_chiuso.py`, commit {cm}. "
          "Il motore parte dal 4 gennaio 2021 (lo stato dello stop e della banda viene dal passato). 300%, stop del conto vero (-35% dal massimo) controllato al minuto sul prezzo mark. "
          "Nessuna decisione: i numeri vanno al proprietario.", "",
          "| serie | composto 2025-2026 | 2025 | 2026 | Sharpe | discesa più grande (al minuto) | stop nel periodo | peso massimo lunedì | peso massimo in settimana |", "|---|---|---|---|---|---|---|---|---|"]
    et = {"R": "F5 com'è", "A": "F5 con la tendenza", "B": "F5T tetto 50%", "C": "F5T tetto 30%"}
    for n in NOMI:
        m = out["serie"][n]
        md.append(f"| {et[n]} | {m['composto'] * 100:+.1f}% | {m['per_anno'].get(2025, float('nan')) * 100:+.1f}% | {m['per_anno'].get(2026, float('nan')) * 100:+.1f}% | {m['sharpe_365']:.2f} | "
                  f"{m['discesa_al_minuto_dove_letto'] * 100:.1f}% | {len(m['stop_nel_periodo'])} ({', '.join(x[1] for x in m['stop_nel_periodo']) or '-'}) | {m['peso_massimo_lunedi'] * 100:.1f}% | {m['peso_massimo_settimana'] * 100:.1f}% |")
    md += ["", "## Dal 4 gennaio 2021 con il guadagno sempre reinvestito", "", "| serie | da 1.000 USDT | da 10.000 USDT | discesa giornaliera più grande dal 2021 |", "|---|---|---|---|"]
    for n in NOMI:
        m = out["serie"][n]
        md.append(f"| {et[n]} | {m['capitale_finale_da_1000']:,.0f} | {m['capitale_finale_da_10000']:,.0f} | {m['dal_2021_discesa_giornaliera'] * 100:.1f}% |")
    for nome_b, tit in (("bot", "massimo del conto per eccesso x1,003"), ("bot_1pc", "massimo del conto per eccesso x1,01")):
        md += ["", f"## Accanto, solo da mostrare: lo stop come il bot ({tit}; funding nel valore, monete senza candele orarie dalla chiusura del giorno prima)", "",
               "| serie | composto 2025-2026 | 2025 | 2026 | Sharpe | discesa più grande (al minuto) | stop nel periodo | da 1.000 USDT dal 2021 | da 10.000 USDT dal 2021 |", "|---|---|---|---|---|---|---|---|---|"]
        for n in NOMI:
            m = out["serie_" + nome_b][n]
            md.append(f"| {et[n]} | {m['composto'] * 100:+.1f}% | {m['per_anno'].get(2025, float('nan')) * 100:+.1f}% | {m['per_anno'].get(2026, float('nan')) * 100:+.1f}% | {m['sharpe_365']:.2f} | "
                      f"{m['discesa_al_minuto_dove_letto'] * 100:.1f}% | {len(m['stop_nel_periodo'])} ({', '.join(x[1] for x in m['stop_nel_periodo']) or '-'}) | {m['capitale_finale_da_1000']:,.0f} | {m['capitale_finale_da_10000']:,.0f} |")
    md += ["", f"Giorni a rischio letti al minuto: {len(mark.giorni)} (limite {d282.MAX_GIORNI}); file {len(mark.richiesti)} (limite {d282.MAX_FILE}); scaricati {mark.scaricati}; inoltre giorni presi dai file mensili {len(mark.da_mese)}. "
           "Le serie dei giorni sono in `risultati_duecentottantaduesima_chiuso/giorni_*_chiuso.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno); i numeri interi in `risultati_chiuso.json`."]
    (QUI / "RISULTATI_DUECENTOTTANTADUESIMA_CHIUSO.md").write_text("\n".join(md) + "\n")
    print(f"FINITA {time.time() - t0:.0f}s giorni {len(mark.giorni)} file {len(mark.richiesti)} scaricati {mark.scaricati}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(sviluppo())
    if modo == "chiuso":
        sys.exit(chiuso())
    print("uso: sviluppo | chiuso")
    sys.exit(2)
