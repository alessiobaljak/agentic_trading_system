"""Un solo posto da cui leggere i dati già in casa delle crypto, **sempre tagliati al 31 dicembre 2024** (1° gennaio 2027).

Prima ogni prova cercava da sola il programma giusto fra quelli delle prove vecchie, e tre di quei programmi (funding uno per uno, annunci, minuti)
leggono anche il 2025-2026 senza avvisare. Qui ogni funzione ha un nome che dice il dato, e il periodo chiuso non passa.
Quando una prova passa esame e revisione e la sessione principale l'apre, lo stesso programma chiama `le.apri(numero)` e niente altro cambia.
Che cosa c'è, da quando e con quali buchi: `research/programma7/METODO_PROVE.md`, parte 3.

    from research.src import lettori as le
    pan = le.giornaliere()                    # pannello giornaliero con il funding, 2020-2024, cinque giorni del 2022 riempiti
    ore = le.ore("BTCUSDT")                   # candele a 1 ora
    fun = le.funding("ETHUSDT")               # i regolamenti uno per uno
    g, x = le.minuti("ETHUSDT", "2021-06")    # giorni e candele a 1 minuto (giorni x 1440 x apertura, massimo, minimo, chiusura), None se il mese non c'è
"""
from __future__ import annotations

import gzip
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
_aperta: int | None = None                                     # la prova per cui il 2025-2026 è aperto (`apri`); di norma nessuna


class DatoMancante(LookupError):
    """Il dato chiesto non c'è in casa (moneta, contratto o file): si conta e si nomina, non vale zero."""


def apri(prova: int) -> None:
    """Da qui in poi ogni lettura arriva alla fine dei dati: **solo** per una prova già aperta dalla sessione principale in `research/vault/aperture.json`, con le regole di calcolo identiche.
    Il programma chiama ``apri`` una volta, all'inizio; prima di guardare il 2025-2026 rifà il 2021-2024 e controlla che le operazioni siano le stesse."""
    global _aperta
    vault._deve_essere_aperto(prova)
    _aperta = prova
    for c in (_pannello, _rilanci, _giornaliere, _ultimi_giorni, _ultima_ora_viva):
        c.cache_clear()


def chiudi() -> None:
    """Torna al solo periodo di sviluppo."""
    global _aperta
    if _aperta is None:
        return
    _aperta = None
    for c in (_pannello, _rilanci, _giornaliere, _ultimi_giorni, _ultima_ora_viva):
        c.cache_clear()


def _fine_giorno() -> int:
    """Il primo giorno che non si può leggere."""
    return 10 ** 6 if _aperta else vault.GIORNO_FINE + 1


def _ms_fine() -> int:
    return _fine_giorno() * 86_400_000


def _parti() -> tuple:
    return ("fino_2024", "chiuso") if _aperta else ("fino_2024",)


def _nome(colonna: str) -> str:
    """Una moneta rilanciata dal 2025 in poi, fino al 2024 è una moneta sola: senza la coda `_prima_del_2025-…`, che è una data del periodo chiuso."""
    base, _, g = colonna.partition("_prima_del_")
    return base if g >= "2025" and not _aperta else colonna


@lru_cache(maxsize=4)
def _riempimento_grezzo(nome: str) -> dict:
    return {k: d.drop(columns="colonna").reset_index(drop=True) for k, d in pd.read_csv(RIEMPIMENTI / nome).groupby("colonna")}


def _riempimento(nome: str) -> dict:
    """{colonna: righe} di uno dei tre file dei riempimenti."""
    return {_nome(k): d for k, d in _riempimento_grezzo(nome).items()}


@lru_cache(maxsize=1)
def _pannello() -> dict:
    from research.programma7 import pannello_pieno
    return pannello_pieno.riempi(vault.pannello_aperto(_aperta)) if _aperta else pannello_pieno.sviluppo()


@lru_cache(maxsize=1)
def _rilanci() -> dict:
    """{simbolo: giorno del rilancio}: servono a dare a ogni colonna i soli suoi giorni."""
    r = _pannello().get("rilanci") or {}
    return {k: g for k, g in r.items() if _aperta or str(g) < "2025"}


def _base(colonna: str) -> tuple:
    """Il simbolo dei file di una colonna e i giorni ``[dal, al)`` che le spettano."""
    from research.programma6 import seconda as sc
    base, dal, al = sc.simbolo_base(_nome(colonna), _rilanci())
    return base, dal or 0, min(_fine_giorno(), al or _fine_giorno())


@lru_cache(maxsize=1)
def _giornaliere() -> dict:
    p = _pannello()
    p = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in p.items()}
    p["simboli"] = [_nome(n) if np.isfinite(p["close"][:, j]).any() else f"{n} (vuota)" for j, n in enumerate(p["simboli"])]
    t0, T = int(p["t0"]), p["close"].shape[0]
    col = {n: j for j, n in enumerate(p["simboli"])}
    for n, d in _riempimento("riempimenti_giorni.csv").items():                     # giorni che i file mensili non hanno
        for r in d.itertuples(index=False):
            for c in (*OHLC, "quote_volume", "taker_buy_quote_volume"):
                p[c][int(r.giorno) - t0, col[n]] = getattr(r, c)
    vivi = np.isfinite(p["close"]) & (p["quote_volume"] > 0)
    nuovi = _riempimento("riempimenti_funding.csv.gz")
    for n, j in col.items():
        g = np.flatnonzero(vivi[:, j])
        if not len(g):
            continue
        ultimo, toccati = g[-1], {int(x) - t0 for x in (nuovi[n]["ts"] // 60_000 - 1) // 1440} if n in nuovi else set()
        # l'ultimo giorno si rifà sempre: il 31 dicembre 2024 comprendeva il regolamento del 1° gennaio, e un contratto chiuso quelli dopo la sua fine
        try:
            f = funding(n)
            somme = f.groupby((f["ts"] // 60_000 - 1) // 1440)["tasso"].sum()
        except DatoMancante:
            somme = pd.Series(dtype=float)
        for k in toccati | ({ultimo} if ultimo < T - 1 or not _aperta else set()):
            if 0 <= k < T and vivi[k, j]:
                p["funding"][k, j], p["funding_stimato"][k, j] = somme.get(k + t0, 0.0), False
        senza = g[1:][~np.isin(g[1:] + t0, somme.index)]                            # giorni con scambi e nessun regolamento: zero, ma segnato
        p["funding_stimato"][[k for k in senza if k != ultimo], j] = True
    p["funding"][~vivi] = 0.0                                                       # senza scambi nessuno paga: contratto fermo, finito o non ancora nato
    # via le colonne senza nessun dato: sono nomi di contratti nati dopo
    ci_sono = np.flatnonzero(np.isfinite(p["close"]).any(0))
    p = {k: (v[:, ci_sono] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in p.items()}
    p["simboli"] = [p["simboli"][j] for j in ci_sono]
    for k in ("rilanci", "non_monete"):                                             # nemmeno le date del periodo chiuso
        p[k] = {n: g for n, g in (p.get(k) or {}).items() if _aperta or str(g) < "2025"}
    return p


def giornaliere() -> dict:
    """Il pannello giornaliero di 392 monete con il funding, pieno (`research/dati_nuovi/riempimenti.py`).

    Il funding del giorno d è di chi tiene la posizione quel giorno: i regolamenti dopo le 00:00 di d fino alle 00:00 del giorno dopo, e mai oltre la fine del contratto; il 31 dicembre 2024 si ferma prima del 1° gennaio.
    ``funding_stimato`` segna i pochi giorni con scambi in cui il dato non esiste."""
    return {k: (v.copy() if isinstance(v, (np.ndarray, list, dict)) else v) for k, v in _giornaliere().items()}


def ore(simbolo: str) -> pd.DataFrame:
    """Candele a 1 ora (solo prezzi, indice = ora dall'epoca), con i giorni mancanti riempiti. Ogni colonna ha solo le sue ore, anche le monete rilanciate."""
    from research.programma6 import esecuzione as ex
    base, dal, al = _base(simbolo)
    d = vault.ore_aperte(_aperta, base) if _aperta else ex.ore_di(base)
    d = d[OHLC].dropna(how="all") if len(d) else pd.DataFrame(columns=OHLC, dtype=float)
    d = d[(d.index >= dal * 24) & (d.index < al * 24)]
    r = _riempimento("riempimenti_ore.csv.gz").get(_nome(simbolo))
    if r is not None:
        d = d.combine_first(r.set_index("ora")[OHLC]).sort_index()
    d = d[(d.index >= dal * 24) & (d.index < al * 24)]
    if d.empty:
        raise DatoMancante(f"nessuna ora di {simbolo}")
    return d


@lru_cache(maxsize=1)
def _ultimi_giorni() -> dict:
    """{colonna: ultimo giorno con scambi}: dice senza leggere le ore chi è finito."""
    p = _pannello()
    vivi = p["quote_volume"] > 0
    u = {_nome(n): int(np.flatnonzero(vivi[:, j])[-1]) + int(p["t0"]) for j, n in enumerate(p["simboli"]) if vivi[:, j].any()}
    for n, d in _riempimento("riempimenti_giorni.csv").items():
        u[n] = max(u[n], int(d["giorno"].max()))
    return u | {"": int(p["t0"]) + len(vivi) - 1}


@lru_cache(maxsize=1000)
def _ultima_ora_viva(simbolo: str) -> int | None:
    """L'ultima ora in cui il prezzo si è mosso, se il contratto è finito; None se scambia ancora alla fine dei dati."""
    if _ultimi_giorni().get(_nome(simbolo), 0) >= _ultimi_giorni()[""] - 1:
        return None
    o = ore(simbolo)
    mosse = o.index[(o["high"] > o["low"]).to_numpy()]
    fine = ore("BTCUSDT").index[-1] if _aperta else vault.ORA_FINE - 1
    return int(mosse[-1]) if len(mosse) and mosse[-1] < fine - 24 else None


def minuti(simbolo: str, mese: str):
    """Candele a 1 minuto di un mese («2021-06»): (giorni dall'epoca, giorni x 1440 x 4); None se il mese non è in casa. In un mese possono mancare dei giorni: si guarda sempre ``giorni``."""
    if mese >= "2025" and not _aperta:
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
    pezzi = [np.load(f) for f in sorted((m.DATI / base).glob("????-??.npz")) if _aperta or f.stem < "2025"]
    if not pezzi:
        raise DatoMancante(f"nessun mese a 5 minuti di {simbolo}")
    d = pd.DataFrame(np.concatenate([z["ohlc"] for z in pezzi], axis=1).T, index=np.concatenate([z["t"] for z in pezzi]), columns=OHLC)
    return d[(d.index >= dal * 288) & (d.index < al * 288)]


def funding(colonna: str) -> pd.DataFrame:
    """I regolamenti uno per uno (ts in millisecondi, tasso) di una colonna del pannello, ognuna con i soli suoi giorni e fino alla fine del contratto; i tassi che mancavano sono quelli veri."""
    from research.programma6 import seconda as sc
    base, dal, al = _base(colonna)
    arch, api, _, _ = sc._regolamenti(base, api=bool(_aperta))
    d = pd.concat([arch, api]) if len(api) else arch
    r = _riempimento("riempimenti_funding.csv.gz").get(_nome(colonna))
    if r is not None:
        d = pd.concat([d, r[~(r["ts"] // 60_000).isin(d["ts"] // 60_000)]])
    d = d.sort_values("ts")
    d = d[(d["ts"] >= dal * 86_400_000) & (d["ts"] < min(al * 86_400_000, _ms_fine()))]
    try:
        viva = _ultima_ora_viva(colonna)
    except DatoMancante:
        viva = None
    if viva is not None:
        d = d[d["ts"] <= (viva + 1) * 3_600_000 + 60_000]
    if d.empty:
        raise DatoMancante(f"nessun regolamento di {colonna}")
    return d.reset_index(drop=True)


def _sul_pannello(pan: dict) -> dict:
    if int(pan["t0"]) + pan["close"].shape[0] - 1 > vault.GIORNO_FINE and not _aperta:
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
    """Ore x monete: il premio del perpetuo sull'indice a pronti, alla chiusura dell'ora. **Solo delle monete passate fra le 100 più scambiate**, scelte con tutta la storia: resta per le prove vecchie, le nuove usano `premio_completo`."""
    from research.programma6 import diciannovesima as m
    return _con_i_nomi_dei_file(pan, m.premio_orario, 24)


def volume_a_pronti(pan: dict) -> np.ndarray:
    """Giorni x monete: il volume a pronti in USDT. **Solo delle monete passate fra le 100 più scambiate**, scelte con tutta la storia: resta per le prove vecchie, le nuove usano `pronti_completi`."""
    from research.programma6 import ventesima as m
    return _con_i_nomi_dei_file(pan, m.volume_a_pronti, 1)


class DatiIncompleti(RuntimeError):
    """In casa manca un file che nell'archivio pubblico esiste: il vuoto direbbe qualcosa che allora non si sapeva. Ci si ferma e si rilancia lo scarico."""


@lru_cache(maxsize=1)
def _archivio_premio_pronti() -> dict:
    """{simbolo: {premio_mesi: [mesi], spot: [mesi], nome_spot}}: che cosa c'era nell'archivio di Binance il giorno dello scarico."""
    from research.dati_nuovi import premio_pronti as pp
    return json.loads(gzip.decompress(pp.ELENCO.read_bytes()))


def _completo(pan: dict, tipo: str, per_giorno: int, colonna: str) -> np.ndarray:
    """Il dato di tutti i contratti del pannello, dai file di casa e da quelli di `research/dati_nuovi/premio_pronti.py`; si ferma se ne manca uno che l'archivio ha."""
    from research.dati_nuovi import premio_pronti as pp
    from research.programma5.strumenti import motore5 as m5
    T, N = _sul_pannello(pan)["close"].shape
    t0, arch, mancano = int(pan["t0"]), _archivio_premio_pronti(), []
    out = np.full((T * per_giorno, N), np.nan)
    a, b = (str(np.datetime64(g, "D")) for g in (t0, t0 + T - 1))                           # i pronti si leggono anche prima che nasca il perpetuo, come `volume_a_pronti`
    serve = lambda m: a[:len(m)] <= m <= b[:len(m)]  # noqa: E731
    for j, n in enumerate(pan["simboli"]):
        base, dal, al = _base(n)
        file = pp.file_di(base, tipo)
        voce = arch.get(base)
        if voce is None or any(serve(m) and m not in file for m in voce[tipo]):
            mancano.append(n)
            continue
        for m in sorted(filter(serve, file)):
            d = m5._csv_da_zip(file[m], m5.KLINE)
            g = (m5._ms(d["open_time"]).to_numpy() // (86_400_000 // per_giorno)).astype(np.int64)
            k = (g >= max(dal, t0) * per_giorno) & (g < min(al, t0 + T) * per_giorno)
            out[g[k] - t0 * per_giorno, j] = d[colonna].to_numpy(float)[k]
    if mancano:
        raise DatiIncompleti(f"{tipo}: {len(mancano)} contratti senza un file che nell'archivio c'è, o mai cercati ({', '.join(mancano[:8])}): python3 -m research.dati_nuovi.premio_pronti")
    return out


def premio_completo(pan: dict) -> np.ndarray:
    """Come `premio_orario`, ma di **tutti** i contratti: chi non ce l'ha non ce l'ha nemmeno nell'archivio di Binance. Da usare in ogni prova nuova."""
    return _completo(pan, "premio_mesi", 24, "close").astype(np.float32)


def pronti_completi(pan: dict) -> np.ndarray:
    """Come `volume_a_pronti`, ma di **tutti** i contratti: il vuoto vuol dire che su Binance la coppia a pronti quel giorno non c'era. Da usare in ogni prova nuova."""
    return _completo(pan, "spot", 1, "quote_volume")


def posizioni(pan: dict) -> dict:
    """Giorni x monete: interesse aperto in USDT, ultimo valore del giorno (``oi``); rapporto comprati/venduti dei conti grandi (``grandi``) e di tutti (``tutti``), media del giorno.
    **Fuori dalle prime 100 il dato c'è soprattutto per chi sta per entrarci** (2022: 51% contro 5% entro 30 giorni): si usa solo per le monete che in quella decisione sono fra le prime 100, e che manchi non è mai un segnale."""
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
    return [(ms, titoli[i], sigla) for ms, i, sigla in {"quotazione": m.eventi_quotazione, "rimozione": m.eventi_rimozione, "monitoraggio": m.eventi_monitoraggio}[tipo]() if ms < _ms_fine()]


# ---- i dati scaricati il 1° gennaio 2027 (`research/dati_nuovi/`) ----
_CORRETTO_DOPO = re.compile(r"(updat|amend|correct|revis|edit)\w*[^.\n]{0,80}20(2[5-9])", re.I)


def testi_annunci() -> list:
    """Il testo intero degli annunci di Binance, in ordine di tempo: sezione, titolo, ms, testo. Non sono tutti: sono stati scelti per parole del titolo.
    È il testo di oggi. I pochi che dichiarano una correzione fatta dal 2025 in poi sono tolti; altre correzioni possono non vedersi."""
    r = [json.loads(x) for p in _parti() for x in (NUOVI / "annunci" / f"testi_{p}.jsonl").open(encoding="utf-8")]
    return sorted(({k: v for k, v in x.items() if k != "ultima_modifica"} for x in r
                   if x["ms"] < _ms_fine() and (_aperta or not (int(x.get("ultima_modifica") or 0) >= MS_FINE or _CORRETTO_DOPO.search(x["testo"])))), key=lambda x: x["ms"])


def saldi_ethereum() -> pd.DataFrame:
    """Giorni x gettoni: quante monete stanno alle 00:00 UTC nei portafogli di Binance su Ethereum (elenco di oggi: nel 2021 nessuno lo aveva)."""
    gettoni = json.loads((NUOVI / "saldi_ethereum" / "gettoni.json").read_text(encoding="utf-8"))
    righe = {}
    for x in (x for p in _parti() for x in (NUOVI / "saldi_ethereum" / f"saldi_{p}.jsonl").open(encoding="utf-8")):
        d = json.loads(x)
        righe[d["giorno"]] = {k: sum(map(int, v.values())) / 10 ** (18 if gettoni[k]["decimali"] is None else gettoni[k]["decimali"]) for k, v in d["saldi"].items()}
    return pd.DataFrame.from_dict(righe, orient="index").sort_index()


def tassi_ethereum() -> pd.DataFrame:
    """Giorni x mercato («compound_v2|USDC»): il tasso annuo a cui si prendono in prestito i dollari digitali, letto alle 00:00 UTC del giorno; in frazione (0,048 = 4,8%)."""
    return pd.concat([pd.DataFrame.from_dict(json.loads((NUOVI / "tassi_ethereum" / f"tassi_{p}.json").read_text(encoding="utf-8")), orient="index") for p in _parti()]).sort_index()


def coinmetrics(tipo: str, moneta: str) -> pd.DataFrame:
    """«valore_al_costo» (valore di mercato diviso valore al costo) o «borse» (entrate, uscite e saldi delle borse, solo btc ed eth), un valore al giorno, **noto solo a fine giornata**."""
    f = [x for p in _parti() if (x := NUOVI / "coinmetrics" / tipo / p / f"{moneta.lower()}.csv.gz").exists()]
    if not f:
        raise DatoMancante(f"{tipo} di {moneta}: nomi in casa con contratti_coinmetrics(\"{tipo}\")")
    return pd.concat([pd.read_csv(x) for x in f]).set_index("giorno").sort_index()


def contratti_coinmetrics(tipo: str) -> list:
    """I nomi delle serie di CoinMetrics in casa (alcune hanno la coda della rete: «matic_eth»)."""
    return sorted({f.name.split(".")[0] for p in _parti() for f in (NUOVI / "coinmetrics" / tipo / p).glob("*.csv.gz")})


def trimestrali(contratto: str, passo: str = "1h", mercato: str = "um") -> pd.DataFrame:
    """Le candele di un contratto a tre mesi di Binance («BTCUSDT_230331»; ``mercato="cm"`` per quelli in moneta), fino alla scadenza (le 08:00 UTC dell'ultimo giorno)."""
    scadenza = datetime.strptime("20" + re.search(r"_(\d{6})$", contratto)[1], "%Y%m%d").replace(tzinfo=timezone.utc).timestamp() * 1000 + 8 * 3_600_000
    nomi, righe = ["ts", "open", "high", "low", "close", "volume"], []
    for f in (x for p in _parti() for x in sorted((NUOVI / "trimestrali" / "binance" / p / mercato / passo).glob(f"{contratto}-*.zip"))):
        z = zipfile.ZipFile(f)
        righe += [r[:6] for r in (x.decode().strip().split(",") for x in z.open(z.namelist()[0])) if r[0].isdigit()]
    if not righe:
        raise DatoMancante(f"{contratto} ({mercato}, {passo})")
    d = pd.DataFrame(righe, columns=nomi).astype({"ts": np.int64, **{k: float for k in nomi[1:]}})
    return d[d["ts"] < min(_ms_fine(), scadenza)].drop_duplicates("ts").reset_index(drop=True)


def contratti_trimestrali(mercato: str = "um") -> list:
    """I nomi dei contratti a tre mesi che ci sono in casa."""
    return sorted({f.name.split("-")[0] for p in _parti() for f in (NUOVI / "trimestrali" / "binance" / p / mercato / "1h").glob("*.zip")})


def trimestrali_deribit(contratto: str, passo: str = "1D") -> pd.DataFrame:
    """Le candele di un contratto a tre mesi di Deribit («BTC-25DEC20», 2018-2021), al giorno («1D») o all'ora («60»), fino alla scadenza delle 08:00 UTC; prezzi in dollari."""
    f = NUOVI / "trimestrali" / "deribit" / f"{contratto}.json"
    if not f.exists():
        raise DatoMancante(contratto)
    d = json.loads(f.read_text(encoding="utf-8"))[passo]
    scadenza = datetime.strptime(contratto.split("-")[1].title(), "%d%b%y").replace(tzinfo=timezone.utc).timestamp() * 1000 + 8 * 3_600_000
    t = pd.DataFrame({"ts": d["ticks"], **{k: d[k] for k in (*OHLC, "volume")}})
    return t[t["ts"] < min(_ms_fine(), scadenza)].reset_index(drop=True)
