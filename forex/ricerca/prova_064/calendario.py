"""Calendario delle aste del Tesoro e degli annunci calcolati, prova 64. Nessun prezzo.

  python3 /home/user/agentic_trading_system/forex/ricerca/prova_064/calendario.py     scarica (solo 2015-2024) e conta i casi
"""
from __future__ import annotations
import json
import urllib.request
from pathlib import Path
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_064")
DATI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p064")
URL = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
       "?filter=auction_date:gte:2015-01-01,auction_date:lte:2024-12-31,security_type:in:(Note,Bond)"
       "&fields=auction_date,announcemt_date,security_type,security_term,bid_to_cover_ratio,inflation_index_security,floating_rate"
       "&page[size]=10000")


def scarica() -> pd.DataFrame:
    f = DATI / "aste.json"
    if not f.exists():
        testo = urllib.request.urlopen(URL, timeout=90).read()
        f.write_bytes(testo)
    grezzo = json.loads(f.read_text())
    assert grezzo["meta"]["total-pages"] == 1
    d = pd.DataFrame(grezzo["data"])
    d["auction_date"] = pd.to_datetime(d["auction_date"])
    d["announcemt_date"] = pd.to_datetime(d["announcemt_date"], errors="coerce")
    d["bid_to_cover_ratio"] = pd.to_numeric(d["bid_to_cover_ratio"], errors="coerce")
    assert d["auction_date"].max() <= pd.Timestamp("2024-12-31")
    return d.sort_values("auction_date", kind="stable").reset_index(drop=True)


def aste_deboli(d: pd.DataFrame) -> set:
    """Giorni con almeno un'asta nominale a tasso fisso sotto la media delle 12 precedenti della stessa scadenza."""
    n = d[(d["inflation_index_security"] == "No") & (d["floating_rate"] == "No")].copy()
    parti = n["security_term"].str.extract(r"^(?:(\d+)-Year)?\s*(?:(\d+)-Month)?").fillna(0).astype(int)
    assert (parti[0] + parti[1] > 0).all()
    n["anni"] = (parti[0] + parti[1] / 12 + 0.5).astype(int)
    assert n["bid_to_cover_ratio"].notna().all()
    media = n.groupby("anni")["bid_to_cover_ratio"].transform(lambda x: x.shift(1).rolling(12, min_periods=12).mean())
    return set(n.loc[n["bid_to_cover_ratio"] < media, "auction_date"])


def annunci() -> dict:
    """Data dell'annuncio -> elenco dei tipi, 2015-2024."""
    feste = set(USFederalHolidayCalendar().holidays("2014-12-01", "2025-01-31"))
    inizio, fine = pd.Timestamp("2015-01-01"), pd.Timestamp("2024-12-31")
    out: dict = {}

    def metti(g, tipo):
        if inizio <= g <= fine:
            out.setdefault(g, []).append(tipo)

    for t in pd.date_range(inizio, fine, freq="W-THU"):
        metti(t - pd.Timedelta(days=1) if t in feste else t, "sussidi")
    for m in pd.period_range("2014-12", "2024-12", freq="M"):
        ultimo = m.to_timestamp(how="end").normalize()
        metti(ultimo - pd.Timedelta(days=(ultimo.dayofweek - 1) % 7), "fiducia")
        dodici = m.to_timestamp() + pd.Timedelta(days=11)
        domenica = dodici - pd.Timedelta(days=(dodici.dayofweek + 1) % 7)
        v = domenica + pd.Timedelta(days=5 + 21)
        if v in feste:
            v -= pd.Timedelta(days=1)
        metti(v, "occupazione")
        metti(v - pd.Timedelta(days=2), "privati")
    return dict(sorted(out.items()))


def giorni(anni=range(2016, 2025)) -> dict:
    """{'A': giorni validi, 'B': validi con asta debole il giorno prima, 'senza': annunci non preceduti da un'asta}"""
    d = scarica()
    aste, deboli = set(d["auction_date"]), aste_deboli(d)
    ann = {g: k for g, k in annunci().items() if g.year in anni}
    prima = {g: g - pd.tseries.offsets.BDay(1) for g in ann}
    return {"A": [g for g in ann if prima[g] in aste], "B": [g for g in ann if prima[g] in deboli],
            "senza": [g for g in ann if prima[g] not in aste], "tipi": ann}


if __name__ == "__main__":
    d = scarica()
    g = giorni()
    s = pd.Series(1, index=pd.DatetimeIndex(g["A"]))
    print("righe aste", len(d), "dal", d["auction_date"].min().date(), "al", d["auction_date"].max().date())
    print("anticipo minimo dell'annuncio dell'asta (giorni)", (d["auction_date"] - d["announcemt_date"]).dt.days.min(), "mancanti", int(d["announcemt_date"].isna().sum()))
    print("validi", len(s), s.groupby(s.index.year).sum().tolist())
    for k in ["sussidi", "fiducia", "privati", "occupazione"]:
        print(k, sum(k in g["tipi"][x] for x in g["A"]), end="; ")
    print("\nB", len(g["B"]), "senza asta", len(g["senza"]))
    print("per giorno della settimana", s.groupby(s.index.dayofweek).sum().to_dict())
    print("2015-01-15 valido", pd.Timestamp("2015-01-15") in giorni(range(2015, 2016))["A"])
