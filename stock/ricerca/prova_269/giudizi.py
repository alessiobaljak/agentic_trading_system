"""Prova 269: scarico dei giudizi (yfinance e FMP gratuito), al massimo una richiesta al secondo per fonte, solo fino al 31/12/2024.
Un processo solo: in un secondo filo scarica anche le schede SEC che mancano (cik2). Nessuna chiave in questo file (la aggiunge il proxy).
Uso: python3 -m stock.ricerca.prova_269.giudizi"""
import json
import threading
import time

import pandas as pd
import requests
import yfinance as yf

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_269 import cik2
from stock.ricerca.prova_269.universo import P

FINE = "2024-12-31"
YF, FMP = P / "yf", P / "fmp"
STATO = P / "giudizi_stato.json"


def simboli():
    c = pd.read_parquet(P / "candidati_cik.parquet")
    c = c[c.posto <= 700]
    return list(c.groupby("sim").posto.min().sort_values().index)      # prima i più scambiati


def scrivi(f, x):
    t = f.with_suffix(".tmp")
    t.write_text(json.dumps(x, ensure_ascii=False))
    t.rename(f)


def attendi_lasciapassare():
    """Senza il lasciapassare («crumb») ogni richiesta è rifiutata: si chiede una volta, e se Yahoo frena si aspettano 10 minuti."""
    yd = yf.data.YfData()
    valido = lambda c: bool(c) and len(c) < 20 and " " not in c      # «Too Many Requests» resta scritto come se fosse il lasciapassare
    for giro in range(12):
        if valido(yd._crumb):
            return True
        try:
            yd._get_cookie_and_crumb()
        except Exception as e:
            print("lasciapassare:", type(e).__name__, flush=True)
        if valido(yd._crumb):
            return True
        yd._crumb, yd._cookie = None, None
        yd._cookie_strategy = "csrf" if yd._cookie_strategy == "basic" else "basic"     # l'altra strada di yfinance
        time.sleep(45 if giro < 4 else 600)
    return False


def da_yahoo(S, stato):
    yf.config.debug.hide_exceptions = False                            # i rifiuti devono arrivare qui, non diventare elenchi vuoti
    attendi_lasciapassare()
    for i, s in enumerate(S):
        f = YF / f"{s}.json"
        if f.exists():
            continue
        t0 = time.time()
        righe = None
        for giro in range(5):
            try:
                d = yf.Ticker(s.replace(".", "-")).upgrades_downgrades
                righe = []
                if d is not None and len(d):
                    for data, r in d.iterrows():
                        g = str(data)[:10]
                        if g <= FINE:
                            righe.append({"date": g, "gradingCompany": str(r.get("Firm", ""))})
                    stato["yf_righe_totali"][s] = len(d)
                stato["yf_errori"].pop(s, None)
                break
            except Exception as e:
                nome, testo = type(e).__name__, str(e)
                if "404" in testo or "No upgrade" in testo or "Not Found" in testo:      # vuoto vero
                    righe = []
                    break
                # rifiuto di Yahoo (401 «Invalid Crumb», 429): si aspetta; al terzo si rinnova il lasciapassare
                stato["yf_errori"][s] = nome + " " + testo[:60]
                print("yahoo rifiuta", s, nome, giro, flush=True)
                time.sleep(20 * (giro + 1))
                attendi_lasciapassare()
        if righe is not None:
            scrivi(f, righe)
        if i % 100 == 0:
            scrivi(STATO, stato)
            print("yahoo", i, len(S), flush=True)
        time.sleep(max(0, 1.05 - (time.time() - t0)))
    scrivi(STATO, stato)


def da_fmp(S, stato):
    vecchio = json.loads((DATI / "p107_grades" / "_stato.json").read_text())
    no = set(vecchio.get("non_coperti", [])) | set(stato["fmp_non_coperti"]) | set(stato["fmp_vuoti"])

    g = pd.read_parquet(P / "grezze_candidati.parquet", columns=["sim", "g"])
    ultima = g.groupby("sim").g.max()
    usciti = set(ultima[ultima < "2024-12-01"].index)

    def priorita(s):
        f = YF / f"{s}.json"
        if s in usciti:
            return 0                                                   # Yahoo non li ha: FMP è l'unica fonte
        y = json.loads(f.read_text()) if f.exists() else None
        if y is None:
            return 2
        if not y or stato["yf_righe_totali"].get(s, 0) >= 950 or min(x["date"] for x in y) > "2016-03-31":
            return 1
        return 3

    ordine = sorted(S, key=priorita)                                   # l'ordine dentro ogni gruppo resta «più scambiati prima»
    for s in ordine:
        if s in no or (FMP / f"{s}.json").exists() or (DATI / "p107_grades" / f"{s}.json").exists():
            continue
        r = requests.get("https://financialmodelingprep.com/stable/grades", params={"symbol": s.replace(".", "-"), "limit": 5000}, timeout=60)
        stato["fmp_richieste"] += 1
        if r.status_code == 402 and "symbol" in r.text:
            stato["fmp_non_coperti"].append(s)
        elif r.status_code in (402, 429):
            stato["fmp_quota"] = r.status_code
            break
        elif r.status_code == 200:
            righe = [{"date": str(x.get("date", ""))[:10], "gradingCompany": x.get("gradingCompany", "")} for x in r.json() if str(x.get("date", ""))[:10] <= FINE]
            if righe:
                scrivi(FMP / f"{s}.json", righe)
            else:
                stato["fmp_vuoti"].append(s)
        else:
            stato["fmp_quota"] = r.status_code
            break
        if stato["fmp_richieste"] % 25 == 0:
            scrivi(STATO, stato)
            print("fmp", stato["fmp_richieste"], flush=True)
        time.sleep(1.05)
    scrivi(STATO, stato)


def main():
    YF.mkdir(exist_ok=True)
    FMP.mkdir(exist_ok=True)
    stato = json.loads(STATO.read_text()) if STATO.exists() else {
        "yf_righe_totali": {}, "yf_errori": {}, "fmp_richieste": 0, "fmp_non_coperti": [], "fmp_vuoti": [], "fmp_quota": None}
    S = simboli()
    print("simboli", len(S), flush=True)
    sec = threading.Thread(target=cik2.main)
    sec.start()
    da_fmp(S, stato)                                                   # prima FMP: è la fonte che le regole mettono davanti
    print("fmp finito", stato["fmp_richieste"], stato["fmp_quota"], flush=True)
    da_yahoo(S, stato)
    sec.join()
    print("finito", len(list(YF.glob("*.json"))), "yahoo;", len(list(FMP.glob("*.json"))), "fmp; richieste fmp", stato["fmp_richieste"], "quota", stato["fmp_quota"])


if __name__ == "__main__":
    main()
