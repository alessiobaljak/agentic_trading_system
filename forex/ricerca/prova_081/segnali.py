"""Prova 081: le misure ricavate dai dati del giorno, una tabella per misura (giorno per valuta), note prima dell'ora dello scambio.

Regola del tempo: prezzi fino a un minuto prima dello scambio; borse, titoli a due anni, dati economici e decisioni delle banche centrali del giorno di calendario PRIMA;
posizioni dei fondi dal lunedì dopo la pubblicazione del venerdì."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081.lab import EM, G10, VAL, prezzi

GG = pd.bdate_range("2013-01-01", ar.FINE)
CON_USD = VAL + ["USD"]


def ieri(t: pd.DataFrame, limite: int = 10) -> pd.DataFrame:
    """Il valore del giorno di calendario prima (l'ultimo noto)."""
    t = t[~t.index.duplicated()].sort_index(); g = pd.DatetimeIndex(GG) - pd.Timedelta(days=1)
    return t.reindex(t.index.union(g)).ffill(limit=limite + 5).reindex(g).set_axis(GG)


def momento(k: int, ora: int = 11) -> pd.DataFrame:
    p = prezzi(ora); return p - p.shift(k)


@lru_cache(None)
def interessi() -> pd.DataFrame:
    return ar.tassi().reindex(GG)


@lru_cache(None)
def due_anni() -> pd.DataFrame: return ieri(ar.rendimenti())


@lru_cache(None)
def borse() -> pd.DataFrame: return ieri(np.log(ar.indici()))


@lru_cache(None)
def storia_bce() -> pd.DataFrame:
    """Logaritmo del valore in dollari dal 1999, cambio ufficiale del giorno prima."""
    d = ar.cambi_bce(); return ieri(pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in VAL}))


def valore(anni: float) -> pd.DataFrame:
    d = ar.cambi_bce(); x = pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in VAL}); return ieri(x - x.rolling(int(256 * anni), min_periods=200).mean())


@lru_cache(None)
def materie(nome: str, ora: int = 11) -> pd.Series:
    """Logaritmo del prezzo all'ora dello scambio (ultimo minuto prima), dal 2016."""
    d = ar.altri_minuti(nome)["c"]; g = GG[GG >= "2016-01-01"]; t = (g + pd.Timedelta(hours=ora, minutes=10)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    i = d.index.values.astype("datetime64[us]").astype("int64"); q = t.values.astype("datetime64[us]").astype("int64"); k = np.searchsorted(i, q) - 1
    ok = (k >= 0) & ((q - i[np.maximum(k, 0)]) < 3 * 86_400_000_000); return pd.Series(np.where(ok, np.log(d.to_numpy()[np.maximum(k, 0)]), np.nan), index=g).ffill()


def _numero(x: pd.Series) -> pd.Series:
    s = x.astype(str).str.replace(",", "").str.strip(); m = s.str[-1:].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12, "%": 1.0}).fillna(1.0)
    return pd.to_numeric(s.str.replace(r"[KMBT%<>|]+.*$", "", regex=True), errors="coerce") * m


CONTRARIO = r"unemployment|jobless|claimant|claims|crude oil inv|natural gas|bankrupt|challenger|delinquen|deficit|borrowing"


@lru_cache(None)
def sorprese() -> pd.DataFrame:
    """Ogni dato: (pubblicato meno previsto) diviso per la sua dispersione passata (solo uscite prima), segno girato dove «di più» è peggio. Una riga per dato."""
    d = ar.calendario_economico(); d = d.rename(columns={"Currency": "valuta", "Impact": "peso", "Event": "nome"}); d["a"], d["f"], d["p"] = _numero(d.Actual), _numero(d.Forecast), _numero(d.Previous)
    d = d[d.a.notna() & d.valuta.isin(CON_USD)].sort_values("giorno"); d["diff"] = d.a - d.f; d["camb"] = d.a - d.p
    for k in ("diff", "camb"):
        g = d.groupby(["valuta", "nome"])[k]; s = g.transform(lambda x: x.abs().shift(1).expanding(6).mean()); d[k + "_z"] = (d[k] / s.replace(0, np.nan)).clip(-4, 4)
    seg = np.where(d.nome.str.contains(CONTRARIO, case=False, regex=True), -1.0, 1.0); d["sorpresa"], d["cambio"] = d.diff_z * seg, d.camb_z * seg
    d["forza"] = d.peso.str.extract(r"(High|Medium|Low)")[0].map({"High": 3.0, "Medium": 2.0, "Low": 1.0}).fillna(0.0); return d[["giorno", "valuta", "nome", "forza", "sorpresa", "cambio"]]


def indice_sorprese(vita: float, minima: int = 1, colonna: str = "sorpresa", nomi: str | None = None) -> pd.DataFrame:
    d = sorprese(); d = d[(d.forza >= minima) & d[colonna].notna()]
    if nomi: d = d[d.nome.str.contains(nomi, case=False, regex=True)]
    t = (d[colonna] * d.forza).groupby([d.giorno, d.valuta]).sum().unstack().reindex(columns=CON_USD); t = t.reindex(pd.date_range("2007-01-01", ar.FINE)).fillna(0.0)
    return t.ewm(halflife=vita * 7 / 5).mean().shift(1).reindex(GG)


@lru_cache(None)
def fondi() -> dict:
    """Posizioni nette dei fondi sul totale aperto; note dal lunedì dopo (martedì più 6 giorni, 8 di prudenza per le settimane di festa: dal mercoledì)."""
    d = ar.posizioni(); out = {}
    for k, a, b in (("gestori", "asset_mgr_positions_long", "asset_mgr_positions_short"), ("veloci", "lev_money_positions_long", "lev_money_positions_short"), ("piccoli", "nonrept_positions_long_all", "nonrept_positions_short_all")):
        x = ((d[a] - d[b]) / d["open_interest_all"]); t = pd.DataFrame({"m": d.martedi, "v": d.valuta, "x": x}).pivot_table(index="m", columns="v", values="x"); t.index = t.index + pd.Timedelta(days=6)
        out[k] = t
    return out


def fondi_giorno(k: str, f=None) -> pd.DataFrame:
    t = fondi()[k]; t = f(t) if f else t; return t.reindex(t.index.union(GG)).ffill(limit=15).reindex(GG)
