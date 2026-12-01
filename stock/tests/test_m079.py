"""La misura 79 (IEX contro tutte le borse): la candela con le due fonti e i conteggi (direzione, segnale, stop, riferimento), il
controllo contro il diario, la simulazione dell'uscita (stop, obiettivo, tutti e due nella stessa barra, apertura oltre, chiusura delle
15:54), la differenza per giorno e il t, il segnale della prova 45 (il segno, la barra delle 12:29 nella chiusura anticipata, la chiusura
di ieri), e il programma intero con dati finti, senza rete e senza scrivere file."""
import json
import math
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stock.avanti import avanti as av
from stock.dati import alpaca
from stock.prove import m079

NY = "America/New_York"
APERTURA = pd.Timestamp("2026-11-09 09:30", tz=NY)


def _minuti(prezzi, inizio="2026-11-09 09:30", largo=0.1):
    idx = pd.date_range(pd.Timestamp(inizio, tz=NY), periods=len(prezzi), freq="min").tz_convert("UTC")
    return pd.DataFrame({"open": prezzi, "high": [p + largo for p in prezzi], "low": [p - largo for p in prezzi], "close": prezzi},
                        index=pd.DatetimeIndex(idx, name="t"))


def _barre(righe):
    """Barre a mano: {ora di New York: (open, high, low, close)}."""
    idx = pd.DatetimeIndex([pd.Timestamp(t, tz=NY).tz_convert("UTC") for t in righe], name="t")
    v = list(righe.values())
    return pd.DataFrame({"open": [x[0] for x in v], "high": [x[1] for x in v], "low": [x[2] for x in v], "close": [x[3] for x in v]},
                        index=idx)


# --- la candela con le due fonti --------------------------------------------------------------------------------------------------------
def test_direzione_opposta_con_le_due_fonti():
    sip = _minuti([100 + 0.01 * i for i in range(20)])
    iex = _minuti([100 - 0.01 * i for i in range(20)])
    c_s, c_i = av.candela(sip, APERTURA), av.candela(iex, APERTURA)
    p_s, p_i = av.piano(c_s, 100_000), av.piano(c_i, 100_000)
    r = m079.confronta(c_i, c_s, p_i, p_s)
    assert (r["lato_iex"], r["lato_sip"], r["cambio"]) == ("sell", "buy", "direzione")
    assert r["stop_pb"] is None                       # con lati opposti lo stop non si confronta
    assert r["rif_pb"] == pytest.approx(abs((100 - 0.14) / (100 + 0.14) - 1) * 1e4) and r["rif_diverso"]


def test_segnale_che_manca_o_piatto_con_una_fonte():
    sip = _minuti([100 + 0.01 * i for i in range(20)])
    c_s = av.candela(sip, APERTURA)
    p_s = av.piano(c_s, 100_000)
    iex_senza_prima = sip.iloc[1:]
    assert av.candela(iex_senza_prima, APERTURA) is None
    r = m079.confronta(None, c_s, None, p_s)
    assert r["cambio"] == "segnale" and r["rif_pb"] is None
    assert m079.perche_manca(None, None) == "candela mancante"
    piatta = _minuti([100.0] * 20)
    c_p = av.candela(piatta, APERTURA)
    assert av.piano(c_p, 100_000) is None and m079.perche_manca(c_p, None) == "candela piatta"
    assert m079.confronta(c_p, c_s, None, p_s)["cambio"] == "segnale"
    assert m079.confronta(None, None, None, None)["cambio"] is None


def test_stop_diverso_con_lo_stesso_lato():
    sip = _minuti([100 + 0.01 * i for i in range(20)], largo=0.10)
    iex = _minuti([100 + 0.01 * i for i in range(20)], largo=0.05)     # IEX vede meno scambi: minimo più alto, stop più stretto
    c_s, c_i = av.candela(sip, APERTURA), av.candela(iex, APERTURA)
    p_s, p_i = av.piano(c_s, 100_000), av.piano(c_i, 100_000)
    r = m079.confronta(c_i, c_s, p_i, p_s)
    assert r["cambio"] is None and r["stop_diverso"]
    assert r["stop_pb"] == pytest.approx(abs(99.95 / 99.9 - 1) * 1e4)
    assert r["stop_verso_pb"] > 0                    # stop di IEX più vicino al prezzo
    assert r["rif_pb"] == pytest.approx(0) and not r["rif_diverso"]
    # in vendita lo stop è il massimo: un massimo più basso con IEX è più vicino al prezzo, positivo anche lui
    v_s = av.piano(av.candela(_minuti([100 - 0.01 * i for i in range(20)], largo=0.10), APERTURA), 100_000)
    v_i = av.piano(av.candela(_minuti([100 - 0.01 * i for i in range(20)], largo=0.05), APERTURA), 100_000)
    assert m079.confronta(None, None, v_i, v_s)["stop_verso_pb"] > 0


# --- il controllo contro il diario ------------------------------------------------------------------------------------------------------
def test_controllo_contro_il_diario():
    p = {"lato": "buy", "stop": 99.9, "obiettivo": 102.54, "riferimento": 100.14, "quantita": 97}
    assert m079.controllo({"lato": "buy", "stop": 99.9, "riferimento": 100.14}, p) == ([], False)
    assert m079.controllo({"lato": "buy", "stop": 99.904, "riferimento": 100.14005}, p) == ([], False)    # entro le tolleranze
    diversi, _ = m079.controllo({"lato": "sell", "stop": 99.8, "riferimento": 100.2}, p)
    assert diversi[0] == "lato (diario sell, rifatto buy)"
    assert diversi[1] == f"stop (di {abs(99.9 / 99.8 - 1) * 1e4:.1f} pb)" and diversi[2].startswith("riferimento (di ")
    # il saltato del diario (senza lato) e il piano nullo rifatto sono uguali; un lato scritto e un piano nullo no
    assert m079.controllo({"lato": float("nan"), "stop": float("nan"), "riferimento": float("nan")}, None) == ([], False)
    assert m079.controllo({"lato": "buy", "stop": 99.9, "riferimento": 100.14}, None)[0] == ["lato (diario buy, rifatto nessuno)"]
    # ordine rifiutato: il diario non ha stop né riferimento, si prendono dal file del giorno e si contano
    riga = {"lato": "buy", "stop": float("nan"), "riferimento": float("nan")}
    assert m079.controllo(riga, p, {"stop": 99.9, "riferimento": 100.14}) == ([], True)
    assert m079.controllo(riga, p, {"stop": 99.0, "riferimento": 100.14})[0][0].startswith("stop (di ")
    assert m079.controllo(riga, p, None) == ([], False)


# --- la simulazione dell'uscita ---------------------------------------------------------------------------------------------------------
INGRESSO = pd.Timestamp("2026-11-09 09:45", tz=NY)
FINE = pd.Timestamp("2026-11-09 15:55", tz=NY)
COMPRA = {"lato": "buy", "stop": 99.0, "obiettivo": 110.0}
VENDI = {"lato": "sell", "stop": 101.0, "obiettivo": 90.0}


def _con_coda(righe, ultima=(100.0, 100.2, 99.8, 100.3)):
    """Le barre date più una calma fino alla barra delle 15:54 (chiusura 100,3) e una barra delle 15:55 da non guardare."""
    tutte = {"2026-11-09 09:44": (100, 100, 100, 100), **righe, "2026-11-09 15:54": ultima,
             "2026-11-09 15:55": (100.0, 200.0, 1.0, 50.0)}
    return _barre(tutte)


def test_uscita_allo_stop():
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 09:46": (100.2, 100.3, 98.9, 99.2)})
    r = m079.simula(COMPRA, b, INGRESSO, FINE)
    assert r["come"] == "stop" and r["pb"] == pytest.approx((99.0 / 100.0 - 1) * 1e4)


def test_uscita_all_obiettivo_e_in_vendita():
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 10:30": (105.0, 110.5, 104.0, 108.0)})
    r = m079.simula(COMPRA, b, INGRESSO, FINE)
    assert r["come"] == "obiettivo" and r["pb"] == pytest.approx(1000.0)
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 11:00": (95.0, 96.0, 89.5, 91.0)})
    r = m079.simula(VENDI, b, INGRESSO, FINE)
    assert r["come"] == "obiettivo" and r["pb"] == pytest.approx(-(90.0 / 100.0 - 1) * 1e4)


def test_stop_e_obiettivo_nella_stessa_barra_vale_lo_stop():
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 12:00": (100.0, 111.0, 98.0, 105.0)})
    assert m079.simula(COMPRA, b, INGRESSO, FINE)["come"] == "stop"
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 12:00": (100.0, 102.0, 89.0, 95.0)})
    r = m079.simula(VENDI, b, INGRESSO, FINE)
    assert r["come"] == "stop" and r["pb"] == pytest.approx(-(101.0 / 100.0 - 1) * 1e4)


def test_apertura_gia_oltre_lo_stop_o_l_obiettivo():
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 13:00": (98.0, 98.5, 97.0, 98.2)})
    r = m079.simula(COMPRA, b, INGRESSO, FINE)
    assert r["come"] == "apertura oltre lo stop" and r["pb"] == pytest.approx(-200.0)
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2), "2026-11-09 13:00": (89.0, 89.5, 88.0, 89.2)})
    r = m079.simula(VENDI, b, INGRESSO, FINE)
    assert r["come"] == "apertura oltre l'obiettivo" and r["pb"] == pytest.approx(1100.0)
    # la barra delle 9:45 che si apre già oltre lo stop: si esce all'ingresso, 0 pb
    b = _con_coda({"2026-11-09 09:45": (98.5, 99.0, 98.0, 98.7)})
    r = m079.simula(COMPRA, b, INGRESSO, FINE)
    assert r["come"] == "apertura oltre lo stop" and r["pb"] == pytest.approx(0.0)


def test_chiusura_della_barra_delle_15_54_e_senza_ingresso():
    b = _con_coda({"2026-11-09 09:45": (100.0, 100.5, 99.5, 100.2)})
    r = m079.simula(COMPRA, b, INGRESSO, FINE)          # la barra delle 15:55 (che crolla) non si guarda
    assert r["come"] == "chiusura" and r["pb"] == pytest.approx(30.0) and not r["senza_ultima"]
    r = m079.simula(VENDI, b, INGRESSO, FINE)
    assert r["come"] == "chiusura" and r["pb"] == pytest.approx(-30.0)
    senza = b[b.index != pd.Timestamp("2026-11-09 15:54", tz=NY).tz_convert("UTC")]
    r = m079.simula(COMPRA, senza, INGRESSO, FINE)
    assert r["come"] == "chiusura" and r["pb"] == pytest.approx(20.0) and r["senza_ultima"]
    assert m079.simula(None, b, INGRESSO, FINE) == {"pb": 0.0, "come": "nessuna operazione", "senza_ultima": False}
    assert m079.simula(COMPRA, b.iloc[2:], INGRESSO, FINE) is None          # manca la barra delle 9:45


# --- la differenza per giorno e il t ----------------------------------------------------------------------------------------------------
def test_differenza_per_giorno_e_t():
    ops = [{"giorno": "2026-11-09", "pb_iex": 10.0, "pb_sip": 4.0}, {"giorno": "2026-11-09", "pb_iex": -2.0, "pb_sip": 0.0},
           {"giorno": "2026-11-10", "pb_iex": 0.0, "pb_sip": 5.0}, {"giorno": "2026-11-11", "pb_iex": 3.0, "pb_sip": 1.0}]
    d = m079.differenze_per_giorno(ops)
    assert list(d.index) == ["2026-11-09", "2026-11-10", "2026-11-11"]
    assert list(d) == pytest.approx([4.0, -5.0, 2.0])
    x = np.array([4.0, -5.0, 2.0])
    assert m079.t_di(d.to_numpy()) == pytest.approx(x.mean() / (x.std(ddof=1) / math.sqrt(3)))
    assert math.isnan(m079.t_di([1.0])) and math.isnan(m079.t_di([2.0, 2.0]))
    assert m079.differenze_per_giorno([]).empty


# --- la prova 45 ------------------------------------------------------------------------------------------------------------------------
def test_segno_del_segnale_della_prova_45():
    r = m079.segnale_45(100.0, 100.5, 99.8)
    assert (r["lato_iex"], r["lato_sip"], r["cambio"]) == ("buy", "sell", "segno")
    assert r["diff_pb"] == pytest.approx((0.005 + 0.002) * 1e4)
    r = m079.segnale_45(100.0, 100.5, 100.4)
    assert r["cambio"] is None and r["diff_pb"] == pytest.approx(10.0)
    assert m079.segnale_45(100.0, None, 100.4)["cambio"] == "segnale"
    assert m079.segnale_45(100.0, 100.0, 100.4)["cambio"] == "segnale"          # r = 0 con IEX: niente
    assert m079.segnale_45(None, 100.5, 100.4)["cambio"] is None


def test_barra_del_segnale_e_chiusura_anticipata():
    assert m079.inizio_barra_del_segnale(pd.Timestamp("2026-11-25 16:00", tz=NY)) == pd.Timestamp("2026-11-25 15:29", tz=NY)
    assert m079.inizio_barra_del_segnale(pd.Timestamp("2026-11-27 13:00", tz=NY)) == pd.Timestamp("2026-11-27 12:29", tz=NY)
    # le barre di Alpaca comprendono le ore fuori seduta: nel giorno corto c'è anche una barra delle 15:29, da non usare
    b = _barre({"2026-11-27 12:28": (1, 1, 1, 590.0), "2026-11-27 12:29": (1, 1, 1, 591.0), "2026-11-27 12:59": (1, 1, 1, 592.0),
                "2026-11-27 13:05": (1, 1, 1, 593.0), "2026-11-27 15:29": (1, 1, 1, 594.0)})
    assert m079.chiusura_della_barra(b, pd.Timestamp("2026-11-27 12:29", tz=NY)) == 591.0
    # la chiusura di ieri, se ieri era il giorno corto: l'ultima barra prima delle 13:00
    assert m079.ultima_chiusura(b, pd.Timestamp("2026-11-27 13:00", tz=NY)) == 592.0
    assert m079.ultima_chiusura(b, pd.Timestamp("2026-11-28 13:00", tz=NY)) is None


# --- il programma con una fonte finta di prova ------------------------------------------------------------------------------------------
class FonteDiProva:
    def __init__(self, barre):
        self.barre_per = barre                 # {(feed, simbolo): DataFrame}
        self.chieste = []

    def calendario(self, inizio, fine):
        giorni = [date(2026, 11, d) for d in (6, 9, 24, 25, 27, 30)]
        chiusure = {date(2026, 11, 27): "13:00"}
        return pd.DataFrame({"apertura": [pd.Timestamp(f"{g} 09:30", tz=NY) for g in giorni],
                             "chiusura": [pd.Timestamp(f"{g} {chiusure.get(g, '16:00')}", tz=NY) for g in giorni]},
                            index=pd.Index(giorni, name="data"))

    def barre(self, simboli, inizio, fine, feed):
        self.chieste.append((feed, tuple(simboli), inizio, fine))
        out = {}
        for s in simboli:
            df = self.barre_per.get((feed, s), alpaca.barre_da_righe([]))
            out[s] = df[(df.index >= inizio.tz_convert("UTC")) & (df.index <= fine.tz_convert("UTC"))]
        return out


@pytest.fixture
def diari(tmp_path, monkeypatch):
    (tmp_path / "giorni").mkdir()
    pd.DataFrame([{"giorno": "2026-11-09", "simbolo": "AAA", "lato": "sell", "stop": 100.1, "riferimento": 99.86, "nota": ""},
                  {"giorno": "2026-11-09", "simbolo": "BBB", "lato": "", "stop": "", "riferimento": "",
                   "nota": "saltato: candela mancante o piatta"},
                  {"giorno": "2099-01-02", "simbolo": "AAA", "lato": "buy", "stop": 1, "riferimento": 1, "nota": ""}]
                 ).to_csv(tmp_path / "diario.csv", index=False)
    pd.DataFrame([{"giorno": "2026-11-27", "simbolo": "VOO", "copertura_del": "2026-11-25", "copertura": "sotto zero"},
                  {"giorno": "2026-11-30", "simbolo": "VOO", "copertura_del": "2026-11-27", "copertura": "sopra zero"}]
                 ).to_csv(tmp_path / "gamma_diario.csv", index=False)
    (tmp_path / "giorni" / "2026-11-09.json").write_text(json.dumps({"giorno": "2026-11-09", "valore_conto": 100_000.0, "ordini": []}))
    monkeypatch.setattr(m079, "DIARIO", tmp_path / "diario.csv")
    monkeypatch.setattr(m079, "DIARIO_GAMMA", tmp_path / "gamma_diario.csv")
    monkeypatch.setattr(m079, "GIORNI", tmp_path / "giorni")
    return tmp_path


def test_programma_su_dati_di_prova(diari):
    giornata = 386                                                 # dalle 9:30 alle 15:55 compresa
    sip_a = _minuti([100 + 0.01 * i for i in range(giornata)])     # sale: acquisto, poi l'obiettivo
    iex_a = _minuti([100 - 0.01 * i for i in range(15)])           # scende con IEX: vendita (lato del diario)
    sip_b = _minuti([100 - 0.01 * i for i in range(giornata)])
    iex_b = _minuti([100 - 0.01 * i for i in range(15)]).iloc[1:]  # IEX senza la barra delle 9:30: candela mancante
    spy = {("sip", "SPY"): _barre({"2026-11-25 15:59": (1, 1, 1, 600.0), "2026-11-27 12:29": (1, 1, 1, 603.0),
                                   "2026-11-27 12:59": (1, 1, 1, 606.0), "2026-11-27 15:29": (1, 1, 1, 1.0),
                                   "2026-11-30 15:29": (1, 1, 1, 605.0)}),
           ("iex", "SPY"): _barre({"2026-11-27 12:29": (1, 1, 1, 599.0), "2026-11-30 15:29": (1, 1, 1, 604.0)})}
    fonte = FonteDiProva({("sip", "AAA"): sip_a, ("iex", "AAA"): iex_a, ("sip", "BBB"): sip_b, ("iex", "BBB"): iex_b, **spy})
    c = m079.calcola(fonte, date(2026, 12, 1))
    cp = {x["simbolo"]: x for x in c["candela"]["coppie"]}
    assert set(cp) == {"AAA", "BBB"}                              # il giorno del 2099 non è finito: fuori
    a, b = cp["AAA"], cp["BBB"]
    assert a["cambio"] == "direzione" and (a["lato_iex"], a["lato_sip"]) == ("sell", "buy")
    assert a["controllo"] == [] and b["controllo"] == []            # il demo ha visto le stesse barre di IEX
    assert b["cambio"] == "segnale" and b["perche_iex"] == "candela mancante" and b["lato_sip"] == "sell"
    # AAA: con il piano di IEX (vendita, stop 100,1) la barra delle 9:45 si apre già oltre lo stop; con tutte le borse l'obiettivo
    assert a["come_iex"] == "apertura oltre lo stop" and a["pb_iex"] == pytest.approx(0.0)
    p_sip = av.piano(av.candela(sip_a, APERTURA), 100_000)
    assert a["come_sip"] == "obiettivo" and a["pb_sip"] == pytest.approx((p_sip["obiettivo"] / 100.15 - 1) * 1e4)
    # BBB: senza piano con IEX (0 pb); con tutte le borse una vendita che arriva all'obiettivo
    v_sip = av.piano(av.candela(sip_b, APERTURA), 100_000)
    assert b["pb_iex"] == 0.0 and b["come_iex"] == "nessuna operazione"
    assert b["come_sip"] == "obiettivo" and b["pb_sip"] == pytest.approx(-(v_sip["obiettivo"] / 99.85 - 1) * 1e4)
    d = m079.differenze_per_giorno([{"giorno": "2026-11-09", "pb_iex": x["pb_iex"], "pb_sip": x["pb_sip"]} for x in cp.values()])
    assert d.loc["2026-11-09"] == pytest.approx(-a["pb_sip"] - b["pb_sip"])
    numeri, elenchi = m079.righe_candela(c["candela"])
    assert "**IEX cambia la decisione in 2 casi su 2** (direzione 1, segnale 1)" in numeri[0]
    assert "uguali in tutto 2 su 2" in numeri[1]
    assert "2026-11-09 AAA (sell / buy)" in elenchi[0] and "2026-11-09 BBB (candela mancante / c'è)" in elenchi[1]
    # la prova 45: il 27 (chiusura alle 13:00) con la barra delle 12:29; il 30 con ieri il giorno corto (ultima barra 12:59)
    g = {x["giorno"]: x for x in c["gamma"]["giorni"]}
    assert g["2026-11-27"]["barra"] == "12:29" and g["2026-11-27"]["corta"]
    assert g["2026-11-27"]["cambio"] == "segno"                   # IEX 599 contro 600 (vendita), tutte le borse 603 (acquisto)
    assert g["2026-11-27"]["diff_pb"] == pytest.approx((599 / 600 - 603 / 600) * 1e4)
    assert g["2026-11-30"]["ieri"] == "2026-11-27" and g["2026-11-30"]["cambio"] is None
    assert g["2026-11-30"]["diff_pb"] == pytest.approx((604 / 606 - 605 / 606) * 1e4)
    n_g, e_g = m079.righe_gamma(c["gamma"])
    assert "IEX cambia la decisione in 1 casi su 2" in n_g[0] and "2026-11-27 (barra delle 12:29)" in n_g[3]
    assert "2026-11-27 SPY (sell / buy, copertura sotto zero)" in e_g[0]


def test_niente_prezzi_nei_risultati(diari):
    """I testi dei risultati non contengono i prezzi delle barre di prova (solo differenze, conteggi, pb)."""
    sip_a = _minuti([123.45 + 0.01 * i for i in range(386)])
    fonte = FonteDiProva({("sip", "AAA"): sip_a, ("iex", "AAA"): sip_a.iloc[:15], ("sip", "BBB"): sip_a, ("iex", "BBB"): sip_a})
    c = m079.calcola(fonte, date(2026, 12, 1))
    n, e = m079.righe_candela(c["candela"])
    testo = "\n".join(n + e)
    assert "123.4" not in testo and "123,4" not in testo


def test_finta_gira_senza_rete_e_non_scrive(tmp_path, monkeypatch, capsys):
    def niente_rete(*a, **k):
        raise AssertionError("niente rete nella prova finta")
    monkeypatch.setattr(alpaca, "_get", niente_rete)
    monkeypatch.setattr(m079, "RISULTATI", tmp_path / "M079_risultati.md")
    m079.main(finta=True)
    assert not (tmp_path / "M079_risultati.md").exists()
    uscita = capsys.readouterr().out
    assert uscita.startswith("PROVA LOCALE") and "La prima candela" in uscita and "La prova 45" in uscita
    assert len(uscita.splitlines()) <= 20
