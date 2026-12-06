"""La prova 70 (le azioni lotteria) senza rete: il salto più grande del mese con i soli rendimenti di un giorno fino alla decisione (il
primo dal mese prima, i buchi e il giorno dopo fuori, 15 rendimenti e la barra della decisione), la scelta del 20% al massimo 50 (parità
alfabetica, meno di 100 niente), i quinti, l'esecuzione all'apertura del giorno dopo con i prezzi della decisione, nessuno sguardo nel
futuro nelle decisioni, il taglio dal 1° gennaio 2025, i costi (prestito, raddoppiati, la chiusura del 31 dicembre), lo Sharpe dell'esame
oltre i contanti, la fermata senza FRED, e il programma intero su dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from dataclasses import replace
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import archivio, integrazioni
from stock.prove import p001, p070
from stock.prove.p031 import strategia
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def barre_di(prezzi: pd.Series, aperture: pd.Series | None = None) -> pd.DataFrame:
    """Barre al giorno finte con l'indice di tempo di Alpaca (le 5 di mattina UTC)."""
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in prezzi.index]).tz_localize("UTC")
    ap = (aperture if aperture is not None else prezzi).to_numpy(float)
    ch = prezzi.to_numpy(float)
    return pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.01, "low": np.minimum(ap, ch) * 0.99, "close": ch,
                         "dividendo": 0.0, "frazionamento": 1.0}, index=t)


# --- il salto più grande ------------------------------------------------------------------------------------------------------------------
FESTE = (date(2018, 12, 25), date(2019, 1, 1), date(2019, 1, 21), date(2019, 2, 18))
CAL = feriali("2018-12-17", "2019-02-28", senza=FESTE)
G = date(2019, 1, 31)                                        # l'ultimo giorno di borsa di gennaio: la decisione


def prezzi_da(rendimenti: dict[date, float], giorni=CAL, base: float = 100.0) -> pd.Series:
    """Una serie di chiusure sui `giorni`, piatta tranne i rendimenti dati."""
    x, out = base, {}
    for d in giorni:
        x *= 1 + rendimenti.get(d, 0.0)
        out[d] = x
    return pd.Series(out)


def test_il_salto_del_mese_solo_con_i_rendimenti_di_un_giorno_fino_alla_decisione():
    gennaio = [d for d in CAL if d.year == 2019 and d.month == 1]
    assert len(gennaio) == 21 and gennaio[-1] == G
    sp = {date(2019, 1, 2): 0.08,                            # dalla chiusura del 31 dicembre: il primo rendimento del mese conta
          date(2019, 1, 10): 0.03, date(2019, 1, 22): 0.02, date(2019, 1, 25): 0.01, date(2019, 1, 29): 0.005,
          date(2018, 12, 27): 0.30,                          # il mese prima: fuori
          date(2019, 2, 1): 0.50}                            # il giorno dopo la decisione: futuro, fuori
    a = prezzi_da(sp)
    con_buco = prezzi_da({**sp, date(2019, 1, 16): 0.20}).drop(date(2019, 1, 15))   # +20% sopra un buco: non è di un giorno
    b = a[a.index >= date(2019, 1, 10)]                      # 14 rendimenti in gennaio (dall'11 al 31): fuori
    c = a[a.index >= date(2019, 1, 9)]                       # 15 rendimenti: dentro
    d = a.drop(G)                                            # senza la barra del giorno della decisione: fuori
    rett = {"A": a, "BUCO": con_buco, "B": b, "C": c, "D": d}
    r, ch = p070.rendimenti_di_un_giorno(rett, CAL)
    mx, mx5, fuori = p070.salti(r, ch, G, ["A", "BUCO", "B", "C", "D", "E"])
    assert mx["A"] == pytest.approx(0.08) and mx5["A"] == pytest.approx((0.08 + 0.03 + 0.02 + 0.01 + 0.005) / 5)
    assert mx["BUCO"] == pytest.approx(0.08)                 # il 16 gennaio (dopo il buco del 15) non si conta
    assert int(r["BUCO"].loc[[d for d in CAL if d.month == 1 and d.year == 2019]].notna().sum()) == 19
    assert mx["C"] == pytest.approx(0.03) and "B" not in mx and "D" not in mx and "E" not in mx
    assert fuori == {"senza prezzi": 1, "senza la barra della decisione": 1, "meno di 15 rendimenti": 1}
    # solo i membri: un titolo con i prezzi ma fuori dall'indice non c'è
    assert set(p070.salti(r, ch, G, ["A"])[0]) == {"A"}
    # niente sguardo nel futuro: cambiare tutto dopo la decisione non cambia niente
    futuro = {s: x.where(np.array([d <= G for d in x.index]), x * np.linspace(0.3, 3.0, len(x))) for s, x in rett.items()}
    r2, ch2 = p070.rendimenti_di_un_giorno(futuro, CAL)
    assert p070.salti(r2, ch2, G, ["A", "BUCO", "B", "C", "D", "E"]) == (mx, mx5, fuori)
    # il controllo dei giorni quasi vuoti: un giorno del calendario senza barre per quasi nessuno
    vuoto = date(2019, 1, 23)
    tanti = {f"X{i}": a.drop(vuoto) for i in range(6)} | {"A": a}
    assert p070.giorni_quasi_vuoti(p070.rendimenti_di_un_giorno(tanti, CAL)[1], date(2019, 1, 1)) == [vuoto]
    assert p070.giorni_quasi_vuoti(ch, date(2019, 1, 1)) == []
    # febbraio: il +50% del 1° febbraio è lì
    g2 = date(2019, 2, 28)
    assert p070.salti(r, ch, g2, ["A"])[0]["A"] == pytest.approx(0.50)


def test_la_scelta_del_20_per_cento_al_massimo_50():
    valori = {f"S{i:03d}": i / 1000 for i in range(120)}
    comprati, venduti = p070.scelta(valori)
    assert comprati == [f"S{i:03d}" for i in range(24)] and venduti == [f"S{i:03d}" for i in range(96, 120)]   # comprati i più bassi
    molti = {f"S{i:03d}": i / 1000 for i in range(500)}
    c, v = p070.scelta(molti)
    assert len(c) == len(v) == 50 and c[-1] == "S049" and v[0] == "S450"
    # a parità, ordine alfabetico: tre titoli con lo stesso valore a cavallo del ventiquattresimo
    pari = dict(valori) | {"S022": 0.0225, "S023": 0.0225, "A99": 0.0225}
    c, _ = p070.scelta(pari)
    assert len(c) == 24 and "A99" in c and "S022" in c and "S023" not in c
    alti = dict(valori) | {"Z1": 0.9, "A1": 0.9}
    _, v = p070.scelta(alti)
    assert len(v) == 24 and {"A1", "Z1", "S119"} <= set(v) and "S098" in v and "S097" not in v
    assert p070.scelta({f"S{i:03d}": i / 1000 for i in range(99)}) == ([], [])   # meno di 100: quel mese niente
    c, v = p070.scelta({f"S{i:03d}": i / 1000 for i in range(100)})
    assert len(c) == len(v) == 20 and not set(c) & set(v)
    # i quinti: confini a k·n/5 per difetto, dal salto più piccolo
    sette = {s: float(k) for k, s in enumerate("ABCDEFG")}
    rit = {s: float(k) for k, s in enumerate("ABCDEFG")}
    assert p070.quinti(sette, rit) == [0.0, 1.0, 2.5, 4.0, 5.5]
    assert p070.quinti({"A": 1.0}, {"A": 0.0}) is None


# --- l'esecuzione e i costi ---------------------------------------------------------------------------------------------------------------
def tre_titoli():
    cal = feriali("2019-01-02", "2019-03-29", senza=(date(2019, 1, 21), date(2019, 2, 18)))
    rng = np.random.default_rng(70)
    barre = {}
    for s, p0 in (("A", 50.0), ("B", 80.0), ("C", 30.0)):
        ch = pd.Series(p0 * np.exp(np.cumsum(rng.normal(0, 0.01, len(cal)))), index=cal)
        ap = ch.shift(1).fillna(p0) * (1 + rng.normal(0, 0.005, len(cal)))
        barre[s] = barre_di(ch, ap)
    return cal, barre


def test_l_esecuzione_all_apertura_del_giorno_dopo_con_i_prezzi_della_decisione():
    cal, barre = tre_titoli()
    costi = {s: Costi(mezzo_scarto=3e-4, slittamento=2e-4, per_azione=0.005, minima=1.0, massima_percentuale=0.01, prestito_annuo=0.005)
             for s in barre}
    r = simula_conto(barre, strategia({G: (["A"], ["B"])}), costi, capitale=100_000.0, liquida_dopo=5, leva_massima=2.0)
    e = r.esecuzioni
    dopo = date(2019, 2, 1)
    assert set(e["giorno"]) == {dopo} and set(e["simbolo"]) == {"A", "B"}             # niente prima: la decisione è alla chiusura
    for s, segno in (("A", 1), ("B", -1)):
        x = e[e["simbolo"] == s].iloc[0]
        chiusura = float(barre[s]["close"].iloc[cal.index(G)])                       # il prezzo della decisione, non quello dopo
        apertura = float(barre[s]["open"].iloc[cal.index(dopo)])
        assert x["quantita"] == segno * int(0.98 * 100_000 * 0.5 / chiusura)
        assert x["prezzo"] == pytest.approx(apertura * (1 + segno * 5e-4))
    assert e["quantita"].iloc[0] < 0                                                 # prima le vendite, poi gli acquisti


def test_i_costi_il_prestito_e_la_chiusura_del_31_dicembre():
    base = p070.costi_per(["AAPL", "XYZ"], {"AAPL": 2e-4}, 1)
    base = {s: replace(c, prestito_annuo=p070.PRESTITO) for s, c in base.items()}
    assert base["AAPL"].mezzo_scarto == pytest.approx(1e-4) and base["AAPL"].slittamento == pytest.approx(0.5e-4)
    assert base["XYZ"].mezzo_scarto == pytest.approx(5e-4) and base["XYZ"].slittamento == pytest.approx(2e-4)
    doppi = base["XYZ"].raddoppiati()
    assert base["XYZ"].prestito_annuo == 0.005 and doppi.prestito_annuo == pytest.approx(0.01)
    assert doppi.mezzo_scarto == pytest.approx(1e-3) and doppi.minima == 2.0
    # il costo di chiudere tutto: metà scarto e slittamento sul valore, più la commissione, per i comprati e per i venduti
    c = {"A": Costi(mezzo_scarto=1e-4, slittamento=2e-4, per_azione=0.005, minima=1.0), "B": Costi(mezzo_scarto=5e-4, per_azione=0.005,
                                                                                                    minima=1.0)}
    atteso = 100 * 50 * 3e-4 + 1.0 + 400 * 20 * 5e-4 + 2.0
    assert p070.costo_d_uscita({"A": 100.0, "B": -400.0}, {"A": 50.0, "B": 20.0}, c) == pytest.approx(atteso)
    assert p070.costo_d_uscita({"A": 100.0, "B": 0.0}, {"A": 50.0}, {"A": Costi()}) == 0.0
    # nel simulatore: il prestito sommato notte per notte è quello che il conto paga, e la chiusura dell'ultima sera esce dall'ultimo valore
    cal, barre = tre_titoli()
    costi = {s: Costi(mezzo_scarto=3e-4, slittamento=2e-4, per_azione=0.005, minima=1.0, prestito_annuo=0.005) for s in barre}
    senza_prestito = {s: replace(x, prestito_annuo=0.0) for s, x in costi.items()}
    simula = p070.con_la_fine(simula_conto)
    kw = dict(capitale=100_000.0, liquida_dopo=5, leva_massima=2.0)
    r = simula(barre, strategia({G: (["A"], ["B"])}), costi, **kw)
    r0 = simula(barre, strategia({G: (["A"], ["B"])}), senza_prestito, **kw)
    pagato = sum(r.prestito.values())
    assert pagato > 0 and sum(r0.prestito.values()) == 0
    assert float(r0.valore.iloc[-1] - r.valore.iloc[-1]) == pytest.approx(pagato)
    assert r.fine["giorno"] == cal[-1] and r.fine["azioni"]["A"] > 0 > r.fine["azioni"]["B"]
    prima, penultimo = float(r.valore.iloc[-1]), float(r.valore.iloc[-2])
    uscita = p070.chiudi_alla_fine(r, costi)
    assert uscita == pytest.approx(p070.costo_d_uscita(r.fine["azioni"], r.fine["prezzi"], costi)) and uscita > 2.0
    assert float(r.valore.iloc[-1]) == pytest.approx(prima - uscita) and float(r.valore.iloc[-2]) == penultimo   # solo l'ultima sera
    r.fine = {}
    with pytest.raises(ValueError, match="ultima sera"):
        p070.chiudi_alla_fine(r, costi)


def test_le_azioni_care_i_due_lati_e_l_esame_con_le_frazioni():
    """La revisione separata: con le azioni intere un titolo più caro della sua parte resta a zero azioni e quel lato pesa meno; la
    lettura dei due lati lo segnala oltre 2 punti; con le frazioni i due lati pesano il 50% ciascuno, come la regola scritta."""
    cal, barre = tre_titoli()
    caro = barre["A"].copy()
    caro[["open", "high", "low", "close"]] *= 1200.0               # intorno ai 60'000 dollari: più dei 49'000 della parte comprata
    barre["A"] = caro
    costi = {s: Costi() for s in barre}
    kw = {"capitale": 100_000.0, "liquida_dopo": 5, "leva_massima": 2.0}
    elenchi = {G: (["A"], ["B"]), date(2019, 2, 28): ([], [])}
    intere = simula_conto(barre, strategia(elenchi), costi, **kw)
    assert set(intere.esecuzioni["simbolo"]) == {"B"}               # A resta a zero azioni: il conto è solo venduto
    arr = p070.arrotondamento({G: (["A"], ["B"])}, barre, intere.valore)
    assert arr[0, 0] == 1 and arr[0, 1] == 0.0 and arr[0, 2] == 0 and arr[0, 3] == pytest.approx(0.49, abs=1e-3)
    ls = p070.lati_storti(arr)
    assert ls["avviso"] and ls["media"] == pytest.approx(-arr[0, 3]) and ls["mediana"] == pytest.approx(-arr[0, 3])
    fr = simula_conto(barre, p070.strategia_frazionaria(elenchi), costi, frazionarie=True, **kw)
    e = fr.esecuzioni
    dopo, fine_feb = date(2019, 2, 1), date(2019, 3, 1)
    assert set(e["giorno"]) == {dopo, fine_feb}
    for s, segno in (("A", 1), ("B", -1)):
        x = e[(e["simbolo"] == s) & (e["giorno"] == dopo)].iloc[0]
        chiusura = float(barre[s]["close"].iloc[cal.index(G)])     # il prezzo della decisione, non quello dopo
        assert x["quantita"] == pytest.approx(segno * 0.5 * 100_000 / chiusura)       # 50% e 50%, con le frazioni
    assert 0 < e.loc[(e["simbolo"] == "A") & (e["giorno"] == dopo), "quantita"].iloc[0] < 1   # meno di un'azione: con le intere zero
    assert e.groupby("simbolo")["quantita"].sum().abs().max() < 1e-9                   # elenchi vuoti: tutto chiuso, come p031
    with pytest.raises(ValueError, match="frazionaria"):            # le frazioni vogliono il simulatore con frazionarie=True
        simula_conto(barre, p070.strategia_frazionaria(elenchi), costi, **kw)
    # la soglia dei due lati: 2 punti, in media o in mediana sui mesi; i mesi senza pesi non contano
    arr = np.array([[0, 0.49, 0, 0.45], [1, 0.40, 0, 0.46], [np.nan] * 4])
    assert not p070.lati_storti(arr)["avviso"] and p070.lati_storti(arr)["media"] == pytest.approx(-0.01)
    arr = np.array([[0, 0.44, 0, 0.47], [0, 0.45, 0, 0.47]])
    assert p070.lati_storti(arr)["avviso"] and p070.lati_storti(arr)["mediana"] == pytest.approx(-0.025)
    vuoto = p070.lati_storti(np.full((1, 4), np.nan))
    assert not vuoto["avviso"] and math.isnan(vuoto["media"])
    # l'avviso nell'esito: con i lati storti e l'esito diverso con le frazioni, l'esito non si accetta da solo
    c = {"lati_storti": {"media": -0.03, "mediana": -0.03, "avviso": True}}
    righe = p070.esito_frazioni(c, {"passa": False, "frazioni": {"passa": True}})
    assert "passa" in righe[0] and "l'esito cambia" in righe[1]
    assert "l'esito è lo stesso" in p070.esito_frazioni(c, {"passa": True, "frazioni": {"passa": True}})[1]
    c["lati_storti"]["avviso"] = False
    assert len(p070.esito_frazioni(c, {"passa": True, "frazioni": {"passa": False}})) == 1
    assert p070.esito_frazioni(c, {"passa": True}) == []


# --- il periodo chiuso e lo sguardo nel futuro nelle decisioni ----------------------------------------------------------------------------
def test_il_taglio_dal_2025_appena_letto():
    giorni = feriali("2024-12-20", "2025-01-10")
    x = pd.Series(np.arange(len(giorni), dtype=float) + 10, index=giorni)
    b, r, tolte = p070.senza_il_periodo_chiuso({"A": barre_di(x)}, {"A": x})
    assert b["A"].index.max().tz_convert("America/New_York").date() == date(2024, 12, 31) and r["A"].index.max() == date(2024, 12, 31)
    assert tolte == 2 * sum(d > p070.FINO for d in giorni) > 0
    with pytest.raises(SystemExit, match="periodo chiuso"):
        p070.controlla_fino([date(2024, 12, 31), date(2025, 1, 2)], "una prova")
    p070.controlla_fino([date(2024, 12, 31)], "una prova")


def test_lo_spy_dell_esame_senza_il_2025_prima_della_rettifica(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    giorni = feriali("2024-11-01", "2025-02-28", senza=(date(2024, 11, 28), date(2024, 12, 25), date(2025, 1, 1)))
    ch = pd.Series(500.0 + np.arange(len(giorni)), index=giorni)
    archivio.salva(barre_di(ch)[["open", "high", "low", "close"]].assign(volume=1e6), "SPY", "1Day_raw")
    archivio.salva(pd.DataFrame([{"data": date(2025, 1, 17), "tipo": "dividendo", "rapporto": 1.0, "importo": 1.9}]), "SPY", "azioni")
    r = p070.spy_vero(date(2024, 11, 1), date(2025, 2, 28))
    assert r.index.min() == date(2024, 11, 4) and r.index.max() == date(2024, 12, 31)            # niente dal 2025, anche se chiesto
    div = {d: x for d, x, *_ in integrazioni.DIVIDENDI_AGGIUNTI["SPY"]}[date(2024, 12, 20)]        # lo stacco aggiunto a mano
    for d, x in r.items():
        k = giorni.index(d)
        prima = ch.iloc[k - 1] - (div if d == date(2024, 12, 20) else 0.0)
        assert x == pytest.approx(ch.iloc[k] / prima - 1)


def test_i_giorni_di_borsa_dal_calendario_di_alpaca_fino_al_2024(monkeypatch):
    chiesti = []

    def calendario(inizio, fine):
        chiesti.append((inizio, fine))
        return pd.DataFrame({"apertura": 0}, index=pd.Index(feriali(inizio, fine), name="data"))
    monkeypatch.setattr(p070.alpaca, "calendario", calendario)
    giorni = p070.giorni_di_borsa()
    assert chiesti == [("2015-11-02", "2024-12-31")] and giorni[0] == date(2015, 11, 2) and giorni[-1] == date(2024, 12, 31)
    assert date(2015, 12, 31) in giorni                      # la chiusura prima del primo rendimento di gennaio 2016

    def rotto(inizio, fine):
        raise ConnectionError("Alpaca non risponde")
    monkeypatch.setattr(p070.alpaca, "calendario", rotto)
    with pytest.raises(SystemExit, match="calendario di Alpaca"):
        p070.giorni_di_borsa()


def fonti_con(f: p070.Fonti, cambia) -> p070.Fonti:
    """Le stesse fonti con i prezzi cambiati da `cambia(serie)` (chiusure e barre insieme)."""
    vera = f.prezzi

    def prezzi(simboli):
        barre, rett, senza = vera(simboli)
        b2, r2 = {}, {}
        for s, x in rett.items():
            nuovo = cambia(x)
            fattore = (nuovo / x).to_numpy()
            b2[s] = barre[s].assign(**{k: barre[s][k].to_numpy() * fattore[x.index.get_indexer(controlli_giorni(barre[s]))]
                                       for k in ("open", "high", "low", "close")})
            r2[s] = nuovo
        return b2, r2, senza
    return p070.Fonti(f.fini, f.membri, prezzi, f.giorni, f.spy, f.settori)


def controlli_giorni(df: pd.DataFrame) -> pd.Index:
    return pd.Index(df.index.tz_convert("America/New_York").date)


def test_nessuno_sguardo_nel_futuro_nelle_decisioni_e_niente_dal_2025():
    f = p070.fonti_finte(seme=3, titoli=110)
    c, barre = p070.le_decisioni(f)
    assert c["vuoti"] == [] and c["tolte"] > 0
    assert all(df.index.max().tz_convert("America/New_York").date() <= p070.FINO for df in barre.values())
    assert c["decisioni"] == 107 and c["prima_decisione"] == date(2016, 1, 29) and c["ultima_decisione"] == date(2024, 11, 29)
    # i prezzi dal 1° luglio 2020 stravolti: le decisioni fino a giugno 2020 non cambiano, quelle dopo sì
    taglio = date(2020, 7, 1)
    rng = np.random.default_rng(1)
    f2 = fonti_con(f, lambda x: x.where(np.array([d < taglio for d in x.index]), x * np.exp(rng.normal(0, 0.2, len(x)))))
    c2, _ = p070.le_decisioni(f2)
    prima = [g for g in c["elenchi"] if g < taglio]
    assert prima and all(c["elenchi"][g] == c2["elenchi"][g] for g in prima)
    assert any(c["elenchi"][g] != c2["elenchi"][g] for g in c["elenchi"] if g >= taglio)
    # i prezzi dal 2025 stravolti: niente cambia
    f3 = fonti_con(f, lambda x: x.where(np.array([d <= p070.FINO for d in x.index]), x * 7.0))
    c3, _ = p070.le_decisioni(f3)
    assert c3["elenchi"] == c["elenchi"] and c3["mesi"] == c["mesi"] and c3["quinti"] == c["quinti"]
    # i titoli finti: SPARISCE sempre fra i venduti finché è nell'indice, POCHI fuori nel 2017, MANCA senza prezzi
    assert all("SPARISCE" in c["elenchi"][g][1] for g in c["elenchi"] if g < p070.SPARISCE_FINTO)
    assert not any("POCHI" in a + b for g, (a, b) in c["elenchi"].items() if g.year == 2017)
    assert c["senza"] == ["MANCA (FileNotFoundError)"]
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", *p070.FUORI, "con"])
    assert (cont["senza prezzi"] == 1).all() and (cont.loc[cont["anno"] == 2017, ["senza la barra della decisione",
                                                                                  "meno di 15 rendimenti"]].sum(axis=1) == 1).all()


# --- l'esame oltre i contanti e la fermata senza FRED ---------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = feriali("2016-02-01", "2024-12-31")
    tassi = pd.Series(2.0, index=feriali("2015-01-02", "2024-12-31"))
    cassa = contanti(cal, tassi)
    rng = np.random.default_rng(70)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())                     # i soli contanti, con un rumore piccolo e a media zero
    spy_r = cassa + 0.0008 + rng.normal(0, 0.01, len(cassa))
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(cassa)), index=cassa.index)
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index), "P070_lotteria": g}
    c = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r}
    e, mi, tutte_o = p070.esami(c, tutte, tassi, tassi)
    assert sr(g) > 10 > sr(spy_r)                            # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]         # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, tassi)) and e["spy_o"].equals(oltre_i_contanti(spy_r, tassi))
    assert set(tutte_o) == set(tutte) and all(tutte_o[k].equals(oltre_i_contanti(tutte[k], tassi)) for k in tutte)
    o = oltre_i_contanti(g, tassi)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert len(e["q"]) == 32                                 # i trimestri dal 2017 al 2024 (il primo anno serve alla scelta)
    assert mi["sr_parte"] == pytest.approx(sr(o)) and mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, tassi)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g)[0, 1])) and mi["entra"] == all(mi["condizioni"])


def test_senza_fred_ci_si_ferma_prima_dei_prezzi(monkeypatch):
    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p070, "dtb3", senza_rete)
    monkeypatch.setattr(p070, "fonti_vere", lambda: pytest.fail("prima dei prezzi ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED"):
        p070.calcola()
    with pytest.raises(SystemExit, match="non si fa senza"):
        p070.main()
    monkeypatch.setattr(p070, "dtb3", lambda: pd.Series([2.0], index=[date(2019, 6, 3)]))      # non copre il 2015-2024
    with pytest.raises(SystemExit, match="non copre"):
        p070.tassi_dei_buoni()
    finti, fonte = p070.tassi_dei_buoni(finta=True)                                            # la prova locale: niente FRED
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def _finto(monkeypatch, tmp_path, **kw):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p070, "RISULTATI", tmp_path / "P070_risultati.md")
    monkeypatch.setattr(p070, "fonti_vere", lambda: p070.fonti_finte(**kw))
    monkeypatch.setattr(p070, "dtb3", lambda: pd.Series([2.0, 2.0, 9.0], index=[date(2015, 1, 2), date(2024, 12, 31), date(2025, 6, 2)]))
    tenuto = {}
    vera = p070.calcola
    monkeypatch.setattr(p070, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    return tenuto


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, seme=7, titoli=120, effetto=0.01)
    p070.main()
    c = tenuto["c"]
    assert c["tassi_prova"].index.max() == date(2024, 12, 31) and c["tassi"].index.max() == date(2025, 6, 2)
    assert c["decisioni"] == 107 and c["saltati"] == [] and c["tolte"] > 0
    ls = np.array([v for _, v in c["mesi"]])
    assert len(ls) == 107 and ls.mean() > 0                   # l'effetto messo nei dati si vede, e con il segno giusto
    q = np.array([v for _, v in c["quinti"]])
    assert q[:, 0].mean() > q[:, 4].mean()
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2016, 2, 1) and gc.index.max() == date(2024, 12, 31) == c["fine"]
    r = c["out"]["costi"]
    assert "SPARISCE" in r.liquidati and r.bloccati == []
    assert c["uscita"]["costi"] > 0 and c["uscita"]["senza costi"] == 0.0
    assert c["uscita"]["costi doppi"] > c["uscita"]["costi"]
    assert c["prestito"]["costi"] > 0 and c["prestito"]["senza costi"] == 0.0
    # i contanti al tasso nel conto: comprati e venduti a metà, il conto resta quasi tutto in contanti
    cassa = pd.Series(r.cassa).reindex(gc.index)
    assert 0.9 < cassa.median() < 1.1
    for k in ("costi", "costi doppi", "senza costi"):
        d = c["g"][k] - c["zero"][k]
        assert 0.8 * 0.02 / 252 < d.mean() < 1.2 * 0.02 / 250
    # le serie salvate: i rendimenti con i costi e con i contanti al tasso (non oltre i contanti)
    salvata = pd.read_csv(tmp_path / "serie" / "P070_lotteria.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and (tmp_path / "serie" / "P070_miscela.csv").exists()
    testo = (tmp_path / "P070_risultati.md").read_text()
    assert "# Prova 70 — risultati" in testo and "**Esito da sola**" in testo and "Esito della miscela" in testo
    assert "ambiguità chiuse così" in testo and "Righe del periodo chiuso tolte" in testo and "I quinti del salto più grande" in testo
    assert "Il 2020 a parte" in testo and "Il 2022 a parte" in testo and "I settori più presenti" in testo and "L'alfa contro lo SPY" in testo
    assert "Il lato comprato" in testo and "Il lato venduto" in testo and "chiusura del 2024-12-31" in testo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "2025-" not in testo.split("## I dati")[1]           # nessun giorno del periodo chiuso nei numeri
    # da leggere: i due lati con le azioni intere e l'esame rifatto con le frazioni (stessi giorni, 50% e 50%)
    assert "I due lati con le azioni intere" in testo and "L'esame con le frazioni di azione" in testo
    assert "Con le frazioni di azione (sola lettura" in testo.split("## Esito")[1]
    assert not c["lati_storti"]["avviso"] and abs(c["lati_storti"]["mediana"]) < 0.02     # nei dati finti i prezzi sono simili
    fr = c["frazioni"]["out"]["costi"]
    assert fr.rifiutati == 0 and (fr.esecuzioni["quantita"] != fr.esecuzioni["quantita"].round()).any()
    assert c["frazioni"]["g"]["costi"].index.equals(gc.index) and c["frazioni"]["uscita"]["costi"] > 0
    primo = fr.esecuzioni[fr.esecuzioni["giorno"] == fr.esecuzioni["giorno"].min()]
    valore = primo["quantita"] * primo["prezzo"]
    assert valore[valore > 0].sum() == pytest.approx(-valore[valore < 0].sum(), rel=0.02)
    assert valore[valore > 0].sum() == pytest.approx(0.5 * p001.CAPITALE, rel=0.02)


def test_nessun_mese_con_le_posizioni_si_scrive_lo_stesso(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, titoli=100)          # 95 o 96 titoli con il salto ogni mese: meno di 100
    for f in (tmp_path / "serie").glob("P070_*.csv"):
        f.unlink()
    p070.main()
    assert tenuto["c"]["g"] is None and len(tenuto["c"]["saltati"]) == 107
    testo = (tmp_path / "P070_risultati.md").read_text()
    assert "Nessun mese con almeno 100 titoli con il salto" in testo and "I membri, per anno" in testo
    assert not (tmp_path / "serie" / "P070_lotteria.csv").exists()


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    prima = sorted(p.name for p in (tmp_path / "serie").iterdir())
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p070, "RISULTATI", tmp_path / "P070_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "scarica", "prepara_titolo", "spy_vero", "fonti_vere", "giorni_di_borsa", "settori_veri"):
        monkeypatch.setattr(p070, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    p070.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P070_risultati.md").exists() and sorted(p.name for p in (tmp_path / "serie").iterdir()) == prima
    assert not (tmp_path / "dati").exists()
