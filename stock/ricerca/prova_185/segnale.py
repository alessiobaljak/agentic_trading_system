"""Prova 185: dati preparati, D(g) e giorni ricchi. Nessun rendimento di fondi qui. Letture: AMBIGUITA.md."""
import gzip, json
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import vault, dati_comuni as dc

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
P22 = dc.DATI / "p22_sec"
INIZIO, FINE = pd.Timestamp("2020-07-01"), pd.Timestamp("2024-12-31")


def calendario() -> pd.DatetimeIndex:
    d = pd.read_csv(DATI / "barre_SPY_raw.csv", parse_dates=["g"])
    return pd.DatetimeIndex(d.g)


def societarie():
    j = json.load(gzip.open(DATI / "azioni_societarie.json.gz", "rt"))
    div = pd.DataFrame(j.get("cash_dividends", []))
    for c in ("ex_date", "payable_date"):
        div[c] = pd.to_datetime(div[c])
    fra = {}
    for k in ("forward_splits", "reverse_splits"):
        for r in j.get(k, []):
            fra.setdefault(r["symbol"], {})[pd.Timestamp(r["ex_date"])] = r["new_rate"] / r["old_rate"]
    for r in j.get("stock_dividends", []):
        fra.setdefault(r["symbol"], {}).setdefault(pd.Timestamp(r["ex_date"]), 1 + r["rate"])
    return div, fra


def fattore(fra, s, dopo, fino) -> float:
    f = 1.0
    for g, k in fra.get(s, {}).items():
        if dopo < g <= fino:
            f *= k
    return f


def ordinari(div: pd.DataFrame) -> pd.DataFrame:
    d = div[(~div["special"].astype(bool)) & (~div["foreign"].astype(bool))]
    d = d[d.ex_date <= vault.FINE_SVILUPPO]
    return d.drop_duplicates(["symbol", "ex_date", "rate"])


@lru_cache(maxsize=None)
def depositi(cik: int, fraz: tuple = ()) -> tuple:
    """((filed, end, valore)) ordinati per filed; scartati gli errori di unita' (oltre 20 volte la mediana dei 5 precedenti, dopo i frazionamenti, o sotto 100.000 azioni)."""
    f = DATI / f"azioni_{cik:010d}.json"
    if f.exists():
        R = [(x[2], x[0], x[1]) for x in json.loads(f.read_text())]
    else:
        p = P22 / f"fatti_{cik:010d}.json.gz"
        R = [(x[4], x[2], x[3]) for x in json.load(gzip.open(p, "rt")) if x[0] == "EntityCommonStockSharesOutstanding"] if p.exists() else []
    prima = {}
    for filed, end, v in sorted(R):              # per ogni data di riferimento la prima presentazione
        if v > 0 and end not in prima:
            prima[end] = (pd.Timestamp(filed), pd.Timestamp(end), float(v))
    out, visti = [], []
    for r in sorted(prima.values()):
        if r[2] < 1e5:
            continue
        rif = [p[2] * float(np.prod([k for g, k in fraz if p[1] < g <= r[1]])) for p in visti[-5:]]
        visti.append(r)
        if rif and not 1 / 20 < r[2] / np.median(rif) < 20:
            continue
        out.append(r)
    return tuple(out)


def azioni(cik_m: dict, fra: dict, s: str, g: pd.Timestamp, uso: pd.Timestamp) -> float:
    """Azioni note: ultimo deposito con filed < g, riportato alla data `uso` con i frazionamenti; NaN se manca o e' vecchio."""
    c = cik_m.get(s, {}).get(str(g.year))
    if c is None:
        return np.nan
    scelto = None
    for r in depositi(c, tuple(sorted(fra.get(s, {}).items()))):
        if r[0] >= g:
            break
        if scelto is None or r[1] >= scelto[1]:
            scelto = r
    if scelto is None or (uso - scelto[1]).days > 400:
        return np.nan
    return scelto[2] * fattore(fra, s, scelto[1], uso)


def prezzi_grezzi() -> pd.DataFrame:
    d = pd.read_csv(DATI / "grezzi.csv.gz", parse_dates=["g"], dtype={"sim": str}, keep_default_na=False)
    return d.drop_duplicates(["sim", "g"]).pivot(index="g", columns="sim", values="Close")


def universo_per_mese() -> dict:
    u = dc.universo_mensile(500)
    u = u[u.mese >= "2020-01-01"]
    return {m.to_period("M"): sorted(g.simbolo) for m, g in u.groupby("mese")}


def pagamenti(div, cal, U, P, cik_m, fra) -> pd.DataFrame:
    """Un rigo per titolo-pagamento dell'universo con payable_date dal 2020. g = primo giorno di borsa da payable_date."""
    d = ordinari(div)
    d = d[d.payable_date.notna() & (d.payable_date >= "2020-01-01") & (d.payable_date <= vault.FINE_SVILUPPO)]
    righe = []
    for r in d.itertuples():
        i = cal.searchsorted(r.payable_date)
        if i >= len(cal):
            continue
        g = cal[i]
        if r.symbol not in U.get(g.to_period("M"), []):
            continue
        j = cal.searchsorted(r.ex_date) - 1
        prezzo = P[r.symbol].iloc[max(0, j - 5):j + 1].dropna() if (r.symbol in P and j >= 0) else pd.Series(dtype=float)
        reso = r.rate / prezzo.iloc[-1] if len(prezzo) else np.nan
        n = azioni(cik_m, fra, r.symbol, g, r.ex_date - pd.Timedelta(days=1))
        righe.append((r.symbol, r.ex_date, r.payable_date, g, float(r.rate), n, reso))
    return pd.DataFrame(righe, columns=["sim", "ex", "paga", "g", "importo", "azioni", "resa"])


def serie_D(pag, cal, U, P, cik_m, fra) -> pd.DataFrame:
    """D(g): somma importo*azioni dei pagamenti di g (ex <= g-1, resa <= 10%) / somma prezzo(g-2)*azioni dell'universo del mese di g."""
    buoni = pag[pag.azioni.notna() & ~(pag.resa > 0.10)]
    per_g = {g: x for g, x in buoni.groupby("g")}
    righe = []
    for i in range(2, len(cal)):
        g = cal[i]
        uni = U.get(g.to_period("M"))
        if uni is None:
            continue
        px = P.iloc[P.index.get_loc(cal[i - 2])]
        cap = {}
        for s in uni:
            p = px.get(s, np.nan)
            if p == p:
                n = azioni(cik_m, fra, s, g, cal[i - 2])
                if n == n:
                    cap[s] = p * n
        num = 0.0
        x = per_g.get(g)
        if x is not None:
            num = sum(r.importo * r.azioni for r in x.itertuples() if r.ex <= cal[i - 1] and r.sim in cap)
        tot = sum(cap.values())
        righe.append((g, num / tot, num, tot, len(cap)))
    return pd.DataFrame(righe, columns=["g", "D", "pagato", "valore", "titoli"]).set_index("g")


def sopra_soglia(D: pd.Series) -> pd.Series:
    """Vero se D(g) supera l'80° percentile dei D di g-63..g-1. NaN (manca la finestra) = falso."""
    s = D.rolling(63).quantile(0.8).shift(1)
    return (D > s) & s.notna()


def ultime_tre(cal: pd.DatetimeIndex) -> pd.Series:
    s = pd.Series(range(len(cal)), index=cal)
    r = s.groupby(cal.to_period("M")).rank(ascending=False)
    return r <= 3
