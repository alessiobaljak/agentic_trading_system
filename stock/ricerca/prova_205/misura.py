"""Misura 205 (REGOLE.md): leva 2 col debito o con SSO sulle strategie del demo. Uso: python3 -m stock.ricerca.prova_205.misura"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_194.prova import ann, dis
QUI = Path(__file__).parent; RIC = QUI.parent; RIS = QUI / "risultati"; SEC = 2.06e-5
CHIUSE = {"20": ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"), "50": ("prova_050/risultati/chiuso_2025_2026_giornaliero.csv", "netto"), "96": ("prova_096/risultati/chiuso_2025_2026_giornaliero.csv", "netto")}


def chiusure(f):
    """File gia' in casa, scaricati per aperture registrate (SPY: tutte; SSO: prova 121): qui non si apre niente di nuovo."""
    d = pd.read_csv(f, index_col=0, parse_dates=True); d.index = pd.DatetimeIndex(pd.to_datetime(d.index)).tz_localize(None).normalize(); return d.AdjClose.astype(float).pct_change()


def due(b, spy, sso):
    """b: serie netta a leva 1. Dentro = giorni in cui la serie segue lo SPY."""
    i = b.index; gg = i.to_series().diff().dt.days.fillna(1); r, f = spy.reindex(i).fillna(0), sso.reindex(i).fillna(0); d = ((b - r).abs() < 1.5e-3) & (b.abs() > 1e-12); cambi = d.astype(int).diff().fillna(d.astype(int)); prossimo = d.astype(int).diff().shift(-1).fillna(0)
    deb = 2 * b.where(d, 0) - d * .0675 * gg / 360; fondo = f.where(d, 0) - (cambi > 0) * 2e-4 - (prossimo < 0) * (2e-4 + SEC); return deb, fondo, d


def main():
    x = pd.read_csv(RIC / "prova_121/risultati/serie_giornaliere.csv.gz", parse_dates=["Date"]).set_index("Date"); sp, ss = chiusure(RIC / "dati/chiuso_yahoo_SPY.csv"), chiusure(RIC / "prova_121/dati_chiuso/yahoo_SSO_2026-12-11.csv"); R = {}
    riga = lambda s: {"annuo": ann(s), "discesa": dis(s)}
    for k, (f, col) in CHIUSE.items():
        R["2016-2024", k, "debito"], R["2016-2024", k, "SSO"] = riga(x[f"{k}_leva2"].fillna(0)), riga(x[f"{k}_V5"].fillna(0))
        b = pd.read_csv(RIC / f, index_col=0, parse_dates=True)[col].astype(float); b.index = pd.DatetimeIndex(b.index).tz_localize(None).normalize(); b = b[b.index >= "2025-01-02"]; de, fo, d = due(b, sp, ss); R["2025-2026", k, "debito"], R["2025-2026", k, "SSO"] = {**riga(de), "giorni dentro": d.mean(), "giorni non zero fuori": ((b.abs() > 1e-12) & ~d).sum()}, riga(fo)
    w = sp[sp.index >= "2025-01-02"]; R["2025-2026", "SPY", ""] = riga(w); R["2016-2024", "SPY", ""] = riga(x["20_SPY_tenuto"]); T = pd.DataFrame(R).T; T.to_csv(RIS / "tabella.csv"); print(T.round(2).to_string())
    c = pd.concat([2 * x["20_SPY_tenuto"] - x["20_SSO_tenuto"], (2 * sp - ss)[sp.index >= "2025-01-02"]]); t = pd.read_csv(RIC / "dati/chiuso_fred_DTB3.csv"); t.columns = ["g", "t"]; t = pd.to_numeric(t.set_index(pd.to_datetime(t.g)).t, errors="coerce"); C = pd.DataFrame({"costo SSO": 100 * 252 * c.groupby(c.index.year).mean(), "buoni 3 mesi": t.groupby(t.index.year).mean()}).loc[2016:]; C["differenza"] = C["costo SSO"] - C["buoni 3 mesi"]; C.to_csv(RIS / "costo.csv"); print(C.round(2).to_string()); print("ultimo tasso dei buoni:", t.dropna().index[-1].date(), t.dropna().iloc[-1])


if __name__ == "__main__": main()
