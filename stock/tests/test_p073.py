"""La prova 73 (i perdenti dell'anno venduti allo scoperto prima della fine del mese) senza rete: il calendario di τ e τ−k (solo date),
il momento 12-2 senza l'ultimo mese, la scelta del 10% (parità alfabetica, meno di 300 niente), le azioni in circolazione (deposito entro
τ−11, frazionamenti dopo la data di riferimento, una classe per azienda), i pesi per capitalizzazione con la chiusura non rettificata,
l'esecuzione all'asta di chiusura da τ−10 a τ−4 (anche con un frazionamento a τ−10), la condizione 6 e i pesi riportati, nessuno sguardo
nel futuro nelle decisioni, il taglio dal 1° gennaio 2025, la fermata senza FRED, e il programma intero su dati finti (niente rete,
niente prezzi veri)."""
import math
import shutil
from datetime import date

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
    buono = feriali("2016-01-04", "2024-12-31")
    p073.controlla_calendario(buono)
    with pytest.raises(SystemExit, match="buchi"):
        p073.controlla_calendario([d for d in buono if not date(2020, 3, 2) <= d <= date(2020, 3, 9)])
    with pytest.raises(SystemExit, match="31 dicembre 2024"):
        p073.controlla_calendario(buono[:-1])
    with pytest.raises(SystemExit, match="gennaio 2016"):
        p073.controlla_calendario(feriali("2016-02-01", "2024-12-31"))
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
    b, r = p073.spy_barre_vere()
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
    # almeno 200 chiusure fra le due, esclusi i due giorni
    fra = [d for d in x.index if date(2018, 2, 28) < d < date(2019, 1, 31)]
    assert len(fra) > 200
    togli = fra[:len(fra) - 200]
    assert p073.momento(p073.Chiusure.da(x.drop(togli)), f.fine_m13, f.fine_m2, f.segnale) == pytest.approx(m)       # 200 sì
    assert p073.momento(p073.Chiusure.da(x.drop(togli + [fra[-1]])), f.fine_m13, f.fine_m2, f.segnale) is None       # 199 no
    assert p073.momento(p073.Chiusure.da(x), None, f.fine_m2, f.segnale) is None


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


def test_i_pesi_per_capitalizzazione_con_il_frazionamento_dopo_il_deposito():
    dich = [(date(2018, 11, 1), date(2018, 10, 20), 1_000.0), (date(2019, 2, 1), date(2019, 1, 20), 1_100.0)]
    assert p073.azioni_al(dich, G, {}) == 1_100.0
    # un frazionamento 2:1 dopo la data di riferimento (anche dopo il deposito) e fino a τ−11 compreso: si moltiplica
    assert p073.azioni_al(dich, G, {date(2019, 1, 25): 2.0}) == 2_200.0
    assert p073.azioni_al(dich, G, {date(2019, 2, 20): 2.0}) == 2_200.0
    assert p073.azioni_al(dich, G, {G: 3.0}) == 3_300.0
    assert p073.azioni_al(dich, G, {date(2019, 1, 10): 2.0}) == 1_100.0       # prima della data di riferimento: già dentro
    assert p073.azioni_al(dich, G, {date(2019, 3, 14): 2.0}) == 1_100.0       # dopo τ−11: non si sa ancora
    # la capitalizzazione: le azioni per la chiusura NON rettificata di τ−11; due classi della stessa azienda pesano una volta
    codici = {"A": [(date(2019, 1, 5), 11)], "B": [(date(2019, 1, 5), 22)], "BB": [(date(2019, 2, 5), 22)], "C": [(date(2019, 1, 5), 33)],
              "VECCHIO": [(date(2017, 1, 5), 44)]}
    dichiarazioni = {11: dich, 22: [(date(2019, 2, 1), date(2019, 1, 20), 500.0)], 44: dich}
    raw = {"A": {G: 20.0}, "B": {G: 100.0}, "BB": {G: 98.0}, "C": {G: 10.0}, "VECCHIO": {G: 10.0}}
    fraz = {"A": {date(2019, 2, 20): 2.0}}
    cap, senza = p073.capitalizzazioni(["A", "B", "C", "VECCHIO"], G, ["A", "B", "BB", "C", "VECCHIO", "D"], raw, codici, dichiarazioni,
                                       fraz)
    assert cap == {"A": pytest.approx(2_200.0 * 20.0), "B": pytest.approx(500.0 * 100.0 / 2)}
    assert senza == ["C", "VECCHIO"]          # C senza dichiarazioni; VECCHIO con il codice dei dirigenti di più di un anno prima
    # da solo nell'indice, B prende tutta l'azienda
    cap1, _ = p073.capitalizzazioni(["B"], G, ["B"], raw, codici, dichiarazioni, fraz)
    assert cap1 == {"B": pytest.approx(50_000.0)}
    w = p073.pesi_di(cap)
    assert sum(w.values()) == pytest.approx(1.0) and w["A"] == pytest.approx(44_000 / (44_000 + 25_000))
    assert p073.pesi_di({}) == {}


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
    cap, senza = p073.capitalizzazioni(["A"], G, ["A"], {"A": {G: 10.0}}, codici, {11: dich, 99: [(G, G, 5.0)]}, {})
    assert cap == {"A": pytest.approx(13_000.0)} and senza == []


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


# --- nessuno sguardo nel futuro e niente dal 2025 -------------------------------------------------------------------------------------
def fonti_con(f: p073.Fonti, cambia) -> p073.Fonti:
    """Le stesse fonti con i prezzi dei titoli cambiati da `cambia(serie)` (chiusure rettificate e barre insieme)."""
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
    return p073.Fonti(f.fini, f.membri, prezzi, f.spy_barre, f.spy, f.azioni, f.settori)


def test_nessuno_sguardo_nel_futuro_nelle_decisioni_e_niente_dal_2025():
    f = p073.fonti_finte(seme=3)
    d = p073.le_decisioni(f)
    assert d["tolte"] > 0 and d["fuori_calendario"] == 0 and d["cal"][-1] == date(2024, 12, 31)
    assert all(df.index.max().tz_convert("America/New_York").date() <= p073.FINO for df in d["barre"].values())
    conto = d["piani"]["conto"]
    assert len(conto) == 95 and min(conto) == date(2017, 2, 13) and max(conto).year == 2024     # da febbraio 2017 (m−13 = gennaio 2016)
    esiti = {m["mese"]: m["esito"] for m in d["mesi"]}
    assert esiti[(2016, 1)] == "senza la composizione" and esiti[(2016, 6)] == "meno di 300 titoli con il momento"
    # i prezzi dal 1° luglio 2020 stravolti: i piani e le misure degli ordini prima non cambiano, dopo sì
    taglio = date(2020, 7, 1)
    rng = np.random.default_rng(1)
    d2 = p073.le_decisioni(fonti_con(f, lambda x: x.where(np.array([g < taglio for g in x.index]),
                                                          x * np.exp(rng.normal(0, 0.2, len(x))))))
    prima = [g for g in conto if g < taglio]
    entrate = {x.segnale: x.entrata for x in d["finestre"]}
    assert prima and all(d2["piani"]["conto"][g] == conto[g] for g in prima)
    assert all(d2["prezzi"][g] == d["prezzi"][g] for g in prima if entrate[g] < taglio)
    assert any(d2["piani"]["conto"].get(g) != conto[g] for g in conto if g >= taglio)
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
    assert gc.index.min() == date(2016, 1, 4) and gc.index.max() == date(2024, 12, 31) == c["fine"]     # il conto dal 2016
    z = c["zero"]["costi"]
    assert (z[[d < date(2017, 2, 1) for d in z.index]] == 0).all()          # da gennaio 2016 a gennaio 2017 in contanti, come scritto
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
    cs = p073.costi_per(["SPY"], p073.scarti_misurati(p073.ESITO_SCARTI), 1)["SPY"]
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
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and (tmp_path / "serie" / "P073_miscela.csv").exists()
    testo = (tmp_path / "P073_risultati.md").read_text()
    assert "# Prova 73 — risultati" in testo and "**Esito da sola**" in testo and "Esito della miscela" in testo
    assert "ambiguità chiuse così" in testo and "Righe del periodo chiuso tolte" in testo and "Condizione 6" in testo
    assert "A pesi uguali" in testo and "La forma intera dello studio" in testo and "L'esame con le frazioni di azione" in testo
    assert "Il 2020 a parte" in testo and "Il 2022 a parte" in testo and "I settori più presenti" in testo and "L'alfa contro lo SPY" in testo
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
    for nome in ("dtb3", "scarica", "prepara_titolo", "spy_vero", "fonti_vere", "settori_veri", "azioni_sec", "prezzi_veri",
                 "spy_barre_vere"):
        monkeypatch.setattr(p073, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    p073.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P073_risultati.md").exists() and sorted(p.name for p in (tmp_path / "serie").iterdir()) == prima
    assert not (tmp_path / "dati").exists()
