"""Prova 365: quota del volume nelle coppie in Bitcoin. Per ora solo `scarica` e `conta` (nessun rendimento).

    python3 -m research.programma7.trecentosessantacinquesima scarica
    python3 -m research.programma7.trecentosessantacinquesima conta
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

from research.src import lettori as le
from research.src import vault

USCITA = vault.RADICE / "research" / "programma7" / "risultati_trecentosessantacinquesima"
DATI = vault.RADICE / "research" / "data" / "p365"
URL = "https://data-api.binance.vision/api/v3/klines?symbol={}&interval=1d&limit=1000&startTime={}&endTime={}"
DAL, AL = 18444, vault.GIORNO_FINE          # 1 luglio 2020 - 31 dicembre 2024
PRIMO, ULTIMO = 18631, 20087                # primo e ultimo lunedi con una posizione
MS = 86_400_000


def nome_base(colonna: str) -> str:
    return colonna.partition("_prima_del_")[0]


def sigle(colonna: str) -> list:
    """Punto 27 del metodo: la stessa sigla, poi senza il moltiplicatore davanti."""
    s = nome_base(colonna)[:-4]
    senza = [(s[len(p):], float(m)) for p, m in (("1000000", 1e6), ("1000", 1e3), ("1M", 1e6)) if s.startswith(p)]
    return [(s, 1.0)] + senza[:1]


def pannello():
    p = le.giornaliere()
    giorni = int(p["t0"]) + np.arange(p["close"].shape[0])
    return p, giorni


def piccole(p, giorni, lunedi: int, fino: int = 1) -> list:
    """Colonne dal 31o al 100o posto; la finestra di 30 giorni finisce `fino` giorni prima del lunedi."""
    f = lunedi - int(giorni[0]) - fino + 1
    v, c = p["quote_volume"][f - 30:f], p["close"][f - 30:f]
    ok = np.flatnonzero((np.isfinite(c) & (v > 0)).all(0))
    med = {j: round(float(np.median(v[:, j])), 12) for j in ok}
    ordine = sorted(med, key=lambda j: (-med[j], p["simboli"][j]))[:100]
    return [j for j in ordine[30:] if p["simboli"][j] != "BTCUSDT"]


def chiedi(simbolo: str, da: int) -> list | None:
    """Una richiesta; None se la coppia non esiste."""
    for prova in range(5):
        time.sleep(0.22)
        try:
            with urllib.request.urlopen(URL.format(simbolo, da * MS, (AL + 1) * MS - 1), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 400 and json.load(e).get("code") == -1121:
                return None
            if e.code in (418, 429):
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(2 ** prova)
    raise RuntimeError(f"nessuna risposta per {simbolo}")


def scarica() -> None:
    p, giorni = pannello()
    servono = set()
    for m in range(PRIMO, ULTIMO, 7):
        for fino in (1, 2):                 # le due letture dell'universo
            servono.update(piccole(p, giorni, m, fino))
    elenco = sorted({s for j in servono for s, _ in sigle(p["simboli"][j])} - {"BTC"})
    esiti, richieste = [], 0
    for s in elenco:
        file = DATI / f"{s}BTC.csv.gz"
        if not file.exists():
            righe, da = [], DAL
            while da <= AL:
                r = chiedi(f"{s}BTC", da)
                richieste += 1
                if not r:
                    break
                righe += [(int(k[0]) // MS, float(k[4]), float(k[7])) for k in r]
                if len(r) < 1000:
                    break
                da = righe[-1][0] + 1
            d = pd.DataFrame(righe, columns=["giorno", "chiusura_btc", "volume_btc"])
            assert d.empty or (d["giorno"].between(DAL, AL).all() and d["giorno"].is_unique)
            d.to_csv(file, index=False, compression={"method": "gzip", "mtime": 0})
        n = len(pd.read_csv(file))
        esiti.append((f"{s}BTC", n, hashlib.sha256(file.read_bytes()).hexdigest()))
    pd.DataFrame(esiti, columns=["coppia", "righe", "sha256"]).to_csv(USCITA / "impronte.csv", index=False)
    print(f"colonne che servono {len(servono)}, sigle chieste {len(elenco)}, con dati {sum(n > 0 for _, n, _ in esiti)}, richieste ora {richieste}")


def volumi(p, giorni, soglia=(0.9, 1.1)):
    """Volume in dollari della coppia in Bitcoin, sulle colonne del pannello; e l'elenco degli abbinamenti."""
    T, N = p["close"].shape
    btc = p["close"][:, p["simboli"].index("BTCUSDT")]
    out, note = np.zeros((T, N)), []
    vivi = p["quote_volume"] > 0
    for j, colonna in enumerate(p["simboli"]):
        for s, molt in sigle(colonna):
            file = DATI / f"{s}BTC.csv.gz"
            if s == "BTC" or not file.exists():
                continue
            d = pd.read_csv(file)
            i = d["giorno"].to_numpy(int) - int(giorni[0])
            d, i = d[(i >= 0) & (i < T)], i[(i >= 0) & (i < T)]
            usd = np.full(T, np.nan)
            usd[i] = d["chiusura_btc"].to_numpy() * btc[i]
            v = np.zeros(T)
            v[i] = d["volume_btc"].to_numpy() * btc[i]
            comuni = np.flatnonzero(vivi[:, j] & (v > 0))[:7]
            if not len(comuni):
                continue
            rapporti = usd[comuni] * molt / p["close"][comuni, j]      # prezzo del contratto diviso il multiplo
            med = float(np.median(rapporti))
            ok = soglia[0] <= med <= soglia[1]
            tutti = bool(((rapporti >= soglia[0]) & (rapporti <= soglia[1])).all())
            note.append((colonna, f"{s}BTC", len(comuni), round(med, 4), ok, tutti))
            if ok:
                out[:, j] = v
                break
    return out, pd.DataFrame(note, columns=["colonna", "coppia", "giorni", "rapporto", "accettata", "tutti_i_7"])


def segnale(p, v, giorni, lunedi: int, j: list, breve: int, prima: int) -> dict:
    f = lunedi - int(giorni[0])             # primo indice escluso: la domenica e' f-1
    a, b = v[f - breve - prima:f][:, j], p["quote_volume"][f - breve - prima:f][:, j]
    ok = ((a > 0) & (b > 0)).all(0)
    out = {}
    for k in np.flatnonzero(ok):
        q = [a[s, k].sum() / (a[s, k].sum() + b[s, k].sum()) for s in (slice(prima, None), slice(0, prima))]
        out[j[k]] = round(float(np.log(q[0]) - np.log(q[1])), 12)
    return out


def conta() -> None:
    p, giorni = pannello()
    v, abb = volumi(p, giorni)
    abb.to_csv(USCITA / "abbinamenti.csv", index=False)
    righe = []
    for fino in (1, 2):
        for m in range(PRIMO, ULTIMO, 7):
            j = piccole(p, giorni, m, fino)
            for nome, breve, prima in (("A", 7, 60), ("C", 28, 90)):
                s = segnale(p, v, giorni, m, j, breve, prima)
                k = len(s) // 5 if len(s) >= 25 else 0
                anno = int(pd.Timestamp(m, unit="D").year)
                righe.append((fino, nome, m, anno, len(j), len(s), k))
    d = pd.DataFrame(righe, columns=["universo_fino_a_d_meno", "versione", "settimana", "anno", "piccole", "con_segnale", "per_lato"])
    d.to_csv(USCITA / "conteggi.csv", index=False)
    g = d.groupby(["universo_fino_a_d_meno", "versione", "anno"])
    r = pd.DataFrame({"mediana_segnale": g["con_segnale"].median(), "minimo": g["con_segnale"].min(),
                      "settimane_25": g["per_lato"].apply(lambda x: int((x > 0).sum())),
                      "monete_sett_lato": g["per_lato"].sum(), "mediana_piccole": g["piccole"].median()})
    print(r.to_string())
    print("abbinate", int(abb["accettata"].sum()), "rifiutate", int((~abb["accettata"]).sum()),
          "diverse fra mediana e tutti i 7", int((abb["accettata"] != abb["tutti_i_7"]).sum()))


if __name__ == "__main__":
    {"scarica": scarica, "conta": conta}[sys.argv[1]]()
