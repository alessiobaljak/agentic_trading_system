"""La prova 73 (i perdenti dell'anno venduti allo scoperto prima della fine del mese) senza rete: il calendario di τ e τ−k (solo date)
e il confronto con quello di Alpaca (anche dentro le decisioni), il momento 12-2 senza l'ultimo mese e senza buchi, il momento per
azienda (i cambi di simbolo, quelli «all'indietro» della composizione, la regola del 15% sul giorno del cambio, i simboli passati a
un'altra azienda), lo scarto misurato dello SPY, la scelta del 10% (parità alfabetica, meno di 300 niente), le azioni in circolazione (deposito
entro τ−11, al massimo 400 giorni, frazionamenti dopo la data di riferimento, il minimo, una classe per azienda), i pesi per
capitalizzazione con la chiusura non rettificata, l'esecuzione all'asta di chiusura da τ−10 a τ−4 (anche con un frazionamento a τ−10),
la condizione 6 e i pesi riportati, nessuno sguardo nel futuro dentro il mese, il taglio dal 1° gennaio 2025, la fermata senza FRED, la
prima finestra a febbraio 2017 con i prezzi dal novembre 2015, lo SPY dell'esame dal giorno prima, e il programma intero su dati finti
(niente rete, niente prezzi veri)."""
import math
import shutil
from dataclasses import replace
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import p001, p073
from stock.prove.p028 import ritorno
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def barre_di(prezzi: pd.Series, frazionamento: pd.Series | None = None) -> pd.DataFrame:
    """Barre al giorno finte con l'indice di tempo di Alpaca (le 5 di mattina UTC); l'apertura diversa dalla chiusura."""
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in prezzi.index]).tz_localize("UTC")
    ch = prezzi.to_numpy(float)
    ap = ch * 0.97
    fr = frazionamento.reindex(prezzi.index).fillna(1.0).to_numpy(float) if frazionamento is not None else 1.0
    return pd.DataFrame({"open": ap, "high": ch * 1.01, "low": ap * 0.99, "close": ch, "dividendo": 0.0, "frazionamento": fr},
                        index=t)


# --- il calendario --------------------------------------------------------------------------------------------------------------------
FESTE = (date(2018, 1, 1), date(2018, 12, 25), date(2019, 1, 1), date(2019, 3, 20))
CAL = feriali("2016-01-04", "2019-04-30", senza=FESTE)


def finestra(cal, mese) -> p073.Finestra:
    return {f.mese: f for f in p073.finestre_dei_mesi(cal)[0]}[mese]


def test_il_calendario_di_tau_e_tau_meno_k_solo_con_le_date():
    f = finestra(CAL, (2019, 3))
    marzo = [d for d in CAL if (d.year, d.month) == (2019, 3)]
    assert len(marzo) == 20 and date(2019, 3, 20) not in marzo           # una festa finta: τ−k conta i giorni di borsa
    assert f.tau == date(2019, 3, 29) == marzo[-1]
    assert (f.segnale, f.entrata) == (marzo[-12], marzo[-11]) == (date(2019, 3, 13), date(2019, 3, 14))
    assert (f.decisione_uscita, f.uscita) == (marzo[-6], marzo[-5]) == (date(2019, 3, 22), date(2019, 3, 25))
    assert (f.inizio_b, f.fine_b) == (marzo[3], marzo[7]) == (date(2019, 3, 6), date(2019, 3, 12))
    assert f.tau_prima == date(2019, 2, 28)
    assert f.fine_m13 == date(2018, 2, 28) and f.fine_m2 == date(2019, 1, 31)       # dal mese m−13 al mese m−2: m−1 saltato
    # i mesi del conto vanno da gennaio 2016 a dicembre 2024; il primo non ha m−13 nel calendario
    fin, corti = p073.finestre_dei_mesi(CAL)
    assert fin[0].mese == (2016, 1) and fin[0].fine_m13 is None and fin[0].tau_prima is None and corti == []
    assert all(f.fine_m13 is None for f in fin if f.mese < (2017, 2)) and finestra(CAL, (2017, 2)).fine_m13 == date(2016, 1, 29)
    assert p073.finestre_dei_mesi(feriali("2024-11-01", "2025-02-28"))[0][-1].mese == (2024, 12)      # niente dal 2025
    # un mese con τ−11 fuori dal mese: fuori, e si conta
    corto = [d for d in CAL if not ((d.year, d.month) == (2019, 4) and d.day > 10)]
    assert (2019, 4) in p073.finestre_dei_mesi(corto)[1]
    # solo le date: il calendario non vede prezzi, e τ−11 cade sempre prima di τ−10 nello stesso mese
    assert all(f.segnale < f.entrata < f.decisione_uscita < f.uscita < f.tau and f.segnale.month == f.tau.month for f in fin)


def test_i_giorni_dello_spy_completi_o_ci_si_ferma():
    buono = feriali("2015-11-02", "2024-12-31")
    p073.controlla_calendario(buono)
    with pytest.raises(SystemExit, match="buchi"):
        p073.controlla_calendario([d for d in buono if not date(2020, 3, 2) <= d <= date(2020, 3, 9)])
    with pytest.raises(SystemExit, match="31 dicembre 2024"):
        p073.controlla_calendario(buono[:-1])
    with pytest.raises(SystemExit, match="4 gennaio 2016"):                  # le barre devono cominciare entro il primo giorno di Alpaca
        p073.controlla_calendario(feriali("2016-01-05", "2024-12-31"))
    p073.controlla_calendario(feriali("2016-01-04", "2024-12-31"))   # le barre di Alpaca cominciano qui (10 dicembre 2026)
    # i giorni dello SPY devono essere quelli del calendario di Alpaca: un lunedì in meno (buco di 4 giorni) o un giorno in più fermano
    alp = feriali("2015-11-02", "2024-12-31")
    p073.confronta_calendario(buono, alp)
    p073.confronta_calendario(feriali("2015-11-16", "2024-12-31"), alp)       # lo SPY può cominciare dopo il calendario
    with pytest.raises(SystemExit, match="1 giorni di borsa senza la chiusura dello SPY .2020-03-09"):
        p073.confronta_calendario([d for d in buono if d != date(2020, 3, 9)], alp)
    with pytest.raises(SystemExit, match="1 giorni dello SPY che il calendario non ha .2019-07-04"):
        p073.confronta_calendario(buono, [d for d in alp if d != date(2019, 7, 4)])
    with pytest.raises(SystemExit, match="non copre"):
        p073.confronta_calendario(buono, feriali("2016-01-04", "2024-12-31"))
    with pytest.raises(SystemExit, match="periodo chiuso"):
        p073.controlla_fino([date(2024, 12, 31), date(2025, 1, 2)], "una prova")
    # le barre di un titolo in un giorno che lo SPY non ha si tolgono (e si contano dal primo giorno dello SPY in poi)
    spy = feriali("2016-01-04", "2016-03-31", senza=(date(2016, 2, 15),))
    tit = feriali("2015-12-28", "2016-03-31")                    # 5 giorni prima dello SPY e il 15 febbraio
    x = pd.Series(np.arange(len(tit), dtype=float) + 10, index=pd.Index(tit, dtype=object))
    b, r, tolte = p073.nei_giorni({"A": barre_di(x)}, {"A": x}, spy)
    assert tolte == 2 and list(r["A"].index) == spy
    assert list(b["A"].index.tz_convert("America/New_York").date) == spy


def test_lo_spy_del_calendario_dall_archivio_dei_titoli(monkeypatch):
    chiesti, preparati = [], []
    monkeypatch.setattr(p073, "scarica", lambda simboli, *a, **k: chiesti.append((tuple(simboli), a)) or [])

    def prepara(s, fino, *tipi):
        preparati.append((s, fino, tipi))
        g = feriali("2015-11-02", "2024-12-31")
        x = pd.Series(100.0, index=pd.Index(g, dtype=object))
        return barre_di(x), x, []
    monkeypatch.setattr(p073, "prepara_titolo", prepara)
    p073.spy_barre_vere()
    assert preparati == [("SPY", p073.FINO, ("1Day_allora", "azioni_allora"))]           # come i titoli: dal novembre 2015
    assert (("SPY",), ()) in chiesti and (("SPY",), ("1Day_allora", "azioni_allora", "-")) in chiesti   # e quello dell'esame
    monkeypatch.setattr(p073, "prepara_titolo", lambda *a: (_ for _ in ()).throw(FileNotFoundError("niente")))
    with pytest.raises(SystemExit, match="mancano le barre dello SPY"):
        p073.spy_barre_vere()


# --- il momento e la scelta ------------------------------------------------------------------------------------------------------------
def prezzi_su(giorni, seme=1) -> pd.Series:
    rng = np.random.default_rng(seme)
    return pd.Series(50 * np.exp(np.cumsum(rng.normal(0, 0.01, len(giorni)))), index=pd.Index(giorni, dtype=object))


def test_il_momento_12_2_senza_l_ultimo_mese():
    f = finestra(CAL, (2019, 3))
    x = prezzi_su(CAL)
    m = p073.momento(p073.Chiusure.da(x), f.fine_m13, f.fine_m2, f.segnale)
    assert m == pytest.approx(x[date(2019, 1, 31)] / x[date(2018, 2, 28)] - 1)
    # febbraio (il mese m−1), marzo fino a τ−11 e tutto il dopo non contano: il mese saltato e niente sguardo nel futuro
    y = x.where(np.array([d <= date(2019, 1, 31) for d in x.index]), x * 3.0)
    assert p073.momento(p073.Chiusure.da(y), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(m)
    # i mesi da m−12 a m−2 contano
    z = x.where(np.array([d < date(2019, 1, 31) for d in x.index]), x * 1.5)
    assert p073.momento(p073.Chiusure.da(z), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(1.5 * (1 + m) - 1)
    # servono le due chiusure proprio in quei giorni e quella di τ−11
    for manca in (date(2018, 2, 28), date(2019, 1, 31), f.segnale):
        assert p073.momento(p073.Chiusure.da(x.drop(manca)), f.fine_m13, f.fine_m2, f.segnale) is None
    # almeno 200 chiusure fra le due, esclusi i due giorni (tolte a giorni alterni: nessun buco di più di 7 giorni)
    fra = [d for d in x.index if date(2018, 2, 28) < d < date(2019, 1, 31)]
    assert len(fra) > 200
    togli = fra[1:2 * (len(fra) - 200):2]
    assert len(togli) == len(fra) - 200
    assert p073.momento(p073.Chiusure.da(x.drop(togli)), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(m)       # 200 sì
    assert p073.momento_e_motivo(p073.Chiusure.da(x.drop(togli + [fra[-2]])), f.fine_m13, f.fine_m2, f.segnale) == (None,
                                                                                                                 "poche chiusure")
    assert p073.momento(p073.Chiusure.da(x), None, f.fine_m2, f.segnale) is None


def test_un_buco_di_piu_di_7_giorni_lascia_senza_il_momento():
    f = finestra(CAL, (2019, 3))
    x = prezzi_su(CAL)
    m = p073.momento(p073.Chiusure.da(x), f.fine_m13, f.fine_m2, f.segnale)
    # una settimana da lunedì a giovedì senza barre: da venerdì a venerdì sono 7 giorni, si tiene
    sette = [d for d in CAL if date(2018, 7, 9) <= d <= date(2018, 7, 12)]
    assert p073.momento(p073.Chiusure.da(x.drop(sette)), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(m)
    # da lunedì a venerdì senza barre: da venerdì a lunedì sono 10 giorni, il titolo resta senza il momento e si dice perché
    dieci = [d for d in CAL if date(2018, 7, 9) <= d <= date(2018, 7, 13)]
    assert p073.momento_e_motivo(p073.Chiusure.da(x.drop(dieci)), f.fine_m13, f.fine_m2, f.segnale) == (None, "buco")
    # un buco prima della fine di m−13 o dopo la fine di m−2 non conta (anche se il prezzo salta: nessun controllo sui salti)
    for g0, g1 in ((date(2017, 9, 4), date(2017, 9, 29)), (date(2019, 2, 4), date(2019, 2, 22))):
        y = x.drop([d for d in CAL if g0 <= d <= g1])
        y = y.where(np.array([d < g0 for d in y.index]), y * 3.0) if g0.year == 2019 else y
        assert p073.momento(p073.Chiusure.da(y), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(m)
    assert p073.Chiusure.da(x.drop(dieci)).buchi == [CAL.index(date(2018, 7, 6))]


def test_la_scelta_del_10_per_cento_con_l_ordine_alfabetico_a_pari_valore():
    valori = {f"S{i:03d}": i / 1000 for i in range(305)}
    perdenti, vincenti = p073.decili(valori)
    assert perdenti == [f"S{i:03d}" for i in range(30)] and vincenti == [f"S{i:03d}" for i in range(275, 305)]
    assert len(p073.decili({f"S{i:03d}": float(i) for i in range(309)})[0]) == 30          # n/10 per difetto
    assert len(p073.decili({f"S{i:03d}": float(i) for i in range(310)})[0]) == 31
    assert p073.decili({f"S{i:03d}": float(i) for i in range(299)}) == ([], [])            # meno di 300: quel mese fuori
    # a pari valore, in ordine alfabetico: tre titoli con lo stesso valore a cavallo del trentesimo
    pari = dict(valori) | {"S028": 0.0285, "S029": 0.0285, "A99": 0.0285}
    perdenti, _ = p073.decili(pari)
    assert len(perdenti) == 30 and "A99" in perdenti and "S028" in perdenti and "S029" not in perdenti
    alti = dict(valori) | {"Z1": 9.0, "A1": 9.0}
    _, vincenti = p073.decili(alti)
    assert len(vincenti) == 30 and {"A1", "Z1"} <= set(vincenti) and "S277" in vincenti and "S276" not in vincenti   # 307 titoli


# --- le azioni in circolazione e i pesi ----------------------------------------------------------------------------------------------
G = date(2019, 3, 13)                    # τ−11 di marzo 2019
M = 1e6                                  # i numeri di azioni dei test in milioni (sotto 1 milione: «senza il numero di azioni»)


def test_i_pesi_per_capitalizzazione_con_il_frazionamento_dopo_il_deposito():
    dich = [(date(2018, 11, 1), date(2018, 10, 20), 1_000.0 * M), (date(2019, 2, 1), date(2019, 1, 20), 1_100.0 * M)]
    assert p073.azioni_al(dich, G, {}) == 1_100.0 * M
    # un frazionamento 2:1 dopo la data di riferimento (anche dopo il deposito) e fino a τ−11 compreso: si moltiplica
    assert p073.azioni_al(dich, G, {date(2019, 1, 25): 2.0}) == 2_200.0 * M
    assert p073.azioni_al(dich, G, {date(2019, 2, 20): 2.0}) == 2_200.0 * M
    assert p073.azioni_al(dich, G, {G: 3.0}) == 3_300.0 * M
    assert p073.azioni_al(dich, G, {date(2019, 1, 10): 2.0}) == 1_100.0 * M       # prima della data di riferimento: già dentro
    assert p073.azioni_al(dich, G, {date(2019, 3, 14): 2.0}) == 1_100.0 * M       # dopo τ−11: non si sa ancora
    # la capitalizzazione: le azioni per la chiusura NON rettificata di τ−11; due classi della stessa azienda pesano una volta
    codici = {"A": [(date(2019, 1, 5), 11)], "B": [(date(2019, 1, 5), 22)], "BB": [(date(2019, 2, 5), 22)], "C": [(date(2019, 1, 5), 33)],
              "VECCHIO": [(date(2017, 1, 5), 44)]}
    dichiarazioni = {11: dich, 22: [(date(2019, 2, 1), date(2019, 1, 20), 500.0 * M)], 44: dich}
    raw = {"A": {G: 20.0}, "B": {G: 100.0}, "BB": {G: 98.0}, "C": {G: 10.0}, "VECCHIO": {G: 10.0}}
    fraz = {"A": {date(2019, 2, 20): 2.0}}
    cap, senza = p073.capitalizzazioni(["A", "B", "C", "VECCHIO"], G, ["A", "B", "BB", "C", "VECCHIO", "D"], raw, codici, dichiarazioni,
                                       fraz)
    assert cap == {"A": pytest.approx(2_200.0 * M * 20.0), "B": pytest.approx(500.0 * M * 100.0 / 2)}
    assert senza == ["C", "VECCHIO"]          # C senza dichiarazioni; VECCHIO con il codice dei dirigenti di più di un anno prima
    # da solo nell'indice, B prende tutta l'azienda
    cap1, _ = p073.capitalizzazioni(["B"], G, ["B"], raw, codici, dichiarazioni, fraz)
    assert cap1 == {"B": pytest.approx(50_000.0 * M)}
    w = p073.pesi_di(cap)
    assert sum(w.values()) == pytest.approx(1.0) and w["A"] == pytest.approx(44_000 / (44_000 + 25_000))
    assert p073.pesi_di({}) == {}


def test_le_azioni_vecchie_o_troppo_poche_contano_come_senza():
    # la data di riferimento al massimo 400 giorni prima di τ−11: quella dell'anno prima sì, una di due anni prima no
    vecchia = [(date(2017, 3, 1), date(2017, 2, 10), 900.0 * M)]
    assert p073.azioni_al(vecchia, G, {}) is None
    assert p073.azioni_al([(date(2018, 3, 1), G - p073.ETA_MASSIMA, 900.0 * M)], G, {}) == 900.0 * M     # proprio 400 giorni: sì
    assert p073.azioni_al([(date(2018, 3, 1), G - p073.ETA_MASSIMA - timedelta(days=1),
                            900.0 * M)], G, {}) is None
    # una dichiarazione vecchia non torna buona con i frazionamenti (che le barre potrebbero non avere): resta fuori
    assert p073.azioni_al(vecchia, G, {date(2018, 6, 1): 4.0}) is None
    # una da 1 azione (come FOX dopo il 2019) e una capitalizzazione sotto 100 milioni: «senza il numero di azioni», con il motivo
    codici = {s: [(date(2019, 1, 5), k)] for s, k in (("V", 1), ("UNA", 2), ("PICCOLA", 3), ("BUONA", 4), ("NESSUNA", 5), ("SENZA_P", 4))}
    dichiarazioni = {1: vecchia, 2: [(date(2019, 2, 1), date(2019, 1, 20), 1.0)],
                     3: [(date(2019, 2, 1), date(2019, 1, 20), 5.0 * M)], 4: [(date(2019, 2, 1), date(2019, 1, 20), 50.0 * M)]}
    raw = {"V": {G: 50.0}, "UNA": {G: 50.0}, "PICCOLA": {G: 19.0}, "BUONA": {G: 2.0}, "NESSUNA": {G: 50.0}}
    motivi: dict[str, str] = {}
    cap, senza = p073.capitalizzazioni(sorted(codici), G, sorted(codici), raw, codici, dichiarazioni, {}, motivi)
    assert cap == {"BUONA": pytest.approx(100.0 * M / 2)}               # 50 milioni per 2 dollari: 100 milioni, al limite; due simboli
    assert senza == ["NESSUNA", "PICCOLA", "SENZA_P", "UNA", "V"]
    assert motivi == {"V": "dichiarazione di più di 400 giorni", "UNA": "sotto il minimo", "PICCOLA": "sotto il minimo",
                      "NESSUNA": "nessuna dichiarazione", "SENZA_P": "senza la chiusura"}


def test_i_depositi_dopo_tau_meno_11_non_si_usano():
    dich = sorted([(date(2018, 11, 1), date(2018, 10, 20), 1_000.0),
                   (G, date(2019, 2, 28), 1_300.0),                                    # depositato proprio a τ−11: «entro τ−11»
                   (date(2019, 3, 14), date(2019, 3, 1), 9_999.0)])                   # il giorno dopo: non si usa
    assert p073.azioni_al(dich, G, {}) == 1_300.0
    assert p073.azioni_al(dich, date(2019, 3, 12), {}) == 1_000.0
    assert p073.azioni_al(dich, date(2018, 10, 31), {}) is None
    # lo stesso giorno di deposito: quella con la data di riferimento più recente; i numeri non positivi non contano
    stesso = [(date(2019, 2, 1), date(2018, 12, 31), 700.0), (date(2019, 2, 1), date(2019, 1, 20), 800.0),
              (date(2019, 3, 1), date(2019, 2, 20), 0.0)]
    assert p073.azioni_al(stesso, G, {}) == 800.0
    # il codice SEC del simbolo: solo dai moduli dei dirigenti depositati prima di τ−11
    codici = {"A": [(date(2018, 6, 1), 11), (G, 99)]}
    milioni = [(a, b, n * M) for a, b, n in dich]
    cap, senza = p073.capitalizzazioni(["A"], G, ["A"], {"A": {G: 10.0}}, codici, {11: milioni, 99: [(G, G, 5.0 * M)]}, {})
    assert cap == {"A": pytest.approx(13_000.0 * M)} and senza == []


# --- l'esecuzione all'asta di chiusura -------------------------------------------------------------------------------------------------
CAL_E = feriali("2019-02-01", "2019-04-30")
F_E = finestra(CAL_E, (2019, 3))


def un_conto(frazionamento_a: float | None = None, frazionarie: bool = False):
    rng = np.random.default_rng(73)
    a = pd.Series(40 * np.exp(np.cumsum(rng.normal(0, 0.02, len(CAL_E)))), index=CAL_E)
    s = pd.Series(280 * np.exp(np.cumsum(rng.normal(0, 0.01, len(CAL_E)))), index=CAL_E)
    fr = None
    if frazionamento_a:
        a = a.where(np.array([d >= F_E.entrata for d in CAL_E]), a * frazionamento_a)      # prima dello stacco il prezzo era più alto
        fr = pd.Series({F_E.entrata: frazionamento_a})
    barre = {"A": barre_di(a, fr), "SPY": barre_di(s)}
    prezzi = {F_E.segnale: {"A": a[F_E.entrata] * (frazionamento_a or 1.0), "SPY": s[F_E.entrata]}}
    piani = {F_E.segnale: {"A": -0.95, "SPY": 0.95}}
    costi = {k: Costi(mezzo_scarto=3e-4, slittamento=2e-4, per_azione=0.005, minima=1.0, prestito_annuo=0.005) for k in barre}
    r = simula_conto({k: p073.all_asta(v) for k, v in barre.items()}, p073.strategia_all_asta(piani, prezzi, {F_E.decisione_uscita},
                                                                                               frazionarie),
                     costi, capitale=100_000.0, liquida_dopo=5, leva_massima=2.0, frazionarie=frazionarie)
    return r, a, s


def test_la_finestra_da_tau_meno_10_a_tau_meno_4_all_asta_di_chiusura():
    r, a, s = un_conto()
    e = r.esecuzioni
    assert set(e["giorno"]) == {F_E.entrata, F_E.uscita}
    entra = e[e["giorno"] == F_E.entrata]
    assert list(entra["simbolo"]) == ["A", "SPY"]                                      # prima la vendita allo scoperto, poi lo SPY
    xa, xs = entra.iloc[0], entra.iloc[1]
    assert xa["quantita"] == math.trunc(-0.95 * 100_000 / a[F_E.entrata]) and xs["quantita"] == math.trunc(0.95 * 100_000 / s[F_E.entrata])
    assert xa["prezzo"] == pytest.approx(a[F_E.entrata] * (1 - 5e-4))               # alla chiusura di τ−10, con metà scarto e slittamento
    assert xs["prezzo"] == pytest.approx(s[F_E.entrata] * (1 + 5e-4))
    esce = e[e["giorno"] == F_E.uscita]
    assert list(esce["simbolo"]) == ["SPY", "A"] and (esce["quantita"].to_numpy() == [-xs["quantita"], -xa["quantita"]]).all()
    assert esce.iloc[1]["prezzo"] == pytest.approx(a[F_E.uscita] * (1 + 5e-4))
    # il conto tiene i rendimenti da τ−9 a τ−4: prima di τ−10 e dopo τ−4 è fermo in contanti
    v = r.valore
    assert (v[[d < F_E.entrata for d in v.index]] == 100_000.0).all()
    dopo = v[[d >= F_E.uscita for d in v.index]]
    assert (dopo == dopo.iloc[0]).all()
    dentro = [d for d in CAL_E if F_E.entrata < d <= F_E.uscita]
    assert len(dentro) == 6
    # a τ−10 il conto perde solo i costi (eseguito e valutato alla stessa chiusura) e la prima notte di prestito
    costi_entrata = float(entra["commissione"].sum() + entra["scarto"].sum())
    prestito = -xa["quantita"] * a[F_E.entrata] * 0.005 / 252
    assert v[F_E.entrata] == pytest.approx(100_000.0 - costi_entrata - prestito)
    # nei giorni dentro, il conto segue lo SPY meno A (95% e 95%)
    d1 = dentro[1]
    atteso = xs["quantita"] * (s[d1] - s[dentro[0]]) + xa["quantita"] * (a[d1] - a[dentro[0]]) + xa["quantita"] * a[d1] * 0.005 / 252
    assert v[d1] - v[dentro[0]] == pytest.approx(atteso)
    # la misura degli ordini: il valore del conto a τ−10 conta anche una posizione rimasta aperta, alla chiusura di τ−10
    st = type("S", (), {})()
    st.contanti, st.azioni, st.ultimo_prezzo = 50_000.0, {"B": 100.0}, {"B": 400.0}
    ordini = p073.strategia_all_asta({G: {"A": -0.5}}, {G: {"A": 10.0, "B": 500.0}}, set())(G, None, st)
    assert {k: o.quantita for k, o in ordini} == {"A": -5_000.0, "B": -100.0}       # (50'000 + 100 × 500) × 0,5 / 10
    assert p073.strategia_all_asta({G: {"A": -0.5}}, {G: {}}, set())(G, None, st) == [("B", ordini[1][1])]   # A senza τ−10: saltato


def test_un_frazionamento_proprio_a_tau_meno_10_e_le_frazioni():
    r, a, s = un_conto(frazionamento_a=2.0)
    x = r.esecuzioni[(r.esecuzioni["giorno"] == F_E.entrata) & (r.esecuzioni["simbolo"] == "A")].iloc[0]
    assert x["quantita"] == 2 * math.trunc(-0.95 * 100_000 / (2 * a[F_E.entrata]))       # in azioni di prima, poi riportate dal simulatore
    assert abs(x["quantita"] * a[F_E.entrata] / 100_000 + 0.95) < 2 * a[F_E.entrata] / 100_000
    fr, _, _ = un_conto(frazionarie=True)
    y = fr.esecuzioni[(fr.esecuzioni["giorno"] == F_E.entrata)].set_index("simbolo")["quantita"]
    assert y["A"] == pytest.approx(-0.95 * 100_000 / a[F_E.entrata]) and y["SPY"] == pytest.approx(0.95 * 100_000 / s[F_E.entrata])
    assert fr.esecuzioni.groupby("simbolo")["quantita"].sum().abs().max() < 1e-9                     # tutto chiuso a τ−4
    # le azioni intere, da leggere: quanti restano a zero e il peso vero dei venduti
    arr = p073.arrotondamento({G: {"A": -0.9, "CARO": -0.05, "SPY": 0.95}}, {G: {"A": 10.0, "CARO": 6_000.0, "SPY": 300.0}},
                              pd.Series({G: 100_000.0}))
    assert arr[0, 0] == 1 and arr[0, 1] == pytest.approx(0.9)


# --- la condizione 6 ---------------------------------------------------------------------------------------------------------------------
def tratti(salti: dict[str, dict[date, float]]):
    """Chiusure piatte di L1, L2 e SPY su CAL_E, con i rendimenti di un giorno dati."""
    out = {}
    for s in ("L1", "L2", "SPY"):
        x, v = 100.0, {}
        for d in CAL_E:
            x *= 1 + salti.get(s, {}).get(d, 0.0)
            v[d] = x
        out[s] = p073.Chiusure.da(pd.Series(v))
    return out


def test_la_condizione_6_e_i_pesi_riportati_al_quarto_giorno():
    pos = {d: k for k, d in enumerate(CAL_E)}
    dentro = [d for d in CAL_E if F_E.entrata < d <= F_E.uscita]
    giorni_b = [d for d in CAL_E if F_E.inizio_b < d <= F_E.fine_b]
    assert len(giorni_b) == 4
    # L1 perde il 6% nella finestra, niente nei giorni 5-8; lo SPY fermo: (a) più bassa di (b)
    c = tratti({"L1": {dentro[2]: -0.06}})
    pesi = {"L1": 0.5, "L2": 0.5}
    x = p073.tratti_del_mese(F_E, pesi, {k: c[k] for k in ("L1", "L2")}, c["SPY"], pos)
    assert x["a"] == pytest.approx(-0.06 * 0.5 / 6 * 1e4) and x["b"] == pytest.approx(0.0) and x["b_lettera"] == pytest.approx(0.0)
    # lo SPY sale nella finestra: si toglie
    c2 = tratti({"L1": {dentro[2]: -0.06}, "SPY": {dentro[0]: 0.01}})
    assert p073.tratti_del_mese(F_E, pesi, {k: c2[k] for k in ("L1", "L2")}, c2["SPY"], pos)["a"] == pytest.approx((-0.03 - 0.01) / 6 * 1e4)
    # i pesi di τ−11 contengono il guadagno dei giorni 5-8: L1 sale del 10% lì; con le capitalizzazioni uguali al 4° giorno i pesi
    # di τ−11 sono 110 e 100. Con quelli (b) pesa di più chi è salito (la lettura alla lettera, spinta in su); riportati al 4° giorno no
    c3 = tratti({"L1": {giorni_b[1]: 0.10}})
    w = p073.pesi_di({"L1": 110.0, "L2": 100.0})
    y = p073.tratti_del_mese(F_E, w, {k: c3[k] for k in ("L1", "L2")}, c3["SPY"], pos)
    assert y["b"] == pytest.approx(0.10 * 0.5 / 4 * 1e4) and y["b_lettera"] == pytest.approx(0.10 * 110 / 210 / 4 * 1e4)
    assert y["b_lettera"] > y["b"]
    assert p073.riportati(w, {k: c3[k] for k in ("L1", "L2")}, F_E.inizio_b, F_E.segnale) == pytest.approx({"L1": 0.5, "L2": 0.5})
    # il resto del mese: da τ del mese prima a τ−10 e da τ−4 a τ
    c4 = tratti({"L1": {F_E.tau: -0.02}})
    z = p073.tratti_del_mese(F_E, pesi, {k: c4[k] for k in ("L1", "L2")}, c4["SPY"], pos)
    n = pos[F_E.tau] - pos[F_E.uscita] + pos[F_E.entrata] - pos[F_E.tau_prima]
    assert z["resto"] == pytest.approx(-0.01 / n * 1e4) and z["a"] == pytest.approx(0.0)
    # l'esito: la media di (a) più bassa di quella di (b), sui mesi con tutte e due
    mesi = [{"esito": "dentro", "a": -3.0, "b": 1.0, "b_lettera": 2.0, "resto": 0.0}, {"esito": "dentro", "a": -1.0, "b": np.nan},
            {"esito": "dentro", "a": 1.0, "b": -1.0, "b_lettera": -1.0, "resto": 0.0}, {"esito": "meno di 300", "a": -50.0, "b": 50.0}]
    k = p073.condizione_6(mesi)
    assert k["n"] == 2 and k["passa"] and list(k["a"]) == [-3.0, 1.0]
    assert not p073.condizione_6([{"esito": "dentro", "a": 2.0, "b": 1.0}])["passa"]
    assert not p073.condizione_6([])["passa"]
    # decide (b) con i pesi riportati al 4° giorno, non quella alla lettera: (a) fra le due, la condizione è falsa
    k = p073.condizione_6([{"esito": "dentro", "a": 0.0, "b": -1.0, "b_lettera": 1.0}])
    assert not k["passa"] and k["passa_lettera"]
    # la miscela entra solo con le cinque condizioni e la condizione 6
    assert p073.esito_miscela({"entra": True}, {"cond6": {"passa": True}})
    assert not p073.esito_miscela({"entra": True}, {"cond6": {"passa": False}})
    assert not p073.esito_miscela({"entra": False}, {"cond6": {"passa": True}})


def test_i_tratti_hanno_la_regola_della_prova_28():
    giorni = feriali("2019-01-02", "2019-06-28")
    x = prezzi_su(giorni, seme=5)
    buco = x.drop([d for d in giorni if date(2019, 3, 4) <= d <= date(2019, 3, 20)])        # sparisce per più di 7 giorni
    for serie in (x, buco, buco.drop(date(2019, 1, 15))):
        c = p073.Chiusure.da(serie)
        for g0, g1 in ((date(2019, 1, 15), date(2019, 2, 15)), (date(2019, 2, 20), date(2019, 4, 10)),
                       (date(2019, 1, 12), date(2019, 6, 30))):
            assert c.ritorno(g0, g1) == pytest.approx(ritorno(serie, g0, g1))
    assert p073.Chiusure.da(buco).ritorno(date(2019, 3, 5), date(2019, 3, 19)) is None
    assert p073.Chiusure.da(x).al(date(2019, 1, 1)) is None and p073.Chiusure.da(x).al(date(2019, 1, 5)) == x[date(2019, 1, 4)]


# --- il momento per azienda: i cambi di simbolo ------------------------------------------------------------------------------------------
GIORNI_C = feriali("2018-01-02", "2020-12-31")
L_C, J_C = date(2019, 5, 31), date(2019, 6, 3)          # l'ultima barra del simbolo vecchio e la prima del nuovo (un lunedì)
SPY_C = p073.Chiusure.da(pd.Series(300.0, index=pd.Index(GIORNI_C, dtype=object)))     # uno SPY fermo


def un_cambio(stacchi_nel_vecchio: bool = False, altra_prima: bool = False, senza_vecchio: bool = False, dividendo: float = 2.0,
              scritto: bool = True):
    """Un'azienda (guadagno vero `vero`) che il 3 giugno 2019 cambia simbolo da V a N con un raggruppamento 1:3 e una scissione valutata
    `dividendo` dollari quel giorno (come DWDP→DD). Il vecchio ha le chiusure rettificate in un'altra scala; con `altra_prima` il simbolo
    N prima del cambio era un'altra azienda (come DOC); con `stacchi_nel_vecchio` Alpaca scrive gli stacchi del giorno sotto V (e anche
    stacchi di V dopo il cambio, che non devono contare); senza `scritto` Alpaca non ha la scissione da nessuna parte."""
    vero = prezzi_su(GIORNI_C, seme=7)
    vecchi, nuovi = [d for d in GIORNI_C if d <= L_C], [d for d in GIORNI_C if d >= J_C]
    rapporto = 1 / 3
    p0 = float(vero[L_C])
    p1 = float(vero[J_C] / vero[L_C]) * (p0 - dividendo) / rapporto          # il prezzo scambiato dopo il raggruppamento
    raw_n = {d: p1 * float(vero[d] / vero[J_C]) for d in nuovi}
    rett_n = pd.Series(raw_n)
    if altra_prima:
        altra = {d: 7.0 + 0.01 * k for k, d in enumerate(vecchi)}
        raw_n, rett_n = {**altra, **raw_n}, pd.concat([pd.Series(altra), rett_n])
    chiusure = {"N": p073.Chiusure.da(rett_n)}
    raw = {"N": raw_n}
    if not senza_vecchio:
        chiusure["V"] = p073.Chiusure.da(pd.Series({d: 0.9 * float(vero[d]) for d in vecchi}))
        raw["V"] = {d: float(vero[d]) for d in vecchi}
    fraz, divid, stacchi = {"N": {J_C: rapporto}}, {"N": {J_C: dividendo}} if scritto else {}, {}
    if stacchi_nel_vecchio:
        fraz, divid = {}, {}
        stacchi = {"V": [(date(2019, 3, 1), 1.0, 0.5), (J_C, rapporto, 0.0), (J_C, 1.0, dividendo),
                         (date(2019, 6, 4), 0.5, 0.0), (date(2019, 9, 3), 1.0, 5.0)]}     # gli ultimi due dopo J: un'altra azienda
    return vero, chiusure, raw, fraz, divid, stacchi


def test_un_titolo_rinominato_ha_il_momento_nella_finestra_dopo_il_cambio():
    da, a, segnale = date(2018, 12, 31), date(2020, 4, 30), date(2020, 6, 15)     # m−13 prima del cambio, m−2 e τ−11 dopo
    for kw in ({}, {"stacchi_nel_vecchio": True}, {"altra_prima": True}):
        vero, chiusure, raw, fraz, divid, stacchi = un_cambio(**kw)
        atteso = float(vero[a] / vero[da]) - 1
        for giorno in (J_C, date(2019, 5, 1), date(2019, 6, 17)):              # il giorno del file giusto, in anticipo, in ritardo
            if kw.get("altra_prima") and giorno < J_C:
                continue                                                       # con un'altra azienda prima serve il giorno giusto
            storie, giunte = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", giorno)], stacchi, SPY_C)
            # gli stacchi del vecchio dopo J (di un'altra azienda) non contano: il guadagno del giorno è quello vero
            assert giunte == [p073.Giunta("V", "N", giorno, L_C, J_C, pytest.approx(float(vero[J_C] / vero[L_C]) - 1))]
            assert giunte[0].unita and giunte[0].spy == 0.0
            assert p073.momento(storie["N"], da, a, segnale) == pytest.approx(atteso)
            # dal cambio in poi la storia è il simbolo nuovo tale e quale; le barre di N prima del cambio non entrano
            assert all(storie["N"].valori[d] == chiusure["N"].valori[d] for d in storie["N"].giorni if d >= J_C)
            assert storie["N"].giorni == GIORNI_C
        # senza la storia per azienda il simbolo nuovo non avrebbe il momento (o mescolerebbe due aziende)
        vecchio = p073.momento(chiusure["N"], da, a, segnale)
        assert vecchio is None or abs(vecchio - atteso) > 0.5
    # senza la chiusura del vecchio: la storia comincia con il nuovo, e il momento manca finché non c'è un anno
    vero, chiusure, raw, fraz, divid, stacchi = un_cambio(senza_vecchio=True, altra_prima=True)
    storie, giunte = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", J_C)], stacchi, SPY_C)
    assert giunte == [p073.Giunta("V", "N", J_C, None, J_C, None)] and storie["N"].giorni[0] == J_C
    assert p073.momento(storie["N"], da, a, segnale) is None
    # un'azienda che cambia due volte (come HCP→PEAK→DOC): N diventa M il 1° settembre 2020, e la storia di M usa quella di N
    vero, chiusure, raw, fraz, divid, stacchi = un_cambio()
    secondo = date(2020, 9, 1)
    tutto = raw["N"]
    raw["N"], raw["M"] = {d: x for d, x in tutto.items() if d < secondo}, {d: x for d, x in tutto.items() if d >= secondo}
    chiusure["N"], chiusure["M"] = (p073.Chiusure.da(pd.Series(raw[k])) for k in ("N", "M"))
    storie, giunte = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("N", "M", secondo), ("V", "N", J_C)], stacchi, SPY_C)
    assert [x.nuovo for x in giunte] == ["N", "M"]
    assert giunte[1].ritorno == pytest.approx(float(vero[secondo] / vero[date(2020, 8, 31)]) - 1)
    a2, s2 = date(2020, 10, 30), date(2020, 11, 16)
    assert p073.momento(storie["M"], da, a2, s2) == pytest.approx(float(vero[a2] / vero[da]) - 1)
    assert p073.simboli_vecchi(["M", "X"], [("N", "M", secondo), ("V", "N", J_C)]) == ["N", "V"]


def test_la_regola_del_15_per_cento_sul_giorno_del_cambio():
    da, a, segnale = date(2018, 12, 31), date(2020, 4, 30), date(2020, 6, 15)
    # una scissione grande (il 30% del prezzo) che Alpaca non ha da nessuna parte: il giorno del cambio sembra un crollo del 30%
    vero, chiusure, raw, fraz, divid, stacchi = un_cambio(dividendo=0.3 * float(prezzi_su(GIORNI_C, seme=7)[L_C]), scritto=False)
    finto = float(vero[J_C] / vero[L_C]) * 0.7 - 1
    storie, giunte = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", J_C)], stacchi, SPY_C)
    assert giunte == [p073.Giunta("V", "N", J_C, L_C, J_C, pytest.approx(finto), fuori=True)] and not giunte[0].unita
    assert storie["N"].giorni[0] == J_C and p073.momento(storie["N"], da, a, segnale) is None       # la storia comincia in J
    # la stessa scissione scritta: la storia si unisce
    vero, chiusure, raw, fraz, divid, stacchi = un_cambio(dividendo=0.3 * float(prezzi_su(GIORNI_C, seme=7)[L_C]))
    storie, giunte = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", J_C)], stacchi, SPY_C)
    assert giunte[0].unita and p073.momento(storie["N"], da, a, segnale) == pytest.approx(float(vero[a] / vero[da]) - 1)
    # il confronto è con lo SPY degli stessi giorni (da L a J), in valore assoluto, oltre il 15%
    vero, chiusure, raw, fraz, divid, stacchi = un_cambio(dividendo=0.3 * float(prezzi_su(GIORNI_C, seme=7)[L_C]), scritto=False)
    for salto, fuori in ((-0.20, False), (finto + 0.149, False), (finto + 0.151, True), (finto - 0.151, True), (+0.10, True)):
        spy = p073.Chiusure.da(pd.Series({d: 300.0 * (1 + salto if d >= J_C else 1.0) for d in GIORNI_C}))
        _, g = p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", J_C)], stacchi, spy)
        assert g[0].fuori == fuori and g[0].spy == pytest.approx(salto)
    # uno SPY senza quei giorni: la storia comincia in J
    spy_corto = p073.Chiusure.da(pd.Series({d: 300.0 for d in GIORNI_C if d > J_C}))
    assert p073.storie_per_azienda(chiusure, raw, fraz, divid, [("V", "N", J_C)], stacchi, spy_corto)[1][0].fuori


def test_un_simbolo_riassegnato_non_mescola_due_aziende_e_un_rinominato_ha_il_momento():
    f = p073.fonti_finte(seme=3)
    d = p073.le_decisioni(f)
    _, rett, _ = f.prezzi(["T010", "T010N", "T011"])
    per_mese = {m["mese"]: m for m in d["mesi"]}
    cambio = p073.RIASSEGNA_FINTO
    for x in d["finestre"]:
        if x.mese < (2017, 2):
            continue
        rec = per_mese[x.mese]
        if x.fine_m13 < cambio <= x.uscita:                    # la finestra mescolerebbe due aziende: senza il momento, contato
            assert "T011" not in rec["momenti"] and rec[p073.MOMENTO_CAMBIO] >= 1
        elif "T011" in rec["momenti"]:                          # prima solo la prima azienda, dopo solo la seconda
            r = rett["T011"]
            assert rec["momenti"]["T011"] == pytest.approx(r[x.fine_m2] / r[x.fine_m13] - 1)
            assert (x.uscita < cambio) or (x.fine_m13 >= cambio)
    assert sum(per_mese[m][p073.MOMENTO_CAMBIO] for m in per_mese) == 13      # da marzo 2019 a marzo 2020
    # T010 diventa T010N il 3 aprile 2020 (2:1 quel giorno): nella finestra di luglio 2020 T010N ha il momento dell'azienda
    rec = per_mese[(2020, 7)]
    x = {w.mese: w for w in d["finestre"]}[(2020, 7)]
    assert x.fine_m13 < p073.CAMBIA_FINTO < x.fine_m2
    assert rec["momenti"]["T010N"] == pytest.approx(2 * rett["T010N"][x.fine_m2] / rett["T010"][x.fine_m13] - 1)
    assert [x for x in d["giunte"] if x.nuovo == "T010N"] == [p073.Giunta(
        "T010", "T010N", p073.CAMBIA_FINTO, date(2020, 4, 2), p073.CAMBIA_FINTO,
        pytest.approx(rett["T010N"][p073.CAMBIA_FINTO] * 2 / rett["T010"][date(2020, 4, 2)] - 1))]
    # senza la storia per azienda (la finta senza cambi) T010N mescolerebbe due aziende: un altro numero
    d0 = p073.le_decisioni(replace(f, cambi=[], indietro=[]))
    assert {m["mese"]: m for m in d0["mesi"]}[(2020, 7)]["momenti"]["T010N"] != pytest.approx(rec["momenti"]["T010N"], rel=0.1)


def test_un_simbolo_nuovo_che_prima_era_un_altra_azienda_nell_indice_ha_il_suo_momento():
    # come DD: E.I. du Pont nell'indice fino all'agosto 2017, poi DWDP→DD nel 2019. Qui T010N, un'altra azienda fino al cambio del
    # 3 aprile 2020, è nell'indice fino a giugno 2018: prima di J il suo momento viene dalle sue barre, non dalla storia di T010
    f = p073.fonti_finte(seme=3)
    membri = {g: (m | {"T010N"}) if g < date(2018, 7, 1) else m for g, m in f.membri.items()}
    d = p073.le_decisioni(replace(f, membri=membri))
    _, rett, _ = f.prezzi(["T010N"])
    r = rett["T010N"]
    visti = 0
    for x in d["finestre"]:
        rec = {m["mese"]: m for m in d["mesi"]}[x.mese]
        if x.mese < (2017, 2) or "T010N" not in rec["momenti"] or x.segnale >= p073.CAMBIA_FINTO:
            continue
        assert rec["momenti"]["T010N"] == pytest.approx(r[x.fine_m2] / r[x.fine_m13] - 1)
        visti += 1
    assert visti >= 15


def test_le_decisioni_si_fermano_se_il_calendario_di_alpaca_non_e_quello_dello_spy():
    f = p073.fonti_finte(seme=3)
    cal = f.giorni()
    with pytest.raises(SystemExit, match="calendario di Alpaca"):
        p073.le_decisioni(replace(f, giorni=lambda: [d for d in cal if d != date(2019, 7, 9)]))


def test_un_cambio_all_indietro_della_composizione():
    # come PCLN→BKNG: la composizione scrive sempre T012N, che ha barre solo dal 27 febbraio 2018; T012 non è mai nella composizione
    f = p073.fonti_finte(seme=3)
    assert all("T012" not in m for m in f.membri.values()) and sum("T012N" in m for m in f.membri.values()) > 100
    d = p073.le_decisioni(f)
    assert "T012" in d["vecchi"] and d["indietro"] == [("T012", "T012N", p073.INDIETRO_FINTO)]
    _, rett, _ = f.prezzi(["T012", "T012N"])
    vecchio, nuovo = rett["T012"], rett["T012N"]
    assert vecchio.index[-1] < p073.INDIETRO_FINTO == nuovo.index[0]
    giunta = [x for x in d["giunte"] if x.nuovo == "T012N"]
    assert len(giunta) == 1 and giunta[0].unita and giunta[0].prima == p073.INDIETRO_FINTO
    per_mese = {m["mese"]: m for m in d["mesi"]}
    prima = dopo = dodici = 0
    for x in d["finestre"]:
        if x.mese < (2017, 2):
            continue
        rec = per_mese[x.mese]
        if x.segnale < p073.INDIETRO_FINTO:                    # prima del cambio: letto come T012, con le sue barre
            assert "T012N" not in rec["momenti"] and rec["di_oggi"] == []
            if ("T012N", "T012") in rec["letti"]:
                assert rec["momenti"]["T012"] == pytest.approx(vecchio[x.fine_m2] / vecchio[x.fine_m13] - 1)
                prima += 1
            continue
        assert "T012" not in rec["momenti"] and not rec["letti"]
        if "T012N" in rec["momenti"]:                          # dopo: il momento dell'azienda, anche a cavallo del cambio
            a = nuovo[x.fine_m2] if x.fine_m2 >= p073.INDIETRO_FINTO else vecchio[x.fine_m2]
            b = nuovo[x.fine_m13] if x.fine_m13 >= p073.INDIETRO_FINTO else vecchio[x.fine_m13]
            assert rec["momenti"]["T012N"] == pytest.approx(a / b - 1)
            dopo += 1
            dodici += x.fine_m13 < p073.INDIETRO_FINTO < x.fine_m2
    assert prima >= 11 and dopo >= 70 and dodici >= 9               # tutte le finestre con la composizione che lo scrive
    assert sum(m[p073.MOMENTO_CAMBIO] for m in d["mesi"]) == 13     # solo T011: T012N non perde un anno di momento
    # il numero di azioni prima del cambio (T012 senza codici: quello di T012N) e subito dopo (T012N senza codici fino ad aprile)
    conto = d["piani"]["conto"]
    assert any("T012" in p for g, p in conto.items() if g < p073.INDIETRO_FINTO)
    assert any("T012N" in p for g, p in conto.items() if p073.INDIETRO_FINTO <= g < p073.CODICI_INDIETRO_FINTO)
    assert all(m["senza_azioni"] == (["SENZA_AZIONI"] if "SENZA_AZIONI" in m["perdenti"] else []) for m in d["mesi"]
               if m["esito"] == "dentro")
    # senza leggere il vecchio (la composizione presa alla lettera) T012N resta senza la chiusura di τ−11 per 13 mesi: si conta
    d1 = p073.le_decisioni(replace(f, indietro=[]))
    oggi = [m["mese"] for m in d1["mesi"] if "T012N" in m["di_oggi"]]
    assert oggi and max(oggi) == (2018, 2) and min(oggi) == (2017, 2) and len(oggi) >= 12
    assert all("T012" not in m["momenti"] for m in d1["mesi"])
    testo = "\n".join(p073.righe_dei_cambi(d1))
    assert f"Simbolo di oggi nella composizione** (membri senza la barra di τ−11 che hanno barre solo più avanti, contati fra i «senza la "\
           f"chiusura di τ−11»): {len(oggi)} titoli-mese: T012N {len(oggi)} (dal 2017-02 al 2018-02)" in testo
    testo = "\n".join(p073.righe_dei_cambi(d))
    assert f"titoli-mese letti con il vecchio {prima}: T012 per T012N {prima} (dal 2017-02 al 2018-02)" in testo
    assert "Giunte scartate dalla regola del 15%** (il guadagno del giorno del cambio lontano da quello dello SPY più del 15%: la storia "\
           "comincia con il nuovo) 0." in testo


def test_un_cambio_all_indietro_scartato_doppio_o_solo_fra_quelli_all_indietro():
    f = p073.fonti_finte(seme=3)
    d = p073.le_decisioni(f)
    per_mese = {m["mese"]: m for m in d["mesi"]}
    # la coppia solo fra i cambi all'indietro (non fra i cambi): è un cambio lo stesso, con la stessa storia
    d1 = p073.le_decisioni(replace(f, cambi=[x for x in f.cambi if x[1] != "T012N"]))
    assert d1["giunte"] == d["giunte"] and d1["piani"] == d["piani"]
    assert [m["momenti"] for m in d1["mesi"]] == [m["momenti"] for m in d["mesi"]]
    # l'azienda scritta due volte nello stesso mese (come KORS e CPRI nel 2016-2018): conta una volta, niente cambia
    membri = {g: (m | {"T012"}) if g < date(2017, 9, 1) else m for g, m in f.membri.items()}
    d2 = p073.le_decisioni(replace(f, membri=membri))
    assert [m["membri"] for m in d2["mesi"]] == [m["membri"] for m in d["mesi"]] and d2["piani"] == d["piani"]
    # uno stacco del giorno del cambio che Alpaca non ha (la chiusura del nuovo dimezzata senza frazionamento): la regola del 15%
    # scarta la parte del vecchio, e T012N resta «senza il momento per cambio di simbolo» finché non ha un anno suo (si conta)
    vera = f.prezzi

    def prezzi(simboli):
        barre, rett, senza = vera(simboli)
        if "T012N" in barre:
            barre = {**barre, "T012N": barre["T012N"].assign(close=barre["T012N"]["close"] * 0.5)}
        return barre, rett, senza
    d3 = p073.le_decisioni(replace(f, prezzi=prezzi))
    g = [x for x in d3["giunte"] if x.nuovo == "T012N"]
    assert len(g) == 1 and g[0].fuori and g[0].ritorno == pytest.approx(-0.5, abs=0.06)
    attesi = [x.mese for x in d3["finestre"] if x.segnale >= p073.INDIETRO_FINTO and x.fine_m13 < p073.INDIETRO_FINTO
              and "T012N" in per_mese[x.mese]["momenti"]]
    assert len(attesi) >= 9
    for x in d3["finestre"]:
        r3 = {m["mese"]: m for m in d3["mesi"]}[x.mese]
        if x.mese in attesi:
            assert "T012N" not in r3["momenti"] and r3[p073.MOMENTO_CAMBIO] == per_mese[x.mese][p073.MOMENTO_CAMBIO] + 1
        elif x.mese >= (2017, 2):
            assert r3[p073.MOMENTO_CAMBIO] == per_mese[x.mese][p073.MOMENTO_CAMBIO]
    testo = "\n".join(p073.righe_dei_cambi(d3))
    assert "comincia con il nuovo) 1: T012→T012N 2018-02-26→2018-02-27 " in testo and "contro lo SPY" in testo


def test_i_cambi_di_simbolo_del_file_e_gli_stacchi_dei_vecchi(monkeypatch):
    cambi = p073.cambi_del_file()
    assert len(cambi) == 18 + len(p073.CAMBI_IN_PIU) + len(p073.INDIETRO) and cambi == sorted(cambi, key=lambda x: (x[2], x[0]))
    assert ("UTX", "RTX", date(2020, 4, 3)) in cambi and ("PEAK", "DOC", date(2024, 3, 4)) in cambi and ("HCP", "PEAK", date(2019, 11, 1)) in cambi
    assert set(p073.INDIETRO) <= set(cambi) and ("PCLN", "BKNG", date(2018, 2, 27)) in cambi and len(p073.INDIETRO) == 16
    nuovi = [n for _, n, _ in cambi]
    assert len(nuovi) == len(set(nuovi)) and all(g <= p073.FINO for _, _, g in cambi)
    # i simboli vecchi riusati da un'altra azienda dopo il cambio sono fra i tagli, con il giorno del cambio
    assert all(p073.TAGLI[v] == g for v, _, g in p073.INDIETRO if v in ("UA", "AA", "DLPH"))
    # il codice SEC dei cambi all'indietro: quello del primo deposito del nuovo (fino al 2024), per il vecchio e per il nuovo
    codici = {"BKNG": [(date(2018, 3, 16), 7), (date(2019, 1, 2), 7)], "CPRI": [(date(2019, 2, 11), 9)], "IQV": [(date(2025, 1, 3), 5)]}
    assert p073.stessa_azienda([("PCLN", "BKNG", date(2018, 2, 27)), ("KORS", "CPRI", date(2019, 1, 2)), ("Q", "IQV", date(2017, 11, 15))],
                               codici) == {"PCLN": 7, "BKNG": 7, "KORS": 9, "CPRI": 9}
    cap, senza = p073.capitalizzazioni(["PCLN"], G, ["PCLN"], {"PCLN": {G: 10.0}}, codici, {7: [(date(2019, 2, 1), date(2019, 1, 20), 50 * M)]},
                                       {}, stessa={"PCLN": 7})
    assert cap == {"PCLN": pytest.approx(500 * M)} and senza == []
    assert p073.capitalizzazioni(["PCLN"], G, ["PCLN"], {"PCLN": {G: 10.0}}, codici, {7: [(date(2019, 2, 1), date(2019, 1, 20), 50 * M)]},
                                 {})[1] == ["PCLN"]
    # il simbolo letto: il vecchio con τ−11 prima di J (anche due cambi di fila), il nuovo da J in poi
    letto = {"N": ("V", date(2018, 2, 27)), "V": ("W", date(2017, 1, 3))}
    assert [p073.simbolo_letto("N", g, letto) for g in (date(2016, 12, 14), date(2017, 6, 13), date(2018, 2, 26), date(2018, 2, 27))] == [
        "W", "V", "V", "N"]
    assert p073.simbolo_letto("X", date(2016, 1, 4), letto) == "X"
    # gli stacchi del vecchio dall'archivio: frazionamenti, dividendi, scissioni valutate all'apertura del nuovo; niente dal 2025
    az = pd.DataFrame({"data": [date(2019, 5, 1), date(2019, 6, 3), date(2019, 6, 3), date(2025, 2, 3)],
                       "tipo": ["dividendo", "frazionamento", "scissione", "dividendo"], "rapporto": [1.0, 1 / 3, 0.5, 1.0],
                       "importo": [0.38, np.nan, np.nan, 9.0], "nuovo": [None, None, "CTVA", None]})
    monkeypatch.setattr(p073.archivio, "carica", lambda s, tipo: az if s == "DWDP" else None)
    monkeypatch.setattr(p073.p003, "_apertura", lambda s, d, tipo: 26.0 if (s, d) == ("CTVA", date(2019, 6, 3)) else None)
    assert p073.stacchi_veri(["DWDP", "ALTRO"]) == {"DWDP": [(date(2019, 5, 1), 1.0, 0.38), (date(2019, 6, 3), 1 / 3, 0.0),
                                                            (date(2019, 6, 3), 1.0, 13.0)], "ALTRO": []}


def test_lo_spy_dell_esame_dal_giorno_prima_del_primo_giorno():
    cal = feriali("2015-12-28", "2016-02-29", senza=(date(2016, 1, 1),))
    x = prezzi_su(cal, seme=11)
    giorni = [d for d in cal if d >= date(2016, 1, 1)]
    r = p073.spy_dell_esame(x, cal, giorni)
    assert list(r.index) == giorni and r.iloc[0] == pytest.approx(x[date(2016, 1, 4)] / x[date(2015, 12, 31)] - 1)
    with pytest.raises(SystemExit, match="non ha la chiusura prima"):
        p073.spy_dell_esame(x, giorni, giorni)
    with pytest.raises(SystemExit, match="non sono quelli della serie"):
        p073.spy_dell_esame(x.drop(date(2016, 2, 1)), cal, giorni)


# --- nessuno sguardo nel futuro e niente dal 2025 -------------------------------------------------------------------------------------
def fonti_con(f: p073.Fonti, cambia) -> p073.Fonti:
    """Le stesse fonti con i prezzi dei titoli cambiati da `cambia(serie)` (chiusure rettificate e barre insieme; lo SPY no)."""
    vera = f.prezzi

    def prezzi(simboli):
        barre, rett, senza = vera(simboli)
        b2, r2 = {}, {}
        for s, x in rett.items():
            nuovo = cambia(x)
            fattore = (nuovo / x).to_numpy()
            giorni = pd.Index(barre[s].index.tz_convert("America/New_York").date)
            b2[s] = barre[s].assign(**{k: barre[s][k].to_numpy() * fattore[x.index.get_indexer(giorni)]
                                       for k in ("open", "high", "low", "close")})
            r2[s] = nuovo
        return b2, r2, senza
    return replace(f, prezzi=prezzi)


def test_nessuno_sguardo_nel_futuro_nelle_decisioni_e_niente_dal_2025():
    f = p073.fonti_finte(seme=3)
    d = p073.le_decisioni(f)
    assert d["tolte"] > 0 and d["fuori_calendario"] == 0 and d["cal"][-1] == date(2024, 12, 31)
    assert d["cal"][0] == date(2015, 11, 2)                                     # i prezzi dal novembre 2015, come su Alpaca
    assert all(df.index.max().tz_convert("America/New_York").date() <= p073.FINO for df in d["barre"].values())
    conto = d["piani"]["conto"]
    assert len(conto) == 95 and min(conto) == date(2017, 2, 13) and max(conto).year == 2024     # da febbraio 2017, fissato
    esiti = {m["mese"]: m["esito"] for m in d["mesi"]}
    assert all(e == p073.PRIMA for m, e in esiti.items() if m < (2017, 2)) and len(esiti) == 108
    assert all(e == "dentro" for m, e in esiti.items() if m >= (2017, 2))
    # dentro il mese: i prezzi stravolti da τ−10 in poi (le chiusure rettificate e le barre), in due mesi diversi. I piani del mese
    # (conto, uguali, intera) e i perdenti, i senza azioni, i momenti restano gli stessi: si decide con la chiusura di τ−11. Cambiano
    # solo le misure degli ordini (le chiusure di τ−10), come scritto, e i mesi dopo.
    per_mese = {x.mese: x for x in d["finestre"]}
    for mese, seme in (((2020, 7), 1), ((2022, 3), 2)):
        x = per_mese[mese]
        rng = np.random.default_rng(seme)
        d2 = p073.le_decisioni(fonti_con(f, lambda s, t=x.entrata, rng=rng: s.where(np.array([g < t for g in s.index]),
                                                                                    s * np.exp(rng.normal(0, 0.2, len(s))))))
        g = x.segnale
        assert all(d2["piani"][k][g] == d["piani"][k][g] for k in ("conto", "uguali", "intera"))
        r1, r2 = ({m["mese"]: m for m in dd["mesi"]}[mese] for dd in (d, d2))
        assert all(r1[k] == r2[k] for k in ("perdenti", "senza_azioni", "con_momento", "momenti", "vincenti", "vincenti_senza_azioni"))
        assert d2["prezzi"][g] != d["prezzi"][g]                                   # le misure degli ordini sì: i prezzi sono cambiati
        assert all(d2["piani"]["conto"][h] == conto[h] for h in conto if h < g)
        assert any(d2["piani"]["conto"].get(h) != conto[h] for h in conto if h > g)
    # i prezzi dal 2025 stravolti: niente cambia
    d3 = p073.le_decisioni(fonti_con(f, lambda x: x.where(np.array([g <= p073.FINO for g in x.index]), x * 7.0)))
    assert d3["piani"] == d["piani"] and d3["prezzi"] == d["prezzi"]
    assert [{k: v for k, v in m.items() if k != "pesi"} for m in d3["mesi"]] == [{k: v for k, v in m.items() if k != "pesi"}
                                                                                 for m in d["mesi"]]
    # i titoli finti: SENZA_AZIONI fra i perdenti ma fuori dai pesi, SPARISCE venduto finché è nell'indice, MANCA senza prezzi
    dentro = [m for m in d["mesi"] if m["esito"] == "dentro"]
    assert all(m["senza_azioni"] == (["SENZA_AZIONI"] if "SENZA_AZIONI" in m["perdenti"] else []) for m in dentro)
    assert sum("SENZA_AZIONI" in m["perdenti"] for m in dentro) > 50
    assert all("SENZA_AZIONI" not in p for p in conto.values())
    assert all(("SENZA_AZIONI" in d["piani"]["uguali"][m["segnale"]]) == ("SENZA_AZIONI" in m["perdenti"]) for m in dentro)
    assert any("SPARISCE" in p for p in conto.values()) and not any("SPARISCE" in p for g, p in conto.items() if g > date(2020, 7, 1))
    assert d["senza"] == ["MANCA (FileNotFoundError)"]
    # i venduti pesano il 95% del conto, lo SPY comprato il 95%
    for p in conto.values():
        assert abs(sum(v for s, v in p.items() if s != "SPY") + 0.95) < 1e-9 and p["SPY"] == 0.95


# --- i costi dello SPY ------------------------------------------------------------------------------------------------------------------
def test_lo_spy_paga_lo_scarto_misurato(tmp_path, monkeypatch):
    # le tabelle vere: lo SPY non è in quella dell'universo, ma è misurato in ESITO_CONTROLLI.md (0,37 punti base di mediana)
    assert "SPY" not in p073.scarti_misurati(p073.ESITO_SCARTI) and p073.scarti_del_conto()["SPY"] == pytest.approx(0.37e-4)
    spy = p073.costi_per(["SPY", "SCONOSCIUTO"], p073.scarti_del_conto(), 1)
    assert spy["SPY"].mezzo_scarto == pytest.approx(0.185e-4) and spy["SPY"].slittamento == pytest.approx(0.5e-4)
    assert spy["SCONOSCIUTO"].mezzo_scarto == pytest.approx(5e-4) and spy["SCONOSCIUTO"].slittamento == pytest.approx(2e-4)
    assert p073.scarti_del_conto()["AAPL"] == p073.scarti_misurati(p073.ESITO_SCARTI)["AAPL"]
    # la seconda tabella vale solo per i simboli che la prima non ha
    riga = "| {} | 2264 | 0 | 33 | 2 | — | {} (0.53) punti base su 541 fotografie |\n"
    (tmp_path / "universo.md").write_text(riga.format("AAA", "2.00") + riga.format("BBB", "3.00"))
    (tmp_path / "altri.md").write_text(riga.format("BBB", "9.00") + riga.format("SPY", "0.40"))
    monkeypatch.setattr(p073, "ESITO_SCARTI", tmp_path / "universo.md")
    monkeypatch.setattr(p073, "ESITO_SCARTI_ALTRI", tmp_path / "altri.md")
    assert p073.scarti_del_conto() == pytest.approx({"AAA": 2e-4, "BBB": 3e-4, "SPY": 0.4e-4})


# --- l'esame oltre i contanti e la fermata senza FRED ---------------------------------------------------------------------------------
def test_senza_fred_ci_si_ferma_prima_dei_prezzi(monkeypatch):
    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p073, "dtb3", senza_rete)
    monkeypatch.setattr(p073, "fonti_vere", lambda: pytest.fail("prima dei prezzi ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED"):
        p073.calcola()
    with pytest.raises(SystemExit, match="non si fa senza"):
        p073.main()
    monkeypatch.setattr(p073, "dtb3", lambda: pd.Series([2.0], index=[date(2019, 6, 3)]))      # non copre il 2015-2024
    with pytest.raises(SystemExit, match="non copre"):
        p073.tassi_dei_buoni()
    finti, fonte = p073.tassi_dei_buoni(finta=True)
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def _finto(monkeypatch, tmp_path, **kw):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for x in (tmp_path / "serie").glob("P073_*.csv"):
        x.unlink()
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p073, "RISULTATI", tmp_path / "P073_risultati.md")
    monkeypatch.setattr(p073, "fonti_vere", lambda: p073.fonti_finte(**kw))
    monkeypatch.setattr(p073, "dtb3", lambda: pd.Series([2.0, 2.0, 9.0], index=[date(2015, 1, 2), date(2024, 12, 31), date(2025, 6, 2)]))
    tenuto = {}
    vera = p073.calcola
    monkeypatch.setattr(p073, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    return tenuto


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path)
    p073.main()
    c = tenuto["c"]
    assert c["tassi_prova"].index.max() == date(2024, 12, 31) and c["tassi"].index.max() == date(2025, 6, 2)
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2016, 1, 5) and gc.index.max() == date(2024, 12, 31) == c["fine"]     # il conto dalla prima chiusura di Alpaca (4 gennaio 2016)
    z = c["zero"]["costi"]
    assert (z[[d < date(2017, 2, 1) for d in z.index]] == 0).all()          # da gennaio 2016 a gennaio 2017 in contanti, come scritto
    # i prezzi dal 2 novembre 2015: la prima finestra resta febbraio 2017, la serie comincia il 4 gennaio 2016, e il primo giorno non ha
    # un guadagno oltre i contanti (niente interessi dal 31 dicembre, niente da togliere)
    assert c["cal"][0] == date(2015, 11, 2) and min(c["piani"]["conto"]) == date(2017, 2, 13)
    assert gc.iloc[0] == 0.0 and p073.oltre_i_contanti(gc, c["tassi_prova"]).iloc[0] == 0.0
    assert (p073.oltre_i_contanti(gc, c["tassi_prova"])[[d < date(2017, 2, 1) for d in gc.index]].abs() < 1e-15).all()
    # lo SPY dell'esame dal giorno di borsa prima: gli stessi giorni della serie, il primo compreso
    assert c["spy"].index.equals(gc.index)
    assert c["spy"].iloc[0] == pytest.approx(c["spy_rett"][date(2016, 1, 5)] / c["spy_rett"][date(2016, 1, 4)] - 1)
    k = c["cond6"]
    assert k["n"] == 95 and k["passa"] and k["a"].mean() < k["b"].mean() < 0      # l'effetto messo nei dati si vede
    r = c["out"]["costi"]
    assert "SPARISCE" in r.liquidati and r.bloccati == [] and r.rifiutati == 0
    # ogni ordine all'asta di chiusura di τ−10 o di τ−4 (o rimandato perché il titolo non ha la barra)
    entrate = {x.entrata for x in c["finestre"]}
    uscite = {x.uscita for x in c["finestre"]}
    e = r.esecuzioni[r.esecuzioni["tipo"] == "mercato"]
    assert set(e["giorno"]) <= entrate | uscite
    spy = c["barre"]["SPY"]
    chiusura = dict(zip(spy.index.tz_convert("America/New_York").date, spy["close"]))
    x = e[(e["simbolo"] == "SPY") & e["giorno"].isin(entrate)]
    assert len(x) == 95 and (x["quantita"] > 0).all()
    cs = p073.costi_per(["SPY"], p073.scarti_del_conto(), 1)["SPY"]
    assert cs.mezzo_scarto == pytest.approx(0.185e-4) and cs.slittamento == pytest.approx(0.5e-4)     # lo scarto misurato dello SPY
    assert np.allclose(x["prezzo"].to_numpy() / np.array([chiusura[g] for g in x["giorno"]]), 1 + cs.mezzo_scarto + cs.slittamento)
    assert c["uscita"]["costi"] == 0.0 and c["prestito"]["costi"] > 0 and c["prestito"]["senza costi"] == 0.0
    cassa = pd.Series(r.cassa).reindex(gc.index)
    assert abs(cassa.median() - 1.0) < 0.01                     # la vendita allo scoperto paga lo SPY: il conto resta in contanti
    for v in ("costi", "costi doppi", "senza costi"):
        assert 0.8 * 0.02 / 252 < (c["g"][v] - c["zero"][v]).mean() < 1.2 * 0.02 / 250
    # le letture accanto: pesi uguali, forma intera, frazioni
    assert set(c["letture"]) == {"uguali", "intera"} and c["frazioni"]["g"]["costi"].index.equals(gc.index)
    assert np.nanmedian(c["arrotondamento"][:, 1]) == pytest.approx(0.95, abs=0.01)
    # le serie salvate: i rendimenti con i costi e con i contanti al tasso
    salvata = pd.read_csv(tmp_path / "serie" / "P073_perdenti_fine_mese.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    # la miscela salvata è 3/4 la miscela della prova 25 e 1/4 la strategia, sui giorni in comune
    misc = pd.read_csv(tmp_path / "serie" / "P073_miscela.csv", index_col=0, parse_dates=True)["rendimento"]
    p25 = p001.carica_serie()["P025_miscela"]
    comuni = p25.index.intersection(gc.index)
    assert len(comuni) > 1000 and [d.date() for d in misc.index] == list(comuni)
    assert np.allclose(misc.to_numpy(), 0.75 * p25.loc[comuni].to_numpy() + 0.25 * gc.loc[comuni].to_numpy())
    testo = (tmp_path / "P073_risultati.md").read_text()
    assert "# Prova 73 — risultati" in testo and "**Esito da sola**" in testo and "Esito della miscela" in testo
    assert "ambiguità chiuse così" in testo and "Righe del periodo chiuso tolte" in testo and "Condizione 6" in testo
    assert "A pesi uguali" in testo and "La forma intera dello studio" in testo and "L'esame con le frazioni di azione" in testo
    assert "Il 2020 a parte" in testo and "Il 2022 a parte" in testo and "I settori più presenti" in testo and "L'alfa contro lo SPY" in testo
    assert "Il momento per azienda" in testo and "T010→T010N 2020-04-02→2020-04-03" in testo and "T011 dal 2019-03-20" in testo
    assert "Senza il momento per cambio di simbolo** 13 titoli-mese" in testo and "dichiarazione di più di 400 giorni 0" in testo
    assert "**Lo SPY con lo scarto misurato** (0.37 punti base di mediana, `dati/ESITO_CONTROLLI.md`): metà, 0.185 punti base" in testo
    assert "T012 per T012N" in testo and "Giunte scartate dalla regola del 15%" in testo and "Simbolo di oggi nella composizione" in testo
    n = sum("SENZA_AZIONI" in m["senza_azioni"] for m in c["mesi"])
    assert "senza il numero di azioni" in testo and f"SENZA_AZIONI {n}" in testo and n > 50 and "I costi pagati" in testo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "2025-" not in testo.split("## I dati")[1]           # nessun giorno del periodo chiuso nei numeri


def test_nessun_mese_con_le_posizioni_si_scrive_lo_stesso(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, titoli=290)          # meno di 300 titoli con il momento ogni mese
    p073.main()
    assert tenuto["c"]["g"] is None and not tenuto["c"]["piani"]["conto"]
    testo = (tmp_path / "P073_risultati.md").read_text()
    assert "Nessun mese con le posizioni" in testo and "I membri, per anno" in testo
    assert not (tmp_path / "serie" / "P073_perdenti_fine_mese.csv").exists()


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    prima = sorted(p.name for p in (tmp_path / "serie").iterdir())
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p073, "RISULTATI", tmp_path / "P073_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "scarica", "prepara_titolo", "fonti_vere", "settori_veri", "azioni_sec", "prezzi_veri", "spy_barre_vere",
                 "giorni_veri", "stacchi_veri"):
        monkeypatch.setattr(p073, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    p073.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P073_risultati.md").exists() and sorted(p.name for p in (tmp_path / "serie").iterdir()) == prima
    assert not (tmp_path / "dati").exists()
