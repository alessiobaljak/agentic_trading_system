"""Prova 267 (DUECENTOSESSANTASETTESIMA.md, regole 68ffaa0): le monete che arrivano su Binance dopo essere salite su Bybit.
Short su Binance all'apertura del secondo giorno di quotazione, long Bitcoin di Binance, uscita alla chiusura del giorno 7 (A, R >= +50%)
o 14 (B, R >= +25%), protezione a +30% (massimo del giorno, +1% di scarto). Prezzi, funding e costi di Binance; Bybit solo per R.
Solo i file Bybit 2020-2024. Uso: python3 -m research.programma7.duecentosessantasettesima
"""
from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import annunci as an
from research.programma6 import seconda as sc
from research.programma6.esclusi import ESCLUSI
from research.programma6.trentesima import STABILI, esame as esame30
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantasettesima"
BYBIT = QUI.parent.parent / "ops" / "results" / "bybit"
ID = "duecentosessantasettesima"
SEME = 2026
ANNI = (2020, 2021, 2022, 2023, 2024)
STOP, SCARTO_STOP = 0.30, 0.01
TAKER = 0.0005
COSTO_MONETA, COSTO_BTC = 2 * (TAKER + 0.0002), 2 * (TAKER + 0.0001)   # METODO.md: 0,05% a mercato, scarto 0,02% sulle altre, 0,01% su BTC
DA, A = sc.giorno(2021, 1, 1), sc.giorno(2024, 11, 30)
ULTIMO = vault.GIORNO_FINE
ORIZZONTE = {7: 6, 14: 13}       # giorno di uscita (il giorno 1 = prima candela di Binance) -> giorni dopo la prima candela


def carica_bybit() -> pd.DataFrame:
    c = pd.concat([pd.read_csv(BYBIT / f"candele_{a}.csv.gz") for a in ANNI], ignore_index=True)
    c["g"] = (c["ts"] // 86400000).astype(np.int64)
    return c[c["g"] <= ULTIMO].drop_duplicates(["simbolo", "g"], keep="last")


def eventi_candidati(pan: dict, cb: pd.DataFrame) -> list:
    """(simbolo Binance, indice colonna, giorno prima candela Binance, R) per le quotazioni ammesse."""
    ok = np.isfinite(pan["close"])
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0) + pan["t0"], 10 ** 9)
    # abbinamento per simbolo del contratto (come la 266: anche con il prefisso dei multipli)
    by = {s: g.set_index("g")["chiusura"] for s, g in cb.groupby("simbolo")}
    mappa = {}
    for s in by:
        if not s.endswith("USDT"):
            continue
        sigla = s[:-4]
        p = s if s in pan["simboli"] else (an.perpetuo(sigla, pan["simboli"]) or an.perpetuo(re.sub(r"^\d+", "", sigla), pan["simboli"]))
        if p:
            if p not in mappa or by[s].index.min() < by[mappa[p]].index.min():
                mappa[p] = s
    out = []
    for j, s in enumerate(pan["simboli"]):
        b0 = int(primo[j])
        if not (DA <= b0 <= A) or s == "BTCUSDT" or s in ESCLUSI or s in pan["non_monete"] or s == "ETHBTCUSDT":
            continue
        sigla = s[:-4]
        if sigla in STABILI or s not in mappa:
            continue
        sb = by[mappa[s]]
        if sb.index.min() > b0 - 14 or (b0 - 1) not in sb.index:
            continue
        ini = sb.loc[b0 - 15] if (b0 - 15) in sb.index else sb.iloc[0]       # se manca la chiusura di 15 giorni prima: la prima candela
        out.append((s, j, b0, float(sb.loc[b0 - 1] / ini - 1)))
    return out


def evento(pan: dict, j: int, jb: int, b0: int, orizz: int, protezione: bool):
    t0 = pan["t0"]
    e = b0 + 1                                                     # secondo giorno di quotazione
    uscita = b0 + ORIZZONTE[orizz]
    uscita = min(uscita, ULTIMO)
    O, H, C, F = pan["open"], pan["high"], pan["close"], pan["funding"]
    if not np.isfinite(O[e - t0, j]) or not np.isfinite(O[e - t0, jb]):
        return None
    p0, b_0 = float(O[e - t0, j]), float(O[e - t0, jb])
    stop = None
    if protezione:
        for d in range(e, uscita + 1):
            h = H[d - t0, j]
            if np.isfinite(h) and h >= p0 * (1 + STOP):
                stop = d
                break
    gu = stop if stop is not None else uscita
    cum_f = cum_prev = 0.0
    inc = {}
    ult_p, ult_b = p0, b_0
    for d in range(e, gu + 1):
        if np.isfinite(C[d - t0, jb]):
            ult_b = float(C[d - t0, jb])
        if d == stop:
            ult_p = p0 * (1 + STOP) * (1 + SCARTO_STOP)
        elif np.isfinite(C[d - t0, j]):
            ult_p = float(C[d - t0, j])
        cum_f += float(F[d - t0, j]) - float(F[d - t0, jb])
        cum = (ult_b / b_0 - 1) - (ult_p / p0 - 1) + cum_f
        inc[d] = cum - cum_prev
        cum_prev = cum
    r = cum_prev - COSTO_MONETA - COSTO_BTC
    return {"r": float(r), "fermata": stop is not None, "inc": inc, "gu": gu,
            "troncato": stop is None and not np.isfinite(C[gu - t0, j])}


def settimane(evs: list) -> pd.DataFrame:
    mat = defaultdict(list)
    c = (COSTO_MONETA + COSTO_BTC) / 2
    for ev in evs:
        e0, gu = min(ev["inc"]), ev["gu"]
        per = defaultdict(float)
        for d, x in ev["inc"].items():
            per[d - (d - 4) % 7] += x
        per[e0 - (e0 - 4) % 7] -= c
        per[gu - (gu - 4) % 7] -= c
        for w, x in per.items():
            mat[w].append(x)
    primo, ultimo = min(mat), (ULTIMO - 6) - ((ULTIMO - 6) - 4) % 7
    idx = list(range(primo, ultimo + 1, 7))
    s = pd.DataFrame({"netto": [float(np.mean(mat[w])) if w in mat else 0.0 for w in idx],
                      "aperti": [len(mat[w]) if w in mat else 0 for w in idx]}, index=idx)
    vault.controlla_serie(s["netto"], "settimane")
    return s


def sharpe(x: pd.Series) -> float:
    return float(x.mean() / x.std(ddof=1) * math.sqrt(52)) if x.std(ddof=1) > 0 else float("nan")


def esegui(log=print) -> dict:
    RIS.mkdir(exist_ok=True)
    pan = vault.pannello_sviluppo()
    cb = carica_bybit()
    cand = eventi_candidati(pan, cb)
    log(f"[267] {len(cand)} quotazioni di Binance gia' su Bybit da almeno 14 giorni")
    jb = pan["simboli"].index("BTCUSDT")
    righe, evs = [], {7: [], 14: []}
    for s, j, b0, R in cand:
        ev = {o: evento(pan, j, jb, b0, o, True) for o in (7, 14)}
        ev_s = {o: evento(pan, j, jb, b0, o, False) for o in (7, 14)}
        if not all(ev.values()) or not all(ev_s.values()):
            continue
        for o in (7, 14):
            evs[o].append((R, ev[o]))
        righe.append({"data": sc.data(b0 + 1), "annuncio": int((b0 + 4) // 7), "simbolo": s, "R": R,
                      "r7": ev[7]["r"], "fermata7": ev[7]["fermata"], "r14": ev[14]["r"], "fermata14": ev[14]["fermata"],
                      "r7_senza": ev_s[7]["r"], "r14_senza": ev_s[14]["r"], "troncato": ev[14]["troncato"]})
    df = pd.DataFrame(righe)
    df.to_csv(RIS / "elenco_quotazioni.csv", index=False)
    log(f"[267] {len(df)} eventi con i dati completi")
    gruppi = {"A": (7, lambda R: R >= 0.50), "B": (14, lambda R: R >= 0.25),
              "C7_tutti": (7, lambda R: True), "C14_tutti": (14, lambda R: True),
              "C7_bassa": (7, lambda R: R < 0.25), "C14_bassa": (14, lambda R: R < 0.25)}
    out = {"eventi_totali": int(len(df))}
    for v, (o, cond) in gruppi.items():
        m = df["R"].map(cond).to_numpy()
        sub = df[m]
        col = f"r{o}"
        if len(sub) < 3:
            out[v] = {"eventi": int(len(sub)), "esito": "troppo pochi eventi"}
            prove.registra(ID, v, {"orizzonte": o}, "giorni, eventi", len(sub), {}, "troppo pochi eventi", "", seme=SEME)
            continue
        x = esame30(sub, col)
        x["fermate"] = int(sub[f"fermata{o}"].sum())
        x["costo_medio"] = float(COSTO_MONETA + COSTO_BTC)
        sel = [ev for (R, ev), k in zip(evs[o], np.ones(len(evs[o]))) if cond(R)]
        if v in ("A", "B"):
            w = settimane(sel)
            w.to_csv(RIS / f"settimane_{v}.csv.gz")
            x["sharpe_settimane"], x["settimane"] = sharpe(w["netto"]), int(len(w))
        out[v] = x
        prove.registra(ID, v, {"orizzonte": o, "soglia_R": {"A": 0.5, "B": 0.25}.get(v, v), "stop": STOP, "scarto_stop": SCARTO_STOP,
                               "taker": TAKER}, "giorni (candele giornaliere), eventi", len(sub),
                       {"media": x["boot"]["media"], "p": x["boot"]["p"], "mediana": x["mediana"], "vinti": x["vinti"],
                        "sharpe52": x.get("sharpe_settimane"), "fermate": x["fermate"]}, x["esito"],
                       "regola" if v in ("A", "B") else "controllo", seme=SEME)
    for v, c in (("A", "C7_tutti"), ("A", "C7_bassa"), ("B", "C14_tutti"), ("B", "C14_bassa")):
        if "boot" in out[v] and "boot" in out[c]:
            out[f"diff_{v}_{c}"] = out[v]["boot"]["media"] - out[c]["boot"]["media"]
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    for v in ("A", "B", "C7_tutti", "C14_tutti", "C7_bassa", "C14_bassa"):
        x = o[v]
        if "boot" not in x:
            print(v, x)
            continue
        print(v, x["boot"]["eventi"], round(x["boot"]["media"], 4), round(x["boot"]["p"], 4), round(x["mediana"], 4), round(x["vinti"], 3),
              x["fermate"], {a: (g["eventi"], round(g["media"], 3)) for a, g in x["per_anno"].items()}, x["esito"], x.get("sharpe_settimane"))
    print({k: round(v, 4) for k, v in o.items() if k.startswith("diff")})
