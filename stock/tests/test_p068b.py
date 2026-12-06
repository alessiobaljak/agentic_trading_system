"""La prova 68b (la strategia del video su MS) senza rete: i numeri del video calcolati a mano su poche operazioni, il conto operazione per
operazione uguale a quello della prova 68, la perdita massima dentro le operazioni, i tagli dei periodi e i loro controlli, i due VWAP,
la leva che servirebbe, lo scarto di MS, le sedute chiuse, i contanti dei giorni nuovi, il tenere dall'apertura, i minuti scaricati del
periodo del video, le fermate e il programma intero su dati finti (niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
import shutil
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca, archivio
from stock.prove import p001, p027, p068, p068b
from stock.prove.p035 import sr
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

NY = "America/New_York"
PB = 1e-4
TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2026-12-31")])
COSTI_IB = Costi(mezzo_scarto=PB, slittamento=0.5 * PB, **p068.IB_FISSO)


def ns(giorno, h, m):
    return pd.Timestamp(datetime.combine(giorno, time(h, m)), tz=NY).as_unit("ns").value


def ops_di(righe):
    """Operazioni scritte a mano: (giorno, verso, p_in, p_out, minuti[, t_in, t_out]), nelle colonne di `p068.operazioni`."""
    out = []
    for r in righe:
        g, verso, a, b, m = r[:5]
        t_in, t_out = r[5:7] if len(r) > 5 else (ns(g, 10, 0), ns(g, 10, 0) + int(m * 6e10))
        out.append((g, verso, t_in, a, t_out, b, p068.MOTIVI[0], False, p068.FASCE[1], m))
    return pd.DataFrame(out, columns=p068.COLONNE_OP)


def candele_di(giorno, c, v=None):
    """Candele scritte a mano di un giorno (la candela i dalle 9:30 + 3i minuti), con apertura, massimo e minimo uguali alla chiusura."""
    n = len(c)
    c = np.asarray(c, float)
    k = np.arange(n, dtype=np.int64)
    ap = np.full(n, ns(giorno, 9, 30), dtype=np.int64)
    ch = np.full(n, ns(giorno, 16, 0), dtype=np.int64)
    t = ap + (k + 1) * 180 * 10**9
    return p068.Candele(np.array([giorno] * n, dtype="datetime64[D]"), k, c.copy(), c.copy(), c.copy(), c,
                        np.asarray(v if v is not None else np.ones(n), float), t, c.copy(), ap, ch)


# --- i numeri del video ------------------------------------------------------------------------------------------------------------------
def test_le_statistiche_del_video_a_mano_su_tre_operazioni():
    d0, d1, d2 = date(2025, 1, 31), date(2025, 2, 3), date(2025, 3, 3)
    ops = ops_di([(d1, 1, 100.0, 110.0, 30.0), (d1, -1, 110.0, 115.0, 30.0), (d2, 1, 500.0, 490.0, 60.0)])
    k = p068b.conto_operazioni(ops, [d1, d2], d0, Costi(), 10_000.0)
    v1 = 10_000 + 98 * 10.0                                   # 98 azioni a 100: +10 dollari ciascuna
    q2 = 0.98 * v1 / 110
    v2 = v1 - q2 * 5                                          # vendute a 110, ricomprate a 115
    q3 = 0.98 * v2 / 500
    v3 = v2 - q3 * 10
    assert k["valori"][d1] == pytest.approx(v2) and k["valori"][d2] == pytest.approx(v3)
    st = p068b.statistiche(k, 10_000.0)
    perdite = q2 * 5 + q3 * 10
    assert st["guadagno"] == pytest.approx(v3 / 10_000 - 1) and st["netto"] == pytest.approx(v3 - 10_000)
    assert st["operazioni"] == 3 and st["vincenti"] == pytest.approx(1 / 3)
    assert st["pf"] == pytest.approx(980 / perdite)
    assert st["vincita_media"] == pytest.approx(980) and st["perdita_media"] == pytest.approx(perdite / 2)
    assert st["commissioni"] == 0 and st["scarto"] == 0
    assert st["perdita_chiuse"] == pytest.approx(v3 / v1 - 1) and st["perdita"] == pytest.approx(v3 / v1 - 1)   # senza candele
    r = np.array([v2 / 10_000 - 1, v3 / v2 - 1])              # febbraio e marzo
    assert st["sharpe_tv"] == pytest.approx((r.mean() - 0.02 / 12) / r.std(ddof=1))
    assert st["sharpe"] == pytest.approx(r.mean() / r.std(ddof=1) * math.sqrt(252))
    assert list(k["operazioni"]["r"]) == pytest.approx([980 / 10_000, -q2 * 5 / v1, -q3 * 10 / v2])
    # con i costi di Interactive Brokers: ogni ordine sotto 200 azioni paga il minimo di 1 dollaro
    kc = p068b.conto_operazioni(ops, [d1, d2], d0, COSTI_IB, 10_000.0)
    stc = p068b.statistiche(kc, 10_000.0)
    assert stc["commissioni"] == pytest.approx(6.0)
    scambiato = (kc["operazioni"]["azioni"] * (kc["operazioni"]["p_in"] + kc["operazioni"]["p_out"])).sum()
    assert stc["scarto"] == pytest.approx(scambiato * 1.5 * PB)
    assert stc["netto"] == pytest.approx(kc["operazioni"]["netto"].sum())
    assert kc["soldi"]["commissioni"] == pytest.approx(6.0)


def test_il_conto_operazione_per_operazione_e_quello_della_prova_68():
    d0 = date(2016, 2, 26)
    giorni = [date(2016, 2, 29), date(2016, 3, 1), date(2016, 3, 2), date(2016, 3, 3)]
    ops = ops_di([(giorni[0], 1, 100.0, 101.0, 60.0), (giorni[0], -1, 101.0, 100.5, 20.0), (giorni[2], -1, 300.0, 297.0, 30.0),
                  (giorni[2], 1, 297.0, 300.0, 30.0), (giorni[3], 1, 12.0, 11.9, 5.0)])
    for c in (COSTI_IB, COSTI_IB.raddoppiati(), Costi()):
        mio = p068b.conto_operazioni(ops, giorni, d0, c, p068.CAPITALE)
        loro = p068.conto(giorni, d0, lambda d: ("MS",), 1, {"MS": p068.per_giorno(ops)}, {"MS": c})
        assert np.allclose(mio["valori"].to_numpy(), loro["valori"].to_numpy(), rtol=0, atol=1e-9)
        assert np.allclose(mio["rendimenti"].to_numpy(), loro["rendimenti"].to_numpy(), rtol=0, atol=1e-15)
        assert mio["fuori"] == pytest.approx(loro["fuori"])
        assert mio["soldi"] == pytest.approx(loro["soldi"])
    assert mio["fuori"][giorni[0]] == pytest.approx(1 - 80 / (1440 * 3))         # dal venerdì: tre giorni di calendario


def test_la_perdita_massima_dentro_le_operazioni():
    g = date(2025, 3, 3)
    cd = candele_di(g, [100.0, 100.0, 95.0, 90.0, 104.0])
    t_in, t_out = int(cd.t_esec[0]), int(cd.t_esec[3])          # dentro dopo la prima candela, fuori dopo la quarta
    ops = ops_di([(g, 1, 100.0, 104.0, 9.0, t_in, t_out)])
    k = p068b.conto_operazioni(ops, [g], date(2025, 2, 28), Costi(), 10_000.0, cd)
    # le chiusure delle candele 1, 2 e 3 con la posizione aperta: 100, 95, 90 (98 azioni), poi l'uscita a 104
    assert list(k["curva"]) == pytest.approx([10_000, 10_000, 10_000 - 490, 10_000 - 980, 10_000 + 392])
    st = p068b.statistiche(k, 10_000.0)
    assert st["perdita"] == pytest.approx(-0.098) and st["perdita_chiuse"] == 0.0 and st["vincenti"] == 1.0
    assert math.isinf(st["pf"]) and math.isnan(st["perdita_media"])
    assert p068b.perdita_massima([]) != p068b.perdita_massima([])          # nan
    vuoto = p068b.statistiche(p068b.conto_operazioni(ops.iloc[:0], [g], date(2025, 2, 28), Costi(), 10_000.0, cd), 10_000.0)
    assert vuoto["operazioni"] == 0 and vuoto["guadagno"] == 0 and math.isnan(vuoto["vincenti"]) and math.isnan(vuoto["pf"])


def test_lo_sharpe_alla_tradingview_sui_mesi():
    v = pd.Series([100.0, 101.0, 102.0, 99.0, 103.0],
                  index=[date(2024, 12, 31), date(2025, 1, 2), date(2025, 1, 31), date(2025, 2, 28), date(2025, 3, 3)])
    r = np.array([102 / 100 - 1, 99 / 102 - 1, 103 / 99 - 1])     # il 31 dicembre è solo il capitale: niente mese di dicembre
    assert p068b.sharpe_tradingview(v) == pytest.approx((r.mean() - 0.02 / 12) / r.std(ddof=1))
    assert math.isnan(p068b.sharpe_tradingview(v.iloc[:3]))       # un mese solo


def test_lo_sharpe_alla_tradingview_dopo_un_conto_chiuso():
    v = pd.Series([100.0, 90.0, 0.0, 0.0, 0.0],
                  index=[date(2024, 12, 31), date(2025, 1, 31), date(2025, 2, 28), date(2025, 3, 31), date(2025, 4, 30)])
    r = np.array([-0.1, -1.0, 0.0, 0.0])                        # dopo il conto chiuso: 0, non 0/0
    assert p068b.sharpe_tradingview(v) == pytest.approx((r.mean() - 0.02 / 12) / r.std(ddof=1))


# --- il conto che arriva a zero ----------------------------------------------------------------------------------------------------------
def test_il_conto_che_arriva_a_zero_si_chiude():
    d0 = date(2016, 2, 26)
    giorni = [date(2016, 2, 29), date(2016, 3, 1), date(2016, 3, 2), date(2016, 3, 3)]
    # il 1° marzo una vendita allo scoperto da 100 a 202 perde il 99,96% del conto prima dei costi: con i costi va sotto zero, senza no
    ops = ops_di([(giorni[0], 1, 100.0, 101.0, 60.0), (giorni[1], -1, 100.0, 202.0, 30.0), (giorni[2], 1, 50.0, 55.0, 30.0),
                  (giorni[3], -1, 20.0, 19.0, 30.0)])
    per = {"MS": p068.per_giorno(ops)}
    grezzi = {n: p068.conto(giorni, d0, lambda d: ("MS",), 1, per, {"MS": c}) for n, c in (("costi", COSTI_IB), ("senza", Costi()))}
    assert grezzi["costi"]["valori"][giorni[1]] < 0 < grezzi["senza"]["valori"][giorni[1]]
    # il difetto di `p068.conto` (che resta com'è): dal giorno dopo i rendimenti con i costi sono quelli senza costi, e un giorno < −100%
    assert np.allclose(grezzi["costi"]["rendimenti"].iloc[2:].to_numpy(), grezzi["senza"]["rendimenti"].iloc[2:].to_numpy(),
                       rtol=0, atol=1e-12)
    assert grezzi["costi"]["rendimenti"][giorni[1]] < -1
    chiuso = p068b.chiudi_a_zero(grezzi["costi"])
    assert chiuso["chiuso"] == giorni[1] and p068b.chiudi_a_zero(grezzi["senza"])["chiuso"] is None
    assert list(chiuso["rendimenti"]) == pytest.approx([grezzi["costi"]["rendimenti"][giorni[0]], -1.0, 0.0, 0.0])
    assert list(chiuso["valori"].iloc[2:]) == [0.0, 0.0, 0.0] and chiuso["fuori"][giorni[3]] == 1.0
    # il conto operazione per operazione si chiude lo stesso giorno, con gli stessi numeri: l'operazione perde tutto il conto, non di più
    mio = p068b.conto_operazioni(ops, giorni, d0, COSTI_IB, p068.CAPITALE)
    assert mio["chiuso"] == giorni[1]
    assert np.allclose(mio["valori"].to_numpy(), chiuso["valori"].to_numpy(), rtol=0, atol=1e-9)
    assert np.allclose(mio["rendimenti"].to_numpy(), chiuso["rendimenti"].to_numpy(), rtol=0, atol=1e-15)
    assert mio["fuori"] == pytest.approx(chiuso["fuori"]) and mio["soldi"] == pytest.approx(chiuso["soldi"])
    op = mio["operazioni"]
    assert len(op) == 2 and op["dopo"].iloc[-1] == 0.0 and op["r"].iloc[-1] == -1.0 and op["netto"].iloc[-1] == -op["prima"].iloc[-1]
    st = p068b.statistiche(mio, p068.CAPITALE)
    assert st["guadagno"] == -1.0 and st["perdita"] == -1.0 and st["perdita_chiuse"] == -1.0 and np.isfinite(st["sharpe_tv"])
    g, go, _ = p068b.contanti_del_periodo(mio["rendimenti"], mio["fuori"], d0, TASSI, "ricerca", mio["chiuso"])
    assert list(g.iloc[1:]) == [-1.0, 0.0, 0.0] and (go.iloc[2:] < 0).all()        # niente contanti su un conto chiuso
    # il conto della prova (con i contanti al tasso): chiuso con i costi e i costi doppi, non senza costi
    k3 = p068b.conto_tre(ops, giorni, d0, COSTI_IB, TASSI)
    for nome in ("costi", "costi doppi"):
        assert list(k3["g"][nome].iloc[1:]) == [-1.0, 0.0, 0.0] and list(k3["zero"][nome].iloc[1:]) == [-1.0, 0.0, 0.0]
    assert k3["out"]["senza costi"]["chiuso"] is None and (k3["g"]["senza costi"] > k3["zero"]["senza costi"]).all()
    assert p068b.azzerati(k3["out"]) == {"costi": giorni[1], "costi doppi": giorni[1]}


def test_con_i_costi_doppi_a_zero_la_condizione_3_non_passa():
    val = pd.Series([100.0, 50.0, 0.0], index=[date(2016, 1, 29), date(2016, 2, 1), date(2016, 2, 2)])

    def parte(doppi):
        return {"out": {"costi": {"valori": val.clip(lower=1.0)}, "costi doppi": {"valori": doppi}},
                "e": {"condizioni": [True] * 4, "passa": True}, "mi": {"condizioni": [True] * 8, "entra": True}}
    parti = {"chiusa": parte(val), "aperta": parte(val.clip(lower=1.0))}
    p068b.chiusi_nell_esame(parti)
    assert parti["chiusa"]["e"]["condizioni"] == [True, True, False, True] and not parti["chiusa"]["e"]["passa"]
    assert parti["chiusa"]["mi"]["condizioni"] == [True, False, *[True] * 6] and not parti["chiusa"]["mi"]["entra"]
    assert parti["aperta"]["e"]["passa"] and parti["aperta"]["mi"]["entra"] and all(parti["aperta"]["e"]["condizioni"])


# --- la leva -----------------------------------------------------------------------------------------------------------------------------
def test_la_leva_che_servirebbe():
    x = p068b.leva_necessaria([0.1, 0.1])                       # senza perdite: (1 + 0,1 L)² = 3,001
    assert x["leva"] == pytest.approx((math.sqrt(3.001) - 1) / 0.1) and math.isinf(x["massimo"])
    assert x["senza"] == pytest.approx(0.21) and x["lineare"] == pytest.approx(2.001 / 0.21)
    y = p068b.leva_necessaria([0.1, -0.05])                     # il massimo con L = 5: 1,5 × 0,75 − 1 = +12,5%
    assert math.isnan(y["leva"]) and y["leva_massimo"] == pytest.approx(5.0) and y["massimo"] == pytest.approx(0.125)
    z = p068b.leva_necessaria([0.2, -0.05, 0.3, -0.1, 0.25])
    assert np.prod(1 + z["leva"] * np.array([0.2, -0.05, 0.3, -0.1, 0.25])) - 1 == pytest.approx(2.001)
    assert z["leva"] < z["leva_massimo"]
    w = p068b.leva_necessaria([0.01, -0.02])                    # senza leva si perde: nessuna leva aiuta
    assert math.isnan(w["leva"]) and w["leva_massimo"] == 0.0 and w["massimo"] == 0.0 and math.isnan(w["lineare"])
    assert math.isnan(p068b.leva_necessaria([])["leva"])


# --- i tagli -----------------------------------------------------------------------------------------------------------------------------
def test_i_tagli_dei_periodi():
    assert p068b.vietato(date(2025, 1, 1)) and p068b.vietato(date(2026, 2, 28)) and p068b.vietato(date(2026, 9, 30))
    assert not any(p068b.vietato(d) for d in (date(2024, 12, 31), date(2025, 1, 2), date(2026, 2, 27), date(2026, 10, 1)))
    t = pd.date_range("2026-02-26 14:30", "2026-03-02 21:00", freq="30min", tz="UTC")
    m = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}, index=t.rename("t"))
    x = p068b.taglia_ny(m, date(2026, 2, 26), p068b.VIDEO_AL)
    giorni = pd.DatetimeIndex(x.index).tz_convert(NY).date
    assert max(giorni) == date(2026, 2, 27) and min(giorni) == date(2026, 2, 26)
    assert pd.Timestamp("2026-02-28 00:30", tz="UTC") in x.index           # le 19:30 di New York del 27 febbraio: il giorno di New York
    assert pd.Timestamp("2026-02-28 05:00", tz="UTC") not in x.index
    giorno = pd.DataFrame({"close": [1.0, 2.0, 3.0]}, index=pd.DatetimeIndex(
        ["2024-12-31 05:00", "2025-01-02 05:00", "2026-03-02 05:00"], tz="UTC").rename("t"))
    assert list(p068b.taglia_ny(giorno, p068b.VIDEO_DAL, p068b.VIDEO_AL)["close"]) == [2.0]
    az = pd.DataFrame({"data": [date(2025, 5, 1), date(2026, 4, 1)], "tipo": "dividendo", "rapporto": 1.0, "importo": 1.0})
    assert list(p068b.taglia_azioni(az, p068b.VIDEO_DAL, p068b.VIDEO_AL)["data"]) == [date(2025, 5, 1)]
    cal = pd.DataFrame({"apertura": 0, "chiusura": 0}, index=pd.Index([date(2026, 2, 27), date(2026, 3, 2), date(2025, 1, 2)]))
    assert list(p068b.taglia_calendario(cal, p068b.VIDEO_DAL, p068b.VIDEO_AL).index) == [date(2025, 1, 2), date(2026, 2, 27)]
    p068b.controlla_date([date(2025, 1, 2), np.datetime64("2026-02-27")], p068b.VIDEO_DAL, p068b.VIDEO_AL, "x")
    with pytest.raises(SystemExit, match="fuori dal 2025-01-02 - 2026-02-27.*2026-03-02"):
        p068b.controlla_date([date(2026, 3, 2)], p068b.VIDEO_DAL, p068b.VIDEO_AL, "x")
    with pytest.raises(SystemExit, match="periodo chiuso che non si guarda.*2026-05-04"):          # dentro il dal-al, ma vietato
        p068b.controlla_date([date(2026, 5, 4)], p068b.VIDEO_DAL, date(2026, 12, 31), "x")
    assert not {*p068b.TIPI_GIORNO.values(), *p068b.TIPI_AZIONI.values(), *p068b.TIPI_MINUTI.values()} & p068b.TIPI_VIETATI
    assert all(t.startswith("azioni") for t in p068b.TIPI_AZIONI.values())                       # l'archivio le legge come azioni


# --- i due VWAP --------------------------------------------------------------------------------------------------------------------------
def test_i_due_vwap():
    g1, g2 = date(2025, 3, 3), date(2025, 3, 4)
    cd = p068.Candele(np.array([g1, g1, g2], dtype="datetime64[D]"), np.array([0, 1, 0]), np.array([10.0, 11.0, 20.0]),
                      np.array([12.0, 13.0, 22.0]), np.array([9.0, 10.0, 19.0]), np.array([11.0, 12.0, 21.0]), np.array([100.0, 300.0, 50.0]),
                      np.zeros(3, dtype=np.int64), np.zeros(3), np.zeros(3, dtype=np.int64), np.zeros(3, dtype=np.int64))
    p068.con_indicatori(cd)
    o4 = [(10 + 12 + 9 + 11) / 4, (13 + 10 + 12 + 11) / 4]
    assert cd.vwap[1] == pytest.approx((o4[0] * 100 + o4[1] * 300) / 400) and cd.vwap[2] == pytest.approx((20 + 22 + 19 + 21) / 4)
    h3 = [(12 + 9 + 11) / 3, (13 + 10 + 12) / 3]
    w = p068b.vwap_hlc3(cd)
    assert w[0] == pytest.approx(h3[0]) and w[1] == pytest.approx((h3[0] * 100 + h3[1] * 300) / 400)
    assert w[2] == pytest.approx((22 + 19 + 21) / 3)                                     # riparte ogni giorno
    x = p068b.con_vwap(cd, "hlc3")
    assert np.allclose(x.vwap, w) and np.allclose(cd.vwap[1], (o4[0] * 100 + o4[1] * 300) / 400) and x.ema is cd.ema
    assert p068b.con_vwap(cd, "ohlc4") is cd


# --- lo scarto, le sedute chiuse, i contanti, il tenere ---------------------------------------------------------------------------------
def test_lo_scarto_di_ms():
    assert p068b.mezzo_scarto_ms([], {"MS": 2.0 * PB})[0] == pytest.approx(PB)                      # dalla prova 23, se ci fosse
    m, testo = p068b.mezzo_scarto_ms([PB] * 19 + [3 * PB, np.nan], {"AAPL": PB})
    assert m == pytest.approx(0.5 * PB) and "20 fotografie" in testo
    assert p068b.mezzo_scarto_ms([2 * PB] * 19, {})[0] == p068.MEZZO_SCARTO_NON_MISURATO == PB
    assert "MS" not in p068b.scarti_misurati(p068.ESITO_SCARTI)                                   # le misure della prova 23 non lo hanno


def test_le_sedute_chiuse():
    giorni = [date(2026, 12, 3), date(2026, 12, 4)]
    cal = pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(g, time(9, 30)), tz=NY) for g in giorni],
                        "chiusura": [pd.Timestamp(datetime.combine(g, time(16, 0)), tz=NY) for g in giorni]}, index=pd.Index(giorni))
    assert p068b.sedute_chiuse(cal, datetime(2026, 12, 4, 21, 59, tzinfo=UTC)) == giorni[:1]           # le 16:59 di New York
    assert p068b.sedute_chiuse(cal, datetime(2026, 12, 4, 22, 0, tzinfo=UTC)) == giorni


def test_i_contanti_dei_giorni_nuovi_senza_il_periodo_chiuso():
    tassi = pd.Series([50.0, 2.0, 2.0, 2.0], index=[date(2026, 9, 30), date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 5)])
    g1, g2, g3 = date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 5)
    r = pd.Series([0.0, 0.0, 0.0], index=[g1, g2, g3])
    fuori = {g1: 1.0, g2: 0.5, g3: 1.0}
    g, go, nota = p068b.contanti_del_periodo(r, fuori, date(2026, 9, 30), tassi, "nuovi")
    assert g[g1] == 0.0 and g[g2] == pytest.approx(0.5 * 0.02 / 360) and g[g3] == pytest.approx(0.02 / 360 * 3)    # mai il 50%
    assert go[g1] == 0.0 and go[g3] == pytest.approx(0.0) and "primo giorno senza contanti" in nota
    senza, _, nota2 = p068b.contanti_del_periodo(r, fuori, date(2026, 9, 30), tassi.iloc[:1], "nuovi")
    assert (senza == 0).all() and "nessun DTB3" in nota2
    gv, _, _ = p068b.contanti_del_periodo(r, fuori, date(2026, 9, 30), tassi, "ricerca")            # come la prova 68
    assert np.allclose(gv.to_numpy(), p068.con_i_contanti(r, fuori, date(2026, 9, 30), tassi).to_numpy())
    assert gv[g1] == pytest.approx(0.50 / 360)
    assert p068b.tassi_del_periodo(TASSI, "video").index.max() <= p068b.VIDEO_AL
    assert p068b.tassi_del_periodo(TASSI, "nuovi").index.min() >= p068b.NUOVI_DAL


def test_tenere_dall_apertura_e_le_chiusure_rettificate():
    giorni = [date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 5)]
    barre = pd.DataFrame({"open": [100.0, 103.0, 101.0], "close": [102.0, 101.0, 104.0]},
                         index=pd.DatetimeIndex([p068.mezzanotte_ny(g) for g in giorni]).rename("t"))
    az = pd.DataFrame([{"data": giorni[2], "tipo": "dividendo", "rapporto": 1.0, "importo": 1.0}])
    rett = p068b.chiusure_rettificate(barre, az)
    assert rett[giorni[0]] == pytest.approx(102 * (1 - 1 / 101)) and rett[giorni[2]] == 104
    r = p068b.tenere_dall_apertura(barre, rett, giorni)
    assert list(r.index) == giorni
    assert r[giorni[0]] == pytest.approx(0.02) and r[giorni[2]] == pytest.approx(104 / (101 - 1) - 1)   # il dividendo dentro
    st = p068b.stat_tenere(r, date(2026, 9, 30))
    assert st["guadagno"] == pytest.approx(1.02 * (101 / 102) * 1.04 - 1) and st["netto"] == pytest.approx(10_000 * st["guadagno"])
    assert st["perdita"] == pytest.approx(101 / 102 - 1)


# --- l'archivio dei minuti del periodo del video, le fermate -----------------------------------------------------------------------------
def test_i_minuti_del_video_si_chiedono_solo_nel_periodo(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068b, "aspetta_fuori_dagli_ordini", lambda: None)
    giorni = [date(2026, 2, 26), date(2026, 2, 27), date(2026, 3, 2)]
    cal = pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(g, time(9, 30)), tz=NY) for g in giorni],
                        "chiusura": [pd.Timestamp(datetime.combine(g, time(16, 0)), tz=NY) for g in giorni]}, index=pd.Index(giorni))
    chieste = []

    def barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        chieste.append((simbolo, timeframe, inizio, fine, rettifica))
        t = pd.date_range("2026-02-26 13:00", "2026-03-02 22:00", freq="min", tz="UTC")      # anche fuori seduta e il 2 marzo
        return pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0, "n": 1, "vwap": 1.0}, index=t.rename("t"))
    monkeypatch.setattr(alpaca, "barre", barre)
    m, fonte = p068b.minuti_veri("video", "MS", cal.loc[giorni[:2]], giorni[:2], date(2026, 1, 1), p068b.VIDEO_AL)
    assert chieste == [("MS", "1Min", datetime(2026, 1, 1, 5, tzinfo=UTC), datetime(2026, 2, 28, 5, tzinfo=UTC), "raw")]
    assert fonte == {2026: "scaricate"} and len(m) == 2 * 390 and list(m.columns) == p068b.COLONNE_MINUTI
    assert set(pd.DatetimeIndex(m.index).tz_convert(NY).date) == set(giorni[:2])
    assert len(archivio.carica("MS", "p068b_1Min_video_2026")) == 2 * 390
    m2, _ = p068b.minuti_veri("video", "MS", cal.loc[giorni[:2]], giorni[:2], date(2026, 1, 1), p068b.VIDEO_AL)   # la ripresa
    assert len(chieste) == 1 and len(m2) == len(m)
    monkeypatch.setattr(alpaca, "barre", lambda *a, **k: (_ for _ in ()).throw(alpaca.ErroreAlpaca("rete: ConnectionError")))
    with pytest.raises(SystemExit, match="prova 68b fermata: Alpaca .le barre al minuto di MS dal 2025-01-02 al 2025-12-31"):
        p068b.minuti_veri("video", "MS", cal, giorni, p068b.VIDEO_DAL, p068b.VIDEO_AL)


def test_senza_dati_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068b, "RISULTATI", tmp_path / "P068b_risultati.md")
    mai = lambda *a, **k: pytest.fail("prima ci si ferma")
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, mai)

    def rotta(*a, **k):
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p068, "dtb3", rotta)
    with pytest.raises(SystemExit, match="^prova 68b fermata: il tasso dei buoni del Tesoro.*FRED non risponde"):
        p068b.main()
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)

    def cal_rotto(*a, **k):
        raise ConnectionError("il calendario non risponde")
    monkeypatch.setattr(alpaca, "calendario", cal_rotto)
    with pytest.raises(SystemExit, match="^prova 68b fermata: il calendario dei giorni di borsa di Alpaca .dal 2016-01-01 al 2024-12-31"):
        p068b.main()
    assert not (tmp_path / "P068b_risultati.md").exists()
    f = p068b.fonti_finte(fine=date(2017, 1, 31))
    senza_minuti = p068b.Fonti(f.calendario, f.giorno, f.azioni, lambda *a: (None, {}), f.scarti)
    with pytest.raises(SystemExit, match="nessuna barra al minuto di MS nel 2016-2024"):
        p068b.calcola_ricerca(senza_minuti, TASSI)


def calendario_di(giorni):
    return pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(g, time(9, 30)), tz=NY) for g in giorni],
                         "chiusura": [pd.Timestamp(datetime.combine(g, time(16, 0)), tz=NY) for g in giorni]}, index=pd.Index(giorni))


def test_un_archivio_di_minuti_vuoto_o_con_buchi_non_si_salva(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068b, "aspetta_fuori_dagli_ordini", lambda: None)
    giorni = [date(2026, 2, d) for d in (23, 24, 25, 26, 27)]
    cal, tipo, risposta = calendario_di(giorni), "p068b_1Min_video_2026", {}

    def minuti(senza=()):
        t = [x for g in giorni if g not in senza
             for x in pd.date_range(datetime.combine(g, time(9, 30)), periods=390, freq="min", tz=NY).tz_convert("UTC")]
        return pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}, index=pd.DatetimeIndex(t).rename("t"))
    monkeypatch.setattr(alpaca, "barre", lambda *a, **k: risposta["df"])
    risposta["df"] = minuti().iloc[:0]                                   # Alpaca risponde senza errori, ma senza barre
    with pytest.raises(SystemExit, match="prova 68b fermata: Alpaca ha risposto senza le barre al minuto di MS in 5 dei 5 giorni"):
        p068b.scarica_minuti("MS", cal, date(2026, 1, 1), p068b.VIDEO_AL, tipo)
    assert archivio.carica("MS", tipo) is None                          # niente nella cache: il lavoro dopo lo richiede
    risposta["df"] = minuti(giorni[:3])
    with pytest.raises(SystemExit, match="in 3 dei 5 giorni del calendario dal 2026-01-01 al 2026-02-27 .il primo 2026-02-23"):
        p068b.scarica_minuti("MS", cal, date(2026, 1, 1), p068b.VIDEO_AL, tipo)
    assert archivio.carica("MS", tipo) is None
    risposta["df"] = minuti(giorni[:2])                                  # due giorni senza minuti si tollerano
    assert len(p068b.scarica_minuti("MS", cal, date(2026, 1, 1), p068b.VIDEO_AL, tipo)) == 3 * 390
    assert len(archivio.carica("MS", tipo)) == 3 * 390


def test_i_dati_completi_o_ci_si_ferma():
    giorni = [date(2025, 3, d) for d in (3, 4, 5, 6, 7)]

    def barre(senza=()):
        g = [x for x in giorni if x not in senza]
        return pd.DataFrame({"close": 1.0}, index=pd.DatetimeIndex([p068.mezzanotte_ny(x) for x in g]).rename("t"))
    p068b.controlla_completi(giorni, {"SPY": barre(giorni[4:]), "MS": barre(giorni[:2])}, giorni[2:], "x")     # fino a 2: si va avanti
    with pytest.raises(SystemExit, match="dati incompleti x: senza la barra al giorno di MS 3 dei 5 giorni del calendario .il primo "
                                         "2025-03-03.*se ne tollerano 2"):
        p068b.controlla_completi(giorni, {"SPY": barre(), "MS": barre(giorni[:3])}, giorni, "x")
    with pytest.raises(SystemExit, match="senza la barra al giorno di SPY 5 dei 5"):
        p068b.controlla_completi(giorni, {"SPY": None, "MS": barre()}, giorni, "x")
    with pytest.raises(SystemExit, match="senza le candele di MS 3 dei 5"):
        p068b.controlla_completi(giorni, {"SPY": barre(), "MS": barre()}, [np.datetime64("2025-03-06"), date(2025, 3, 7)], "x")


def test_i_calendari_del_video_e_dei_giorni_nuovi():
    f = p068b.fonti_finte()

    def senza(giorno):
        return p068b.Fonti(lambda dal, al: f.calendario(dal, al).drop(giorno), f.giorno, f.azioni, f.minuti, f.scarti)
    with pytest.raises(SystemExit, match="il calendario del periodo del video va dal 2025-01-03 al 2026-02-27; deve andare dal 2025-01-02"):
        p068b.calcola_video(senza(date(2025, 1, 2)), None, TASSI)
    with pytest.raises(SystemExit, match="il calendario del periodo del video va dal 2025-01-02 al 2026-02-26"):
        p068b.calcola_video(senza(date(2026, 2, 27)), None, TASSI)
    with pytest.raises(SystemExit, match="il calendario dei giorni nuovi comincia il 2026-10-02; deve cominciare il 2026-10-01"):
        p068b.calcola_nuovi(senza(date(2026, 10, 1)), None, TASSI, p068b.ADESSO_FINTO)


def _senza_giorni(df, tenere):
    """Le barre di `df` dei soli giorni di New York per cui `tenere(giorno)` è vero."""
    if df is None or df.empty:
        return df
    return df[[tenere(g) for g in pd.DatetimeIndex(df.index).tz_convert(NY).date]]


def test_con_i_dati_incompleti_i_tre_periodi_si_fermano():
    f = p068b.fonti_finte()
    # il 2016-2024: un anno di minuti di MS vuoto (come un archivio salvato vuoto)
    anno_vuoto = p068b.Fonti(f.calendario, f.giorno, f.azioni,
                             lambda *a: (_senza_giorni(f.minuti(*a)[0], lambda g: g.year != 2019), f.minuti(*a)[1]), f.scarti)
    with pytest.raises(SystemExit, match="dati incompleti nel 2016-2024: senza le candele di MS 25. dei 2.* .il primo 2019-01-02"):
        p068b.calcola_ricerca(anno_vuoto, TASSI)
    ric = p068b.calcola_ricerca(f, TASSI)                                   # lo SPY finto senza la barra al giorno di un giorno: si va avanti
    # il periodo del video: tre giorni senza la barra al giorno di MS
    tre = {date(2025, 3, 3), date(2025, 3, 4), date(2025, 3, 5)}
    senza_ms = p068b.Fonti(f.calendario, lambda per, s, dal, al: {k: (_senza_giorni(x, lambda g: g not in tre) if k == "MS" else x)
                                                                  for k, x in f.giorno(per, s, dal, al).items()},
                           f.azioni, f.minuti, f.scarti)
    with pytest.raises(SystemExit, match="dati incompleti nel periodo del video: senza la barra al giorno di MS 3 dei 29. giorni"):
        p068b.calcola_video(senza_ms, ric, TASSI)
    # il periodo del video: i minuti di gennaio e febbraio 2026 vuoti (prima il programma andava avanti con 41 giorni in contanti)
    senza_2026 = p068b.Fonti(f.calendario, f.giorno, f.azioni,
                             lambda *a: (_senza_giorni(f.minuti(*a)[0], lambda g: g.year != 2026), f.minuti(*a)[1]), f.scarti)
    with pytest.raises(SystemExit, match="dati incompleti nel periodo del video: senza le candele di MS 41 dei 299 giorni del "
                                         "calendario .il primo 2026-01-02"):
        p068b.calcola_video(senza_2026, ric, TASSI)
    # i giorni nuovi: lo SPY senza barre al giorno
    senza_spy = p068b.Fonti(f.calendario, lambda per, s, dal, al: {k: (_senza_giorni(x, lambda g: g < p068b.NUOVI_DAL) if k == "SPY"
                                                                       else x) for k, x in f.giorno(per, s, dal, al).items()},
                            f.azioni, f.minuti, f.scarti)
    with pytest.raises(SystemExit, match="dati incompleti nei giorni nuovi: senza la barra al giorno di SPY 4. dei 4. giorni"):
        p068b.calcola_nuovi(senza_spy, ric, TASSI, p068b.ADESSO_FINTO)


def test_le_azioni_societarie_del_video_si_chiedono_solo_fino_al_27_febbraio(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p027, "aspetta_fuori_dagli_ordini", lambda *a, **k: None)
    idx = pd.DatetimeIndex([p068.mezzanotte_ny(d.date()) for d in pd.bdate_range(p068b.VIDEO_DAL, p068b.VIDEO_AL)]).rename("t")
    monkeypatch.setattr(alpaca, "barre_di_piu", lambda simboli, *a, **k: {
        s: pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}, index=idx) for s in simboli})
    stacchi = {"MS": ["2025-01-31", "2025-04-30", "2025-07-31", "2025-10-31", "2026-01-30"],
               "SPY": ["2024-12-20", "2025-03-21", "2025-06-20", "2025-09-19", "2025-12-19"]}      # date inventate per il test
    chieste = []

    def get(url, parametri, tentativi=10):
        chieste.append((parametri["start"], parametri["end"], alpaca.OLTRE_LA_FINE))
        return {"corporate_actions": {"cash_dividends": [{"symbol": s, "ex_date": d, "rate": 0.5} for s, x in stacchi.items() for d in x]}}
    monkeypatch.setattr(alpaca, "_get", get)
    p068b.giorno_vero("video", ["SPY", "MS"], p068b.VIDEO_DAL, p068b.VIDEO_AL)
    assert chieste[0][0] == "2025-01-02" and max(fine for _, fine, _ in chieste) == "2026-02-27"      # non il 28 giugno 2026
    assert {o for _, _, o in chieste} == {timedelta(days=-1)} and alpaca.OLTRE_LA_FINE == timedelta(days=120)   # rimessa com'era
    az = p068b.azioni_vere("video", ["SPY", "MS"], p068b.VIDEO_DAL, p068b.VIDEO_AL)
    assert len(az["MS"]) == 5 and len(p068b.taglia_azioni(az["SPY"], p068b.VIDEO_DAL, p068b.VIDEO_AL)) == 4
    with pytest.raises(SystemExit, match="meno stacchi di dividendi di quelli attesi .MS 4 su 5"):
        p068b.controlla_dividendi({"MS": az["MS"].iloc[1:], "SPY": az["SPY"]})
    with pytest.raises(SystemExit, match="SPY 3 su 4"):
        p068b.controlla_dividendi({"MS": az["MS"], "SPY": az["SPY"].iloc[:-1]})
    # un archivio già salvato con uno stacco in meno: ci si ferma anche alla ripresa (senza nuove richieste)
    archivio.salva(archivio.carica("MS", "azioni_p068b_video").iloc[:-1], "MS", "azioni_p068b_video")
    with pytest.raises(SystemExit, match="MS 4 su 5"):
        p068b.azioni_vere("video", ["SPY", "MS"], p068b.VIDEO_DAL, p068b.VIDEO_AL)
    chieste.clear()                                                            # i giorni nuovi come di serie: niente del periodo chiuso
    p068b.giorno_vero("nuovi", ["SPY", "MS"], p068b.NUOVI_DAL, date(2026, 12, 4))
    assert {o for _, _, o in chieste} == {timedelta(days=120)} and min(s for s, _, _ in chieste) == "2026-10-01"


# --- il programma intero su dati finti ----------------------------------------------------------------------------------------------------
def _date(x) -> set:
    return {pd.Timestamp(g).date() for g in x}


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P068b_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068b, "RISULTATI", tmp_path / "P068b_risultati.md")
    monkeypatch.setattr(p068b, "fonti_vere", lambda: p068b.fonti_finte())
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p068b.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p068b, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p068b.main()

    c = tenuto["c"]
    nomi = ["P068b_MS_A", "P068b_MS_B"]
    assert list(c["parti"]) == nomi
    misc = p001.carica_serie()["P025_miscela"]
    for n in nomi:
        gc = c["parti"][n]["g"]["costi"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{n}.csv", index_col=0)["rendimento"]
        assert np.allclose(salvata.to_numpy(), gc.to_numpy())
        comuni = misc.index.intersection(gc.index)
        m = pd.read_csv(tmp_path / "serie" / f"{n}_miscela.csv", index_col=0)["rendimento"]
        assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert {f.stem for f in (tmp_path / "serie").glob("P068b_*.csv")} == {*nomi, *(n + "_miscela" for n in nomi)}   # niente del 2025-2026
    assert len(viste) == 2 and all(set(t) == prima | set(nomi) | {n + "_miscela" for n in nomi} for _, t in viste)
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(c["parti"]["P068b_MS_A"]["g"]["costi"], TASSI).to_numpy())
    a = c["parti"]["P068b_MS_A"]
    assert a["giorni"][0] == date(2016, 2, 1) and a["prima"] == date(2016, 1, 29) and a["giorni"][-1] == date(2024, 12, 31)
    assert set(a["ops"]["simbolo"]) == {"MS"} and a["titolo_giorni"] == len(a["giorni"])
    for p in c["parti"].values():
        g = p["g"]
        assert (g["costi doppi"].iloc[:250] < g["costi"].iloc[:250]).mean() > 0.9           # prima che il conto finto arrivi a zero
        assert (g["costi"] <= g["senza costi"] + 1e-15).all()
        assert ((g["costi"] - p["zero"]["costi"]) > 0).all()
        # con i costi doppi il conto finto arriva a zero e si chiude: −100%, poi 0 (non i rendimenti senza costi); la condizione 3 no
        zero = p["out"]["costi doppi"]["chiuso"]
        assert zero is not None and g["costi doppi"][zero] == -1.0 and g["costi doppi"].min() == -1.0
        assert (g["costi doppi"][[d > zero for d in g["costi doppi"].index]] == 0).all()
        assert p["e"]["condizioni"][2] is False and not p["e"]["passa"] and not p["mi"]["entra"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{next(n for n, q in c['parti'].items() if q is p)}.csv", index_col=0)["rendimento"]
        assert salvata.min() >= -1.0
    # i tagli: le fonti finte danno tutti gli anni, il programma tiene solo i suoi periodi
    ric, vid, nuo = c["ric"], c["video"], c["nuovi"]
    assert max(_date(ric["candele"].giorno)) == date(2024, 12, 31) and min(_date(ric["candele"].giorno)) == date(2016, 1, 4)
    assert min(_date(vid["candele"].giorno)) == date(2024, 12, 2) and max(_date(vid["candele"].giorno)) == date(2026, 2, 27)
    assert vid["cal"][0] == date(2025, 1, 2) and vid["cal"][-1] == date(2026, 2, 27) and vid["prima"] == date(2024, 12, 31)
    assert nuo["cal"][0] == date(2026, 10, 1) and nuo["fine"] == date(2026, 12, 4) and min(_date(nuo["candele"].giorno)) == date(2026, 10, 1)
    for x in vid["letture"].values():
        assert min(x["rendimenti"].index) == date(2025, 1, 2) and max(x["rendimenti"].index) == date(2026, 2, 27)
        assert _date(x["ops"]["giorno"]) <= set(vid["cal"]) and len(x["ops"]) == x["operazioni"] > 0
    for x in vid["letture_t"].values():
        assert set(x["rendimenti"].index) == set(vid["tratto"]) and vid["tratto"][0] == date(2025, 5, 28)
        assert vid["tratto"][-1] == date(2025, 10, 15) and vid["prima_t"] == date(2025, 5, 27)
    tutti = set()
    for x in [*vid["letture"].values(), *nuo["letture"].values(), *vid["tenere"].values(), *nuo["tenere"].values()]:
        tutti |= _date(x["rendimenti"].index if "rendimenti" in x else x["r"].index)
    tutti |= _date(vid["candele"].giorno) | _date(nuo["candele"].giorno) | _date(ric["candele"].giorno)
    assert not any(p068b.vietato(g) for g in tutti)
    # le operazioni del periodo del video sono quelle della prova 68 sulle stesse candele
    o, _ = p068.operazioni(vid["candele"], {}, "A", p068b.VIDEO_DAL)
    assert len(o) >= len(vid["ops"][("ohlc4", "A")][0]) > 0
    assert set(vid["tenere"]) == {"MS", "SPY"} and vid["tenere"]["MS"]["giorni"] == len(vid["cal"])
    assert nuo["tenere"]["MS"]["giorni"] == len(nuo["cal"])                   # dall'apertura del 1° ottobre
    testo = (tmp_path / "P068b_risultati.md").read_text()
    for pezzo in ("# Prova 68b — risultati", "ambiguità chiuse così", "Quelle della prova 68", "## I dati", "## In breve",
                  "### P068b_MS_A — MS, variante A (all'incrocio)", "**Esito da sola**", "Esito della miscela", "L'alfa contro lo SPY",
                  "## Il periodo del video, da leggere", "| Guadagno (senza i contanti al tasso) | +200.1% |", "Sharpe alla TradingView",
                  "### Il tratto dal 2025-05-28 al 2025-10-15", "### La leva che servirebbe", "## I giorni nuovi, da leggere",
                  "Tenere lo SPY", "## Da leggere accanto", "t sulla media di ogni giorno", "Comprate contro vendute", "Per ora del giorno",
                  "Il 2020", "Il 2022", "### Il VWAP su (massimo + minimo + chiusura)/3", "con lo stesso ingresso", "## Esito",
                  "Nel conto: 5 prove", "Lo scarto di MS", "I tagli controllati", "Il conto arriva a zero o sotto e si chiude",
                  "P068b_MS_A costi doppi il 2021-06-09 (la condizione 3 non passa)", "I dati completi"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo.split("## In breve")[1].split("## L'esame")[0]


def alterata(f: p068b.Fonti) -> p068b.Fonti:
    """Le stesse fonti finte con i prezzi dal 2025 cambiati (una volta e mezza): il 2016-2024 non deve accorgersene."""
    def dopo(df):
        if df is None or df.empty:
            return df
        df = df.copy()
        m = pd.DatetimeIndex(df.index).tz_convert(NY).date > date(2024, 12, 31)
        df.loc[m, ["open", "high", "low", "close"]] *= 1.5
        return df
    return p068b.Fonti(f.calendario, lambda *a: {s: dopo(x) for s, x in f.giorno(*a).items()}, f.azioni,
                       lambda *a: (dopo(f.minuti(*a)[0]), f.minuti(*a)[1]), f.scarti)


def test_il_2016_2024_non_vede_il_2025_e_un_taglio_saltato_ferma(monkeypatch):
    f = p068b.fonti_finte()                                                               # le fonti finte danno anche il 2025-2026
    uguale = p068b.calcola_ricerca(f, TASSI)
    cambiata = p068b.calcola_ricerca(alterata(f), TASSI)
    for n in ("P068b_MS_A", "P068b_MS_B"):
        for k in ("costi", "costi doppi", "senza costi"):
            assert np.array_equal(uguale["parti"][n]["g"][k].to_numpy(), cambiata["parti"][n]["g"][k].to_numpy())
    assert np.array_equal(uguale["candele"].c, cambiata["candele"].c)
    v1 = p068b.calcola_video(f, uguale, TASSI)["letture"][("ohlc4", "A")]["rendimenti"]
    v2 = p068b.calcola_video(alterata(f), cambiata, TASSI)["letture"][("ohlc4", "A")]["rendimenti"]
    assert not np.array_equal(v1.to_numpy(), v2.to_numpy())                              # il periodo del video invece sì
    monkeypatch.setattr(p068b, "taglia_ny", lambda df, dal, al: df)                       # un taglio dimenticato
    with pytest.raises(SystemExit, match="Un taglio non ha funzionato"):
        p068b.calcola_ricerca(f, TASSI)


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p068b, "RISULTATI", tmp_path / "P068b_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("fonti_vere", "aspetta_fuori_dagli_ordini", "scarica"):
        monkeypatch.setattr(p068b, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("dtb3", "fonti_vere", "aspetta_fuori_dagli_ordini", "scarica"):
        monkeypatch.setattr(p068, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(p027, "aspetta_fuori_dagli_ordini", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p068b.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert all(n in out for n in ("P068b_MS_A", "P068b_MS_B", "video A", "tratto B", "leva", "nuovi A", "(H+L+C)/3"))
    assert not (tmp_path / "P068b_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
    assert sr(pd.Series([0.0, 0.0, 0.0])) != sr(pd.Series([0.0, 0.0, 0.0]))          # lo Sharpe di un conto fermo è nan, non un errore
