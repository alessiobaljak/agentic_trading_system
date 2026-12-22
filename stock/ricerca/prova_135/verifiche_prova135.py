"""Verifiche della prova 135. Lanciare dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider stock/ricerca/prova_135/verifiche_prova135.py
La quadratura «a mano» legge i file grezzi (Yahoo, ALFRED) e rifà i conti con l'aritmetica scritta per esteso, senza usare prova.simula.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault

QUI = Path(__file__).parent
DATI, RIS = QUI / "dati", QUI / "risultati"


def grezzo(s="SPY"):
    with (DATI / f"yahoo_{s}.csv").open() as f:
        return {r["Date"]: r for r in csv.DictReader(f)}


def serie():
    return pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0)


def test_niente_dal_2025():
    for f in [*DATI.glob("yahoo_*.csv"), DATI / "fred_DTB3_1996.csv", DATI / "date_annunci.csv", RIS / "rendimenti_giornalieri.csv",
              RIS / "rendimenti_1997_2015.csv.gz"]:
        d = pd.read_csv(f)
        col = next(c for c in d.columns if c.lower() in ("date", "data", "observation_date"))
        assert pd.to_datetime(d[col]).max() <= vault.FINE_SVILUPPO, f.name
    for rid in (10, 50):
        righe = (DATI / f"alfred_rid{rid}.txt").read_text().split("Release Dates:")[1].split()
        assert max(x for x in righe if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x)) <= "2024-12-31"
    assert not vault.aperta(135)


def test_date_una_al_mese_e_presenti_in_alfred():
    d = pd.read_csv(DATI / "date_annunci.csv", parse_dates=["data"])
    for tipo, rid in (("prezzi", 10), ("lavoro", 50)):
        x = d[d.tipo == tipo]
        assert (x.groupby(x.data.dt.year).size() == 12).all()
        assert not x.data.dt.to_period("M").duplicated().any()
        grezze = set((DATI / f"alfred_rid{rid}.txt").read_text().split())
        assert all(str(t.date()) in grezze for t in x.data)
    f = d[(d.tipo == "fed") & (d.data >= "2016-01-01")]
    altra = pd.read_csv(QUI.parent / "prova_017/date_fomc.csv", parse_dates=["annuncio"])
    assert set(f.data) == set(altra[altra.tipo == "programmata"].annuncio)


def test_lavoro_regola_dell_ufficio():
    d = pd.read_csv(DATI / "date_annunci.csv", parse_dates=["data"])
    diverse = []
    for t in d[(d.tipo == "lavoro") & (d.data >= "2016-01-01")].data:
        dodici = (t.to_period("M") - 1).to_timestamp() + pd.Timedelta(days=11)
        sabato = dodici + pd.Timedelta(days=int((5 - dodici.dayofweek) % 7))
        if sabato + pd.Timedelta(days=20) != t:
            diverse.append(str(t.date()))
    assert diverse == ["2016-01-08", "2020-01-10", "2020-07-02", "2021-01-08"]     # spostamenti per festa


def test_quadratura_a_mano():
    s, sp = serie(), grezzo()
    a = lambda t: float(sp[t]["AdjClose"])
    int1 = 0.0675 / 360
    # 12 e 13 giugno 2018: prezzi (12) e banca centrale (13), due giorni d consecutivi, nessuna vendita in mezzo
    r12, r13 = a("2018-06-12") / a("2018-06-11") - 1, a("2018-06-13") / a("2018-06-12") - 1
    assert np.isclose(s.V2["2018-06-12"], 2 * r12 - 0.0002 - int1, atol=1e-12)
    assert np.isclose(s.V2["2018-06-13"], 2 * r13 - (1 + r13) * 0.0002206 - int1, atol=1e-12)
    # 10 novembre 2022: prezzi al consumo (+5,5%)
    r = a("2022-11-10") / a("2022-11-09") - 1
    assert np.isclose(s.V1["2022-11-10"], 2 * r - 2 * 0.0002 - 2 * (1 + r) * 0.0002206 - int1, atol=1e-12)
    assert np.isclose(s.V2["2022-11-10"], 2 * r - 0.0002 - (1 + r) * 0.0002206 - int1, atol=1e-12)
    g10 = sp["2022-11-10"]
    ap = float(g10["Open"]) * a("2022-11-10") / float(g10["Close"])
    g, intr = ap / a("2022-11-09") - 1, float(g10["Close"]) / float(g10["Open"]) - 1
    assert np.isclose(s.V6["2022-11-10"], r + (1 + g) * intr - (1 + g) * (0.0002 + (1 + intr) * 0.0002206) - int1, atol=1e-12)
    # 13 febbraio 2024: prezzi al consumo (giorno negativo)
    r = a("2024-02-13") / a("2024-02-12") - 1
    assert r < -0.01
    assert np.isclose(s.V2["2024-02-13"], 2 * r - 0.0002 - (1 + r) * 0.0002206 - int1, atol=1e-12)
    # 18 marzo 2020: riunione cancellata, non è un giorno d
    r = a("2020-03-18") / a("2020-03-17") - 1
    assert np.isclose(s.V2["2020-03-18"], r, atol=1e-12)
    assert np.isclose(s.V1["2020-03-18"], s.contanti["2020-03-18"], atol=1e-12)


def test_interesse_dopo_una_festa():
    """Un giorno d con più di una notte di calendario dal giorno di borsa prima paga l'interesse per tutte le notti."""
    s, sp = serie(), grezzo()
    d = pd.read_csv(DATI / "date_annunci.csv", parse_dates=["data"])
    giorni = list(sp)
    ann = set(d.data.dt.strftime("%Y-%m-%d"))
    casi = []
    for i, t in enumerate(giorni[1:-1], 1):
        n = (pd.Timestamp(t) - pd.Timestamp(giorni[i - 1])).days
        if t in s.index and t in ann and n > 1 and giorni[i - 1] not in ann and giorni[i + 1] not in ann:
            r = float(sp[t]["AdjClose"]) / float(sp[giorni[i - 1]]["AdjClose"]) - 1
            assert np.isclose(s.V2[t], 2 * r - 0.0002 - (1 + r) * 0.0002206 - 0.0675 * n / 360, atol=1e-12), t
            casi.append(t)
    print("giorni d dopo più notti:", casi)


def test_seconda_ricostruzione_e_riepilogo():
    """V2 rifatta per intero con un ciclo semplice; annuo e discesa devono coincidere con il riepilogo."""
    s, sp = serie(), grezzo()
    d = pd.read_csv(DATI / "date_annunci.csv", parse_dates=["data"])
    ann = set(d.data.dt.strftime("%Y-%m-%d"))
    giorni = list(sp)
    conto, picco, peggio, n = 1.0, 1.0, 0.0, 0
    for i, t in enumerate(giorni):
        if t < "2016-01-04":
            continue
        r = float(sp[t]["AdjClose"]) / float(sp[giorni[i - 1]]["AdjClose"]) - 1
        x = r - (0.0002 if n == 0 else 0.0)
        if t in ann:
            x += r - 0.0675 * (pd.Timestamp(t) - pd.Timestamp(giorni[i - 1])).days / 360
            if giorni[i - 1] not in ann:
                x -= 0.0002
            if i + 1 == len(giorni) or giorni[i + 1] not in ann:
                x -= (1 + r) * 0.0002206
        assert np.isclose(x, s.V2[t], atol=1e-12), t
        conto *= 1 + x
        picco = max(picco, conto)
        peggio = min(peggio, conto / picco - 1)
        n += 1
    rie = pd.read_csv(RIS / "riepilogo.csv").set_index("chiave")
    assert n == len(s) == rie.giorni["V2"]
    assert np.isclose(conto ** (252 / n) - 1, rie.annuo["V2"], atol=1e-10)
    assert np.isclose(peggio, rie.discesa["V2"], atol=1e-10)


def test_registro_delle_varianti():
    v = pd.read_csv(QUI / "varianti.csv")
    assert (v.esito == "ok").all()
    attese = {f"V{i}{x}" for i in range(1, 7) for x in ("", "_costo0", "_d+1", "_date_a_caso", "_1997-2015")}
    assert attese <= set(v.variante)
