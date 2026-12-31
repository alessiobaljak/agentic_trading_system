"""Prova 279: legge i file giornalieri GKG 1.0 di GDELT in memoria e tiene solo le somme del giorno per paese.

Uso: python3 scarica.py prova AAAA-MM-GG   (legge un file e ne misura tempo e peso, non salva)
     python3 scarica.py tutto [minuti]     (due file insieme al massimo; riprende da dove era; si ferma dopo i minuti dati)
Il file di avanzamento sono le righe gia' scritte in dati/p279/giornaliero.csv (una per giorno)."""
import csv
import email.utils
import hashlib
import base64
import io
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from pathlib import Path
import pandas as pd

DATI = Path(__file__).resolve().parent.parent / "dati" / "p279"
USCITA = DATI / "giornaliero.csv"
ERRORI = DATI / "errori.txt"
AGENTE = {"User-Agent": "ricerca-azioni contatto@example.com"}
PAESI = ["US", "UK", "CA", "GM", "FR", "JA", "AS", "IT", "SP", "NL", "SZ", "SW", "HK", "SN"]
INIZIO, FINE = "2013-04-01", "2024-12-30"
CAMPI = ["data", "stato", "byte", "ultima_modifica_utc", "righe", "righe_scartate", "righe_altra_data"] + [
    f"{k}_{p}" for p in PAESI for k in ("s", "n", "se", "ne")]


def scarica(giorno: str):
    url = f"https://data.gdeltproject.org/gkg/{giorno.replace('-', '')}.gkg.csv.zip"
    ultimo = None
    for tentativo in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=120) as r:
                corpo = r.read()
                lunghezza = r.headers.get("Content-Length")
                if lunghezza and int(lunghezza) != len(corpo):
                    raise IOError("file troncato")
                for voce in (r.headers.get_all("x-goog-hash") or []):
                    for pezzo in voce.split(","):
                        if pezzo.strip().startswith("md5="):
                            if base64.b64encode(hashlib.md5(corpo).digest()).decode() != pezzo.strip()[4:]:
                                raise IOError("impronta diversa")
                lm = email.utils.parsedate_to_datetime(r.headers["Last-Modified"]).strftime("%Y-%m-%dT%H:%M:%SZ")
                return corpo, lm
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, ""
            ultimo = e
        except Exception as e:
            ultimo = e
        time.sleep(5 * (tentativo + 1))
    raise RuntimeError(f"{giorno}: {type(ultimo).__name__} {ultimo}")


def somma(corpo: bytes, giorno: str) -> dict:
    indice = {p.encode(): i for i, p in enumerate(PAESI)}
    s = [0.0] * 14; n = [0] * 14; se = [0.0] * 14; ne = [0] * 14
    righe = scartate = altra = 0
    atteso = giorno.replace("-", "").encode()
    with zipfile.ZipFile(io.BytesIO(corpo)) as z:
        nomi = z.namelist()
        if len(nomi) != 1:
            raise RuntimeError(f"{giorno}: {len(nomi)} file nello zip")
        with z.open(nomi[0]) as grezzo, io.BufferedReader(grezzo, 1 << 20) as f:
            testa = f.readline().rstrip(b"\r\n").split(b"\t")
            i_d, i_n, i_th, i_l, i_t = (testa.index(c) for c in (b"DATE", b"NUMARTS", b"THEMES", b"LOCATIONS", b"TONE"))
            larghezza = len(testa)
            for linea in f:
                c = linea.rstrip(b"\r\n").split(b"\t")
                righe += 1
                if len(c) != larghezza:
                    scartate += 1
                    continue
                try:
                    peso = int(c[i_n]); tono = float(c[i_t].split(b",", 1)[0])
                except ValueError:
                    scartate += 1
                    continue
                if c[i_d] != atteso:
                    altra += 1
                if not c[i_l]:
                    continue
                trovati = set()
                for luogo in c[i_l].split(b";"):
                    q = luogo.split(b"#", 3)
                    if len(q) > 2:
                        k = indice.get(q[2])
                        if k is not None:
                            trovati.add(k)
                if not trovati:
                    continue
                temi = c[i_th]
                econ = temi.startswith(b"ECON_") or b";ECON_" in temi
                v = tono * peso
                for k in trovati:
                    s[k] += v; n[k] += peso
                    if econ:
                        se[k] += v; ne[k] += peso
    out = {"righe": righe, "righe_scartate": scartate, "righe_altra_data": altra}
    for i, p in enumerate(PAESI):
        out.update({f"s_{p}": round(s[i], 4), f"n_{p}": n[i], f"se_{p}": round(se[i], 4), f"ne_{p}": ne[i]})
    return out


def uno(giorno: str) -> dict:
    corpo, lm = scarica(giorno)
    if corpo is None:
        return {"data": giorno, "stato": "manca", "byte": 0}
    riga = {"data": giorno, "byte": len(corpo), "ultima_modifica_utc": lm}
    try:
        riga.update(somma(corpo, giorno)); riga["stato"] = "letto"
    except zipfile.BadZipFile:
        riga["stato"] = "rotto"
    return riga


def tutto(minuti: float):
    DATI.mkdir(parents=True, exist_ok=True)
    fatti = set()
    if USCITA.exists():
        fatti = set(pd.read_csv(USCITA, usecols=["data"])["data"])
    da_fare = [f"{g:%Y-%m-%d}" for g in pd.date_range(INIZIO, FINE) if f"{g:%Y-%m-%d}" not in fatti]
    print(f"da leggere {len(da_fare)}, gia' letti {len(fatti)}", flush=True)
    nuovo = not USCITA.exists()
    t0 = time.time(); letti = errori = 0; coda = iter(da_fare)
    with open(USCITA, "a", newline="") as f, ProcessPoolExecutor(max_workers=2) as gruppo:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        aperti = {}
        for g in coda:
            aperti[gruppo.submit(uno, g)] = g
            if len(aperti) == 2:
                break
        while aperti:
            pronti, _ = wait(list(aperti), return_when=FIRST_COMPLETED)
            for p in pronti:
                g = aperti.pop(p)
                try:
                    w.writerow(p.result()); f.flush(); letti += 1
                except Exception as e:
                    errori += 1
                    with open(ERRORI, "a") as fe:
                        fe.write(f"{g}\t{e}\n")
                if letti % 200 == 0 and letti:
                    print(f"letti {letti}, errori {errori}, secondi {time.time() - t0:.0f}, ultimo {g}", flush=True)
                if errori < 30 and time.time() - t0 < minuti * 60:
                    g2 = next(coda, None)
                    if g2:
                        aperti[gruppo.submit(uno, g2)] = g2
    print(f"fine giro: letti {letti}, errori {errori}, secondi {time.time() - t0:.0f}")


if __name__ == "__main__":
    if sys.argv[1] == "prova":
        t0 = time.time(); corpo, lm = scarica(sys.argv[2]); t1 = time.time(); r = somma(corpo, sys.argv[2]); t2 = time.time()
        print(f"byte {len(corpo)} scarico {t1 - t0:.1f}s lettura {t2 - t1:.1f}s righe {r['righe']} scartate {r['righe_scartate']} altra data {r['righe_altra_data']}")
        print({p: (r[f"n_{p}"], round(r[f"s_{p}"] / max(1, r[f"n_{p}"]), 3), r[f"ne_{p}"]) for p in ("US", "UK", "HK", "SN")})
    else:
        tutto(float(sys.argv[2]) if len(sys.argv) > 2 else 115)
