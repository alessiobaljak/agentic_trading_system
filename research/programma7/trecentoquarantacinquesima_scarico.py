"""Prova 345: universo mensile e scarico delle candele a 1 minuto (pronti e contratto) da data.binance.vision, fino al 31 dicembre 2024.
Un file compresso alla volta per filo, in memoria; si salvano solo le colonne che servono in `research/data/p345/<CONTRATTO>/<AAAA-MM>.npz`
(griglia di minuti: ultimo giorno del mese prima, mese, primo giorno del mese dopo; i bordi dai file di un giorno). Riprendibile; impronte in
`risultati_trecentoquarantacinquesima/scarico.jsonl`. Si ferma se il totale scaricato supera 5 GB.
Uso: python3 -m research.programma7.trecentoquarantacinquesima_scarico [universo]"""
import hashlib
import io
import json
import re
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.programma6 import seconda as sc
from research.programma6.esclusi import ESCLUSI
from research.programma6.trentesima import STABILI as STABILI_30
from research.src import vault

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "p345"
RIS = Path(__file__).resolve().parent / "risultati_trecentoquarantacinquesima"
INDICE, FILE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision", "https://data.binance.vision/"
FINE_MS = 1735689600000                                # 1° gennaio 2025, escluso
TETTO = 5 * 10**9
STABILI = {b + "USDT" for b in ("USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "EUR", "GBP", "UST") + STABILI_30}
POSIZIONI = slice(60, 85)                              # dalla 61 alla 85
GIORNI_MIN = 25
SES = requests.Session()
SES.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=8))
LUCCHETTO = threading.Lock()
PRONTI, CONTRATTI = "data/spot/{p}/klines/{s}/1m/{s}-1m-{q}.zip", "data/futures/um/{p}/klines/{s}/1m/{s}-1m-{q}.zip"


def chiedi(url, **p):
    for k in range(5):
        try:
            r = SES.get(url, params=p or None, timeout=60)
            if r.status_code in (200, 404):
                return r
        except requests.RequestException:
            pass
        time.sleep(1 + 2 * k)
    raise RuntimeError(f"non risponde: {url}")


def pronti_di(contratto):
    """(simbolo a pronti, moltiplicatore) del contratto: «1000X» si abbina a X."""
    m = re.match(r"^(1000000|1000|1M)(?=[A-Z])", contratto)
    if not m:
        return contratto, 1
    return contratto[m.end():], 1_000_000 if m.group(1) in ("1000000", "1M") else 1000


def mesi_pronti(simbolo, cache={}):
    if simbolo not in cache:
        t = chiedi(INDICE, prefix=f"data/spot/monthly/klines/{simbolo}/1m/").text
        cache[simbolo] = set(re.findall(r"-1m-(\d{4}-\d{2})\.zip<", t))
    return cache[simbolo]


def universo():
    """mese -> lista di (contratto, pronti, moltiplicatore, posizione, volume mediano), scelti solo con il mese prima."""
    pan = vault.pannello_sviluppo()
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    giorni = pd.to_datetime((np.arange(T) + t0) * 86400, unit="s").strftime("%Y-%m")
    fuori = set(ESCLUSI) | set(pan["non_monete"]) | STABILI
    righe = []
    for mese in pd.period_range("2021-01", "2024-12", freq="M"):
        i = np.flatnonzero(giorni == str(mese - 1))
        c, v = pan["close"][i], pan["quote_volume"][i]
        cand = {}
        for j, col in enumerate(pan["simboli"]):
            ok = np.isfinite(c[:, j])
            base = sc.simbolo_base(col)[0]
            if ok.sum() >= GIORNI_MIN and base.endswith("USDT") and base not in fuori and pronti_di(base)[0] not in fuori:
                cand[base] = float(np.median(v[ok, j]))
        pos = 0
        for s, vol in sorted(cand.items(), key=lambda x: (-x[1], x[0])):
            spot, molt = pronti_di(s)
            if str(mese - 1) not in mesi_pronti(spot):
                continue
            if POSIZIONI.start <= pos < POSIZIONI.stop:
                righe.append((str(mese), s, spot, molt, pos + 1, vol))
            pos += 1
            if pos >= POSIZIONI.stop:
                break
    u = pd.DataFrame(righe, columns=["mese", "contratto", "pronti", "moltiplicatore", "posizione", "volume_mediano"])
    RIS.mkdir(parents=True, exist_ok=True)
    u.to_csv(RIS / "universo.csv", index=False)
    return u


def leggi(percorso, col):
    """Le candele di un file compresso (solo le colonne `col`), con l'impronta; None se il file non c'e'."""
    r = chiedi(FILE + percorso)
    if r.status_code == 404:
        return None, None, 0
    z = zipfile.ZipFile(io.BytesIO(r.content))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=col, low_memory=False)
    d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
    ms = d[0].to_numpy(np.int64)
    ms = np.where(ms > 10**14, ms // 1000, ms)          # microsecondi (pronti dal 2025)
    d[0] = ms
    return d[d[0] < FINE_MS], hashlib.sha256(r.content).hexdigest(), len(r.content)


def uno(mese, contratto, spot):
    p = pd.Period(mese, "M")
    da = p.start_time - pd.Timedelta(days=1)
    a = min(p.end_time.normalize() + pd.Timedelta(days=2), pd.Timestamp("2025-01-01"))
    m0, m1 = int(da.timestamp()) // 60, int(a.timestamp()) // 60
    parti = [("monthly", mese), ("daily", str(da.date()))]
    if p.end_time < pd.Timestamp("2024-12-31"):
        parti.append(("daily", str((p + 1).start_time.date())))
    griglia, impronte, byte = {}, {}, 0
    for pref, modello, sim, col in (("p", PRONTI, spot, [0, 1, 2, 3, 4, 7]), ("c", CONTRATTI, contratto, [0, 1, 2, 3, 4])):
        arr = np.full((len(col) - 1, m1 - m0), np.nan)
        for periodo, q in parti:
            percorso = modello.format(p=periodo, s=sim, q=q)
            d, h, n = leggi(percorso, col)
            if d is None:
                impronte[percorso] = None
                continue
            impronte[percorso], byte = h, byte + n
            i = d[0].to_numpy(np.int64) // 60_000 - m0
            k = (i >= 0) & (i < m1 - m0)
            arr[:, i[k]] = d[col[1:]].to_numpy().T[:, k]
        griglia[pref] = arr
    f = DATI / contratto / f"{mese}.npz"
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, m0=m0, pronti=griglia["p"], contratto=griglia["c"])
    tmp.replace(f)
    riga = {"mese": mese, "contratto": contratto, "pronti": spot, "byte_scaricati": byte, "byte_salvati": f.stat().st_size,
            "sha256_npz": hashlib.sha256(f.read_bytes()).hexdigest(), "sha256_zip": impronte}
    with LUCCHETTO, (RIS / "scarico.jsonl").open("a") as out:
        out.write(json.dumps(riga) + "\n")
    return byte


def main():
    u = pd.read_csv(RIS / "universo.csv") if (RIS / "universo.csv").exists() else universo()
    print("universo: righe", len(u), "contratti", u.contratto.nunique(), "mesi", u.mese.nunique(), flush=True)
    if "universo" in sys.argv:
        return
    fatti, totale = set(), 0
    if (RIS / "scarico.jsonl").exists():
        for r in map(json.loads, (RIS / "scarico.jsonl").open()):
            totale += r["byte_scaricati"]
            if (DATI / r["contratto"] / f"{r['mese']}.npz").exists():
                fatti.add((r["mese"], r["contratto"]))
    da_fare = [x for x in zip(u.mese, u.contratto, u.pronti) if x[:2] not in fatti]
    print("gia' fatti", len(fatti), "da fare", len(da_fare), flush=True)
    t, salvati = time.time(), 0
    with ThreadPoolExecutor(4) as ex:
        for k in range(0, len(da_fare), 20):
            if totale > TETTO:
                raise SystemExit(f"FERMO: scaricati {totale / 1e9:.2f} GB, oltre i 5 GB")
            totale += sum(ex.map(lambda x: uno(*x), da_fare[k:k + 20]))
            salvati = sum(f.stat().st_size for f in DATI.rglob("*.npz"))
            if salvati > TETTO:
                raise SystemExit(f"FERMO: salvati {salvati / 1e9:.2f} GB, oltre i 5 GB")
            print(f"{k + len(da_fare[k:k + 20])}/{len(da_fare)} scaricati {totale / 1e9:.2f} GB su disco {salvati / 1e9:.2f} GB "
                  f"{time.time() - t:.0f}s", flush=True)
    print("FINITO", f"{totale / 1e9:.2f} GB scaricati, {salvati / 1e9:.2f} GB su disco")


if __name__ == "__main__":
    main()
