"""Test dei segnali del lotto 1 del banco di prova (`stock/prove/banco_lotto1.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`): per ogni
idea, su dati finti piccoli, i numeri calcolati a mano, il verso della scheda e nessuno sguardo dopo la decisione; poi ogni idea
registrata gira con --finta."""
from __future__ import annotations

import math
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.dati.azioni_circolazione import codice_al
from stock.prove import banco
from stock.prove import banco_lotto1 as l1

RADICE = Path(__file__).resolve().parents[2]


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def serie(giorni, valori) -> pd.Series:
    return pd.Series(np.asarray(valori, dtype=float), index=pd.Index(list(giorni), dtype=object))


def barre_di(chiusure: pd.Series, fraz: dict | None = None) -> pd.DataFrame:
    """Barre al giorno finte (chiusure quotate) con l'indice di tempo di Alpaca (le 5 di mattina UTC)."""
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ch, "high": ch * 1.01, "low": ch * 0.99, "close": ch, "dividendo": 0.0,
                         "frazionamento": [float((fraz or {}).get(d, 1.0)) for d in chiusure.index]}, index=t)


def dati(cal, quotate: dict, rett: dict | None = None, extra: dict | None = None, membri=None, fraz: dict | None = None) -> banco.Dati:
    barre = {s: barre_di(x, (fraz or {}).get(s)) for s, x in quotate.items()}
    membri_di = membri if callable(membri) else (lambda g: set(membri)) if membri is not None else None
    return banco.Dati(cal, barre, rett if rett is not None else quotate, extra or {}, membri_di)


def prima_di(df: pd.DataFrame, giorno: date, valore: float) -> pd.DataFrame:
    """Lo stesso DataFrame con `valore` in tutte le righe dopo `giorno` (i dati dopo la decisione cambiati)."""
    return df.where(np.broadcast_to(np.array([g <= giorno for g in df.index])[:, None], df.shape), valore)


def p_di(codice: str, **altro) -> dict:
    return {**dict(banco.SEGNALI[codice].parametri), **altro}


def circolazione(simboli_cik: dict[str, int], giorno_codice: date, depositi: list[tuple[date, int, date, float]]) -> dict:
    """I dati in più delle azioni in circolazione, come `carica_volumi_e_azioni`: codici con il giorno del modulo, numeri con il deposito."""
    c = pd.DataFrame([(giorno_codice, s, k) for s, k in simboli_cik.items()], columns=["giorno", "simbolo", "cik"]).set_index("giorno")
    a = pd.DataFrame(depositi, columns=["deposito", "cik", "fine", "azioni"]).set_index("deposito")
    return {"codici": c, "azioni": a}


def volumi(cal, per_simbolo: dict) -> pd.DataFrame:
    return pd.DataFrame({s: np.asarray(v, dtype=float) for s, v in per_simbolo.items()}, index=pd.Index(list(cal), dtype=object))


# --- la registrazione -------------------------------------------------------------------------------------------------------------
def test_le_idee_registrate_con_la_forma_il_verso_e_la_scheda():
    attese = {"I118": ("A", -1), "I128": ("A", 1), "I131": ("A", 1), "I136": ("A", -1), "I138": ("A", 1), "I146": ("A", 1),
              "I155": ("A", 1), "I96": ("A", 1), "I71": ("E", None), "I103": ("E", None)}
    assert set(l1.REGISTRATE) == set(attese)
    for codice, (forma, verso) in attese.items():
        idea = banco.SEGNALI[codice]
        assert idea.forma == forma and idea.parametri.get("verso") == verso and idea.parametri["famiglia"]
        assert (RADICE / "stock" / "prove" / idea.parametri["scheda"]).exists()
        banco.verifica_parametri(idea.forma, idea.parametri)
        assert l1.ambiguita_di(codice), codice
    assert banco.SEGNALI["I128"].parametri["passo"] == "giorno" and banco.SEGNALI["I128"].parametri["scelta"] == "gruppi"
    assert all(banco.SEGNALI[c].parametri["passo"] == "mese" for c in ("I118", "I131", "I136", "I138", "I146", "I155", "I96"))
    assert (banco.SEGNALI["I71"].parametri["quota"], banco.SEGNALI["I71"].parametri["massimo"]) == (0.02, 40)
    assert {"BRK.A", "MKC.V", "GOOG"} <= set(banco.SEGNALI["I103"].parametri["simboli"])
    assert "I148" not in l1.REGISTRATE and "I148" not in l1.NON_REGISTRATE  # aspettava il caricatore della SEC: è nel lotto 2
    assert not l1.ambiguita_di("I117")                                        # le ambiguità «tutte» del lotto 1 non valgono per gli altri
    assert set(banco.carica_lotti()) >= set(attese)                           # il banco carica da solo i file banco_lotto*.py


# --- attrezzi comuni ---------------------------------------------------------------------------------------------------------------
def test_gli_attrezzi_comuni_e_le_azioni_in_circolazione():
    g = feriali("2016-01-25", "2016-03-04")
    assert l1.ultimi_dei_mesi(g) == [date(2016, 1, 29), date(2016, 2, 29), date(2016, 3, 4)]
    assert l1.giorni_del_mese(g, date(2016, 2, 3)) == [date(2016, 2, 1), date(2016, 2, 2), date(2016, 2, 3)]
    # le azioni in circolazione come la prova 39: modulo e deposito prima del giorno, frazionamenti dopo la data di riferimento
    cal = feriali("2016-01-04", "2017-06-30")
    x = serie(cal, np.full(len(cal), 10.0))
    extra = {"codici": pd.DataFrame([(date(2016, 1, 5), "X", 1), (date(2016, 6, 1), "X", 2)], columns=["giorno", "simbolo", "cik"]
                                    ).set_index("giorno"),
             "azioni": pd.DataFrame([(date(2016, 2, 10), 1, date(2016, 1, 31), 1000.0), (date(2016, 5, 10), 1, date(2016, 3, 31), 1200.0),
                                     (date(2016, 6, 15), 2, date(2016, 5, 31), 5000.0), (date(2016, 6, 20), 2, date(2016, 6, 10), 0.0)],
                                    columns=["deposito", "cik", "fine", "azioni"]).set_index("deposito")}
    d = dati(cal, {"X": x}, extra=extra, fraz={"X": {date(2016, 4, 15): 2.0}})
    v = d.vista(cal[-1])
    circ = l1.Circolazione(v)
    giorni = [date(2016, 1, 5), date(2016, 1, 6), date(2016, 2, 10), date(2016, 2, 11), date(2016, 4, 14), date(2016, 4, 15),
              date(2016, 5, 11), date(2016, 6, 2), date(2016, 6, 16), date(2016, 6, 21), date(2017, 6, 2)]
    az = circ.nei_giorni("X", l1._d64(giorni), l1.frazionamenti(v, "X"))
    attese = [np.nan, np.nan, np.nan, 1000, 1000, 2000, 2400, np.nan, 5000, 5000, np.nan]
    assert np.allclose(az, attese, equal_nan=True)
    righe = [(date(2016, 1, 5), 1), (date(2016, 6, 1), 2)]
    assert [codice_al(righe, x) for x in (date(2016, 1, 5), date(2016, 1, 6), date(2017, 6, 1), date(2017, 6, 2))] == [None, 1, 2, None]
    # la vista di un giorno non vede i depositi dopo
    corto = l1.Circolazione(d.vista(date(2016, 2, 12)))
    assert corto.nei_giorni("X", l1._d64([date(2016, 2, 12)]), {})[0] == 1000 and 2 not in corto._azioni


# --- I118: la coasimmetria -------------------------------------------------------------------------------------------------------
def _mese(d: date) -> int:
    return (d.year - 2015) * 12 + d.month - 11                          # novembre 2015 = 0


def _dati_i118(dopo: float = 1.0):
    cal = feriali("2015-11-02", "2021-03-31")
    n = _mese(cal[-1]) + 1
    rng = np.random.default_rng(1)
    m = rng.normal(0, 0.05, n)
    rit = {"SPY": m, "XNEG": 0.01 - 2 * m ** 2, "YPOS": 0.01 + 2 * m ** 2 + 0.3 * m, "ZLIN": 0.5 * m + 0.002, "VBUCO": 0.4 * m}
    livelli = {s: 50 * np.cumprod(1 + r) for s, r in rit.items()}
    quotate = {s: serie(cal, [lv[_mese(d)] * (dopo if d > date(2021, 1, 29) else 1) for d in cal]) for s, lv in livelli.items()}
    quotate["VBUCO"] = quotate["VBUCO"].drop(date(2018, 6, 29))             # senza la chiusura di un fine mese: senza segnale
    tasso = {d: 1 + 0.05 * _mese(d) for d in cal}
    pubblicato = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(days=1, hours=16, minutes=15) for d in cal])
    extra = {"dtb3": pd.DataFrame({"osservato": cal, "dtb3": [tasso[d] for d in cal]}, index=pubblicato)}
    return cal, livelli, tasso, dati(cal, quotate, extra=extra, membri=["XNEG", "YPOS", "ZLIN", "VBUCO"])


def test_i118_la_coasimmetria_a_mano_il_verso_e_niente_dopo():
    cal, livelli, tasso, d = _dati_i118()
    D = date(2021, 1, 29)
    p = p_di("I118")
    out = l1.coasimmetria(d.vista(D), D, ["XNEG", "YPOS", "ZLIN", "VBUCO"], p)
    assert set(out) == {"XNEG", "YPOS", "ZLIN"}
    mesi = list(range(_mese(D) - 60, _mese(D) + 1))                    # i 61 fine mese: da gennaio 2016 a gennaio 2021
    assert mesi[0] == _mese(date(2016, 1, 29))

    def a_mano(s):
        # il tasso del rendimento del mese j: il DTB3 osservato nel mese prima (j − 1), diviso 100 e 12
        r = [livelli[s][j] / livelli[s][j - 1] - 1 - (1 + 0.05 * (j - 1)) / 1200 for j in mesi[1:]]
        mm = [livelli["SPY"][j] / livelli["SPY"][j - 1] - 1 - (1 + 0.05 * (j - 1)) / 1200 for j in mesi[1:]]
        ei = [x - sum(r) / 60 for x in r]
        em = [x - sum(mm) / 60 for x in mm]
        num = sum(a * b * b for a, b in zip(ei, em)) / 60
        return num / (math.sqrt(sum(a * a for a in ei) / 60) * (sum(b * b for b in em) / 60))
    for s in out:
        assert out[s] == pytest.approx(a_mano(s), rel=1e-9)
    assert out["XNEG"] < 0 < out["YPOS"]
    # verso −1: comprata la coasimmetria più bassa
    valori = {**out, "A1": 0.0, "A2": 0.1}
    comprati, venduti = banco.scelta_a(valori, p["verso"], minimo=0)
    assert comprati == ["XNEG"] and venduti == ["YPOS"]
    # prima della data della scheda e con meno di 60 mesi: niente
    assert l1.coasimmetria(d.vista(date(2020, 12, 31)), date(2020, 12, 31), ["XNEG"], p) == {}
    assert l1.coasimmetria(d.vista(date(2016, 6, 30)), date(2016, 6, 30), ["XNEG"], {**p, "dal": date(2016, 1, 1)}) == {}
    # cambiare i prezzi dopo la decisione non cambia niente
    _, _, _, d2 = _dati_i118(dopo=3.0)
    assert l1.coasimmetria(d2.vista(D), D, ["XNEG", "YPOS", "ZLIN", "VBUCO"], p) == out


def test_i118_il_dtb3_con_la_data_della_pubblicazione():
    x = l1.carica_dtb3(finta=True)["dtb3"]
    assert list(x.columns) == ["osservato", "dtb3"] and (x["dtb3"] == 2.0).all()
    oss = pd.to_datetime(pd.Series(x["osservato"].to_numpy()))
    assert (x.index > oss.to_numpy()).all() and (x.index.time == datetime(2020, 1, 1, 16, 15).time()).all()
    assert l1.tassi_dei_mesi(x, [date(2020, 1, 31)])[0] == pytest.approx(2.0 / 1200)
    assert l1.tassi_dei_mesi(x.iloc[:0], [date(2020, 1, 31)]) is None


# --- I128: la cifra dopo la virgola --------------------------------------------------------------------------------------------------
def test_i128_la_cifra_dei_decimi_i_gruppi_e_niente_dopo():
    cal = feriali("2020-03-02", "2020-03-06")
    D = date(2020, 3, 5)
    chiuse = {"A": 52.13, "B": 51.94, "C": 50.55, "E": 9.999, "F": 52.10, "G": 52.19, "H": 52.199, "K": 7.0}
    quotate = {s: serie(cal, [c - 1, c, c + 0.5, c, 99.91]) for s, c in chiuse.items()}
    quotate["M"] = serie([d for d in cal if d != D], [1.15] * 4)        # senza la barra del giorno
    rett = {s: x * 0.5 for s, x in quotate.items()}                    # la cifra si legge sulla chiusura quotata, non sulla rettificata
    d = dati(cal, quotate, rett)
    out = l1.numeri_tondi(d.vista(D), D, sorted(quotate), p_di("I128"))
    assert out == {"A": 1.0, "B": -1.0, "C": 0.0, "E": 0.0, "F": 1.0, "G": 1.0, "H": 0.0, "K": 0.0}
    assert [l1.cifra_dei_decimi(x) for x in (52.13, 51.94, 51.949, 0.1, 52.199999, 9.999)] == [1, 9, 9, 1, 2, 0]
    assert banco.scelta_a(out, 1, minimo=0, modo="gruppi") == (["A", "F", "G"], ["B"])
    # il giorno dopo (99,91: cifra 9 per tutti) non si vede
    assert l1.numeri_tondi(d.vista(D), D, ["A"], {}) == {"A": 1.0}


# --- I131: le misure dai rendimenti del mese -------------------------------------------------------------------------------------
def _dati_i131(dopo: date | None = None, piatti: bool = False):
    cal = feriali("2016-01-04", "2017-02-28")
    nomi = [f"T{i:02d}" for i in range(12)]
    rng = np.random.default_rng(7)
    fini = set(l1.ultimi_dei_mesi(cal))
    quotate = {}
    for s in nomi:
        r = rng.normal(0, 0.01, len(cal))
        for i in range(1, len(cal)):
            if cal[i - 1] in fini:                                     # il primo giorno del mese rimbalza sull'ultimo del mese prima
                r[i] = -3 * r[i - 1] + rng.normal(0, 0.001)
        if piatti:
            r = np.full(len(cal), 0.001)
        if dopo is not None:
            r = np.where(np.array(cal) > dopo, r + 0.05, r)
        quotate[s] = serie(cal, 50 * np.cumprod(1 + r))
    return cal, nomi, quotate, dati(cal, quotate, membri=nomi)


def test_i131_le_variabili_e_l_allenamento_a_mano():
    w = np.array([[10.0], [11.0], [9.9], [9.9], [10.89]])
    x, ok = l1.variabili(w, 4, 4)
    r = [0.1, -0.1, 0.0, 0.1]
    assert ok.tolist() == [True] and np.allclose(x[0], r + sorted(r))
    assert not l1.variabili(np.array([[1.0], [np.nan], [1.0]]), 2, 2)[1][0]
    cal, nomi, quotate, d = _dati_i131()
    p = p_di("I131")
    T = date(2016, 12, 30)
    X, y, mesi = l1.dati_di_allenamento(d.vista(date(2017, 1, 31)), T, p)
    fini = [f for f in l1.ultimi_dei_mesi(cal) if date(2016, 2, 1) <= f <= date(2016, 11, 30)]
    assert sorted(set(mesi)) == fini and len(fini) == 10 and X.shape == (120, 42)
    # una riga a mano: T03 a fine maggio 2016
    f, f1 = date(2016, 5, 31), date(2016, 6, 30)
    k = cal.index(f)
    c = quotate["T03"].to_numpy()
    rr = [c[k - 20 + j] / c[k - 21 + j] - 1 for j in range(21)]
    riga = [i for i, m in enumerate(mesi) if m == f][3]
    assert np.allclose(X[riga], rr + sorted(rr))
    t = {s: quotate[s][f1] / quotate[s][f] - 1 for s in nomi}
    assert y[riga] == pytest.approx(t["T03"] - sum(t.values()) / 12)
    # 5 blocchi di mesi consecutivi, ogni blocco una volta la prova
    blocchi = l1.blocchi_di_mesi(mesi, 5)
    prove = [sorted({mesi[i] for i in b}) for _, b in blocchi]
    assert prove == [fini[0:2], fini[2:4], fini[4:6], fini[6:8], fini[8:10]]
    assert all(set(a).isdisjoint(b) and len(a) + len(b) == 120 for a, b in blocchi)


def test_i131_il_modello_di_dicembre_il_verso_e_niente_dopo():
    from sklearn.linear_model import ElasticNetCV
    cal, nomi, quotate, d = _dati_i131()
    p = p_di("I131")
    D, T = date(2017, 1, 31), date(2016, 12, 30)
    out = l1.misure_del_mese(d.vista(D), D, nomi, p)
    X, y, mesi = l1.dati_di_allenamento(d.vista(T), T, p)
    m = ElasticNetCV(l1_ratio=0.5, cv=l1.blocchi_di_mesi(mesi, 5), max_iter=50_000).fit(X, y)
    assert m.coef_[20] < 0                                             # impara il rimbalzo sull'ultimo giorno (variabile 21, la più recente)
    xv, ok = l1.variabili(np.column_stack([quotate[s].loc[:D].to_numpy() for s in nomi]), cal.index(D), 21)
    attese = dict(zip(nomi, m.predict(xv)))
    assert ok.all() and out.keys() == attese.keys() and all(out[s] == pytest.approx(attese[s], rel=1e-9) for s in nomi)
    # verso +1: comprato il rendimento previsto più alto
    alto = max(out, key=out.get)
    assert alto in banco.scelta_a(out, 1, minimo=0)[0]
    # prima del primo modello (fine dicembre 2016) niente
    assert l1.misure_del_mese(d.vista(date(2016, 11, 30)), date(2016, 11, 30), nomi, p) == {}
    # il modello non vede gennaio 2017; il segnale non vede febbraio 2017
    _, _, _, d2 = _dati_i131(dopo=T)
    X2, y2, mesi2 = l1.dati_di_allenamento(d2.vista(D), T, p)
    assert np.array_equal(X, X2) and np.array_equal(y, y2) and mesi == mesi2
    _, _, _, d3 = _dati_i131(dopo=D)
    assert l1.misure_del_mese(d3.vista(D), D, nomi, p) == out


def test_i131_un_modello_tutto_a_zero_non_da_il_segnale():
    cal, nomi, _, d = _dati_i131(piatti=True)
    assert l1.misure_del_mese(d.vista(date(2017, 1, 31)), date(2017, 1, 31), nomi, p_di("I131")) == {}


# --- I136: la convessità ----------------------------------------------------------------------------------------------------------
def test_i136_la_convessita_a_mano_il_verso_e_niente_dopo():
    cal = feriali("2016-02-22", "2016-04-08")
    D = date(2016, 3, 31)
    marzo = [x for x in cal if x.month == 3]
    assert len(marzo) == 23

    def mese(valori, altro=20.0):
        v = iter(valori)
        return serie(cal, [next(v) if x.month == 3 else altro for x in cal])
    quotate = {"X": mese([10.0] * 22 + [13.0]), "Y": mese([10.0] + [13.0] * 22), "W": mese([4.99] * 23),
               "Z": mese([11.0] * 23).drop(date(2016, 3, 15)), "V": mese([20.0] * 10 + [10.0] * 13)}
    rett = {**quotate, "W": mese([10.0] * 22 + [13.0]), "V": mese([10.0] * 23)}   # V: un frazionamento 2:1 a metà mese
    d = dati(cal, quotate, rett)
    out = l1.convessita(d.vista(D), D, sorted(quotate), p_di("I136"))
    assert set(out) == {"X", "Y", "V"}                                 # W sotto i 5 dollari quotati, Z senza un giorno
    assert out["X"] == pytest.approx((11.5 - (22 * 10 + 13) / 23) / 11.5)
    assert out["Y"] == pytest.approx((11.5 - (10 + 22 * 13) / 23) / 11.5) and out["V"] == 0.0
    # verso −1: comprato il percorso concavo (Y), venduto il convesso (X)
    comprati, venduti = banco.scelta_a({**out, "A": 0.01, "B": 0.02}, -1, minimo=0)
    assert comprati == ["Y"] and venduti == ["X"]
    d2 = dati(cal, {s: x.where([g <= D for g in x.index], 999.0) for s, x in quotate.items()},
              {s: x.where([g <= D for g in x.index], 999.0) for s, x in rett.items()})
    assert l1.convessita(d2.vista(D), D, sorted(quotate), p_di("I136")) == out


# --- I138: i giorni in calo -------------------------------------------------------------------------------------------------------
def test_i138_la_quota_dei_giorni_in_calo_a_mano():
    cal = feriali("2016-02-22", "2016-04-08")
    D = date(2016, 3, 31)
    marzo = [x for x in cal if x.month == 3]
    segni = [-1] * 12 + [1] * 8 + [0] * 3
    np.random.default_rng(3).shuffle(segni)
    livello, valori = 10.0, {}
    for x in cal:
        if x.month == 3:
            livello *= 1 + 0.01 * segni[marzo.index(x)]
        valori[x] = livello
    x = serie(cal, list(valori.values()))
    buchi = [marzo[3], marzo[7], marzo[11], marzo[15]]
    quotate = {"X": x, "Y": x.drop([date(2016, 2, 29), *buchi]), "Z": x.drop(buchi),
               "W": serie(cal, [10.0 if g < date(2016, 3, 1) else 9.0 for g in cal])}
    d = dati(cal, quotate)
    out = l1.giorni_in_calo(d.vista(D), D, sorted(quotate), p_di("I138"))

    def a_mano(s):
        c = quotate[s]
        r = [c[g] / c[cal[cal.index(g) - 1]] - 1 for g in marzo if g in c.index and cal[cal.index(g) - 1] in c.index]
        return len(r), sum(1 for v in r if v < 0) / len(r)
    assert a_mano("X") == (23, 12 / 23) and a_mano("Y")[0] == 14 and a_mano("Z")[0] == 15
    assert set(out) == {"X", "Z", "W"}                                 # Y: 14 rendimenti, meno di 15
    assert out["X"] == pytest.approx(12 / 23) and out["Z"] == pytest.approx(a_mano("Z")[1])
    assert out["W"] == pytest.approx(1 / 23)                           # il primo rendimento parte dall'ultima chiusura di febbraio
    alto = max(out, key=out.get)
    assert banco.scelta_a({**out, "A": 0.01, "B": 0.02}, 1, minimo=0) == ([alto], ["A"])   # verso +1: comprata la quota più alta
    d2 = dati(cal, {s: v.where([g <= D for g in v.index], 1.0) for s, v in quotate.items()})
    assert l1.giorni_in_calo(d2.vista(D), D, sorted(quotate), p_di("I138")) == out


# --- I146: le plusvalenze latenti a V -------------------------------------------------------------------------------------------------
def test_i146_il_vnsp_a_mano_i_frazionamenti_e_niente_dopo():
    cal = feriali("2016-03-21", "2016-04-05")
    D = date(2016, 3, 31)
    w = feriali("2016-03-24", "2016-03-31")                            # la finestra di 6 giorni
    assert len(w) == 6
    prima = [g for g in cal if g < w[0]]
    dopo = [g for g in cal if g > D]

    def lungo(valori, prima_v=10.0, dopo_v=50.0):
        return [prima_v] * len(prima) + list(valori) + [dopo_v] * len(dopo)
    px = [10.0, 11.0, 9.0, 12.0, 10.0, 10.5]
    vx = [100, 200, 50, 0, 300, 100]
    quotate = {"X": serie(cal, lungo(px)), "Y": serie(cal, lungo([20.0, 22.0, 18.0, 12.0, 10.0, 10.5], 20.0)),
               "Z": serie(cal, lungo(px)), "W": serie(cal, lungo(px)), "U": serie(cal, lungo(px))}
    vol = volumi(cal, {"X": lungo(vx, np.nan, 9e9), "Y": lungo([100, 200, 50, 0, 600, 200], np.nan, 9e9),
                       "Z": lungo(vx, np.nan), "W": lungo([100, 200, 1500, 0, 300, 100], np.nan), "U": lungo([0, 0, 0, 0, 0, 100], np.nan)})
    extra = {"volumi": vol, **circolazione({"X": 1, "Y": 2, "W": 4, "U": 5}, date(2016, 3, 1),
                                           [(date(2016, 3, 10), k, date(2016, 3, 1), 1000.0) for k in (1, 2, 4, 5)])}
    extra["codici"] = pd.concat([extra["codici"], pd.DataFrame({"simbolo": ["Z"], "cik": [3]}, index=[date(2016, 3, 29)])])
    extra["azioni"] = pd.concat([extra["azioni"], pd.DataFrame({"cik": [3], "fine": [date(2016, 3, 1)], "azioni": [1000.0]},
                                                               index=[date(2016, 3, 10)])])
    d = dati(cal, quotate, extra=extra, fraz={"Y": {date(2016, 3, 29): 2.0}})
    p = p_di("I146", finestra=6, quota_dati=0.5, giorni_mese=2, dal=date(2016, 1, 1))
    out = l1.plusvalenze_a_v(d.vista(D), D, sorted(quotate), p)
    # a mano: V = volume / 1000; pesi V_g × Π_{s>g}(1 − V_s), divisi per la somma; guadagno e perdita rispetto a P_D
    V = [x / 1000 for x in vx]
    pesi = [V[g] * math.prod(1 - V[s] for s in range(g + 1, 6)) for g in range(6)]
    pesi = [x / sum(pesi) for x in pesi]
    guadagno = sum(pesi[g] * (10.5 - px[g]) / 10.5 for g in range(6) if px[g] < 10.5)
    perdita = sum(pesi[g] * (10.5 - px[g]) / 10.5 for g in range(6) if px[g] > 10.5)
    assert perdita < 0 < guadagno
    assert out["X"] == pytest.approx(guadagno - 0.17 * perdita)
    assert out["Y"] == pytest.approx(out["X"])                         # 2:1 il 29: prezzi, azioni e volumi riportati, stesso VNSP
    assert set(out) == {"X", "Y"}            # Z: le azioni solo dal 30 (2 giorni con dati su 3); W: un giorno con V ≥ 1; U: 1 giorno di scambi
    # verso +1: comprato il VNSP più alto; prima della data della scheda niente
    assert banco.SEGNALI["I146"].parametri["verso"] == 1
    assert l1.plusvalenze_a_v(d.vista(D), D, ["X"], {**p, "dal": date(2016, 4, 1)}) == {}
    # i dati dopo la decisione (volumi 9e9, prezzi 50) non entrano
    assert l1.plusvalenze_a_v(d.vista(D), D, ["X"], p)["X"] == out["X"]
    d2 = dati(cal, {s: x.where([g <= D for g in x.index], 1.0) for s, x in quotate.items()}, extra={**extra, "volumi": vol.fillna(7.0)},
              fraz={"Y": {date(2016, 3, 29): 2.0}})
    assert l1.plusvalenze_a_v(d2.vista(D), D, ["X", "Y"], p) == {s: out[s] for s in ("X", "Y")}


# --- I155: il volume insolito -------------------------------------------------------------------------------------------------------
def test_i155_il_rapporto_dei_volumi_a_mano():
    cal = feriali("2016-01-04", "2016-04-29")
    D = date(2016, 3, 31)
    k = cal.index(D)
    ultimi5 = set(cal[k - 4:k + 1])
    v_x = [2000.0 if g in ultimi5 else 1000.0 for g in cal]
    c_z = [10.0 + (i % 7) for i in range(len(cal))]
    v_z = [100.0 + 3 * i for i in range(len(cal))]
    quotate = {"X": serie(cal, [20.0] * len(cal)), "Y": serie(cal, [20.0] * len(cal)), "Z": serie(cal, c_z)}
    vol = volumi(cal, {"X": v_x, "Y": [np.nan if g == cal[k - 30] else 1000.0 for g in cal], "Z": v_z})
    d = dati(cal, quotate, extra={"volumi": vol})
    p = p_di("I155")
    out = l1.volume_insolito(d.vista(D), D, ["X", "Y", "Z"], p)
    dz = [c_z[i] * v_z[i] for i in range(k - 49, k + 1)][::-1]
    blocchi = [sum(dz[5 * j:5 * j + 5]) for j in range(10)]
    assert set(out) == {"X", "Z"} and out["X"] == pytest.approx(2.0) and out["Z"] == pytest.approx(blocchi[0] / (sum(blocchi[1:]) / 9))
    assert l1.volume_insolito(d.vista(date(2016, 2, 29)), date(2016, 2, 29), ["X"], p) == {}     # prima di fine marzo 2016
    assert banco.scelta_a({**out, "A": 0.5, "B": 0.7, "C": 1.0}, 1, minimo=0)[0] == ["X"]       # verso +1: il volume insolito alto
    d2 = dati(cal, quotate, extra={"volumi": prima_di(vol, D, 1e9)})
    assert l1.volume_insolito(d2.vista(D), D, ["X", "Y", "Z"], p) == out


# --- I96: il seguito del mese nelle azioni molto scambiate ---------------------------------------------------------------------------
def test_i96_la_meta_molto_scambiata_e_il_rendimento_del_mese_a_mano():
    cal = feriali("2016-02-22", "2016-04-08")
    D = date(2016, 3, 31)
    fine_feb = date(2016, 2, 29)
    nomi = ["A", "B", "C", "D", "E", "F", "G"]
    fine = {"A": 11.0, "B": 9.0, "C": 10.5, "D": 12.0, "E": 9.0, "F": 30.0, "G": 30.0}
    quotate = {s: serie(cal, [10.0 if g <= fine_feb else fine[s] if g <= D else 99.0 for g in cal]) for s in nomi}
    per_giorno = {"A": 10, "B": 20, "C": 30, "D": 40, "E": 50, "F": 90, "G": 90}
    vol = volumi(cal, {s: [per_giorno[s] if g.month == 3 else 1e6 for g in cal] for s in nomi})
    extra = {"volumi": vol, **circolazione({"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "G": 7}, date(2016, 2, 1),
                                           [(date(2016, 2, 10), k, date(2016, 1, 31), 1000.0) for k in (1, 2, 3, 4, 5)]
                                           + [(date(2016, 3, 20), 7, date(2016, 3, 15), 1000.0)])}
    d = dati(cal, quotate, extra=extra)
    out = l1.seguito_molto_scambiate(d.vista(D), D, nomi, p_di("I96"))
    # giri: 23 giorni × volume / 1000 per A-E; F senza azioni, G senza azioni nei primi giorni: fuori; mediana C, sopra D ed E
    assert out == {"D": pytest.approx(0.2), "E": pytest.approx(-0.1)}
    assert banco.scelta_a({**out, "X": 0.0, "W": 0.05, "V": 0.1}, 1, minimo=0) == (["D"], ["E"])   # verso +1: comprato chi è salito
    assert l1.seguito_molto_scambiate(d.vista(D), D, nomi, p_di("I96")) == out
    d2 = dati(cal, {s: x.where([g <= D for g in x.index], 1.0) for s, x in quotate.items()},
              extra={**extra, "volumi": prima_di(vol, D, 1.0)})
    assert l1.seguito_molto_scambiate(d2.vista(D), D, nomi, p_di("I96")) == out


def test_i96_e_i146_i_dati_finti_hanno_volumi_e_azioni():
    x = l1.carica_volumi_e_azioni(finta=True, simboli=["T005", "T001", "SPY"])
    assert set(x) == {"volumi", "codici", "azioni"} and list(x["volumi"].columns) == ["SPY", "T001", "T005"]
    assert x["volumi"].index.max() > banco.FINO                        # il banco li taglia (taglia_extra)
    tagliati, tolte = banco.taglia_extra(x)
    assert tolte > 0 and max(tagliati["volumi"].index) <= banco.FINO
    with pytest.raises(SystemExit, match="controllato"):
        l1.carica_due_classi(finta=False)                               # l'elenco della I103 non è controllato: il calcolo vero si ferma
    assert l1.carica_due_classi(finta=True)["coppie"] == l1.COPPIE_FINTE


# --- I71: le coppie di azioni -----------------------------------------------------------------------------------------------------
def _dati_i71(a_marzo: dict, membri=None, dopo: date | None = None):
    cal = feriali("2016-01-01", "2016-03-31")
    form = [g for g in cal if g.month < 3]
    n = len(form)
    marzo = [g for g in cal if g.month == 3]
    q = {"A": [100.0] * n, "B": [100.0] + [100 * (1 + 0.001 * (-1) ** i) for i in range(1, n)],
         "C": [50 * (1 + 0.05 * i / n) for i in range(n)], "E": [30 * (1 + 0.5 * i / n) for i in range(n)]}
    q["D"] = [q["C"][0]] + [q["C"][i] * (1 + 0.002 * (-1) ** i) for i in range(1, n)]
    m = {"A": [a_marzo.get(g, 100.0) for g in marzo], "B": [100.0] * len(marzo), "C": [52.5] * len(marzo), "D": [52.5] * len(marzo),
         "E": [45.0] * len(marzo)}
    quotate = {}
    for s in q:
        v = q[s] + m[s]
        if dopo is not None:
            v = [x * (3.0 if g > dopo else 1.0) * (1.5 if s == "A" and g > dopo else 1.0) for x, g in zip(v, cal)]
        quotate[s] = serie(cal, v)
    return cal, form, marzo, q, dati(cal, quotate, membri=membri or sorted(q))


P71 = {"formazione_mesi": 2, "scambi_mesi": 1, "coppie": 2, "soglia_sigma": 2.0, "prima_formazione": date(2016, 1, 1)}


def test_i71_la_scelta_delle_coppie_a_mano():
    cal, form, marzo, q, d = _dati_i71({})
    nomi = sorted(q)
    xn = np.column_stack([np.array(q[s]) / q[s][0] for s in nomi])
    dist = {(a, b): sum((xn[i, nomi.index(a)] - xn[i, nomi.index(b)]) ** 2 for i in range(len(form))) for a in nomi for b in nomi
            if a != b}
    vicino = {a: min((b for b in nomi if b != a), key=lambda b: (dist[(a, b)], b)) for a in nomi}
    assert vicino == {"A": "B", "B": "A", "C": "D", "D": "C", "E": vicino["E"]} and vicino["E"] in ("C", "D")
    assert [(nomi[i], nomi[j]) for i, j in l1.scegli_coppie(xn, nomi, 2)] == [("A", "B"), ("C", "D")]
    assert [(nomi[i], nomi[j]) for i, j in l1.scegli_coppie(xn, nomi, 20)] == [("A", "B"), ("C", "D")]   # E: il compagno è già preso


def test_i71_apertura_oltre_2_sigma_chiusura_all_incrocio_e_niente_dopo():
    giorni_105 = feriali("2016-03-03", "2016-03-09")
    cal, form, marzo, q, d = _dati_i71({**{g: 105.0 for g in giorni_105}, date(2016, 3, 10): 99.0})
    diff = [1 - x / q["B"][0] for x in q["B"]]
    sigma = float(np.std(diff, ddof=1))
    assert 0.0009 < sigma < 0.0011 and 0.05 > 2 * sigma                # la differenza del 3 marzo (0,05) supera 2σ
    out = l1.coppie_di_azioni(d.vista(cal[-1]), P71)
    assert out == [banco.Coppia("B", "A", date(2016, 3, 3), date(2016, 3, 10))]   # comprata B (indietro), venduta A
    # A fuori dall'S&P 500 il 3 e il 4 marzo: si apre il 7
    fuori = {date(2016, 3, 3), date(2016, 3, 4)}
    _, _, _, _, d2 = _dati_i71({**{g: 105.0 for g in giorni_105}, date(2016, 3, 10): 99.0},
                               membri=lambda g: {"B", "C", "D", "E"} | (set() if g in fuori else {"A"}))
    assert l1.coppie_di_azioni(d2.vista(cal[-1]), P71) == [banco.Coppia("B", "A", date(2016, 3, 7), date(2016, 3, 10))]
    # ancora aperta alla fine dei 6 mesi (qui 1): chiusa con l'ultimo giorno; l'ultimo giorno non apre
    _, _, _, _, d3 = _dati_i71({g: 105.0 for g in marzo if g >= date(2016, 3, 3)})
    assert l1.coppie_di_azioni(d3.vista(cal[-1]), P71) == [banco.Coppia("B", "A", date(2016, 3, 3), date(2016, 3, 31))]
    _, _, _, _, d4 = _dati_i71({date(2016, 3, 31): 105.0})
    assert l1.coppie_di_azioni(d4.vista(cal[-1]), P71) == []
    # prezzi cambiati dopo il 4 marzo: l'apertura del 3 resta uguale
    _, _, _, _, d5 = _dati_i71({**{g: 105.0 for g in giorni_105}, date(2016, 3, 10): 99.0}, dopo=date(2016, 3, 4))
    out5 = l1.coppie_di_azioni(d5.vista(cal[-1]), P71)
    assert (out5[0].comprata, out5[0].venduta, out5[0].apertura) == ("B", "A", date(2016, 3, 3))


# --- I103: le due classi --------------------------------------------------------------------------------------------------------------
def _dati_i103(dopo_i: int | None = None, dividendi=None, dal=None):
    cal = feriali("2016-12-01", "2017-01-31")
    n = len(cal)
    a = [100.0] * 6 + [102.0, 101.5, 99.5] + [100.0] * (n - 9)
    g = [100.0] * 6 + [98.0] + [100.0] * (n - 7)
    i_ = [100.0] * (n - 3) + [103.0] * 3
    quotate = {"AAA": a, "BBB": [100.0] * n, "CCC": a, "DDD": [100.0] * n, "EEE": a, "FFF": [100.0] * n, "GGG": g, "HHH": [50.0] * n,
               "III": i_, "JJJ": [100.0] * n}
    if dopo_i is not None:
        quotate = {s: [x * (1.3 if k > dopo_i and s in ("AAA", "GGG") else 1.0) for k, x in enumerate(v)] for s, v in quotate.items()}
    quotate = {s: serie(cal, v) for s, v in quotate.items()}
    div = dividendi if dividendi is not None else pd.DataFrame(
        {"simbolo": ["AAA", "BBB", "EEE", "FFF"], "importo": [0.2, 0.2, 0.5, 0.4]}, index=[cal[2], cal[2], cal[3], cal[3]])
    coppie = (("AAA", "BBB", 1.0), ("CCC", "DDD", 1.0), ("EEE", "FFF", 1.0), ("GGG", "HHH", 2.0), ("III", "JJJ", 1.0))
    extra = {"coppie": coppie, "dividendi": div, "senza_azioni": ()}
    d = dati(cal, quotate, extra=extra, membri=["AAA", "EEE", "FFF", "HHH", "III"])
    return cal, d, {"giorni_normali": 5, "soglia": 0.01, "dal": dal or date(2016, 12, 1)}


def test_i103_lo_scarto_dalla_mediana_a_mano_e_niente_dopo():
    cal, d, p = _dati_i103()
    assert math.log(1.02) > 0.01 and abs(math.log(0.995)) < 0.01
    out = l1.due_classi(d.vista(cal[-1]), p)
    assert out == [banco.Coppia("BBB", "AAA", cal[6], cal[8]),          # A cara del 2%: comprata B; x torna sotto zero il giorno 8
                   banco.Coppia("GGG", "HHH", cal[6], cal[7]),           # k = 2: G economica del 2%, x torna a zero il giorno dopo
                   banco.Coppia("JJJ", "III", cal[-3], None)]            # ancora aperta alla fine
    # CCC/DDD: nessuna delle due nell'S&P 500; EEE/FFF: dividendi diversi dal giorno 3
    assert l1.primo_stacco_diverso(d.vista(cal[-1]).extra("dividendi"), "EEE", "FFF", 1.0, cal[0]) == cal[3]
    assert l1.primo_stacco_diverso(d.vista(cal[-1]).extra("dividendi"), "AAA", "BBB", 1.0, cal[0]) is None
    due = pd.DataFrame({"simbolo": ["GGG", "HHH"], "importo": [1.0, 0.5]}, index=[cal[2], cal[2]])
    assert l1.primo_stacco_diverso(due, "GGG", "HHH", 2.0, cal[0]) is None
    # la data della scheda: prima nessuna apertura (qui il giorno 7 apre ancora: x = 0,0149)
    _, d2, p2 = _dati_i103(dal=cal[7])
    assert l1.due_classi(d2.vista(cal[-1]), p2)[0] == banco.Coppia("BBB", "AAA", cal[7], cal[8])
    # prezzi cambiati dopo il giorno 6: le aperture del giorno 6 restano uguali
    _, d3, _ = _dati_i103(dopo_i=6)
    out3 = l1.due_classi(d3.vista(cal[-1]), p)
    assert [(c.comprata, c.venduta, c.apertura) for c in out3 if c.apertura <= cal[6]] == [("BBB", "AAA", cal[6]), ("GGG", "HHH", cal[6])]


# --- ogni idea registrata gira con --finta ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", l1.REGISTRATE)
def test_ogni_idea_registrata_gira_con_la_prova_finta(codice):
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    assert c["forma"] == banco.SEGNALI[codice].forma and c["decisioni"][-1][0] <= banco.FINO
    if codice == "I96":
        assert c["g"] is None                    # 130 titoli finti: la metà molto scambiata ha meno di 100 titoli, sempre in contanti
    else:
        assert c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO and len(out["testo"]) > 40
    if codice in ("I118", "I146", "I155"):
        primo = min(g for g, (a, _) in c["piano"]["elenchi"].items() if a)
        assert primo >= banco.SEGNALI[codice].parametri["dal"]


def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto():
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I103", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I103, forma E)" in r.stdout
