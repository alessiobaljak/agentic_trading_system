"""Prova 305: scarico degli elenchi delle pause (Nasdaq, un giorno di borsa per richiesta, una ogni 6 secondi; borsa di New York, un anno per richiesta). Riprende da dove era.
Ritmo: al massimo una richiesta ogni 6 secondi (si parte da 30 e si rallenta a ogni rifiuto, fino a 60). Lancio staccato:  cd /home/user/agentic_trading_system && PYTHONDONTWRITEBYTECODE=1 setsid nohup python3 -m stock.ricerca.prova_305.scarica_pause >/dev/null 2>&1 &
Si tengono le righe `LUDP` (pause/AAAA-MM-GG.csv) e, a parte e NON usate dal segnale, le righe `M` (pause_M/): la scelta su `M` è aperta (AMBIGUITA.md). Il resto si butta subito.
Rifiuto (403 o una pagina al posto dell'elenco): si aspetta e si riprova al massimo tre volte per giorno di borsa (il conto resta fra un lancio e l'altro). Diario: dati/p305/diario.txt."""
import csv, fcntl, io, json, re, sys, time, html
from datetime import datetime, timezone
from pathlib import Path
import requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p305"
NQ = "https://www.nasdaqtrader.com/rss.aspx"
NY = "https://www.nyse.com/api/trade-halts/historical/download"
TESTA = {"User-Agent": "ricerca-azioni"}
PASSO, ATTESE, TENTATIVI = 6.0, (600, 1800, 3600), 4          # il primo tentativo più tre riprove, sempre più distanti
passo = [30.0]                                                # il ritmo vero: mai meno di PASSO; più lento a ogni rifiuto, di poco più veloce dopo 100 elenchi di fila (mai sotto 6 s)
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
    S = sedute()
    da_fare = [g for g in S if not (C / "pause" / f"{g}.csv").exists()]
    diario(f"parte: {len(S)} sedute, mancano {len(da_fare)}")
    borsa_di_new_york()
    di_fila = fatte = buoni = 0
    for g in da_fare:
        while T.get(g, 0) < TENTATIVI:
            try:
                r = chiedi(NQ, {"feed": "tradehalts", "haltdate": g[5:7] + g[8:10] + g[:4]})
                righe = leggi_rss(r.content.decode("utf-8-sig", "replace")) if r.status_code == 200 else None
                esito = r.status_code if righe is not None else f"{r.status_code}, {r.headers.get('content-type')}, {len(r.content)} byte, comincia: {' '.join(r.text[:250].split())!r}"
            except requests.RequestException as e:
                righe, esito = None, type(e).__name__
            if righe is not None:
                buoni += 1
                if buoni % 100 == 0:
                    passo[0] = max(PASSO, passo[0] / 1.2); diario(f"ritmo: una richiesta ogni {passo[0]:.0f} secondi")
                break
            buoni, passo[0] = 0, min(60.0, passo[0] * 1.25)
            diario(f"ritmo: una richiesta ogni {passo[0]:.0f} secondi, dopo un rifiuto")
            T[g] = T.get(g, 0) + 1; fc.write_text(json.dumps(T))
            diario(f"{g}: niente elenco ({esito}), tentativo {T[g]} di {TENTATIVI}")
            if T[g] < TENTATIVI:
                time.sleep(ATTESE[T[g] - 1])
        else:
            righe = None
        if righe is None:
            di_fila += 1
            if di_fila >= 3:
                diario("tre giorni di fila senza elenco: il programma si ferma"); return
            continue
        di_fila = 0
        fuori = [x for x in righe if x.get("HaltDate") != f"{g[5:7]}/{g[8:10]}/{g[:4]}"]
        if fuori:
            diario(f"{g}: {len(fuori)} righe con un'altra data")
        scrivi(C / "pause_M" / f"{g}.csv", CAMPI, [x for x in righe if x.get("ReasonCode") == "M"])
        scrivi(C / "pause" / f"{g}.csv", CAMPI, [x for x in righe if x.get("ReasonCode") == "LUDP"])          # per ultimo: segna il giorno fatto
        fatte += 1
        if fatte % 100 == 0 or not righe:
            diario(f"{g}: fatte {fatte} di {len(da_fare)} di questo lancio (righe del giorno {len(righe)})")
    diario(f"fine: sedute con elenco {sum((C / 'pause' / f'{g}.csv').exists() for g in S)} di {len(S)}")


if __name__ == "__main__":
    main()
