"""Nessun lettore comune lascia passare un dato del 2025 in poi (1° gennaio 2027). Dove i dati non ci sono (GitHub) si controlla solo il rifiuto."""
import numpy as np
import pandas as pd
import pytest

from research.src import lettori as le
from research.src import vault

CI_SONO = le.NUOVI.exists()


@pytest.fixture(autouse=True)
def sempre_chiuso():
    yield
    le.chiudi()


con_i_dati = pytest.mark.skipif(not CI_SONO, reason="i dati della ricerca non sono su questa macchina")


def test_il_periodo_chiuso_si_rifiuta():
    with pytest.raises(vault.PeriodoChiuso):
        le.minuti("BTCUSDT", "2025-01")
    lungo = {"t0": vault.GIORNO_FINE - 1, "close": np.ones((5, 1)), "simboli": ["BTCUSDT"]}
    for f in (le.premio_orario, le.volume_a_pronti, le.premio_completo, le.pronti_completi, le.posizioni):
        with pytest.raises(vault.PeriodoChiuso):
            f(lungo)
    with pytest.raises(vault.PeriodoChiuso):
        le.apri(999_999)                                                                   # nessuna apertura scritta: resta tutto chiuso
    assert le._aperta is None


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
def test_ogni_colonna_ha_solo_i_suoi_giorni():
    """Le monete rilanciate: due colonne, due monete. Anche quelle rilanciate dal 2025 (fino al 2024 la colonna `_prima_del_…` è la moneta normale)."""
    pan = le.giornaliere()
    g = lambda s: (pd.Timestamp(s) - pd.Timestamp("1970-01-01")).days  # noqa: E731
    for base, rilancio in (("BNXUSDT", "2023-02-22"), ("TLMUSDT", "2023-03-29")):
        vecchia = f"{base}_prima_del_{rilancio}"
        assert {base, vecchia} <= set(pan["simboli"])
        for f, scala in ((lambda n: le.ore(n).index, 24), (lambda n: le.funding(n)["ts"], 86_400_000)):
            assert f(base).min() >= g(rilancio) * scala and f(vecchia).max() < g(rilancio) * scala
    v, k = le.volume_a_pronti(pan), {n: j for j, n in enumerate(pan["simboli"])}
    assert np.isfinite(v[:, k["LITUSDT"]]).sum() > 1_000 and not [n for n in k if "2025" in n or "2026" in n]
    assert set(pan["rilanci"]) == {"BNXUSDT", "TLMUSDT"} and not [x for x in pan["non_monete"].values() if str(x) >= "2025"]
    assert len(pan["simboli"]) == pan["close"].shape[1] == 392
    assert le.minuti("LITUSDT", "2022-06") is not None
    assert le.ore("LITUSDT").equals(le.ore("LITUSDT_prima_del_2025-12-23"))


@con_i_dati
def test_i_buchi_sono_riempiti_con_i_dati_veri():
    pan = le.giornaliere()
    k, t0 = {n: j for j, n in enumerate(pan["simboli"])}, pan["t0"]
    bnx = pan["close"][:, k["BNXUSDT_prima_del_2023-02-22"]]
    fine = np.flatnonzero(np.isfinite(bnx))[-1]
    assert bnx[fine] == pytest.approx(119.93) and fine + t0 == 19399                       # 11 febbraio 2023, non 31 gennaio a 85,59
    vivi, conta = pan["quote_volume"] > 0, 0
    for n, j in k.items():                                                                 # nessun giorno con scambi ha funding zero senza che si veda
        g = np.flatnonzero(vivi[:, j])
        try:
            d = le.funding(n)
        except le.DatoMancante:
            d = pd.DataFrame({"ts": []})
        senza = g[1:-1][~np.isin(g[1:-1] + t0, np.unique((d["ts"].to_numpy(np.int64) // 60_000 - 1) // 1440))]
        conta += len(senza)
        assert pan["funding_stimato"][senza, j].all(), n
        vuoti = np.flatnonzero(~np.isfinite(pan["close"][g[0]:g[-1], j]))
        assert not len(vuoti) or n == "ICPUSDT", n                                         # ferma davvero dall'11 giugno al 26 settembre 2022
    assert conta <= 5
    assert pan["funding"][19358 - t0, k["BNXUSDT_prima_del_2023-02-22"]] != 0              # gennaio 2023: era zero e non segnato
    for n in ("BSVUSDT", "ETHUSDT", "ANCUSDT", "BNXUSDT_prima_del_2023-02-22"):             # le ore coprono ogni giornaliera, con la stessa chiusura
        o, j = le.ore(n)["close"].dropna(), k[n]
        giorni = np.flatnonzero(np.isfinite(pan["close"][:, j]) & (pan["quote_volume"][:, j] > 0))[1:-1]
        ultima = o.groupby(o.index // 24).agg(["size", "last"])
        x = ultima.reindex(giorni + t0)
        assert (x["size"] == 24).mean() > 0.995, n
        assert np.nanmax(np.abs(x["last"].to_numpy() / pan["close"][giorni, j] - 1)) < 1e-6, n


@con_i_dati
def test_il_funding_del_pannello_e_la_somma_dei_regolamenti_senza_il_primo_gennaio():
    pan = le.giornaliere()
    for n in ("BTCUSDT", "ICPUSDT", "SOLUSDT"):
        d, j = le.funding(n), pan["simboli"].index(n)
        somma = d.groupby((d["ts"] // 60_000 - 1) // 1440)["tasso"].sum()
        mio = pan["funding"][:, j]
        for g in (somma.index[5], somma.index[len(somma) // 2], vault.GIORNO_FINE):
            assert mio[g - pan["t0"]] == pytest.approx(somma[g], abs=1e-12), (n, g)
    assert pan["funding"][-1, pan["simboli"].index("BTCUSDT")] == pytest.approx(0.0002, abs=5e-5)
    morti = ~(pan["quote_volume"][-1] > 0)
    assert np.nansum(np.abs(pan["funding"][-1, morti])) == 0


@con_i_dati
def test_nessuno_paga_il_funding_dopo_la_fine_del_contratto():
    pan = le.giornaliere()
    for n in ("BNXUSDT_prima_del_2023-02-22", "XEMUSDT", "FTTUSDT", "SRMUSDT"):
        o, d = le.ore(n), le.funding(n)
        viva = o.index[(o["high"] > o["low"]).to_numpy()][-1]
        assert d["ts"].max() <= (viva + 1) * 3_600_000 + 60_000, n
        j = pan["simboli"].index(n)
        ultimo = np.flatnonzero(pan["quote_volume"][:, j] > 0)[-1]
        somma = d.loc[(d["ts"] // 60_000 - 1) // 1440 == ultimo + pan["t0"], "tasso"].sum()
        assert pan["funding"][ultimo, j] == pytest.approx(somma, abs=1e-12), n


@con_i_dati
def test_una_prova_aperta_legge_lo_stesso_2021_2024_e_poi_il_resto():
    """Lo stesso programma, con una riga sola in più: `le.apri(numero)`."""
    prima, btc, eth = le.giornaliere(), le.funding("BTCUSDT"), le.ore("ETHUSDT")
    le.apri(348)                                                                           # aperta il 1° gennaio 2027
    dopo = le.giornaliere()
    T = prima["close"].shape[0]
    assert dopo["close"].shape[0] > T + 600 and dopo["t0"] == prima["t0"]
    for n in ("BTCUSDT", "SOLUSDT", "BNXUSDT_prima_del_2023-02-22"):
        a, b = prima["simboli"].index(n), dopo["simboli"].index(n)
        assert np.array_equal(prima["close"][:, a], dopo["close"][:T, b], equal_nan=True)
        assert np.allclose(prima["funding"][:-1, a], dopo["funding"][:T - 1, b], equal_nan=True)
    f, o = le.funding("BTCUSDT"), le.ore("ETHUSDT")
    assert f["ts"].max() > le.MS_FINE and f[f["ts"] < le.MS_FINE].reset_index(drop=True).equals(btc)
    assert o.index.max() > vault.ORA_FINE and o[o.index < vault.ORA_FINE].equals(eth)
    assert set(le.contratti_trimestrali()) >= {"BTCUSDT_250328"} and le.trimestrali("BTCUSDT_250328")["ts"].max() > le.MS_FINE
    le.chiudi()
    assert le.giornaliere()["close"].shape[0] == T


@con_i_dati
def test_quello_che_manca_si_dice():
    for f in (le.ore, le.funding, le.cinque_minuti, le.trimestrali_deribit):
        with pytest.raises(le.DatoMancante):
            f("NONESISTE")
    with pytest.raises(le.DatoMancante):
        le.trimestrali("BTCUSD_230331")                                                    # in moneta: vuole mercato="cm"
    with pytest.raises(le.DatoMancante):
        le.coinmetrics("valore_al_costo", "nonesiste")


@con_i_dati
def test_i_dati_nuovi_finiscono_con_il_2024():
    for t in ("quotazione", "rimozione", "monitoraggio"):
        a = le.annunci(t)
        assert a and max(x[0] for x in a) < le.MS_FINE and all(len(x[1]) > 10 and not x[1].isdigit() for x in a)
    testi = le.testi_annunci()
    assert len(testi) > 2_500 and max(x["ms"] for x in testi) < le.MS_FINE
    s, t = le.saldi_ethereum(), le.tassi_ethereum()
    assert s.index.max() == t.index.max() == "2024-12-31" and len(s) > 2_000 and s["USDT"].iloc[-1] > 1e9
    m = le.coinmetrics("valore_al_costo", "btc")
    assert m.index.max() == "2024-12-31" and m.index.min() == "2018-01-01"
    nomi = [c for c in le.contratti_trimestrali() if c.startswith("BTCUSDT_")]
    d = le.trimestrali(nomi[0])
    assert len(nomi) >= 12 and len(d) > 500 and d["ts"].max() < le.MS_FINE
    d = le.trimestrali("BTCUSDT_230929")
    assert pd.Timestamp(d["ts"].max(), unit="ms") == pd.Timestamp("2023-09-29 07:00")        # scade alle 08:00
    assert 0.0 < t["compound_v2|USDC"].median() < 0.2 and [x["ms"] for x in testi] == sorted(x["ms"] for x in testi)
    assert le.trimestrali_deribit("BTC-10DEC21")["ts"].max() < pd.Timestamp("2021-12-10 08:00").value // 10 ** 6


@con_i_dati
def test_i_pronti_vecchi_non_danno_massimi_finti():
    p = le.pronti_2018_2020()
    assert not {"high", "low"} & set(p) and p["close"].shape[1] == len(p["simboli"]) > 250


@con_i_dati
def test_premio_e_pronti_completi(monkeypatch):
    """Di tutti i contratti, uguali a quelli di casa dove c'erano; e se manca un file che nell'archivio esiste ci si ferma (prova 383, 2 gennaio 2027)."""
    pan = le.giornaliere()
    k = [pan["simboli"].index(n) for n in ("BTCUSDT", "BNXUSDT_prima_del_2023-02-22", "BNXUSDT", "1000PEPEUSDT", "NEIROUSDT")]
    pan = {a: (v[:, k] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for a, v in pan.items()}
    pan["simboli"] = [pan["simboli"][j] for j in k]
    for casa, completo in ((le.premio_orario, le.premio_completo), (le.volume_a_pronti, le.pronti_completi)):
        v, c = casa(pan), completo(pan)
        e = np.isfinite(v)
        assert c.shape == v.shape and c.dtype == v.dtype and (c[e] == v[e]).all()
        assert not e[:, 4].any() and np.isfinite(c[:, 4]).any()                            # NEIRO: in casa mancava
    finto = {**le._archivio_premio_pronti(), "BTCUSDT": {"premio_mesi": ["2020-13", "2024-02-30"], "spot": [], "nome_spot": "BTCUSDT"}}
    monkeypatch.setattr(le, "_archivio_premio_pronti", lambda: finto)
    with pytest.raises(le.DatiIncompleti, match="BTCUSDT"):
        le.premio_completo(pan)
