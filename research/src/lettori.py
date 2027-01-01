"""Un solo posto da cui leggere i dati già in casa delle crypto, **sempre tagliati al 31 dicembre 2024** (1° gennaio 2027).

Prima ogni prova cercava da sola il programma giusto fra quelli delle prove vecchie, e tre di quei programmi (funding uno per uno, annunci, minuti)
leggono anche il 2025-2026 senza avvisare. Qui ogni funzione ha un nome che dice il dato, e il periodo chiuso non passa.
Che cosa c'è, da quando e con quali buchi: `research/programma7/METODO_PROVE.md`, parte 3.

    from research.src import lettori as le
    pan = le.giornaliere()                    # pannello giornaliero con il funding, 2020-2024, cinque giorni del 2022 riempiti
    ore = le.ore("BTCUSDT")                   # candele a 1 ora
    g, x = le.minuti("ETHUSDT", "2021-06")    # giorni e candele a 1 minuto (giorni x 1440 x apertura, massimo, minimo, chiusura), None se il mese non c'è
"""
from __future__ import annotations

import gzip
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from research.src import vault

NUOVI = vault.RADICE / "research" / "data" / "nuovi"           # li scaricano i programmi di `research/dati_nuovi/`
MS_FINE = (vault.GIORNO_FINE + 1) * 86_400_000                 # il primo millisecondo del periodo chiuso


def giornaliere() -> dict:
    """Il pannello giornaliero con i cinque giorni del 2022 riempiti."""
    from research.programma7 import pannello_pieno
    return pannello_pieno.sviluppo()


def ore(simbolo: str) -> pd.DataFrame:
    """Candele a 1 ora (solo prezzi). Le 24 ore dei cinque giorni mancanti del 2022 ci sono ma sono vuote."""
    return vault.ore_sviluppo(simbolo)


def minuti(simbolo: str, mese: str):
    """Candele a 1 minuto di un mese («2021-06»): (giorni dall'epoca, giorni x 1440 x 4) o None se non è in casa."""
    if mese >= "2025":
        raise vault.PeriodoChiuso(f"{mese} è nel periodo chiuso")
    from research.programma7 import trecentoquattordicesima as m
    return m._carica(simbolo, mese)


def cinque_minuti(simbolo: str) -> pd.DataFrame:
    """Candele a 5 minuti (indice = candela dall'epoca), i mesi che ci sono in casa; vuoto se non ce n'è."""
    from research.programma7 import trecentoquarantottesima as m
    pezzi = [np.load(f) for f in sorted((m.DATI / simbolo).glob("????-??.npz")) if f.stem < "2025"]
    if not pezzi:
        return pd.DataFrame(columns=["open", "high", "low", "close"])
    d = pd.DataFrame(np.concatenate([z["ohlc"] for z in pezzi], axis=1).T, index=np.concatenate([z["t"] for z in pezzi]), columns=["open", "high", "low", "close"])
    return d[d.index < MS_FINE // 300_000]


def funding(colonna: str, rilanci: dict | None = None) -> pd.DataFrame:
    """I regolamenti uno per uno (ts in millisecondi, tasso) di una colonna del pannello: anche i nomi `_prima_del_…`, ognuno con i soli suoi giorni (``rilanci=pan.get("rilanci")``)."""
    from research.programma6 import seconda as sc
    base, dal, al = sc.simbolo_base(colonna, rilanci)
    d = sc._regolamenti(base, api=False)[0]
    fine = MS_FINE if al is None else min(MS_FINE, al * 86_400_000)
    return d[(d["ts"] >= (dal or 0) * 86_400_000) & (d["ts"] < fine)].reset_index(drop=True)


def _sul_pannello(pan: dict) -> dict:
    if int(pan["t0"]) + pan["close"].shape[0] - 1 > vault.GIORNO_FINE:
        raise vault.PeriodoChiuso("il pannello passato arriva nel periodo chiuso")
    return pan


def premio_orario(pan: dict) -> np.ndarray:
    """Ore x monete: il premio del perpetuo sull'indice a pronti, alla chiusura dell'ora."""
    from research.programma6 import diciannovesima as m
    return m.premio_orario(_sul_pannello(pan))


def volume_a_pronti(pan: dict) -> np.ndarray:
    """Giorni x monete: il volume a pronti in USDT."""
    from research.programma6 import ventesima as m
    return m.volume_a_pronti(_sul_pannello(pan))


def posizioni(pan: dict) -> dict:
    """Giorni x monete: interesse aperto (``oi``), rapporto comprati/venduti dei conti grandi (``grandi``) e di tutti (``tutti``)."""
    from research.programma6 import undicesima as m
    return m.pannello_metrics(_sul_pannello(pan))


def pronti_2018_2020() -> dict:
    """Candele giornaliere a pronti delle coppie in Bitcoin, in dollari: apertura, chiusura e volume. Massimi e minimi non ci sono."""
    from research.programma7 import trecentotrentaduesima as m
    return {k: v for k, v in m.pannello().items() if k not in ("high", "low", "funding")}


def annunci(tipo: str) -> list:
    """(millisecondi, titolo, sigla): «quotazione», «rimozione» o «monitoraggio»."""
    from research.programma6 import annunci as m
    return [x for x in {"quotazione": m.eventi_quotazione, "rimozione": m.eventi_rimozione, "monitoraggio": m.eventi_monitoraggio}[tipo]() if x[0] < MS_FINE]


# ---- i dati scaricati il 1° gennaio 2027 (`research/dati_nuovi/`) ----
def testi_annunci() -> list:
    """Il testo intero degli annunci di Binance: sezione, titolo, ms, testo. È il testo di oggi: le correzioni fatte dopo non si vedono."""
    r = [json.loads(x) for x in (NUOVI / "annunci" / "testi_fino_2024.jsonl").open(encoding="utf-8")]
    return [x for x in r if x["ms"] < MS_FINE]


def saldi_ethereum() -> pd.DataFrame:
    """Giorni x gettoni: quante monete stanno alle 00:00 UTC nei portafogli di Binance su Ethereum (elenco di oggi: nel 2021 nessuno lo aveva)."""
    gettoni = json.loads((NUOVI / "saldi_ethereum" / "gettoni.json").read_text(encoding="utf-8"))
    righe = {}
    for x in (NUOVI / "saldi_ethereum" / "saldi_fino_2024.jsonl").open(encoding="utf-8"):
        d = json.loads(x)
        righe[d["giorno"]] = {k: sum(map(int, v.values())) / 10 ** (18 if gettoni[k]["decimali"] is None else gettoni[k]["decimali"]) for k, v in d["saldi"].items()}
    return pd.DataFrame.from_dict(righe, orient="index").sort_index().loc[:"2024-12-31"]


def tassi_ethereum() -> pd.DataFrame:
    """Giorni x mercato («compound_v2|USDC»): il tasso annuo, in percento, a cui si prendono in prestito i dollari digitali."""
    return pd.DataFrame.from_dict(json.loads((NUOVI / "tassi_ethereum" / "tassi_fino_2024.json").read_text(encoding="utf-8")), orient="index").sort_index().loc[:"2024-12-31"]


def coinmetrics(tipo: str, moneta: str) -> pd.DataFrame:
    """«valore_al_costo» (valore di mercato diviso valore al costo) o «borse» (entrate, uscite e saldi delle borse, solo btc ed eth), un valore al giorno."""
    f = NUOVI / "coinmetrics" / tipo / "fino_2024" / f"{moneta.lower()}.csv.gz"
    return pd.read_csv(io.StringIO(gzip.open(f, "rt", encoding="utf-8").read())).set_index("giorno").loc[:"2024-12-31"]


def trimestrali(contratto: str, passo: str = "1h", mercato: str = "um") -> pd.DataFrame:
    """Le candele di un contratto a tre mesi di Binance («BTCUSDT_230331»; ``mercato="cm"`` per quelli in moneta), senza le righe dopo la scadenza."""
    scadenza = datetime.strptime("20" + re.search(r"_(\d{6})$", contratto)[1], "%Y%m%d").replace(tzinfo=timezone.utc).timestamp() * 1000 + 86_400_000
    nomi, righe = ["ts", "open", "high", "low", "close", "volume"], []
    for f in sorted((NUOVI / "trimestrali" / "binance" / "fino_2024" / mercato / passo).glob(f"{contratto}-*.zip")):
        z = zipfile.ZipFile(f)
        righe += [r[:6] for r in (x.decode().strip().split(",") for x in z.open(z.namelist()[0])) if r[0].isdigit()]
    d = pd.DataFrame(righe, columns=nomi).astype({"ts": np.int64, **{k: float for k in nomi[1:]}})
    return d[d["ts"] < min(MS_FINE, scadenza)].drop_duplicates("ts").reset_index(drop=True)


def contratti_trimestrali(mercato: str = "um") -> list:
    """I nomi dei contratti a tre mesi che ci sono in casa."""
    return sorted({f.name.split("-")[0] for f in Path(NUOVI / "trimestrali" / "binance" / "fino_2024" / mercato / "1h").glob("*.zip")})
