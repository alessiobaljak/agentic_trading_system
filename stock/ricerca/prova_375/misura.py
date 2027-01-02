"""Prova 375: lo scarto vero dei fondi alle 9:35 e alle 15:50 (REGOLE.md). Solo letture da data.alpaca.markets; le chiavi le aggiunge il proxy.

    python3 -m stock.ricerca.prova_375.misura
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_030 import scarica as S

QUI = Path(__file__).parent
FONDI = ["SPY", "QQQ", "IEF", "SSO", "QLD", "BOXX", "BIL"]
FINESTRE = ["09:35:00", "15:50:00"]
PAVIMENTO = 0.00005


def giorni() -> list[str]:
    g = pd.read_csv(QUI.parents[0] / "dati" / "SPY.csv", index_col=0, parse_dates=True).sort_index().index
    g = g[(g >= "2016-01-04") & (g <= "2024-12-31")]
    return [x.date().isoformat() for x in g[::20]]


def una(arg: tuple[str, str, str]) -> dict:
    giorno, ora, fondo = arg
    a, b = S.finestra_utc(giorno, ora, 10)
    q = S.quotazioni([fondo], a, b)
    return dict(giorno=giorno, finestra=ora, fondo=fondo, troncata=int(q is None), **(S.riassumi(q.get(fondo, [])) if q is not None else {}))


def main() -> None:
    S.prova_sip()
    f = QUI / "celle.csv"
    if f.exists():
        d = pd.read_csv(f)
    else:
        lavori = [(g, o, s) for g in giorni() for o in FINESTRE for s in FONDI if not (s == "BOXX" and g < "2022-12-29")]
        with ThreadPoolExecutor(6) as p:
            d = pd.DataFrame(list(p.map(una, lavori)))
        d.drop(columns=["codici"], errors="ignore").to_csv(f, index=False)
    d["anno"] = d.giorno.str[:4]
    # dal 2025 in poi Alpaca scrive le quantità in azioni, prima in lotti da 100: qui siamo sempre prima
    d["basta"] = (d[["dim_denaro", "dim_lettera"]].min(axis=1) * 100 * d.mid >= 10_000).where(d.mezzo_scarto.notna())
    v = d[d.mezzo_scarto.notna()]
    def tab(x):
        return pd.Series(dict(celle=len(x), media=x.mezzo_scarto.mean(), mediana=x.mezzo_scarto.median(), p90=x.mezzo_scarto.quantile(0.9), basta_10mila=x.basta.mean()))
    t = v.groupby(["fondo", "finestra"])[["mezzo_scarto", "basta"]].apply(tab).reset_index()
    t["costo_da_usare"] = t.p90.clip(lower=PAVIMENTO)
    t.to_csv(QUI / "per_fondo.csv", index=False)
    v.groupby(["fondo", "finestra", "anno"])[["mezzo_scarto", "basta"]].apply(tab).reset_index().to_csv(QUI / "per_anno.csv", index=False)
    x = t.copy()
    for c in ("media", "mediana", "p90", "costo_da_usare"):
        x[c] = (x[c] * 100).round(4).astype(str) + "%"
    print(x.to_string(index=False))
    print("celle vuote o troncate:", int(d.mezzo_scarto.isna().sum()), "di cui troncate", int(d.troncata.sum()), "su", len(d))


if __name__ == "__main__":
    main()
