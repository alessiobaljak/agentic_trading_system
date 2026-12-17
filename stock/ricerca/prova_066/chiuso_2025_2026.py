"""Prova 66, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V4 (salto 15%, tenuta 126 giorni, filtro largo), stesso
codice di prova.py (importato, non modificato). Stesso universo di simboli della prova (quelli che avevano i file raw e all 2015-2024), con le stesse barre
Alpaca (non aggiustate e aggiustate) scaricate fino all'11/12/2026; SPY da Yahoo, tassi FRED. Gli eventi sono tutti i salti del 2016-2026; la serie parte dal
primo ordine e si misura dal 2 gennaio 2025. Un accordo conta solo se ha D+6 e almeno 20 giorni di calendario dopo (regola della prova).
Fasi: scarica (barre) e calcola:  python3 -m stock.ricerca.prova_066.chiuso_2025_2026 [scarica|calcola]"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_066 import prova as P
from stock.ricerca.prova_066 import scarica as S

PROVA, V = 66, 4
VECCHIO = S.SUFFISSO
NUOVO = "_1Day_2015-01-01_2026-12-12"


def scarica() -> None:
    A.apri(PROVA)
    cg.attiva()
    simboli = S.simboli()
    print(len(simboli), "simboli della prova", flush=True)

    def uno(s):
        for tipo in ("raw", "all"):
            for _ in range(4):
                try:
                    dc.barre_alpaca(s, "1Day", "2015-01-01", "2026-12-12", tipo)
                    break
                except Exception as e:  # noqa: BLE001
                    print("errore", s, tipo, str(e)[:80], flush=True); time.sleep(10)
        return s
    with ThreadPoolExecutor(3) as ex:
        for k, _ in enumerate(ex.map(uno, simboli)):
            if k % 200 == 0:
                print(k, "/", len(simboli), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", flush=True)


def _yahoo(nome: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"chiuso_yahoo_{nome}.csv", index_col=0, parse_dates=True).sort_index()
    d = d.rename(columns={"AdjClose": "Adj Close"})
    return d[d.index <= A.FINE]


def calendario():
    s = _yahoo("SPY")
    return s.index[s.index >= P.INIZIO]


def spy(cal):
    d = _yahoo("SPY").reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome, cal):
    t = pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)[nome]
    n = pd.read_csv(DATI / "chiuso_fred_DTB3.csv"); n.columns = ["d", "t"]
    n = pd.to_numeric(n["t"], errors="coerce").set_axis(pd.to_datetime(n["d"]))
    s = pd.concat([t[t.index <= "2024-12-31"], n[n.index > "2024-12-31"]]).dropna().sort_index()
    s = s[~s.index.duplicated()]
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def calcola() -> None:
    A.apri(PROVA)
    vecchi = set(S.simboli())
    S.SUFFISSO = NUOVO
    nuovi_glob = set(S.simboli())
    nuovi = vecchi & nuovi_glob          # solo i simboli della prova (altre prove hanno scaricato file raw o all con la stessa data finale)
    S.simboli = lambda: sorted(nuovi)
    print("simboli della prova con raw e all fino al 2026:", len(nuovi), "(prima", len(vecchi), ", persi", len(vecchi - nuovi), "; esclusi extra", len(nuovi_glob - vecchi), ")")
    P.calendario, P.spy, P.tasso = calendario, spy, tasso
    cal, dati, eventi, scarti = P.preparazione()
    n = len(cal)
    dtb3 = P.tasso("DTB3", cal)
    ten, info = P.piano(V, eventi, n)
    sim = P.simula(ten, cal, dtb3)
    sim.to_csv(P.RIS / "chiuso_V4_2016_2026.csv")
    spy_ret = pd.Series(spy(cal)["C"], index=cal).pct_change()
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4"].dropna()
    cs = B.controllo_sviluppo(sv, spy_ret, "C", posizione=pd.Series(True, index=sv.index))
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1))
    x = sim["netto"]
    pos = sim["posizioni"] > 0
    m = B.misura(x, spy_ret, PROVA, "V4 (salto 15%, tenuta 126 giorni, filtro largo)", "C", posizione=pos)
    ev25 = [q for q in ten if cal[q["E"]] >= pd.Timestamp("2025-01-02")]
    B.salva(m, P.QUI, "Serie rifatta con `prova.piano` e `prova.simula` (V4); barre Alpaca raw e all fino all'11/12/2026 per gli stessi simboli; netto di costi, con gli interessi sui contanti dentro la serie.",
            f"Accordi tenuti in tutto: {info['tenute']} (di cui con ingresso dal 2/1/2025: {len(ev25)}; eventi trovati {len(eventi)}). Simboli con dati {len(nuovi)} (nella prova {len(vecchi)}). "
            f"Lettura sul 2016-2024: Sharpe {cs['sharpe_oltre_contanti']:.2f}, annuo {cs['annuo_conto']*100:.1f}%, discesa {cs['discesa_max']*100:.1f}%. Giorni con posizione = giorni con almeno un titolo aperto.")


if __name__ == "__main__":
    {"scarica": scarica, "calcola": calcola}[sys.argv[1]]()
