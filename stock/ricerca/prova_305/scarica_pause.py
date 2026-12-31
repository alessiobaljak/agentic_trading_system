"""Prova 305: scarico degli elenchi delle pause, ordine della seconda nota: borsa di New York (2019-2024, già fatto), poi da Nasdaq prima le 30 sedute del controllo (2019-2024, seme 305) e poi le 754 del 2016-2018.
Riprende da dove era. Una richiesta ogni 30-60 secondi. Rifiuto (403 o una pagina al posto dell'elenco): si aspetta 10 minuti, dopo tre di fila 20; la stessa seduta si riprova in un'altra ora, quattro volte in tutto.
Lancio staccato:  cd /home/user/agentic_trading_system && PYTHONDONTWRITEBYTECODE=1 setsid nohup python3 -m stock.ricerca.prova_305.scarica_pause >/dev/null 2>&1 &
Si tengono le righe `LUDP` (pause/) e `M` (pause_M/); valgono tutte e due. Diario: dati/p305/diario.txt; alla fine scrive «SCARICO COMPLETO»."""
import csv, fcntl, io, json, re, sys, time, html
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p305"
NQ = "https://www.nasdaqtrader.com/rss.aspx"
NY = "https://www.nyse.com/api/trade-halts/historical/download"
TESTA = {"User-Agent": "ricerca-azioni"}
TENTATIVI, ORE_DIVERSE = 4, 3600                              # quattro per seduta, ad almeno un'ora uno dall'altro
BREVE, LUNGA = 600, 1200                                      # attesa dopo un rifiuto; dopo tre di fila
passo = [30.0]                                                # secondi fra due richieste: da 30 a 60
CAMPI = ["IssueSymbol", "IssueName", "Mkt", "ReasonCode", "PauseThresholdPrice", "HaltDate", "HaltTime", "ResumptionDate", "ResumptionQuoteTime", "ResumptionTradeTime"]
_ultima = [0.0]


def diario(t):
    with open(C / "diario.txt", "a") as f:
        f.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC  {t}\n")


def chiedi(url, par):
    time.sleep(max(0.0, _ultima[0] + passo[0] - time.time()))
    _ultima[0] = time.time()
    return requests.get(url, params=par, headers=TESTA, timeout=120)


def scrivi(f, campi, righe):
    b = io.StringIO()
    w = csv.DictWriter(b, campi, extrasaction="ignore", lineterminator="\n")
    w.writeheader(); w.writerows(righe)
    t = f.with_suffix(".tmp"); t.write_text(b.getvalue()); t.replace(f)


def leggi_rss(testo):
    """Le righe dell'elenco; None se non è l'elenco (una pagina qualsiasi) o se è tronco."""
    n = re.search(r"<ndaq:numItems>\s*(\d+)\s*</ndaq:numItems>", testo)
    if not n or "</rss>" not in testo:
        return None
    R = [{k: html.unescape(v).strip() for k, v in re.findall(r"<ndaq:(\w+)>([^<]*)</ndaq:\1>", i)} for i in re.findall(r"<item>(.*?)</item>", testo, re.S)]
    return R if len(R) == int(n.group(1)) else None


def sedute():
    with open(D / "SPY.csv") as f:
        return sorted(r["Date"][:10] for r in csv.DictReader(f) if "2016-01-01" <= r["Date"][:10] <= "2024-12-31")


def borsa_di_new_york():
    for anno in range(2016, 2025):
        f = C / "ny" / f"{anno}.csv"
        if f.exists():
            continue
        r = chiedi(NY, {"haltDateFrom": f"{anno}-01-01", "haltDateTo": f"{anno}-12-31"})
        if r.status_code != 200 or not r.text.lstrip("﻿").startswith("Halt Date"):
            diario(f"borsa di New York {anno}: rifiutato ({r.status_code}), si riprova al prossimo lancio")
            continue
        righe = list(csv.DictReader(io.StringIO(r.text.lstrip("﻿"))))
        scrivi(f, ["Halt Date", "Halt Time", "Symbol", "Name", "Exchange", "Reason", "Resume Date", "NYSE Resume Time"], righe)
        diario(f"borsa di New York {anno}: {len(righe)} righe")


def sedute_del_controllo(S):
    """Le 30 sedute del 2019-2024 del controllo (seconda nota: a caso, seme 305)."""
    x = [g for g in S if g >= "2019-01-01"]
    return sorted(x[i] for i in np.random.default_rng(305).choice(len(x), 30, replace=False))


def main():
    for x in ("pause", "pause_M", "ny"):
        (C / x).mkdir(parents=True, exist_ok=True)
    blocco = open(C / "scarico.lock", "w")
    try:
        fcntl.flock(blocco, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("lo scarico gira già"); return
    fc = C / "tentativi.json"
    T = json.loads(fc.read_text()) if fc.exists() else {}
    T = {g: [time.time()] * v if isinstance(v, int) else v for g, v in T.items()}          # prima si teneva solo il conto
    S = sedute()
    prove, vecchie = sedute_del_controllo(S), [g for g in S if g < "2019-01-01"]
    coda = prove + vecchie
    fatta = lambda g: (C / "pause" / f"{g}.csv").exists()
    diario(f"parte (seconda nota): 30 sedute del controllo, mancano {sum(not fatta(g) for g in prove)}; {len(vecchie)} del 2016-2018, mancano {sum(not fatta(g) for g in vecchie)}")
    borsa_di_new_york()
    di_fila = buoni = 0
    detto = all(map(fatta, prove))
    while True:
        aperte = [g for g in coda if not fatta(g) and len(T.get(g, [])) < TENTATIVI]
        if not aperte:
            break
        pronte = [g for g in aperte if time.time() - max(T.get(g, [0])) >= ORE_DIVERSE]
        if not pronte:
            time.sleep(min(600, max(5, min(max(T[g]) for g in aperte) + ORE_DIVERSE - time.time()))); continue
        g = pronte[0]
        try:
            r = chiedi(NQ, {"feed": "tradehalts", "haltdate": g[5:7] + g[8:10] + g[:4]})
            righe = leggi_rss(r.content.decode("utf-8-sig", "replace")) if r.status_code == 200 else None
            esito = r.status_code if righe is not None else f"{r.status_code}, {r.headers.get('content-type')}, {len(r.content)} byte"
        except requests.RequestException as e:
            righe, esito = None, type(e).__name__
        if righe is None:
            T.setdefault(g, []).append(time.time()); fc.write_text(json.dumps(T))
            buoni, di_fila, passo[0] = 0, di_fila + 1, min(60.0, max(30.0, passo[0] * 1.25))
            attesa = LUNGA if di_fila >= 3 else BREVE
            diario(f"{g}: niente elenco ({esito}), tentativo {len(T[g])} di {TENTATIVI}; aspetto {attesa // 60} minuti, poi una richiesta ogni {passo[0]:.0f} secondi")
            if di_fila >= 3:
                di_fila = 0
            time.sleep(attesa); continue
        di_fila, buoni = 0, buoni + 1
        if buoni % 100 == 0:
            passo[0] = max(30.0, passo[0] / 1.2); diario(f"ritmo: una richiesta ogni {passo[0]:.0f} secondi")
        fuori = [x for x in righe if x.get("HaltDate") != f"{g[5:7]}/{g[8:10]}/{g[:4]}"]
        if fuori:
            diario(f"{g}: {len(fuori)} righe con un'altra data")
        scrivi(C / "pause_M" / f"{g}.csv", CAMPI, [x for x in righe if x.get("ReasonCode") == "M"])
        scrivi(C / "pause" / f"{g}.csv", CAMPI, [x for x in righe if x.get("ReasonCode") == "LUDP"])          # per ultimo: segna il giorno fatto
        if not detto and all(map(fatta, prove)):
            detto = True; diario("SEDUTE DEL CONTROLLO COMPLETE (30 di 30)")
        n = sum(map(fatta, coda))
        if n % 100 == 0 or not righe:
            diario(f"{g}: in coda fatte {n} di {len(coda)} (righe del giorno {len(righe)})")
    diario(f"SCARICO COMPLETO: controllo {sum(map(fatta, prove))} di 30, 2016-2018 {sum(map(fatta, vecchie))} di {len(vecchie)}; le mancanti hanno finito i {TENTATIVI} tentativi")


if __name__ == "__main__":
    main()
