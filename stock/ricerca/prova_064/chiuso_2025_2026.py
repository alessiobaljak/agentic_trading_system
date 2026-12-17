"""Prova 64, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V3 (H = 126 giorni, QQQ), stesso codice di prova.py
(importato, non modificato). Cambia solo la fine dei dati: prezzi Alpaca dei fondi del campione (stesso elenco p64_elenco.csv, stessa regola sul
nome) fino all'11/12/2026, SPY e QQQ da Yahoo, tassi FRED. Lettura sul campione: il «lancio prima del 31/12/2023» della prova (un anno prima della
fine dei dati) diventa «lancio prima dell'11/12/2025» (un anno prima della nuova fine): le posizioni aperte alla fine si chiudono come nella
prova (modo fine_periodo). La serie parte dal primo ordine (2016) e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_064.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, _barre_molti
from stock.ricerca.prova_064 import campione
from stock.ricerca.prova_064 import prova as P
from stock.ricerca.prova_064 import scarica as S

PROVA, V = 64, 3
PREZZI = DATI / "chiuso_p64_prezzi.csv.gz"


def scarica_prezzi() -> None:
    if PREZZI.exists():
        return
    simboli = sorted(campione.scegli(S.elenco())["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        righe += _barre_molti(simboli[i:i + 50], "1Day", "2015-01-01", "2026-12-12")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    d = vault.taglia(d.set_index("ora")).reset_index()
    d.to_csv(PREZZI, index=False)


def _yahoo(nome: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"chiuso_yahoo_{nome}.csv", index_col=0, parse_dates=True).sort_index()
    d = d.rename(columns={"AdjClose": "Adj Close"})
    return d[d.index <= A.FINE]


def calendario():
    s = _yahoo("SPY")
    return s.index[s.index >= P.INIZIO_DATI]


def indice(nome, cal):
    d = _yahoo(nome).reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome, cal):
    t = pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)[nome]
    n = pd.read_csv(DATI / "chiuso_fred_DTB3.csv"); n.columns = ["d", "t"]
    n = pd.to_numeric(n["t"], errors="coerce").set_axis(pd.to_datetime(n["d"]))
    s = pd.concat([t[t.index <= "2024-12-31"], n[n.index > "2024-12-31"]]).dropna().sort_index()
    s = s[~s.index.duplicated()]
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def main() -> None:
    A.apri(PROVA)
    P.FINE = vault.FINE_SVILUPPO
    P.LANCIO_PRIMA = pd.Timestamp("2025-12-11")
    scarica_prezzi()
    S.PREZZI = PREZZI
    P.calendario, P.indice, P.tasso = calendario, indice, tasso
    cal, c, extra, fondi, idx = P.preparazione()
    dtb3 = P.tasso("DTB3", cal)
    ten, info = P.piano(V, fondi, len(cal))
    sim = P.simula(V, ten, cal, idx, dtb3)
    sim.to_csv(P.RIS / "chiuso_V3_2016_2026.csv")
    spy = idx["SPY"]["C"]; spy = pd.Series(spy, index=cal).pct_change()
    # controllo di lettura sul 2016-2024: V3 salvata contro ELENCO_PROVE.md (0,83 / +7,7% / -19,9% / 52,8%)
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V3"].dropna()
    cs = B.controllo_sviluppo(sv, spy, "C", posizione=pd.Series(True, index=sv.index))
    ce = B.controllo_sviluppo(sv, spy, "E", posizione=pd.Series(True, index=sv.index))
    print("sviluppo lettura C", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1),
          "| lettura E", round(ce["sharpe_oltre_contanti"], 2), round(ce["annuo_conto"] * 100, 1), round(ce["discesa_max"] * 100, 1))
    x = sim["netto"]
    pos = sim["posizioni"] > 0
    m = B.misura(x, spy, PROVA, "V3 (H = 126 giorni, copertura QQQ)", "C", posizione=pos)
    B.salva(m, P.QUI, "Serie rifatta con `prova.piano` e `prova.simula` (V3), campione per nome come nella prova, prezzi Alpaca fino all'11/12/2026 (serie netta di costi, prestito e interessi sui contanti, dal primo ordine del 2016).",
            f"Fondi tenuti: {info['tenuti']} (saltati per posti pieni {info['saltati_posti_pieni']}, senza entrata {info['senza_entrata']}). "
            f"Lettura sul 2016-2024: con interessi tolti una volta (tipo C) Sharpe {cs['sharpe_oltre_contanti']:.2f}, annuo {cs['annuo_conto']*100:.1f}%, discesa {cs['discesa_max']*100:.1f}%; "
            f"come gia' oltre i contanti (tipo E) Sharpe {ce['sharpe_oltre_contanti']:.2f}. Giorni con posizione = giorni con almeno un fondo aperto.")


if __name__ == "__main__":
    main()
