"""Prova 185 (CENTOTTANTACINQUESIMA.md, regole in f78610e): F5 con la folla che paga (funding contro interesse aperto in dollari su dollari scambiati).

Periodo chiuso (research/VAULT.md): dati solo con research/src/vault.py, serie salvate dopo vault.controlla_serie, niente dal 1 gennaio 2025.

Uso (dalla radice del repo):
    python3 -m research.programma7.centottantacinquesima scarico     # scarica i file metrics necessari (fuori da git), in sola lettura dei file
    python3 -m research.programma7.centottantacinquesima cancello    # il cancello 0: conteggio delle monete con l'interesse aperto per ogni lunedi'
Se il cancello 0 passa, le varianti A e B (funzione `varianti`, non ancora scritta: il cancello 0 e' il primo passo).
"""
from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_centottantacinquesima"
DATI = RADICE / "research" / "data" / "p7oi"
ID = "centottantacinquesima"
SEME = 185
PRIMO_LUNEDI_DATI = 18630 + 0  # segnaposto non usato (il primo lunedi' F5 e' se.INIZIO, 4 gennaio 2021)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def contesto():
    """Pannello di sviluppo (vault), settimane, universo di F5 per lunedi'."""
    from research.programma6 import terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    return pan, ps


def giorni_che_servono(pan, ps) -> dict:
    """{simbolo di base: giorni}: per ogni lunedi' di F5 dal 4 gennaio 2021 e per ogni moneta del suo universo, i 7 giorni dal lunedi' - 7 al lunedi'
    (il valore delle 00:00 di ognuno dei 7 giorni fino alle 00:00 del lunedi' compreso: lettura 1 in fondo al rapporto). Mai oltre GIORNO_FINE."""
    from research.programma6 import seconda as sc, sesta as se
    from research.src import vault
    out = {}
    for k, L in enumerate(ps["lunedi"]):
        if L < se.INIZIO or L + 6 > vault.GIORNO_FINE:
            continue
        for j in np.flatnonzero(ps["U"][k]):
            base, dal, al = sc.simbolo_base(ps["simboli"][j], pan.get("rilanci"))
            for g in range(int(L) - 6, int(L) + 1):
                if (dal is None or g >= dal) and (al is None or g < al) and g <= vault.GIORNO_FINE:
                    out.setdefault(base, set()).add(g)
    return out


def _un_giorno(s: str, g: int):
    from research.programma5.strumenti.scarico import BASE, _prendi
    from research.programma6 import seconda as sc
    from research.src.dati import leggi_checksum
    nome = f"{s}-metrics-{sc.data(g)}.zip"
    chiave = f"data/futures/um/daily/metrics/{s}/{nome}"
    grezzo = _prendi(BASE + chiave)
    if grezzo is None:
        return g, None, None
    somma = _prendi(BASE + chiave + ".CHECKSUM")
    impronta = hashlib.sha256(grezzo).hexdigest()
    if somma is not None and leggi_checksum(somma, chiave) != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {chiave}")
    try:
        with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        v = pd.to_numeric(df["sum_open_interest_value"], errors="coerce")
        t = pd.to_datetime(df["create_time"], utc=True, errors="coerce")
        prima = float(v.iloc[0]) if len(v) and pd.notna(v.iloc[0]) else np.nan
        ora0 = int(t.iloc[0].hour * 60 + t.iloc[0].minute) if len(t) else -1
        return g, {"oi00": prima, "minuto_prima_riga": ora0, "righe": int(len(df))}, f"{nome} {impronta}"
    except Exception:                                    # file vuoto o senza colonne: si conta ma non si usa
        return g, None, f"{nome} {impronta}"


def _una_moneta(s: str, giorni: set) -> dict:
    DATI.mkdir(parents=True, exist_ok=True)
    dest = DATI / f"{s}.pkl"
    fatto = pd.read_pickle(dest) if dest.exists() else pd.DataFrame()
    fatti = set(fatto.index) | (set(pd.read_pickle(DATI / f"{s}.provati.pkl")) if (DATI / f"{s}.provati.pkl").exists() else set())
    da_fare = sorted(g for g in giorni if g not in fatti)
    with ThreadPoolExecutor(max_workers=6) as ex:
        esiti = list(ex.map(lambda g: _un_giorno(s, g), da_fare))
    righe = {g: r for g, r, _ in esiti if r}
    nuovi = pd.DataFrame.from_dict(righe, orient="index") if righe else pd.DataFrame()
    tutto = pd.concat([fatto, nuovi]).sort_index() if len(nuovi) else fatto
    if len(tutto):
        tutto.to_pickle(dest)
    pd.to_pickle(sorted(fatti | set(da_fare)), DATI / f"{s}.provati.pkl")          # anche i giorni senza file (404): non si richiedono ancora
    with open(DATI / "impronte.txt", "a") as f:
        for _, _, x in esiti:
            if x:
                f.write(x + "\n")
    return {"nuovi": len(righe), "provati": len(da_fare)}


def scarico() -> int:
    pan, ps = contesto()
    servono = giorni_che_servono(pan, ps)
    simboli = sorted(servono)
    print(f"[scarico] {len(simboli)} monete, {sum(len(v) for v in servono.values())} giorni", flush=True)
    t0 = time.time()
    tot = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for s, r in zip(simboli, ex.map(lambda x: _una_moneta(x, servono[x]), simboli)):
            tot += r["nuovi"]
            print(f"[scarico] {s}: nuovi {r['nuovi']} su {r['provati']} chiesti ({time.time() - t0:.0f}s, totale {tot})", flush=True)
    imp = sorted(set((DATI / "impronte.txt").read_text().splitlines())) if (DATI / "impronte.txt").exists() else []
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "impronte_scarico.json").write_text(json.dumps({"file": len(imp), "sha256_elenco": hashlib.sha256("\n".join(imp).encode()).hexdigest(),
                                                           "elenco_completo": "research/data/p7oi/impronte.txt (fuori da git)"}, indent=1))
    print(f"[scarico] finito: {len(imp)} file con impronta", flush=True)
    return 0


def matrice_oi(pan) -> tuple:
    """(giorni x simboli) del valore delle 00:00 dell'interesse aperto in dollari; NaN dove manca. Taglio a GIORNO_FINE."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    oi = np.full((T, len(pan["simboli"])), np.nan)
    for j, s in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        f = DATI / f"{base}.pkl"
        if not f.exists():
            continue
        d = pd.read_pickle(f)
        d = d[d.index <= vault.GIORNO_FINE]
        for g, v in d["oi00"].items():
            if (dal is None or g >= dal) and (al is None or g < al) and 0 <= g - t0 < T:
                oi[g - t0, j] = v
    return oi


def cancello(pan, ps) -> dict:
    """Il cancello 0: per ogni lunedi' dal 4 gennaio 2021, quante monete dell'universo di F5 hanno il dato (>= 4 valori delle 00:00 su 7)."""
    from research.programma6 import seconda as sc, sesta as se
    from research.src import vault
    oi = matrice_oi(pan)
    t0 = int(pan["t0"])
    lun, U = ps["lunedi"], ps["U"]
    righe = [k for k, L in enumerate(lun) if L >= se.INIZIO and L + 6 <= vault.GIORNO_FINE]
    conta, univ = {}, {}
    for k in righe:
        i = int(lun[k] - t0)
        n = np.isfinite(oi[i - 6: i + 1]).sum(0)
        conta[k] = int(((n >= 4) & U[k]).sum())
        univ[k] = int(U[k].sum())
    c = np.array([conta[k] for k in righe])
    ok80 = np.flatnonzero(c >= 80)
    # primo lunedi' con >= 80 da cui in poi non si scende sotto 70 (lettura 2: conteggio assoluto, come scritto)
    inizio = None
    for q in ok80:
        if (c[q:] >= 70).all():
            inizio = int(q)
            break
    res = {"lunedi_totali": len(righe), "ultimo_lunedi": sc.data(int(lun[righe[-1]])),
           "conteggi": [(sc.data(int(lun[k])), conta[k], univ[k]) for k in righe]}
    res["primo_lunedi_con_80"] = sc.data(int(lun[righe[ok80[0]]])) if len(ok80) else None
    res["lunedi_sotto_70"] = [(sc.data(int(lun[righe[q]])), int(c[q]), univ[righe[q]]) for q in np.flatnonzero(c < 70) if q >= (ok80[0] if len(ok80) else 0)]
    res["inizio_periodo"] = sc.data(int(lun[righe[inizio]])) if inizio is not None else None
    if inizio is not None:
        g0 = int(lun[righe[inizio]])
        res["anni_periodo"] = (vault.GIORNO_FINE + 1 - g0) / 365.25
        res["parte_dopo_1_gennaio_2022"] = bool(g0 > sc.giorno(2022, 1, 1))
    # variante di lettura (solo per dirlo, non decide): quota invece del conteggio assoluto
    quota = np.array([conta[k] / max(univ[k], 1) for k in righe])
    q80 = np.flatnonzero(quota >= 0.80)
    for q in q80:
        if (quota[q:] >= 0.70).all():
            res["alternativa_quota"] = {"inizio": sc.data(int(lun[righe[q]])), "anni": (vault.GIORNO_FINE + 1 - int(lun[righe[q]])) / 365.25}
            break
    return res


def main_cancello() -> int:
    from research.src import prove
    pan, ps = contesto()
    res = cancello(pan, ps)
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "cancello0.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    pochi = res["inizio_periodo"] is None or res.get("parte_dopo_1_gennaio_2022", True)
    esito = "pochi dati: la prova si ferma al cancello 0" if pochi else "cancello 0 superato"
    print(f"[cancello] primo lunedi con 80: {res['primo_lunedi_con_80']}; sotto 70: {res['lunedi_sotto_70'][:6]}; inizio {res['inizio_periodo']}; "
          f"anni {res.get('anni_periodo')}; alternativa quota {res.get('alternativa_quota')} -> {esito}", flush=True)
    prove.registra(ID, "cancello0", {"dato": "sum_open_interest_value alle 00:00, >=4 di 7 giorni", "soglie": "80 per iniziare, 70 minimo, conteggio assoluto", "periodo_max": "fino al 2024-12-31"},
                   "settimanale", len(res["conteggi"]),
                   {k: res[k] for k in ("primo_lunedi_con_80", "lunedi_sotto_70", "inizio_periodo", "anni_periodo", "alternativa_quota") if k in res},
                   esito, note="cancello 0, non variante", seme=SEME, commit=commit())
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"scarico": scarico, "cancello": main_cancello}.get(cmd, lambda: print(__doc__) or 2)())
