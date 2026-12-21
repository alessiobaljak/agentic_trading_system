"""Prova 123, periodo chiuso 2025-01-02 / 2026-12-11, versione fissata nelle regole: la variante con annuo più alto fra quelle che passano il criterio
del proprietario nel 2016-2024 (V6: UPRO 55% con tendenza SPY, resto contanti). Stesso codice di prova.py (simula, stati), nessun ritocco.
Lancio (una sola volta, dopo vault.segna_apertura(123, ...)):  python3 -m stock.ricerca.prova_123.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_123 import prova as P

QUI = P.QUI


def upro_chiuso():
    f = QUI / "dati_chiuso/yahoo_UPRO_2026-12-11.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    import yfinance as yf
    (QUI / "dati_chiuso").mkdir(exist_ok=True)
    d = yf.download("UPRO", start="2015-01-01", end="2026-12-12", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.rename(columns={"Adj Close": "AdjClose"}); d.index = pd.DatetimeIndex(d.index).tz_localize(None)
    d.to_csv(f)
    return d


class DC:
    pass


def costruisci():
    spy, upro = g.yahoo("SPY"), upro_chiuso()
    cal = spy.index; idx = cal[(cal >= g.INI) & (cal <= g.FIN)]
    D = DC(); D.idx = idx; D.fondo = {}
    for s, d in (("SPY", spy), ("UPRO", upro)):
        d = d.reindex(cal); C = d["AdjClose"].astype(float); O = (d["Open"] * d["AdjClose"] / d["Close"]).astype(float)
        D.fondo[s] = {"C": C.reindex(idx).to_numpy(float), "Cp": C.shift(1).reindex(idx).to_numpy(float), "O": O.reindex(idx).to_numpy(float)}
    C = spy["AdjClose"].astype(float)
    sopra = (C > C.rolling(200).mean()) & C.rolling(200).count().eq(200)
    D.sig = {"SPY": sopra.shift(1).fillna(False).reindex(idx).to_numpy(bool)}
    D.c = g.contanti(idx).to_numpy(float)
    D.mancanti = {s: int(np.isnan(D.fondo[s]["C"]).sum() + np.isnan(D.fondo[s]["Cp"]).sum() + np.isnan(D.fondo[s]["O"]).sum()) for s in D.fondo}
    return D


def main():
    D = costruisci(); idx = D.idx
    lg = P.VARIANTI["V6"]; on = P.stati(D, lg); x, cost, cambi = P.simula(D, lg, on)
    cs = pd.Series(D.c, index=idx)
    spy = np.nan_to_num(D.fondo["SPY"]["C"] / D.fondo["SPY"]["Cp"] - 1)
    rows = {"123_V6": g._m(pd.Series(x, index=idx), cs, "C0"), "SPY_tenuto": g._m(pd.Series(spy, index=idx), cs, "C0"),
            "UPRO_tenuto": g._m(pd.Series(P.tenuto(D, "UPRO"), index=idx), cs, "C0")}
    out = pd.DataFrame(rows).T; out.insert(0, "giorni_mancanti", [D.mancanti["UPRO"], D.mancanti["SPY"], D.mancanti["UPRO"]])
    out["giorni_dentro"] = [int(on[0].sum()), len(idx), len(idx)]; out["cambi"] = [int(cambi.sum()), 0, 0]
    (QUI / "risultati").mkdir(exist_ok=True)
    out.to_csv(QUI / "risultati/chiuso_2025_2026.csv", index_label="serie")
    pd.Series(x, index=idx, name="123_V6").to_csv(QUI / "risultati/chiuso_2025_2026_giornaliero.csv")
    f = lambda v: f"{v*100:+.1f}%"
    L = ["# Prova 123: periodo chiuso 2025-01-02 / 2026-12-11 (una sola versione: V6, UPRO 55% con tendenza SPY, resto contanti)", "",
         "Aperto con `vault.segna_apertura(123, ...)`; stesso codice della prova (`prova.simula`, `prova.stati`), nessun ritocco; non committato.",
         f"Dati: SPY da `chiuso_g1.yahoo`, UPRO Yahoo fino all'11/12/2026 (`dati_chiuso/`), contanti `chiuso_g1.contanti`; giorni senza prezzo: UPRO {D.mancanti['UPRO']}, SPY {D.mancanti['SPY']}. {len(idx)} giorni, {int(on[0].sum())} dentro, {int(cambi.sum())} cambi.", "",
         "| | Sharpe oltre i contanti | annuo sul conto | discesa | giorni in guadagno | 2025 | 2026 |", "|---|---|---|---|---|---|---|"]
    for k, r in rows.items():
        L.append(f"| {k} | {r['sharpe_oltre_contanti']:.2f} | {f(r['annuo_conto'])} | {f(r['discesa_max'])} | {r['giorni_in_guadagno']*100:.1f}% | {f(r['anno_2025'])} | {f(r['anno_2026'])} |")
    (QUI / "CHIUSO_2025_2026.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(out.round(4).to_string())


if __name__ == "__main__":
    main()
