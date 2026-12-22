"""Prova 128 (e 129): scarica da OpenInsider gli acquisti (xp=1) per data di deposito, 2015-2024, a mesi (spezzati se le righe
arrivano a 5000). Le colonne dei rendimenti futuri (1d, 1w, 1m, 6m) si buttano alla lettura: non si salvano mai (nemmeno l'HTML).
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.scarica
Uscita: dati/openinsider_P_2015_2024.csv.gz (una riga per riga di OpenInsider) e dati/completezza_20_giorni.csv."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from lxml import html

QUI = Path(__file__).parent
DATI = QUI / "dati"
MESI = DATI / "openinsider_mesi"
BASE = "http://openinsider.com/screener"
PAUSA = 2.0
TETTO = 5000
COLONNE = ["X", "Filing Date", "Trade Date", "Ticker", "Company Name", "Insider Name", "Title", "Trade Type", "Price", "Qty",
           "Owned", "ΔOwn", "Value"]          # le prime 13: i rendimenti futuri stanno dopo e non si leggono
_ultima = [0.0]


def scarica(da: pd.Timestamp, a: pd.Timestamp) -> pd.DataFrame:
    par = {"fd": "-1", "fdr": f"{da:%m/%d/%Y} - {a:%m/%d/%Y}", "td": "0", "xp": "1", "sortcol": "0", "cnt": str(TETTO), "page": "1"}
    for tentativo in range(5):
        attesa = PAUSA - (time.time() - _ultima[0])
        if attesa > 0:
            time.sleep(attesa)
        try:
            r = requests.get(BASE, params=par, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
            _ultima[0] = time.time()
            r.raise_for_status()
            if b"</html>" not in r.content.lower():
                raise ValueError("pagina troncata")
            doc = html.fromstring(r.content)
            t = doc.xpath('//table[contains(@class,"tinytable")]')
            if not t:
                return pd.DataFrame(columns=COLONNE + ["url_sec"])
            testa = [" ".join(h.text_content().split()) for h in t[0].xpath(".//thead//th")][:13]
            assert testa == COLONNE, testa
            righe = []
            for tr in t[0].xpath(".//tbody/tr"):
                td = tr.xpath("./td")[:13]
                v = [" ".join(c.text_content().split()) for c in td]
                link = td[1].xpath(".//a/@href")
                righe.append(v + [link[0] if link else ""])
            return pd.DataFrame(righe, columns=COLONNE + ["url_sec"])
        except (requests.RequestException, ValueError) as e:
            _ultima[0] = time.time()
            print("riprovo", da.date(), a.date(), repr(e)[:80], flush=True)
            time.sleep(10 * (tentativo + 1))
    raise RuntimeError(f"scarico fallito {da.date()} {a.date()}")


def intervallo(da, a) -> pd.DataFrame:
    d = scarica(da, a)
    if len(d) >= TETTO:
        if da == a:
            raise RuntimeError(f"tetto di righe in un solo giorno {da.date()}")
        m = (da + (a - da) / 2).normalize()
        return pd.concat([intervallo(da, m), intervallo(m + pd.Timedelta(days=1), a)], ignore_index=True)
    return d


def main():
    MESI.mkdir(parents=True, exist_ok=True)
    pezzi = []
    for p in pd.period_range("2015-01", "2024-12", freq="M"):
        f = MESI / f"{p}.csv.gz"
        if not f.exists():
            d = intervallo(p.start_time.normalize(), p.end_time.normalize())
            d.to_csv(f, index=False)
            print(p, len(d), flush=True)
        pezzi.append(pd.read_csv(f, dtype=str, keep_default_na=False))
    d = pd.concat(pezzi, ignore_index=True)
    assert pd.to_datetime(d["Filing Date"]).max() < pd.Timestamp("2025-01-01")
    d.to_csv(DATI / "openinsider_P_2015_2024.csv.gz", index=False)
    print("righe totali", len(d))
    # completezza: 20 giorni lavorativi a caso, secondo scarico del solo giorno
    f = DATI / "completezza_20_giorni.csv"
    if not f.exists():
        giorni = pd.bdate_range("2015-01-02", "2024-12-31")
        scelti = sorted(np.random.default_rng(128).choice(len(giorni), 20, replace=False))
        fd = pd.to_datetime(d["Filing Date"]).dt.normalize()
        out = []
        for i in scelti:
            g = giorni[i]
            s = scarica(g, g)
            primo = d[fd == g]
            chiave = lambda x: sorted(map(tuple, x[["Filing Date", "Ticker", "Insider Name", "Price", "Qty"]].values.tolist()))
            out.append({"giorno": g.date(), "primo_scarico": len(primo), "secondo_scarico": len(s), "identici": chiave(primo) == chiave(s)})
        pd.DataFrame(out).to_csv(f, index=False)
    c = pd.read_csv(f)
    print("completezza: giorni identici", int(c["identici"].sum()), "di", len(c))


if __name__ == "__main__":
    sys.exit(main())
