"""I dati del forex per la **ricerca nei dati** (REGOLE_COMUNI.md sezione 4, «Trovare, non indovinare», 2 gennaio 2027), **fermati al 31 dicembre 2020**.

Chi cerca è libero di guardare tutto quello che passa di qui, rendimenti compresi. Il 2021-2024 sono gli anni di giudizio: li calcola un altro ricercatore, una volta
sola, con le ricette già congelate e salvate e con gli strumenti comuni (`dati.py`, `spese.py`, `esame.py`). Non si aprono altri file della cartella dei dati.

    from forex.ricerca import anni_di_ricerca as ar
    ar.minuti("EURUSD")        ar.candele("EURUSD", "4h")      ar.giorni("EURUSD")       ar.in_dollari("CAD")     ar.calendario()
    ar.altri_minuti("SPXUSD")  # borsa americana; anche XAUUSD oro, WTIUSD e BCOUSD petrolio (ora di Greenwich)
    ar.tassi()                 # tassi ufficiali, noti il giorno prima       ar.riunioni()      # decisioni delle banche centrali
    ar.calendario_economico()  # dati economici con previsto e pubblicato: si usa solo la colonna `giorno` (spesso l'ora è persa)
    ar.posizioni()             # rapporto americano per categorie (fotografia del martedì, nota il venerdì alle 15:30 di New York)
    ar.cambi_bce()             # cambi giornalieri della Banca centrale europea dal 1999, contro euro, ore 14:15 di Francoforte
    ar.rendimenti()            # titoli di Stato a due anni, per valuta      ar.indici()        # borse dei paesi, chiusura giornaliera
Le spese: `spese.differenza`, `spese.scarto` e `spese.notte` si usano così come sono (le date oltre il 2020 non servono a nessun segnale).

**Il giudizio** usa lo stesso modulo, così il programma congelato non cambia di una riga: con la variabile d'ambiente FOREX_GIUDIZIO=NNN i dati arrivano al 31 dicembre 2024,
ma solo se la sessione principale ha già scritto la prova in `giudizi.json`, dopo aver salvato le ricette. Chi cerca non la usa mai."""
from __future__ import annotations
import json, os
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

DATI, GIUDIZI = Path(__file__).with_name("dati"), Path(__file__).with_name("giudizi.json")


class AnniDiGiudizio(LookupError):
    """Chiesto un dato del 2021-2024: chi cerca non lo legge."""


def _fine() -> pd.Timestamp:
    n = os.environ.get("FOREX_GIUDIZIO")
    if not n: return pd.Timestamp("2020-12-31")
    if not GIUDIZI.exists() or str(int(n)) not in json.loads(GIUDIZI.read_text(encoding="utf-8")): raise AnniDiGiudizio(f"la prova {n} non ha ricette congelate e salvate (giudizi.json)")
    return pd.Timestamp("2024-12-31")


FINE = _fine(); DOPO = FINE + pd.Timedelta(days=1)
ANNI, STORIA = range(2016, FINE.year + 1), range(2013, FINE.year + 1)      # 2013-2015: solo storia per i segnali, le spese di allora non sono misurate


def taglia(d, colonna: str | None = None):
    """Ferma una tabella all'ultimo giorno che si può leggere, per indice di date o per la colonna detta."""
    q = pd.to_datetime(d[colonna]) if colonna else pd.DatetimeIndex(d.index)
    q = (q.dt.tz_convert("UTC").dt.tz_localize(None) if colonna else q.tz_convert("UTC").tz_localize(None)) if getattr(q.dt if colonna else q, "tz", None) is not None else q
    return d[np.asarray(q < DOPO)]


def _anni(anni) -> list:
    a = list(anni or ANNI)
    if max(a) > FINE.year: raise AnniDiGiudizio(f"{max(a)} è negli anni di giudizio")
    return a


def minuti(coppia: str, anni=None) -> pd.DataFrame: return taglia(dati.minuti(coppia, _anni(anni)))


def candele(coppia: str, passo: str = "h", anni=None) -> pd.DataFrame: return minuti(coppia, anni).resample(passo).agg(dati.AGG).dropna()


def giorni(coppia: str, anni=None) -> pd.DataFrame:
    """Giorni di scambio dalle 17:00 alle 17:00 di New York, data in cui finiscono."""
    d = minuti(coppia, anni); g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    out = d.groupby(g).agg(dati.AGG); out["minuti"] = d.groupby(g).size()
    return out[(out.index.dayofweek < 5) & (out["minuti"] >= 60) & (out.index <= FINE)].rename_axis("giorno")


def in_dollari(valuta: str) -> pd.Series: return taglia(dati.in_dollari(valuta))


def calendario() -> pd.DatetimeIndex: return dati.calendario(fine=str(FINE.date()))


def altri_minuti(nome: str, anni=None) -> pd.DataFrame:
    dove = {"SPXUSD": "p051/tmp", "XAUUSD": "p038", "WTIUSD": "p038", "BCOUSD": "p038"}[nome]
    f = [x for x in (DATI / dove / f"{nome}_{a}.parquet" for a in _anni(anni)) if x.exists()]
    if not f: raise FileNotFoundError(f"{nome} {list(_anni(anni))}")
    return taglia(pd.concat([pd.read_parquet(x) for x in f]).sort_index())


def tassi() -> pd.DataFrame: return taglia(spese.tassi())


def riunioni() -> pd.DataFrame: return taglia(pd.read_csv(Path(__file__).with_name("banche_centrali.csv"), dtype=str, keep_default_na=False), "data").drop(columns="indirizzo")


def calendario_economico() -> pd.DataFrame:
    d = pd.read_csv(DATI / "p061/tmp/scarico/cal_fino2024.csv.gz"); u = pd.to_datetime(d.pop("utc"), utc=True)
    d["giorno"] = (u.dt.tz_convert("Asia/Tehran") + pd.Timedelta(hours=1)).dt.tz_localize(None).dt.normalize()
    return taglia(d, "giorno").reset_index(drop=True)


def posizioni() -> pd.DataFrame:
    """Il rapporto è del martedì ed esce il venerdì (più tardi nelle settimane di festa): l'ultimo che si poteva conoscere è di nove giorni prima della fine."""
    d = pd.read_csv(DATI / "p071/tmp/tff.csv").rename(columns={"report_date_as_yyyy_mm_dd": "martedi"}); d["martedi"] = pd.to_datetime(d.martedi)
    c = {99741: "EUR", 97741: "JPY", 96742: "GBP", 92741: "CHF", 90741: "CAD", 232741: "AUD", 112741: "NZD", 95741: "MXN"}
    d["valuta"] = d.pop("cftc_contract_market_code").astype(int).map(c); d = d[d.valuta.notna() & (d.martedi <= FINE - pd.Timedelta(days=9))].drop(columns=["d", "v"], errors="ignore")
    return d.sort_values(["valuta", "martedi"]).reset_index(drop=True)


def cambi_bce() -> pd.DataFrame:
    d = pd.read_csv(DATI / "p063/bce.csv.gz", index_col=0, parse_dates=True).sort_index(); return taglia(d)


def _per_valuta(cartella: str, prefisso: str, data: str) -> pd.DataFrame:
    s = {}
    for f in sorted((DATI / cartella).glob(f"{prefisso}???.csv")):
        d = pd.read_csv(f); s[f.stem[-3:]] = pd.Series(pd.to_numeric(d[d.columns[1]], errors="coerce").to_numpy(), index=pd.to_datetime(d[d.columns[0]]))
    return taglia(pd.DataFrame(s).sort_index())


def rendimenti() -> pd.DataFrame: return _per_valuta("p007", "rend_", "data")


def indici() -> pd.DataFrame: return _per_valuta("p045/indici", "", "data")
