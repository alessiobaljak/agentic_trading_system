"""Prova 233: scambi uno a uno di Alpaca ridotti a somme del giorno per titolo. Solo dati, nessun rendimento, solo lettura verso Alpaca.
Gli scambi non si salvano mai. Riprendibile: un file per giorno, unito in un file per mese quando il mese è completo.
Uso: python3 -m stock.ricerca.prova_233.scarica [--prima 2016-04 2024-03]   (i mesi dati con --prima si fanno per primi)"""
import argparse
import fcntl
import json
import os
import shutil
import threading
import time
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone

import pandas as pd
import requests

from stock.ricerca.dati_comuni import DATI

P = DATI / "p233"
SOMME, GIORNI = P / "somme", P / "somme" / "giorni"
URL = "https://data.alpaca.markets/v2/stocks/trades"
ASOF = "2026-12-30"
PASSO = 0.5                       # secondi fra due richieste: al massimo 120 al minuto in tutto
FILI = 4
MASSIMO_MB = 1000
ESCLUSE = frozenset("BGW47VPCNRHADTUMQ9")
CAMPI = ["n", "v", "nD", "vD", "nb", "vb", "ns", "vs", "ne"]

_blocco = threading.Lock()
_prossima = 0.0
conti = {"richieste": 0, "troppe": 0, "errori": 0}


def turno():
    global _prossima
    with _blocco:
        ora = time.monotonic()
        quando = max(ora, _prossima)
        _prossima = quando + PASSO
    time.sleep(max(0, quando - ora))


def fermati_tutti(secondi):
    global _prossima
    with _blocco:
        _prossima = max(_prossima, time.monotonic() + secondi)


def scrivi(f, testo):
    t = f.with_suffix(f.suffix + ".tmp")
    t.write_text(testo)
    os.replace(t, f)


def calendario():
    f = P / "calendario.csv"
    if not f.exists():
        r = requests.get("https://paper-api.alpaca.markets/v2/calendar", params={"start": "2016-01-01", "end": "2024-12-31"}, timeout=90)
        r.raise_for_status()
        pd.DataFrame(r.json())[["date", "open", "close"]].to_csv(f, index=False)
    c = pd.read_csv(f, dtype=str)
    return c[c.date <= "2024-12-31"]


def piano():
    """Elenco (giorno, inizio, fine, simboli): universo del trimestre del giorno più quello del primo giorno della settimana seguente."""
    u = pd.read_parquet(P / "universo.parquet")
    U = {pd.Period(t, "Q"): set(g.sim) for t, g in u.groupby("trimestre")}
    c = calendario()
    giorni = pd.DatetimeIndex(pd.to_datetime(c.date))
    settimana = giorni.to_period("W")
    primo = pd.Series(giorni, index=settimana).groupby(level=0).first()
    fuori = []
    for g, s, apre, chiude in zip(giorni, settimana, c.open, c.close):
        if g < pd.Timestamp("2016-03-28"):
            continue
        sim = set(U.get(g.to_period("Q"), set()))
        k = primo.index.searchsorted(s, side="right")
        if k < len(primo):
            sim |= U.get(primo.iloc[k].to_period("Q"), set())
        utc = [pd.Timestamp(f"{g.date()} {x}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for x in (apre, chiude)]
        fuori.append((str(g.date()), utc[0], utc[1], sorted(sim)))
    return fuori


def somma(somme, scambi_per_titolo, fine):
    """Aggiunge una pagina di scambi alle somme. fine: chiusura in UTC, esclusa."""
    limite = fine[:19]
    for sim, scambi in scambi_per_titolo.items():
        a = somme[sim]
        for t in scambi:
            if t["t"][:19] >= limite or t.get("u") in ("canceled", "incorrect"):
                continue
            q = t["s"]
            a[0] += 1
            a[1] += q
            if t["x"] != "D":
                continue
            a[2] += 1
            a[3] += q
            if not ESCLUSE.isdisjoint(t.get("c") or ()):
                a[8] += 1
                continue
            z = round((t["p"] * 100) % 1, 4)
            if 0.6 < z < 1:
                a[4] += 1
                a[5] += q
            elif 0 < z < 0.4:
                a[6] += 1
                a[7] += q


def chiedi(sessione, parametri):
    attesa, rifiuti = 5, 0
    while True:
        turno()
        try:
            r = sessione.get(URL, params=parametri, timeout=120)
            conti["richieste"] += 1
            if r.status_code == 429:
                conti["troppe"] += 1
                fermati_tutti(20)
                continue
            if r.status_code == 400:
                return None
            if r.status_code in (401, 403):
                rifiuti += 1
                if rifiuti >= 20:
                    raise SystemExit(f"Alpaca rifiuta l'accesso ({r.status_code}): scarico fermato")
            r.raise_for_status()
            resto = r.headers.get("X-RateLimit-Remaining")
            if resto is not None and int(resto) < 40:            # il limite è condiviso: si lascia spazio agli altri usi
                fermati_tutti(5)
            return r.json()
        except (requests.RequestException, ValueError) as e:
            conti["errori"] += 1
            print(time.strftime("%F %T"), "errore, riprovo:", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(attesa)
            attesa = min(attesa * 2, 300)


def catena(sessione, simboli, inizio, fine, somme, rifiutati):
    p = {"symbols": ",".join(simboli), "start": inizio, "end": fine, "limit": 10000, "feed": "sip", "asof": ASOF}
    while True:
        j = chiedi(sessione, p)
        if j is None:                                               # un simbolo non accettato: si divide e si salta solo lui
            if "page_token" in p:
                raise RuntimeError("richiesta rifiutata a metà delle pagine")
            if len(simboli) == 1:
                rifiutati.append(simboli[0])
                return
            m = len(simboli) // 2
            catena(sessione, simboli[:m], inizio, fine, somme, rifiutati)
            catena(sessione, simboli[m:], inizio, fine, somme, rifiutati)
            return
        somma(somme, j.get("trades") or {}, fine)
        if not j.get("next_page_token"):
            return
        p["page_token"] = j["next_page_token"]


_locale = threading.local()


def un_giorno(voce):
    giorno, inizio, fine, simboli = voce
    if not hasattr(_locale, "s"):
        _locale.s = requests.Session()
    somme = {s: [0] * len(CAMPI) for s in simboli}
    rifiutati = []
    catena(_locale.s, simboli, inizio, fine, somme, rifiutati)
    d = pd.DataFrame.from_dict(somme, orient="index", columns=CAMPI).astype("int64").rename_axis("sim").reset_index()
    d.insert(0, "g", pd.Timestamp(giorno))
    t = GIORNI / f"{giorno}.tmp"
    d.to_parquet(t, index=False)
    os.replace(t, GIORNI / f"{giorno}.parquet")
    if rifiutati:
        print(giorno, "simboli rifiutati:", rifiutati, flush=True)
    return giorno


def unisci(mese, giorni_del_mese):
    pezzi = [GIORNI / f"{g}.parquet" for g in giorni_del_mese]
    f = SOMME / f"{mese}.parquet"
    if f.exists() or not all(p.exists() for p in pezzi):
        return
    t = SOMME / f"{mese}.tmp"
    pd.concat([pd.read_parquet(p) for p in pezzi], ignore_index=True).to_parquet(t, index=False)
    os.replace(t, f)
    for p in pezzi:
        p.unlink()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prima", nargs="*", default=[])
    prima = a.parse_args().prima
    GIORNI.mkdir(parents=True, exist_ok=True)
    serratura = open(P / "scarico.lock", "w")
    try:
        fcntl.flock(serratura, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit("uno scarico è già in corso")
    scrivi(P / "scarico.pid", str(os.getpid()))
    tutto = piano()
    mesi = {}
    for v in tutto:
        mesi.setdefault(v[0][:7], []).append(v[0])
    fatto = lambda g: (SOMME / f"{g[:7]}.parquet").exists() or (GIORNI / f"{g}.parquet").exists()
    for m, gg in mesi.items():
        unisci(m, gg)
    da_fare = deque(sorted((v for v in tutto if not fatto(v[0])), key=lambda v: (v[0][:7] not in prima, prima.index(v[0][:7]) if v[0][:7] in prima else 0, v[0])))
    print(time.strftime("%F %T"), "giorni in tutto", len(tutto), "da fare", len(da_fare), flush=True)
    partenza, ora0, finiti = time.time(), datetime.now(timezone.utc).isoformat(timespec="seconds"), 0
    with ThreadPoolExecutor(FILI) as fili:
        in_corso = set()
        while da_fare or in_corso:
            while da_fare and len(in_corso) < FILI:
                in_corso.add(fili.submit(un_giorno, da_fare.popleft()))
            pronti, in_corso = wait(in_corso, return_when=FIRST_COMPLETED)
            for x in pronti:
                try:
                    g = x.result()
                except BaseException:
                    da_fare.clear()                                  # gli altri giorni in corso finiscono, poi ci si ferma
                    raise
                finiti += 1
                unisci(g[:7], mesi[g[:7]])
                durata = time.time() - partenza
                restano = len(da_fare) + len(in_corso)
                mb = sum(f.stat().st_size for f in P.rglob("*") if f.is_file()) / 1e6
                scrivi(P / "avanzamento.json", json.dumps({
                    "giorni_totali": len(tutto), "giorni_fatti": sum(fatto(v[0]) for v in tutto), "giorni_da_fare": restano, "ultimo_giorno": g, "partito": ora0,
                    "aggiornato": datetime.now(timezone.utc).isoformat(timespec="seconds"), **conti, "richieste_al_minuto": round(conti["richieste"] / durata * 60, 1),
                    "richieste_per_giorno": round(conti["richieste"] / (finiti + len(in_corso) / 2), 1), "ore_stimate_alla_fine": round(restano * durata / finiti / 3600, 1),
                    "MB_in_p233": round(mb, 1)}, indent=1))
                if mb > MASSIMO_MB or shutil.disk_usage(P).free < 2e9:
                    da_fare.clear()
                    print("spazio: scarico fermato a", round(mb), "MB", flush=True)
    print(time.strftime("%F %T"), "finito", conti, flush=True)


if __name__ == "__main__":
    main()
