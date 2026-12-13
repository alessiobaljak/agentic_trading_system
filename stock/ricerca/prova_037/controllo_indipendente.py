"""Prova 37: controllo indipendente. Sceglie a caso (seme 37) 400 operazioni di risultati/operazioni.csv.gz e le rifà a mano, con pandas e cicli semplici
(senza usare motore.py): intervallo d'apertura con resample a 5 minuti, primo segnale, prezzo pagato, uscita minuto per minuto. Confronta prezzo pagato,
minuto e prezzo d'uscita, esito. Lancio dalla radice:  python3 -m stock.ricerca.prova_037.controllo_indipendente  (scrive risultati/controllo_indipendente.txt)"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.prova_037.prova import QUI, RIS
from stock.ricerca.prova_037.scarica import f_min, f_p19


def minuti(giorno, simbolo):
    for f in (f_p19(giorno), f_min(giorno)):
        if f.exists():
            z = np.load(f)
            s = z["simboli"].tolist()
            if simbolo in s:
                b = z["barre"][s.index(simbolo)].astype(float)
                return pd.DataFrame(b[:, :5], columns=["o", "h", "l", "c", "v"],
                                    index=pd.date_range("2000-01-01 09:30", periods=390, freq="min"))
    raise KeyError((giorno, simbolo))


def rifai(df: pd.DataFrame, v: str, riga) -> dict:
    d5 = df.dropna(subset=["c"]).resample("5min").agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna()
    t0 = pd.Timestamp("2000-01-01 09:30")
    orr = d5[(d5.index >= t0) & (d5.index < t0 + pd.Timedelta(minutes=15))]
    oh, ol = orr["h"].max(), orr["l"].min()
    vm = orr["v"].mean()
    cand = d5[(d5.index >= t0 + pd.Timedelta(minutes=15))]
    for ts, b in cand.iterrows():
        fine = ts + pd.Timedelta(minutes=5)
        if fine > t0 + pd.Timedelta(minutes=360):      # la barra deve chiudere entro le 15:30
            break
        if b["c"] > oh and (v != "2_con_volume" or b["v"] >= 1.5 * vm):
            segnale = ts
            break
    else:
        return {"errore": "nessun segnale"}
    assert int((segnale - t0).total_seconds() // 300) == riga["slot"], ("slot", segnale, riga["slot"])
    f = segnale + pd.Timedelta(minutes=5)
    m = df.loc[f:].dropna(subset=["o"])
    pi = m.iloc[0]["o"]
    stop, target = riga["stop"], riga["target"]
    for ts, b in m.loc[:pd.Timestamp("2000-01-01 15:54")].iterrows():
        if b["o"] <= stop + 1e-9:
            return {"prezzo_in": pi, "prezzo_out": b["o"], "minuto_out": int((ts - t0).total_seconds() // 60), "esito": "stop"}
        if b["l"] <= stop + 1e-9:
            return {"prezzo_in": pi, "prezzo_out": stop, "minuto_out": int((ts - t0).total_seconds() // 60), "esito": "stop"}
        if b["h"] >= target - 1e-9:
            return {"prezzo_in": pi, "prezzo_out": max(target, b["o"]), "minuto_out": int((ts - t0).total_seconds() // 60), "esito": "obiettivo"}
    fine = df.loc[pd.Timestamp("2000-01-01 15:55"):].dropna(subset=["o"])
    ts = fine.index[0] if len(fine) else None
    return {"prezzo_in": pi, "prezzo_out": fine.iloc[0]["o"] if len(fine) else float("nan"), "minuto_out": int((ts - t0).total_seconds() // 60), "esito": "nessuno"}


def main():
    op = pd.read_csv(RIS / "operazioni.csv.gz")
    rng = np.random.default_rng(37)
    sc = op.iloc[rng.choice(len(op), 400, replace=False)]
    sc = sc[sc["data"].map(lambda d: d not in set())]
    diff, ok, saltate = [], 0, 0
    for _, r in sc.iterrows():
        g = pd.Timestamp(r["data"])
        try:
            df = minuti(g, r["simbolo"])
        except KeyError:
            saltate += 1
            continue
        if df.loc["2000-01-01 13:05":"2000-01-01 15:50", "c"].notna().sum() < 10:   # mezza giornata: lo si salta (uscita diversa)
            saltate += 1
            continue
        x = rifai(df, r["variante"], r)
        e = (abs(x.get("prezzo_in", np.nan) - r["prezzo_in"]) < 1e-3 and abs(x.get("prezzo_out", np.nan) - r["prezzo_out"]) < 1e-3
             and x.get("minuto_out") == r["minuto_out"] and x.get("esito") == r["esito"])
        if e:
            ok += 1
        else:
            diff.append((r["variante"], r["data"], r["simbolo"], x, r[["prezzo_in", "prezzo_out", "minuto_out", "esito"]].to_dict()))
    testo = f"operazioni controllate {ok + len(diff)} (saltate {saltate}), uguali {ok}, differenze {len(diff)}\n" + "\n".join(map(str, diff[:10]))
    (RIS / "controllo_indipendente.txt").write_text(testo, encoding="utf-8")
    print(testo[:1500])


if __name__ == "__main__":
    main()
