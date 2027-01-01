"""I buchi dei dati già in casa, riempiti una volta sola con le candele e i tassi veri di Binance (1° gennaio 2027, backlog P82). Solo fino al 31 dicembre 2024.

Tre file accanto a questo, salvati in git; li unisce `research/src/lettori.py`, il pannello e i caricatori comuni non si toccano:
* `riempimenti_ore.csv.gz`: le candele a 1 ora dei giorni che hanno la giornaliera con scambi ma non tutte le 24 ore;
* `riempimenti_giorni.csv`: le giornaliere che il pannello non ha, in mezzo alla vita di una moneta o dopo l'ultima (un contratto regolato qualche giorno dopo l'ultimo file mensile);
* `riempimenti_funding.csv.gz`: i regolamenti veri dei giorni con scambi che nell'archivio mensile ne hanno meno dei vicini, o nessuno.

Uso, dalla radice: python3 -W ignore -m research.dati_nuovi.riempimenti [giorni|ore|funding] (le ore dopo i giorni)"""
import csv
import gzip
import io
import json
import sys
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from research.dati_nuovi import comune as c
from research.programma6 import seconda as sc
from research.programma7 import pannello_pieno
from research.src import vault

QUI = Path(__file__).resolve().parent
ARCHIVIO = "https://data.binance.vision/data/futures/um/daily/klines"
API = "https://www.binance.com/fapi/v1"
FINE = vault.GIORNO_FINE
passo = c.Passo(0.06)


def _righe_archivio(base: str, g: int) -> list:
    b = c.prendi(f"{ARCHIVIO}/{base}/1h/{base}-1h-{sc.data(g)}.zip", passo)
    if b is None:
        return []
    z = zipfile.ZipFile(io.BytesIO(b))
    return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0].isdigit()]


def _righe_api(simbolo: str, intervallo: str, da: int, a: int) -> list:
    """Le candele da ``da`` ad ``a`` (giorni dall'epoca, compresi); [] se Binance non conosce il simbolo."""
    try:
        r = c.js(f"{API}/klines?symbol={simbolo}&interval={intervallo}&startTime={da * 86_400_000}&endTime={(a + 1) * 86_400_000 - 1}&limit=1000", passo, prove=3)
    except RuntimeError as e:
        if "-> 400" in str(e):
            return []
        raise
    return r if isinstance(r, list) else []


def _ore_di_un_giorno(lavoro) -> tuple:
    colonna, base, g = lavoro
    r = _righe_archivio(base, g)
    fonte = "archivio"
    for simbolo in ((base + "SETTLED", base) if "_prima_del_" in colonna else (base, base + "SETTLED")) if len(r) < 24 else ():
        x = _righe_api(simbolo, "1h", g, g)
        if len(x) > len(r):
            r, fonte = x, simbolo
    return lavoro, [(colonna, int(x[0]) // 3_600_000, *map(float, x[1:5]), float(x[7])) for x in r], fonte


def ore() -> None:
    pan = pannello_pieno.sviluppo()
    lavori = []
    for j, n in enumerate(pan["simboli"]):
        g = np.flatnonzero(np.isfinite(pan["close"][:, j]) & (pan["quote_volume"][:, j] > 0)) + pan["t0"]
        if not len(g):
            continue
        o = vault.ore_sviluppo(n)
        base, dal, _ = sc.simbolo_base(n, pan["rilanci"])
        piene = {} if o.empty else o["close"].dropna().groupby(o["close"].dropna().index // 24).size().to_dict()
        lavori += [(n, base, int(x)) for x in g if piene.get(int(x), 0) < 24 and (dal is None or x >= dal)]
    f = QUI / "riempimenti_giorni.csv"                         # anche le ore dei giorni aggiunti dopo la fine del pannello
    lavori += [(r["colonna"], sc.simbolo_base(r["colonna"], pan["rilanci"])[0], int(r["giorno"])) for r in csv.DictReader(f.open())] if f.exists() else []
    f = QUI / "riempimenti_ore.csv.gz"                         # quello che c'è già non si riscarica
    prima = [(r["colonna"], int(r["ora"]), *(float(r[k]) for k in ("open", "high", "low", "close", "quote_volume"))) for r in csv.DictReader(io.StringIO(gzip.decompress(f.read_bytes()).decode()))] if f.exists() else []
    gia = {(r[0], r[1] // 24) for r in prima}
    lavori = [x for x in lavori if (x[0], x[2]) not in gia]
    print("giorni già in casa:", len(gia), "da riempire:", len(lavori), "monete:", len({x[0] for x in lavori}), flush=True)
    righe, conti = prima, {}
    with ThreadPoolExecutor(8) as ex:
        for (n, _, g), r, fonte in ex.map(_ore_di_un_giorno, lavori):
            righe += r
            k = "vuoto" if not r else fonte.replace(n.split("_prima_del_")[0], "interfaccia ") if fonte != "archivio" else fonte
            conti[k, len(r) == 24] = conti.get((k, len(r) == 24), 0) + 1
            if not r:
                print("  niente:", n, sc.data(g), flush=True)
    _scrivi("riempimenti_ore.csv.gz", ["colonna", "ora", "open", "high", "low", "close", "quote_volume"], righe)
    print("fonte e giorno intero:", conti, "righe", len(righe))


def _giornaliera_archivio(base: str, g: int) -> list:
    b = c.prendi(f"{ARCHIVIO}/{base}/1d/{base}-1d-{sc.data(g)}.zip", passo)
    if b is None:
        return []
    z = zipfile.ZipFile(io.BytesIO(b))
    return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0].isdigit()]


def giorni() -> None:
    """Le giornaliere che il pannello non ha: i giorni vuoti in mezzo alla vita di una moneta (se Binance ha una candela con scambi) e quelli dopo l'ultima, per i contratti finiti (al massimo 60, mai oltre il rilancio)."""
    pan, righe = pannello_pieno.sviluppo(), []
    dopo, mezzo = [], []
    for j, n in enumerate(pan["simboli"]):
        g = np.flatnonzero(np.isfinite(pan["close"][:, j]) & (pan["quote_volume"][:, j] > 0))
        if not len(g):
            continue
        base, _, al = sc.simbolo_base(n, pan["rilanci"])
        mezzo += [(n, base, int(k) + pan["t0"]) for k in range(g[0], g[-1]) if not np.isfinite(pan["close"][k, j])]
        ultimo = int(g[-1] + pan["t0"])
        if ultimo < FINE:
            dopo.append((n, base, ultimo, min(FINE, ultimo + 60, FINE if al is None else al - 1), float(pan["close"][g[-1], j])))

    def riga(n, x):
        return (n, int(x[0]) // 86_400_000, *map(float, x[1:5]), float(x[7]), float(x[10]))

    def uno(x):
        n, base, ultimo, fino, _ = x
        return x, {s: _righe_api(s, "1d", ultimo, fino) for s in ((base + "SETTLED",) if "_prima_del_" in n else (base, base + "SETTLED"))}

    def in_mezzo(x):
        n, base, g = x
        r = _giornaliera_archivio(base, g)
        for s in (base + "SETTLED", base):
            r = r or [y for y in _righe_api(s, "1d", g, g) if int(y[0]) // 86_400_000 == g]
        return x, [riga(n, y) for y in r if float(y[7]) > 0]
    with ThreadPoolExecutor(6) as ex:
        for (n, _, g), r in ex.map(in_mezzo, mezzo):
            righe += r
            if r:
                print(f"  {n}: {sc.data(g)} ritrovato, chiusura {r[0][5]}", flush=True)
        for (n, _, ultimo, _, chiusura), fonti in ex.map(uno, dopo):
            for s, r in fonti.items():
                stesso = [x for x in r if int(x[0]) // 86_400_000 == ultimo]
                altri = [x for x in r if int(x[0]) // 86_400_000 > ultimo and float(x[7]) > 0]
                if stesso and abs(float(stesso[0][4]) / chiusura - 1) < 1e-6 and altri:      # lo stesso contratto: l'ultima chiusura è identica
                    righe += [riga(n, x) for x in altri]
                    print(f"  {n}: pannello fino al {sc.data(ultimo)} a {chiusura}; altri {len(altri)} giorni da {s}, ultimo {sc.data(int(altri[-1][0]) // 86_400_000)} a {altri[-1][4]}", flush=True)
                    break
    print("contratti finiti controllati:", len(dopo), "giorni vuoti in mezzo:", len(mezzo), "ritrovati:", sum(1 for r in righe if (r[0], r[1]) in {(n, g) for n, _, g in mezzo}))
    _scrivi("riempimenti_giorni.csv", ["colonna", "giorno", "open", "high", "low", "close", "quote_volume", "taker_buy_quote_volume"], righe)


def funding() -> None:
    """I regolamenti che l'archivio mensile non ha: ogni giorno con scambi che ne ha meno dei giorni vicini (o nessuno). Il giorno di tenuta g paga quelli dopo le 00:00 di g fino alle 00:00 del giorno dopo."""
    pan, righe, mancano = pannello_pieno.sviluppo(), [], {}
    f = QUI / "riempimenti_giorni.csv"
    altri = {}
    for r in csv.DictReader(f.open()) if f.exists() else ():
        altri.setdefault(r["colonna"], set()).add(int(r["giorno"]))
    for j, n in enumerate(pan["simboli"]):
        vivi = set((np.flatnonzero(np.isfinite(pan["close"][:, j]) & (pan["quote_volume"][:, j] > 0)) + pan["t0"]).tolist()) | altri.get(n, set())
        if not vivi:
            continue
        base = sc.simbolo_base(n, pan["rilanci"])[0]
        ts = sc._regolamenti(base, api=False)[0]["ts"].to_numpy(np.int64)
        quanti = Counter(((ts // 60_000 - 1) // 1440).tolist())
        g = sorted(vivi)
        voluti = {x for k, x in enumerate(g) if quanti[x] < np.median([quanti[y] for y in g[max(0, k - 7):k + 8]]) or not quanti[x]}
        if not voluti:
            continue
        trovati = {}
        for s in (base, base + "SETTLED"):
            da, fine = min(voluti) * 86_400_000 + 1, min(max(voluti) + 1, FINE + 1) * 86_400_000 + 60_000
            while da < fine:
                try:
                    r = c.js(f"{API}/fundingRate?symbol={s}&startTime={da}&endTime={fine}&limit=1000", passo, prove=3) or []
                except RuntimeError as e:
                    if "-> 400" not in str(e):
                        raise
                    r = []
                trovati.update({int(x["fundingTime"]): float(x["fundingRate"]) for x in r})
                if len(r) < 1000:
                    break
                da = int(r[-1]["fundingTime"]) + 1
        gia = set((ts // 60_000).tolist())
        buoni = {t: v for t, v in trovati.items() if (t // 60_000 - 1) // 1440 in voluti and t < (FINE + 1) * 86_400_000 and t // 60_000 not in gia}
        righe += [(n, t, v) for t, v in sorted(buoni.items())]
        vuoti = {x for x in voluti if not quanti[x]} - {(t // 60_000 - 1) // 1440 for t in buoni}
        if buoni or vuoti:
            mancano[n] = {"regolamenti aggiunti": len(buoni), "giorni ancora senza nessuno": [sc.data(x) for x in sorted(vuoti)][:5]}
    _scrivi("riempimenti_funding.csv.gz", ["colonna", "ts", "tasso"], righe)
    print(json.dumps(mancano, ensure_ascii=False))


def _scrivi(nome: str, testa: list, righe: list) -> None:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(testa)
    w.writerows(sorted(righe))
    (QUI / nome).write_bytes(gzip.compress(b.getvalue().encode(), mtime=0) if nome.endswith(".gz") else b.getvalue().encode())
    print("scritto", nome, len(righe), "righe", flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or ("giorni", "ore", "funding"):
        {"ore": ore, "giorni": giorni, "funding": funding}[k]()
