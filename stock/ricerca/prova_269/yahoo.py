"""Prova 269: giudizi da Yahoo (la stessa voce di `yfinance` upgrades_downgrades), chiesti con la sessione di yfinance ma un lasciapassare solo,
tenuto per tutte le richieste: yfinance da solo ne chiede uno nuovo a ogni rifiuto e Yahoo lo blocca. Al massimo una richiesta al secondo.
Uso: python3 -m stock.ricerca.prova_269.yahoo"""
import json
import time
from datetime import datetime, timezone

import yfinance as yf

from stock.ricerca.prova_269.giudizi import FINE, P, STATO, YF, scrivi, simboli

URL = "https://query2.finance.yahoo.com/v10/finance/quoteSummary/"


def lasciapassare(yd):
    valido = lambda c: bool(c) and len(c) < 20 and " " not in c
    giro = 0
    while True:
        yd._crumb, yd._cookie = None, None
        yd._cookie_strategy = "csrf" if giro % 2 == 0 else "basic"
        try:
            yd._get_cookie_and_crumb()
        except Exception as e:
            print("lasciapassare:", type(e).__name__, flush=True)
        if valido(yd._crumb):
            print("lasciapassare avuto", datetime.now(timezone.utc).strftime("%H:%M"), flush=True)
            return yd._crumb
        giro += 1
        if giro >= 24:
            return None
        time.sleep(30 if giro % 2 else 600)


def main():
    YF.mkdir(exist_ok=True)
    stato = json.loads(STATO.read_text())
    S = simboli()
    yd = yf.data.YfData()
    crumb = lasciapassare(yd)
    rifiuti = 0
    for i, s in enumerate(S):
        f = YF / f"{s}.json"
        if f.exists() or crumb is None:
            continue
        t0 = time.time()
        r = yd._session.get(URL + s.replace(".", "-"), params={"modules": "upgradeDowngradeHistory", "formatted": "false", "crumb": crumb}, timeout=60)
        if r.status_code == 404:
            scrivi(f, [])
        elif r.status_code == 200:
            try:
                storia = r.json()["quoteSummary"]["result"][0]["upgradeDowngradeHistory"]["history"]
            except (KeyError, IndexError, TypeError):
                storia = []
            righe = []
            for x in storia:
                g = datetime.fromtimestamp(x["epochGradeDate"], timezone.utc).strftime("%Y-%m-%d")
                if g <= FINE:
                    righe.append({"date": g, "gradingCompany": str(x.get("firm", ""))})
            stato["yf_righe_totali"][s] = len(storia)
            scrivi(f, righe)
            stato["yf_errori"].pop(s, None)
            rifiuti = 0
        else:
            rifiuti += 1
            stato["yf_errori"][s] = str(r.status_code)
            print("rifiuto", s, r.status_code, flush=True)
            time.sleep(30 * min(rifiuti, 10))
            if r.status_code == 401:
                crumb = lasciapassare(yd)
        if i % 100 == 0:
            scrivi(STATO, stato)
            print("yahoo", i, len(S), flush=True)
        time.sleep(max(0, 1.05 - (time.time() - t0)))
    scrivi(STATO, stato)
    print("finito", len(list(YF.glob("*.json"))), "senza file", sum(not (YF / f"{s}.json").exists() for s in S), flush=True)


if __name__ == "__main__":
    main()
