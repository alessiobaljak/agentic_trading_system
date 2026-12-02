"""I volumi venduti allo scoperto di ogni giorno, titolo per titolo (FINRA, «Reg SHO daily short sale volume»).

Fonte: i file giornalieri gratuiti di FINRA, senza chiave: https://cdn.finra.org/equity/regsho/daily/CNMSshvol{AAAAMMGG}.txt (CNMS: il
file consolidato di tutti i sistemi di FINRA che raccolgono gli scambi fuori borsa, circa il 40% del volume). Separatore «|», colonne
`Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market`, righe con «a capo» di Windows e in fondo una riga con il solo numero
delle righe (visti il 2 dicembre 2026 nei file del 1° agosto 2018 e del 27 novembre 2026: lo stesso formato). I file ci sono dal 1°
agosto 2018 (il 2 luglio 2018 no); nei giorni senza file (sabati, domeniche, feste) il server risponde 403: si salta e si conta. I
volumi possono avere i decimali (frazioni di azione). `ShortVolume` comprende già `ShortExemptVolume` (definizioni di FINRA).

**I simboli**: FINRA scrive le classi con la barra (`BRK/B`, `BF/B`), l'elenco dei membri dell'S&P 500 (`P028_membri.csv.gz`) con il
punto (`BRK.B`, `BF.B`): `simbolo_comune` porta la barra al punto. Tutti e due usano il simbolo del giorno (di allora).

Si tengono solo i simboli che servono (per esempio i membri dell'indice), fuori dal repository (il repository è pubblico): un file per
giorno in `<cartella dati>/finra_giorno/<impronta>/<AAAA>/<AAAAMMGG>.csv.gz`, dove `<impronta>` riassume l'elenco dei simboli tenuti (un
elenco diverso si scarica di nuovo in un'altra cartella: un file non ha mai meno simboli di quelli chiesti). Si riprende da dove si era
rimasti: un giorno già in archivio non si riscarica; un file si scrive tutto o niente (prima con un altro nome, poi rinominato). I
giorni senza file non si salvano (si richiedono la volta dopo: sono pochi se si chiedono solo i giorni di borsa). Si scaricano
`INSIEME` file alla volta, con una pausa fra una richiesta e l'altra e i ritentativi sempre più lenti: niente martellate al server.

    python -m stock.dati.finra_giorno --dal 2018-08-01 --al 2024-11-29     # i giorni feriali, i simboli di tutti i membri del file
"""
from __future__ import annotations

import argparse
import hashlib
import os
import threading
import time
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

from stock.dati import archivio

URL = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{giorno:%Y%m%d}.txt"
PRIMO_GIORNO = date(2018, 8, 1)          # il primo file che c'è
COLONNE = ["Date", "Symbol", "ShortVolume", "ShortExemptVolume", "TotalVolume", "Market"]
NUMERI = {"ShortVolume": "corto", "ShortExemptVolume": "esente", "TotalVolume": "totale"}
INSIEME = 6                              # file scaricati alla volta
TENTATIVI = 6                            # per file, con le attese 2, 4, 8, 16, 32 secondi
ATTESA = 2.0
PAUSA = 0.2                              # secondi fra due richieste dello stesso lavoratore
CHI = "stock-ricerca/1.0 (lettura dei file pubblici Reg SHO)"


def simbolo_comune(simbolo: str) -> str:
    """Il simbolo di FINRA scritto come nell'elenco dei membri: le classi con il punto (`BRK/B` → `BRK.B`)."""
    return str(simbolo).strip().replace("/", ".")


def leggi(testo: str, giorno: date | None = None) -> pd.DataFrame:
    """Le righe di un file giornaliero. Colonne: giorno (data), simbolo (com'è nel file), corto, esente, totale (numeri), mercati. La
    riga finale con il numero delle righe si controlla e si toglie; un'intestazione diversa, una riga che non ha 6 campi, una data
    diversa da `giorno` o un numero di righe che non torna sono un errore (il formato è cambiato o il file è troncato)."""
    righe = [r.strip() for r in testo.splitlines() if r.strip()]
    if not righe or [c.strip() for c in righe[0].split("|")] != COLONNE:
        raise ValueError(f"intestazione inattesa: {righe[0][:80] if righe else '(file vuoto)'}")
    dati, finale = [], None
    for r in righe[1:]:
        p = r.split("|")
        if len(p) == 1 and p[0].isdigit() and finale is None:
            finale = int(p[0])
            continue
        if len(p) != 6 or finale is not None or not (len(p[0]) == 8 and p[0].isdigit()):
            raise ValueError(f"riga inattesa: {r[:80]}")
        dati.append(p)
    if finale is not None and finale != len(dati):
        raise ValueError(f"il file dice {finale} righe, ne ha {len(dati)} (troncato?)")
    df = pd.DataFrame(dati, columns=COLONNE)
    giorni = pd.to_datetime(df["Date"], format="%Y%m%d").dt.date
    if giorno is not None and (giorni != giorno).any():
        raise ValueError(f"il file del {giorno} ha righe di altri giorni")
    out = pd.DataFrame({"giorno": giorni, "simbolo": df["Symbol"].astype(str)})
    for col, nome in NUMERI.items():
        out[nome] = pd.to_numeric(df[col], errors="raise").astype(float)
    out["mercati"] = df["Market"].astype(str)
    return out


def impronta(simboli: Iterable[str]) -> str:
    voluti = sorted({simbolo_comune(s) for s in simboli})
    return hashlib.sha1("\n".join(voluti).encode()).hexdigest()[:10]


def cartella(simboli: Iterable[str], dove=None) -> Path:
    return archivio.cartella_dati(dove) / "finra_giorno" / impronta(simboli)


def percorso(giorno: date, base: Path) -> Path:
    return base / f"{giorno:%Y}" / f"{giorno:%Y%m%d}.csv.gz"


def testo_del_giorno(sessione, giorno: date, tentativi: int = TENTATIVI, attesa: float = ATTESA,
                     dormi: Callable[[float], None] = time.sleep) -> str | None:
    """Il testo del file del giorno, o None se non c'è (403 o 404 due volte di fila: la prima può essere passeggera). Un errore di
    rete, 429 o 5xx si ritenta con attese che raddoppiano; dopo `tentativi` errori, RuntimeError."""
    negato = 0
    for n in range(tentativi):
        try:
            r = sessione.get(URL.format(giorno=giorno), timeout=60)
            if r.status_code == 200:
                return r.text
            if r.status_code in (403, 404):
                negato += 1
                if negato >= 2:
                    return None
            errore = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            errore = type(e).__name__
        dormi(attesa * 2 ** n)
    raise RuntimeError(f"FINRA non risponde per il {giorno} ({errore}, {tentativi} tentativi)")


def scarica(giorni: Iterable[date], simboli: Iterable[str], dove=None, insieme: int = INSIEME,
            sessione_nuova: Callable[[], object] = requests.Session, dormi: Callable[[float], None] = time.sleep,
            avanzamento: int = 200) -> dict:
    """Scarica i file dei `giorni` che non sono già in archivio, tenendo solo i `simboli` (scritti come i membri o come FINRA).
    Restituisce i conteggi: chiesti, prima di FINRA (giorni prima del 1° agosto 2018, non chiesti), in archivio, scaricati, senza file
    (elenco), falliti (elenco di (giorno, motivo)); niente si ferma per un giorno fallito, lo decide chi chiama."""
    simboli = list(simboli)
    voluti = {simbolo_comune(s) for s in simboli}
    base = cartella(simboli, dove)
    giorni = sorted(set(giorni))
    prima = [g for g in giorni if g < PRIMO_GIORNO]
    da_fare = [g for g in giorni if g >= PRIMO_GIORNO and not percorso(g, base).exists()]
    info = {"chiesti": len(giorni), "prima di FINRA": len(prima), "in archivio": len(giorni) - len(prima) - len(da_fare),
            "scaricati": 0, "senza file": [], "falliti": [], "cartella": str(base)}
    locale = threading.local()

    def uno(g: date) -> tuple[str, date, str]:
        if not hasattr(locale, "s"):
            locale.s = sessione_nuova()
            if hasattr(locale.s, "headers"):
                locale.s.headers["User-Agent"] = CHI
        try:
            testo = testo_del_giorno(locale.s, g, dormi=dormi)
            if testo is None:
                return "senza file", g, ""
            df = leggi(testo, g)
            df = df[df["simbolo"].map(simbolo_comune).isin(voluti)]
            p = percorso(g, base)
            p.parent.mkdir(parents=True, exist_ok=True)
            parziale = p.with_name(p.name + ".parziale")
            df.to_csv(parziale, index=False, compression="gzip")
            os.replace(parziale, p)
            return "scaricato", g, ""
        except Exception as e:                    # noqa: BLE001 — un giorno che non va si conta, gli altri vanno avanti
            return "fallito", g, f"{type(e).__name__}: {str(e)[:120]}"
        finally:
            dormi(PAUSA)

    with ThreadPoolExecutor(max_workers=max(1, insieme)) as ex:
        for n, f in enumerate(as_completed([ex.submit(uno, g) for g in da_fare]), 1):
            esito, g, motivo = f.result()
            if esito == "scaricato":
                info["scaricati"] += 1
            elif esito == "senza file":
                info["senza file"].append(g)
            else:
                info["falliti"].append((g, motivo))
            if avanzamento and n % avanzamento == 0:
                print(f"FINRA: {n} file su {len(da_fare)}", flush=True)
    info["senza file"].sort()
    info["falliti"].sort()
    return info


def carica(giorni: Iterable[date], simboli: Iterable[str], dove=None, **kw) -> tuple[pd.DataFrame, dict]:
    """Scarica quello che manca e legge i `giorni` dall'archivio: una riga per giorno e simbolo dei `simboli` (scritto come i membri),
    con corto (`ShortVolume`), esente e totale (`TotalVolume`); due righe che dopo `simbolo_comune` hanno lo stesso simbolo si sommano
    (contate in «doppioni»). Se un giorno non si è potuto scaricare ci si ferma: i file già scaricati restano, il lavoro dopo riprende."""
    simboli = list(simboli)
    giorni = sorted(set(giorni))
    info = scarica(giorni, simboli, dove, **kw)
    if info["falliti"]:
        primi = "; ".join(f"{g} ({m})" for g, m in info["falliti"][:5])
        raise SystemExit(f"FINRA: {len(info['falliti'])} giorni non scaricati ({primi}). I file già scaricati restano in "
                         f"{info['cartella']}: rilanciare il lavoro.")
    voluti = {simbolo_comune(s) for s in simboli}
    base = cartella(simboli, dove)
    pezzi = []
    for g in giorni:
        p = percorso(g, base)
        if p.exists():
            df = pd.read_csv(p, dtype={"simbolo": str, "mercati": str}, keep_default_na=False)
            df["giorno"] = g
            pezzi.append(df)
    colonne = ["giorno", "simbolo", "corto", "esente", "totale"]
    if not pezzi:
        info["doppioni"] = 0
        return pd.DataFrame(columns=colonne), info
    df = pd.concat(pezzi, ignore_index=True)
    df["simbolo"] = df["simbolo"].map(simbolo_comune)
    df = df[df["simbolo"].isin(voluti)]
    info["doppioni"] = int(df.duplicated(["giorno", "simbolo"]).sum())
    df = df.groupby(["giorno", "simbolo"], as_index=False)[["corto", "esente", "totale"]].sum()
    return df[colonne].astype({"corto": float, "esente": float, "totale": float}), info


def feriali(dal: date, al: date) -> list[date]:
    return [dal + timedelta(days=i) for i in range((al - dal).days + 1) if (dal + timedelta(days=i)).weekday() < 5]


if __name__ == "__main__":
    from stock.prove.p028 import decisioni

    ap = argparse.ArgumentParser()
    ap.add_argument("--dal", default=PRIMO_GIORNO.isoformat())
    ap.add_argument("--al", default="2024-11-29")
    a = ap.parse_args()
    _, membri = decisioni()
    tutti = sorted(set().union(*membri.values()))
    esito = scarica(feriali(date.fromisoformat(a.dal), date.fromisoformat(a.al)), tutti)
    print(f"chiesti {esito['chiesti']}, in archivio {esito['in archivio']}, scaricati {esito['scaricati']}, senza file "
          f"{len(esito['senza file'])}, falliti {len(esito['falliti'])}; cartella {esito['cartella']}")
