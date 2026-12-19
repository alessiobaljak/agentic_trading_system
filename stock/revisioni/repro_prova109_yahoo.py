"""Revisione della prova 109: confronto delle barre di Alpaca con Yahoo (seconda fonte) sugli eventi tenuti dalla V3.

Legge le tabelle scritte da `repro_prova109.py` (`repro_prova109_<periodo>_eventi.csv`: prezzo aggiustato all'entrata, all'uscita e al
picco secondo Alpaca), scarica da Yahoo la chiusura aggiustata per i raggruppamenti (campo «close» del grafico, senza dividendi) dello
stesso simbolo e confronta i rapporti uscita/entrata e picco/entrata (i rapporti non dipendono dagli aggiustamenti fatti dopo).
Simboli che Yahoo non ha più (ritirati o cambiati) restano «non verificabili»; per due cambi di nome noti si prova il simbolo nuovo.
Lancio: python3 -m stock.revisioni.repro_prova109_yahoo   (circa 3 minuti; a schermo al massimo 20 righe)
"""
from __future__ import annotations

import json, math, time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
NUOVO_NOME = {"ETRM": "RSLS", "EYEN": "HYPD"}
AGENTE = {"User-Agent": "Mozilla/5.0"}


def yahoo(sim, da, a):
    p1 = int(pd.Timestamp(da).tz_localize("UTC").timestamp()); p2 = int(pd.Timestamp(a).tz_localize("UTC").timestamp())
    for k in range(4):
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sim}", params=dict(period1=p1, period2=p2, interval="1d"),
                         headers=AGENTE, timeout=60)
        if r.status_code == 429:
            time.sleep(10 * (k + 1)); continue
        if r.status_code != 200:
            return None, None
        j = r.json()["chart"]["result"][0]
        ts = j.get("timestamp") or []
        c = j["indicators"]["quote"][0].get("close") or []
        idx = pd.to_datetime(ts, unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
        return pd.Series(c, index=idx, dtype=float).dropna(), j["meta"].get("instrumentType")
    return None, None


def scegli(periodo):
    t = pd.read_csv(QUI / f"repro_prova109_{periodo}_eventi.csv", parse_dates=["D", "entrata", "uscita", "giorno_picco"])
    if periodo == "chiuso":
        return t[t["uscita"] >= "2025-01-02"]
    estremi = t[(t["netto"].abs() > 1) | (t["picco_su_entrata"] > 3)]
    migliori = t.nlargest(10, "netto")
    caso = t.sample(25, random_state=109)
    return pd.concat([estremi, migliori, caso]).drop_duplicates(["symbol", "D"])


def main():
    out = {}
    for periodo in ("sviluppo", "chiuso"):
        righe = []
        for r in scegli(periodo).itertuples():
            y, tipo, usato = None, None, r.symbol
            for s in (r.symbol, NUOVO_NOME.get(r.symbol)):
                if not s: continue
                y, tipo = yahoo(s, r.entrata - pd.Timedelta(days=10), r.uscita + pd.Timedelta(days=5)); time.sleep(1.2)
                if y is not None and len(y): usato = s; break
            riga = dict(symbol=r.symbol, D=str(r.D.date()), entrata=str(r.entrata.date()), uscita=str(r.uscita.date()), netto_prova=round(r.netto, 3),
                        alpaca_uscita_su_entrata=round(r.px_uscita / r.px_entrata, 4), alpaca_picco_su_entrata=r.picco_su_entrata, yahoo=usato, tipo=tipo)
            if y is None or not len(y) or r.entrata not in y.index or r.uscita not in y.index:
                riga["esito"] = "non verificabile"
            else:
                ry = y[r.uscita] / y[r.entrata]; py = y[r.entrata:r.uscita].max() / y[r.entrata]
                riga.update(yahoo_uscita_su_entrata=round(float(ry), 4), yahoo_picco_su_entrata=round(float(py), 3))
                ok = abs(math.log(ry / (r.px_uscita / r.px_entrata))) < 0.05 and abs(math.log(py / r.picco_su_entrata)) < 0.10
                riga["esito"] = "coincide" if ok else "diverso"
            righe.append(riga)
        df = pd.DataFrame(righe)
        df.to_csv(QUI / f"repro_prova109_yahoo_{periodo}.csv", index=False)
        out[periodo] = dict(eventi=len(df), esiti=df["esito"].value_counts().to_dict(),
                            tipi=df["tipo"].value_counts(dropna=False).to_dict(),
                            diversi=df[df["esito"] == "diverso"][["symbol", "D", "alpaca_uscita_su_entrata", "yahoo_uscita_su_entrata",
                                                                "alpaca_picco_su_entrata", "yahoo_picco_su_entrata"]].values.tolist())
        print(periodo, out[periodo]["eventi"], out[periodo]["esiti"], out[periodo]["tipi"])
    (QUI / "repro_prova109_yahoo_esito.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
