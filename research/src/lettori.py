"""Un solo posto da cui leggere i dati già in casa delle crypto, **sempre tagliati al 31 dicembre 2024** (1° gennaio 2027).

Prima ogni prova cercava da sola il programma giusto fra quelli delle prove vecchie, e tre di quei programmi (funding uno per uno, annunci, minuti)
leggono anche il 2025-2026 senza avvisare. Qui ogni funzione ha un nome che dice il dato, e il periodo chiuso non passa.
Che cosa c'è, da quando e con quali buchi: `research/programma7/METODO_PROVE.md`, parte 3.

    from research.src import lettori as le
    pan = le.giornaliere()                    # pannello giornaliero con il funding, 2020-2024, cinque giorni del 2022 riempiti
    ore = le.ore("BTCUSDT")                   # candele a 1 ora
    fun = le.funding("ETHUSDT")               # i regolamenti uno per uno
    g, x = le.minuti("ETHUSDT", "2021-06")    # giorni e candele a 1 minuto (giorni x 1440 x apertura, massimo, minimo, chiusura), None se il mese non c'è
"""
from __future__ import annotations

import gzip
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from functools import lru_cache

import numpy as np
import pandas as pd

from research.src import vault

NUOVI = vault.RADICE / "research" / "data" / "nuovi"           # li scaricano i programmi di `research/dati_nuovi/`
RIEMPIMENTI = vault.RADICE / "research" / "dati_nuovi"         # i buchi riempiti con i dati veri (`riempimenti.py`), in git
MS_FINE = (vault.GIORNO_FINE + 1) * 86_400_000                 # il primo millisecondo del periodo chiuso
OHLC = ["open", "high", "low", "close"]


class DatoMancante(LookupError):
    """Il dato chiesto non c'è in casa (moneta, contratto o file): si conta e si nomina, non vale zero."""


@lru_cache(maxsize=3)
def _riempimento(nome: str) -> dict:
    """{colonna: righe} di uno dei tre file dei riempimenti."""
    return {k: d.drop(columns="colonna").reset_index(drop=True) for k, d in pd.read_csv(RIEMPIMENTI / nome).groupby("colonna")}


@lru_cache(maxsize=1)
def _rilanci() -> dict:
    """{simbolo: giorno del rilancio}, tutti: servono a dare a ogni colonna i soli suoi giorni."""
    return dict(vault.pannello_sviluppo().get("rilanci") or {})


def _base(colonna: str) -> tuple:
    """Il simbolo dei file di una colonna e i giorni ``[dal, al)`` che le spettano, mai oltre il 2024."""
    from research.programma6 import seconda as sc
    base, dal, al = sc.simbolo_base(colonna, _rilanci())
    return base, dal or 0, min(vault.GIORNO_FINE + 1, al or vault.GIORNO_FINE + 1)


@lru_cache(maxsize=1)
def _giornaliere() -> dict:
    from research.programma7 import pannello_pieno
    p = pannello_pieno.sviluppo()
    t0, ultimo = int(p["t0"]), p["close"].shape[0] - 1
    col = {n: j for j, n in enumerate(p["simboli"])}
    p = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in p.items()}
    for n, d in _riempimento("riempimenti_giorni.csv").items():                     # un contratto regolato dopo l'ultimo file mensile
        for r in d.itertuples(index=False):
            for c in (*OHLC, "quote_volume", "taker_buy_quote_volume"):
                p[c][int(r.giorno) - t0, col[n]] = getattr(r, c)
    for n, d in _riempimento("riempimenti_funding.csv.gz").items():                 # i tassi veri al posto della media
        for g, x in d.groupby((d["ts"] // 60_000 - 1) // 1440)["tasso"].sum().items():
            if 0 <= g - t0 <= ultimo:
                p["funding"][g - t0, col[n]], p["funding_stimato"][g - t0, col[n]] = x, False
    # il 31 dicembre 2024 comprendeva il regolamento del 1° gennaio 2025 alle 00:00, che è già periodo chiuso
    for j in np.flatnonzero(np.isfinite(p["funding"][ultimo]) & np.isfinite(p["close"][ultimo])):
        try:
            d = funding(p["simboli"][j])
        except DatoMancante:
            continue
        p["funding"][ultimo, j] = d.loc[d["ts"] // 60_000 > vault.GIORNO_FINE * 1440, "tasso"].sum()
    # via le colonne senza nessun dato fino al 2024: sono nomi di contratti nati dopo
    ci_sono = np.flatnonzero(np.isfinite(p["close"]).any(0))
    p = {k: (v[:, ci_sono] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in p.items()}
    p["simboli"] = [p["simboli"][j] for j in ci_sono]
    for k in ("rilanci", "non_monete"):                                             # nemmeno le date del periodo chiuso
        p[k] = {n: g for n, g in (p.get(k) or {}).items() if str(g) < "2025"}
    return p


def giornaliere() -> dict:
    """Il pannello giornaliero di 392 monete con il funding, pieno: i cinque giorni del 2022, la fine vera di BNX, i tassi veri dove c'era una media.

    Il funding del giorno d è di chi tiene la posizione quel giorno: i regolamenti dopo le 00:00 di d fino alle 00:00 del giorno dopo; il 31 dicembre 2024 si ferma prima del 1° gennaio."""
    return {k: (v.copy() if isinstance(v, (np.ndarray, list, dict)) else v) for k, v in _giornaliere().items()}


def ore(simbolo: str) -> pd.DataFrame:
    """Candele a 1 ora (solo prezzi, indice = ora dall'epoca), con i giorni mancanti riempiti. Ogni colonna ha solo le sue ore, anche le monete rilanciate."""
    _, dal, al = _base(simbolo)
    d = vault.ore_sviluppo(simbolo)
    d = d[OHLC].dropna(how="all") if len(d) else pd.DataFrame(columns=OHLC, dtype=float)
    r = _riempimento("riempimenti_ore.csv.gz").get(simbolo)
    if r is not None:
        d = d.combine_first(r.set_index("ora")[OHLC]).sort_index()
    d = d[(d.index >= dal * 24) & (d.index < al * 24)]
    if d.empty:
        raise DatoMancante(f"nessuna ora di {simbolo}")
    return d


def minuti(simbolo: str, mese: str):
    """Candele a 1 minuto di un mese («2021-06»): (giorni dall'epoca, giorni x 1440 x 4); None se il mese non è in casa. In un mese possono mancare dei giorni: si guarda sempre ``giorni``."""
    if mese >= "2025":
        raise vault.PeriodoChiuso(f"{mese} è nel periodo chiuso")
    from research.programma7 import trecentoquattordicesima as m
    base, dal, al = _base(simbolo)
    r = m._carica(base, mese)
    if r is None:
        return None
    g, x = r
    suoi = (g >= dal) & (g < al)
    return (g[suoi], x[suoi]) if suoi.any() else None


def cinque_minuti(simbolo: str) -> pd.DataFrame:
    """Candele a 5 minuti (indice = candela dall'epoca), **solo di alcuni mesi**, scelti per un calcolo preciso: servono a rileggere un giorno, non a fare un campione."""
    from research.programma7 import trecentoquarantottesima as m
    base, dal, al = _base(simbolo)
    pezzi = [np.load(f) for f in sorted((m.DATI / base).glob("????-??.npz")) if f.stem < "2025"]
    if not pezzi:
        raise DatoMancante(f"nessun mese a 5 minuti di {simbolo}")
    d = pd.DataFrame(np.concatenate([z["ohlc"] for z in pezzi], axis=1).T, index=np.concatenate([z["t"] for z in pezzi]), columns=OHLC)
    return d[(d.index >= dal * 288) & (d.index < al * 288)]


def funding(colonna: str) -> pd.DataFrame:
    """I regolamenti uno per uno (ts in millisecondi, tasso) di una colonna del pannello, ognuna con i soli suoi giorni; i tassi che mancavano sono quelli veri."""
    from research.programma6 import seconda as sc
    base, dal, al = _base(colonna)
    d = sc._regolamenti(base, api=False)[0]
    r = _riempimento("riempimenti_funding.csv.gz").get(colonna)
    if r is not None:
        d = pd.concat([d, r[~(r["ts"] // 60_000).isin(d["ts"] // 60_000)]]).sort_values("ts")
    d = d[(d["ts"] >= dal * 86_400_000) & (d["ts"] < al * 86_400_000)].reset_index(drop=True)
    if d.empty:
        raise DatoMancante(f"nessun regolamento di {colonna}")
    return d


def _sul_pannello(pan: dict) -> dict:
    if int(pan["t0"]) + pan["close"].shape[0] - 1 > vault.GIORNO_FINE:
        raise vault.PeriodoChiuso("il pannello passato arriva nel periodo chiuso")
    return pan


def _con_i_nomi_dei_file(pan: dict, leggi, per_giorno: int) -> np.ndarray:
    """Legge con i nomi dei file (senza la coda `_prima_del_…`) e dà a ogni colonna i soli suoi giorni."""
    basi = [_base(n) for n in _sul_pannello(pan)["simboli"]]
    out = leggi({**pan, "simboli": [b[0] for b in basi]})
    righe = np.arange(out.shape[0]) + int(pan["t0"]) * per_giorno
    for j, (_, dal, al) in enumerate(basi):
        out[(righe < dal * per_giorno) | (righe >= al * per_giorno), j] = np.nan
    return out


def premio_orario(pan: dict) -> np.ndarray:
    """Ore x monete: il premio del perpetuo sull'indice a pronti, alla chiusura dell'ora."""
    from research.programma6 import diciannovesima as m
    return _con_i_nomi_dei_file(pan, m.premio_orario, 24)


def volume_a_pronti(pan: dict) -> np.ndarray:
    """Giorni x monete: il volume a pronti in USDT."""
    from research.programma6 import ventesima as m
    return _con_i_nomi_dei_file(pan, m.volume_a_pronti, 1)


def posizioni(pan: dict) -> dict:
    """Giorni x monete: interesse aperto in USDT, ultimo valore del giorno (``oi``); rapporto comprati/venduti dei conti grandi (``grandi``) e di tutti (``tutti``), media del giorno."""
    from research.programma6 import undicesima as m
    return m.pannello_metrics(_sul_pannello(pan))


def pronti_2018_2020() -> dict:
    """Candele giornaliere a pronti delle coppie in Bitcoin, in dollari: apertura, chiusura e volume. Massimi e minimi non ci sono."""
    from research.programma7 import trecentotrentaduesima as m
    return {k: v for k, v in m.pannello().items() if k not in ("high", "low", "funding")}


def annunci(tipo: str) -> list:
    """(millisecondi, titolo, sigla): «quotazione», «rimozione» o «monitoraggio»."""
    from research.programma6 import annunci as m
    titoli = {x["id"]: x["titolo"] for x in m._carica("notizie", "rimozioni", "quotazioni")}
    return [(ms, titoli[i], sigla) for ms, i, sigla in {"quotazione": m.eventi_quotazione, "rimozione": m.eventi_rimozione, "monitoraggio": m.eventi_monitoraggio}[tipo]() if ms < MS_FINE]


# ---- i dati scaricati il 1° gennaio 2027 (`research/dati_nuovi/`) ----
def testi_annunci() -> list:
    """Il testo intero degli annunci di Binance, in ordine di tempo: sezione, titolo, ms, testo. Non sono tutti: sono stati scelti per parole del titolo. È il testo di oggi: le correzioni fatte dopo non si vedono."""
    r = [json.loads(x) for x in (NUOVI / "annunci" / "testi_fino_2024.jsonl").open(encoding="utf-8")]
    return sorted((x for x in r if x["ms"] < MS_FINE), key=lambda x: x["ms"])


def saldi_ethereum() -> pd.DataFrame:
    """Giorni x gettoni: quante monete stanno alle 00:00 UTC nei portafogli di Binance su Ethereum (elenco di oggi: nel 2021 nessuno lo aveva)."""
    gettoni = json.loads((NUOVI / "saldi_ethereum" / "gettoni.json").read_text(encoding="utf-8"))
    righe = {}
    for x in (NUOVI / "saldi_ethereum" / "saldi_fino_2024.jsonl").open(encoding="utf-8"):
        d = json.loads(x)
        righe[d["giorno"]] = {k: sum(map(int, v.values())) / 10 ** (18 if gettoni[k]["decimali"] is None else gettoni[k]["decimali"]) for k, v in d["saldi"].items()}
    return pd.DataFrame.from_dict(righe, orient="index").sort_index().loc[:"2024-12-31"]


def tassi_ethereum() -> pd.DataFrame:
    """Giorni x mercato («compound_v2|USDC»): il tasso annuo a cui si prendono in prestito i dollari digitali, letto alle 00:00 UTC del giorno; in frazione (0,048 = 4,8%)."""
    return pd.DataFrame.from_dict(json.loads((NUOVI / "tassi_ethereum" / "tassi_fino_2024.json").read_text(encoding="utf-8")), orient="index").sort_index().loc[:"2024-12-31"]


def coinmetrics(tipo: str, moneta: str) -> pd.DataFrame:
    """«valore_al_costo» (valore di mercato diviso valore al costo) o «borse» (entrate, uscite e saldi delle borse, solo btc ed eth), un valore al giorno, **noto solo a fine giornata**."""
    f = NUOVI / "coinmetrics" / tipo / "fino_2024" / f"{moneta.lower()}.csv.gz"
    if not f.exists():
        raise DatoMancante(f"{tipo} di {moneta}: nomi in casa con contratti_coinmetrics(\"{tipo}\")")
    return pd.read_csv(io.StringIO(gzip.open(f, "rt", encoding="utf-8").read())).set_index("giorno").loc[:"2024-12-31"]


def contratti_coinmetrics(tipo: str) -> list:
    """I nomi delle serie di CoinMetrics in casa (alcune hanno la coda della rete: «matic_eth»)."""
    return sorted(f.name.split(".")[0] for f in (NUOVI / "coinmetrics" / tipo / "fino_2024").glob("*.csv.gz"))


def trimestrali(contratto: str, passo: str = "1h", mercato: str = "um") -> pd.DataFrame:
    """Le candele di un contratto a tre mesi di Binance («BTCUSDT_230331»; ``mercato="cm"`` per quelli in moneta), fino alla scadenza (le 08:00 UTC dell'ultimo giorno)."""
    scadenza = datetime.strptime("20" + re.search(r"_(\d{6})$", contratto)[1], "%Y%m%d").replace(tzinfo=timezone.utc).timestamp() * 1000 + 8 * 3_600_000
    nomi, righe = ["ts", "open", "high", "low", "close", "volume"], []
    for f in sorted((NUOVI / "trimestrali" / "binance" / "fino_2024" / mercato / passo).glob(f"{contratto}-*.zip")):
        z = zipfile.ZipFile(f)
        righe += [r[:6] for r in (x.decode().strip().split(",") for x in z.open(z.namelist()[0])) if r[0].isdigit()]
    if not righe:
        raise DatoMancante(f"{contratto} ({mercato}, {passo})")
    d = pd.DataFrame(righe, columns=nomi).astype({"ts": np.int64, **{k: float for k in nomi[1:]}})
    return d[d["ts"] < min(MS_FINE, scadenza)].drop_duplicates("ts").reset_index(drop=True)


def contratti_trimestrali(mercato: str = "um") -> list:
    """I nomi dei contratti a tre mesi che ci sono in casa."""
    return sorted({f.name.split("-")[0] for f in (NUOVI / "trimestrali" / "binance" / "fino_2024" / mercato / "1h").glob("*.zip")})


def trimestrali_deribit(contratto: str, passo: str = "1D") -> pd.DataFrame:
    """Le candele di un contratto a tre mesi di Deribit («BTC-25DEC20», 2018-2021), al giorno («1D») o all'ora («60»), fino alla scadenza delle 08:00 UTC; prezzi in dollari."""
    f = NUOVI / "trimestrali" / "deribit" / f"{contratto}.json"
    if not f.exists():
        raise DatoMancante(contratto)
    d = json.loads(f.read_text(encoding="utf-8"))[passo]
    scadenza = datetime.strptime(contratto.split("-")[1].title(), "%d%b%y").replace(tzinfo=timezone.utc).timestamp() * 1000 + 8 * 3_600_000
    t = pd.DataFrame({"ts": d["ticks"], **{k: d[k] for k in (*OHLC, "volume")}})
    return t[t["ts"] < min(MS_FINE, scadenza)].reset_index(drop=True)
