"""Prova 071: segnale e calendario delle entrate. Non legge prezzi."""
from pathlib import Path
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

TFF = Path(__file__).resolve().parents[1] / "dati" / "p071" / "tmp" / "tff.csv"
VALUTE = ["EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "MXN"]
COLONNE = {"A": ("asset_mgr_positions_long", "asset_mgr_positions_short", 1),
           "B": ("lev_money_positions_long", "lev_money_positions_short", 1),
           "C": ("nonrept_positions_long_all", "nonrept_positions_short_all", -1)}
SENZA = [("2018-12-18", "2019-03-05"), ("2023-01-31", "2023-03-21")]
NY = "America/New_York"
# più il lutto nazionale del 5 dicembre 2018 (uffici federali chiusi: aggiunta alle regole)
FESTE = set(USFederalHolidayCalendar().holidays("2015-01-01", "2025-01-31")) | {pd.Timestamp("2018-12-05")}


def rapporti() -> pd.DataFrame:
    return pd.read_csv(TFF, parse_dates=["d"], dtype={"cftc_contract_market_code": str})


def segnali(versione: str) -> pd.DataFrame:
    t = rapporti(); a, b, verso = COLONNE[versione]; out = {}
    for v in VALUTE:
        g = t[t.v == v].sort_values("d").set_index("d")
        f = ((g[a] - g[b]) / g["open_interest_all"]).diff(4)
        out[v] = verso * f / f.shift(1).rolling(52, min_periods=40).std()
    out = pd.DataFrame(out)[VALUTE]; out["USD"] = 0.0
    return out


def calendario_entrate() -> pd.DataFrame:
    """Una riga per rapporto: data, venerdì ordinario, pubblicazione (con le feste), entrata, senza segnale."""
    righe = []
    for d in sorted(rapporti()["d"].unique()):
        d = pd.Timestamp(d); lun = d - pd.Timedelta(days=d.dayofweek); ven = lun + pd.Timedelta(days=4)
        festa = any(lun + pd.Timedelta(days=k) in FESTE for k in (2, 3, 4))
        pub = lun + pd.Timedelta(days=7) if festa else ven
        entra = lun + pd.Timedelta(days=8 if festa else 7)
        ora = lambda g, h, m=0: (g + pd.Timedelta(hours=h, minutes=m)).tz_localize(NY)
        righe.append({"rapporto": d, "festa": festa, "ordinaria": ora(ven, 15, 30), "pubblicazione": ora(pub, 15, 30),
                      "entrata": ora(entra, 11), "senza": any(pd.Timestamp(x) <= d <= pd.Timestamp(y) for x, y in SENZA)})
    return pd.DataFrame(righe)
