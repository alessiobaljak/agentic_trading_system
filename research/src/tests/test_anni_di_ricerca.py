"""Chi cerca nei dati non legge gli anni di giudizio (`REGOLE_COMUNI.md` sezione 4, 2 gennaio 2027)."""
import inspect

import numpy as np
import pytest

from research.src import anni_di_ricerca as ar, lettori as le, vault

pytestmark = pytest.mark.skipif(not (vault.RADICE / "research" / "data").exists(), reason="senza i dati della ricerca")


def test_il_pannello_finisce_con_il_2022_ed_e_lo_stesso_di_sempre():
    p, intero = ar.giornaliere(), le.giornaliere()
    n = p["close"].shape[0]
    assert int(p["t0"]) + n - 1 == ar.GIORNO_FINE and len(p["simboli"]) == len(set(p["simboli"]))
    assert not any(x in str(v) for v in (p["simboli"], p["rilanci"], p["non_monete"], p["fine_sviluppo"]) for x in ("2023-", "2024-"))
    j, k = p["simboli"].index("BTCUSDT"), intero["simboli"].index("BTCUSDT")
    for c in ("close", "funding", "quote_volume"):
        np.testing.assert_array_equal(p[c][:, j], intero[c][:n, k])
    assert (np.isfinite(p["close"]) & (p["quote_volume"] > 0)).any(0).all()          # nessuna moneta nata dopo


@pytest.mark.parametrize("moneta", ["BTCUSDT", "BNXUSDT"])      # BNX è stata rilanciata nel febbraio 2023: il nome non lo deve dire
def test_ore_e_funding_si_fermano(moneta):
    assert ar.ore(moneta).index.max() == (ar.GIORNO_FINE + 1) * 24 - 1
    assert ar.funding(moneta)["ts"].max() < ar.MS_FINE


def test_gli_anni_di_giudizio_si_rifiutano():
    with pytest.raises(ar.AnniDiGiudizio):
        ar.minuti("BTCUSDT", "2023-01")
    with pytest.raises(ar.AnniDiGiudizio):
        ar.posizioni(le.giornaliere())
    assert all(x["ms"] < ar.MS_FINE for x in ar.testi_annunci()) and max(x[0] for x in ar.annunci("quotazione")) < ar.MS_FINE
    for d in (ar.saldi_ethereum(), ar.tassi_ethereum(), ar.coinmetrics("valore_al_costo", "btc")):
        assert str(d.index[-1])[:10] <= ar.FINE


def test_ogni_lettore_ha_la_sua_versione_tagliata():
    """Un lettore nuovo senza versione tagliata porterebbe chi cerca a usare quello intero."""
    pubbliche = {n for n, x in vars(le).items() if inspect.isfunction(x) and x.__module__ == le.__name__ and not n.startswith("_")}
    assert pubbliche - {"apri", "chiudi", "contratti_coinmetrics", "contratti_trimestrali", "trimestrali_deribit"} <= set(vars(ar))
