"""Prova 299 (DUECENTONOVANTANOVESIMA.md, regole 7181fd7, ambiguità chiuse in fd4640a; le 19 scelte in
verifica_duecentonovantanovesima.md): dopo i riacquisti forzati di chi era venduto. Due varianti (CQ-V vende, CQ-C compra),
dal 1° dicembre 2021 al 29 dicembre 2024 (uscite comprese), dati solo con research/src/vault.py e gli scaricatori esistenti.

Uso (dalla radice del repo):
    python3 -m research.programma7.duecentonovantanovesima --scarica     # candele a 1 minuto (a pezzi, con il conto dei mancanti)
    python3 -m research.programma7.duecentonovantanovesima               # calcolo
"""
from __future__ import annotations

import heapq
import io
import json
import sys
import time
import traceback
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import cinquantesima as c112
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentonovantacinquesima import base_settimane, compagna
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault
from research.trader_copiati.analisi_trader2 import DATI as DATI_MIN, minuti

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantanovesima"
ID = "duecentonovantanovesima"
SEME, ESTRAZIONI, GIRI = 299, 1000, 1000
SALITA, CALO_OI = 1.05, 0.95
RITARDO, DURATA, PROTEZIONE, OLTRE = 5, 240, 0.15, 0.01
PESO, MASSIMO, TAKER, SCARTO_SENS = 0.05, 20, 0.0005, 0.0010
DA = sc.giorno(2021, 12, 1)
FINE = sc.giorno(2024, 12, 29)                     # ultima uscita ammessa
MIN_FINE = (FINE + 1) * 1440
T_MAX = (FINE + 1) * 24 - 6                        # ultima ora del segnale: le 18 del 29
INIZIO_SERIE = sc.giorno(2021, 12, 6)
LUNEDI = np.arange(INIZIO_SERIE, FINE - 5, 7)      # 160 settimane
LUNEDI_C = np.arange(sc.giorno(2022, 1, 3), FINE - 5, 7)   # 156 settimane (compagna)
LUNEDI_M = np.arange(sc.giorno(2021, 11, 29), FINE - 5, 7)  # blocchi del motivo economico
VARIANTI = {"CQ-V": -1, "CQ-C": 1}
SCALA = "segnale a 1 ora, esecuzione a 1 minuto, tenuta 4 ore"
ANNI = (2022, 2023, 2024)


def anno(g: int) -> int:
    return pd.Timestamp(int(g) * 86400, unit="s").year


def _js(o):
    return o.item() if hasattr(o, "item") else str(o)


# --- segnali (solo dati fino alla fine dell'ora t) ---------------------------------------------------------------------------

def _posizioni(x: tuple) -> dict:
    """{minuto: interesse aperto in monete} del file di un giorno, righe ordinate per create_time."""
    b, g = x
    grezzo = c112._metrics_grezzo(b, sc.data(g))
    if grezzo is None:
        return {}
    try:
        with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        ts = pd.to_datetime(df["create_time"], utc=True)
        sec = (ts - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().to_numpy().astype(np.int64)
        v = pd.to_numeric(df["sum_open_interest"], errors="coerce").to_numpy()
    except Exception:  # noqa: BLE001
        return {}
    o = np.argsort(sec, kind="stable")
    return dict(zip((sec[o] // 60).tolist(), v[o].tolist()))


def prepara() -> dict:
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun, sett = ps["lunedi"], {}
    for k in range(len(lun)):
        if lun[k] + 7 <= DA or lun[k] > FINE:
            continue
        for j in np.flatnonzero(ps["U"][k]):
            sett.setdefault(ps["simboli"][j], []).append(int(lun[k]))
    info, cand, chi = Counter(), [], {}
    for n, (s, ls) in enumerate(sorted(sett.items())):
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        chi[s] = {"n": n, "base": base, "dal": dal, "al": al, "scarto": float(sc.m5.scarto(s)),
                  "giorni": {g for x in ls for g in range(x, x + 7) if DA <= g <= FINE}}
        o = vault.ore_sviluppo(s)
        if o.empty:
            info["monete senza candele a 1 ora"] += 1
            continue
        if dal is not None:
            o = o[o.index >= dal * 24]
        if al is not None:
            o = o[o.index < al * 24]
        amm = np.concatenate([np.arange(x * 24, x * 24 + 168) for x in ls])
        amm = amm[(amm >= DA * 24) & (amm <= T_MAX)]
        c = o["close"]
        cur, prima = c.reindex(amm).to_numpy(float), c.reindex(amm - 1).to_numpy(float)
        info["ore-moneta nell'universo"] += len(amm)
        info["ore-moneta senza candela t o t-1"] += int((~(np.isfinite(cur) & np.isfinite(prima))).sum())
        for t, a, b in zip(amm, cur, prima):
            if np.isfinite(a) and np.isfinite(b) and b > 0 and a >= SALITA * b - 1e-12 * b:
                cand.append((s, int(t), float(a)))
    servono = sorted({(chi[s]["base"], g) for s, t, _ in cand for g in {(60 * t - 5) // 1440, (60 * t + 55) // 1440}})
    with ThreadPoolExecutor(max_workers=16) as ex:
        oi = dict(zip(servono, ex.map(_posizioni, servono)))
    righe = []
    for s, t, chiusura in cand:
        k = chi[s]
        m0, m1 = 60 * t - 5, 60 * t + 55
        ok_contratto = k["dal"] is None or m0 >= k["dal"] * 1440
        p0 = oi.get((k["base"], m0 // 1440), {}).get(m0, np.nan) if ok_contratto else np.nan
        p1 = oi.get((k["base"], m1 // 1440), {}).get(m1, np.nan)
        ok = bool(np.isfinite(p0) and np.isfinite(p1) and p0 > 0 and p1 > 0)
        righe.append({"s": s, "t": t, "chiusura": chiusura, "oi_inizio": p0, "oi_fine": p1, "ok": ok,
                      "prova": ok and p1 <= CALO_OI * p0, "controllo": ok and p1 >= p0})
    d = pd.DataFrame(righe).sort_values(["t", "s"]).reset_index(drop=True)
    info.update({"ore con almeno +5%": len(d), "con posizioni": int(d["ok"].sum()), "senza posizioni": int((~d["ok"]).sum()),
                 "segnali": int(d["prova"].sum()), "segnali di controllo": int(d["controllo"].sum())})
    return {"pan": pan, "ps": ps, "chi": chi, "d": d, "info": dict(info)}


# --- candele a 1 minuto -----------------------------------------------------------------------------------------------------

def file_necessari(p: dict) -> list:
    chi, d = p["chi"], p["d"]
    out = set()
    for r in d[d["prova"] | d["controllo"]].itertuples():
        g = (60 * (r.t + 1) + RITARDO) // 1440
        for x in (g, g + 1):
            if x <= FINE:
                out.add((chi[r.s]["base"], int(x)))
                if r.prova:
                    out.add(("BTCUSDT", int(x)))
    for s, mese in {(r.s, pd.Timestamp(int(r.t) * 3600, unit="s").strftime("%Y-%m")) for r in d[d["prova"]].itertuples()}:
        for g in giorni_del_mese(mese):
            if g in chi[s]["giorni"]:
                for x in (g, g + 1):
                    if x <= FINE:
                        out.add((chi[s]["base"], x))
    return sorted(out)


def giorni_del_mese(mese: str) -> range:
    a = pd.Timestamp(mese + "-01")
    z = a + pd.offsets.MonthEnd(1)
    return range((a - pd.Timestamp("1970-01-01")).days, (z - pd.Timestamp("1970-01-01")).days + 1)


def _percorso(b: str, g: int) -> Path:
    return DATI_MIN / b / f"{sc.data(g)}.csv.gz"


def scarica() -> int:
    t0 = time.time()
    p = prepara()
    tutti = file_necessari(p)
    for giro in (1, 2):
        manca = [x for x in tutti if not _percorso(*x).exists()]
        print(f"giro {giro}: {len(tutti)} file necessari, {len(manca)} da scaricare", flush=True)
        for a in range(0, len(manca), 2000):
            def uno(x):
                try:
                    minuti(x[0], sc.data(x[1]))
                except Exception as e:  # noqa: BLE001
                    print("errore", x, type(e).__name__, flush=True)
            with ThreadPoolExecutor(max_workers=16) as ex:
                list(ex.map(uno, manca[a:a + 2000]))
            print(f"  {min(a + 2000, len(manca))}/{len(manca)} {time.time() - t0:.0f}s", flush=True)
    manca = [x for x in tutti if not _percorso(*x).exists()]
    print(f"rimasti fuori: {len(manca)} su {len(tutti)}; {[(b, sc.data(g)) for b, g in manca[:12]]}; {time.time() - t0:.0f}s")
    return 0


class Mercato:
    """Le candele a 1 minuto (apertura, massimo, minimo, chiusura) per giorno, NaN dove mancano; il funding per contratto."""

    def __init__(self, chi: dict, tutti: list):
        self.chi = chi
        self.M, self.mancanti = {}, []
        for b, g in tutti:
            f = _percorso(b, g)
            if not f.exists():
                self.mancanti.append((b, g))
                continue
            x = pd.read_csv(f, usecols=["minuto", "open", "high", "low", "close"])
            a = np.full((1440, 4), np.nan)
            i = x["minuto"].to_numpy(np.int64) - g * 1440
            ok = (i >= 0) & (i < 1440)
            a[i[ok]] = x[["open", "high", "low", "close"]].to_numpy(float)[ok]
            self.M[(b, g)] = a
        self.vuoto = np.full((1440, 4), np.nan)
        self.F = {}

    def finestra(self, s: str, e: int, n: int) -> np.ndarray:
        """Minuti [e, e+n] (n+1 righe) del contratto s; NaN fuori dal contratto, dal periodo o senza file."""
        k = self.chi.get(s)
        base = k["base"] if k else s
        g0, g1 = e // 1440, (e + n) // 1440
        w = np.concatenate([self.M.get((base, g), self.vuoto) if g <= FINE else self.vuoto for g in range(g0, g1 + 1)])
        w = w[e - g0 * 1440: e - g0 * 1440 + n + 1]
        if k and k["al"] is not None and e + n >= k["al"] * 1440:
            w = w.copy()
            w[max(0, k["al"] * 1440 - e):] = np.nan
        if k and k["dal"] is not None and e < k["dal"] * 1440:
            w = w.copy()
            w[:k["dal"] * 1440 - e] = np.nan
        return w

    def funding(self, s: str) -> tuple:
        if s not in self.F:
            k = self.chi.get(s) or {"base": s, "dal": None, "al": None}
            f = sc._regolamenti(k["base"], False)[0]
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            ok = m < (vault.GIORNO_FINE + 1) * 1440
            if k["dal"] is not None:
                ok &= m >= k["dal"] * 1440
            if k["al"] is not None:
                ok &= m < k["al"] * 1440
            o = np.argsort(m[ok], kind="stable")
            self.F[s] = (m[ok][o], f["tasso"].to_numpy(float)[ok][o])
        return self.F[s]


def prezzo_a(w: np.ndarray, i: int) -> float:
    """Apertura del minuto i della finestra; se manca, l'ultima chiusura prima."""
    if np.isfinite(w[i, 0]):
        return float(w[i, 0])
    c = w[:i, 3]
    c = c[np.isfinite(c)]
    return float(c[-1])


def operazione(m: Mercato, s: str, e: int, d: int, durata: int = DURATA, protezione: bool = True) -> dict | None:
    """Direzione d (+1 compra, -1 vende), entrata all'apertura del minuto e. None se manca il minuto d'entrata."""
    w = m.finestra(s, e, durata)
    p0 = w[0, 0]
    if not (np.isfinite(p0) and p0 > 0):
        return None
    motivo, i = "tempo", None
    if protezione:
        estremo = w[:durata, 2] if d > 0 else w[:durata, 1]
        tocca = np.flatnonzero(estremo <= p0 * (1 - PROTEZIONE)) if d > 0 else np.flatnonzero(estremo >= p0 * (1 + PROTEZIONE))
        if len(tocca):
            i, motivo = int(tocca[0]), "protezione"
            px = p0 * (1 - d * PROTEZIONE) * (1 - d * OLTRE)
    if i is None:
        if np.isfinite(w[durata, 0]):
            i, px = durata, float(w[durata, 0])
        else:
            i = int(np.flatnonzero(np.isfinite(w[:durata, 3]))[-1])
            px, motivo = float(w[i, 3]), "dati finiti"
    mf, tf = m.funding(s)
    a, b = np.searchsorted(mf, e, "right"), np.searchsorted(mf, e + i, "right")
    pag = [(int(mf[q]) - e, d * tf[q] * prezzo_a(w, int(mf[q]) - e) / p0) for q in range(a, b)]   # costo (negativo = incasso)
    return {"s": s, "e": e, "x": e + i, "d": d, "p0": float(p0), "px": float(px), "motivo": motivo,
            "lordo": float(d * (px / p0 - 1)), "funding": float(sum(v for _, v in pag)), "pag": pag, "rapporto": float(px / p0)}


def netto(op: dict, scarto: float) -> tuple:
    """(netto, costo d'entrata, costo d'uscita) con commissione e scarto per lato."""
    c = TAKER + scarto
    return op["lordo"] - c - c * op["rapporto"] - op["funding"], c, c * op["rapporto"]


def scegli(m: Mercato, p: dict, col: str, d: int, tetto: int) -> tuple:
    """Le operazioni di un gruppo: in ordine di ora e alfabeto, una per moneta fino all'uscita vera, al massimo ``tetto``."""
    libero, aperte, presi, conta = {}, [], [], Counter()
    for r in p["d"][p["d"][col]].itertuples():
        e = 60 * (r.t + 1) + RITARDO
        if e < libero.get(r.s, 0):
            conta["moneta già aperta"] += 1
            continue
        aperte = [u for u in aperte if u > e]
        if tetto and len(aperte) >= tetto:
            conta["20 già aperte"] += 1
            continue
        op = operazione(m, r.s, e, d)
        if op is None:
            conta["senza il minuto d'entrata"] += 1
            continue
        aperte.append(op["x"])
        libero[r.s] = op["x"]
        op["netto"], op["ci"], op["cu"] = netto(op, p["chi"][r.s]["scarto"])
        op.update({"t": r.t, "g": e // 1440, "salita_ora": None, "chiusura": r.chiusura, "oi": r.oi_fine / r.oi_inizio - 1})
        presi.append(op)
    return presi, dict(conta)


# --- il conto ora per ora ---------------------------------------------------------------------------------------------------

def conto(m: Mercato, lista: list) -> dict:
    """Ogni posizione vale il 5% del capitale realizzato all'entrata; valutazione a ogni ora con le chiusure a 1 minuto.
    ``lista``: operazioni con netto, ci, cu (in frazione del valore della posizione). Solo entrate dal 6 dicembre 2021."""
    m0 = INIZIO_SERIE * 1440
    H = np.arange(m0 + 60, MIN_FINE + 60, 60)          # fine di ogni ora
    realizzato, aperto = np.zeros(len(H) + 1), np.zeros(len(H))
    R, coda, massimo = 1.0, [], 0
    for n, op in enumerate(sorted((o for o in lista if o["e"] >= m0), key=lambda o: (o["e"], o["s"]))):
        while coda and coda[0][0] <= op["e"]:
            R += heapq.heappop(coda)[2]
        v = PESO * R
        heapq.heappush(coda, (op["x"], n, v * op["netto"]))
        massimo = max(massimo, len(coda))
        w = m.finestra(op["s"], op["e"], op["x"] - op["e"])
        c = pd.Series(w[:, 3]).ffill().to_numpy()
        a = int(np.searchsorted(H, op["e"], "right"))
        b = int(np.searchsorted(H, op["x"], "right"))      # prima fine d'ora dopo l'uscita
        for q in range(a, b):
            k = int(H[q]) - op["e"]
            fund = sum(val for dm, val in op["pag"] if dm <= k)
            aperto[q] += v * (op["d"] * (c[k - 1] / op["p0"] - 1) - op["ci"] - fund)
        realizzato[b] += v * op["netto"]
    E = 1.0 + np.cumsum(realizzato[:len(H)]) + aperto
    Eg = E[23::24]
    r = Eg / np.concatenate([[1.0], Eg[:-1]]) - 1
    r = pd.Series(r, index=np.arange(INIZIO_SERIE, FINE + 1))
    Hv = np.concatenate([[1.0], E])
    return {"r": r, "E": Eg, "w": ((1 + r).groupby(ast._lunedi(r.index)).prod() - 1).reindex(LUNEDI),
            "discesa_oraria": float((Hv / np.maximum.accumulate(Hv) - 1).min()), "massimo_aperte": massimo}


def riassunto_conto(c: dict) -> dict:
    w = c["w"]
    return {"composto": comp(c["r"]), "sharpe_52": sharpe(w), "discesa_oraria": c["discesa_oraria"]}


# --- controlli ---------------------------------------------------------------------------------------------------------------

def motivo(m: Mercato, sig: list, ctr: list, d: int) -> dict:
    """Differenza della variazione pura del prezzo a 4 ore (segno del compratore) fra prova e controllo."""
    def prepara_g(lista):
        v = np.array([operazione(m, o["s"], o["e"], 1, protezione=False)["lordo"] for o in lista])
        a = np.array([anno(o["g"]) for o in lista])
        w = (np.array([o["g"] for o in lista]) - LUNEDI_M[0]) // 7
        S, N = np.zeros((4, len(LUNEDI_M))), np.zeros((4, len(LUNEDI_M)))
        np.add.at(S, (a - 2021, w), v)
        np.add.at(N, (a - 2021, w), 1)
        return v, a, S, N

    vs, as_, Ss, Ns = prepara_g(sig)
    vc, ac, Sc, Nc = prepara_g(ctr)
    anni = sorted(set(as_) & set(ac))
    diff = {int(a): float(vs[as_ == a].mean() - vc[ac == a].mean()) for a in anni}
    pesata = float(sum((as_ == a).sum() * diff[int(a)] for a in anni) / sum((as_ == a).sum() for a in anni))
    rng = np.random.default_rng(SEME)
    b1, b2 = [], []
    for _ in range(GIRI):
        k = rng.integers(0, len(LUNEDI_M), len(LUNEDI_M))
        sS, nS, sC, nC = Ss[:, k].sum(1), Ns[:, k].sum(1), Sc[:, k].sum(1), Nc[:, k].sum(1)
        b1.append(sS.sum() / nS.sum() - sC.sum() / nC.sum())
        ok = (nS > 0) & (nC > 0)
        b2.append(float((nS[ok] * (sS[ok] / nS[ok] - sC[ok] / nC[ok])).sum() / nS[ok].sum()))
    ic = lambda b: [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
    ip = ic(b2)
    return {"media_prova": float(vs.mean()), "n_prova": len(vs), "media_controllo": float(vc.mean()), "n_controllo": len(vc),
            "semplice": float(vs.mean() - vc.mean()), "ic95_semplice": ic(b1), "pesata_per_anno": pesata, "ic95_pesata": ip,
            "per_anno": {int(a): {"prova": float(vs[as_ == a].mean()), "n_prova": int((as_ == a).sum()),
                                  "controllo": float(vc[ac == a].mean()), "n_controllo": int((ac == a).sum()), "differenza": diff[int(a)]}
                         for a in anni},
            "passa": bool(ip[0] > 0) if d > 0 else bool(ip[1] < 0)}


def a_caso(m: Mercato, p: dict, lista: list, d: int) -> dict:
    cache = {}
    universo = {s: k["giorni"] for s, k in p["chi"].items()}

    def val(s, u):
        if (s, u) not in cache:
            op = operazione(m, s, 60 * (u + 1) + RITARDO, d)
            cache[(s, u)] = np.nan if op is None else netto(op, p["chi"][s]["scarto"])[0]
        return cache[(s, u)]

    somme, veri, ammessi = np.zeros(ESTRAZIONI), [], []
    for o in lista:
        s, t = o["s"], o["t"]
        giorno = t // 24
        ore = list(range(t + 1, giorno * 24 + 24))
        for g in giorni_del_mese(sc.data(giorno)[:7]):
            if g != giorno and g in universo[s]:
                ore.extend(range(g * 24, g * 24 + 24))
        x = np.array([val(s, u) for u in ore if DA * 24 <= u <= T_MAX])
        x = x[np.isfinite(x)]
        if not len(x):
            continue
        rng = np.random.default_rng([SEME, t, p["chi"][s]["n"]])      # stesse estrazioni per le due varianti
        somme += x[rng.integers(0, len(x), ESTRAZIONI)]
        veri.append(o["netto"])
        ammessi.append(len(x))
    medie = somme / len(veri)
    vero = float(np.mean(veri))
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95)),
            "operazioni_confrontate": len(veri), "senza_ore_ammesse": len(lista) - len(veri), "ore_ammesse_mediane": float(np.median(ammessi))}


def per_anno_ops(lista: list) -> dict:
    out = {}
    for a in sorted({anno(o["g"]) for o in lista}):
        x = [o for o in lista if anno(o["g"]) == a]
        out[a] = {"operazioni": len(x), "giorni": len({o["g"] for o in x}), "monete": len({o["s"] for o in x}),
                  "lorda": float(np.mean([o["lordo"] for o in x])), "netta": float(np.mean([o["netto"] for o in x])),
                  "funding": float(np.mean([o["funding"] for o in x])),
                  "protezione": sum(o["motivo"] == "protezione" for o in x)}
    return out


def medie(lista: list) -> dict:
    return {"operazioni": len(lista), "media_lorda": float(np.mean([o["lordo"] for o in lista])),
            "media_netta": float(np.mean([o["netto"] for o in lista])), "vinte": float(np.mean([o["netto"] > 0 for o in lista])),
            "media_funding": float(np.mean([o["funding"] for o in lista])),
            "media_spese": float(np.mean([o["ci"] + o["cu"] for o in lista]))}


def con_btc(m: Mercato, p: dict, lista: list) -> list:
    """La stessa operazione con la posizione opposta in Bitcoin, stessi minuti e stesso valore (senza protezione propria)."""
    out = []
    sb = float(sc.m5.scarto("BTCUSDT"))
    for o in lista:
        b = operazione(m, "BTCUSDT", o["e"], -o["d"], durata=DURATA, protezione=False)
        if b is None:
            continue
        if o["x"] - o["e"] < DURATA:                       # uscita anticipata: anche il Bitcoin chiude a quel minuto
            b = operazione(m, "BTCUSDT", o["e"], -o["d"], durata=max(1, o["x"] - o["e"]), protezione=False)
        n, ci, cu = netto(b, sb)
        out.append(o | {"lordo": o["lordo"] + b["lordo"], "netto": o["netto"] + n, "funding": o["funding"] + b["funding"],
                        "ci": o["ci"] + ci, "cu": o["cu"] + cu})
    return out


# --- il calcolo ---------------------------------------------------------------------------------------------------------------

def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    p = prepara()
    tutti = file_necessari(p)
    m = Mercato(p["chi"], tutti)
    print(f"dati pronti {time.time() - t_in:.0f}s; file mancanti {len(m.mancanti)}", file=sys.stderr, flush=True)
    basi = {"F5": base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz").reindex(LUNEDI_C),
            "F5T": base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz").reindex(LUNEDI_C)}
    q = quota(p["pan"], pd.Index(LUNEDI_C), False)
    jb, t0 = p["ps"]["simboli"].index("BTCUSDT"), int(p["pan"]["t0"])
    btc = pd.Series([p["pan"]["open"][x + 7 - t0, jb] / p["pan"]["open"][x - t0, jb] - 1 for x in LUNEDI], index=LUNEDI)

    scelte, saltate, cancello = {}, {}, {}
    for v, d in VARIANTI.items():
        sig, sal = scegli(m, p, "prova", d, MASSIMO)
        scelte[v], saltate[v] = sig, sal
        pa = Counter(anno(o["g"]) for o in sig)
        cancello[v] = bool(len(sig) >= 300 and len({o["g"] for o in sig}) >= 100 and all(pa.get(a, 0) >= 40 for a in ANNI))
    ris, serie, conti = {}, {}, {}
    for v, d in VARIANTI.items():
        sig = scelte[v]
        ctr, sal_c = scegli(m, p, "controllo", d, 0)
        c = conto(m, sig)
        conti[v] = c
        vault.controlla_serie(c["r"])
        vault.controlla_serie(c["w"], "settimane")
        pd.DataFrame({"giorno": c["r"].index, "rendimento": c["r"].to_numpy(), "capitale_fine_giorno": c["E"]}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        serie[f"299 {v}"] = c["w"]
        for nome, lista in ((v, sig), (f"controllo_{v}", ctr)):
            pd.DataFrame([{"data": sc.data(o["g"]), "moneta": o["s"], "ora_segnale": o["t"] % 24, "minuto_entrata": o["e"], "minuto_uscita": o["x"],
                           "uscita": o["motivo"], "variazione_posizioni": o["oi"], "prezzo_entrata": o["p0"], "prezzo_uscita": o["px"],
                           "lordo": o["lordo"], "spese": o["ci"] + o["cu"], "funding": o["funding"], "netto": o["netto"]}
                          for o in lista]).to_csv(RIS / f"elenco_eventi_{nome}.csv", index=False)
        # sensibilità, senza i 5 giorni migliori, altre uscite, Bitcoin opposto
        sens = []
        for o in sig:
            n, ci, cu = netto(o, SCARTO_SENS)
            sens.append(o | {"netto": n, "ci": ci, "cu": cu})
        per_g = Counter()
        for o in sig:
            per_g[o["g"]] += o["netto"]
        migliori = {g for g, _ in sorted(per_g.items(), key=lambda x: -x[1])[:5]}
        resto = [o for o in sig if o["g"] not in migliori]
        altre = {}
        for h in (60, 1440):
            x = []
            for o in sig:
                if o["e"] + h >= MIN_FINE:
                    continue
                y = operazione(m, o["s"], o["e"], d, durata=h)
                n, ci, cu = netto(y, p["chi"][o["s"]]["scarto"])
                x.append(y | {"netto": n, "ci": ci, "cu": cu})
            altre[f"{h // 60} ore"] = medie(x)
        cop = con_btc(m, p, sig)
        w = c["w"]
        su, giu = btc > 0.05, btc < -0.05
        vicini = [abs(float(m.finestra(o["s"], 60 * (o["t"] + 1), 0)[0, 0]) / o["chiusura"] - 1) for o in sig]
        ris[v] = {
            "cancello0": cancello[v], "giorni": len({o["g"] for o in sig}), "monete": len({o["s"] for o in sig}),
            "saltate": saltate[v], "saltate_controllo": sal_c, **medie(sig), "per_anno": per_anno_ops(sig),
            "uscite": dict(Counter(o["motivo"] for o in sig)), "prima_del_6_dicembre_2021": sum(o["e"] < INIZIO_SERIE * 1440 for o in sig),
            "conto": riassunto_conto(c) | {"sharpe_365": float(c["r"].mean() / c["r"].std(ddof=1) * np.sqrt(365)),
                                           "discesa_giornaliera": disc(c["r"]), "discesa_settimanale": disc(w), "massimo_aperte": c["massimo_aperte"],
                                           "per_anno_composto": ast.per_anno_composto(w), "per_anno_somma": ast.per_anno(w)},
            "scarto_010": medie(sens) | riassunto_conto(conto(m, sens)),
            "senza_5_giorni_migliori": {"giorni": [sc.data(g) for g in sorted(migliori)]} | medie(resto) | riassunto_conto(conto(m, resto)),
            "altre_uscite": altre, "con_bitcoin_opposto": medie(cop) | riassunto_conto(conto(m, cop)),
            "btc_su": {"settimane": int(su.sum()), "media": float(w[su].mean()), "composto": comp(w[su])},
            "btc_giu": {"settimane": int(giu.sum()), "media": float(w[giu].mean()), "composto": comp(w[giu])},
            "correlazioni": {"Bitcoin": float(np.corrcoef(w, btc)[0, 1])} | {nb: float(np.corrcoef(w.reindex(LUNEDI_C), b)[0, 1]) for nb, b in basi.items()},
            "scarto_apertura_oltre_2_per_cento": int(sum(x > 0.02 for x in vicini if np.isfinite(x))),
            "motivo_economico": motivo(m, sig, ctr, d),
            "caso": a_caso(m, p, sig, d),
            "compagne": {nb: compagna(w.reindex(LUNEDI_C), b, q) for nb, b in basi.items()},
        }
        print(f"[{v}] {time.time() - t_in:.0f}s", file=sys.stderr, flush=True)
    anni_int = {n: {"per_anno": {a: x for a, x in ast.per_anno(s).items() if int(a) in ANNI}} for n, s in serie.items()}
    ex = ast.esame(serie, anni_int)
    for v in VARIANTI:
        cand = ex["candidate"][f"299 {v}"]
        e = cand["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo") if k in e}
        ris[v]["esame"]["misure"] = cand["misure"]
        ris[v]["esame"]["non_ufficiale_regola_prima"] = cand["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        ris[v]["esame"]["famiglia"] = cand["gruppo"]
    basi_info = {nb: {"composto": comp(b), "sharpe_52": sharpe(b), "discesa": disc(b)} for nb, b in basi.items()}
    for v in VARIANTI:
        x = ris[v]
        controlli = x["motivo_economico"]["passa"] and x["caso"]["passa"]
        sola = x["esame"]["esito"] == "PROMETTENTE" and controlli
        comp_si = [nb for nb, r in x["compagne"].items() if r["passa_scelta"] and controlli]
        x["verdetto"] = ("inconcludente (cancello 0)" if not x["cancello0"] else "PROMETTENTE" if sola else
                         f"compagna di {' e '.join(comp_si)}" if comp_si else "non passa")
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=_js))
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "conteggi": p["info"], "file_a_1_minuto": len(tutti),
                                                    "file_mancanti": [(b, sc.data(g)) for b, g in m.mancanti], "basi": basi_info, "varianti": ris},
                                                   indent=1, default=_js))
    for v in VARIANTI:
        x = ris[v]
        misure = {"composto": x["conto"]["composto"], "sharpe_52": x["conto"]["sharpe_52"], "discesa_oraria": x["conto"]["discesa_oraria"],
                  "media_netta": x["media_netta"], "media_lorda": x["media_lorda"], "giorni": x["giorni"], "probabilita": x["esame"]["probabilita"],
                  "t": x["esame"]["t"], "caso_percentile": x["caso"]["percentile_del_vero"],
                  "motivo_pesata_per_anno": x["motivo_economico"]["pesata_per_anno"], "motivo_ic95": x["motivo_economico"]["ic95_pesata"]}
        prove.registra(ID, v, {"variante": v, "salita": SALITA - 1, "calo_posizioni": 1 - CALO_OI, "tenuta_minuti": DURATA, "protezione": PROTEZIONE,
                               "peso": PESO, "massimo_posizioni": MASSIMO, "periodo": "2021-12-01..2024-12-29"},
                       SCALA, x["operazioni"], json.loads(json.dumps(misure, default=_js)), x["verdetto"],
                       note="commit = regole chiuse; codice della prova non ancora committato", seme=SEME, commit=cm)
        print(f"{v}: op {x['operazioni']} netta {100 * x['media_netta']:+.3f}% comp {100 * x['conto']['composto']:+.1f}% sh {x['conto']['sharpe_52']:.2f} "
              f"disc {100 * x['conto']['discesa_oraria']:.1f}% esame {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f} "
              f"motivo {100 * x['motivo_economico']['pesata_per_anno']:+.2f}% {[round(100 * z, 2) for z in x['motivo_economico']['ic95_pesata']]} "
              f"caso {x['caso']['percentile_del_vero']:.1f} -> {x['verdetto']}")
    print(f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    if "--scarica" in sys.argv:
        sys.exit(scarica())
    try:
        sys.exit(main())
    except Exception:
        for v in VARIANTI:
            prove.registra(ID, v, {"variante": v}, SCALA, 0, {}, "errore",
                           note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
