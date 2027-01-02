"""Le **offerte** in acquisto e in vendita di Dukascopy, con le quantità, ridotte al minuto: EURUSD, GBPUSD, XAUUSD (oro), XAGUSD (argento), USDJPY (solo per cercare: finisce a ottobre 2022).

Fonte pubblica e senza registrazione: huggingface.co, archivio `vessel888/dukascopy-ticks` (ogni cambio di offerta). Non sono scambi eseguiti: è quanto un solo intermediario
offre di comprare e di vendere al prezzo migliore, in milioni (per i metalli l'unità dell'intermediario). Ora di Greenwich, indice = inizio del minuto.

    from forex.ricerca import offerte
    offerte.minuti("EURUSD")          gli anni di `anni_di_ricerca`: 2016-2020 per chi cerca, fino al 2024 solo con il giudizio aperto

Colonne: o h l c = prezzo a cui si vende (il migliore in acquisto); ac = prezzo a cui si compra, ultimo del minuto; dm = differenza media fra i due, in frazione del prezzo; n = cambi
di offerta; qa, qv = quantità media offerta in acquisto e in vendita; sq = squilibrio medio (qa - qv) / (qa + qv); su, giu = quante volte il prezzo di mezzo sale o scende;
fl = flusso delle offerte (quantità che si aggiunge in acquisto meno quella che si aggiunge in vendita, al prezzo migliore, come in Cont, Kukanov e Stoikov 2014).

    python3 -m forex.ricerca.offerte EURUSD 2016 2017 ...          scarica (mai gli anni del periodo chiuso); un mese alla volta, l'originale si cancella subito"""
from __future__ import annotations
import json, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar

DOVE, ARCHIVIO = ar.DATI / "offerte", "https://huggingface.co/{}datasets/vessel888/dukascopy-ticks/{}"
COPPIE, ULTIMO, PAUSA = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD", "USDJPY"), 2024, 4


def riduci(d: pd.DataFrame) -> pd.DataFrame:
    """Dai cambi di offerta al minuto."""
    d = d.sort_values("timestamp", kind="stable"); d = d[(d.askPrice > 0) & (d.bidPrice > 0) & (d.askPrice >= d.bidPrice)]
    b, a, qb, qa = (d[c].to_numpy(float) for c in ("bidPrice", "askPrice", "bidVolume", "askVolume")); m = (a + b) / 2; p = lambda x: np.r_[x[:1], x[:-1]]
    fl = np.where(b >= p(b), qb, 0) - np.where(b <= p(b), p(qb), 0) - np.where(a <= p(a), qa, 0) + np.where(a >= p(a), p(qa), 0); fl[:1] = 0
    x = pd.DataFrame({"b": b, "ac": a, "dm": (a - b) / m, "qa": qb, "qv": qa, "sq": (qb - qa) / np.maximum(qb + qa, 1e-12), "su": m > p(m), "giu": m < p(m), "fl": fl})
    g = x.groupby(pd.to_datetime(d.timestamp.to_numpy() // 60_000 * 60_000, unit="ms")); o = g["b"].agg(o="first", h="max", l="min", c="last"); o["ac"] = g["ac"].last(); o["n"] = g.size()
    for k in ("dm", "qa", "qv", "sq"): o[k] = g[k].mean()
    for k in ("su", "giu", "fl"): o[k] = g[k].sum()
    return o.rename_axis("minuto")


def prendi(indirizzo: str) -> bytes:
    """Una richiesta alla volta, con calma; se il sito dice «troppe richieste» si aspetta quanto chiede."""
    for _ in range(12):
        time.sleep(PAUSA)
        try: return urllib.request.urlopen(indirizzo, timeout=300).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(600, int(e.headers.get("Retry-After") or 120) + 5))
    raise RuntimeError("il sito continua a rifiutare")


def scarica(coppia: str, anno: int) -> Path:
    if anno > ULTIMO: raise LookupError(f"{anno}: periodo chiuso, non si scarica")
    f = DOVE / f"{coppia}_{anno}.parquet"
    if f.exists(): return f
    DOVE.mkdir(parents=True, exist_ok=True); pezzi = []
    elenco = json.loads(prendi(ARCHIVIO.format("api/", f"tree/main/data/{coppia}?limit=1000"))); date = lambda x: x.split("/")[-1][:-8].split("_")[:2]; nomi = sorted(y["path"] for y in elenco if y["path"].endswith(".parquet"))
    for x in nomi:
        da, a = date(x)
        if any(y != x and date(y)[0] <= da and date(y)[1] >= a for y in nomi): continue                          # per i metalli i file da 15 giorni ripetono quelli da 30
        if int(da[:4]) > anno or int(a[:4]) < anno or int(a[:4]) > ULTIMO: continue        # mai un file che tocca il periodo chiuso: il 2024 finisce al 13 dicembre
        mese = DOVE / "mesi" / f"{coppia}_{da}_{a}.parquet"; mese.parent.mkdir(exist_ok=True)
        if not mese.exists():
            with tempfile.NamedTemporaryFile(suffix=".parquet") as t: t.write(prendi(ARCHIVIO.format("", "resolve/main/" + x))); t.flush(); riduci(pd.read_parquet(t.name)).to_parquet(mese)
        pezzi.append(pd.read_parquet(mese))
    d = pd.concat(pezzi).sort_index(); d = d[~d.index.duplicated() & (d.index.year == anno)]; d.to_parquet(f); return f


def minuti(coppia: str, anni=None) -> pd.DataFrame:
    return ar.taglia(pd.concat([pd.read_parquet(DOVE / f"{coppia}_{a}.parquet") for a in ar._anni(anni)]).sort_index())


if __name__ == "__main__":
    for a in sys.argv[2:]: f = scarica(sys.argv[1], int(a)); d = pd.read_parquet(f); print(f.name, len(d), "minuti,", d.index[0].date(), d.index[-1].date(), flush=True)
