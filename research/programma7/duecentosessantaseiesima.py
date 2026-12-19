"""Prova 266 (DUECENTOSESSANTASEIESIMA.md, regole 68ffaa0): N3 (prova 30) sulle monete nuove di Bybit, candele giornaliere, funding vero di Bybit.
Solo i file Bybit 2020-2024 (periodo chiuso intatto). Uso: python3 -m research.programma7.duecentosessantaseiesima
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import annunci as an
from research.programma6 import seconda as sc
from research.programma6 import ventunesima as vu
from research.programma6.esclusi import ESCLUSI
from research.programma6.trentesima import STABILI, esame as esame30
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantaseiesima"
BYBIT = QUI.parent.parent / "ops" / "results" / "bybit"
ID = "duecentosessantaseiesima"
SEME = 2026                      # seme del bootstrap (come la prova 30)
ANNI = (2020, 2021, 2022, 2023, 2024)
ETA, GIORNI, STOP, SCARTO_STOP = 7, 30, 0.30, 0.01
TAKER_BYBIT = 0.00055
COSTO_MONETA, COSTO_BTC = 2 * (TAKER_BYBIT + 0.0010), 2 * (TAKER_BYBIT + 0.0001)
DA, A = sc.giorno(2021, 1, 1), sc.giorno(2024, 11, 30)
NON_MONETE = ("ETHBTCUSDT",)    # contratto su un rapporto fra due monete, non una moneta (trovato guardando i nomi, prima di leggere i risultati dell'elenco corretto)
ULTIMO = vault.GIORNO_FINE       # 31 dicembre 2024


def carica():
    c = pd.concat([pd.read_csv(BYBIT / f"candele_{a}.csv.gz") for a in ANNI], ignore_index=True)
    c["g"] = (c["ts"] // 86400000).astype(np.int64)
    c = c[c["g"] <= ULTIMO].drop_duplicates(["simbolo", "g"], keep="last")
    f = pd.concat([pd.read_csv(BYBIT / f"funding_{a}.csv.gz") for a in ANNI], ignore_index=True)
    f = f[f["ts"] > 0]
    f["g"] = (f["ts"] // 86400000).astype(np.int64)
    f = f[f["g"] <= ULTIMO].groupby(["simbolo", "g"])["tasso"].sum()
    return c, f


def candidati(c: pd.DataFrame, pan: dict) -> list:
    ok = np.isfinite(pan["close"])
    primo_b = np.where(ok.any(axis=0), ok.argmax(axis=0) + pan["t0"], 10 ** 9)
    primi = c.groupby("simbolo")["g"].min()
    out = []
    for s, g0 in primi.items():
        if not (DA <= g0 <= A) or s == "BTCUSDT" or not s.endswith("USDT"):
            continue
        sigla = s[:-4]
        if s in ESCLUSI or s in NON_MONETE or sigla in STABILI or not re.fullmatch(r"[A-Z0-9]+", sigla) or not re.search(r"[A-Z]", sigla):
            continue
        p = an.perpetuo(sigla, pan["simboli"]) or an.perpetuo(re.sub(r"^\d+", "", sigla), pan["simboli"])
        if p and primo_b[pan["simboli"].index(p)] <= g0 + ETA:
            continue
        out.append((s, int(g0)))
    return sorted(out, key=lambda x: x[1])


def evento(cd: pd.DataFrame, cb: pd.DataFrame, f: pd.Series, fb: pd.Series, e: int, protezione: bool):
    """Short la moneta e long il Bitcoin all'apertura del giorno e. Restituisce (r, fermata, giorni, incrementi per giorno) o None."""
    if e not in cd.index or e not in cb.index:
        return None
    p0, b0 = cd.loc[e, "apertura"], cb.loc[e, "apertura"]
    fine = min(e + GIORNI - 1, ULTIMO)
    g = [d for d in range(e, fine + 1) if d in cd.index]
    if not g:
        return None
    stop = None
    if protezione:
        for d in g:
            if cd.loc[d, "massimo"] >= p0 * (1 + STOP):
                stop = d
                break
    gu = stop if stop is not None else g[-1]
    cum_f, cum_prev, inc, ultimo_b = 0.0, 0.0, {}, b0
    for d in range(e, gu + 1):
        if d in cb.index:
            ultimo_b = cb.loc[d, "chiusura"]
        if d in cd.index:
            pc = p0 * (1 + STOP) * (1 + SCARTO_STOP) if d == stop else cd.loc[d, "chiusura"]
            ultimo_p = pc
        cum_f += (f.get(d, 0.0) if f is not None else 0.0) - (fb.get(d, 0.0) if fb is not None else 0.0)
        cum = (ultimo_b / b0 - 1) - (ultimo_p / p0 - 1) + cum_f
        inc[d] = cum - cum_prev
        cum_prev = cum
    r = cum_prev - COSTO_MONETA - COSTO_BTC
    return {"r": float(r), "fermata": stop is not None, "giorni": gu - e + 1, "inc": inc, "gu": gu,
            "troncato": stop is None and gu < e + GIORNI - 1}


def settimane(evs: list) -> pd.DataFrame:
    """Per settimana (indice = lunedi', giorni dall'epoca): quota uguale per ogni evento aperto nella settimana (1/n), somma dei
    rendimenti giornalieri dell'evento nella settimana; costo meta' all'ingresso e meta' all'uscita. Settimane intere fino al 29 dic 2024."""
    from collections import defaultdict
    mat = defaultdict(list)
    for ev in evs:
        e0, gu = min(ev["inc"]), ev["gu"]
        per = defaultdict(float)
        for d, x in ev["inc"].items():
            per[d - (d - 4) % 7] += x
        c = (COSTO_MONETA + COSTO_BTC) / 2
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
    c, fund = carica()
    cand = candidati(c, pan)
    log(f"[266] {len(cand)} contratti nuovi ammessi")
    gc = {s: g.set_index("g") for s, g in c.groupby("simbolo")}
    fg = {s: g.droplevel(0) for s, g in fund.groupby(level=0)}
    cb, fb = gc["BTCUSDT"], fg.get("BTCUSDT")
    righe, evs = [], {True: [], False: []}
    for s, g0 in cand:
        e = g0 + ETA
        cd = gc[s]
        if (e - 1) not in cd.index or cd.loc[e - 1, "volume"] <= 0 or e > ULTIMO:
            continue
        con, senza = (evento(cd, cb, fg.get(s), fb, e, p) for p in (True, False))
        if not con or not senza:
            continue
        evs[True].append(con)
        evs[False].append(senza)
        righe.append({"data": sc.data(e), "annuncio": int((e + 3) // 7), "simbolo": s, "r": con["r"], "fermata": con["fermata"],
                      "giorni": con["giorni"], "troncato": con["troncato"], "r_senza": senza["r"]})
    df = pd.DataFrame(righe)
    df.to_csv(RIS / "elenco_eventi.csv", index=False)
    out = {"ammessi": len(cand), "con_uscita": esame30(df, "r"), "senza_uscita": esame30(df, "r_senza"),
           "fermate": float(df["fermata"].mean()), "n_fermate": int(df["fermata"].sum()), "troncati": int(df["troncato"].sum())}
    for v, p, col in (("A", True, "r"), ("B", False, "r_senza")):
        w = settimane(evs[p])
        w.to_csv(RIS / f"settimane_{v}.csv.gz")
        x = out["con_uscita" if p else "senza_uscita"]
        x["sharpe_settimane"], x["settimane"] = sharpe(w["netto"]), int(len(w))
        x["costo_medio"] = float(COSTO_MONETA + COSTO_BTC)
        e = x
        prove.registra(ID, v, {"protezione": p, "eta": ETA, "giorni": GIORNI, "stop": STOP, "scarto_stop": SCARTO_STOP,
                               "taker": TAKER_BYBIT}, "giorni (candele giornaliere), eventi", len(df),
                       {"media": e["boot"]["media"], "p": e["boot"]["p"], "mediana": e["mediana"], "vinti": e["vinti"],
                        "sharpe52": e["sharpe_settimane"], "fermate": out["n_fermate"]}, e["esito"],
                       "con l'uscita a +30% (regola)" if p else "senza l'uscita (per capire)", seme=SEME)
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    for k in ("con_uscita", "senza_uscita"):
        x = o[k]
        print(k, x["boot"], x["mediana"], x["vinti"], x["esito"], x["sharpe_settimane"], {a: (v["eventi"], round(v["media"], 4)) for a, v in x["per_anno"].items()})
    print("fermate", o["n_fermate"], o["fermate"], "ammessi", o["ammessi"], "troncati", o["troncati"])
