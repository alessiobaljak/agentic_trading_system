"""La prova 67 (lo sconto dei fondi chiusi, z a 252 sedute, venduto PCEF) senza rete: l'elenco (tre lettere, le parole, i comunali), il
valore netto del Nasdaq (la forma vera della risposta, il simbolo che non esiste, i tentativi e la fermata), l'archivio fuori dal
repository e la ripresa, lo z e i filtri fatti a mano con i soli dati fino a T−1, la scelta dei 20 con la tenuta nel 40%, il conto fatto a
mano (ingresso, pesi esatti ogni mese, prestito e contanti per giorno di calendario, chiusura finale con i costi, il fondo sparito e il
posto vuoto), i costi doppi e il prestito al 3%, lo scarto misurato, la scala, i controlli dei dati e le fermate, e il programma intero su
dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca
from stock.prove import p001, p067
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

PB = 1e-4
TASSI = pd.Series(3.6, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
IB = dict(per_azione=0.005, minima=1.0, massima_percentuale=0.01)


def ib(n: int, prezzo: float, volte: float = 1.0) -> float:
    """Interactive Brokers «fisso» fatto a mano: 0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore."""
    return volte * min(max(1.0, 0.005 * n), 0.01 * n * prezzo)


@pytest.fixture(scope="module")
def finti():
    """I dati finti già preparati (una volta per tutti i test): fonti, dati, segnali, decisioni."""
    f = p067.fonti_finte()
    righe, _ = f.elenco()
    candidati = p067.scegli_dall_elenco(righe)[0]
    nav = {s: f.valore_netto(s) for s in candidati if f.valore_netto(s) is not None}
    fondi = {s: f.yahoo(s) for s in nav if f.yahoo(s) is not None}
    d = p067.prepara(f.yahoo("SPY"), f.yahoo("PCEF"), fondi, nav)
    sig = p067.segnali(d)
    giorni = sorted(g for g in p067.ultimi_del_mese(d["cal"]) if p067.PRIMA_DECISIONE <= g < p067.FINO)
    return {"f": f, "nav": nav, "fondi": fondi, "d": d, "sig": sig, "giorni": giorni,
            "dec": p067.decidi(d["cal"], giorni, sig, d["px"])}


# --- l'elenco ----------------------------------------------------------------------------------------------------------------------------
def test_l_elenco_tre_lettere_le_parole_e_i_comunali():
    righe = [{"symbol": "AAA", "name": "Alpha Income Fund"}, {"symbol": "BBB", "name": "Beta OPPORTUNITIES trust"},
             {"symbol": "CCC", "name": "Gamma Community Portfolio"}, {"symbol": "DDD", "name": "Delta Municipal Fund"},
             {"symbol": "EEE", "name": "Epsilon Muni Value Trust"}, {"symbol": "FFF", "name": "Zeta MuniYield Quality Fund"},
             {"symbol": "GGG", "name": "Eta Tax-Free Income Fund"}, {"symbol": "HHH", "name": "Theta Tax Exempt Securities"},
             {"symbol": "III", "name": "Iota Taxable Municipal Bond Trust"}, {"symbol": "JJJ", "name": "Kappa Tax-Managed Income Fund"},
             {"symbol": "KKK", "name": "Lambda Munich Re Income Fund"}, {"symbol": "LLLL", "name": "Mu Income Fund"},
             {"symbol": "MM", "name": "Nu Income Fund"}, {"symbol": "NN^A", "name": "Xi Income Fund Preferred"},
             {"symbol": "OOO", "name": "Omicron Corp Common Stock"}, {"symbol": "SPY", "name": "SPDR S&P 500 ETF Trust"},
             {"symbol": "PPP", "name": "Pi Tax Free Fund"}, {"symbol": "QQQ", "name": "Invesco QQQ Trust"}]
    candidati, conta, nomi, attaccati = p067.scegli_dall_elenco(righe)
    assert candidati == ["AAA", "BBB", "CCC", "JJJ", "KKK", "QQQ"]          # «Community» e «Munich» non sono «Muni»; Tax-Managed resta
    assert conta["comunali"] == 7 and conta["non di tre lettere"] == 3 and conta["senza le parole del nome"] == 1
    assert conta["lo SPY o PCEF"] == 1 and conta["candidati"] == 6
    assert attaccati == ["FFF"]                                             # fuori solo per la lettura di «Muni» attaccato
    assert nomi["BBB"] == "Beta OPPORTUNITIES trust"
    assert p067.motivo_fuori("PCEF", "Invesco CEF Income Composite ETF") == "non di tre lettere"


# --- il valore netto del Nasdaq ---------------------------------------------------------------------------------------------------------
RISPOSTA = {"data": {"symbol": "XPDIX", "totalRecords": 4, "tradesTable": {
    "asOf": None, "headers": {"date": "Date", "close": "Close/Last", "adjustedClose": "Adjusted Close"},
    "rows": [{"date": "12/31/2024", "close": "17.12", "volume": "N/A", "adjustedClose": "12.7231"},
             {"date": "12/30/2024", "close": "$1,017.13", "volume": "N/A", "adjustedClose": "12.7305"},
             {"date": "01/02/2015", "close": "N/A", "volume": "N/A", "adjustedClose": "6.9354"},
             {"date": "01/01/2015", "close": "30.91", "volume": "N/A", "adjustedClose": "6.9399"}]}},
    "message": None, "status": {"rCode": 200, "bCodeMessage": None, "developerMessage": None}}
NON_ESISTE = {"data": None, "message": None,
              "status": {"rCode": 400, "bCodeMessage": [{"code": 1001, "errorMessage": "Symbol not exists."}], "developerMessage": None}}


def test_il_valore_netto_dalla_risposta_del_nasdaq():
    v = p067.leggi_storico(RISPOSTA)
    assert list(v.index) == [date(2015, 1, 1), date(2024, 12, 30), date(2024, 12, 31)]      # la colonna «close», non la rettificata
    assert v.tolist() == [30.91, 1017.13, 17.12]                                             # «$» e virgole tolti, «N/A» fuori
    assert p067.leggi_storico(NON_ESISTE).empty and p067.leggi_storico(None).empty
    monco = {**RISPOSTA, "data": {**RISPOSTA["data"], "totalRecords": 9}}
    with pytest.raises(SystemExit, match="4 righe del valore netto di XPDIX su 9"):
        p067.leggi_storico(monco)


class Risposta:
    def __init__(self, codice, corpo):
        self.status_code, self._corpo, self.reason = codice, corpo, "motivo"

    def json(self):
        if isinstance(self._corpo, Exception):
            raise self._corpo
        return self._corpo


def test_i_tentativi_verso_il_nasdaq_e_la_fermata(monkeypatch):
    pause, chieste = [], []
    monkeypatch.setattr(p067, "pausa", pause.append)
    risposte = [requests.ConnectionError("giù"), Risposta(503, {}), Risposta(200, ValueError("non JSON")), Risposta(200, NON_ESISTE)]

    def get(url, params=None, headers=None, timeout=None):
        chieste.append((url, params, headers))
        r = risposte.pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    monkeypatch.setattr(requests, "get", get)
    assert p067.chiedi_nasdaq(p067.STORICO.format(s="XABCX"), {"a": 1}, "prova") == NON_ESISTE
    assert pause == [0.5, 2.0, 4.0, 8.0] and len(chieste) == 4
    assert "Mozilla" in chieste[0][2]["User-Agent"] and chieste[0][0] == "https://api.nasdaq.com/api/quote/XABCX/historical"
    pause.clear()
    monkeypatch.setattr(requests, "get", lambda *a, **k: Risposta(403, {}))
    with pytest.raises(SystemExit, match="prova 67 fermata: il Nasdaq non risponde .*l'elenco.*6 tentativi.*403"):
        p067.chiedi_nasdaq(p067.SCREENER, {}, "l'elenco")
    assert len(pause) == p067.TENTATIVI_NASDAQ == 6
    monkeypatch.setattr(requests, "get", lambda *a, **k: Risposta(400, NON_ESISTE))             # il 400 con il JSON torna
    assert p067.chiedi_nasdaq("u", {}, "x") == NON_ESISTE


def test_l_archivio_fuori_dal_repository_e_la_ripresa(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    chieste = []

    def chiedi(url, parametri, cosa):
        chieste.append((url, dict(parametri)))
        if "screener" in url:
            return {"data": {"asOf": None, "rows": [{"symbol": "AAA", "name": "Alpha Income Fund"},
                                                    {"symbol": "BBB", "name": "Beta Trust"}]}}
        return RISPOSTA if "XAAAX" in url else NON_ESISTE
    monkeypatch.setattr(p067, "chiedi_nasdaq", chiedi)
    righe, fonte = p067.elenco_vero()
    assert [r["symbol"] for r in righe] == ["AAA", "BBB"] and "scaricato il" in fonte
    assert chieste[0][1] == {"tableonly": "true", "limit": "10000", "download": "true"}
    v = p067.valore_netto_vero("AAA")
    assert v.tolist() == [30.91, 1017.13, 17.12]
    assert chieste[1][1] == {"assetclass": "mutualfunds", "fromdate": "2015-01-01", "todate": "2024-12-31", "limit": "10000"}
    assert p067.valore_netto_vero("BBB") is None                                     # il Nasdaq non lo ha: un file vuoto
    assert (tmp_path / "dati" / "p067" / "valore_netto" / "BBB.csv").exists()
    chieste.clear()
    assert p067.elenco_vero()[0] == righe and p067.valore_netto_vero("AAA").tolist() == v.tolist()
    assert p067.valore_netto_vero("BBB") is None and chieste == []                   # tutto in archivio: nessuna richiesta
    monkeypatch.setattr(p067, "chiedi_nasdaq", lambda *a: {"data": {"rows": []}})
    (tmp_path / "dati" / "p067" / "elenco.csv").unlink()
    with pytest.raises(SystemExit, match="elenco del Nasdaq è arrivato senza righe"):
        p067.elenco_vero()


def barre_yahoo() -> pd.DataFrame:
    """Tre giorni come li dà `yahoo.prezzi` con i frazionamenti: un raggruppamento 1:2 il terzo giorno (prima prezzo e volume di Yahoo
    20 e 1000 riportati al dopo; come scambiati 10 e 2000)."""
    idx = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-06"]).tz_localize("America/New_York")
    return pd.DataFrame({"open": [10.0, 10.5, 22.0], "high": 1.0, "low": 1.0, "close": [10.0, 10.5, 22.0],
                         "volume": [1000.0, 1000.0, 500.0], "rettificata": [19.0, 20.0, 22.0], "dividendo": 0.0,
                         "frazionamento": [1.0, 1.0, 0.5]}, index=idx)


def test_i_prezzi_di_yahoo_i_dollari_scambiati_e_l_archivio(tmp_path, monkeypatch):
    from stock.dati import yahoo
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p067, "pausa", lambda s: None)
    chieste = []

    def prezzi(simbolo, dal, al, frazionamenti=False):
        chieste.append((simbolo, dal, al, frazionamenti))
        if simbolo == "NON":
            r = requests.Response()
            r.status_code = 404
            raise requests.HTTPError("404", response=r)
        if simbolo == "VUO":
            raise KeyError("timestamp")
        return barre_yahoo()
    monkeypatch.setattr(yahoo, "prezzi", prezzi)
    x = p067.yahoo_vero("AAA")
    assert chieste[0] == ("AAA", "2015-01-01", "2024-12-31", True)
    assert list(x.index) == [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)]
    assert x["scambiata"].tolist() == [10.0, 10.5, 22.0] and x["rettificata"].tolist() == [19.0, 20.0, 22.0]
    assert x["dollari"].tolist() == pytest.approx([20_000.0, 21_000.0, 11_000.0])      # la chiusura di Yahoo per il volume di Yahoo
    assert p067.yahoo_vero("NON") is None and p067.yahoo_vero("VUO") is None
    chieste.clear()
    assert p067.yahoo_vero("AAA")["dollari"].tolist() == pytest.approx([20_000.0, 21_000.0, 11_000.0])
    assert p067.yahoo_vero("NON") is None and chieste == []                          # in archivio, anche i simboli che Yahoo non ha

    def rotta(*a, **k):
        raise requests.ConnectionError("Yahoo non risponde")
    monkeypatch.setattr(yahoo, "prezzi", rotta)
    with pytest.raises(SystemExit, match="prova 67 fermata: Yahoo \\(BBB\\).*Yahoo non risponde"):
        p067.yahoo_vero("BBB")
    assert not (tmp_path / "dati" / "p067" / "yahoo" / "BBB.csv.gz").exists()

    def vuota(*a, **k):                                         # lo SPY e PCEF senza dati: non si salvano, un lancio dopo riprova
        raise KeyError("timestamp")
    monkeypatch.setattr(yahoo, "prezzi", vuota)
    for s in ("SPY", "PCEF"):
        assert p067.yahoo_vero(s) is None and not (tmp_path / "dati" / "p067" / "yahoo" / f"{s}.csv.gz").exists()


def test_fuori_solo_per_il_valore_netto_fermo_e_gli_sconti_sospetti(finti):
    d, sig, dec = finti["d"], finti["sig"], finti["dec"]
    c = {"sig": sig, "dati": d, "dec": dec}
    solo = p067.solo_fermo(c)
    assert solo == {"FST": 107}                               # nei dati finti FST ha il valore netto fermo
    riga = {g: k for k, g in enumerate(d["cal"])}
    for s_, n in solo.items():                                  # fatto a mano: prezzo, scambi e z a posto, valore netto fermo
        j = sig["fondi"].index(s_)
        mesi = 0
        for T in dec:
            k = riga[T] - 1
            a = {x: sig["np"][x][k][j] for x in ("S", "z", "cambia", "liq")}
            mesi += (a["S"] >= p067.PREZZO_MINIMO and a["liq"] >= p067.LIQUIDITA_MINIMA and np.isfinite(a["z"])
                     and not a["cambia"] >= p067.QUOTA_CAMBIO)
        assert n == mesi > 0
    p = sig["p"].copy()
    s0 = p.columns[0]
    p.iloc[300, 0] = p.iloc[299, 0] + 0.5                       # un salto finto dello sconto
    sospetti = p067.sconti_sospetti({"sig": {**sig, "p": p}, "dati": d})
    assert any(x.startswith(s0) for x in sospetti)


# --- lo z e i filtri -----------------------------------------------------------------------------------------------------------------------
def test_lo_z_fatto_a_mano():
    p = pd.DataFrame({"A": [0.0, 0.1, -0.1, 0.2, 0.05, np.nan, 0.3]})
    z = p067.z_di(p, storia=4, minimo=3)["A"]
    assert np.isnan(z[0]) and np.isnan(z[1])                                         # meno di 3 valori nelle 4 sedute
    assert z[2] == pytest.approx(-1.0)                                               # media 0, deviazione 0,1
    w = np.array([0.0, 0.1, -0.1, 0.2])
    assert z[3] == pytest.approx((0.2 - w.mean()) / w.std(ddof=1))                  # le 4 sedute fino a t, t compreso
    assert np.isnan(z[5])                                                            # senza p di t niente z
    w = np.array([0.2, 0.05, 0.3])
    assert z[6] == pytest.approx((0.3 - w.mean()) / w.std(ddof=1))                  # 3 valori nelle 4 sedute: basta
    assert p067.z_di(pd.DataFrame({"A": [0.1] * 5}), storia=4, minimo=3)["A"].isna().all()     # deviazione zero: niente z
    assert (p067.STORIA, p067.MINIMO_STORIA, p067.SEDUTE_LIQUIDITA, p067.QUOTA_CAMBIO) == (252, 200, 63, 0.80)


def test_i_filtri_il_valore_netto_che_cambia_e_la_liquidita():
    n = pd.DataFrame({"A": [1.0, 1.0, 2.0, 2.0, np.nan, 3.0, 4.0]})
    q = p067.quota_che_cambia(n, storia=4)["A"]
    assert np.isnan(q[2]) and q[3] == pytest.approx(0.25) and q[5] == pytest.approx(0.25) and q[6] == pytest.approx(0.25)
    d = pd.DataFrame({"A": [1e6, np.nan, 3e6, 2e6]})
    liq = p067.liquidita(d, sedute=3)["A"]
    assert liq[2] == pytest.approx(1e6) and liq[3] == pytest.approx(2e6)            # una seduta senza riga conta zero
    sig = {"fondi": ["A", "B", "C", "D", "E"],
           "np": {"S": np.array([[10.0, 4.0, 10.0, 10.0, np.nan]]), "liq": np.array([[2e6, 2e6, 5e5, 2e6, 2e6]]),
                  "cambia": np.array([[0.9, 0.9, 0.9, 0.5, 0.9]]), "z": np.array([[-1.0, -2.0, np.nan, 0.5, 0.1]]),
                  "p": np.array([[-0.1, -0.2, -0.3, 0.0, 0.0]])}}
    a = p067.ammessi_al(sig, 0)
    assert a["z"] == {"A": -1.0} and a["p"] == {"A": -0.1} and a["con_prezzo"] == 4
    assert a["fuori"] == {"prezzo sotto 5 dollari": 1, "scambi sotto 1 milione al giorno": 1, "valore netto fermo": 1,
                          "z non calcolabile": 1}


def test_la_scelta_dei_20_con_la_tenuta_nel_40_per_cento():
    v = {f"F{i:02d}": float(i) for i in range(60)}
    s = p067.scegli(v, {"F05", "F22", "F30"})
    assert len(s) == 20 and "F05" in s and "F22" in s and "F30" not in s            # F30 fuori dal 40% più basso (i primi 24)
    assert s == sorted(["F05", "F22", *[f"F{i:02d}" for i in range(19) if i != 5][:18]], key=v.get)
    tanti = {f"F{i:02d}" for i in range(24)}
    assert p067.scegli(v, tanti) == [f"F{i:02d}" for i in range(20)]               # più di 20 in mano nel 40%: i 20 più bassi
    assert p067.scegli(dict(list(v.items())[:10]), set()) == ["F00", "F01", "F02", "F03"]      # meno di 20 ammessi: il 40% più basso
    trenta = dict(list(v.items())[:30])
    s = p067.scegli(trenta, {"F15", "F02"})
    assert len(s) == 20 and "F15" in s and "F20" not in s and s == [f"F{i:02d}" for i in range(20)]
    # 30 ammessi: F15 è in mano fuori dal 40% (i primi 12) ma ha lo z più basso di F19: non si vende per comprare un fondo più alto
    s = p067.scegli(trenta, {"F25", "F02"})
    assert s == [f"F{i:02d}" for i in range(20)] and "F25" not in s                 # un fondo in mano più alto dei 20 si vende
    pari = {"ZZZ": -1.0, "AAA": -1.0, **{f"F{i:02d}": float(i) for i in range(60)}}
    assert p067.scegli(pari, set())[:2] == ["AAA", "ZZZ"]                            # a parità di z l'ordine alfabetico


def test_la_decisione_usa_solo_i_dati_fino_a_t_meno_1(finti):
    d, sig, giorni, dec = finti["d"], finti["sig"], finti["giorni"], finti["dec"]
    assert giorni[0] == date(2016, 1, 29) and giorni[-1] == date(2024, 11, 29) and len(giorni) == 107
    T = giorni[50]
    k = d["cal"].index(T)
    scelti = dec[T]["scelti"]
    assert len(scelti) == 20
    d2 = {**d, "S": d["S"].copy(), "N": d["N"].copy(), "D": d["D"].copy()}
    for m in ("S", "N", "D"):                                                        # da T in poi tutto cambia: la decisione di T no
        d2[m].iloc[k:] = d2[m].iloc[k:] * np.random.default_rng(1).uniform(0.2, 5.0, d2[m].iloc[k:].shape)
    sig2 = p067.segnali(d2)
    dec2 = p067.decidi(d["cal"], giorni[:51], sig2, d["px"])
    assert dec2[T]["scelti"] == scelti and dec2[T]["ammessi"] == dec[T]["ammessi"]
    zs = dec[T]["ammessi"]["z"]
    assert all(zs[s] == pytest.approx(float(sig["z"].iloc[k - 1][s])) for s in scelti)   # lo z del giorno di borsa prima


def test_le_decisioni_sui_dati_finti_tengono_conto_degli_esclusi(finti):
    d, dec = finti["d"], finti["dec"]
    mai = {s for x in dec.values() for s in x["ammessi"]["z"]}
    assert {"FST", "FLP", "FIL"}.isdisjoint(mai)                                     # valore netto fermo, prezzo sotto 5, pochi scambi
    assert "FBD" not in d["fondi"] and [x[0] for x in d["esclusi"]["controllo del valore netto"]] == ["FBD"]
    assert min(T for T, x in dec.items() if "FLT" in x["ammessi"]["z"]) >= date(2018, 12, 1)   # nato a marzo 2018: lo z dopo 200 sedute
    assert any("FGN" in x["scelti"] for T, x in dec.items() if date(2020, 3, 1) < T < date(2020, 6, 15))
    assert any(x["spariti"] == ["FGN"] for x in dec.values())                         # sparito in mano: non più in mano dopo
    assert all("FGN" not in x["ammessi"]["z"] for T, x in dec.items() if T > date(2020, 6, 15))


# --- il conto fatto a mano ---------------------------------------------------------------------------------------------------------------
CAL = [date(2020, 1, 31), date(2020, 2, 3), date(2020, 2, 28), date(2020, 3, 2)]       # venerdì, lunedì, venerdì, lunedì
COSTI_A = Costi(mezzo_scarto=10 * PB, slittamento=2 * PB, **IB)
COSTI_B = Costi(mezzo_scarto=20 * PB, slittamento=2 * PB, **IB)
COSTI_P = Costi(mezzo_scarto=3 * PB, slittamento=2 * PB, prestito_annuo=0.01, **IB)


def prezzi_a_mano(cal=CAL, rett=None, scamb=None) -> p067.Prezzi:
    rett = rett or {"A": [10.0, 11.0, 12.1, 12.1], "B": [20.0, 20.0, 22.0, 22.0], "PCEF": [50.0, 55.0, 50.0, 50.0]}
    scamb = scamb or {"A": [10.0, 11.0, 12.1, 12.1], "B": [40.0, 40.0, 44.0, 44.0], "PCEF": [50.0, 55.0, 50.0, 50.0]}
    return p067.Prezzi(cal, pd.DataFrame(rett, index=cal), pd.DataFrame(scamb, index=cal))


def test_il_conto_fatto_a_mano_ingresso_pesi_esatti_prestito_e_chiusura():
    px = prezzi_a_mano()
    cassa = contanti(CAL, TASSI)
    o = p067.conto(CAL, px, {CAL[0]: ["A", "B"], CAL[2]: ["A"]}, {"A": COSTI_A, "B": COSTI_B}, COSTI_P, cassa)
    r, reg = o["rendimenti"], o["registro"]
    assert list(r.index) == CAL[1:]
    # l'ingresso alla chiusura del 31 gennaio: 25'000 per fondo, 50'000 di PCEF venduto; le azioni dalla chiusura come scambiata (B a 40)
    spesa0 = ib(2500, 10.0) + 25_000 * 12 * PB + ib(625, 40.0) + 25_000 * 22 * PB + ib(1000, 50.0) + 50_000 * 5 * PB
    assert spesa0 == pytest.approx(12.5 + 30 + 3.125 + 55 + 5 + 25)
    c0 = 100_000 - spesa0
    # 3 febbraio (3 giorni di calendario): i fondi e PCEF seguono la rettificata, i contanti il tasso, il prestito sul venduto di ieri
    c1 = c0 * (1 + 0.036 / 360 * 3) - 50_000 * 0.01 / 360 * 3
    v1 = c1 + 27_500 + 25_000 - 55_000
    assert r[CAL[1]] == pytest.approx(v1 / 100_000 - 1)                            # il costo d'ingresso nel rendimento del primo giorno
    # 28 febbraio, decisione: prima il rendimento con le parti di prima, poi solo A a metà del conto, B venduto, PCEF a metà
    c2 = c1 * (1 + 0.036 / 360 * 25) - 55_000 * 0.01 / 360 * 25
    v = c2 + 30_250 + 27_500 - 50_000
    meta = v / 2
    da, dp = meta - 30_250, meta - 50_000
    spesa2 = (ib(math.ceil(abs(da) / 12.1), 12.1) + abs(da) * 12 * PB + ib(math.ceil(27_500 / 44.0), 44.0) + 27_500 * 22 * PB
              + ib(math.ceil(abs(dp) / 50.0), 50.0) + abs(dp) * 5 * PB)
    v2 = v - spesa2
    assert r[CAL[2]] == pytest.approx(v2 / v1 - 1)
    # 2 marzo, l'ultimo giorno: prezzi fermi, poi si vende A e si ricompra PCEF pagando i costi d'uscita
    c3 = (v2 - meta + meta) * (1 + 0.036 / 360 * 3) - meta * 0.01 / 360 * 3
    spesa3 = ib(math.ceil(meta / 12.1), 12.1) + meta * 12 * PB + ib(math.ceil(meta / 50.0), 50.0) + meta * 5 * PB
    assert r[CAL[3]] == pytest.approx((c3 - spesa3) / v2 - 1)
    assert o["valori"][CAL[3]] == pytest.approx(c3 - spesa3)
    rib = reg["ribilanciamenti"]
    assert [x["giorno"] for x in rib] == CAL[:1] + CAL[2:] and rib[1]["venduto"] == pytest.approx(27_500 + max(-da, 0))
    assert rib[-1]["fondi"] == 0 and rib[0]["fondi"] == 2
    assert reg["lungo"][CAL[1]] == pytest.approx(52_500 / 50_000 - 1)              # il lato comprato prima dei costi
    assert reg["spariti"] == [] and reg["posti_vuoti"] == [] and reg["prezzi_vecchi"] == []


def test_i_costi_doppi_senza_costi_e_il_prestito_al_3_per_cento():
    px = prezzi_a_mano()
    cassa = contanti(CAL, TASSI)
    scelte = {CAL[0]: ["A", "B"], CAL[2]: ["A"]}
    uno = p067.conto(CAL, px, scelte, {"A": COSTI_A, "B": COSTI_B}, COSTI_P, cassa)["registro"]
    due = p067.conto(CAL, px, scelte, {"A": COSTI_A.raddoppiati(), "B": COSTI_B.raddoppiati()}, COSTI_P.raddoppiati(), cassa)["registro"]
    assert due["prestito"] == pytest.approx(2 * uno["prestito"], rel=1e-3)          # le azioni cambiano di poco con il conto più basso
    assert due["commissioni"] == pytest.approx(2 * uno["commissioni"], rel=5e-3) and due["scarto"] == pytest.approx(2 * uno["scarto"], rel=5e-3)
    zero = p067.conto(CAL, px, scelte, {"A": Costi(), "B": Costi()}, Costi(), cassa)
    assert zero["registro"]["commissioni"] == zero["registro"]["scarto"] == zero["registro"]["prestito"] == 0
    tre = p067.conto(CAL, px, scelte, {"A": COSTI_A, "B": COSTI_B}, Costi(**{**COSTI_P.__dict__, "prestito_annuo": 0.03}), cassa)
    assert tre["registro"]["prestito"] == pytest.approx(3 * uno["prestito"], rel=1e-3)
    assert (p067.PRESTITO, p067.PRESTITO_LETTURA, p067.SLITTAMENTO, p067.MEZZO_SCARTO_NON_MISURATO) == (0.01, 0.03, 2 * PB, 10 * PB)
    # con i prezzi fermi e senza costi il conto rende solo i contanti (anche quelli della vendita di PCEF)
    fermi = {s: [x[0]] * 4 for s, x in {"A": [10.0], "B": [20.0], "PCEF": [50.0]}.items()}
    o = p067.conto(CAL, prezzi_a_mano(rett=fermi, scamb=fermi), scelte, {"A": Costi(), "B": Costi()}, Costi(), cassa)
    assert np.allclose(o["rendimenti"].to_numpy(), cassa.reindex(CAL[1:]).to_numpy())


def test_il_fondo_sparito_si_vende_all_ultima_chiusura_e_il_posto_vuoto_resta_in_contanti():
    cal = [date(2020, 1, 31), date(2020, 2, 3), date(2020, 2, 4), date(2020, 2, 5)]
    rett = {"A": [10.0, 10.0, 10.0, 10.0], "C": [10.0, 12.0, np.nan, np.nan], "D": [np.nan, 5.0, 5.0, 5.0], "PCEF": [50.0] * 4}
    px = p067.Prezzi(cal, pd.DataFrame(rett, index=cal), pd.DataFrame(rett, index=cal))
    assert px.ultimo["C"] == cal[1] and not px.c_e("D", cal[0])
    zero = {s: Costi(mezzo_scarto=10 * PB, **IB) for s in "ACD"}
    o = p067.conto(cal, px, {cal[0]: ["A", "C", "D"]}, zero, Costi(), contanti(cal, TASSI))
    reg = o["registro"]
    assert reg["posti_vuoti"] == [(cal[0], "D")]                                      # D senza la chiusura di T: il posto resta vuoto
    assert reg["ribilanciamenti"][0]["fondi"] == 2
    assert reg["spariti"] == [(cal[2], "C")]                                          # venduto alla prima seduta dopo la sua ultima
    quota = 100_000 / 2 / 3
    venduto = quota * 1.2
    assert reg["scarto"] == pytest.approx((2 * quota + venduto + quota) * 10 * PB)    # l'ingresso, la vendita di C, la chiusura di A
    assert reg["commissioni"] == pytest.approx(ib(math.ceil(quota / 10), 10) * 2 + ib(math.ceil(venduto / 12.0), 12.0)
                                               + ib(math.ceil(quota / 10), 10))       # C sulla sua ultima chiusura come scambiata


# --- lo scarto ------------------------------------------------------------------------------------------------------------------------------
def test_lo_scarto_misurato_e_la_meta():
    cal = [d.date() for d in pd.bdate_range("2015-01-02", "2024-12-31")]
    intere = {d for d in cal if d.month != 11}
    giorni = p067.giorni_del_campione(cal, intere)
    assert len(giorni) == 60 and giorni == sorted(giorni) and giorni[0] >= date(2016, 1, 1)
    assert all(g in intere for g in giorni) and giorni == p067.giorni_del_campione(cal, intere)     # lo stesso seme, gli stessi giorni
    import random
    dentro = sorted(g for g in cal if g >= date(2016, 1, 1) and g in intere)
    assert giorni == sorted(random.Random(67).sample(dentro, 60))
    misure = {"AAA": [2 * PB] * 19 + [4 * PB] * 21, "BBB": [6 * PB] * 19, "PCEF": [0.4 * PB] * 20}
    mezzi, info = p067.mezzi_scarti(misure, ["AAA", "BBB", "PCEF", "CCC"])
    assert mezzi["AAA"] == pytest.approx(2 * PB) and info["AAA"] == (40, pytest.approx(4 * PB))
    assert mezzi["BBB"] == mezzi["CCC"] == 10 * PB and info["CCC"][0] == 0            # meno di 20 misure: 10 punti base
    assert mezzi["PCEF"] == pytest.approx(0.2 * PB)
    assert p067.ORA_SCARTO.hour == 15 and p067.ORA_SCARTO.minute == 59


def test_le_misure_dello_scarto_in_archivio_e_la_ripresa(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    giorni = [date(2020, 6, 3), date(2020, 6, 4)]
    fatte = []

    def misura(simbolo, giorno, ora):
        if len(fatte) >= 3:
            raise alpaca.ErroreAlpaca("429 su https://data.alpaca.markets/v2/stocks/quotes: troppe richieste")
        fatte.append((simbolo, giorno, ora))
        return 2 * PB if simbolo != "ZZZ" else None
    monkeypatch.setattr(p067, "misura_un_minuto", misura)
    with pytest.raises(SystemExit, match="quotazioni per lo scarto.*429"):
        p067.scarti_veri(["AAA", "PCEF"], giorni)
    assert len(pd.read_csv(tmp_path / "dati" / "p067" / "scarti.csv")) == 3            # le misure fatte prima dell'errore restano
    assert fatte[0][2] == p067.ORA_SCARTO
    fatte.clear()

    def buona(simbolo, giorno, ora):
        fatte.append(simbolo)
        if simbolo == "SCO":
            raise alpaca.ErroreAlpaca("422 su https://data.alpaca.markets/v2/stocks/quotes: simbolo sconosciuto")
        return 2 * PB
    monkeypatch.setattr(p067, "misura_un_minuto", buona)
    out = p067.scarti_veri(["AAA", "PCEF", "SCO"], giorni)
    assert len(fatte) == 3 and out == {"AAA": [2 * PB, 2 * PB], "PCEF": [2 * PB, 2 * PB]}   # l'errore che non passa: misura mancante
    fatte.clear()
    p067.scarti_veri(["AAA", "PCEF", "SCO"], giorni)
    assert fatte == []                                                                 # tutto misurato: nessuna richiesta


# --- la scala ------------------------------------------------------------------------------------------------------------------------------
def test_la_scala_dei_cinque_gruppi_meno_pcef():
    cal = [date(2020, 1, 31), date(2020, 2, 28), date(2020, 3, 31)]
    fondi = [f"F{i}" for i in range(10)]
    rett = {s: [10.0, 10.0 * (1 + 0.01 * i), 10.0] for i, s in enumerate(fondi)}
    rett["F9"] = [np.nan, 10.0, 10.0]                                                  # senza la chiusura di T: fuori da quel mese
    rett["PCEF"] = [20.0, 20.2, 20.2]
    px = p067.Prezzi(cal, pd.DataFrame(rett, index=cal), pd.DataFrame(rett, index=cal))
    z = {s: -float(i) for i, s in enumerate(fondi)}                                    # F9 il più a sconto, F0 il meno
    dec = {cal[0]: {"ammessi": {"z": z}}, cal[1]: {"ammessi": {"z": {s: 0.0 for s in fondi[:3]}}}}
    sc, senza = p067.scala(dec, px, cal[2])
    assert list(sc.index) == [cal[0]] and senza == 1                                   # il secondo mese ha meno di 5 fondi
    attesi = [np.mean([0.01 * i for i in g]) - 0.01 for g in ([8, 7], [6, 5], [4, 3], [2, 1], [0])]
    assert sc.loc[cal[0]].tolist() == pytest.approx(attesi)                           # 9 fondi in 5 gruppi: 2, 2, 2, 2, 1


# --- i dati e le fermate ---------------------------------------------------------------------------------------------------------------------
def test_i_controlli_dei_dati_dei_fondi(finti):
    f = finti["f"]
    spy, pcef = f.yahoo("SPY"), f.yahoo("PCEF")
    base, nav = finti["fondi"]["GAA"], finti["nav"]["GAA"]
    doppio = pd.concat([base, base.iloc[[5]]])
    fuori = base.copy()
    fuori.index = [d + timedelta(days=400 * 30) for d in base.index]                   # nessun giorno nel calendario
    rotto = base.copy()
    rotto.iloc[10, rotto.columns.get_loc("scambiata")] = -1.0
    festa = pd.concat([base, base.iloc[[3]].set_axis([date(2016, 12, 25)])]).sort_index()
    fondi = {"AAA": base, "DOP": doppio, "FUO": fuori, "ROT": rotto, "FES": festa}
    d = p067.prepara(spy, pcef, fondi, {s: nav for s in fondi})
    assert d["esclusi"]["giorni doppi"] == ["DOP"] and d["esclusi"]["senza prezzi nel calendario"] == ["FUO"]
    assert d["fondi"] == ["AAA", "FES", "ROT"] and d["esclusi"]["controllo del valore netto"] == []
    assert d["tolte"]["ROT"] == 1 and d["fuori_cal"]["FES"] == 1                       # la riga del giorno di festa si lascia
    lim = nav.copy()
    x = base.assign(scambiata=nav.reindex(base.index).to_numpy() / 2.0)                # esattamente il doppio: resta (estremi compresi)
    y = base.assign(scambiata=nav.reindex(base.index).to_numpy() / 2.01)
    d = p067.prepara(spy, pcef, {"LIM": x, "OLT": y}, {"LIM": lim, "OLT": lim})
    assert d["fondi"] == ["LIM"] and [e[0] for e in d["esclusi"]["controllo del valore netto"]] == ["OLT"]
    s, g, r = d["esclusi"]["controllo del valore netto"][0]
    assert g == d["cal"][0] and r == pytest.approx(2.01)


def test_lo_spy_o_pcef_monchi_fermano_e_prima_del_nasdaq(finti):
    f = finti["f"]
    spy = f.yahoo("SPY")
    casi = [(None, "nessun dato"), (spy[spy.index <= date(2024, 12, 30)], "non copre"), (spy[spy.index >= date(2015, 2, 1)], "non copre"),
            (pd.concat([spy, spy.iloc[[7]]]), "giorni doppi"), (spy.assign(scambiata=spy["scambiata"].where(spy.index != date(2018, 3, 1), 0)),
                                                                 "non positivi"),
            (spy[(spy.index < date(2019, 3, 1)) | (spy.index > date(2019, 3, 20))], "buchi di più di 10 giorni")]
    for x, messaggio in casi:
        with pytest.raises(SystemExit, match=f"prova 67 fermata: SPY di Yahoo.*{messaggio}"):
            p067.controlla_indice(x, "SPY")

    def mai(*a):
        pytest.fail("prima dello SPY e di PCEF niente Nasdaq")
    fonti = p067.Fonti(mai, mai, lambda s: None if s == "PCEF" else f.yahoo(s), mai, mai)
    with pytest.raises(SystemExit, match="PCEF di Yahoo.*nessun dato"):
        p067.calcola_con(fonti, TASSI)


def test_senza_fred_ci_si_ferma_prima_del_nasdaq(tmp_path, monkeypatch):
    monkeypatch.setattr(p067, "RISULTATI", tmp_path / "P067_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)

    def rotta(*a, **k):
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p067, "dtb3", rotta)
    monkeypatch.setattr(p067, "fonti_vere", lambda: pytest.fail("prima del Nasdaq ci si ferma"))
    monkeypatch.setattr(p067, "chiedi_nasdaq", lambda *a: pytest.fail("prima del Nasdaq ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p067.main()
    monkeypatch.setattr(p067, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*non copre"):
        p067.main()
    assert not (tmp_path / "P067_risultati.md").exists() and not (tmp_path / "serie").exists()


def test_il_tempo_massimo_dello_scarico(monkeypatch):
    monkeypatch.setattr(p067, "_INIZIO", [datetime.now(UTC) - timedelta(minutes=281)])
    with pytest.raises(SystemExit, match="riprende da dove si è fermato"):
        p067.controlla_tempo()
    monkeypatch.setattr(p067, "_INIZIO", [datetime.now(UTC)])
    p067.controlla_tempo()


# --- il programma intero su dati finti ---------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P067_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p067, "RISULTATI", tmp_path / "P067_risultati.md")
    monkeypatch.setattr(p067, "fonti_vere", p067.fonti_finte)
    monkeypatch.setattr(p067, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p067.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p067, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p067.main()

    c = tenuto["c"]
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2016, 2, 1) and gc.index.max() == date(2024, 12, 31)
    misc = p001.carica_serie()["P025_miscela"]
    salvata = pd.read_csv(tmp_path / "serie" / f"{p067.SERIE}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and len(salvata) == len(gc)
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p067.SERIE_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert len(viste) == 1 and set(viste[0][1]) == prima | {p067.SERIE, p067.SERIE_MISCELA}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    # lo scarto si misura per PCEF e i fondi ammessi almeno una volta; i costi di ogni fondo con il suo scarto
    assert set(c["mezzi"]) == {"PCEF", *c["mai"]} and c["mezzi"]["GAB"] == 10 * PB
    assert len(c["campione"]) == 60
    reg = c["out"]["costi"]["registro"]
    assert [g for g, s in reg["spariti"]] == [date(2020, 6, 16)] and reg["ribilanciamenti"][-1]["giorno"] == date(2024, 12, 31)
    assert c["out"]["costi doppi"]["registro"]["prestito"] > c["out"]["costi"]["registro"]["prestito"]
    assert len(c["scala"]) == 107 and list(c["scala"].columns) == [1, 2, 3, 4, 5]
    testo = (tmp_path / "P067_risultati.md").read_text()
    for pezzo in ("# Prova 67 — risultati", "ambiguità chiuse così", "## I dati", "**Esito da sola**", "Esito della miscela",
                  "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore",
                  "Anno per anno", "**2020**", "**2022**", "## Esito", "Nel conto: 2 prove", "I costi pagati", "Il ricambio",
                  "I fondi ammessi ogni anno", "Lo scarto misurato", "Il lato comprato da solo", "La scala", "La regola semplice",
                  "Il prestito di PCEF al 3%", "MYQ", "FNN", "FNY", "FBD", "FGN (2020-06-15)", "FSP il 2019-05-06", "comunali 5",
                  "Fuori solo per il valore netto «fermo»", "Sconti sospetti"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p067, "RISULTATI", tmp_path / "P067_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "fonti_vere", "salva_serie", "chiedi_nasdaq", "misura_un_minuto"):
        monkeypatch.setattr(p067, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete e niente file"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p067.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P067_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
