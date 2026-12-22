"""Verifiche della prova 142. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 /home/user/agentic_trading_system/stock/ricerca/prova_142/verifiche_prova142.py"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca.prova_142 import prova as P  # noqa: E402

C, O, SC = P.prepara()
SERIE = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)


def rsi_a_mano(x):
    """RSI di Wilder riscritto a parte (ciclo semplice)."""
    out, su, giu = [np.nan] * len(x), None, None
    diff = [x[i] - x[i - 1] for i in range(1, len(x))]
    for k in range(9, len(diff)):
        if k == 9:
            su, giu = sum(max(d, 0) for d in diff[:10]) / 10, sum(max(-d, 0) for d in diff[:10]) / 10
        else:
            su, giu = (9 * su + max(diff[k], 0)) / 10, (9 * giu + max(-diff[k], 0)) / 10
        out[k + 1] = 100 - 100 / (1 + su / giu) if giu else 100.0
    return pd.Series(out)


def verifica_rsi():
    ind = P.indicatori(C)
    for s in ("TQQQ", "SPY", "TLT"):
        x = C[s].dropna()
        mio = pd.Series(rsi_a_mano(x.tolist()).to_numpy(), index=x.index)
        assert np.nanmax(np.abs(mio - ind[1][s].reindex(x.index))) < 1e-8, s
        assert mio.first_valid_index() == ind[1][s].first_valid_index(), s


def verifica_nessuno_sguardo_avanti():
    """I segnali calcolati sui dati tagliati a una data sono gli stessi di quelli calcolati su tutta la storia."""
    pieni = P.segnali(P.indicatori(C), "base")
    for g in ("2015-08-24", "2018-02-05", "2020-03-16", "2022-06-16", "2024-08-05"):
        i = C.index.get_loc(pd.Timestamp(g))
        taglio = P.segnali(P.indicatori(C.iloc[: i + 1]), "base")
        assert (taglio == pieni[: i + 1]).all(), g
    assert (pieni == SC["base"]).all()


def verifica_1545_usa_solo_il_prezzo_delle_1545():
    """Cambiare la chiusura di oggi (e il futuro) non cambia il segnale delle 15:45 di oggi."""
    cal = C.index
    p = P.prezzi_1545(C, P.carica()[2])
    i = cal.get_loc(pd.Timestamp("2020-06-10"))
    C2 = C.copy()
    C2.iloc[i:] *= 1.2
    a = P.segnali(P.indicatori(C, p))[: i + 1]
    b = P.segnali(P.indicatori(C2, p))[: i + 1]
    assert (a == b).all()
    assert np.allclose(P.segnali(P.indicatori(C, C.copy()))[500:] == SC["base"][500:], True)   # con la chiusura al posto torna V1


def conto_a_mano(scelti, primo, in_chiusura=False):
    """Conto rifatto a parte: rendimento del giorno per prodotto di rapporti di prezzo, un fondo solo."""
    cal = C.index
    cont = P.contanti_giornalieri(cal).to_numpy()
    costo = lambda f: 0.0002 if f in ("SPY", "QQQ") else 0.0005
    c, o = {s: C[s].to_numpy() for s in C}, {s: O[s].to_numpy() for s in O}
    out, f = {}, None
    for t in range(cal.get_loc(primo), len(cal)):
        if in_chiusura:
            nuovo = scelti[t]
            r = 1.0 if f is None else (1 + cont[t] if f == "CASSA" else c[f][t] / c[f][t - 1])
            if nuovo != f:
                if f not in (None, "CASSA"):
                    r *= 1 - costo(f) - P.SEC
                if nuovo != "CASSA":
                    r /= 1 + costo(nuovo)
        else:
            nuovo = scelti[t - 1]
            if f == nuovo:
                r = 1 + cont[t] if f == "CASSA" else c[f][t] / c[f][t - 1]
            else:
                r = 1.0 if f is None else (1 + cont[t] if f == "CASSA" else o[f][t] / c[f][t - 1])
                if f not in (None, "CASSA"):
                    r *= 1 - costo(f) - P.SEC
                if nuovo != "CASSA":
                    r /= 1 + costo(nuovo)
                    r *= c[nuovo][t] / o[nuovo][t]
        f = nuovo
        out[cal[t]] = r - 1
    return pd.Series(out)


def confronta(nome, mano):
    x = SERIE[nome].loc["2016-02-01":]
    m = mano.reindex(x.index)
    assert abs(P.annuo(m) - P.annuo(x)) < 0.002 * (1 + P.annuo(x)), (nome, P.annuo(m), P.annuo(x))
    assert np.abs(m - x).max() < 1e-4, (nome, float(np.abs(m - x).max()))


def verifica_conto_v1_v4_v6_a_mano():
    primo = C.index[C.index >= "2012-01-01"][0]
    confronta("V1", conto_a_mano(SC["base"], primo))
    confronta("V4", conto_a_mano(SC["senza_uvxy"], primo))
    confronta("V6", conto_a_mano(SC["senza_leva"], primo))


def verifica_conto_v2_a_mano():
    confronta("V2", conto_a_mano(SC["1545"], C.index[C.index >= "2016-01-01"][0], True))


def verifica_v3_v5_a_mano_senza_costi():
    """Le due parti rifatte a parte, senza costi: ribilancio all'apertura del primo giorno di ogni mese."""
    cal = C.index
    notte, giorno = P.rendimenti(C, O)
    cont = P.contanti_giornalieri(cal).to_numpy()
    i0 = int(cal.searchsorted(pd.Timestamp("2016-01-01")))
    for w in (0.5, 0.75):
        S, B, vecchio, mano = w, 1 - w, None, []
        for t in range(i0, len(cal)):
            prima = S + B
            nuovo = SC["base"][t - 1]
            if t > i0:
                S *= O["SPY"].iloc[t] / C["SPY"].iloc[t - 1]
                B *= O[vecchio].iloc[t] / C[vecchio].iloc[t - 1]
                if cal[t].month != cal[t - 1].month:
                    S, B = w * (S + B), (1 - w) * (S + B)
            else:
                B *= 1 + cont[t]
            S *= C["SPY"].iloc[t] / O["SPY"].iloc[t]
            B *= C[nuovo].iloc[t] / O[nuovo].iloc[t]
            vecchio = nuovo
            mano.append((S + B) / prima - 1)
        x = P.simula(cal, notte, giorno, cont, SC["base"], i0, w, costi=False)[0]
        assert np.abs(np.array(mano) - x.to_numpy()).max() < 1e-9, w


def verifica_costi_tolgono():
    cal = C.index
    notte, giorno = P.rendimenti(C, O)
    c = P.contanti_giornalieri(cal).to_numpy()
    i = int(cal.searchsorted(pd.Timestamp("2016-01-01")))
    for w in (0.0, 0.5):
        a = P.simula(cal, notte, giorno, c, SC["base"], i, w)[0]
        b = P.simula(cal, notte, giorno, c, SC["base"], i, w, costi=False)[0]
        assert P.annuo(a) < P.annuo(b) < P.annuo(a) + 0.10


def verifica_mescolamento_tiene_le_quote():
    seq = SC["base"][1000:3000]
    m = P.mescola(seq, np.random.default_rng(1))
    assert len(m) == len(seq) and pd.Series(m).value_counts().to_dict() == pd.Series(seq).value_counts().to_dict()
    assert not (m == seq).all()


def verifica_periodo_chiuso():
    for f in DATI.glob("*.csv"):
        d = pd.read_csv(f)
        assert pd.to_datetime(d["data"]).max() <= pd.Timestamp("2024-12-31"), f.name
    assert SERIE.index.max() <= pd.Timestamp("2024-12-31")
    r = pd.read_csv(RIS / "riepilogo.csv").set_index(["nome", "periodo"])
    assert not r.loc[("V3", "2016-2024"), "criterio"]                # aperto solo come eccezione, per decisione del proprietario (22/12/2026)
    aperture = json.loads((QUI.parent / "aperture.json").read_text(encoding="utf-8"))
    assert "come eccezione" in aperture["142"]["motivo"]
    # nel periodo chiuso solo V3, una volta sola, con i numeri del rapporto
    righe = [x for x in csv.DictReader((QUI / "varianti.csv").open(encoding="utf-8")) if x["periodo"] == "2025-2026"]
    assert [x["variante"] for x in righe] == ["V3"]
    g = pd.read_csv(RIS / "chiuso_2025_2026_giornaliero.csv", index_col=0, parse_dates=True)
    assert g.index.min() == pd.Timestamp("2025-01-02") and g.index.max() == pd.Timestamp("2026-12-11") and len(g) == 488
    assert abs(P.annuo(g["V3"]) - float(righe[0]["annuo_conto"])) < 1e-4 and abs(P.discesa(g["V3"]) - float(righe[0]["discesa"])) < 1e-4


def verifica_registro():
    r = list(csv.DictReader((QUI / "varianti.csv").open(encoding="utf-8")))
    assert {x["variante"] for x in r} == {"V1", "V2", "V3", "V4", "V5", "V6", "C_V1", "C_V3"}
    assert {x["variante"] for x in r if x["periodo"] == "2016-2024" and x["esito"] == "ok"} == set(P.VARIANTI)


if __name__ == "__main__":
    prove = [v for k, v in list(globals().items()) if k.startswith("verifica_")]
    for p in prove:
        p()
        print("passa", p.__name__)
    print(f"{len(prove)} verifiche passate")
