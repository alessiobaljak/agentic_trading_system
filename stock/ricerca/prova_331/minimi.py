"""Prova 331: i minimi di giornata per la regola SEC 201. Prima le barre grezze già in casa (solo se la chiusura torna con quella della serie), poi Alpaca (al massimo 30 richieste al minuto, sola lettura).
Uso: python3 -m stock.ricerca.prova_331.minimi  (scrive dati/p331/minimi.parquet: col, data, giu201)."""
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_331 import dati as X

OUT = X.P / "minimi.parquet"


def universo():
    """Tutte le serie che in qualche giorno dal 2016 passano prezzo 5-250 e controvalore mediano di 20 giorni di almeno 5 milioni."""
    B = X.barre()[["col", "data", "c_r", "dollari"]].sort_values(["col", "data"])
    med = B.groupby("col").dollari.transform(lambda x: x.rolling(20).median())
    ok = (med >= 5e6) & B.c_r.between(5, 250) & (B.data >= "2015-12-01")
    return sorted(set(B.col[ok]))


def segna(low, h):
    """True nei giorni in cui il minimo è almeno il 10% sotto la chiusura grezza del giorno prima."""
    return (low <= 0.9 * h.c_r.shift()).fillna(False)


def dai_file(col, h):
    f = X.D / f"alpaca_{col.split('~')[0]}_1Day_2015-01-01_2024-12-31_raw.csv.gz"
    if not f.exists():
        return None
    r = pd.read_csv(f, usecols=["ora", "Close", "Low"])
    r.index = pd.to_datetime(r.ora.str[:10])
    r = r[~r.index.duplicated()].reindex(h.index)
    torna = ((r.Close / h.c_r - 1).abs() < 0.02)
    return r.Low.where(torna), float(torna.mean())


def scarica(simboli):
    """Barre grezze di un gruppo di simboli; se il gruppo contiene un simbolo che Alpaca rifiuta, si divide a metà."""
    out, pagina = {}, None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2025-01-01", "limit": 10000, "adjustment": "raw", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        time.sleep(2.1)
        if r.status_code == 429:
            time.sleep(30)
            continue
        if r.status_code in (400, 404, 422):
            if len(simboli) == 1:
                return {}
            m = len(simboli) // 2
            return {**scarica(simboli[:m]), **scarica(simboli[m:])}
        r.raise_for_status()
        j = r.json()
        for k, v in (j.get("bars") or {}).items():
            out.setdefault(k, []).extend(v)
        pagina = j.get("next_page_token")
        if not pagina:
            return out


def main(limite=540):
    inizio = time.time()
    U = universo()
    B = X.barre(U)
    B = B[B.data >= "2015-12-01"]
    parti = X.P / "tmp"
    parti.mkdir(exist_ok=True)
    fatte = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame(columns=["col", "data", "giu", "noto"])
    gia = set(fatte.col)
    nuove, mancano = [], []
    for col, h in B[~B.col.isin(gia)].groupby("col"):
        h = h.set_index("data").sort_index()
        got = dai_file(col, h)
        if got is None or got[1] < 0.98:
            mancano.append((col, h, got))
            continue
        low = got[0]
        nuove.append(pd.DataFrame(dict(col=col, data=h.index, giu=segna(low, h).to_numpy(), noto=low.notna().to_numpy())))
    for k in range(0, len(mancano), 40):
        if time.time() - inizio > limite:
            break
        gruppo = mancano[k:k + 40]
        bars = scarica(sorted({col.split("~")[0] for col, _, _ in gruppo}))
        for col, h, got in gruppo:
            low = got[0] if got else pd.Series(np.nan, index=h.index)
            if bars.get(col.split("~")[0]):
                r = pd.DataFrame(bars[col.split("~")[0]])
                r.index = pd.to_datetime(r.t.str[:10])
                r = r[~r.index.duplicated()].reindex(h.index)
                low = low.fillna(r.l.where((r.c / h.c_r - 1).abs() < 0.02))
            nuove.append(pd.DataFrame(dict(col=col, data=h.index, giu=segna(low, h).to_numpy(), noto=low.notna().to_numpy())))
    tutte = pd.concat([fatte] + nuove, ignore_index=True) if nuove else fatte
    tutte["giu"] = tutte.giu.astype(bool)
    tutte["noto"] = tutte.noto.astype(bool)
    tutte.to_parquet(OUT, index=False)
    print("universo", len(U), "fatte", tutte.col.nunique(), "restano", len(U) - tutte.col.nunique(), "giorni con minimo noto", round(float(tutte.noto.mean()), 4))


if __name__ == "__main__":
    main()
