"""Il banco di prova (`stock/prove/banco.py`, regole in `stock/prove/BANCO.md`) senza rete: l'interfaccia dei segnali, la vista che non
vede il futuro, i giorni della decisione, le quattro forme su dati finti (le date, l'ingresso all'apertura dopo, il 20% per lato al massimo
50 in ordine alfabetico, il 98% nello SPY, il 2% per evento e il massimo di 40, i k fondi), i costi e i costi doppi, la chiusura del 31
dicembre 2024, niente barre dal 2025, lo Sharpe corretto contato come le crypto, il programma intero (vero su dati finti e prova locale)
e il lavoro di GitHub."""
import math
import shutil
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import banco, p001
from stock.prove.p054 import contanti
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto

NY = ZoneInfo("America/New_York")
RADICE = Path(__file__).resolve().parents[2]


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def barre_di(chiusure: pd.Series, aperture: pd.Series | None = None) -> pd.DataFrame:
    """Barre al giorno finte con l'indice di tempo di Alpaca (le 5 di mattina UTC)."""
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ap = (aperture if aperture is not None else chiusure).to_numpy(float)
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.01, "low": np.minimum(ap, ch) * 0.99, "close": ch,
                         "dividendo": 0.0, "frazionamento": 1.0}, index=t)


def costanti(giorni, prezzo: float, apertura: float | None = None) -> pd.DataFrame:
    s = pd.Series(prezzo, index=pd.Index(giorni, dtype=object))
    return barre_di(s, None if apertura is None else pd.Series(apertura, index=s.index))


def giorni_di(r) -> list[date]:
    return sorted(set(r.esecuzioni["giorno"]))


# --- l'interfaccia dei segnali ------------------------------------------------------------------------------------------------------------
def test_l_interfaccia_dei_segnali():
    # i due segnali finti ci sono; nessun segnale vero in questo file per ora, e ogni idea registrata ha una forma e i parametri giusti
    assert banco.SEGNALI["FINTA_A"].forma == "A" and banco.SEGNALI["FINTA_B"].forma == "B"
    for codice, idea in banco.SEGNALI.items():
        assert codice.startswith("FINTA_") or banco.CODICE_VERO.fullmatch(codice)
        banco.verifica_parametri(idea.forma, idea.parametri)
    mie: dict = {}
    idea = banco.registra("I901", "A", banco.finto_momento, {"verso": -1, "famiglia": "prova"}, segnali=mie)
    forma, funzione, parametri, carica = mie["I901"]                     # SEGNALI["Ixxx"] = (forma, funzione, parametri, carica)
    assert (forma, funzione, carica) == ("A", banco.finto_momento, None) and idea is mie["I901"]
    assert parametri["passo"] == "mese" and parametri["scelta"] == "20%" and parametri["verso"] == -1
    with pytest.raises(TypeError):
        parametri["verso"] = 1                                           # i parametri della scheda non si cambiano dopo
    assert banco.registra("I902", "B", banco.finto_sopra_la_media, segnali=mie).parametri["passo"] == "giorno"
    c = banco.registra("I903", "C", lambda v, p: [], {"verso": 1, "giorni": 5}, segnali=mie)
    assert c.parametri["universo"] == "sp500" and c.parametri["passo"] == "giorno"
    d = banco.registra("I904", "D", banco.finto_momento, {"verso": 1, "k": 2, "fondi": ["F1", "F2", "F3"]}, segnali=mie)
    assert d.parametri["fondi"] == ("F1", "F2", "F3") and d.parametri["passo"] == "mese"
    e = banco.registra("I908", "E", lambda v, p: [], {"simboli": ["GOOG", "BRK.A"]}, segnali=mie)
    assert (e.parametri["quota"], e.parametri["massimo"], e.parametri["simboli"]) == (0.02, 40, ("GOOG", "BRK.A"))
    assert "I901" not in banco.SEGNALI                                   # registrare in un altro elenco non tocca SEGNALI
    sbagliate = [
        ("I901", "A", {"verso": 1}),                                     # una sola variante per idea
        ("I905", "F", {}),                                               # forma sconosciuta
        ("I905", "E", {"quota": 0.5}),
        ("I905", "E", {"massimo": 0}),
        ("I905", "E", {"simboli": "GOOG"}),
        ("I905", "E", {"passo": "mese"}),
        ("I905", "A", {}),                                               # senza verso
        ("I905", "A", {"verso": 2}),
        ("I905", "A", {"verso": 1, "scelta": "10%"}),
        ("I905", "A", {"verso": 1, "passo": "anno"}),
        ("I905", "C", {"verso": 1, "giorni": 0}),
        ("I905", "C", {"verso": 1, "giorni": 5, "universo": "russell"}),
        ("I905", "C", {"verso": 1, "giorni": 5, "passo": "mese"}),
        ("I905", "D", {"verso": 1, "k": 3, "fondi": ["F1", "F2", "F3"]}),   # k almeno uno meno dei fondi
        ("I905", "D", {"verso": 1, "k": 1, "fondi": ["F1", "F1"]}),
        ("I905", "D", {"verso": 1, "k": 1, "fondi": ["F1", "F2"], "passo": "giorno"}),
    ]
    for codice, forma, p in sbagliate:
        with pytest.raises(ValueError):
            banco.registra(codice, forma, banco.finto_momento, p, segnali=mie)
    with pytest.raises(ValueError):
        banco.registra("I906", "A", "non è una funzione", {"verso": 1}, segnali=mie)
    with pytest.raises(SystemExit, match="non è registrata"):
        banco.idea_di("I999")
    with pytest.raises(SystemExit, match="solo con --finta"):              # un segnale finto non scrive mai nel conto dell'asticella
        banco.esegui("FINTA_A")


def test_senza_la_scheda_il_programma_non_parte(tmp_path, monkeypatch):
    monkeypatch.setattr(banco, "CARTELLA", tmp_path)
    monkeypatch.setattr(banco, "calcola", lambda *a, **k: pytest.fail("senza la scheda niente calcolo"))
    mie: dict = {}
    banco.registra("I907", "B", banco.finto_sopra_la_media, segnali=mie)
    with pytest.raises(SystemExit, match="manca la scheda"):
        banco.esegui("I907", segnali=mie)


# --- la vista e i giorni ------------------------------------------------------------------------------------------------------------
def test_la_vista_non_vede_il_futuro():
    cal = feriali("2019-12-02", "2020-02-28")
    g = date(2020, 1, 15)
    x = pd.Series(np.linspace(10, 20, len(cal)), index=pd.Index(cal, dtype=object))
    y = x.drop(date(2020, 1, 15))                                        # Y senza la barra del giorno
    extra = {
        "per_data": pd.Series(1.0, index=pd.Index(cal, dtype=object)),
        "con_il_fuso": pd.Series([1.0, 2.0, 3.0], index=pd.to_datetime(
            [datetime(2020, 1, 15, 15, 59, tzinfo=NY), datetime(2020, 1, 15, 16, 1, tzinfo=NY),
             datetime(2020, 1, 15, 20, 30, tzinfo=ZoneInfo("UTC"))], utc=True)),   # le 20:30 UTC sono le 15:30 di New York: dentro
        "senza_fuso": pd.DataFrame({"v": [1, 2]}, index=pd.DatetimeIndex([datetime(2020, 1, 15, 9), datetime(2020, 1, 16, 9)])),
        "senza_date": ["a", "b"],
    }
    dati = banco.Dati(cal, {"X": barre_di(x), "Y": barre_di(y)}, {"X": x, "Y": y}, extra)
    v = dati.vista(g)
    assert v.giorni[-1] == g and v.chiusure.index[-1] == g and len(v.chiusure) == cal.index(g) + 1
    assert v.chiusura("Y").index[-1] == date(2020, 1, 14) and v.chiusura("Z").empty
    assert v.barre("X").index[-1] == g and v.barre("Y").index[-1] == date(2020, 1, 14) and v.barre("Z") is None
    assert v.extra("per_data").index.max() == g
    assert list(v.extra("con_il_fuso")) == [1.0, 3.0]
    assert list(v.extra("senza_fuso")["v"]) == [1]
    assert v.extra("senza_date") == ["a", "b"]
    # cambiare tutto dopo il giorno non cambia quello che il segnale vede
    x2 = x.where(np.array([d <= g for d in x.index]), x * 5)
    dati2 = banco.Dati(cal, {"X": barre_di(x2), "Y": barre_di(y)}, {"X": x2, "Y": y})
    p = {"giorni": 5}
    assert banco.finto_momento(v, g, ["X", "Y"], p) == banco.finto_momento(dati2.vista(g), g, ["X", "Y"], p)
    assert set(banco.finto_momento(v, g, ["X", "Y"], p)) == {"X"}         # Y non ha la chiusura di oggi


def test_i_giorni_della_decisione():
    feste = (date(2016, 1, 1), date(2016, 1, 18), date(2016, 2, 15), date(2016, 3, 25))
    cal = feriali("2015-12-01", "2016-04-29", senza=feste)
    mese = banco.giorni_della_decisione(cal, "mese")
    assert mese == [(date(2016, 1, 29), date(2016, 2, 1)), (date(2016, 2, 29), date(2016, 3, 1)), (date(2016, 3, 31), date(2016, 4, 1))]
    sett = dict(banco.giorni_della_decisione(cal, "settimana"))
    assert sett[date(2016, 3, 24)] == date(2016, 3, 28)                  # il venerdì santo chiuso: decide il giovedì
    assert sett[date(2016, 1, 8)] == date(2016, 1, 11) and date(2016, 4, 29) not in sett
    gio = banco.giorni_della_decisione(cal, "giorno")
    assert gio[0] == (date(2016, 1, 4), date(2016, 1, 5)) and gio[-1] == (date(2016, 4, 28), date(2016, 4, 29))
    assert all(a >= banco.DECISIONI_DAL for a, _ in gio) and len(gio) == len([d for d in cal if d.year == 2016]) - 1
    with pytest.raises(ValueError):
        banco.giorni_della_decisione(cal, "anno")


def test_il_giorno_d_ingresso_di_un_evento():
    cal = feriali("2019-06-03", "2019-06-28", senza=[date(2019, 6, 19)])
    f = banco.giorno_d_ingresso
    assert f(datetime(2019, 6, 4, 9, 29), cal) == date(2019, 6, 4)                   # prima delle 9:30: la stessa mattina
    assert f(datetime(2019, 6, 4, 9, 30), cal) == date(2019, 6, 5)                   # alle 9:30 è tardi
    assert f(datetime(2019, 6, 4, 17, 5), cal) == date(2019, 6, 5)
    assert f(date(2019, 6, 4), cal) == date(2019, 6, 5)                              # la sola data: come dopo la chiusura
    assert f(datetime(2019, 6, 8, 8, 0), cal) == date(2019, 6, 10)                   # sabato: il lunedì
    assert f(datetime(2019, 6, 19, 7, 0), cal) == date(2019, 6, 20)                  # borsa chiusa
    assert f(datetime(2019, 6, 4, 12, 0, tzinfo=ZoneInfo("UTC")), cal) == date(2019, 6, 4)    # le 8 di New York
    assert f(datetime(2019, 6, 4, 14, 0, tzinfo=ZoneInfo("UTC")), cal) == date(2019, 6, 5)    # le 10 di New York
    assert f(datetime(2019, 6, 28, 18, 0), cal) is None


# --- la forma A -----------------------------------------------------------------------------------------------------------------------
def test_la_scelta_della_forma_a_20_per_cento_al_massimo_50_in_ordine_alfabetico():
    assert banco.scelta_a({f"S{i:03d}": float(i) for i in range(99)}, 1) == ([], [])       # meno di 100: in contanti
    v = {f"S{i:03d}": float(i) for i in range(104)}
    comprati, venduti = banco.scelta_a(v, 1)                             # 104 // 5 = 20 per lato; verso +1: comprati i più alti
    assert comprati == [f"S{i:03d}" for i in range(84, 104)] and venduti == [f"S{i:03d}" for i in range(20)]
    assert banco.scelta_a(v, -1) == (venduti, comprati)
    grande = {f"S{i:03d}": float(i) for i in range(400)}
    assert [len(x) for x in banco.scelta_a(grande, 1)] == [50, 50]      # al massimo 50
    pari = {**{f"Z{i:02d}": 1.0 for i in range(10)}, **{f"A{i:02d}": 1.0 for i in range(10)}, **{f"M{i:03d}": 0.5 for i in range(80)}}
    comprati, venduti = banco.scelta_a(pari, 1)                          # 20 a pari valore per i 20 posti: tutti
    assert comprati == sorted([f"A{i:02d}" for i in range(10)] + [f"Z{i:02d}" for i in range(10)])
    pari["B00"] = 1.0                                                    # 21 a pari valore per 20 posti: l'ordine alfabetico
    comprati, _ = banco.scelta_a(pari, 1)
    assert "B00" in comprati and "Z09" not in comprati and len(comprati) == 20
    # i gruppi dati dalla scheda: +1 comprati, −1 venduti, 0 nessuno; al massimo 50 in ordine alfabetico; un lato vuoto: niente
    gr = {**{f"C{i:03d}": 1.0 for i in range(60)}, **{f"V{i:03d}": -1.0 for i in range(10)}, **{f"N{i:03d}": 0.0 for i in range(40)}}
    comprati, venduti = banco.scelta_a(gr, 1, modo="gruppi")
    assert comprati == [f"C{i:03d}" for i in range(50)] and venduti == [f"V{i:03d}" for i in range(10)]
    assert banco.scelta_a({k: v for k, v in gr.items() if v >= 0}, 1, modo="gruppi") == ([], [])
    assert banco.scelta_a(dict(list(gr.items())[:99]), 1, modo="gruppi") == ([], [])


def test_i_valori_che_contano_nella_forma_a():
    cal = feriali("2020-01-02", "2020-01-31")
    g = cal[-1]
    x = pd.Series(10.0, index=pd.Index(cal, dtype=object))
    dati = banco.Dati(cal, {}, {"A": x, "B": x, "C": x.drop(g)})
    valori, fuori = banco.valori_validi({"A": 1.5, "B": None, "C": 2.0, "D": 3.0, "E": float("nan")}, ["A", "B", "C", "D"], dati, g)
    assert valori == {"A": 1.5}
    assert fuori == {"senza prezzi": 1, "senza la chiusura della decisione": 1, "senza il segnale": 1}


@pytest.fixture(scope="module")
def finta_a():
    return banco.esegui("FINTA_A", finta=True)


def test_la_forma_a_su_dati_finti(finta_a):
    c, testo = finta_a["c"], finta_a["testo"]
    d = c["decisioni"]
    assert len(d) == 107 and d[0] == (date(2016, 1, 29), date(2016, 2, 1)) and d[-1][0] == date(2024, 11, 29)
    assert all(b.month != a.month for a, b in d)                         # ogni decisione all'ultimo giorno di borsa del mese
    elenchi = c["piano"]["elenchi"]
    for (g, _), (_, _, _, _, con) in zip(d, [x[1:] for x in c["piano"]["conteggi"]]):
        comprati, venduti = elenchi[g]
        n = min(con // 5, 50) if con >= 100 else 0
        assert len(comprati) == len(venduti) == n and not set(comprati) & set(venduti)
    # gli ordini solo all'apertura del giorno di borsa dopo una decisione, al prezzo di apertura più i costi
    r = c["out"]["costi"]
    mercato = r.esecuzioni[(r.esecuzioni["tipo"] == "mercato") & (r.esecuzioni["simbolo"] != "SPARISCE")]
    assert set(mercato["giorno"]) <= {b for _, b in d}
    b = c["base"]
    fatti = mercato.iloc[:30]
    fonti = banco.fonti_finte()
    barre, _, _ = fonti.prezzi(sorted(set(fatti["simbolo"])))
    for _, x in fatti.iterrows():
        bar = barre[x["simbolo"]]
        ap = float(bar["open"].to_numpy()[list(banco.controlli.date_ny(bar.index)).index(x["giorno"])])
        cs = b[x["simbolo"]]
        assert x["prezzo"] == pytest.approx(ap * (1 + np.sign(x["quantita"]) * (cs.mezzo_scarto + cs.slittamento)))
    # la prima decisione: metà nei comprati e metà nei venduti (49% per lato con le azioni intere, come la prova 70)
    primo = r.esecuzioni[r.esecuzioni["giorno"] == date(2016, 2, 1)]
    valore = primo["quantita"] * primo["prezzo"]
    assert valore[valore > 0].sum() == pytest.approx(0.49 * p001.CAPITALE, rel=0.03)
    assert -valore[valore < 0].sum() == pytest.approx(0.49 * p001.CAPITALE, rel=0.03)
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2016, 2, 1) and gc.index.max() == date(2024, 12, 31) == c["fine"]
    for parte in ("## I dati", "## L'esame da sola", "## Per entrare nella miscela", "**Esito da sola**", "Il lato comprato",
                  "Lo Sharpe corretto contato come le crypto", "L'esame con le frazioni di azione", "L'alfa contro lo SPY",
                  "I costi pagati", "chiusura del 2024-12-31", "Le ambiguità chiuse così", "I due lati con le azioni intere",
                  "Il segnale e la scelta"):
        assert any(parte in x for x in testo), parte
    assert not any("nan" in x for x in testo[testo.index("## L'esame da sola"):testo.index("## Da leggere accanto (non cambiano l'esito)")])
    assert c["frazioni"]["g"]["costi"].index.equals(gc.index)


# --- la forma B -------------------------------------------------------------------------------------------------------------------------
def test_la_forma_b_il_98_per_cento_ai_cambi_all_apertura_dopo():
    cal = feriali("2020-03-02", "2020-03-31")
    ch = pd.Series(np.linspace(300, 330, len(cal)), index=pd.Index(cal, dtype=object))
    ap = ch * 1.004
    stati = {cal[2]: True, cal[3]: True, cal[4]: True, cal[8]: False, cal[9]: False, cal[12]: True}
    r = simula_conto({"SPY": barre_di(ch, ap)}, banco.strategia_dentro_fuori(stati), Costi())
    e = r.esecuzioni
    assert list(e["giorno"]) == [cal[3], cal[9], cal[13]]                # solo ai cambi, all'apertura del giorno dopo
    assert e["quantita"].iloc[0] == int(0.98 * p001.CAPITALE / ch[cal[2]])
    assert e["prezzo"].iloc[0] == pytest.approx(ap[cal[3]])
    assert e["quantita"].iloc[1] == -e["quantita"].iloc[0]               # spento: tutto venduto
    assert 0.97 < e["quantita"].iloc[2] * ch[cal[12]] / r.valore[cal[12]] <= 0.98


def test_la_forma_b_su_dati_finti():
    out = banco.esegui("FINTA_B", finta=True)
    c = out["c"]
    assert c["decisioni"][0] == (date(2016, 1, 4), date(2016, 1, 5)) and c["decisioni"][-1] == (date(2024, 12, 30), date(2024, 12, 31))
    assert c["piano"]["senza_segnale"] > 0                               # i primi giorni senza 50 chiusure: fuori
    r = c["out"]["costi"]
    stati = c["piano"]["stati"]
    dopo = dict(c["decisioni"])
    cambi = [b for (a, b), prima in zip(c["decisioni"], [False, *list(stati.values())[:-1]]) if stati[a] != prima]
    assert list(r.esecuzioni["giorno"]) == cambi                         # un ordine a ogni cambio, il giorno dopo la decisione
    assert set(r.esecuzioni["simbolo"]) == {"SPY"}
    cassa = pd.Series(r.cassa)
    dentro = [dopo[a] for a, s in stati.items() if s]
    fuori = [dopo[a] for a, s in stati.items() if not s]
    assert cassa.reindex(fuori).max() == pytest.approx(1.0)              # fuori: tutto in contanti
    assert cassa.reindex(dentro).median() < 0.025 and cassa.reindex(dentro).max() < 0.05    # dentro: circa il 2% in contanti
    assert any("Lo SPY nei giorni dentro e fuori" in x for x in out["testo"])


# --- la forma C -------------------------------------------------------------------------------------------------------------------------
def test_la_forma_c_programma_degli_eventi():
    cal = feriali("2015-12-01", "2016-03-31", senza=[date(2016, 1, 1)])
    membri = lambda g: {"AAA", "BBB", "CCC"}                              # noqa: E731
    eventi = [banco.Evento("AAA", datetime(2016, 2, 3, 8, 0)),           # prima delle 9:30: la stessa mattina
              banco.Evento("BBB", date(2016, 2, 3)),                     # la sola data: il giorno dopo
              banco.Evento("ZZZ", datetime(2016, 2, 3, 8, 0)),           # fuori dall'indice
              banco.Evento("SPY", datetime(2016, 2, 3, 8, 0)),
              banco.Evento("CCC", datetime(2025, 1, 2, 8, 0)),           # periodo chiuso
              banco.Evento("AAA", datetime(2016, 1, 4, 8, 0)),           # la decisione sarebbe il 31 dicembre 2015
              banco.Evento("CCC", datetime(2016, 3, 31, 17, 0)),         # l'ingresso dopo l'ultimo giorno del calendario
              banco.Evento("CCC", datetime(2016, 3, 28, 17, 0)),         # l'uscita dopo la fine: aperto alla fine
              banco.Evento("DDD", datetime(2016, 2, 3, 8, 0))]           # senza prezzi
    pronti, conti = banco.programma_eventi(eventi, cal, 5, lambda g: membri(g) | {"DDD"} if g.year == 2016 else membri(g), "sp500",
                                           ["AAA", "BBB", "CCC", "SPY"])
    assert conti["fuori dall'S&P 500"] == 1 and conti["lo SPY stesso"] == 1 and conti["dopo il 2024 (periodo chiuso)"] == 1
    assert conti["decisione prima del 2016"] == 1 and conti["ingresso dopo il 2024"] == 1 and conti["senza prezzi"] == 1
    a = pronti[date(2016, 2, 2)][0]
    assert (a.simbolo, a.ingresso, a.uscita) == ("AAA", date(2016, 2, 3), date(2016, 2, 10))
    b = pronti[date(2016, 2, 3)][0]
    assert (b.simbolo, b.ingresso, b.uscita, b.quando) == ("BBB", date(2016, 2, 4), date(2016, 2, 11), datetime(2016, 2, 3, 16, 0))
    c = pronti[date(2016, 3, 28)][0]
    assert c.ingresso == date(2016, 3, 29) and c.uscita is None
    tutti, _ = banco.programma_eventi([banco.Evento("ZZZ", datetime(2016, 2, 3, 8))], cal, 5, membri, None, ["ZZZ"])
    assert sum(len(v) for v in tutti.values()) == 1                      # universo None: anche fuori dall'indice


def _conto_eventi(pronti, cal, barre, massimo=40, condivisa="SPY"):
    registro: dict = {}
    s = banco.strategia_eventi(pronti, dict(zip(cal, cal[1:])), registro, massimo=massimo, condivisa=condivisa)
    return simula_conto(barre, s, Costi(), leva_massima=2.0, liquida_dopo=5), registro


def test_la_forma_c_il_2_per_cento_lo_spy_e_il_massimo():
    cal = feriali("2019-06-03", "2019-07-31", senza=[date(2019, 7, 4)])
    prezzi = (("SPY", 250.0), ("AAA", 40.0), ("BBB", 80.0), ("CCC", 20.0), ("DDD", 50.0), ("FFF", 10.0), ("GGG", 50.0))
    barre = {s: costanti(cal, p, p * 1.01) for s, p in prezzi}
    barre["EEE"] = costanti([d for d in cal if d != cal[6]], 30.0)       # senza la barra del giorno dell'ingresso
    P = banco.Pronto
    q = lambda d, h=8, m=0: datetime(d.year, d.month, d.day, h, m)      # noqa: E731
    pronti = {cal[2]: [P("BBB", q(cal[3], 7), cal[3], cal[8]), P("AAA", q(cal[3], 6), cal[3], cal[8]),
                       P("CCC", q(cal[3], 9), cal[3], cal[5]), P("GGG", q(cal[3], 9, 10), cal[3], cal[5]),
                       P("FFF", q(cal[3], 9, 20), cal[3], cal[8])],      # il quinto: oltre il massimo di 4
              cal[4]: [P("AAA", q(cal[5]), cal[5], cal[10])],             # AAA è già aperto
              cal[5]: [P("EEE", q(cal[6], 7), cal[6], cal[9]), P("DDD", q(cal[6]), cal[6], cal[11])]}   # CCC e GGG escono: due posti
    r, reg = _conto_eventi(pronti, cal, barre, massimo=4)
    e = r.esecuzioni
    primo = e[e["giorno"] == cal[3]].set_index("simbolo")
    # i primi quattro in ordine di pubblicazione, il quinto oltre il massimo; il 2% del conto e lo SPY per lo stesso valore, in un ordine
    assert set(primo.index) == {"AAA", "BBB", "CCC", "GGG", "SPY"} and reg["oltre il massimo"] == 1
    assert primo.loc["AAA", "quantita"] == int(0.02 * p001.CAPITALE / 40.0) == 50
    assert primo.loc["BBB", "quantita"] == int(0.02 * p001.CAPITALE / 80.0) == 25
    assert primo.loc["SPY", "quantita"] == -(int(50 * 40.0 / 250.0) + int(25 * 80.0 / 250.0) + 8 + 8) == -32
    assert primo.loc["AAA", "prezzo"] == pytest.approx(40.4)             # all'apertura del giorno dell'ingresso
    assert reg["titolo già aperto"] == 1
    quinto = e[e["giorno"] == cal[5]].set_index("simbolo")              # CCC e GGG escono dopo 2 giorni con la loro copertura
    assert quinto.loc["CCC", "quantita"] == -100 and quinto.loc["GGG", "quantita"] == -40 and quinto.loc["SPY", "quantita"] == 16
    # al giorno 6: EEE non ha la barra (non parte), DDD entra; il giorno dopo la copertura di EEE si toglie
    sesto = e[e["giorno"] == cal[6]].set_index("simbolo")
    assert "DDD" in sesto.index and "EEE" not in sesto.index and r.senza_barra == 1
    assert reg["ingressi non partiti"] == 1
    m_eee = int(int(0.02 * r.valore[cal[5]] / 30.0) * 30.0 / 250.0)
    assert e[(e["giorno"] == cal[7]) & (e["simbolo"] == "SPY")]["quantita"].sum() == m_eee
    # l'uscita all'apertura dopo N giorni: AAA e BBB entrati al giorno 3, escono al giorno 8 con la loro copertura
    ottavo = e[e["giorno"] == cal[8]].set_index("simbolo")
    assert ottavo.loc["AAA", "quantita"] == -50 and ottavo.loc["BBB", "quantita"] == -25 and ottavo.loc["SPY", "quantita"] == 16
    assert {x["simbolo"] for x in reg["eseguiti"]} == {"AAA", "BBB", "CCC", "GGG", "DDD"}
    assert max(reg["aperti"].values()) == 4


def test_la_forma_c_verso_meno_uno_e_un_titolo_che_sparisce():
    cal = feriali("2019-06-03", "2019-07-31", senza=[date(2019, 7, 4)])
    barre = {"SPY": costanti(cal, 250.0), "AAA": costanti(cal, 40.0), "BBB": costanti(cal[:6], 80.0)}
    P = banco.Pronto
    pronti = {cal[2]: [P("AAA", datetime(2019, 6, 6, 8), cal[3], cal[8], "SPY", -1),
                       P("BBB", datetime(2019, 6, 6, 8), cal[3], cal[20], "SPY", -1)]}
    r, reg = _conto_eventi(pronti, cal, barre)
    e = r.esecuzioni
    primo = e[e["giorno"] == cal[3]].set_index("simbolo")
    assert primo.loc["AAA", "quantita"] == -50 and primo.loc["BBB", "quantita"] == -25 and primo.loc["SPY", "quantita"] == 16
    assert "BBB" in r.liquidati and reg["titoli spariti prima dell'uscita"] == 1
    # dopo la chiusura di BBB (5 giorni senza barra) la sua copertura si vende alla chiusura dopo
    spy = e[e["simbolo"] == "SPY"].set_index("giorno")["quantita"]
    assert spy.sum() == 0 and len(spy) == 3


@pytest.fixture(scope="module")
def finta_c():
    mie: dict = {}

    def eventi(vista, parametri):
        # un evento ogni giorno di borsa per un titolo a giro, a volte prima dell'apertura, a volte dopo la chiusura, a volte la sola data
        out = []
        for i, d in enumerate(vista.giorni):
            s = f"T{(7 * i) % 130:03d}"
            out.append(banco.Evento(s, d if i % 3 == 0 else datetime(d.year, d.month, d.day, 8 if i % 3 == 1 else 17)))
        return out
    banco.registra("FINTA_C", "C", eventi, {"verso": 1, "giorni": 60}, segnali=mie)
    return banco.esegui("FINTA_C", finta=True, segnali=mie)


def test_la_forma_c_su_dati_finti(finta_c):
    c = finta_c["c"]
    reg = c["registri"]["costi"]
    assert max(reg["aperti"].values()) == 40 and reg["oltre il massimo"] > 0        # 60 giorni a evento: si arriva al massimo
    assert c["piano"]["conti"]["fuori dall'S&P 500"] > 0                             # i titoli fuori dall'indice a giro
    r = c["out"]["costi"]
    e = r.esecuzioni
    v = r.valore
    dentro = e[(e["etichetta"] == "ingresso")]
    prima = {b: a for a, b in zip(v.index, v.index[1:])}
    quota = (dentro["quantita"] * dentro["prezzo"]).abs() / [v[prima[g]] for g in dentro["giorno"]]
    assert quota.max() < 0.0205 and quota.median() > 0.018                         # il 2% del conto della chiusura prima
    for x in reg["eseguiti"]:
        assert x["uscita"] is None or (x["uscita"] - x["ingresso"]).days > 60      # 60 giorni di borsa dopo
    assert c["lati"]["righe"] and all(g >= date(2016, 1, 5) for g, _, _ in c["lati"]["righe"])
    assert e["giorno"].max() <= date(2024, 12, 31) and c["g"]["costi"].index.max() == date(2024, 12, 31)
    assert any("Gli eventi nel conto" in x for x in finta_c["testo"]) and any("Il titolo e lo SPY da soli" in x for x in finta_c["testo"])
    assert c["prestito"]["costi"] > 0                                                # lo SPY venduto paga il prestito


# --- la forma E (coppie) -------------------------------------------------------------------------------------------------------------
def test_la_forma_e_programma_delle_coppie():
    cal = feriali("2015-12-01", "2016-03-31", senza=[date(2016, 1, 1)])
    C = banco.Coppia
    coppie = [C("AAA", "BBB", date(2016, 2, 3), date(2016, 2, 10)),     # ingresso il 4, uscita all'apertura dopo il 10: l'11
              C("AAA", "AAA", date(2016, 2, 3)),
              C("AAA", "ZZZ", date(2016, 2, 3)),                         # senza prezzi
              C("AAA", "BBB", date(2016, 2, 6)),                         # sabato: non è un giorno di borsa
              C("AAA", "BBB", date(2015, 12, 31)),
              C("AAA", "BBB", date(2016, 3, 31)),                        # l'ultimo giorno: l'ingresso sarebbe dopo
              C("AAA", "BBB", date(2016, 2, 3), date(2016, 2, 3)),
              C("AAA", "BBB", date(2025, 1, 2)),
              C("BBB", "AAA", date(2016, 3, 1), None),                    # aperta fino alla fine
              C("BBB", "AAA", date(2016, 3, 1), date(2016, 3, 31))]       # chiusa l'ultimo giorno: alla fine
    pronti, conti = banco.programma_coppie(coppie, cal, ["AAA", "BBB", "SPY"])
    assert conti["la stessa azione"] == 1 and conti["senza prezzi"] == 1 and conti["apertura fuori dal calendario"] == 1
    assert conti["decisione prima del 2016"] == 1 and conti["ingresso dopo il 2024"] == 1 and conti["chiusura non dopo l'apertura"] == 1
    assert conti["dopo il 2024 (periodo chiuso)"] == 1
    a = pronti[date(2016, 2, 3)][0]
    assert (a.simbolo, a.copertura, a.verso, a.ingresso, a.uscita) == ("AAA", "BBB", 1, date(2016, 2, 4), date(2016, 2, 11))
    assert [(x.ingresso, x.uscita) for x in pronti[date(2016, 3, 1)]] == [(date(2016, 3, 2), None)] * 2


def test_la_forma_e_le_due_gambe_la_taglia_e_una_gamba_che_manca():
    cal = feriali("2019-06-03", "2019-07-31", senza=[date(2019, 7, 4)])
    barre = {s: costanti(cal, p) for s, p in (("SPY", 250.0), ("AAA", 40.0), ("BBB", 80.0), ("CCC", 20.0), ("DDD", 50.0))}
    barre["EEE"] = costanti([d for d in cal if d != cal[6]], 30.0)       # la gamba venduta senza la barra dell'ingresso
    P = banco.Pronto
    q = lambda d: datetime(d.year, d.month, d.day, 16)                  # noqa: E731
    pronti = {cal[2]: [P("AAA", q(cal[2]), cal[3], cal[8], "BBB", 1), P("CCC", q(cal[2]), cal[3], cal[8], "AAA", 1),   # AAA occupata
                       P("DDD", q(cal[2]), cal[3], None, "CCC", 1)],
              cal[5]: [P("AAA", q(cal[5]), cal[6], cal[9], "EEE", 1)]}   # AAA ancora in una coppia: saltata
    r, reg = _conto_eventi(pronti, cal, barre, massimo=2, condivisa="")
    e = r.esecuzioni
    primo = e[e["giorno"] == cal[3]].set_index("simbolo")
    assert primo.loc["AAA", "quantita"] == 50 and primo.loc["BBB", "quantita"] == -int(50 * 40 / 80) == -25
    assert primo.loc["DDD", "quantita"] == 40 and primo.loc["CCC", "quantita"] == -int(40 * 50 / 20) == -100
    assert reg["titolo già aperto"] == 2 and reg["oltre il massimo"] == 0
    assert set(e["simbolo"]) == {"AAA", "BBB", "CCC", "DDD"}             # nessuno SPY nella forma E
    ottavo = e[e["giorno"] == cal[8]].set_index("simbolo")
    assert ottavo.loc["AAA", "quantita"] == -50 and ottavo.loc["BBB", "quantita"] == 25 and "DDD" not in ottavo.index
    assert max(reg["aperti"].values()) == 2
    # una gamba che non parte: la comprata si chiude all'apertura dopo la chiusura in cui si vede
    pronti2 = {cal[5]: [P("AAA", q(cal[5]), cal[6], cal[12], "EEE", 1)]}
    r2, reg2 = _conto_eventi(pronti2, cal, barre, condivisa="")
    e2 = r2.esecuzioni
    assert list(e2["giorno"]) == [cal[6], cal[7]] and list(e2["quantita"]) == [50, -50] and set(e2["simbolo"]) == {"AAA"}
    assert reg2["coperture non partite o sparite"] == 1 and r2.senza_barra == 1 and reg2["eseguiti"] == []


@pytest.fixture(scope="module")
def finta_e():
    mie: dict = {}

    def coppie(vista, parametri):
        # una coppia nuova ogni 5 giorni di borsa fra due membri del giorno, chiusa 10 giorni dopo (per provare il programma)
        g = vista.giorni
        out = []
        for i in range(60, len(g) - 1, 5):
            m = vista.membri(g[i])
            if not m:                                                    # prima del primo fine mese del file: nessun membro
                continue
            a, b = m[(i // 5) % len(m)], m[(i // 5 + 7) % len(m)]
            out.append(banco.Coppia(a, b, g[i], g[min(i + 10, len(g) - 1)]))
        return out
    banco.registra("FINTA_E", "E", coppie, {"massimo": 3}, segnali=mie)
    return banco.esegui("FINTA_E", finta=True, segnali=mie)


def test_la_forma_e_su_dati_finti(finta_e):
    c = finta_e["c"]
    reg = c["registri"]["costi"]
    assert max(reg["aperti"].values()) <= 3 and reg["eseguiti"]
    e = c["out"]["costi"].esecuzioni
    assert "SPY" not in set(e["simbolo"])
    for x in reg["eseguiti"][:20]:
        assert x["copertura"] != "SPY" and x["n"] > 0 and x["m"] > 0
        gambe = e[(e["giorno"] == x["ingresso"]) & e["simbolo"].isin([x["simbolo"], x["copertura"]])].set_index("simbolo")["quantita"]
        assert gambe[x["simbolo"]] == x["n"] and gambe[x["copertura"]] == -x["m"]
    assert c["lati"]["righe"] and any("Le due azioni della coppia da sole" in t for t in finta_e["testo"])
    assert any("Le coppie nel conto" in t for t in finta_e["testo"]) and any("Le coppie** (forma E" in t for t in finta_e["testo"])
    with pytest.raises(ValueError, match="non vede"):
        banco.Dati([date(2020, 1, 2)], {}, {}, membri_di=lambda g: set()).vista(date(2020, 1, 2)).membri(date(2020, 1, 3))


# --- la forma D -------------------------------------------------------------------------------------------------------------------------
def test_la_forma_d_i_k_fondi_in_ordine_alfabetico_e_i_mesi_in_contanti():
    cal = feriali("2016-01-04", "2016-04-29")
    x = pd.Series(10.0, index=pd.Index(cal, dtype=object))
    dati = banco.Dati(cal, {}, {"F1": x, "F2": x, "F3": x, "F4": x.drop(date(2016, 3, 31))})
    valori = {date(2016, 1, 29): {"F1": 0.1, "F2": 0.3, "F3": 0.3, "F4": 0.3},
              date(2016, 2, 29): {"F1": 0.1, "F2": 0.3, "F3": None, "F4": 0.2},
              date(2016, 3, 31): {"F1": 0.1, "F2": 0.3, "F3": 0.5, "F4": 0.2}}
    idea = banco.registra("I910", "D", lambda v, g, fondi, p: valori[g], {"verso": 1, "k": 2, "fondi": ["F4", "F3", "F2", "F1"]},
                          segnali={})
    d = banco.giorni_della_decisione(cal, "mese")
    piano = banco.piano_d(idea, dati, d)
    assert piano["piani"][date(2016, 1, 29)] == {"F2": 0.5, "F3": 0.5}   # tre a pari valore per due posti: in ordine alfabetico
    assert piano["piani"][date(2016, 2, 29)] == {} and piano["piani"][date(2016, 3, 31)] == {}   # un segnale o una chiusura che manca
    assert piano["mancanti"] == [date(2016, 2, 29), date(2016, 3, 31)]
    idea2 = banco.registra("I911", "D", lambda v, g, fondi, p: valori[g], {"verso": -1, "k": 1, "fondi": ["F1", "F2", "F3", "F4"]},
                           segnali={})
    assert banco.piano_d(idea2, dati, d[:1])["piani"][date(2016, 1, 29)] == {"F1": 1.0}


def test_la_forma_d_su_dati_finti():
    mie: dict = {}
    banco.registra("FINTA_D", "D", banco.finto_momento, {"verso": 1, "k": 2, "fondi": list(banco.FONDI_FINTI), "giorni": 42}, segnali=mie)
    out = banco.esegui("FINTA_D", finta=True, segnali=mie)
    c = out["c"]
    r = c["out"]["costi"]
    assert set(r.esecuzioni["simbolo"]) <= set(banco.FONDI_FINTI)
    assert c["piano"]["mancanti"] == [] and len(c["piano"]["scelti"]) == 107
    primo = r.esecuzioni[r.esecuzioni["giorno"] == date(2016, 2, 1)]
    assert len(primo) == 2 and set(primo["simbolo"]) == set(c["piano"]["scelti"][date(2016, 1, 29)])
    valore = primo["quantita"] * primo["prezzo"]
    assert (valore / p001.CAPITALE).between(0.48, 0.495).all()           # 98% a pesi uguali, azioni intere
    assert set(r.esecuzioni["giorno"]) <= {b for _, b in c["decisioni"]}
    assert any("I fondi scelti meno tutti i fondi" in x for x in out["testo"])


# --- i costi, la chiusura del 31 dicembre e il periodo chiuso ------------------------------------------------------------------------
def test_i_costi_e_i_costi_doppi_e_la_chiusura_del_31_dicembre():
    cal = feriali("2024-11-01", "2024-12-31", senza=[date(2024, 11, 28), date(2024, 12, 25)])
    barre = {"AAA": costanti(cal, 40.0, 40.2), "SPY": costanti(cal, 250.0, 251.0)}
    base = {"AAA": Costi(per_azione=0.005, minima=1.0, massima_percentuale=0.01, mezzo_scarto=3e-4, slittamento=1e-4, prestito_annuo=0.005),
            "SPY": Costi(per_azione=0.005, minima=1.0, massima_percentuale=0.01, mezzo_scarto=5e-4, slittamento=2e-4, prestito_annuo=0.005)}
    P = banco.Pronto

    def fabbrica():
        reg: dict = {}
        pronti = {cal[3]: [P("AAA", datetime(2024, 11, 7, 8), cal[4], None)]}       # aperto fino alla fine
        return banco.strategia_eventi(pronti, dict(zip(cal, cal[1:])), reg), reg
    cc = banco.conti(barre, fabbrica, base)
    o, u = cc["out"], cc["uscita"]
    assert o["costi"].commissioni > 0 and o["costi doppi"].commissioni == pytest.approx(2 * o["costi"].commissioni)
    assert o["costi doppi"].costo_scarto == pytest.approx(2 * o["costi"].costo_scarto, rel=1e-3)
    assert o["costi"].prestito and sum(o["costi doppi"].prestito.values()) == pytest.approx(2 * sum(o["costi"].prestito.values()), rel=0.01)
    assert o["senza costi"].commissioni == 0 and o["senza costi"].costo_scarto == 0 and sum(o["senza costi"].prestito.values()) == 0
    # la chiusura del 31 dicembre: le posizioni aperte pagano i costi d'uscita, tolti dall'ultimo valore
    fine = o["costi"].fine
    assert fine["giorno"] == date(2024, 12, 31) and fine["azioni"]["AAA"] == 50 and fine["azioni"]["SPY"] == -8
    atteso = sum(abs(q) * fine["prezzi"][s] * (base[s].mezzo_scarto + base[s].slittamento) + base[s].commissione(q, fine["prezzi"][s])
                 for s, q in fine["azioni"].items())
    assert u["costi"] == pytest.approx(atteso) and u["costi doppi"] == pytest.approx(2 * atteso) and u["senza costi"] == 0.0
    assert o["senza costi"].valore.iloc[-1] - o["costi"].valore.iloc[-1] > u["costi"]
    # i costi veri del banco: p011.costi_per con il prestito; lo SPY non misurato in ESITO_CONTROLLI_UNIVERSO.md: 5 + 2 punti base
    veri = banco.costi_base(["SPY"])["SPY"]
    assert (veri.mezzo_scarto, veri.slittamento, veri.prestito_annuo, veri.minima) == pytest.approx((5e-4, 2e-4, 0.005, 1.0))


def test_niente_barre_dal_2025():
    with pytest.raises(SystemExit, match="periodo chiuso"):
        banco.controlla_fino([date(2024, 12, 31), date(2025, 1, 2)], "prova")
    banco.controlla_fino([date(2024, 12, 31), datetime(2024, 12, 31, 23)], "prova")
    extra = {"data": pd.Series([1, 2, 3], index=pd.Index([date(2024, 12, 30), date(2024, 12, 31), date(2025, 1, 2)], dtype=object)),
             "ora": pd.DataFrame({"x": [1, 2]}, index=pd.DatetimeIndex([datetime(2024, 12, 31, 23, 59, tzinfo=NY),
                                                                         datetime(2025, 1, 1, 0, 1, tzinfo=NY)])),
             "niente": {"a": 1}}
    tagliati, tolte = banco.taglia_extra(extra)
    assert tolte == 2 and list(tagliati["data"]) == [1, 2] and list(tagliati["ora"]["x"]) == [1] and tagliati["niente"] == {"a": 1}
    # il calcolo su dati finti con i mesi del 2025: tolti appena letti, mai nei conti
    f = banco.fonti_finte(titoli=30)
    assert max(f.giorni()) > date(2025, 1, 1) and max(f.prezzi(["SPY"])[0]["SPY"].index).year == 2025
    tassi = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2015-01-02", "2024-12-31")])
    c = banco.calcola_con(banco.SEGNALI["FINTA_B"], f, tassi)
    assert c["tolte"] > 0 and c["out"]["costi"].valore.index.max() == date(2024, 12, 31)
    assert c["g"]["costi"].index.max() == date(2024, 12, 31) and c["spy"].index.max() == date(2024, 12, 31)
    with pytest.raises(SystemExit, match="periodo chiuso"):
        banco.calcola_con(banco.SEGNALI["FINTA_B"], f, pd.Series(2.0, index=[date(2024, 12, 31), date(2025, 1, 2)]))


def test_niente_barre_dal_2025_nella_forma_a(finta_a):
    c = finta_a["c"]
    assert c["tolte"] > 0
    for k in ("costi", "costi doppi", "senza costi"):
        assert c["out"][k].valore.index.max() == date(2024, 12, 31) and c["g"][k].index.max() == date(2024, 12, 31)
    assert c["uscita"]["costi"] > 0 and c["uscita"]["senza costi"] == 0.0 and c["uscita"]["costi doppi"] > c["uscita"]["costi"]
    assert c["prestito"]["costi"] > 0 and c["prestito"]["senza costi"] == 0.0
    assert not any("2025-" in x for x in finta_a["testo"][finta_a["testo"].index("## I dati"):])


def test_lo_sharpe_dell_esame_e_i_contanti_al_tasso(finta_a):
    c, e = finta_a["c"], finta_a["e"]
    gc, zero = c["g"]["costi"], c["zero"]["costi"]
    cassa = pd.Series(c["out"]["costi"].cassa).sort_index().shift(1).reindex(gc.index).fillna(0.0)
    tasso = contanti(sorted(c["out"]["costi"].cassa), c["tassi_prova"]).reindex(gc.index).fillna(0.0)
    assert np.allclose(gc.to_numpy(), (zero + cassa * tasso).to_numpy())
    assert np.allclose(e["go"]["costi"].to_numpy(), (gc - contanti(list(gc.index), c["tassi_prova"]).reindex(gc.index).fillna(0.0)))


# --- lo Sharpe corretto come le crypto -------------------------------------------------------------------------------------------------
def test_lo_sharpe_corretto_contato_come_le_crypto():
    rng = np.random.default_rng(3)
    giorni = [d.date() for d in pd.bdate_range("2017-01-02", periods=1500)]
    idx = pd.Index(giorni, dtype=object)
    tutte = {f"rumore{i}": pd.Series(rng.normal(0, 0.01, 1500), index=idx) for i in range(8)}
    tutte["vince"] = pd.Series(rng.normal(0.004, 0.01, 1500), index=idx)              # t molto sopra +3
    tutte["perde"] = pd.Series(rng.normal(-0.004, 0.01, 1500), index=idx)             # t molto sotto −3
    cand = pd.Series(rng.normal(0.0003, 0.01, 1500), index=idx)
    tutte["candidata"] = cand
    cr = banco.come_le_crypto(cand, tutte)
    assert all(len(g) == 1 for g in banco.asticella.gruppi(tutte))       # serie indipendenti: un gruppo ciascuna
    t = {k: banco.asticella.sharpe(x) * math.sqrt(len(x)) for k, x in tutte.items()}
    assert t["vince"] > 3 and t["perde"] < -3
    dentro = [banco.asticella.sharpe(tutte[k]) for k in tutte if abs(t[k]) <= 3]
    assert cr["gruppi"] == 11 and cr["fuori_vincenti"] == 1 and cr["fuori_perdenti"] == 1 and cr["in_v"] == len(dentro) >= 8
    assert cr["varianza"] == pytest.approx(np.var(dentro, ddof=1))
    for nome, k in cr["conti"].items():
        assert 0.0 <= k["probabilita"] <= 1.0 and k["t"] == pytest.approx(banco.asticella.sharpe(cand) * math.sqrt(1500 * k["rapporto"]))
    assert cr["conti"]["20 giorni"]["ritardi"] == 20
    assert cr["conti"]["regola delle azioni"]["ritardi"] == banco.confronti.ritardi_newey_west(1500)
    # il rapporto: 1 senza ritardi; sotto 1 con i giorni legati a quelli prima
    assert banco.rapporto_robusto(cand, 0) == pytest.approx(1.0)
    ar = np.zeros(3000)
    e = rng.normal(0, 1, 3000)
    for i in range(1, 3000):
        ar[i] = 0.5 * ar[i - 1] + e[i]
    assert banco.rapporto_robusto(ar, 20) < 0.5
    # V simmetrica: senza la serie che vince la soglia è più bassa e la probabilità più alta che con lei nella varianza
    meno = {k: v for k, v in tutte.items() if k != "vince"}
    assert banco.come_le_crypto(cand, meno)["varianza"] == pytest.approx(cr["varianza"])


# --- il programma intero ------------------------------------------------------------------------------------------------------------------
def test_senza_fred_ci_si_ferma_prima_dei_prezzi(monkeypatch):
    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(banco, "dtb3", senza_rete)
    monkeypatch.setattr(banco, "fonti_vere", lambda: pytest.fail("prima dei prezzi ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED"):
        banco.calcola("FINTA_B")
    monkeypatch.setattr(banco, "dtb3", lambda: pd.Series([2.0], index=[date(2019, 6, 3)]))
    with pytest.raises(SystemExit, match="non copre"):
        banco.tassi_dei_buoni()
    finti, fonte = banco.tassi_dei_buoni(finta=True)
    assert (finti == 2.0).all() and "finto" in fonte


def _vero_su_dati_finti(monkeypatch, tmp_path):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                           # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(banco, "CARTELLA", tmp_path / "banco")
    (tmp_path / "banco").mkdir()
    monkeypatch.setattr(banco, "fonti_vere", lambda: banco.fonti_finte(titoli=30))
    monkeypatch.setattr(banco, "dtb3", lambda: pd.Series([2.0, 2.0, 9.0], index=[date(2015, 1, 2), date(2024, 12, 31), date(2025, 6, 2)]))


def test_il_programma_vero_su_dati_finti_scrive_risultati_e_serie(tmp_path, monkeypatch):
    _vero_su_dati_finti(monkeypatch, tmp_path)
    mie: dict = {}
    banco.registra("I990", "B", banco.finto_sopra_la_media, {"giorni": 50, "famiglia": "prova del programma"}, segnali=mie)
    (tmp_path / "banco" / "SCHEDA_I990.md").write_text("# scheda finta\n")
    out = banco.esegui("I990", segnali=mie)
    c = out["c"]
    assert c["tassi_prova"].index.max() == date(2024, 12, 31) and c["tassi"].index.max() == date(2025, 6, 2)
    serie = pd.read_csv(tmp_path / "serie" / "BANCO_I990.csv", index_col=0)["rendimento"]
    assert np.allclose(serie.to_numpy(), c["g"]["costi"].to_numpy())
    assert (tmp_path / "serie" / "BANCO_I990_miscela.csv").exists()
    tutte = p001.carica_serie()
    assert "BANCO_I990" in tutte and "BANCO_I990_miscela" in tutte      # le serie entrano nel conto dell'asticella come le altre
    testo = (tmp_path / "banco" / "I990_risultati.md").read_text()
    assert testo.startswith("# Banco di prova — idea I990: risultati") and "famiglia: prova del programma" in testo
    assert "**Esito da sola**" in testo and "Esito della miscela" in testo and "Lo Sharpe corretto contato come le crypto" in testo
    assert "Dentro o fuori" in testo and "Il 2% e lo SPY" not in testo  # le ambiguità della sua forma, non quelle delle altre
    assert "2025-" not in testo.split("## I dati")[1]


def test_nessuna_posizione_si_scrive_lo_stesso(tmp_path, monkeypatch):
    _vero_su_dati_finti(monkeypatch, tmp_path)
    mie: dict = {}
    banco.registra("I991", "B", lambda v, g, p: False, segnali=mie)
    (tmp_path / "banco" / "SCHEDA_I991.md").write_text("# scheda finta\n")
    out = banco.esegui("I991", segnali=mie)
    assert out["c"]["g"] is None
    testo = (tmp_path / "banco" / "I991_risultati.md").read_text()
    assert "niente da esaminare" in testo and "## I dati" in testo
    assert not (tmp_path / "serie" / "BANCO_I991.csv").exists()


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    prima = sorted(p.name for p in (tmp_path / "serie").iterdir())
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(banco, "CARTELLA", tmp_path / "banco")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "scarica", "prepara_titolo", "spy_vero", "fonti_vere", "giorni_di_borsa", "prezzi_veri"):
        monkeypatch.setattr(banco, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    banco.main(["--idea", "FINTA_B", "--finta"])
    out = capsys.readouterr().out
    assert "PROVA LOCALE" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "banco").exists() and sorted(p.name for p in (tmp_path / "serie").iterdir()) == prima
    assert not (tmp_path / "dati").exists()


def test_il_lavoro_di_github_lancia_il_banco():
    testo = (RADICE / ".github" / "workflows" / "azioni_ricerca.yml").read_text()
    assert "'^banco-I[0-9]{1,4}$'" in testo and 'python -m stock.prove.banco --idea "${PROVA#banco-}"' in testo
    assert "git add stock/prove/banco/*_risultati.md" in testo and "git add stock/prove/*_risultati.md stock/prove/serie/*.csv" in testo


def test_la_serie_comincia_dalla_prima_esecuzione_non_dalla_prima_decisione():
    """Revisione del 7 dicembre 2026 (Bloccante): un segnale che comincia nel 2021 non deve portare nell'esame gli anni in contanti."""
    def tardi(vista, giorno, nomi, parametri):
        return {} if giorno < date(2021, 1, 1) else banco.finto_momento(vista, giorno, nomi, parametri)
    banco.registra("FINTA_TARDI", "A", tardi, {"verso": 1, "passo": "mese", "giorni": 21, "famiglia": "finta (solo prove locali)"})
    r = banco.esegui("FINTA_TARDI", finta=True)
    c = r["c"]
    primo = c["out"]["costi"].esecuzioni["giorno"].min()
    assert primo >= date(2021, 2, 1)
    assert c["g"]["costi"].index.min() == primo and c["inizio"] == primo
    assert c["frazioni"]["g"]["costi"].index.min() == primo
