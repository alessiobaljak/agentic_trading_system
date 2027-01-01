"""Nessun lettore comune lascia passare un dato del 2025 in poi (1° gennaio 2027). Dove i dati non ci sono (GitHub) si controlla solo il rifiuto."""
import numpy as np
import pytest

from research.src import lettori as le
from research.src import vault

CI_SONO = le.NUOVI.exists()
con_i_dati = pytest.mark.skipif(not CI_SONO, reason="i dati della ricerca non sono su questa macchina")


def test_il_periodo_chiuso_si_rifiuta():
    with pytest.raises(vault.PeriodoChiuso):
        le.minuti("BTCUSDT", "2025-01")
    lungo = {"t0": vault.GIORNO_FINE - 1, "close": np.ones((5, 1)), "simboli": ["BTCUSDT"]}
    for f in (le.premio_orario, le.volume_a_pronti, le.posizioni):
        with pytest.raises(vault.PeriodoChiuso):
            f(lungo)


@con_i_dati
def test_prezzi_e_funding_finiscono_con_il_2024():
    f = le.funding("ETHUSDT")
    assert len(f) > 4000 and f["ts"].max() < le.MS_FINE and f["ts"].max() > le.MS_FINE - 2 * 86_400_000
    c = le.cinque_minuti("BTCUSDT")
    assert len(c) > 100_000 and c.index.max() < le.MS_FINE // 300_000 and c.index.is_unique
    g, x = le.minuti("ETHUSDT", "2021-06")
    assert x.shape[1:] == (1440, 4) and len(g) == x.shape[0]
    assert le.ore("ETHUSDT").index.max() < vault.ORA_FINE


@con_i_dati
def test_la_parte_vecchia_di_una_moneta_rilanciata_ha_solo_i_suoi_giorni():
    pan = le.giornaliere()
    vecchie = [s for s in pan["simboli"] if s.startswith(("BNXUSDT_prima", "TLMUSDT_prima"))]
    assert len(vecchie) == 2
    for s in vecchie:
        from research.programma6 import seconda as sc
        base, _, al = sc.simbolo_base(s)
        nuovo, vecchio = le.funding(base, pan.get("rilanci")), le.funding(s, pan.get("rilanci"))
        assert nuovo["ts"].min() >= al * 86_400_000 and (not len(vecchio) or vecchio["ts"].max() < al * 86_400_000)


@con_i_dati
def test_i_dati_nuovi_finiscono_con_il_2024():
    for t in ("quotazione", "rimozione", "monitoraggio"):
        a = le.annunci(t)
        assert a and max(x[0] for x in a) < le.MS_FINE
    testi = le.testi_annunci()
    assert len(testi) > 2_500 and max(x["ms"] for x in testi) < le.MS_FINE
    s, t = le.saldi_ethereum(), le.tassi_ethereum()
    assert s.index.max() == t.index.max() == "2024-12-31" and len(s) > 2_000 and s["USDT"].iloc[-1] > 1e9
    m = le.coinmetrics("valore_al_costo", "btc")
    assert m.index.max() == "2024-12-31" and m.index.min() == "2018-01-01"
    nomi = [c for c in le.contratti_trimestrali() if c.startswith("BTCUSDT_")]
    d = le.trimestrali(nomi[0])
    assert len(nomi) >= 12 and len(d) > 500 and d["ts"].max() < le.MS_FINE


@con_i_dati
def test_i_pronti_vecchi_non_danno_massimi_finti():
    p = le.pronti_2018_2020()
    assert not {"high", "low"} & set(p) and p["close"].shape[1] == len(p["simboli"]) > 250
