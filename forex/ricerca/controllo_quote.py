"""Le quote dei fondi pubblicate oggi cambiano nei giorni dopo? Registro in avanti, senza pubblicare nessun numero dei gestori (licenza d'uso personale; il repository e' pubblico).

A ogni giro prende i fondi della prova 87, guarda **solo gli ultimi 15 giorni** (il resto del file si butta nella stessa riga in cui si legge) e salva in `controllo_quote.csv` un'impronta per fondo e
per giorno: quando l'ho vista, fondo, giorno del dato, impronta di (fondo, giorno, quote, valore). Se lo stesso giorno torna con un'altra impronta il gestore l'ha corretto; la prima volta che un giorno
compare dice anche con quanto ritardo esce.

    python3 -m forex.ricerca.controllo_quote            registra (circa 2 minuti, una richiesta ogni 2 secondi)
    python3 -m forex.ricerca.controllo_quote esito      quanti giorni sono stati corretti dopo, e dopo quante ore esce un dato"""
from __future__ import annotations
import hashlib, io, json, sys
from pathlib import Path
import pandas as pd
from forex.ricerca.prova_087 import flussi, segnali
from forex.ricerca.prova_087.impara import CINA

FILE, GIORNI = Path(__file__).with_suffix(".csv"), 15
FONDI = list(dict.fromkeys([*segnali.EUROPA, *segnali.AMERICA, *CINA, "EWJ"]))


def ultimi(nome: str, adesso: pd.Timestamp) -> list:
    """(giorno, quote, valore) degli ultimi giorni, e niente altro."""
    dal = int((adesso - pd.Timedelta(days=GIORNI)).strftime("%Y%m%d"))
    if nome in flussi.ISHARES or nome in flussi.EUROPEI:
        x = json.loads(flussi._prendi(flussi.US + flussi.ISHARES[nome] if nome in flussi.ISHARES else flussi.UK + flussi.EUROPEI[nome]))["componentsByNameMap"]["fundDownload"]["containersByNameMap"]["historical"]["dataPointsByNameMap"]
        return [(int(a), q, v) for a, v, q in zip(x["asof"]["value"], x["nav"]["value"], x["sharesOutstanding"]["value"]) if a and int(a) >= dal]
    t = pd.read_excel(io.BytesIO(flussi._prendi(flussi.STATE[nome])), header=None, dtype=object); r = next(i for i in range(12) if str(t.iloc[i, 0]).strip() == "Date"); n = [str(c).strip() for c in t.iloc[r]]
    t = t.iloc[r + 1:]; t.columns = n; g = pd.to_datetime(t["Date"], errors="coerce", format="mixed"); t, g = t[g >= str(dal)], g[g >= str(dal)]; q = next(c for c in n if "Shares" in c)
    return [(int(a.strftime("%Y%m%d")), b, c) for a, b, c in zip(g, t[q], t["NAV"])]


def registra() -> None:
    adesso = pd.Timestamp.now(tz="UTC"); righe = []
    for n in FONDI:
        try: righe += [(adesso.strftime("%Y-%m-%dT%H:%MZ"), n, g, hashlib.sha256(f"{n}|{g}|{q}|{v}".encode()).hexdigest()[:12]) for g, q, v in ultimi(n, adesso.tz_localize(None)) if q not in (None, "", "--")]
        except Exception as e: print(n, type(e).__name__, str(e)[:80])
    d = pd.DataFrame(righe, columns=["visto", "fondo", "giorno", "impronta"]); v = pd.read_csv(FILE) if FILE.exists() else d.iloc[:0]
    v = pd.concat([v, d]).drop_duplicates(["fondo", "giorno", "impronta"], keep="first").sort_values(["fondo", "giorno", "visto"]); v.to_csv(FILE, index=False)
    print(len(d), "viste,", d.fondo.nunique(), "fondi su", len(FONDI), "ultimo giorno", d.giorno.max(), "righe in tutto", len(v))


def esito() -> None:
    v = pd.read_csv(FILE); k = v.groupby(["fondo", "giorno"]).size(); primo = v[v.groupby("fondo").giorno.transform("min") < v.giorno].groupby(["fondo", "giorno"]).visto.min().reset_index()
    ore = (pd.to_datetime(primo.visto) - pd.to_datetime(primo.giorno.astype(str)).dt.tz_localize("UTC")).dt.total_seconds() / 3600
    print("giorni visti", len(k), "corretti dopo", int((k > 1).sum()), "giri", v.visto.nunique(), "| ore fra la mezzanotte del giorno e la prima volta visto: mediana", round(ore.median(), 1))


if __name__ == "__main__": esito() if "esito" in sys.argv[1:] else registra()
