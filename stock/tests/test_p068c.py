"""La prova 68c (la strategia del video sullo SPY nel periodo del video, con un contratto) senza rete: il conto a 500 quote con il verso e
le quattro versioni dei costi calcolato a mano, la fermata a zero o sotto, i fili di vincite e di perdite, la perdita massima dentro le
operazioni, i punti dell'indice e la quota delle sedute, il t raggruppato per giorno, la tabella per anno, la leva, i tagli che rifiutano
i giorni vietati del periodo chiuso, le richieste ad Alpaca solo nel periodo aperto, le fermate e il programma intero su dati finti
(niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca, archivio
from stock.prove import p001, p027, p068, p068b, p068c
from stock.prove.p032 import t_di

NY = "America/New_York"
PB = 1e-4


def ns(giorno, h, m):
    return pd.Timestamp(datetime.combine(giorno, time(h, m)), tz=NY).as_unit("ns").value


def ops_di(righe):
    """Operazioni scritte a mano: (giorno, verso, p_in, p_out[, fascia]), nelle colonne di `p068.operazioni`, con le colonne della 68c."""
    out = []
    for r in righe:
        g, verso, a, b = r[:4]
        fascia = r[4] if len(r) > 4 else p068.FASCE[1]
        out.append((g, verso, ns(g, 10, 0), a, ns(g, 10, 30), b, p068.MOTIVI[0], False, fascia, 30.0))
    return p068c.arricchisci(pd.DataFrame(out, columns=p068.COLONNE_OP))


def candele_di(giorno, c):
    """Candele scritte a mano di un giorno (la candela i dalle 9:30 + 3i minuti), con apertura, massimo e minimo uguali alla chiusura."""
    n = len(c)
    c = np.asarray(c, float)
    k = np.arange(n, dtype=np.int64)
    ap = np.full(n, ns(giorno, 9, 30), dtype=np.int64)
    ch = np.full(n, ns(giorno, 16, 0), dtype=np.int64)
    return p068.Candele(np.array([giorno] * n, dtype="datetime64[D]"), k, c.copy(), c.copy(), c.copy(), c, np.ones(n),
                        ap + (k + 1) * 180 * 10**9, c.copy(), ap, ch)


def calendario_di(giorni):
    return pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(g, time(9, 30)), tz=NY) for g in giorni],
                         "chiusura": [pd.Timestamp(datetime.combine(g, time(16, 0)), tz=NY) for g in giorni]}, index=pd.Index(giorni))


@pytest.fixture(scope="module")
def finte():
    """Una sola istanza delle fonti finte per i test che non le cambiano (i dati inventati si generano una volta)."""
    return p068c.fonti_finte()


# --- il conto a 500 quote ----------------------------------------------------------------------------------------------------------------
def test_il_conto_a_500_quote_con_il_verso_e_i_quattro_costi():
    d0, d1, d2 = date(2025, 11, 7), date(2025, 11, 10), date(2025, 11, 11)
    ops = ops_di([(d1, 1, 600.0, 601.0), (d1, -1, 601.0, 600.5), (d2, -1, 610.0, 612.0)])
    lordi = np.array([500.0, 250.0, -1000.0])                  # comprate +1, vendute da 601 a 600,5, vendute da 610 a 612
    assert list(ops["dollari"]) == pytest.approx(lordi) and list(ops["punti"]) == pytest.approx([10.0, 5.0, -20.0])
    assert p068c.ES_A_OPERAZIONE == 17.0
    prezzi = [(600.0, 601.0), (601.0, 600.5), (610.0, 612.0)]
    spy = np.array([2 * 2.5 + 500 * (a + b) * (0.185 + 0.5) * PB for a, b in prezzi])     # IB «fisso» 2,5 dollari per ordine
    attesi = {"senza costi": np.zeros(3), "costi del video": np.full(3, 3.0), "costi di un future ES": np.full(3, 17.0),
              "costi dello SPY": spy}
    commissioni = {"senza costi": 0.0, "costi del video": 9.0, "costi di un future ES": 3 * 4.5, "costi dello SPY": 6 * 2.5}
    for nome, ver in p068c.VERSIONI.items():
        k = p068c.conto_quote(ops, [d1, d2], d0, ver)
        netti = lordi - attesi[nome]
        assert list(k["operazioni"]["netto"]) == pytest.approx(netti), nome
        assert list(k["operazioni"]["azioni"]) == [500, 500, 500]
        assert k["valori"][d0] == 10_000 and k["valori"][d1] == pytest.approx(10_000 + netti[:2].sum())
        assert k["valori"][d2] == pytest.approx(10_000 + netti.sum()) and k["chiuso"] is None
        st = p068c.statistiche(k)
        assert st["operazioni"] == 3 and st["vincenti"] == pytest.approx(2 / 3) and st["media"] == pytest.approx(netti.mean())
        assert st["netto"] == pytest.approx(netti.sum()) and st["guadagno"] == pytest.approx(netti.sum() / 10_000)
        assert st["pf"] == pytest.approx(netti[:2].sum() / -netti[2])
        assert st["vincita_media"] == pytest.approx(netti[:2].mean()) and st["perdita_media"] == pytest.approx(-netti[2])
        assert st["rapporto"] == pytest.approx(netti[:2].mean() / -netti[2]) and st["fili"] == (2, 1)
        assert st["commissioni"] == pytest.approx(commissioni[nome]) and st["costi"] == pytest.approx(attesi[nome].sum())
        assert st["scarto"] == pytest.approx(attesi[nome].sum() - commissioni[nome])
        assert k["soldi"]["commissioni"] == pytest.approx(commissioni[nome])
    es = p068c.statistiche(p068c.conto_quote(ops, [d1, d2], d0, p068c.VERSIONI["costi di un future ES"]))
    assert es["scarto"] == pytest.approx(3 * 12.5)                 # mezzo tick per lato: lo slittamento, non le commissioni


def test_il_conto_si_ferma_a_zero_o_sotto():
    d0, d1, d2, d3 = date(2026, 10, 29), date(2026, 10, 30), date(2026, 11, 2), date(2026, 11, 3)
    # il 2 novembre una vendita da 600 a 621 perde 10'500 dollari: senza costi il conto arriva esattamente a zero
    ops = ops_di([(d1, 1, 600.0, 601.0), (d2, -1, 600.0, 621.0), (d2, 1, 600.0, 650.0), (d3, 1, 600.0, 650.0)])
    k = p068c.conto_quote(ops, [d1, d2, d3], d0, p068c.VERSIONI["senza costi"])
    assert k["chiuso"] == d2 and len(k["operazioni"]) == 2                   # nessun'altra operazione, neanche nello stesso giorno
    assert list(k["valori"]) == pytest.approx([10_000, 10_500, 0.0, 0.0])
    assert list(k["rendimenti"]) == pytest.approx([0.05, -1.0, 0.0])
    # con i costi del future va sotto zero: il valore resta quello vero, la perdita massima passa il −100%
    ke = p068c.conto_quote(ops, [d1, d2, d3], d0, p068c.VERSIONI["costi di un future ES"])
    sotto = 10_000 + 500 - 17 - 10_500 - 17
    assert ke["chiuso"] == d2 and ke["valori"][d3] == pytest.approx(sotto) and sotto < 0
    st = p068c.statistiche(ke)
    assert st["chiuso"] == d2 and st["guadagno"] == pytest.approx(sotto / 10_000 - 1) and st["operazioni"] == 2
    assert st["perdita"] == pytest.approx(sotto / 10_483 - 1) and st["perdita"] < -1
    assert list(ke["rendimenti"]) == pytest.approx([0.0483, -1.0, 0.0]) and np.isfinite(st["sharpe_tv"])
    # sopra zero il conto non si ferma
    assert p068c.conto_quote(ops.iloc[[0, 2, 3]], [d1, d2, d3], d0, p068c.VERSIONI["senza costi"])["chiuso"] is None


def test_la_perdita_massima_dentro_le_operazioni():
    g = date(2026, 3, 3)
    cd = candele_di(g, [600.0, 600.0, 595.0, 590.0, 604.0])
    o = pd.DataFrame([(g, 1, int(cd.t_esec[0]), 600.0, int(cd.t_esec[3]), 604.0, p068.MOTIVI[0], False, p068.FASCE[1], 9.0)],
                     columns=p068.COLONNE_OP)
    k = p068c.conto_quote(p068c.arricchisci(o), [g], date(2026, 3, 2), p068c.VERSIONI["senza costi"], cd=cd)
    # le chiusure delle candele 1, 2 e 3 con la posizione aperta: 600, 595, 590 (500 quote), poi l'uscita a 604
    assert list(k["curva"]) == pytest.approx([10_000, 10_000, 7_500, 5_000, 12_000])
    st = p068c.statistiche(k)
    assert st["perdita"] == pytest.approx(-0.5) and st["perdita_chiuse"] == 0.0 and st["vincenti"] == 1.0 and st["fili"] == (1, 0)
    ke = p068c.conto_quote(p068c.arricchisci(o), [g], date(2026, 3, 2), p068c.VERSIONI["costi di un future ES"], cd=cd)
    assert list(ke["curva"]) == pytest.approx([10_000, 9_991.5, 7_491.5, 4_991.5, 11_983])      # l'ingresso già pagato


def test_i_fili_di_vincite_e_di_perdite():
    assert p068c.fili([5, 3, -1, -2, -4, 0, 7, 1, 2, -1]) == (3, 3)
    assert p068c.fili([1, 0, 1, 0, 1]) == (1, 0)                          # un'operazione a zero rompe il filo
    assert p068c.fili([]) == (0, 0) and p068c.fili([-1, -1, 2, -1, -1, -1, -1]) == (1, 4)


# --- le letture senza costi --------------------------------------------------------------------------------------------------------------
def test_i_punti_dell_indice_e_la_quota_delle_sedute():
    g1, g2, g3, g4 = date(2025, 11, 10), date(2025, 11, 11), date(2025, 12, 1), date(2025, 12, 2)
    o = ops_di([(g1, 1, 600.0, 600.76, p068.FASCE[0]), (g1, -1, 600.0, 600.44, p068.FASCE[1]), (g3, 1, 500.0, 499.5, p068.FASCE[2])])
    le = p068c.letture(o, [g1, g2, g3, g4])
    assert le["sedute"] == 4 and le["per_seduta"] == 0.75 and le["quota_sedute"] == 0.5 and le["per_seduta_attiva"] == 1.5
    r = le["tutte"]
    assert r["n"] == 3 and r["punti_vinc"] == pytest.approx(7.6) and r["punti_perd"] == pytest.approx((4.4 + 5.0) / 2)
    lordi = np.array([0.76 / 600, -0.44 / 600, -0.5 / 500])
    assert r["vincenti"] == pytest.approx(1 / 3) and r["pb"] == pytest.approx(lordi.mean() / PB)
    assert r["t"] == pytest.approx(t_di(lordi)) and r["dollari"] == pytest.approx(500 * (0.76 - 0.44 - 0.5))
    assert le["comprate"]["n"] == 2 and le["vendute"]["n"] == 1 and le["vendute"]["punti_perd"] == pytest.approx(4.4)
    assert [le["fasce"][f]["n"] for f in p068.FASCE] == [1, 1, 1] and list(le["mesi"]) == ["2025-11", "2025-12"]
    assert le["mesi"]["2025-12"]["dollari"] == pytest.approx(-250.0)
    vuote = p068c.letture(o.iloc[:0], [g1, g2])
    assert vuote["per_seduta"] == 0 and vuote["quota_sedute"] == 0 and vuote["tutte"]["n"] == 0 and math.isnan(vuote["tutte"]["pb"])


def test_il_t_raggruppato_per_giorno():
    x = [1.0, 3.0, 2.0, 6.0]
    # media 3; scarti −2, 0, −1, 3; somme per giorno −2 e 2; varianza 2/1 × 8 / 16 = 1
    assert p068c.t_raggruppato(x, ["a", "a", "b", "b"]) == pytest.approx(3.0)
    assert p068c.t_raggruppato(x, [1, 2, 3, 4]) == pytest.approx(t_di(np.array(x)))        # un giorno a operazione: il t semplice
    assert math.isnan(p068c.t_raggruppato(x, ["a"] * 4)) and math.isnan(p068c.t_raggruppato(x[:2], [1, 2]))


def test_la_tabella_per_anno():
    a1, a2, a3, b1, b2 = date(2016, 2, 1), date(2016, 2, 2), date(2016, 2, 3), date(2017, 1, 3), date(2017, 1, 4)
    o = ops_di([(a1, 1, 200.0, 201.0), (a1, -1, 201.0, 200.0), (b2, -1, 220.0, 221.0)])
    t = p068c.tabella_anni(o, [a1, a2, a3, b1, b2])
    assert list(t) == [2016, 2017, "insieme"]
    assert t[2016]["sedute"] == 3 and t[2016]["n"] == 2 and t[2016]["per_seduta"] == pytest.approx(2 / 3)
    assert t[2016]["quota_sedute"] == pytest.approx(1 / 3) and t[2016]["vincenti"] == 1.0
    assert t[2016]["dollari"] == pytest.approx(1000.0) and t[2016]["dollari_es"] == pytest.approx(1000.0 - 34)
    assert t[2017]["dollari"] == pytest.approx(-500.0) and t[2017]["dollari_es"] == pytest.approx(-517.0) and t[2017]["vincenti"] == 0
    assert t["insieme"]["sedute"] == 5 and t["insieme"]["n"] == 3 and t["insieme"]["dollari_es"] == pytest.approx(500.0 - 51)


def test_la_leva_che_servirebbe():
    g = date(2025, 11, 10)
    o = ops_di([(g, 1, 600.0, 660.0), (g, 1, 660.0, 726.0)])             # +10% e +10%
    lv = p068c.leva(o)
    assert lv["leva"] == pytest.approx((math.sqrt(3.001) - 1) / 0.1) and lv["iniziale"] == pytest.approx(500 * 600 / 10_000)
    assert lv["netto_contratto"] == pytest.approx(500 * 126) and lv["contratti"] == pytest.approx(20_010 / 63_000)
    perde = p068c.leva(ops_di([(g, 1, 600.0, 594.0)]))
    assert math.isnan(perde["leva"]) and math.isnan(perde["contratti"]) and perde["netto_contratto"] == pytest.approx(-3000)
    assert math.isnan(p068c.leva(o.iloc[:0])["leva"])


def test_la_frase_scritta_prima():
    def lett(pb, t, tg, n=100):
        return {"letture": {"tutte": {"n": n, "pb": pb, "t": t, "t_giorni": tg}}}
    assert p068c.condizione(lett(1.0, 2.5, 2.1))
    assert not p068c.condizione(lett(1.0, 2.5, 1.9))                     # il più piccolo dei due t
    assert not p068c.condizione(lett(-1.0, 2.5, 2.5)) and not p068c.condizione(lett(1.0, float("nan"), 3.0))
    assert not p068c.condizione(lett(float("nan"), float("nan"), float("nan"), n=0))


# --- i tagli e le richieste --------------------------------------------------------------------------------------------------------------
def test_i_tagli_rifiutano_i_giorni_vietati_del_periodo_chiuso():
    for d in (date(2025, 1, 2), date(2025, 6, 2), date(2025, 9, 30), date(2026, 9, 14), date(2026, 9, 30)):
        assert p068c.vietato(d), d
    for d in (date(2024, 12, 31), date(2025, 10, 1), date(2025, 11, 10), date(2026, 2, 27), date(2026, 9, 11), date(2026, 10, 1)):
        assert not p068c.vietato(d), d
    assert p068b.vietato(date(2026, 5, 4)) and not p068c.vietato(date(2026, 5, 4))     # aperto qui, non per MS nella 68b
    assert not p068b.vietato(date(2025, 6, 2)) and p068c.vietato(date(2025, 6, 2))     # aperto per MS nella 68b, non qui
    p068c.controlla_date([date(2025, 10, 1), np.datetime64("2026-09-11")], p068c.APERTO_DAL, p068c.APERTO_AL, "x")
    with pytest.raises(SystemExit, match="prova 68c fermata: x: 1 giorni fuori dal 2025-10-01 - 2026-09-11.*2025-09-30"):
        p068c.controlla_date([date(2025, 9, 30)], p068c.APERTO_DAL, p068c.APERTO_AL, "x")
    with pytest.raises(SystemExit, match="periodo chiuso che non si guarda.*2026-09-14"):              # dentro il dal-al, ma vietato
        p068c.controlla_date([date(2026, 9, 14)], p068c.APERTO_DAL, date(2026, 12, 31), "x")
    with pytest.raises(SystemExit, match="Un taglio non ha funzionato"):
        p068c.controlla_date([pd.Timestamp("2025-03-03").date()], date(2016, 1, 1), date(2026, 12, 31), "x")
    tipi = {*p068c.TIPI_GIORNO.values(), *p068c.TIPI_AZIONI.values(), *p068c.TIPI_MINUTI.values()}
    assert not tipi & p068c._ALTRI and not tipi & p068b.TIPI_VIETATI
    assert all(t.startswith("azioni") for t in p068c.TIPI_AZIONI.values()) and all("p068c" in t for t in tipi)


def test_i_dati_completi_o_ci_si_ferma():
    giorni = [date(2025, 11, d) for d in (10, 11, 12, 13, 14)]

    def barre(senza=()):
        g = [x for x in giorni if x not in senza]
        return pd.DataFrame({"close": 1.0}, index=pd.DatetimeIndex([p068.mezzanotte_ny(x) for x in g]).rename("t"))
    p068c.controlla_completi(giorni, {"SPY": barre(giorni[3:])}, giorni[2:], "x")                  # fino a 2: si va avanti
    with pytest.raises(SystemExit, match="prova 68c fermata: dati incompleti x: senza la barra al giorno dello SPY 3 dei 5 giorni "
                                         "del calendario .il primo 2025-11-10"):
        p068c.controlla_completi(giorni, {"SPY": barre(giorni[:3])}, giorni, "x")
    with pytest.raises(SystemExit, match="senza le candele dello SPY 3 dei 5"):
        p068c.controlla_completi(giorni, {"SPY": barre()}, [np.datetime64("2025-11-13"), date(2025, 11, 14)], "x")
    with pytest.raises(SystemExit, match="senza la barra al giorno dello SPY 5 dei 5"):
        p068c.controlla_completi(giorni, {"SPY": None}, giorni, "x")


def test_barre_al_giorno_e_azioni_societarie_del_video_solo_nel_periodo_aperto(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p027, "aspetta_fuori_dagli_ordini", lambda *a, **k: None)
    idx = pd.DatetimeIndex([p068.mezzanotte_ny(d.date()) for d in pd.bdate_range(p068c.APERTO_DAL, p068c.APERTO_AL)]).rename("t")
    barre_chieste, chieste = [], []

    def barre_di_piu(simboli, tf, inizio, fine, **k):
        barre_chieste.append((tuple(simboli), tf, inizio, fine))
        return {s: pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}, index=idx) for s in simboli}
    monkeypatch.setattr(alpaca, "barre_di_piu", barre_di_piu)
    stacchi = ["2025-09-19", "2025-12-19", "2026-03-20", "2026-06-18"]           # date inventate; la prima pagata dopo il 1° ottobre

    def get(url, parametri, tentativi=10):
        chieste.append((parametri["start"], parametri["end"], alpaca.OLTRE_LA_FINE))
        return {"corporate_actions": {"cash_dividends": [{"symbol": "SPY", "ex_date": d, "rate": 1.7} for d in stacchi]}}
    monkeypatch.setattr(alpaca, "_get", get)
    b = p068c.giorno_vero("video", ["SPY"], p068c.APERTO_DAL, p068c.APERTO_AL)
    assert barre_chieste == [(("SPY",), "1Day", datetime(2025, 10, 1, 4, tzinfo=UTC), datetime(2026, 9, 12, 4, tzinfo=UTC))]
    assert len(b["SPY"]) == len(idx) and archivio.carica("SPY", "p068c_1Day_video") is not None
    assert chieste[0][0] == "2025-10-01" and max(fine for _, fine, _ in chieste) == "2026-09-11"     # non 120 giorni dopo
    assert {o for _, _, o in chieste} == {timedelta(days=-1)} and alpaca.OLTRE_LA_FINE == timedelta(days=120)   # rimessa com'era
    az = p068c.azioni_vere("video", ["SPY"], p068c.APERTO_DAL, p068c.APERTO_AL)["SPY"]
    assert date(2025, 9, 19) in set(az["data"])                                  # arriva (Alpaca filtra sul pagamento) ...
    tagliate = p068b._tagliati({"SPY": az}, p068c.APERTO_DAL, p068c.APERTO_AL, azioni=True)["SPY"]
    assert date(2025, 9, 19) not in set(tagliate["data"]) and p068c.stacchi(az, p068c.APERTO_DAL, p068c.APERTO_AL) == 3   # ... e si taglia
    n = len(chieste)
    p068c.giorno_vero("video", ["SPY"], p068c.APERTO_DAL, p068c.APERTO_AL)       # la ripresa: niente di nuovo chiesto
    assert len(chieste) == n and len(barre_chieste) == 1
    chieste.clear()                                                              # i giorni nuovi come di serie: niente del periodo chiuso
    p068c.giorno_vero("nuovi", ["SPY"], p068c.NUOVI_DAL, date(2026, 12, 4))
    assert {o for _, _, o in chieste} == {timedelta(days=120)} and min(s for s, _, _ in chieste) == "2026-10-01"
    assert archivio.carica("SPY", "p068c_1Day_nuovi_20261204") is not None and archivio.carica("SPY", "p068b_1Day_video") is None


def test_i_minuti_del_video_si_chiedono_solo_nel_periodo_aperto(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068b, "aspetta_fuori_dagli_ordini", lambda: None)
    giorni = [date(2025, 12, 30), date(2025, 12, 31), date(2026, 1, 2), date(2026, 9, 11)]
    cal = calendario_di(giorni)
    chieste = []

    def barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        chieste.append((simbolo, timeframe, inizio, fine))
        t = [x for g in giorni for x in pd.date_range(datetime.combine(g, time(9, 0)), periods=450, freq="min", tz=NY).tz_convert("UTC")]
        return pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0, "n": 1, "vwap": 1.0},
                            index=pd.DatetimeIndex(t).rename("t"))
    monkeypatch.setattr(alpaca, "barre", barre)
    m, fonte = p068c.minuti_veri("video", "SPY", cal, giorni, p068c.APERTO_DAL, p068c.APERTO_AL)
    assert chieste == [("SPY", "1Min", datetime(2025, 10, 1, 4, tzinfo=UTC), datetime(2026, 1, 1, 5, tzinfo=UTC)),
                       ("SPY", "1Min", datetime(2026, 1, 1, 5, tzinfo=UTC), datetime(2026, 9, 12, 4, tzinfo=UTC))]
    assert fonte == {2025: "scaricate", 2026: "scaricate"} and len(m) == 4 * 390          # solo la seduta, solo i giorni del pezzo
    assert set(pd.DatetimeIndex(m.index).tz_convert(NY).date) == set(giorni)
    assert len(archivio.carica("SPY", "p068c_1Min_video_2025")) == 2 * 390 and len(archivio.carica("SPY", "p068c_1Min_video_2026")) == 780
    p068c.minuti_veri("video", "SPY", cal, giorni, p068c.APERTO_DAL, p068c.APERTO_AL)        # la ripresa
    assert len(chieste) == 2


def test_i_calendari_del_video_e_dei_giorni_nuovi(finte):
    def senza(giorno):
        return p068b.Fonti(lambda dal, al: finte.calendario(dal, al).drop(giorno), finte.giorno, finte.azioni, finte.minuti, finte.scarti)
    with pytest.raises(SystemExit, match="il calendario del periodo aperto va dal 2025-10-02 al 2026-09-11; deve andare dal 2025-10-01"):
        p068c.calcola_video(senza(date(2025, 10, 1)))
    with pytest.raises(SystemExit, match="il calendario del periodo aperto va dal 2025-10-01 al 2026-09-10"):
        p068c.calcola_video(senza(date(2026, 9, 11)))
    with pytest.raises(SystemExit, match="il calendario dei giorni nuovi comincia il 2026-10-02; deve cominciare il 2026-10-01"):
        p068c.calcola_nuovi(senza(date(2026, 10, 1)), p068c.ADESSO_FINTO)


def _solo(df, tenere):
    """Le barre di `df` dei soli giorni di New York per cui `tenere(giorno)` è vero."""
    if df is None or df.empty:
        return df
    return df[[tenere(g) for g in pd.DatetimeIndex(df.index).tz_convert(NY).date]]


def _cambiate(f, quali):
    """Le stesse fonti con i prezzi dei giorni `quali(giorno)` cambiati (una volta e mezza)."""
    def cambia(df):
        if df is None or df.empty:
            return df
        df = df.copy()
        m = np.array([quali(g) for g in pd.DatetimeIndex(df.index).tz_convert(NY).date])
        df.loc[m, ["open", "high", "low", "close"]] *= 1.5
        return df
    return p068b.Fonti(f.calendario, lambda *a: {s: cambia(x) for s, x in f.giorno(*a).items()}, f.azioni,
                       lambda *a: (cambia(f.minuti(*a)[0]), f.minuti(*a)[1]), f.scarti)


def test_i_giorni_vietati_non_cambiano_niente_e_un_taglio_saltato_ferma(finte, monkeypatch):
    v1 = p068c.calcola_video(finte)
    # i prezzi dei giorni vietati (gennaio-settembre 2025, 12-30 settembre 2026) cambiati: il periodo del video non se ne accorge
    v2 = p068c.calcola_video(_cambiate(finte, p068c.vietato))
    for v in p068c.VARIANTI:
        for k in p068c.VERSIONI:
            assert np.array_equal(v1["letture"][v]["conti"][k]["valori"].to_numpy(), v2["letture"][v]["conti"][k]["valori"].to_numpy())
    assert np.array_equal(v1["candele"].c, v2["candele"].c) and np.array_equal(v1["candele"].ema, v2["candele"].ema)
    # i prezzi del riscaldamento sì (la EMA): il periodo aperto conta
    v3 = p068c.calcola_video(_cambiate(finte, lambda g: p068c.APERTO_DAL <= g < p068c.VIDEO_DAL))
    assert not np.array_equal(v1["candele"].ema, v3["candele"].ema)
    # il 2016-2024 non vede il 2025-2026
    r1, r2 = p068c.calcola_ricerca(finte), p068c.calcola_ricerca(_cambiate(finte, lambda g: g.year >= 2025))
    for v in p068c.VARIANTI:
        assert r1["anni"][v]["insieme"] == r2["anni"][v]["insieme"]
    monkeypatch.setattr(p068b, "taglia_ny", lambda df, dal, al: df)                       # un taglio dimenticato
    with pytest.raises(SystemExit, match="prova 68c fermata: le barre al giorno dello SPY del periodo del video.*Un taglio non ha "
                                         "funzionato"):
        p068c.calcola_video(finte)
    monkeypatch.setattr(p068c, "controlla_barre_e_azioni", lambda *a: None)              # anche senza quel controllo: i minuti
    with pytest.raises(SystemExit, match="prova 68c fermata: i minuti dello SPY del periodo del video.*Un taglio non ha funzionato"):
        p068c.calcola_video(finte)


def test_con_i_dati_incompleti_il_video_si_ferma(finte):
    tre = {date(2026, 3, 3), date(2026, 3, 4), date(2026, 3, 5)}
    senza_barre = p068b.Fonti(finte.calendario, lambda *a: {k: _solo(x, lambda g: g not in tre) for k, x in finte.giorno(*a).items()},
                              finte.azioni, finte.minuti, finte.scarti)
    with pytest.raises(SystemExit, match="dati incompleti nel periodo del video .dal 1° ottobre 2025.: senza la barra al giorno dello "
                                         "SPY 3 dei 2.. giorni"):
        p068c.calcola_video(senza_barre)
    senza_riscaldamento = p068b.Fonti(finte.calendario, finte.giorno, finte.azioni,
                                      lambda *a: (_solo(finte.minuti(*a)[0], lambda g: g.month != 10 or g.year != 2025),
                                                  finte.minuti(*a)[1]), finte.scarti)
    with pytest.raises(SystemExit, match="senza le candele dello SPY 2. dei 2.. giorni del calendario .il primo 2025-10-01"):
        p068c.calcola_video(senza_riscaldamento)


# --- il programma intero -----------------------------------------------------------------------------------------------------------------
def _date(x) -> set:
    return {pd.Timestamp(g).date() for g in x}


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch, finte):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068c, "RISULTATI", tmp_path / "P068c_risultati.md")
    monkeypatch.setattr(p068c, "fonti_vere", lambda: finte)
    serie_prima = sorted(x.name for x in (p001.QUI / "serie").iterdir())
    tenuto = {}
    monkeypatch.setattr(p068c, "calcola", lambda finta=False: tenuto.setdefault(
        "c", {**p068c.calcola_con(p068c.fonti_vere(), p068c.ADESSO_FINTO), "adesso": p068c.ADESSO_FINTO}))
    p068c.main()
    c = tenuto["c"]
    ric, vid, nuo = c["ric"], c["video"], c["nuovi"]
    # i periodi e i tagli: le fonti finte danno tutti gli anni, il programma tiene solo i suoi
    assert min(_date(vid["candele"].giorno)) == date(2025, 10, 1) and max(_date(vid["candele"].giorno)) == date(2026, 9, 11)
    assert vid["giorni"][0] == date(2025, 11, 10) and vid["giorni"][-1] == date(2026, 9, 11) and vid["prima"] == date(2025, 11, 7)
    assert vid["parte"][0] == date(2026, 2, 10) and vid["parte"][-1] == date(2026, 5, 29) and vid["prima_p"] == date(2026, 2, 9)
    assert nuo["cal"][0] == date(2026, 10, 1) and nuo["fine"] == date(2026, 12, 4) and min(_date(nuo["candele"].giorno)) == date(2026, 10, 1)
    assert ric["giorni"][0] == date(2016, 2, 1) and ric["giorni"][-1] == date(2024, 12, 31)
    tutti = _date(vid["candele"].giorno) | _date(nuo["candele"].giorno)
    for lett in (vid["letture"], vid["letture_p"], nuo["letture"]):
        for x in lett.values():
            tutti |= _date(x["ops"]["giorno"])
            for k in x["conti"].values():
                tutti |= _date(k["rendimenti"].index)
    tutti |= _date(vid["tenere"]["r"].index) | _date(vid["tenere_p"]["r"].index) | _date(nuo["tenere"]["r"].index)
    assert not any(p068c.vietato(g) for g in tutti) and max(tutti) == date(2026, 12, 4)
    assert len(vid["tenere"]["r"]) == len(vid["giorni"]) and nuo["tenere"]["giorni"] == len(nuo["cal"])     # dall'apertura del 1° ottobre
    for v in p068c.VARIANTI:
        x = vid["letture"][v]
        # le operazioni sono quelle della prova 68 sulle stesse candele, dal 10 novembre 2025
        o, _ = p068.operazioni(vid["candele"], p068.chiusure(None), v, p068c.VIDEO_DAL)    # (l'asta cambia i prezzi, non il numero)
        assert len(o) == len(vid["ops"][v][0]) == len(x["ops"]) > 0 and _date(x["ops"]["giorno"]) <= set(vid["giorni"])
        assert x["letture"]["tutte"]["n"] == len(x["ops"]) == x["st"]["senza costi"]["operazioni"]
        senza = x["conti"]["senza costi"]
        if senza["chiuso"] is None:                                           # senza costi il conto è la somma dei dollari di un contratto
            assert senza["valori"].iloc[-1] == pytest.approx(10_000 + x["ops"]["dollari"].sum())
        es = x["st"]["costi di un future ES"]
        assert es["costi"] == pytest.approx(17 * es["operazioni"]) and es["commissioni"] == pytest.approx(4.5 * es["operazioni"])
        assert x["st"]["costi del video"]["costi"] == pytest.approx(3 * x["st"]["costi del video"]["operazioni"])
        for k in p068c.VERSIONI:                                               # i costi tolgono, non aggiungono
            n = x["st"][k]["operazioni"]
            assert x["conti"][k]["operazioni"]["netto"].sum() <= x["conti"]["senza costi"]["operazioni"]["netto"].iloc[:n].sum() + 1e-9
        assert list(ric["anni"][v]) == [*range(2016, 2025), "insieme"]
        assert sum(ric["anni"][v][a]["n"] for a in range(2016, 2025)) == ric["anni"][v]["insieme"]["n"] == len(ric["ops"][v][0])
        assert vid["anni"][v]["n"] == len(x["ops"]) and vid["anni"][v]["sedute"] == len(vid["giorni"])
    testo = (tmp_path / "P068c_risultati.md").read_text()
    for pezzo in ("# Prova 68c — risultati", "ambiguità chiuse così", "Quelle della prova 68", "## In breve", "La previsione scritta prima",
                  "| Operazioni | 174 | 450-650 |", "## I dati", "ne mancano 3", "## Il periodo del video (2025-11-10 - 2026-09-11)",
                  "| Guadagno | +200.1% |", "costi di un future ES", "costi dello SPY", "Tenere lo SPY", "Sharpe alla TradingView",
                  "Il filo più lungo di vincite / di perdite | 5 / 4 |", "Guadagno medio a operazione (dollari) | +115 |",
                  "Il conto si ferma", "Operazioni per seduta", "sedute con almeno un'operazione", "in punti dell'indice",
                  "raggruppato per giorno", "Comprate contro vendute", "Per ora del giorno", "Per mese",
                  "### La leva che servirebbe", "## La parte dal 2026-02-10 al 2026-05-29", "## I giorni nuovi, da leggere",
                  "## Il 2016-2024 per anno", "| 2016 |", "| **2016-2024 insieme** |", "| **Il periodo del video** (2025-11-10 - 2026-09-11) |",
                  "## Cosa vuol dire (scritto prima)", "Nel conto: 3 prove", "I tagli controllati"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo and "P068b_" not in testo
    assert sorted(x.name for x in (p001.QUI / "serie").iterdir()) == serie_prima     # nessuna serie salvata


def test_senza_dati_ci_si_ferma_con_il_nome_della_68c(tmp_path, monkeypatch, finte):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068c, "RISULTATI", tmp_path / "P068c_risultati.md")

    def cal_rotto(*a, **k):
        raise ConnectionError("il calendario non risponde")
    monkeypatch.setattr(alpaca, "calendario", cal_rotto)
    for nome in ("barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("prima ci si ferma"))
    with pytest.raises(SystemExit, match="^prova 68c fermata: il calendario dei giorni di borsa di Alpaca .dal 2016-01-01 al 2024-12-31"):
        p068c.main()
    monkeypatch.setattr(p068c, "fonti_vere", lambda: p068b.Fonti(finte.calendario, finte.giorno, finte.azioni,
                                                                  lambda *a: (None, {}), finte.scarti))
    with pytest.raises(SystemExit, match="^prova 68c fermata: nessuna barra al minuto dello SPY nel 2016-2024"):
        p068c.main()
    monkeypatch.setattr(p068c, "fonti_vere", lambda: p068b.Fonti(lambda dal, al: finte.calendario(dal, al).iloc[3:], finte.giorno,
                                                                  finte.azioni, finte.minuti, finte.scarti))
    with pytest.raises(SystemExit, match="^prova 68c fermata: il calendario dei giorni di borsa comincia il 2016-01-07"):
        p068c.main()                                                      # una fermata della prova 68, con il nome della 68c
    assert not (tmp_path / "P068c_risultati.md").exists()


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(p068c, "RISULTATI", tmp_path / "P068c_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for modulo, nomi in ((p068c, ("fonti_vere", "scarica", "giorno_vero", "azioni_vere", "minuti_veri")),
                         (p068b, ("fonti_vere", "aspetta_fuori_dagli_ordini", "scarica", "calendario_vero")),
                         (p068, ("dtb3", "fonti_vere", "aspetta_fuori_dagli_ordini", "scarica")),
                         (p027, ("aspetta_fuori_dagli_ordini",)),
                         (alpaca, ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu", "_get"))):
        for nome in nomi:
            monkeypatch.setattr(modulo, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    serie_prima = sorted(x.name for x in (p001.QUI / "serie").iterdir())
    p068c.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert all(n in out for n in ("video A", "video B", "parte A", "nuovi B", "2016-2024 A", "leva", "esito"))
    assert not (tmp_path / "P068c_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (p001.QUI / "serie").iterdir()) == serie_prima


def test_i_testi_della_leva_e_dell_esito():
    g = date(2025, 11, 10)
    sale = ops_di([(g, 1, 600.0, 660.0), (g, 1, 660.0, 726.0)])
    misto = ops_di([(g, 1, 600.0, 660.0), (g, -1, 600.0, 630.0)])            # +10% e −5%: il massimo con la leva 5 è +12,5%
    righe = p068c.righe_leva({"A": p068c.leva(sale), "B": p068c.leva(misto)})
    assert "servirebbe una leva di **7.3** volte il conto" in righe[0] and "ne servirebbero 0.3 per i +20'010" in righe[0]
    assert "il massimo è +12.5% con una leva di 5.0" in righe[1] and "vale circa 30 volte il conto, nel video circa 38" in righe[1]
    assert "ne servirebbero 1.3 per i +20'010" in righe[1]                    # un contratto senza costi: 500 × (60 − 30) = 15'000

    def lett(pb, t, tg):
        return {"letture": {"tutte": {"n": 500, "pb": pb, "t": t, "t_giorni": tg}}}
    testo = p068c.righe_esito({"letture": {"A": lett(1.5, 2.4, 2.2), "B": lett(1.5, 2.4, 1.6)}})
    assert "**Variante A**: nel periodo del video guadagna prima dei costi con un t di almeno 2" in testo[0]
    assert "si scrive un'idea nuova" in testo[0] and "i numeri del video non vengono dalle regole mostrate" in testo[1]
    assert "t per operazione 2.40, raggruppato per giorno 1.60" in testo[1]
