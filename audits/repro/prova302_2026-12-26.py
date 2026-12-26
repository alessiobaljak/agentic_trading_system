#!/usr/bin/env python3
"""Audit della prova 302, variante SQ-C (il filtro della tendenza di F5 solo sul lato comprato, tetto 50% per moneta, 300%, stop di conto
orario; regole `research/programma7/TRECENTODUESIMA.md` 39e9294 e b25e8e8; codice e risultati f30e228), 26 dicembre 2026. Solo il periodo di
sviluppo (fino al 29 dicembre 2024): niente si legge dopo il 31 dicembre 2024.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova302_2026-12-26.py <parti separate da virgola> --cache DIR
Parti (`rifai` e `prepara` prima di tutto):
  `rifai`      il `main` della prova con i risultati dirottati in <cache>/ris e il registro spento; confronto con i file della prova.
  `prepara`    contesto, ore di tutte le monete di F5 (dati di oggi e «dati di prima» del 24 dicembre) in <cache>/dati_*.pkl.
  `base`       il motore dell'auditor (scritto da zero: segnali, pesi, filtro, tetto, spese, funding, stop) contro la prova.
  `prima`      tutte le serie e i 6 punti con i soli file orari di prima del 24 dicembre; quali file, quali monete, quali anni.
  `taglio`     i pesi di alcuni lunedi' rifatti con il pannello tagliato alla domenica (sguardo nel futuro).
  `stop`       senza stop, con soglie +-10/20%, ripartenza il lunedi' dopo; partenze diverse; quanto pesano gli stop nella differenza.
  `differenza` SQ-C contro F5TB e contro F5: settimane, monete, anni; ricampionamento accoppiato a blocchi della differenza (Sharpe e composto).
  `caso`       scelte a caso: togliere dal lato comprato lo stesso numero di monete a caso; filtro rovesciato; lato a caso ogni settimana.
  `regole`     le 32 regole vicine della prova 296 (finestra del funding, banda, pesi): SQ-C, SQ-V e F5TB costruite sopra ognuna.
  `sensi`      finestra della tendenza, minimo per lato, tetto, segnale di un giorno prima, esposizione.
  `costi`      a mercato, 27% a mercato, spese piu' alte, entrata alle 01:00.
  `misure`     concentrazione, climi, sortino, durata della discesa, esposizione, peso massimo per moneta, distanza dalla liquidazione.
  `famiglia`   quante serie della stessa famiglia sugli stessi anni; massimo atteso per caso; prova del massimo (ricampionamento) contro F5 e F5TB.
  `esame`      l'esame rifatto: mazzo di oggi, famiglia in V, N = tutte le serie, spese a mercato, settimane.
  `minuto`     lo stop al minuto sul prezzo mark nei giorni a rischio (motore della 282 con i ganci dell'audit).
  `extra`      tendenza letta la domenica a ore diverse; quanto direbbe di nuovo il periodo chiuso (solo dai dati di sviluppo); esame con i dati
               di prima e con lo stop come il bot; prima settimana; funding del pannello contro quello vero.
  `minimi`     ordini sotto i minimi di Binance a 1.000 USDT.
Esiti in `audits/repro/prova302_2026-12-26_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache. Mai il registro.
"""
from __future__ import annotations

import argparse
import datetime as dt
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
ARG.add_argument("parti")
ARG.add_argument("--cache", required=True)
A_ = ARG.parse_args()
CACHE = Path(A_.cache)
CACHE.mkdir(parents=True, exist_ok=True)

from research.src import prove, vault  # noqa: E402

prove.registra = lambda *a, **k: None          # l'auditor non scrive mai nel registro delle varianti
T0 = time.time()
NW = 208
ANNI = (2021, 2022, 2023, 2024)
MAKER, TAKER = 0.0002, 0.0005
SOGLIA = dt.datetime(2026, 12, 24, 7, 0, tzinfo=dt.timezone.utc).timestamp()


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def salva(parte, out):
    f = QUI / f"prova302_2026-12-26_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, default=conv, ensure_ascii=False))
    log("scritto", f.name)


def data_di(g):
    return (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()


# ------------------------------------------------------------------------------------------------------------------ rifai e prepara
def parte_rifai():
    from research.programma7 import trecentoduesima as p
    ris = CACHE / "ris"
    vero = p.RIS
    p.RIS = ris
    rc = p.main()
    p.RIS = vero
    a, b = json.loads((ris / "riepilogo.json").read_text()), json.loads((vero / "riepilogo.json").read_text())
    out = {"codice_di_ritorno": rc, "serie": {}, "misure": {}, "punti_uguali": {}, "esame": {}}
    for n in ("F5", "F5TB", "F5tetto", "SQ-V", "SQ-C", "SQ-F"):
        x, y = (pd.read_csv(d / f"giorni_{n}.csv.gz") for d in (ris, vero))
        out["serie"][n] = float(np.abs(x["capitale_fine_giorno"] / y["capitale_fine_giorno"] - 1).max())
        out["misure"][n] = max(abs(a["misure"][n][k] - b["misure"][n][k]) for k in b["misure"][n] if isinstance(b["misure"][n][k], float))
    for n in ("SQ-V", "SQ-C", "SQ-F"):
        out["punti_uguali"][n] = all(a["punti"][n][k] == b["punti"][n][k] for k in b["punti"][n] if k.startswith("p"))
        out["esame"][n] = [x["punti"][n]["esame"]["in_vigore"]["probabilita"] for x in (a, b)]
    out["conto_esame"] = [a["esame_conto"], b["esame_conto"]]
    log(out)
    salva("rifai", out)


def _ore_blocchi(ore, simboli, usate, lunedi):
    """Per ogni moneta usata: candele orarie delle 208 settimane, forma (208, 168, 4)."""
    g0 = int(lunedi[0])
    idx = np.arange(g0 * 24, (int(lunedi[-1]) + 7) * 24, dtype=np.int64)
    out = {}
    for j in usate:
        b = ore(simboli[j])
        out[int(j)] = None if b.empty else b[["open", "high", "low", "close"]].reindex(idx).to_numpy(np.float64).reshape(len(lunedi), 168, 4)
    return out


def parte_prepara():
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import quarta as qa, terza as te
    pan = vault.pannello_sviluppo()
    assert int(pan["t0"]) + len(pan["close"]) - 1 <= vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    from research.programma6 import sesta as se
    r0 = int(np.flatnonzero(ps["lunedi"] >= se.INIZIO)[0])
    d = {"pan": {k: pan[k] for k in ("t0", "simboli", "open", "high", "low", "close", "quote_volume", "funding")},
         "lunedi": ps["lunedi"], "U": ps["U"], "R": ps["R"], "F": ps["F"], "r0": r0}
    if "funding_stimato" in pan:
        d["pan"]["funding_stimato"] = pan["funding_stimato"]
    pickle.dump(d, open(CACHE / "pannello.pkl", "wb"))
    W5 = pesi_f5(d)
    usate = np.flatnonzero((W5[r0 - 1:r0 + NW] != 0).any(axis=0))
    lun = ps["lunedi"][r0:r0 + NW]
    log("monete usate", len(usate))
    pickle.dump(_ore_blocchi(vault.ore_sviluppo, pan["simboli"], usate, lun), open(CACHE / "ore_oggi.pkl", "wb"))
    originale, tolti = qa.ore, []

    def ore_di_prima(s):
        file = []
        for f in sorted((qa.DATI / s / "ore").glob("*.zip")):
            if f.stat().st_mtime < SOGLIA:
                file.append(f)
            else:
                tolti.append((s, f.name))
        if not file:
            return pd.DataFrame()
        df = pd.concat([m5._csv_da_zip(f, m5.KLINE) for f in file], ignore_index=True)
        df["ora"] = m5._ms(df["open_time"]) // 3_600_000
        df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()[["open", "high", "low", "close"]].astype(float)
        return df.reindex(np.arange(df.index.min(), df.index.max() + 1))
    qa.ore = ore_di_prima
    try:
        pickle.dump(_ore_blocchi(vault.ore_sviluppo, pan["simboli"], usate, lun), open(CACHE / "ore_prima.pkl", "wb"))
    finally:
        qa.ore = originale
    pickle.dump(sorted(set(tolti)), open(CACHE / "file_nuovi.pkl", "wb"))
    log("file nuovi", len(set(tolti)))


# ------------------------------------------------------------------------------------------------------------------ segnali e pesi (da zero)
_D = {}


def dati():
    if "d" not in _D:
        _D["d"] = pickle.load(open(CACHE / "pannello.pkl", "rb"))
    return _D["d"]


def ore(quali="oggi"):
    if quali not in _D:
        _D[quali] = pickle.load(open(CACHE / f"ore_{quali}.pkl", "rb"))
    return _D[quali]


def sigma(d, i):
    """Deviazione dei 30 rendimenti giornalieri prima del giorno di riga i (almeno 20)."""
    C = d["pan"]["close"][max(0, i - 31):i]
    if len(C) < 2:
        return np.full(C.shape[1], np.nan)
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1
    r = r[-30:]
    n = np.isfinite(r).sum(axis=0)
    df = pd.DataFrame(np.where(np.isfinite(r), r, np.nan))
    s = df.std(ddof=1).to_numpy()
    return np.where((n >= 20) & (s > 0), s, np.nan)


def pesi_f5(d, solo=None):
    """F5 da zero: funding dei 7 giorni prima, rango percentuale, entra 20%, resta 40%, inverso della volatilita', somma 1 per lato."""
    pan = d["pan"]
    lun = d["lunedi"] - pan["t0"]
    out = np.zeros((len(lun), pan["close"].shape[1]))
    L, V = set(), set()
    for k, i in enumerate(lun):
        s = sigma(d, i)
        f7 = np.round(pan["funding"][max(0, i - 7):i].sum(axis=0), 12) if i >= 7 else np.full(len(s), np.nan)
        idx = np.flatnonzero(d["U"][k] & np.isfinite(s) & np.isfinite(f7))
        if len(idx) < 20:
            L, V = set(), set()
            continue
        pr = pd.Series(-f7[idx]).rank(pct=True).to_numpy()
        p = dict(zip(idx.tolist(), pr))
        L = {j for j in L if p.get(j, 0) >= 0.6} | {j for j, x in p.items() if x > 0.8}
        V = {j for j in V if p.get(j, 1) <= 0.4} | {j for j, x in p.items() if x <= 0.2}
        for lato, segno in ((sorted(L), 1.0), (sorted(V), -1.0)):
            if lato:
                inv = 1 / s[lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def tendenza(d, k, finestra=20, ritardo=0):
    """Segno di (ultima chiusura - media delle ultime `finestra` chiusure) alla domenica prima del lunedi' k; `ritardo` = giorni indietro."""
    i = int(d["lunedi"][k] - d["pan"]["t0"]) - ritardo
    if i < finestra:
        return np.zeros(d["pan"]["close"].shape[1])
    C = d["pan"]["close"][i - finestra:i]
    ok = np.isfinite(C).all(axis=0)
    return np.where(ok, np.sign(np.nan_to_num(C[-1] - C.mean(axis=0))), 0.0)


def tetto_mio(x, c):
    """x pesi di capitale di un lato (positivi): nessuno sopra c, il resto in proporzione alle altre; l'eccesso non piazzabile in contanti."""
    x = np.asarray(x, float).copy()
    if x.sum() <= 0 or c is None:
        return x
    tot, fermi = x.sum(), np.zeros(len(x), bool)
    while (x[~fermi] > c + 1e-12).any():
        fermi |= x > c + 1e-12
        if fermi.all():
            return np.full(len(x), c)
        base = np.where(fermi, 0, x)
        if base.sum() <= 0:
            return np.where(fermi, c, 0.0)
        x = np.where(fermi, c, base * (tot - c * fermi.sum()) / base.sum())
    return x


def libro(d, W5, lati=(1, -1), finestra=20, ritardo=0, minimo=5, tetto=0.5, mm=1.5, scelta=None, segno_t=1):
    """Pesi di capitale (208 x monete): filtro della tendenza sui `lati` dati, poi il tetto. `scelta(k, monete, lato)` = monete da togliere
    al posto della tendenza. segno_t=-1: filtro rovesciato."""
    r0 = d["r0"]
    out = np.zeros((NW, W5.shape[1]))
    tolte = np.zeros((NW, 2), int)
    for q in range(NW):
        k = r0 + q
        if ("sg", k) not in _D:
            _D[("sg", k)] = sigma(d, int(d["lunedi"][k] - d["pan"]["t0"]))
        s = _D[("sg", k)]
        t = tendenza(d, k, finestra, ritardo) * segno_t if scelta is None else None
        for a, lato in enumerate((1, -1)):
            nz = np.flatnonzero(W5[k] * lato > 0)
            if not len(nz):
                continue
            w = np.abs(W5[k, nz])
            if lato in lati:
                via = (t[nz] * lato < 0) if scelta is None else scelta(q, nz, lato)
                if via.any() and (~via).sum() >= minimo:
                    w = np.where(via, 0.0, 1 / s[nz])
                    w = w / w.sum()
                    tolte[q, a] = via.sum()
            out[q, nz] = lato * tetto_mio(w * mm, tetto)
    return out, tolte


# ------------------------------------------------------------------------------------------------------------------ motore (da zero)
def costi_fissi(simboli):
    return np.array([TAKER + (0.0001 if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002) for s in simboli])


def prepara_ore(quali="oggi"):
    ch = "arr_" + quali
    if ch not in _D:
        o = ore(quali)
        d = dati()
        S = len(d["pan"]["simboli"])
        n = 0
        A = {}
        for j, b in o.items():
            A[j] = b
            n += 0 if b is None else 1
        _D[ch] = (A, S)
    return _D[ch][0]


def cubo(quali="oggi", entrata=0):
    """Per settimana la matrice (168, monete usate) chiusura oraria / apertura del lunedi' all'ora `entrata`, piu' minimo e massimo; senza
    candele: il rendimento della settimana dal pannello giornaliero all'ultima ora."""
    ch = ("cubo", quali, entrata)
    if ch in _D:
        return _D[ch]
    A, d = prepara_ore(quali), dati()
    js = np.array(sorted(A))
    C = np.ones((NW, 168, len(js)), np.float32 if len(js) > 260 else np.float64)
    Lo, Hi = C.copy(), C.copy()
    senza = np.zeros((NW, len(js)), bool)
    for n, j in enumerate(js):
        b = A[int(j)]
        for q in range(NW):
            x = None if b is None else b[q]
            if x is not None and entrata:
                dopo = b[q + 1][:entrata] if q + 1 < NW else np.full((entrata, 4), np.nan)
                x = np.vstack([x[entrata:], dopo])
            o0 = np.nan if x is None else x[0, 0]
            if x is None or not np.isfinite(o0) or not np.isfinite(x[:, 3]).any():
                r = 1 + np.nan_to_num(d["R"][d["r0"] + q, j])
                C[q, 167, n] = Lo[q, 167, n] = Hi[q, 167, n] = r
                senza[q, n] = True
                continue
            c = x[:, 3]
            if not np.isfinite(c).all():
                c = pd.Series(c).ffill().fillna(o0).to_numpy()
            C[q, :, n] = c / o0
            Hi[q, :, n] = np.where(np.isfinite(x[:, 1]), x[:, 1], c) / o0
            Lo[q, :, n] = np.where(np.isfinite(x[:, 2]), x[:, 2], c) / o0
    _D[ch] = (js, C, Lo, Hi, senza)
    return _D[ch]


def rapporti(W, quali="oggi", entrata=0):
    js, C, _, _, senza = cubo(quali, entrata)
    pos = {int(j): n for n, j in enumerate(js)}
    out, ns = [], 0
    for q in range(NW):
        nz = np.flatnonzero(W[q])
        col = [pos[int(j)] for j in nz]
        out.append((nz, C[q][:, col]))
        ns += int(senza[q, col].sum())
    return out, ns


def tabella_costi(quali):
    """Costo unitario (settimane x monete) di un acquisto e di una vendita a limite all'apertura delle 00:00, poi a mercato dopo un'ora."""
    ch = "costi_" + quali
    if ch not in _D:
        A, d = prepara_ore(quali), dati()
        cm = _D.setdefault("cm", costi_fissi(d["pan"]["simboli"]))
        su, giu = np.tile(cm, (NW, 1)), np.tile(cm, (NW, 1))
        for j, b in A.items():
            if b is None:
                continue
            o, h, l, p1 = b[:, 0, 0], b[:, 0, 1], b[:, 0, 2], b[:, 1, 0]
            ok = np.isfinite(b[:, :2]).all(axis=(1, 2))
            with np.errstate(all="ignore"):
                su[:, j] = np.where(ok, np.where(l < o, MAKER, cm[j] + p1 / o - 1), cm[j])
                giu[:, j] = np.where(ok, np.where(h > o, MAKER, cm[j] + 1 - p1 / o), cm[j])
        _D[ch] = (su, giu)
    return _D[ch]


def costo_ordini(W, prima, quali, q, modo, extra=0.0):
    """Spesa (frazione del conto) per passare da `prima` a `W[q]`: limite all'apertura delle 00:00 per un'ora, poi a mercato."""
    cm = _D.setdefault("cm", costi_fissi(dati()["pan"]["simboli"]))
    D = W - prima
    D = np.where(np.abs(D) > 1e-9, D, 0.0)
    a = np.abs(D)
    mercato = float((a * (cm + extra)).sum())
    if modo == "mercato":
        return mercato
    su, giu = tabella_costi(quali)
    tocco = float((a * (np.where(D > 0, su[q], giu[q]) + extra)).sum())
    return tocco if modo == "tocco" else 0.73 * tocco + 0.27 * mercato


def corri(W, quali="oggi", stop=0.35, modo="tocco", extra=0.0, riparte="prova", entrata=0, inizio=0, capitale=1.0, chiusura="giorno"):
    """Il conto ora per ora. Il valore della settimana senza stop: rendimento della settimana dal pannello giornaliero (apertura su apertura,
    come la prova, chiusura='giorno') o ultima chiusura oraria ('ora')."""
    d = dati()
    r0 = d["r0"]
    G, senza = rapporti(W, quali, entrata)
    cm = _D.setdefault("cm", costi_fissi(d["pan"]["simboli"]))
    cap, massimo, fase = capitale, capitale, capitale
    prima = np.zeros(W.shape[1])
    fermo_fino = -1
    wk = np.zeros(NW)
    E = np.ones(NW * 7) * capitale
    orario = np.ones(NW * 168) * capitale
    ev, spese, giro, minimo_rapporto = [], 0.0, 0.0, 9.0
    lunedi = d["lunedi"][r0:r0 + NW]
    F, R = np.nan_to_num(d["F"][r0:r0 + NW]), np.nan_to_num(d["R"][r0:r0 + NW])
    for q in range(NW):
        if q < inizio or lunedi[q] < fermo_fino:
            E[q * 7:(q + 1) * 7] = cap
            orario[q * 168:(q + 1) * 168] = cap
            prima = np.zeros(W.shape[1])
            continue
        if lunedi[q] == fermo_fino:
            massimo = fase = cap
        w = W[q]
        nz, C = G[q]
        # la prova riparte dalle variazioni che ci sarebbero senza stop: qui il conto vuoto compra tutto
        sp = costo_ordini(w, prima, quali, q, modo, extra)
        giro += np.abs(w - prima).sum()
        fu = float((w * F[q]).sum())
        V = 1 + (C - 1) @ w[nz] - sp
        conto = cap * V
        mx = np.maximum(np.maximum.accumulate(conto), massimo)
        soglia = (1 - stop) * np.maximum(mx, fase)
        minimo_rapporto = min(minimo_rapporto, float((conto / soglia).min()))
        giu = np.flatnonzero(conto <= soglia)
        if len(giu):
            t = int(giu[0])
            ch = float((np.abs(w[nz]) * C[t] * (cm[nz] + extra)).sum())
            r = V[t] - 1 - fu * (t + 1) / 168 - ch
            for g in range(t // 24):
                E[q * 7 + g] = cap * (V[24 * g + 23] - fu * (24 * g + 24) / 168)
            orario[q * 168:q * 168 + t + 1] = conto[:t + 1]
            nuovo = cap * (1 + r)
            E[q * 7 + t // 24:(q + 1) * 7] = nuovo
            orario[q * 168 + t + 1:(q + 1) * 168] = nuovo
            wk[q] = nuovo / cap - 1
            spese += sp + ch
            giro += (np.abs(w[nz])).sum()
            D_ = int(lunedi[q]) + t // 24
            x = D_ + 3 if riparte == "prova" else D_ + 1
            fermo_fino = x + (-(x + 3)) % 7
            ev.append({"giorno": data_di(D_), "ora": t % 24, "conto": float(conto[t]), "soglia": float(soglia[t]), "riparte": data_di(fermo_fino)})
            cap = nuovo
            prima = np.zeros(W.shape[1])
            continue
        lordo = float((w * R[q]).sum()) if (chiusura == "giorno" and entrata == 0) else float(V[-1] - 1 + sp)
        r = lordo - sp - fu
        for g in range(6):
            E[q * 7 + g] = cap * (V[24 * g + 23] - fu * (24 * g + 24) / 168)
        E[q * 7 + 6] = cap * (1 + r)
        orario[q * 168:(q + 1) * 168] = conto
        massimo = max(float(mx[-1]), cap * (1 + r))
        cap *= 1 + r
        wk[q] = r
        spese += sp
        prima = w * (1 + R[q]) / (1 + r)
    return {"E": E, "orario": orario, "wk": wk, "stop": ev, "spese_anno": spese / 4, "giri_anno": giro / 4, "senza": senza, "minimo_rapporto": minimo_rapporto}


def misure(s, inizio=0):
    E = np.concatenate([[1.0], s["E"]])
    rg = (E[1:] / E[:-1] - 1)[inizio * 7:]
    d = dati()
    g = np.repeat(d["lunedi"][d["r0"]:d["r0"] + NW], 7) + np.tile(np.arange(7), NW)
    an = pd.to_datetime(g * 86400, unit="s").year.to_numpy()[inizio * 7:]
    X = np.concatenate([[1.0], s["orario"]])
    wk = s["wk"][inizio:]
    lr = np.log1p(wk)
    return {"composto": float(E[-1] - 1), "sharpe": float(rg.mean() / rg.std(ddof=1) * math.sqrt(365)), "discesa": float((X / np.maximum.accumulate(X) - 1).min()),
            "anni": {a: float(np.prod(1 + rg[an == a]) - 1) for a in ANNI}, "sharpe_anni": {a: float(rg[an == a].mean() / rg[an == a].std(ddof=1) * math.sqrt(365)) if (an == a).any() else None for a in ANNI},
            "q5": float(np.sort(lr)[::-1][:5].sum() / lr.sum()), "giri": s["giri_anno"], "spese": s["spese_anno"], "stop": [(e["giorno"], e["ora"]) for e in s["stop"]]}


NOMI = ("F5", "F5TB", "SQ-V", "SQ-C")


def libri(d=None, W5=None, **k):
    d = d or dati()
    W5 = pesi_f5(d) if W5 is None else W5
    if not k and "libri" in _D:
        return _D["libri"]
    out = {"F5": libro(d, W5, (), tetto=None)[0], "F5TB": libro(d, W5, (1, -1), **k)[0], "SQ-V": libro(d, W5, (-1,), **k)[0], "SQ-C": libro(d, W5, (1,), **k)[0]}
    if not k:
        _D["libri"] = out
        _D["W5"] = W5
    return out


def sei_punti(m, n):
    """I punti 1-5 della regola (il 6, l'esame, a parte)."""
    x, tb, f = m[n], m["F5TB"], m["F5"]
    return "".join(str(int(v)) for v in (
        x["composto"] > tb["composto"] or (x["composto"] >= 0.9 * tb["composto"] and x["giri"] < tb["giri"]),
        x["sharpe"] >= tb["sharpe"] - 0.05 and x["sharpe"] > f["sharpe"], x["discesa"] >= tb["discesa"] - 0.03,
        sum(x["anni"][a] > f["anni"][a] for a in ANNI) >= 3 and min(x["anni"].values()) > 0, x["q5"] < tb["q5"]))


def riga(m):
    return f"{m['composto'] * 100:+9.0f}% sh {m['sharpe']:.3f} disc {m['discesa'] * 100:.1f}% anni " + "/".join(f"{m['anni'][a] * 100:+.0f}" for a in ANNI) + f" q5 {m['q5']:.3f} giri {m['giri']:.0f} stop {m['stop']}"


def tutti(L=None, **k):
    L = L or libri()
    s = {n: corri(L[n], **k) for n in L}
    m = {n: misure(s[n]) for n in L}
    return s, m


def parte_base():
    W = libri()
    d = dati()
    out = {"pesi": {}, "serie": {}, "misure": {}}
    s, m = tutti()
    s2, m2 = tutti(chiusura="ora")
    vero = RADICE / "research/programma7/risultati_trecentoduesima"
    rp = json.loads((vero / "riepilogo.json").read_text())["misure"]
    for n in NOMI:
        y = pd.read_csv(vero / f"giorni_{n}.csv.gz")
        out["serie"][n] = {"scarto_massimo_conto": float(np.abs(s[n]["E"] / y["capitale_fine_giorno"].to_numpy() - 1).max()),
                           "finale_mio": float(s[n]["E"][-1] - 1), "finale_prova": rp[n]["rendimento_composto"], "sharpe_mio": m[n]["sharpe"], "sharpe_prova": rp[n]["sharpe_365"],
                           "discesa_mia": m[n]["discesa"], "discesa_prova": rp[n]["discesa_con_chiusure_orarie"], "giri_miei": m[n]["giri"], "giri_prova": rp[n]["giri_anno"],
                           "stop_miei": m[n]["stop"], "stop_prova": rp[n]["stop"], "tutto_orario_finale": m2[n]["composto"], "tutto_orario_sharpe": m2[n]["sharpe"]}
        log(n, riga(m[n]), "| scarto max", f"{out['serie'][n]['scarto_massimo_conto']:.2e}")
    out["punti_1_5"] = {n: sei_punti(m, n) for n in ("SQ-V", "SQ-C")}
    out["punti_1_5_tutto_orario"] = {n: sei_punti(m2, n) for n in ("SQ-V", "SQ-C")}
    log(out["punti_1_5"], out["punti_1_5_tutto_orario"])
    salva("base", out)


def parte_prima():
    nuovi = pickle.load(open(CACHE / "file_nuovi.pkl", "rb"))
    df = pd.DataFrame(nuovi, columns=["moneta", "file"])
    df["anno"] = df["file"].str.extract(r"(\d{4})-\d{2}")[0]
    s, m = tutti()
    s2, m2 = tutti(quali="prima")
    out = {"file": len(df), "monete": sorted(df["moneta"].unique()), "per_anno": df.groupby("anno").size().to_dict(),
           "oggi": m, "prima": m2, "punti_oggi": sei_punti(m, "SQ-C"), "punti_prima": sei_punti(m2, "SQ-C"),
           "monete_settimana_senza_candele": {n: [s2[n]["senza"], s[n]["senza"]] for n in NOMI},
           "differenza_giorno_massima": {n: float(np.abs((s[n]["E"][1:] / s[n]["E"][:-1]) - (s2[n]["E"][1:] / s2[n]["E"][:-1])).max()) for n in NOMI}}
    log({k: out[k] for k in ("file", "per_anno", "punti_oggi", "punti_prima", "monete_settimana_senza_candele", "differenza_giorno_massima")}, len(out["monete"]))
    for n in NOMI:
        log("prima", n, riga(m2[n]))
    salva("prima", out)


# ------------------------------------------------------------------------------------------------------------------ parti: differenza e stop
def tr(x):
    return {k: v for k, v in x.items() if k in ("composto", "sharpe", "discesa", "anni", "stop", "giri", "spese", "q5")}


def ln(m, a, b):
    return math.log1p(m[a]["composto"]) - math.log1p(m[b]["composto"])


def parte_stop():
    L = libri()
    out = {"soglie": {}, "partenze": {}}
    for nome, k in {"prova": {}, "senza_stop": {"stop": 9.0}, "soglia_28": {"stop": 0.28}, "soglia_31.5": {"stop": 0.315}, "soglia_38.5": {"stop": 0.385},
                    "soglia_42": {"stop": 0.42}, "riparte_lunedi_dopo": {"riparte": "bot"}}.items():
        s, m = tutti(L, **k)
        out["soglie"][nome] = {"m": {n: tr(m[n]) for n in L}, "punti_C": sei_punti(m, "SQ-C"), "ln_C_su_TB": ln(m, "SQ-C", "F5TB"), "ln_C_su_F5": ln(m, "SQ-C", "F5"),
                               "ln_TB_su_F5": ln(m, "F5TB", "F5"), "minimo_rapporto_C": s["SQ-C"]["minimo_rapporto"]}
        o = out["soglie"][nome]
        log(nome, "punti C", o["punti_C"], "ln C/TB %.3f C/F5 %.3f TB/F5 %.3f" % (o["ln_C_su_TB"], o["ln_C_su_F5"], o["ln_TB_su_F5"]),
            {n: (round(m[n]["composto"] * 100), round(m[n]["sharpe"], 2), round(m[n]["discesa"] * 100, 1), len(m[n]["stop"])) for n in L}, "minimo C", round(s["SQ-C"]["minimo_rapporto"], 4))
    for con, k in (("con_stop", {}), ("senza_stop", {"stop": 9.0})):
        r = []
        for i in range(0, 157, 4):
            s = {n: corri(L[n], inizio=i, **k) for n in ("F5", "F5TB", "SQ-C")}
            fin = {n: math.log(s[n]["E"][-1]) for n in s}
            r.append((data_di(dati()["lunedi"][dati()["r0"] + i]), fin["SQ-C"] - fin["F5TB"], fin["SQ-C"] - fin["F5"], fin["F5TB"] - fin["F5"], *(len(s[n]["stop"]) for n in ("SQ-C", "F5TB", "F5"))))
        x = pd.DataFrame(r, columns=["partenza", "C_TB", "C_F5", "TB_F5", "stop_C", "stop_TB", "stop_F5"])
        out["partenze"][con] = {"tabella": x.to_dict("records"), "C_sopra_TB": int((x["C_TB"] > 0).sum()), "C_sopra_F5": int((x["C_F5"] > 0).sum()), "su": len(x),
                                "mediana_C_TB": float(x["C_TB"].median()), "stop_medi": [float(x[c].mean()) for c in ("stop_C", "stop_TB", "stop_F5")]}
        log(con, {k_: v for k_, v in out["partenze"][con].items() if k_ != "tabella"})
        log(x.iloc[::6].round(3).to_string())
    salva("stop", out)


def blocchi(n, L, rng):
    """Ricampionamento stazionario (Politis-Romano) di indici, lunghezza media L."""
    i = np.empty(n, int)
    i[0] = rng.integers(n)
    nuovo = rng.random(n) < 1 / L
    salto = rng.integers(n, size=n)
    for t in range(1, n):
        i[t] = salto[t] if nuovo[t] else (i[t - 1] + 1) % n
    return i


def sh_w(x):
    return float(x.mean() / x.std(ddof=1) * math.sqrt(52))


def t_nw(d, rit=4):
    d = np.asarray(d, float)
    n = len(d)
    e = d - d.mean()
    v = (e @ e) / n + 2 * sum((1 - h / (rit + 1)) * (e[h:] @ e[:-h]) / n for h in range(1, rit + 1))
    return float(d.mean() / math.sqrt(v / n))


def parte_differenza():
    L, d = libri(), dati()
    r0 = d["r0"]
    lun = d["lunedi"][r0:r0 + NW]
    anno = pd.to_datetime(lun * 86400, unit="s").year.to_numpy()
    simboli = d["pan"]["simboli"]
    out = {}
    for con, k in (("con_stop", {}), ("senza_stop", {"stop": 9.0})):
        s, m = tutti(L, **k)
        for rif in ("F5TB", "F5"):
            wc, wr = s["SQ-C"]["wk"], s[rif]["wk"]
            dl = np.log1p(wc) - np.log1p(wr)
            da = wc - wr
            o = {"somma_log": float(dl.sum()), "settimane_diverse": int((np.abs(da) > 1e-9).sum()), "settimane_sopra": int((da > 1e-9).sum()), "per_anno_log": {int(a): float(dl[anno == a].sum()) for a in ANNI},
                 "t_media_semplice": float(da.mean() / da.std(ddof=1) * math.sqrt(NW)), "t_newey_west_4": t_nw(da), "media_settimana_punti": float(da.mean() * 100),
                 "per_anno_t": {int(a): float(da[anno == a].mean() / da[anno == a].std(ddof=1) * math.sqrt((anno == a).sum())) for a in ANNI}}
            i = np.argsort(-dl)
            o["5_settimane_migliori_della_differenza"] = [(data_di(lun[q]), float(wc[q]), float(wr[q])) for q in i[:5]]
            o["5_settimane_peggiori"] = [(data_di(lun[q]), float(wc[q]), float(wr[q])) for q in i[::-1][:5]]
            o["log_senza_le_5_migliori"], o["log_senza_le_10_migliori"] = float(dl.sum() - dl[i[:5]].sum()), float(dl.sum() - dl[i[:10]].sum())
            o["log_senza_5_migliori_e_5_peggiori"] = float(dl.sum() - dl[i[:5]].sum() - dl[i[-5:]].sum())
            o["mediana_delle_settimane_diverse_punti"] = float(np.median(da[np.abs(da) > 1e-9]) * 100)
            # settimane toccate da uno stop di una delle due (settimana dello stop e di pausa)
            fermo = np.zeros(NW, bool)
            for n in ("SQ-C", rif):
                for e in s[n]["stop"]:
                    g = (dt.date.fromisoformat(e["giorno"]) - dt.date(1970, 1, 1)).days
                    rp = (dt.date.fromisoformat(e["riparte"]) - dt.date(1970, 1, 1)).days
                    fermo |= (lun + 7 > g) & (lun < rp)
            o["log_nelle_settimane_degli_stop"], o["quante_settimane_degli_stop"] = float(dl[fermo].sum()), int(fermo.sum())
            # monete: somma aritmetica del contributo (peso C - peso rif) x (rendimento - funding), senza spese e senza stop
            Rj, Fj = np.nan_to_num(d["R"][r0:r0 + NW]), np.nan_to_num(d["F"][r0:r0 + NW])
            cj = ((L["SQ-C"] - L[rif]) * (Rj - Fj))
            per_m = cj.sum(axis=0)
            jj = np.argsort(-np.abs(per_m))
            o["monete"] = {"somma": float(per_m.sum()), "prime_10_in_valore_assoluto": [(simboli[j], float(per_m[j])) for j in jj[:10]], "migliori_5": [(simboli[j], float(per_m[j])) for j in np.argsort(-per_m)[:5]],
                           "senza_le_5_migliori": float(per_m.sum() - np.sort(per_m)[::-1][:5].sum()), "positive": int((per_m > 0).sum()), "toccate": int((np.abs(cj).sum(axis=0) > 0).sum())}
            cella = np.sort(cj[cj != 0])[::-1]
            o["celle_moneta_settimana"] = {"quante": int(len(cella)), "le_5_migliori": float(cella[:5].sum()), "le_10_migliori": float(cella[:10].sum())}
            rng = np.random.default_rng(302)
            for Lb in (1, 4, 8, 13):
                B = np.array([(sh_w(wc[ix]) - sh_w(wr[ix]), dl[ix].sum(), da[ix].mean() * 100) for ix in (blocchi(NW, Lb, rng) for _ in range(4000))])
                o[f"ricampionato_blocchi_{Lb}"] = {"sharpe_diff": sh_w(wc) - sh_w(wr), "errore_sharpe": float(B[:, 0].std()), "sharpe_90": [float(x) for x in np.quantile(B[:, 0], (0.05, 0.95))],
                                                    "quota_sharpe_sotto_zero": float((B[:, 0] <= 0).mean()), "errore_log": float(B[:, 1].std()), "log_90": [float(x) for x in np.quantile(B[:, 1], (0.05, 0.95))],
                                                    "quota_log_sotto_zero": float((B[:, 1] <= 0).mean())}
            out[f"{con}_contro_{rif}"] = o
            z = o["ricampionato_blocchi_4"]
            log(con, "contro", rif, f"ln {o['somma_log']:.3f} t {o['t_media_semplice']:.2f} nw {o['t_newey_west_4']:.2f} sett {o['settimane_diverse']} sopra {o['settimane_sopra']} med {o['mediana_delle_settimane_diverse_punti']:.2f}",
                "anni", {a: round(v, 2) for a, v in o["per_anno_log"].items()}, f"senza5 {o['log_senza_le_5_migliori']:.2f} senza10 {o['log_senza_le_10_migliori']:.2f} senza5+5 {o['log_senza_5_migliori_e_5_peggiori']:.2f} stop {o['log_nelle_settimane_degli_stop']:.3f} ({o['quante_settimane_degli_stop']})")
            log("   Sharpe diff %.3f err %.3f 90%% [%.2f %.2f] <=0 %.3f | ln err %.2f 90%% [%.2f %.2f] <=0 %.3f" % (z["sharpe_diff"], z["errore_sharpe"], *z["sharpe_90"], z["quota_sharpe_sotto_zero"], z["errore_log"], *z["log_90"], z["quota_log_sotto_zero"]))
            log("   monete", o["monete"]["migliori_5"], "somma", round(o["monete"]["somma"], 2), "senza5", round(o["monete"]["senza_le_5_migliori"], 2), "pos", o["monete"]["positive"], "/", o["monete"]["toccate"], "celle top5", round(o["celle_moneta_settimana"]["le_5_migliori"], 2))
            log("   sett", o["5_settimane_migliori_della_differenza"], o["5_settimane_peggiori"][:3])
    salva("differenza", out)


def parte_caso():
    """Quanto fa togliere monete a caso (stesso numero, stesse settimane) al posto del filtro della tendenza."""
    d, W5 = dati(), None
    L = libri()
    W5 = _D["W5"]
    _, tol = libro(d, W5, (1, -1))
    rng = np.random.default_rng(1302)
    N = 400
    out = {"tolte_medie": tol.mean(axis=0).tolist()}

    def a_caso(q, nz, lato):
        n = tol[q, 0 if lato == 1 else 1]
        v = np.zeros(len(nz), bool)
        v[rng.choice(len(nz), n, replace=False)] = True
        return v
    ref = {con: misure(corri(L["SQ-C"], **k)) for con, k in (("con_stop", {}), ("senza_stop", {"stop": 9.0}))}
    tb = {con: misure(corri(L["F5TB"], **k)) for con, k in (("con_stop", {}), ("senza_stop", {"stop": 9.0}))}
    v_ = {con: misure(corri(L["SQ-V"], **k)) for con, k in (("con_stop", {}), ("senza_stop", {"stop": 9.0}))}
    C = libro(d, W5, (1,))[0]
    ris = {"compra_a_caso": [], "vendi_a_caso_sopra_C": [], "vendi_a_caso_su_F5": []}
    for _ in range(N):
        x = libro(d, W5, (1,), scelta=a_caso)[0]
        y = libro(d, W5, (-1,), scelta=a_caso)[0]
        cy = np.where(C > 0, C, 0.0) + np.where(y < 0, y, 0.0)
        for nome, W in (("compra_a_caso", x), ("vendi_a_caso_su_F5", y), ("vendi_a_caso_sopra_C", cy)):
            ms, mn = misure(corri(W)), misure(corri(W, stop=9.0))
            ris[nome].append((ms["composto"], ms["sharpe"], mn["composto"], mn["sharpe"], len(ms["stop"])))
    for nome, chi in (("compra_a_caso", ref), ("vendi_a_caso_sopra_C", tb), ("vendi_a_caso_su_F5", v_)):
        a = np.array(ris[nome])
        out[nome] = {"estrazioni": N, "composto_quantili_5_50_95_max": [float(x) for x in np.quantile(a[:, 0], (0.05, 0.5, 0.95, 1))], "sharpe_quantili": [float(x) for x in np.quantile(a[:, 1], (0.05, 0.5, 0.95, 1))],
                     "sharpe_senza_stop_quantili": [float(x) for x in np.quantile(a[:, 3], (0.05, 0.5, 0.95, 1))], "composto_senza_stop_quantili": [float(x) for x in np.quantile(a[:, 2], (0.05, 0.5, 0.95, 1))],
                     "vero": {"composto": chi["con_stop"]["composto"], "sharpe": chi["con_stop"]["sharpe"], "sharpe_senza_stop": chi["senza_stop"]["sharpe"], "composto_senza_stop": chi["senza_stop"]["composto"]},
                     "quota_a_caso_sopra_il_vero_composto": float((a[:, 0] >= chi["con_stop"]["composto"]).mean()), "quota_sharpe": float((a[:, 1] >= chi["con_stop"]["sharpe"]).mean()),
                     "quota_sharpe_senza_stop": float((a[:, 3] >= chi["senza_stop"]["sharpe"]).mean()), "quota_composto_senza_stop": float((a[:, 2] >= chi["senza_stop"]["composto"]).mean()), "stop_medi": float(a[:, 4].mean())}
        log(nome, out[nome])
    rov = {n: misure(corri(libro(d, W5, lati, segno_t=-1)[0])) for n, lati in (("C_rovesciato", (1,)), ("V_rovesciato", (-1,)), ("TB_rovesciato", (1, -1)))}
    out["rovesciati"] = {n: tr(m) for n, m in rov.items()}
    for n, m in rov.items():
        log(n, riga(m))
    salva("caso", out)


def parte_sensi():
    d = dati()
    libri()
    W5 = _D["W5"]
    out = {}
    casi = {f"finestra_{x}": {"finestra": x} for x in (5, 10, 12, 14, 16, 18, 20, 22, 24, 26, 30, 40, 50)}
    casi |= {f"minimo_{x}": {"minimo": x} for x in (1, 3, 4, 6, 7, 10)}
    casi |= {f"tetto_{x}": {"tetto": x} for x in (0.3, 0.4, 0.45, 0.55, 0.6, None)}
    casi |= {"segnale_del_sabato": {"ritardo": 1}, "segnale_di_2_giorni_prima": {"ritardo": 2}, "segnale_di_7_giorni_prima": {"ritardo": 7}}
    casi |= {f"esposizione_{int(x * 200)}": {"mm": x} for x in (1.0, 1.2, 1.35, 1.65, 1.8)}
    for nome, k in casi.items():
        L = {"F5": libro(d, W5, (), tetto=None, mm=k.get("mm", 1.5))[0], "F5TB": libro(d, W5, (1, -1), **k)[0], "SQ-V": libro(d, W5, (-1,), **k)[0], "SQ-C": libro(d, W5, (1,), **k)[0]}
        s, m = tutti(L)
        _, mn = tutti(L, stop=9.0)
        out[nome] = {"m": {n: tr(m[n]) for n in L}, "senza_stop": {n: tr(mn[n]) for n in L}, "punti_C": sei_punti(m, "SQ-C"), "punti_C_senza_stop": sei_punti(mn, "SQ-C")}
        log(f"{nome:26s} punti {out[nome]['punti_C']} senza stop {out[nome]['punti_C_senza_stop']} |", " ".join(f"{n} {m[n]['composto'] * 100:.0f}% {m[n]['sharpe']:.2f}/{mn[n]['sharpe']:.2f} s{len(m[n]['stop'])}" for n in L))
    x = [v for v in out.values()]
    out["riassunto"] = {"casi": len(x), "C_5_punti": sum(v["punti_C"] == "11111" for v in x), "C_sopra_TB_sharpe": sum(v["m"]["SQ-C"]["sharpe"] > v["m"]["F5TB"]["sharpe"] for v in x),
                        "C_sopra_TB_sharpe_senza_stop": sum(v["senza_stop"]["SQ-C"]["sharpe"] > v["senza_stop"]["F5TB"]["sharpe"] for v in x), "C_sopra_TB_composto": sum(v["m"]["SQ-C"]["composto"] > v["m"]["F5TB"]["composto"] for v in x),
                        "C_sopra_TB_composto_senza_stop": sum(v["senza_stop"]["SQ-C"]["composto"] > v["senza_stop"]["F5TB"]["composto"] for v in x), "C_sopra_F5_sharpe": sum(v["m"]["SQ-C"]["sharpe"] > v["m"]["F5"]["sharpe"] for v in x)}
    log(out["riassunto"])
    salva("sensi", out)


def parte_costi():
    L = libri()
    out = {}
    for nome, k in {"tocco": {}, "misto_27": {"modo": "misto"}, "mercato": {"modo": "mercato"}, "mercato_piu_0.03%": {"modo": "mercato", "extra": 0.0003}, "mercato_piu_0.05%": {"modo": "mercato", "extra": 0.0005},
                    "mercato_piu_0.10%": {"modo": "mercato", "extra": 0.001}, "entrata_01_mercato": {"modo": "mercato", "entrata": 1}, "entrata_04_mercato": {"modo": "mercato", "entrata": 4}, "tutto_orario_mercato": {"modo": "mercato", "chiusura": "ora"}}.items():
        s, m = tutti(L, **k)
        out[nome] = {"m": {n: tr(m[n]) for n in L}, "punti_C": sei_punti(m, "SQ-C")}
        log(f"{nome:22s} punti {out[nome]['punti_C']} |", " ".join(f"{n} {m[n]['composto'] * 100:.0f}% {m[n]['sharpe']:.2f} spese {m[n]['spese'] * 100:.1f} s{len(m[n]['stop'])}" for n in L))
    salva("costi", out)


def parte_taglio():
    """I pesi del lunedi' k rifatti con il pannello che si ferma alla domenica, piu' l'apertura del lunedi'."""
    from research.programma6 import terza as te
    d = dati()
    L = libri()
    r0 = d["r0"]
    rng = np.random.default_rng(7)
    out = {"scarti": {}}
    for q in sorted(rng.choice(np.arange(5, NW), 8, replace=False)):
        i = int(d["lunedi"][r0 + q] - d["pan"]["t0"])
        pan = {}
        for c in ("open", "high", "low", "close", "quote_volume", "funding"):
            x = d["pan"][c][:i + 1].copy()
            if c == "open":
                pass
            else:
                x[i] = 0.0 if c == "funding" else np.nan
            pan[c] = x
        pan |= {"t0": d["pan"]["t0"], "simboli": d["pan"]["simboli"]}
        lun = d["lunedi"][:r0 + q + 1]
        U = np.vstack([te.universo_lunedi({**pan, **({} if m == i else {})}, int(m))[0] if m == i else d["U"][n] for n, m in enumerate(lun - d["pan"]["t0"])])
        dd = {"pan": pan, "lunedi": lun, "U": U, "r0": r0 + q}
        W5t = pesi_f5(dd)
        k = r0 + q
        s = sigma(dd, i)
        t = tendenza(dd, k)
        w = np.zeros(W5t.shape[1])
        for lato in (1, -1):
            nz = np.flatnonzero(W5t[k] * lato > 0)
            a = np.abs(W5t[k, nz])
            if lato == 1:
                via = t[nz] < 0
                if via.any() and (~via).sum() >= 5:
                    a = np.where(via, 0, 1 / s[nz])
                    a = a / a.sum()
            w[nz] = lato * tetto_mio(a * 1.5, 0.5)
        out["scarti"][data_di(lun[-1])] = {"SQ-C": float(np.abs(w - L["SQ-C"][q]).max()), "universo_uguale": bool((U[-1] == d["U"][k]).all())}
    log(out)
    # la prima settimana: la prova parte con il portafoglio della settimana prima, l'auditor da vuoto
    prima = pesi_f5(d)[r0 - 1]
    out["F5_ha_posizioni_prima_del_4_gennaio_2021"] = int((prima != 0).sum())
    # il segnale contro le funzioni del bot
    from bot.portafoglio import f5
    W5, scarti, diverse = _D["W5"], 0.0, 0
    simb = list(d["pan"]["simboli"])
    for q in range(NW):
        k = r0 + q
        m = int(d["lunedi"][k])
        i = m - d["pan"]["t0"]
        nz = np.flatnonzero(W5[k])
        chius = {simb[j]: {int(m - 45 + h): float(v) for h, v in enumerate(d["pan"]["close"][max(0, i - 45):i, j]) if np.isfinite(v)} for j in nz} if i >= 45 else {}
        if not chius:
            continue
        sg = {n: f5.sigma_30(chius[n], m) for n in chius}
        td = {n: f5.tendenza_20(chius[n], m) for n in chius}
        p0 = {simb[j]: float(W5[k, j]) for j in nz}
        p = f5.tetto_per_moneta(f5.filtro_tendenza(p0, sg, {n: v for n, v in td.items() if p0[n] > 0}, "s")[0], 0.5, 1.5)[0]
        v = np.zeros(len(simb))
        for a, b in p.items():
            v[simb.index(a)] = b * 1.5
        s_ = float(np.abs(v - L["SQ-C"][q]).max())
        scarti = max(scarti, s_)
        diverse += s_ > 1e-9
    out["bot_contro_auditor_SQ-C"] = {"scarto_massimo": scarti, "lunedi_diversi": diverse}
    log(out["bot_contro_auditor_SQ-C"], out["F5_ha_posizioni_prima_del_4_gennaio_2021"])
    salva("taglio", out)


# ------------------------------------------------------------------------------------------------------------------ regole vicine, famiglia
def pesi_regola(d, giorni_f, entra, resta, uguali):
    pan = d["pan"]
    lun = d["lunedi"] - pan["t0"]
    out = np.zeros((len(lun), pan["close"].shape[1]))
    L, V = set(), set()
    for k, i in enumerate(lun):
        s = _D.setdefault(("sg", k), sigma(d, i))
        f7 = np.round(pan["funding"][max(0, i - giorni_f):i].sum(axis=0), 12)
        idx = np.flatnonzero(d["U"][k] & np.isfinite(s) & np.isfinite(f7))
        if len(idx) < 20:
            L, V = set(), set()
            continue
        p = dict(zip(idx.tolist(), pd.Series(-f7[idx]).rank(pct=True).to_numpy()))
        if entra == resta:
            L, V = set(), set()
        L = {j for j in L if p.get(j, 0) >= 1 - resta} | {j for j, x in p.items() if x > 1 - entra}
        V = {j for j in V if p.get(j, 1) <= resta} | {j for j, x in p.items() if x <= entra}
        for lato, segno in ((sorted(L), 1.0), (sorted(V), -1.0)):
            if lato:
                inv = np.ones(len(lato)) if uguali else 1 / s[lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def libro_u(d, W5, lati, uguali):
    """Come `libro`, con i pesi uguali quando la regola li ha uguali."""
    if not uguali:
        return libro(d, W5, lati)[0]
    r0 = d["r0"]
    out = np.zeros((NW, W5.shape[1]))
    for q in range(NW):
        k = r0 + q
        t = tendenza(d, k)
        for lato in (1, -1):
            nz = np.flatnonzero(W5[k] * lato > 0)
            if not len(nz):
                continue
            w = np.abs(W5[k, nz])
            if lato in lati:
                via = t[nz] * lato < 0
                if via.any() and (~via).sum() >= 5:
                    w = np.where(via, 0.0, 1.0)
                    w = w / w.sum()
            out[q, nz] = lato * tetto_mio(w * 1.5, 0.5)
    return out


def parte_regole():
    d = dati()
    B = {"20/20": (0.2, 0.2), "20/40": (0.2, 0.4), "10/30": (0.1, 0.3), "30/50": (0.3, 0.5)}
    R = {(f_, b, p): pesi_regola(d, f_, *B[b], p == "uguali") for f_ in (3, 7, 14, 30) for b in B for p in ("inv_vol", "uguali")}
    r0 = d["r0"]
    usate = np.flatnonzero(np.any([(W[r0:r0 + NW] != 0).any(axis=0) for W in R.values()], axis=0))
    fo = CACHE / "ore_tutte.pkl"
    if not fo.exists():
        pickle.dump(_ore_blocchi(vault.ore_sviluppo, d["pan"]["simboli"], usate, d["lunedi"][r0:r0 + NW]), open(fo, "wb"))
    log("monete", len(usate))
    out = {"tabella": {}}
    for ch, W5 in R.items():
        u = ch[2] == "uguali"
        L = {"F5": libro(d, W5, (), tetto=None)[0], "F5TB": libro_u(d, W5, (1, -1), u), "SQ-V": libro_u(d, W5, (-1,), u), "SQ-C": libro_u(d, W5, (1,), u)}
        _, m = tutti(L, quali="tutte")
        _, mn = tutti(L, quali="tutte", stop=9.0)
        n_ = f"{ch[0]}g {ch[1]} {ch[2]}"
        out["tabella"][n_] = {"con_stop": {n: tr(m[n]) for n in L}, "senza_stop": {n: tr(mn[n]) for n in L}}
        log(f"{n_:20s}", " ".join(f"{n} {m[n]['composto'] * 100:7.0f}% {m[n]['sharpe']:.2f}/{mn[n]['sharpe']:.2f} s{len(m[n]['stop'])}" for n in L))
    T = out["tabella"]
    r = {}
    for con in ("con_stop", "senza_stop"):
        for a, b in (("SQ-C", "F5TB"), ("SQ-C", "F5"), ("F5TB", "F5"), ("SQ-V", "F5")):
            ds = np.array([T[x][con][a]["sharpe"] - T[x][con][b]["sharpe"] for x in T])
            dl = np.array([math.log1p(T[x][con][a]["composto"]) - math.log1p(T[x][con][b]["composto"]) for x in T])
            an = {y: int(sum(T[x][con][a]["anni"][y] > T[x][con][b]["anni"][y] for x in T)) for y in ANNI}
            r[f"{con} {a} contro {b}"] = {"sharpe_meglio": int((ds > 0).sum()), "composto_meglio": int((dl > 0).sum()), "su": len(ds), "sharpe_mediana_differenza": float(np.median(ds)), "ln_mediana_differenza": float(np.median(dl)), "per_anno_meglio": an}
        r[f"{con} sharpe mediano"] = {n: float(np.median([T[x][con][n]["sharpe"] for x in T])) for n in NOMI}
    out["riassunto"] = r
    for k, v in r.items():
        log(k, v)
    salva("regole", out)


CART = ("duecentocinquantasettesima", "duecentosettantacinquesima", "duecentosettantaseiesima", "duecentosettantasettesima", "duecentosettantottesima", "duecentottantunesima", "duecentottantaduesima",
        "duecentottantaquattresima", "duecentottantacinquesima", "duecentottantanovesima", "duecentonovantatreesima", "duecentonovantaseiesima", "duecentonovantasettesima", "trecentoduesima")


def serie_famiglia():
    p7 = RADICE / "research/programma7"
    g0, g1 = 18631, 20086
    S = {}
    for c in CART:
        for f_ in sorted((p7 / f"risultati_{c}").glob("*.csv.gz")):
            n = f_.name
            if any(x in n for x in ("vault", "chiuso", "analisi", "spostate", "ferma", "quote", "controllo", "settimane")):
                continue
            x = pd.read_csv(f_)
            col = next((a for a in ("giorno", "data") if a in x.columns), None)
            if col is None or not np.issubdtype(x[col].dtype, np.number):
                continue
            x = x.set_index(col)
            x = x[(x.index >= g0) & (x.index <= g1)]
            if len(x) != 1456:
                continue
            cc = ["rendimento"] if "rendimento" in x.columns else [a for a in x.columns if x[a].abs().max() < 1.5]
            for a in cc:
                r = x[a].to_numpy(float)
                if np.isfinite(r).all():
                    S[f"{c[:22]}|{n[:-7]}" + ("" if a == "rendimento" else f"|{a}")] = np.prod(1 + r.reshape(NW, 7), axis=1) - 1
    return S


def parte_famiglia():
    import csv
    S = serie_famiglia()
    out = {"serie_salvate_lette": len(S), "per_cartella": {c: sum(k.startswith(c[:22]) for k in S) for c in CART}}
    # varianti nei registri (righe distinte per impronta, controlli esclusi)
    conto = {}
    for c in CART + ("duecentoquattresima", "duecentoseiesima"):
        f_ = RADICE / f"research/trials/{c}.csv"
        if f_.exists():
            r = list(csv.DictReader(open(f_)))
            conto[c] = [len({x["id_variante"] for x in r if "controll" not in (x["note"] + x["id_variante"]) and "riferimento" not in x["esito"] + x["note"]}), len(r)]
    out["varianti_nel_registro"] = conto
    nomi = list(S)
    M = np.array([S[n] for n in nomi])
    c = [n for n in nomi if n.startswith("trecentoduesima") and n.endswith("SQ-C")][0]
    f5n = [n for n in nomi if n.startswith("trecentoduesima") and n.endswith("giorni_F5")][0]
    tb = [n for n in nomi if n.startswith("trecentoduesima") and n.endswith("giorni_F5TB")][0]
    sh = np.array([sh_w(x) for x in M])
    ordine = np.argsort(-sh)
    out["sharpe_settimanale_primi_12"] = [(nomi[i], float(sh[i])) for i in ordine[:12]]
    out["posizione_SQ-C"] = int(np.flatnonzero(ordine == nomi.index(c))[0]) + 1
    out["correlazione_mediana_con_SQ-C"] = float(np.median([np.corrcoef(x, S[c])[0, 1] for x in M]))
    # tolti i doppioni (correlazione oltre 0,9999)
    tieni = []
    K = np.corrcoef(M)
    for i in range(len(M)):
        if not any(K[i, j] > 0.9999 for j in tieni):
            tieni.append(i)
    out["serie_distinte"] = len(tieni)
    rng = np.random.default_rng(3020)
    idx = np.array([blocchi(NW, 4, rng) for _ in range(5000)])

    def massimo(rif, quali):
        """Prova del massimo (White, Romano-Wolf con errori studentizzati): differenza media settimanale contro `rif`."""
        q = [i for i in quali if nomi[i] != rif and np.abs(M[i] - S[rif]).max() > 1e-9]
        D = np.log1p(M[q]) - np.log1p(S[rif])
        m0 = D.mean(axis=1)
        se = np.array([math.sqrt(NW) * abs(x.mean() / t_nw(x)) if abs(x.mean()) > 1e-15 else 1.0 for x in D]) / math.sqrt(NW)
        T = m0 / se
        B = np.zeros((len(idx), len(q)))
        for b, ix in enumerate(idx):
            B[b] = (D[:, ix].mean(axis=1) - m0) / se
        mx = B.max(axis=1)
        i = [nomi[x] for x in q].index(c)
        j = int(np.argmax(T))
        return {"serie": len(q), "t_SQ-C": float(T[i]), "p_da_sola": float((B[:, i] >= T[i]).mean()), "p_con_il_massimo_della_famiglia": float((mx >= T[i]).mean()), "t_piu_alto": float(T[j]), "di": nomi[q[j]],
                "p_del_piu_alto": float((mx >= T[j]).mean()), "t_massimo_atteso_per_caso": float(np.median(mx)), "t_massimo_95": float(np.quantile(mx, 0.95))}
    tb_ = tieni if nomi.index(c) in tieni else tieni + [nomi.index(c)]
    out["contro_F5_tutta_la_famiglia"] = massimo(f5n, tb_)
    f5_ = [i for i in tb_ if any(x in nomi[i] for x in ("F5", "lunedi_", "SQ-", "IL-"))]
    out["contro_F5_solo_varianti_di_F5"] = massimo(f5n, f5_)
    out["contro_F5_tre_varianti_302"] = massimo(f5n, [nomi.index(x) for x in nomi if x.startswith("trecentoduesima") and "SQ-" in x])
    out["contro_F5TB_tre_varianti_302"] = massimo(tb, [nomi.index(x) for x in nomi if x.startswith("trecentoduesima") and "SQ-" in x])
    out["contro_F5TB_varianti_di_F5"] = massimo(tb, f5_)
    for k, v in out.items():
        log(k, v)
    salva("famiglia", out)


def parte_misure():
    L, d = libri(), dati()
    r0 = d["r0"]
    lun = d["lunedi"][r0:r0 + NW]
    s, m = tutti(L)
    btc = list(d["pan"]["simboli"]).index("BTCUSDT")
    C = d["pan"]["close"][:, btc]
    rb = np.nan_to_num(d["R"][r0:r0 + NW, btc])
    i0 = (lun - d["pan"]["t0"]).astype(int)
    m100 = np.array([C[i - 100:i].mean() if i >= 100 else np.nan for i in i0])
    r90 = np.array([C[i - 1] / C[i - 91] - 1 if i >= 91 else np.nan for i in i0])
    clima = np.where(r90 > 0.15, "rialzo", np.where(r90 < -0.15, "ribasso", "laterale"))
    js, Cc, Lo, Hi, _ = cubo("oggi")
    pos = {int(j): n for n, j in enumerate(js)}
    out = {}
    for n in NOMI:
        w, sr = L[n], s[n]
        E = np.concatenate([[1.0], sr["E"]])
        rg = E[1:] / E[:-1] - 1
        wk = sr["wk"]
        lr = np.log1p(rg)
        giu = rg[rg < 0]
        picco = np.maximum.accumulate(E)
        fuori = E < picco * (1 - 1e-12)
        dur = mx = 0
        for x in fuori:
            dur = dur + 1 if x else 0
            mx = max(mx, dur)
        mesi = pd.Series(lr, index=pd.to_datetime((np.repeat(lun, 7) + np.tile(np.arange(7), NW)) * 86400, unit="s")).groupby(lambda x: (x.year, x.month)).sum().sort_values(ascending=False)
        # peso massimo il lunedi' e in settimana, esposizione lorda e distanza dalla liquidazione (lunghi al minimo e corti al massimo della stessa ora)
        pmax = np.abs(w).max(axis=1)
        dentro = lorda = 0.0
        peggio = (9.0, None)
        for q in range(NW):
            nz = np.flatnonzero(w[q])
            col = [pos[int(j)] for j in nz]
            x = Cc[q][:, col]
            V = 1 + (x - 1) @ w[q, nz]
            fino = 168
            for e in sr["stop"]:
                g = (dt.date.fromisoformat(e["giorno"]) - dt.date(1970, 1, 1)).days
                if lun[q] <= g < lun[q] + 7:
                    fino = (g - int(lun[q])) * 24 + e["ora"] + 1
            peso = np.abs(w[q, nz]) * x / V[:, None]
            dentro = max(dentro, float(peso[:fino].max()))
            lorda = max(lorda, float(peso[:fino].sum(axis=1).max()))
            giro_ = np.where(w[q, nz] > 0, Lo[q][:, col], Hi[q][:, col])
            Vp = 1 + (giro_ - 1) @ w[q, nz]
            lp = (np.abs(w[q, nz]) * giro_).sum(axis=1)
            z = (Vp / lp)[:fino]
            if z.min() < peggio[0]:
                peggio = (float(z.min()), data_di(lun[q]), int(z.argmin()), float(Vp[:fino].min()))
        out[n] = {**tr(m[n]), "sortino": float(rg.mean() / math.sqrt((np.minimum(rg, 0) ** 2).mean()) * math.sqrt(365)), "durata_discesa_giorni": mx, "discesa_fine_giorno": float((E / picco - 1).min()),
                  "quota_log_5_giorni": float(np.sort(lr)[::-1][:5].sum() / lr.sum()), "quota_log_5_settimane": m[n]["q5"], "quota_log_3_mesi": float(mesi.iloc[:3].sum() / mesi.sum()), "3_mesi": [(str(k), float(v)) for k, v in mesi.iloc[:3].items()],
                  "settimane_in_guadagno": float((wk > 0).mean()), "media_settimana": float(wk.mean()), "spesa_media_settimana": m[n]["spese"] * 4 / NW, "profit_factor_settimane": float(wk[wk > 0].sum() / -wk[wk < 0].sum()),
                  "clima_90g_15%": {c: {"settimane": int((clima == c).sum()), "media": float(wk[clima == c].mean()), "sharpe": sh_w(wk[clima == c])} for c in ("rialzo", "laterale", "ribasso")},
                  "corr_btc": float(np.corrcoef(wk, rb)[0, 1]), "peso_max_lunedi": float(pmax.max()), "lunedi_oltre_30%": int((pmax > 0.30).sum()), "peso_max_in_settimana": dentro, "lorda_max": lorda,
                  "margine_piu_basso_conto_su_esposizione": peggio, "netta_al_lunedi_max": float(np.abs(w.sum(axis=1)).max()), "monete_comprate": float((w > 0).sum(axis=1).mean()), "monete_comprate_min": int((w > 0).sum(axis=1).min()),
                  "monete_vendute": float((w < 0).sum(axis=1).mean()), "settimane_con_meno_di_8_comprate": int(((w > 0).sum(axis=1) < 8).sum()), "giorni_sotto_-4,5%": int((rg <= -0.045).sum())}
        log(n, {k: v for k, v in out[n].items() if k not in ("composto", "sharpe", "anni", "stop", "3_mesi")})
    # lato comprato da solo e 2022-2024
    sel = pd.to_datetime(lun * 86400, unit="s").year.to_numpy() >= 2022
    for n in NOMI:
        wk = s[n]["wk"][sel]
        out[n]["2022_2024"] = {"composto": float(np.prod(1 + wk) - 1), "sharpe_settimane": sh_w(wk), "t_nw": t_nw(wk)}
        log(n, "2022-2024", out[n]["2022_2024"])
    salva("misure", out)


def parte_dati():
    """Monete tenute da SQ-C: chiusure mancanti, volume zero, funding stimato o assente, ore mancanti, salti."""
    L, d = libri(), dati()
    r0, pan = d["r0"], d["pan"]
    W = L["SQ-C"]
    A = ore("oggi")
    c = {"monete_giorno": 0, "chiusura_assente": 0, "volume_zero": 0, "funding_zero": 0, "ore": 0, "ore_mancanti": 0, "settimana_giorno_contro_ora_oltre_1%": 0, "funding_stimato": 0}
    esempi = []
    fs = pan.get("funding_stimato")
    for q in range(NW):
        i = int(d["lunedi"][r0 + q] - pan["t0"])
        for j in np.flatnonzero(W[q]):
            C = pan["close"][i:i + 7, j]
            c["monete_giorno"] += 7
            c["chiusura_assente"] += int((~np.isfinite(C)).sum())
            c["volume_zero"] += int((np.nan_to_num(pan["quote_volume"][i:i + 7, j]) == 0).sum())
            c["funding_zero"] += int((pan["funding"][i:i + 7, j] == 0).sum())
            if fs is not None:
                c["funding_stimato"] += int(np.asarray(fs)[i:i + 7, j].sum())
            b = A[int(j)]
            if b is not None:
                x = b[q][:, 3]
                c["ore"] += 168
                c["ore_mancanti"] += int((~np.isfinite(x)).sum())
                if np.isfinite(x[-1]) and np.isfinite(b[q][0, 0]):
                    z = x[-1] / b[q][0, 0] - 1 - d["R"][r0 + q, j]
                    if abs(z) > 0.01:
                        c["settimana_giorno_contro_ora_oltre_1%"] += 1
                        esempi.append((pan["simboli"][j], data_di(d["lunedi"][r0 + q]), float(z), float(W[q, j])))
    c["esempi_scarti"] = sorted(esempi, key=lambda x: -abs(x[2]))[:8]
    log(c)
    # funding vero contro quello del pannello, su un campione di monete tenute
    from research.programma6 import seconda as sc
    div = tot = 0
    for j in np.flatnonzero((W != 0).any(axis=0))[::5]:
        try:
            v = sc.funding_giorni(pan["simboli"][j], api=False)
        except Exception as e:
            c.setdefault("funding_errori", []).append(f"{pan['simboli'][j]} {e!r}"[:80])
            continue
        for q in np.flatnonzero(W[:, j]):
            for g in range(int(d["lunedi"][r0 + q]), int(d["lunedi"][r0 + q]) + 7):
                y = v.get(g) if hasattr(v, "get") else None
                tot += 1
                if y is None or abs(float(y) - float(pan["funding"][g - pan["t0"], j])) > 1e-9:
                    div += 1
    c["funding_campione_giorni"], c["funding_campione_diversi"] = tot, div
    log("funding", tot, div)
    salva("dati", c)


def parte_minimi():
    filtri = json.loads((RADICE / "bot/portafoglio/filtri_conto_vero.json").read_text())
    f_ = filtri.get("filtri", filtri)
    L, d = libri(), dati()
    r0, pan = d["r0"], d["pan"]
    out = {}
    for cap in (1000,):
        for n in NOMI:
            W = L[n]
            tot = sotto = vt = vs = pt = ps_ = 0
            prima = np.zeros(W.shape[1])
            for q in range(NW):
                i = int(d["lunedi"][r0 + q] - pan["t0"])
                D = W[q] - prima
                for j in np.flatnonzero(np.abs(D) > 1e-9):
                    x = f_.get(pan["simboli"][j])
                    mn = float((x or {}).get("minimo", (x or {}).get("min_notional", (x or {}).get("notional", 5)))) if isinstance(x, dict) else 5.0
                    v = abs(D[j]) * cap
                    tot, vt = tot + 1, vt + v
                    if v < mn and W[q, j] != 0:
                        sotto, vs = sotto + 1, vs + v
                    if W[q, j]:
                        pt += 1
                        ps_ += abs(W[q, j]) * cap < mn
                prima = W[q] * (1 + np.nan_to_num(d["R"][r0 + q]))
            out[f"{n}_{cap}"] = {"ordini": tot, "sotto_il_minimo": sotto / tot, "valore_sotto": vs / vt, "posizioni_sotto": ps_ / pt}
            log(n, cap, out[f"{n}_{cap}"])
    log("esempio filtri", list(f_.items())[:2])
    salva("minimi", out)


def _motore282():
    """Le funzioni dell'audit della 282 (motore della prova con lo stop al minuto sul mark, ganci) senza rilanciarne le parti."""
    sorgente = (QUI / "prova282_2026-12-20.py").read_text().rsplit("for parte in A_.parti", 1)[0]
    g = {"__name__": "audit282", "__file__": str(QUI / "prova282_2026-12-20.py")}
    vecchi = sys.argv
    sys.argv = ["prova282", "nessuna", "--cache", str(CACHE)]
    try:
        exec(compile(sorgente, "audit282", "exec"), g)
    finally:
        sys.argv = vecchi
    g["salva"] = lambda *a, **k: None
    return g


def parte_minuto():
    """Stop al minuto sul mark: F5, F5TB e SQ-C con lo stesso motore; livello e massimo come il bot. I minuti mancanti si scaricano in cache."""
    L = libri()
    M = _motore282()
    c = M["contesto"]()
    W = {}
    r0 = dati()["r0"]
    for n in ("F5", "F5TB", "SQ-C"):
        X = np.zeros_like(c["W5"])
        X[r0:r0 + NW] = L[n] / 1.5
        X[:r0] = c["W5"][:r0]
        W[n] = X
    out = {"scarto_pesi_F5TB": float(np.abs(W["F5TB"][r0:r0 + NW] - c["Wv"]["B"][r0:r0 + NW]).max())}
    m = M["_mark"](True)
    P = {n: M["periodi_di"](n, W[n]) for n in W}
    A, ca = M["_A_giorno"]()
    for nome, g in (("minuto", {}), ("come_il_bot_0,3%", {"fund": True, "A": A, "alza": 1.003}), ("come_il_bot_1%", {"fund": True, "A": A, "alza": 1.01})):
        out[nome] = {}
        for n in W:
            s, ex = M["corri"](P[n], m, **g)
            o = M["numeri"](s, n)
            vic = sorted((round(r, 4), M["data_di"](int(P[n]["day0"][k]) + d_)) for k, d_, r, *_ in ex["vicini"])
            out[nome][n] = {k: o[k] for k in ("composto_2021_2024", "sharpe_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "per_anno", "discesa_minuto", "stop", "giorni_letti", "non_letti")} | {"piu_vicini_alla_soglia": vic[:6]}
            wk = o["_wk"]
            np.save(CACHE / f"wk_{nome.replace(',', '').replace('%', '')}_{n}.npy", wk)
            log(nome, n, round(o["composto_2021_2024"], 2), round(o["sharpe_2021_2024"], 3), {a: round(v, 2) for a, v in o["per_anno"].items()}, "disc", round(o["discesa_minuto"], 3), o["stop"], "letti", o["giorni_letti"], "non letti", o["non_letti"], vic[:4])
        out[nome]["ln_C_su_TB"] = math.log1p(out[nome]["SQ-C"]["composto_2021_2024"]) - math.log1p(out[nome]["F5TB"]["composto_2021_2024"])
        log(nome, "ln C/TB", round(out[nome]["ln_C_su_TB"], 3))
    out["mark"] = {"scaricati": m.scaricati, "assenti": m.assenti, "errori_rete": m.errori_rete, "da_mese": m.da_mese}
    log(out["mark"])
    salva("minuto", out)


def parte_esame():
    from research.programma6 import asticella as ast, terza as te
    L, d = libri(), dati()
    lun = d["lunedi"][d["r0"]:d["r0"] + NW]
    vero = RADICE / "research/programma7/risultati_trecentoduesima"

    def salvata(n):
        e = np.concatenate([[1.0], pd.read_csv(vero / f"giorni_{n}.csv.gz")["capitale_fine_giorno"].to_numpy()])
        return pd.Series(e[7::7] / e[:-7:7] - 1, index=lun)
    nuove = {f"{n}_302": salvata(n) for n in ("SQ-C", "SQ-V", "SQ-F")}
    nuove |= {"F5TB_302a": salvata("F5TB"), "F5_302a": salvata("F5")}
    for nome, k in (("mercato", {"modo": "mercato"}), ("misto", {"modo": "misto"}), ("mercato_005", {"modo": "mercato", "extra": 0.0005}), ("mercato_ore1", {"modo": "mercato", "entrata": 1})):
        nuove[f"SQ-C_{nome}_302a"] = pd.Series(corri(L["SQ-C"], **k)["wk"], index=lun)
    nuove["SQ-C_senza_stop_302a"] = pd.Series(corri(L["SQ-C"], stop=9.0)["wk"], index=lun)
    nuove["SQ-C_sabato_302a"] = pd.Series(corri(libro(d, _D["W5"], (1,), ritardo=1)[0])["wk"], index=lun)
    e = ast.esame(nuove=nuove, candidate=list(nuove))
    serie, soli = ast.mazzo(nuove)
    gr = ast._senza(e["gruppi"], serie, ast.BOCCIATE_DAL_REVISORE)
    N = e["in_vigore"]["famiglie"]
    v = e["in_vigore"]["v"]
    singole = [ast.sharpe(x) for x in serie.values()] + [float(x) for x in soli]
    t_s = [ast.sharpe(x) * math.sqrt(x.notna().sum() / 52) for x in serie.values()]
    v_s = [x for x, t in zip(singole, t_s) if abs(t) <= 3]
    out = {"N": N, "serie": len(serie), "soli": len(soli), "dev_v": float(np.std(v, ddof=1)), "candidate": {}}
    for n, c in e["candidate"].items():
        m, iv = c["misure"], c["in_vigore"]
        fam = next(g for g in gr if n in g["membri"])
        f_ = lambda V, NN: te.sharpe_corretto(m["sharpe"], iv["settimane_efficaci"], m["asimmetria"], m["curtosi"], V, 52, n_prove=NN)
        o = {"sharpe": m["sharpe"], "t": iv["t"], "settimane_efficaci": iv["settimane_efficaci"], "in_vigore": iv["probabilita"], "regola_di_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
             "famiglia_in_v": f_(v + [fam["sharpe"]], N), "famiglia": {"membri": len(fam["membri"]), "sharpe": fam["sharpe"]},
             "N_famiglie_piu_varianti_della_famiglia": f_(v, N + len(fam["membri"]) - 1), "N_tutte_le_serie": f_(v, len(serie) + len(soli)), "N_e_V_da_tutte_le_serie": f_(v_s, len(serie) + len(soli)),
             "anni": iv["per_anno"], "esito": iv["esito"]}
        out["candidate"][n] = o
        log(n, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in o.items() if k not in ("anni",)})
    fam = next(g for g in gr if "SQ-C_302" in g["membri"])
    sf = np.array([ast.sharpe(serie[x]) for x in fam["membri"]])
    out["famiglia_membri"] = {"quanti": len(sf), "sharpe_media": float(sf.mean()), "sharpe_dev": float(sf.std(ddof=1)), "membri_da_275_in_poi": sum(1 for x in fam["membri"] if any(str(z) in x for z in range(275, 303)))}
    log(out["famiglia_membri"], out["N"], out["serie"], out["dev_v"])
    salva("esame", out)


def parte_extra():
    from research.programma6 import asticella as ast, seconda as sc, terza as te
    d, L = dati(), libri()
    W5, r0 = _D["W5"], d["r0"]
    lun = d["lunedi"][r0:r0 + NW]
    out = {}
    # (a) la tendenza letta la domenica all'ora h (prezzo orario al posto della chiusura della domenica)
    A = ore("oggi")
    ris = {}
    for h in (23, 22, 20, 16, 12, 6, 0):
        T = np.zeros((NW, W5.shape[1]))
        div = tot = 0
        for q in range(NW):
            k = r0 + q
            i = int(d["lunedi"][k] - d["pan"]["t0"])
            C = d["pan"]["close"][i - 20:i].copy()
            t0_ = tendenza(d, k)
            for j in np.flatnonzero(W5[k]):
                b = A.get(int(j))
                p = b[q - 1][144 + h, 3] if (b is not None and q > 0) else np.nan
                if np.isfinite(p) and np.isfinite(C[:, j]).all():
                    c = C[:, j].copy()
                    c[-1] = p
                    T[q, j] = np.sign(c[-1] - c.mean())
                else:
                    T[q, j] = t0_[j]
                tot += 1
                div += T[q, j] != t0_[j]
        sc_ = lambda q, nz, lato, T=T: T[q, nz] * lato < 0
        X = {"F5TB": libro(d, W5, (1, -1), scelta=sc_)[0], "SQ-V": libro(d, W5, (-1,), scelta=sc_)[0], "SQ-C": libro(d, W5, (1,), scelta=sc_)[0], "F5": L["F5"]}
        m = {n: misure(corri(X[n])) for n in X}
        ris[f"chiusura delle {h}"] = {"segni_diversi": div / tot, "m": {n: tr(m[n]) for n in m}, "punti_C": sei_punti(m, "SQ-C")}
        log("domenica, chiusura dell'ora", h, f"segni diversi {div / tot:.3f}", ris[f"chiusura delle {h}"]["punti_C"], {n: (round(m[n]["composto"] * 100), round(m[n]["sharpe"], 2), len(m[n]["stop"])) for n in m})
    out["domenica"] = ris
    # (b) quanto direbbe il periodo chiuso: legame di SQ-C con le due serie gia' viste e potenza su 102 settimane (solo sviluppo)
    s = {n: corri(L[n], stop=9.0)["wk"] for n in L}
    s1 = {n: corri(L[n])["wk"] for n in L}
    X = np.column_stack([np.ones(NW), s["F5"], s["F5TB"]])
    be, *_ = np.linalg.lstsq(X, s["SQ-C"], rcond=None)
    e = s["SQ-C"] - X @ be
    da = s1["SQ-C"] - s1["F5TB"]
    db = s1["SQ-C"] - s1["F5"]
    from math import erf
    phi = lambda z: 0.5 * (1 + erf(z / math.sqrt(2)))
    out["periodo_chiuso"] = {"corr_C_TB": float(np.corrcoef(s1["SQ-C"], s1["F5TB"])[0, 1]), "corr_C_F5": float(np.corrcoef(s1["SQ-C"], s1["F5"])[0, 1]), "quota_della_varianza_di_C_spiegata_da_F5_e_TB": float(1 - e.var() / s["SQ-C"].var()),
                             "lato_comprato_uguale_a_TB": bool(np.abs(np.where(L["SQ-C"] > 0, L["SQ-C"] - L["F5TB"], 0)).max() < 1e-12), "lato_venduto_uguale_a_F5_salvo_tetto_lunedi_diversi": int((np.abs(np.where(L["F5"] < 0, L["SQ-C"] - L["F5"], 0)).max(axis=1) > 1e-9).sum()),
                             "differenza_C_TB_media_e_dev_settimana_punti": [float(da.mean() * 100), float(da.std(ddof=1) * 100)], "t_atteso_in_102_settimane_C_TB": float(da.mean() / da.std(ddof=1) * math.sqrt(102)),
                             "probabilita_C_sopra_TB_in_102_settimane_se_vero_come_sviluppo": phi(da.mean() / da.std(ddof=1) * math.sqrt(102)), "t_atteso_in_102_settimane_C_F5": float(db.mean() / db.std(ddof=1) * math.sqrt(102)),
                             "settimane_per_t_2_C_TB": float((2 * da.std(ddof=1) / da.mean()) ** 2), "settimane_per_t_2_C_F5": float((2 * db.std(ddof=1) / db.mean()) ** 2)}
    log(out["periodo_chiuso"])
    # (c) esame con il mazzo salvato dalla prova: dati di prima e stop come il bot
    ex = json.loads((RADICE / "research/programma7/risultati_trecentoduesima/esame.json").read_text())["in_vigore"]

    def prob(wk):
        x = pd.Series(wk, index=lun)
        n = te.numeri_settimana(x)
        r = ast._robusto(x, float(n["settimane"]), float(n["sharpe"]), ast.RITARDI)
        return {"probabilita": te.sharpe_corretto(n["sharpe"], r["settimane_efficaci"], n["asimmetria"], n["curtosi"], ex["v"], 52, n_prove=ex["famiglie"]), "t": r["t"], "sharpe": n["sharpe"]}
    out["esame"] = {"oggi": prob(s1["SQ-C"]), "dati_di_prima": prob(corri(L["SQ-C"], quali="prima")["wk"]), "mercato": prob(corri(L["SQ-C"], modo="mercato")["wk"])}
    for n in ("minuto", "come_il_bot_03", "come_il_bot_1"):
        fn = CACHE / f"wk_{n}_SQ-C.npy"
        if fn.exists():
            out["esame"][n] = prob(np.load(fn))
    log(out["esame"])
    # (d) la prima settimana: la prova parte dal portafoglio della settimana prima
    p0 = pesi_f5(d)[r0 - 1] * 1.5
    R, F = np.nan_to_num(d["R"][r0 - 1]), np.nan_to_num(d["F"][r0 - 1])
    r = float((p0 * R).sum() - (p0 * F).sum())
    for n in ("F5", "SQ-C"):
        v = costo_ordini(L[n][0], np.zeros(W5.shape[1]), "oggi", 0, "tocco")
        pr = p0
        if n == "SQ-C":
            t = tendenza(d, r0 - 1)
            sg = sigma(d, int(d["lunedi"][r0 - 1] - d["pan"]["t0"]))
            nz = np.flatnonzero(p0 > 0)
            via = t[nz] < 0
            pr = p0.copy()
            if via.any() and (~via).sum() >= 5:
                w = np.where(via, 0, 1 / sg[nz])
                pr[nz] = tetto_mio(w / w.sum() * 1.5, 0.5)
        r_ = float((pr * R).sum() - (pr * F).sum())
        c = costo_ordini(L[n][0], pr * (1 + R) / (1 + r_), "oggi", 0, "tocco")
        out.setdefault("prima_settimana", {})[n] = {"spesa_da_conto_vuoto": v, "spesa_dal_portafoglio_di_prima": c}
    log(out["prima_settimana"])
    # (e) funding
    W = L["SQ-C"]
    senza = diversi = tot = 0
    somma = 0.0
    for j in np.flatnonzero((W != 0).any(axis=0))[::5]:
        v = sc.funding_giorni(d["pan"]["simboli"][j], api=False)
        for q in np.flatnonzero(W[:, j]):
            for g in range(int(lun[q]), int(lun[q]) + 7):
                y, x = v.get(g), float(d["pan"]["funding"][g - d["pan"]["t0"], j])
                tot += 1
                if y is None:
                    senza += 1
                elif abs(float(y) - x) > 1e-9:
                    diversi += 1
                    somma += (float(y) - x) * W[q, j]
    out["funding"] = {"giorni": tot, "senza_dato_vero": senza, "diversi": diversi, "effetto_dei_diversi_sul_conto_punti": somma * 100}
    log(out["funding"])
    salva("extra", out)


if __name__ == "__main__":
    for p in A_.parti.split(","):
        log("==", p)
        globals()["parte_" + p.strip()]()
