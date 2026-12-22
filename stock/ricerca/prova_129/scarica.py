"""Prova 129: scarica da OpenInsider (solo http, come la 128) le righe per data di deposito: acquisti (xp=1) luglio 2003 - 2014 e
vendite (xs=1) luglio 2003 - 2024. I rendimenti futuri (colonne dopo la 13a) non si leggono mai e l'HTML non si salva.
Gli acquisti 2015-2024 sono quelli della prova 128 (non modificati). Controllo di completezza su 20 giorni a caso.
Dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_129.scarica"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from lxml import html

DATI = Path(__file__).parent / "dati"
BASE = "http://openinsider.com/screener"
PAUSA, TETTO, SCADENZA = 1.5, 5000, 3 * 3600
COLONNE = ["X", "Filing Date", "Trade Date", "Ticker", "Company Name", "Insider Name", "Title", "Trade Type", "Price", "Qty",
           "Owned", "ΔOwn", "Value"]
TENUTE = ["X", "Filing Date", "Trade Date", "Ticker", "Insider Name", "Title", "Trade Type", "Value"]
_ultima = [0.0]


def scarica(tipo: str, da: pd.Timestamp, a: pd.Timestamp) -> pd.DataFrame:
    par = {"fd": "-1", "fdr": f"{da:%m/%d/%Y} - {a:%m/%d/%Y}", "td": "0", tipo: "1", "sortcol": "0", "cnt": str(TETTO), "page": "1"}
    for tentativo in range(6):
        time.sleep(max(0.0, PAUSA - (time.time() - _ultima[0])))
        try:
            r = requests.get(BASE, params=par, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
            _ultima[0] = time.time()
            r.raise_for_status()
            if b"</html>" not in r.content.lower():
                raise ValueError("pagina troncata")
            t = html.fromstring(r.content).xpath('//table[contains(@class,"tinytable")]')
            if not t:
                return pd.DataFrame(columns=COLONNE)
            testa = [" ".join(h.text_content().split()) for h in t[0].xpath(".//thead//th")][:13]
            assert testa == COLONNE, testa
            righe = [[" ".join(c.text_content().split()) for c in tr.xpath("./td")[:13]] for tr in t[0].xpath(".//tbody/tr")]
            return pd.DataFrame(righe, columns=COLONNE)
        except (requests.RequestException, ValueError) as e:
            _ultima[0] = time.time()
            print("riprovo", tipo, da.date(), a.date(), repr(e)[:80], flush=True)
            time.sleep(10 * (tentativo + 1))
    raise RuntimeError(f"scarico fallito {tipo} {da.date()} {a.date()}")


def intervallo(tipo, da, a) -> pd.DataFrame:
    d = scarica(tipo, da, a)
    if len(d) >= TETTO:
        if da == a:
            raise RuntimeError(f"tetto di righe in un solo giorno {da.date()} {tipo}")
        m = (da + (a - da) / 2).normalize()
        return pd.concat([intervallo(tipo, da, m), intervallo(tipo, m + pd.Timedelta(days=1), a)], ignore_index=True)
    return d


def main():
    t0 = time.time()
    for tipo, nome, fine in (("xp", "P", "2014-12"), ("xs", "S", "2024-12")):
        cart = DATI / f"mesi_{nome}"
        cart.mkdir(parents=True, exist_ok=True)
        pezzi = []
        for p in pd.period_range("2003-07", fine, freq="M"):
            f = cart / f"{p}.csv.gz"
            if not f.exists():
                if time.time() - t0 > SCADENZA:
                    raise SystemExit("SCARICO OLTRE LE 3 ORE: fermo")
                d = intervallo(tipo, p.start_time.normalize(), p.end_time.normalize())
                fd = pd.to_datetime(d["Filing Date"])
                assert not len(d) or (fd.min() >= p.start_time and fd.max() <= p.end_time), p
                d[TENUTE].to_csv(f, index=False)
                if p.month in (6, 12):
                    print(nome, p, len(d), int(time.time() - t0), "s", flush=True)
            pezzi.append(pd.read_csv(f, dtype=str, keep_default_na=False))
        d = pd.concat(pezzi, ignore_index=True)
        assert pd.to_datetime(d["Filing Date"]).max() < pd.Timestamp("2025-01-01")
        d.to_csv(DATI / f"openinsider_{nome}.csv.gz", index=False)
        print(nome, "righe totali", len(d), flush=True)
    # completezza: 20 giorni lavorativi a caso, secondo scarico del solo giorno (10 di acquisti, 10 di vendite)
    f = DATI / "completezza_20_giorni.csv"
    if not f.exists():
        rng = np.random.default_rng(129)
        out = []
        for tipo, nome, fine in (("xp", "P", "2014-12-31"), ("xs", "S", "2024-12-31")):
            d = pd.read_csv(DATI / f"openinsider_{nome}.csv.gz", dtype=str, keep_default_na=False)
            fd = pd.to_datetime(d["Filing Date"]).dt.normalize()
            giorni = pd.bdate_range("2003-07-01", fine)
            for i in sorted(rng.choice(len(giorni), 10, replace=False)):
                g = giorni[i]
                s, primo = scarica(tipo, g, g), d[fd == g]
                chiave = lambda x: sorted(map(tuple, x[["Filing Date", "Ticker", "Insider Name", "Value"]].values.tolist()))
                out.append({"tipo": nome, "giorno": g.date(), "primo": len(primo), "secondo": len(s), "identici": chiave(primo) == chiave(s)})
        pd.DataFrame(out).to_csv(f, index=False)
    c = pd.read_csv(f)
    print("completezza: giorni identici", int(c["identici"].sum()), "di", len(c), "durata", int(time.time() - t0), "s")


if __name__ == "__main__":
    main()
