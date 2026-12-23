"""I buchi di Yahoo riempiti dalla seconda fonte (23/12/2026), senza rete."""
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A

ADESSO = datetime(2026, 12, 23, 15, 33, tzinfo=A.NY)
GIORNI = pd.DatetimeIndex(A.pubblicati("2026-11-02", "2026-12-24"))
BUCO = pd.Timestamp("2026-12-22")


def _yahoo(fattore=1.0, dal=None):
    c = pd.Series(np.linspace(700, 730, len(GIORNI)), index=GIORNI)
    d = pd.DataFrame({"Open": c - 1, "High": c + 2, "Low": c - 2, "Close": c, "AdjClose": c})
    if dal is not None:
        d.loc[d.index < dal, "AdjClose"] *= fattore                   # dividendo staccato il giorno `dal`
    return d


def _barre(d, scarto=0.0, corrette=None, iex=None, sbagliato=0.0):
    """Alpaca finto: grezze come `d`; corrette come `corrette` (o AdjClose di `d`); IEX come `iex` (o `d`); `sbagliato` = errore solo nel giorno del buco."""
    def f(da, a, feed, correzione):
        x = d[["Open", "High", "Low", "Close"]] * (1 + scarto)
        if feed == "iex":
            x = x if iex is None else iex
        elif correzione == "all":
            k = (d if corrette is None else corrette)
            x = x.mul(k["AdjClose"] / k["Close"], axis=0)
        if feed == "sip" and BUCO in x.index:
            x = x.copy()
            x.loc[BUCO] *= 1 + sbagliato
        return x[(x.index >= pd.Timestamp(da)) & (x.index <= pd.Timestamp(a))]
    return f


def test_chiusura_sbagliata_solo_nel_giorno_mancante():
    vero = _yahoo()
    d = vero.drop(BUCO)
    pieno, note = A.riempi_buchi(d, _barre(vero, sbagliato=0.05), ADESSO)                       # la IEX non conferma
    assert BUCO not in pieno.index and "differiscono" in note[0]
    vuota = vero[["Open", "High", "Low", "Close"]].iloc[:0]
    pieno, note = A.riempi_buchi(d, _barre(vero, sbagliato=0.05, iex=vuota), ADESSO)            # senza IEX: il salto è troppo grande
    assert BUCO not in pieno.index and "salto troppo grande" in note[0]
    onde = _yahoo()
    onde[["Open", "High", "Low", "Close", "AdjClose"]] *= np.where(np.arange(len(GIORNI)) % 2, 1.005, 1.0)[:, None]
    pieno, note = A.riempi_buchi(onde.drop(BUCO), _barre(onde, iex=vuota), ADESSO)              # senza IEX ma con un salto normale: si riempie
    assert pieno["Close"][BUCO] == pytest.approx(onde["Close"][BUCO])


def test_dividendo_che_yahoo_non_ha_ancora_contato():
    """Dividendo staccato proprio nell'ultimo giorno, mancante: Alpaca lo conosce, Yahoo ha ancora il fattore 1. Riempirlo perderebbe il dividendo."""
    mattina = datetime(2026, 12, 23, 8, 0, tzinfo=A.NY)
    contato, non_contato = _yahoo(0.997, dal=BUCO), _yahoo()
    pieno, note = A.riempi_buchi(non_contato[non_contato.index < BUCO], _barre(non_contato, corrette=contato), mattina)
    assert BUCO not in pieno.index and "non ha ancora contato" in note[0]
    pieno, _ = A.riempi_buchi(contato[contato.index < BUCO], _barre(contato), mattina)          # Yahoo l'ha contato: si riempie con il fattore 1
    assert pieno["AdjClose"][BUCO] == contato["Close"][BUCO]


@pytest.mark.parametrize("assente", [True, False])
def test_buco_riempito(assente):
    vero = _yahoo()
    d = vero.drop(BUCO) if assente else vero.copy()
    if not assente:
        d.loc[BUCO] = np.nan
    assert A.buchi(d, ADESSO) == [BUCO] and A.buchi(vero, ADESSO) == []
    pieno, note = A.riempi_buchi(d, _barre(vero), ADESSO)
    pd.testing.assert_frame_equal(pieno, vero, check_freq=False)
    assert "riempito con la chiusura di Alpaca" in note[0]


def test_oggi_a_borsa_aperta_non_e_un_buco():
    assert A.buchi(_yahoo().iloc[:-1], ADESSO) == []


def test_senza_buchi_non_chiede_niente():
    def mai(*a):
        raise AssertionError("seconda fonte non richiesta")
    d = _yahoo()
    assert A.riempi_buchi(d, mai, ADESSO)[0] is d


def test_fonti_diverse_non_si_riempie():
    d = _yahoo().drop(BUCO)
    pieno, note = A.riempi_buchi(d, _barre(_yahoo(), 0.01), ADESSO)
    assert BUCO not in pieno.index and "differisce" in note[0]


def test_fattore_dei_dividendi():
    vero = _yahoo(0.99, dal=pd.Timestamp("2026-12-23") + pd.Timedelta(days=30))       # tutti i giorni con lo stesso fattore 0,99
    pieno, _ = A.riempi_buchi(vero.drop(BUCO), _barre(vero), ADESSO)
    assert pieno["AdjClose"][BUCO] == pytest.approx(vero["AdjClose"][BUCO])
    for stacco in ("2026-12-22", "2026-12-23"):                                        # staccato sul buco o il giorno dopo: non si indovina
        vero = _yahoo(0.99, dal=pd.Timestamp(stacco))
        pieno, note = A.riempi_buchi(vero.drop(BUCO), _barre(vero), ADESSO)
        assert BUCO not in pieno.index and "dividendo" in note[0]


def test_ultimo_giorno_mancante_vale_il_fattore_uno():
    adesso = datetime(2026, 12, 23, 8, 0, tzinfo=A.NY)
    vero = _yahoo(0.99, dal=pd.Timestamp("2026-12-01"))
    pieno, _ = A.riempi_buchi(vero[vero.index < BUCO], _barre(vero), adesso)
    assert pieno["AdjClose"][BUCO] == vero["Close"][BUCO]


def test_paper_un_buco_dentro_non_riempito_e_un_errore(monkeypatch):
    vero = _yahoo()
    monkeypatch.setattr(A, "_yahoo", lambda s, da: vero.drop(BUCO))
    monkeypatch.setattr(A, "_alpaca_giorni", lambda s, *k: _barre(vero)(*k).drop(BUCO, errors="ignore"))
    with pytest.raises(ValueError, match="2026-12-22"):                              # senza errore il paper unirebbe due giorni in uno
        A.yahoo_intero("SPY", adesso=ADESSO)
    monkeypatch.setattr(A, "_yahoo", lambda s, da: vero[vero.index < BUCO])          # solo l'ultimo giorno: si aspetta, nessun errore
    assert A.yahoo_intero("SPY", adesso=datetime(2026, 12, 23, 8, 0, tzinfo=A.NY)).index[-1] == pd.Timestamp("2026-12-21")
    note = []
    monkeypatch.setattr(A, "_alpaca_giorni", lambda s, *k: _barre(vero)(*k))
    assert BUCO in A.yahoo_intero("SPY", adesso=ADESSO, note=note).index and note[0].startswith("SPY: buco di Yahoo")


def test_vix_dal_cboe(monkeypatch):
    vero = _yahoo()
    monkeypatch.setattr(A, "_yahoo", lambda s, da: vero.drop(BUCO))
    monkeypatch.setattr(A, "_cboe", lambda s: pd.Series({BUCO: 17.35}))
    assert A.yahoo_intero("^VIX", adesso=ADESSO)["Close"][BUCO] == 17.35


def test_barre_da_json():
    b = A.barre_da_json({"bars": [{"t": "2026-12-22T05:00:00Z", "o": 1, "h": 2, "l": 0.5, "c": 1.5}]})
    assert list(b.index) == [BUCO] and b["Close"][BUCO] == 1.5 and A.barre_da_json({"bars": None}).empty
