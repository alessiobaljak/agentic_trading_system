"""Prova 362: quota del volume su Coinbase (regole: TRECENTOSESSANTADUESIMA.md).

    python3 -m research.programma7.trecentosessantaduesima scarica
    python3 -m research.programma7.trecentosessantaduesima conta
    python3 -m research.programma7.trecentosessantaduesima calcola
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from datetime import date, timedelta

import numpy as np
import pandas as pd
import requests

from research.src import lettori as le
from research.src import vault

DATI = vault.RADICE / "research" / "data" / "p362"
RIS = vault.RADICE / "research" / "programma7" / "risultati_trecentosessantaduesima"
URL = "https://api.exchange.coinbase.com/products"
DAL, AL = date(2020, 7, 1), date(2024, 12, 31)      # date comprese; mai oltre
PAUSA = 0.22                                         # meno di 5 richieste al secondo
EPOCA = date(1970, 1, 1)


def sigla(colonna: str) -> tuple:
    """(sigla di Coinbase, multiplo) di una colonna del pannello (punto 27 del metodo)."""
    s = colonna.partition("_prima_del_")[0].removesuffix("USDT")
    m = re.match(r"^(1000000|1000|1M)(?=[A-Z])", s)
    if not m:
        return s, 1
    return s[m.end():], 1000 if m[1] == "1000" else 1_000_000


def _chiedi(s, url, conto, **par):
    for giro in range(6):
        time.sleep(PAUSA)
        conto["richieste"] += 1
        try:
            r = s.get(url, params=par, timeout=30)
        except requests.RequestException:
            time.sleep(2 * (giro + 1))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        time.sleep(2 * (giro + 1))
    raise RuntimeError(f"nessuna risposta da {url}")


def scarica(dal: date = DAL, al: date = AL) -> None:
    assert al <= AL, "dal 2025 in poi solo a prova aperta"
    DATI.mkdir(parents=True, exist_ok=True)
    RIS.mkdir(parents=True, exist_ok=True)
    s, conto = requests.Session(), {"richieste": 0}
    s.headers["User-Agent"] = "ricerca"
    prodotti = _chiedi(s, URL, conto)
    usd = {p["base_currency"] for p in prodotti if p["quote_currency"] == "USD"}
    nostre = sorted({sigla(n)[0] for n in le.giornaliere()["simboli"] if "(" not in n})
    da_fare = [x for x in nostre if x in usd]
    for x in da_fare:
        f = DATI / f"{x}.csv"
        if f.exists():
            continue
        righe, d = {}, dal
        while d <= al:
            fine = min(al, d + timedelta(days=299))
            out = _chiedi(s, f"{URL}/{x}-USD/candles", conto, granularity=86400,
                          start=f"{d}T00:00:00Z", end=f"{fine}T00:00:00Z")
            for t, low, high, op, close, vol in out or []:
                g = int(t) // 86400
                if (d - EPOCA).days <= g <= (fine - EPOCA).days:
                    righe[g] = (low, high, op, close, vol)
            d = fine + timedelta(days=1)
        pd.DataFrame([(g, *v) for g, v in sorted(righe.items())],
                     columns=["giorno", "low", "high", "open", "close", "volume"]).to_csv(f, index=False)
    imp = [(x, len(pd.read_csv(DATI / f"{x}.csv")), hashlib.sha256((DATI / f"{x}.csv").read_bytes()).hexdigest()) for x in da_fare]
    pd.DataFrame(imp, columns=["sigla", "righe", "sha256"]).to_csv(RIS / "impronte.csv", index=False)
    (RIS / "scarico.json").write_text(json.dumps({"dal": str(dal), "al": str(al), "richieste_ultimo_giro": conto["richieste"],
        "sigle_nostre": len(nostre), "con_coppia_usd": len(da_fare), "con_dati": sum(r > 0 for _, r, _ in imp)}, indent=1))
    print((RIS / "scarico.json").read_text())


def coinbase(pan: dict, controllo: str) -> tuple:
    """Giorni x monete: volume in dollari e chiusura corretta per il multiplo. ``controllo``: nessuno, mediana, tutti."""
    T, N = pan["close"].shape
    t0 = int(pan["t0"])
    vol, chiu = np.zeros((T, N)), np.full((T, N), np.nan)
    esito = {}
    for j, n in enumerate(pan["simboli"]):
        x, m = sigla(n)
        f = DATI / f"{x}.csv"
        if "(" in n or not f.exists():
            continue
        d = pd.read_csv(f)
        i = d["giorno"].to_numpy(int) - t0
        ok = (i >= 0) & (i < T)
        d, i = d[ok], i[ok]
        v, c = np.zeros(T), np.full(T, np.nan)
        v[i], c[i] = d["volume"] * d["close"], d["close"] * m
        comuni = np.flatnonzero((v > 0) & (pan["quote_volume"][:, j] > 0))
        if not len(comuni):
            continue
        r = c[comuni[:7]] / pan["close"][comuni[:7], j]
        dentro = {"nessuno": True, "mediana": 0.9 <= np.median(r) <= 1.1,
                  "tutti": bool(((r >= 0.9) & (r <= 1.1)).all())}
        tutto = c[comuni] / pan["close"][comuni, j]
        esito[n] = {"accettata": bool(dentro[controllo]), "mediana7": float(np.median(r)), "tutti7": bool(dentro["tutti"]),
                    "giorni_comuni": len(comuni), "giorni_fuori_dopo": int(((tutto < 0.9) | (tutto > 1.1)).sum())}
        if dentro[controllo]:
            vol[:, j], chiu[:, j] = v, c
    return vol, chiu, esito


LUNEDI = ((date(2021, 1, 4) - EPOCA).days, (date(2024, 12, 23) - EPOCA).days)   # prima e ultima decisione


def segnali(pan, vcb, breve, lunga, fino_a_sabato=False, lunedi=LUNEDI):
    """Per ogni lunedì: (giorno, indici delle monete dell'universo con il segnale, segnale)."""
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    qv = np.nan_to_num(pan["quote_volume"])
    ha = np.isfinite(pan["close"]) & (qv > 0)
    nomi = pan["simboli"]
    for g in range(lunedi[0], lunedi[1] + 1, 7):
        i = g - t0                                   # il lunedì: si usano i giorni prima di i
        fine = i - 1 if fino_a_sabato else i
        amm = np.flatnonzero(ha[fine - 30:fine].all(0))
        med = np.round(np.median(qv[fine - 30:fine][:, amm], axis=0), 12)
        uni = amm[sorted(range(len(amm)), key=lambda k: (-med[k], nomi[amm[k]]))][:100]
        n = breve + lunga
        buone = uni[(ha[i - n:i][:, uni] & (vcb[i - n:i][:, uni] > 0)).all(0)]
        q = []
        for a, b in ((i - breve, i), (i - n, i - breve)):
            c, p = vcb[a:b][:, buone].sum(0), qv[a:b][:, buone].sum(0)
            q.append(c / (c + p))
        yield g, uni, buone, np.log(q[0]) - np.log(q[1])


def conta() -> None:
    pan = le.giornaliere()
    assert int(pan["t0"]) + pan["close"].shape[0] - 1 <= vault.GIORNO_FINE
    nomi = pan["simboli"]
    righe, coppie = [], {}
    for controllo in ("nessuno", "mediana", "tutti"):
        vcb, _, esito = coinbase(pan, controllo)
        coppie[controllo] = esito
        for ver, b, l in (("AB", 7, 60), ("C", 28, 90)):
            for sab in (False, True):
                for g, uni, buone, s in segnali(pan, vcb, b, l, sab):
                    n = len(buone)
                    k = n // 5 if n >= 25 else 0
                    ordine = sorted(range(n), key=lambda h: (-round(float(s[h]), 12), nomi[buone[h]]))
                    su = [nomi[buone[h]] for h in ordine[:k]]
                    giu = [nomi[buone[h]] for h in ordine[n - k:]] if k else []
                    righe.append((controllo, ver, "sabato" if sab else "domenica", (EPOCA + timedelta(g)).year, g, len(uni), n, k,
                                  int("BTCUSDT" in su), int("BTCUSDT" in giu), len(set(np.round(s, 12))) < n))
    d = pd.DataFrame(righe, columns=["controllo", "ver", "universo_fino", "anno", "settimana", "universo", "con_segnale",
                                     "per_lato", "btc_su", "btc_giu", "parita"])
    d.to_csv(RIS / "conteggi_settimane.csv", index=False)
    r = d.groupby(["controllo", "ver", "universo_fino", "anno"]).agg(
        mediana=("con_segnale", "median"), minimo=("con_segnale", "min"), settimane=("settimana", "size"),
        con_25=("per_lato", lambda x: int((x > 0).sum())), monete_sett_2lati=("per_lato", lambda x: int(2 * x.sum())),
        btc_su=("btc_su", "sum"), btc_giu=("btc_giu", "sum"), parita=("parita", "sum"))
    r.to_csv(RIS / "conteggi.csv")
    pd.DataFrame(coppie["mediana"]).T.to_csv(RIS / "abbinamento.csv")
    e = coppie["mediana"]
    print("colonne con candele:", len(e), "scartate (mediana):", [(n, round(v["mediana7"], 3)) for n, v in e.items() if not v["accettata"]])
    print("scartate con 'tutti i 7' ma non con la mediana:", [n for n, v in e.items() if v["accettata"] and not v["tutti7"]])
    print("accettate con giorni fuori 0,9-1,1 dopo:", {n: v["giorni_fuori_dopo"] for n, v in e.items() if v["accettata"] and v["giorni_fuori_dopo"]})
    x = r.xs("domenica", level="universo_fino")
    for c in ("mediana", "nessuno"):
        for v in ("AB", "C"):
            y = x.loc[(c, v)]
            print(c, v, "mediane", [float(a) for a in y["mediana"]], "con25", list(y["con_25"]), "monete-sett", list(y["monete_sett_2lati"]),
                  "btc su/giu", list(y["btc_su"]), list(y["btc_giu"]))


def calcola() -> None:
    from research.programma7 import trecentosessantaduesima_conto as c
    c.calcola()


if __name__ == "__main__":
    {"scarica": scarica, "conta": conta, "calcola": calcola}[sys.argv[1]]()
