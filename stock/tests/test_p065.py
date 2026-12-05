"""La prova 65 (i fondi dei paesi esteri reagiscono troppo allo SPY) senza rete: l'ora di chiusura di casa con l'ora legale dei due paesi,
la barra di 30 minuti che finisce all'ora di casa o la contiene, il movimento per l'Europa e per l'Asia, il percentile con i soli giorni
passati e il minimo di 200, la posizione contraria e la copertura con lo SPY, il tetto di 10 con la precedenza, l'ingresso all'asta di
chiusura e l'uscita all'apertura dopo (anche rimandata), le chiusure anticipate saltate, i costi e i costi doppi, i contanti al tasso, lo
Sharpe dell'esame oltre i contanti, lo scarto misurato, l'archivio e la ripresa, le fermate senza dati e il programma intero su dati
finti (niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
import shutil
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca
from stock.prove import p001, p065
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.p058 import con_i_contanti
from stock.prove.p065 import Candidato, Prezzi
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2025-01-31")])
PB = 1e-4
ZERO = {s: Costi() for s in p065.SIMBOLI}


def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def df_mezzore(barre: dict[date, dict[time, tuple[float, float]]]) -> pd.DataFrame:
    """Barre di 30 minuti con la forma di Alpaca (indice: l'inizio della barra in UTC)."""
    righe = [(datetime.combine(g, t), o, c) for g, b in barre.items() for t, (o, c) in b.items()]
    idx = pd.DatetimeIndex([r[0] for r in righe]).tz_localize("America/New_York").tz_convert("UTC").rename("t")
    return pd.DataFrame({"open": [r[1] for r in righe], "close": [r[2] for r in righe]}, index=idx)


def prezzi(ap: dict, ch: dict, fattore: dict | None = None) -> Prezzi:
    """Prezzi rettificati; quelli come scambiati sono gli stessi per `fattore` (1 se non detto)."""
    f = fattore or {}
    return Prezzi(ap, ch, {s: {g: x * f.get(s, 1.0) for g, x in v.items()} for s, v in ap.items()},
                  {s: {g: x * f.get(s, 1.0) for g, x in v.items()} for s, v in ch.items()})


# --- l'ora di casa, la barra e il movimento ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("giorno, ora", [
    (date(2024, 3, 5), time(11, 30)),        # tutte e due all'ora solare
    (date(2024, 3, 12), time(12, 30)),       # l'America all'ora legale (dal 10 marzo), l'Europa no (dal 31 marzo)
    (date(2024, 3, 28), time(12, 30)),
    (date(2024, 4, 2), time(11, 30)),        # tutte e due all'ora legale
    (date(2024, 10, 29), time(12, 30)),      # l'Europa all'ora solare (dal 27 ottobre), l'America no (dal 3 novembre)
    (date(2024, 11, 5), time(11, 30)),
    (date(2015, 3, 10), time(12, 30)),       # 2015: l'America dall'8 marzo, l'Europa dal 29 marzo
])
def test_la_chiusura_di_casa_con_l_ora_legale_dei_due_paesi(giorno, ora):
    for f in ("EWG", "EWQ", "EWL", "EWD", "EWU"):            # 17:30 di Berlino e 16:30 di Londra sono la stessa ora di New York
        t = p065.chiusura_di_casa(giorno, p065.casa_di(f))
        assert t.date() == giorno and t.time() == ora, f
        assert p065.barra_d_inizio(t) == (datetime.combine(giorno, ora) - timedelta(minutes=30)).time()
    for f in p065.ASIA:
        assert p065.casa_di(f) is None and p065.chiusura_di_casa(giorno, None) is None
    assert p065.casa_di("EWU") == (p065.LONDRA, time(16, 30)) and p065.casa_di("EWG") == (p065.BERLINO, time(17, 30))


def test_la_barra_che_finisce_all_ora_di_casa_o_la_contiene():
    def b(h, m, s=0):
        return p065.barra_d_inizio(datetime(2024, 5, 7, h, m, s, tzinfo=p065.NY))
    assert b(11, 30) == time(11, 0) and b(12, 30) == time(12, 0) and b(12, 0) == time(11, 30)
    assert b(11, 31) == time(11, 30) and b(11, 45) == time(11, 30) and b(11, 30, 1) == time(11, 30) and b(11, 59, 59) == time(11, 30)
    g = date(2024, 5, 7)
    barre = {time(11, 0): (99.0, 100.0), time(11, 30): (100.0, 101.0), time(15, 0): (102.0, 103.02)}
    assert p065.movimento(barre, g, (p065.BERLINO, time(17, 45))) == pytest.approx(103.02 / 101.0 - 1)   # 11:45: la barra che la contiene
    assert p065.movimento(barre, g, (p065.BERLINO, time(17, 30))) == pytest.approx(103.02 / 100.0 - 1)   # 11:30: la barra che finisce
    assert p065.movimento(barre, g, (p065.BERLINO, time(21, 45))) is None                                 # dopo le 15:30: niente


def test_il_movimento_per_europa_e_per_asia():
    g, g2 = date(2024, 5, 7), date(2024, 3, 12)
    base = {time(4, 0): (1.0, 1.0), time(9, 0): (50.0, 51.0), time(9, 30): (100.0, 100.5), time(11, 0): (101.0, 102.0),
            time(11, 30): (102.0, 102.5), time(12, 0): (103.0, 104.0), time(15, 0): (105.0, 106.0), time(15, 30): (106.0, 200.0),
            time(16, 0): (300.0, 300.0)}
    spy30 = p065.mezzore_per_giorno(df_mezzore({g: base, g2: base}))
    assert spy30[g][time(9, 30)] == (100.0, 100.5) and set(spy30) == {g, g2}
    mov = p065.movimenti([g, g2], spy30)
    for casa in (p065.CONTINENTE, p065.REGNO_UNITO):
        assert mov[casa][g] == pytest.approx(106.0 / 102.0 - 1)              # dalla chiusura della barra 11:00-11:30
        assert mov[casa][g2] == pytest.approx(106.0 / 104.0 - 1)             # ore legali diverse: dalla barra 12:00-12:30
    assert mov[None][g] == mov[None][g2] == pytest.approx(106.0 / 100.0 - 1)  # Asia: dall'apertura della barra delle 9:30
    senza_fine = {k: v for k, v in base.items() if k != time(15, 0)}
    senza_11 = {k: v for k, v in base.items() if k != time(11, 0)}
    mov = p065.movimenti([g, g2], p065.mezzore_per_giorno(df_mezzore({g: senza_fine, g2: senza_11})))
    assert g not in mov[None] and g not in mov[p065.CONTINENTE]               # senza la barra delle 15:00: nessun movimento
    assert mov[p065.CONTINENTE][g2] == pytest.approx(106.0 / 104.0 - 1)      # le 11:00 non servono quando l'Europa chiude alle 12:30
    assert mov[None][g2] == pytest.approx(0.06)
    mov = p065.movimenti([g], p065.mezzore_per_giorno(df_mezzore({g: senza_11})))
    assert g not in mov[p065.CONTINENTE] and mov[None][g] == pytest.approx(0.06)   # senza la barra delle 11:00: l'Europa no, l'Asia sì


# --- il giorno grande --------------------------------------------------------------------------------------------------------------------
def test_il_percentile_con_soli_giorni_passati_e_il_minimo_di_200():
    assert p065.giorno_grande([0.01] * 199, 0.5) is None
    grande, rango = p065.giorno_grande([0.01] * 200, -0.0101)
    assert grande and rango == 1.0                                         # il valore assoluto
    assert p065.giorno_grande([0.01] * 200, 0.01) == (False, 0.0)          # «sopra»: strettamente
    assert p065.giorno_grande([*([0.01] * 199), np.nan], 0.5) is None      # i NaN non contano
    cal = feriali("2015-01-02", "2016-12-30")
    rng = np.random.default_rng(65)
    m = {g: float(rng.normal(0, 0.01)) for g in cal}
    st = p065.classifica(cal, set(cal), m, dal=cal[0], al=cal[-1])
    assert all(st[g] == p065.MOTIVI[2] for g in cal[:200]) and not isinstance(st[cal[200]], str)
    for k in (200, 252, 300, 400):
        storia = np.abs([m[g] for g in cal[max(k - 252, 0):k]])
        x, grande, rango = st[cal[k]]
        a = abs(m[cal[k]])
        assert x == m[cal[k]] and grande == (a > np.quantile(storia, 0.8)) and rango == pytest.approx(np.mean(storia < a))
    k = 300
    m2 = {g: (0.5 if i > k else x) for i, (g, x) in enumerate(m.items())}            # il futuro non conta
    assert p065.classifica(cal, set(cal), m2, dal=cal[0], al=cal[-1])[cal[k]] == st[cal[k]]
    m3 = dict(m)
    m3[cal[k - 253]] = 5.0                                                              # 253 giorni prima: fuori dalla storia
    assert p065.classifica(cal, set(cal), m3, dal=cal[0], al=cal[-1])[cal[k]] == st[cal[k]]
    m3[cal[k - 252]] = 5.0                                                              # 252 giorni prima: dentro
    storia = np.abs([m3[g] for g in cal[k - 252:k]])
    assert p065.classifica(cal, set(cal), m3, dal=cal[0], al=cal[-1])[cal[k]][2] == pytest.approx(np.mean(storia < abs(m[cal[k]])))
    # nella storia dei 252 giorni contano solo i giorni con il movimento: con 53 giorni senza, 199 valori e nessuna decisione
    senza = set(cal[300 - 252:300 - 252 + 53])
    m4 = {g: x for g, x in m.items() if g not in senza}
    st4 = p065.classifica(cal, set(cal) - senza, m4, dal=cal[0], al=cal[-1])
    assert st4[cal[300]] == p065.MOTIVI[2] and not isinstance(st4[cal[301]], str)
    assert all(st4[g] == p065.MOTIVI[0] for g in senza if g >= cal[0])


def test_le_chiusure_anticipate_saltate():
    giorni = [date(2024, 11, 27), date(2024, 11, 29), date(2024, 12, 2), date(2024, 12, 24), date(2024, 12, 26), date(2024, 12, 31)]
    chiude = {date(2024, 11, 29): time(13, 0), date(2024, 12, 24): time(13, 0)}
    cal_df = pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(g, time(9, 30))) for g in giorni],
                           "chiusura": [pd.Timestamp(datetime.combine(g, chiude.get(g, time(16, 0)))) for g in giorni]},
                          index=pd.Index(giorni))
    for k in ("apertura", "chiusura"):
        cal_df[k] = cal_df[k].dt.tz_localize("America/New_York")
    cal, intere = p065.giorni_di_borsa(cal_df)
    assert cal == giorni and intere == set(giorni) - set(chiude)
    barre = {time(9, 30): (100.0, 100.0), time(11, 0): (100.0, 100.0), time(12, 30): (101.0, 102.0), time(15, 0): (110.0, 110.0)}
    spy30 = p065.mezzore_per_giorno(df_mezzore({g: barre for g in giorni}))
    mov = p065.movimenti(intere, spy30)
    assert all(set(m) == intere for m in mov.values())                     # nessun movimento nei giorni a seduta corta
    st = p065.classifica(cal, intere, mov[None], dal=giorni[0], al=giorni[-1])
    assert st[date(2024, 11, 29)] == st[date(2024, 12, 24)] == p065.MOTIVI[0]
    assert st[date(2024, 11, 27)] == p065.MOTIVI[2]                         # gli altri: qui manca solo la storia


# --- la posizione, il tetto e il conto ------------------------------------------------------------------------------------------------
D0, D1, D2, D3 = date(2024, 5, 9), date(2024, 5, 10), date(2024, 5, 13), date(2024, 5, 14)       # giovedì, venerdì, lunedì, martedì
DOPO = {D0: D1, D1: D2, D2: D3, D3: None}


def test_la_posizione_contraria_e_la_copertura_con_lo_spy():
    assert Candidato(D1, "EWG", 0.012, 0.9).segno == -1 and Candidato(D1, "EWG", -0.012, 0.9).segno == 1
    p = prezzi({"EWG": {D2: 31.0}, "SPY": {D2: 505.0}}, {"EWG": {D1: 30.0, D2: 33.0}, "SPY": {D1: 500.0, D2: 520.0}})
    for mov in (0.012, -0.012):
        c = Candidato(D1, "EWG", mov, 0.95)
        r = p065.conto([D1, D2], D0, DOPO, [c], p, ZERO, ZERO)
        op = r["operazioni"][0]
        assert np.sign(op.fondo.quante) == c.segno and np.sign(op.spy.quante) == -c.segno         # lo SPY dall'altra parte
        assert op.fondo.valore == op.spy.valore == pytest.approx(0.10 * p001.CAPITALE)            # il 10% del conto, stessi dollari
        atteso = 0.10 * p001.CAPITALE * c.segno * ((31.0 / 30.0 - 1) - (505.0 / 500.0 - 1))
        assert r["valori"][D1] == pytest.approx(p001.CAPITALE)                                     # alla chiusura dell'ingresso
        assert r["valori"][D2] == pytest.approx(p001.CAPITALE + atteso)                            # fuori all'apertura
        assert op.fondo.uscito == op.spy.uscito == D2
        assert r["cassa"][D0] == 1.0 and r["cassa"][D1] == pytest.approx(1.0) and r["cassa"][D2] == pytest.approx(1.0)


def test_l_ingresso_all_asta_di_chiusura_e_l_uscita_all_apertura_dopo():
    c = Candidato(D1, "EWJ", -0.02, 0.97)
    ap = {"EWJ": {D2: 52.0, D3: 70.0}, "SPY": {D2: 498.0, D3: 600.0}}
    ch = {"EWJ": {D0: 1.0, D1: 50.0, D2: 80.0}, "SPY": {D0: 1.0, D1: 500.0, D2: 900.0}}
    r = p065.conto([D1, D2, D3], D0, DOPO, [c], prezzi(ap, ch), ZERO, ZERO)
    atteso = 10_000 * ((52.0 / 50.0 - 1) - (498.0 / 500.0 - 1))       # dalla chiusura del venerdì all'apertura del lunedì
    assert r["valori"][D2] == pytest.approx(p001.CAPITALE + atteso) and r["valori"][D3] == r["valori"][D2]
    assert r["rendimenti"][D1] == 0 and r["rendimenti"][D2] == pytest.approx(atteso / p001.CAPITALE)
    # le aperture e le chiusure di altri giorni non contano: cambiarle non cambia niente
    ch2 = {s: {**v, D2: 1.0} for s, v in ch.items()}
    assert p065.conto([D1, D2, D3], D0, DOPO, [c], prezzi(ap, ch2), ZERO, ZERO)["valori"].equals(r["valori"])
    # le decisioni del 31 dicembre 2024: entrano e valgono la chiusura, senza uscita
    r = p065.conto([D1], D0, {D1: None}, [c], prezzi(ap, ch), ZERO, ZERO)
    assert r["registro"].conta["aperte alla fine"] == 1 and r["valori"][D1] == pytest.approx(p001.CAPITALE)


def test_l_uscita_rimandata_e_il_fondo_ancora_in_mano():
    c1, c2 = Candidato(D1, "EWS", 0.02, 0.97), Candidato(D2, "EWS", 0.03, 0.99)
    ap = {"EWS": {D3: 21.0}, "SPY": {D2: 505.0, D3: 506.0}}                 # EWS senza la barra del lunedì
    ch = {"EWS": {D1: 20.0, D3: 21.5}, "SPY": {D1: 500.0, D2: 504.0, D3: 507.0}}
    r = p065.conto([D1, D2, D3], D0, DOPO, [c1, c2], prezzi(ap, ch), ZERO, ZERO)
    reg = r["registro"]
    assert reg.conta["uscite rimandate"] == 1 and reg.conta["ancora in mano"] == 1 and len(r["operazioni"]) == 1
    op = r["operazioni"][0]
    assert op.fondo.uscito == D3 and op.spy.uscito == D2
    atteso = 10_000 * (-(21.0 / 20.0 - 1) + (505.0 / 500.0 - 1))
    assert r["valori"][D3] == pytest.approx(p001.CAPITALE + atteso)
    assert r["cassa"][D2] != pytest.approx(1.0)                              # il fondo venduto è ancora aperto alla chiusura del lunedì
    # senza la barra all'ingresso: non entra, e si conta
    r = p065.conto([D1, D2], D0, DOPO, [Candidato(D1, "EWT", 0.02, 0.9)], prezzi(ap, ch), ZERO, ZERO)
    assert r["registro"].conta["senza la barra all'ingresso"] == 1 and not r["operazioni"]


def test_il_tetto_di_10_con_la_precedenza():
    eu = [Candidato(D1, f, 0.02, 0.95) for f in p065.EUROPA]
    asia = [Candidato(D1, f, -0.03, 0.99) for f in p065.ASIA]
    scelti, saltati, gia = p065.scegli(eu + asia, set())
    assert [c.fondo for c in scelti] == sorted(p065.ASIA) + ["EWD", "EWG", "EWI", "EWL"]   # prima il più raro, poi l'alfabeto
    assert sorted(c.fondo for c in saltati) == ["EWN", "EWP", "EWQ", "EWU"] and not gia
    scelti, saltati, gia = p065.scegli(eu + asia, {"EWJ"})
    assert len(scelti) == 9 and [c.fondo for c in gia] == ["EWJ"] and len(saltati) == 4
    ap = {s: {D2: 10.0} for s in p065.SIMBOLI}
    ch = {s: {D1: 10.0} for s in p065.SIMBOLI}
    r = p065.conto([D1, D2], D0, DOPO, eu + asia, prezzi(ap, ch), ZERO, ZERO)
    assert len(r["operazioni"]) == 10 and r["registro"].conta["saltati per il tetto"] == 4
    assert r["registro"].giorni == [(D1, 14, 10, 10)]
    assert sum(1 for op in r["operazioni"] if op.spy is not None) == 10            # lo SPY di ogni fondo è un ordine suo
    r = p065.conto([D1, D2], D0, DOPO, eu + asia, prezzi(ap, ch), ZERO, ZERO, per_ogni_fondo=False)
    assert len({id(op.spy) for op in r["operazioni"]}) == 1                          # sommato: 6 comprati e 4 venduti, uno SPY solo
    assert r["operazioni"][0].spy.quante == pytest.approx(-(6 - 4) * 10_000 / 10.0)


def test_i_costi_e_i_costi_doppi():
    c = Candidato(D1, "EWJ", 0.02, 0.97)                                           # SPY salito: EWJ venduto, SPY comprato
    ap = {"EWJ": {D2: 49.0}, "SPY": {D2: 503.0}}
    ch = {"EWJ": {D1: 50.0}, "SPY": {D1: 500.0}}
    p = prezzi(ap, ch, {"EWJ": 0.25})                                              # come scambiato: un quarto (le azioni sono 4 volte)
    mezzi = {"EWJ": {"chiusura": 1.5 * PB, "apertura": 3.0 * PB}, "SPY": {"chiusura": 0.2 * PB, "apertura": 0.4 * PB}}
    c_in, c_out = p065.costi_di(mezzi)

    def ib(n, prezzo):
        return min(max(1.0, 0.005 * n), 0.01 * n * prezzo)
    n = 10_000.0
    v_ewj, v_spy = n * 49.0 / 50.0, n * 503.0 / 500.0
    attesi = {"commissioni": ib(math.ceil(n / 12.5), 12.5) + ib(math.ceil(n / 500.0), 500.0) + ib(math.ceil(v_ewj / 12.25), 12.25)
              + ib(math.ceil(v_spy / 503.0), 503.0),
              "scarto e slittamento": n * 3.5 * PB + n * 2.2 * PB + v_ewj * 5 * PB + v_spy * 2.4 * PB,
              "prestito": n * 0.005 / 360 * 3}                                       # il venerdì al lunedì: 3 giorni di calendario
    senza = p065.conto([D1, D2], D0, DOPO, [c], p, ZERO, ZERO)
    r = p065.conto([D1, D2], D0, DOPO, [c], p, c_in, c_out)
    for k, v in attesi.items():
        assert r["registro"].soldi[k] == pytest.approx(v), k
    assert senza["valori"][D2] - r["valori"][D2] == pytest.approx(sum(attesi.values()))
    entrata = ib(800, 12.5) + ib(20, 500.0) + n * (3.5 + 2.2) * PB
    assert senza["valori"][D1] - r["valori"][D1] == pytest.approx(entrata)            # i costi d'ingresso alla chiusura dell'ingresso
    r2 = p065.conto([D1, D2], D0, DOPO, [c], p, {s: x.raddoppiati() for s, x in c_in.items()},
                    {s: x.raddoppiati() for s, x in c_out.items()})
    for k, v in attesi.items():
        assert r2["registro"].soldi[k] == pytest.approx(2 * v), k
    assert senza["valori"][D2] - r2["valori"][D2] == pytest.approx(2 * sum(attesi.values()))


def test_i_contanti_al_tasso_con_la_cassa():
    c = Candidato(D1, "EWG", 0.02, 0.97)
    ap = {"EWG": {D2: 29.0}, "SPY": {D2: 501.0}}
    ch = {"EWG": {D1: 30.0}, "SPY": {D1: 500.0}}
    r = p065.conto([D1, D2, D3], D0, DOPO, [c], prezzi(ap, ch), ZERO, ZERO)
    g = con_i_contanti(r["rendimenti"], r["cassa"], TASSI)
    cassa_giorno = contanti([D0, D1, D2, D3], TASSI)
    assert (g - r["rendimenti"]).to_numpy() == pytest.approx(cassa_giorno.reindex(g.index).to_numpy())     # tutto il conto rende
    assert cassa_giorno[D2] == pytest.approx(0.02 / 360 * 3)
    assert oltre_i_contanti(g, TASSI).to_numpy()[1:] == pytest.approx(r["rendimenti"].to_numpy()[1:])


def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = feriali("2016-01-04", "2024-12-31")
    cassa = contanti(cal, TASSI)
    rng = np.random.default_rng(65)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())
    spy_r = cassa + 0.0008 + rng.normal(0, 0.01, len(cassa))
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(cassa)), index=cassa.index)
    miscela = miscela[miscela.index >= date(2016, 11, 1)]
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index), p065.NOME: g}
    c = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r}
    e, mi = p065.esami(c, tutte, TASSI)
    assert sr(g) > 10 > sr(spy_r)                                      # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]                   # oltre i contanti no
    o = oltre_i_contanti(g, TASSI)
    assert e["go"]["costi"].equals(o) and e["spy_o"].equals(oltre_i_contanti(spy_r, TASSI))
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, TASSI))) and mi["entra"] == all(mi["condizioni"])


def test_il_fondo_senza_barre_per_piu_di_20_giorni():
    cal = feriali("2015-01-02", "2015-12-31")
    assert p065.buco_piu_lungo(cal, cal) == 0
    assert p065.buco_piu_lungo(cal[:100] + cal[121:], cal) == 21 and p065.buco_piu_lungo(cal[:100] + cal[120:], cal) == 20
    assert p065.buco_piu_lungo(cal[25:], cal) == 25 and p065.buco_piu_lungo([], cal) == len(cal)


# --- lo scarto ---------------------------------------------------------------------------------------------------------------------------
def quotazioni_finte(righe):
    """Quotazioni finte: (ora di New York, acquisto, vendita)."""
    idx = pd.DatetimeIndex([pd.Timestamp(t) for t, _, _ in righe]).tz_localize("America/New_York").tz_convert("UTC")
    q = pd.DataFrame({"bid": [b for _, b, _ in righe], "ask": [a for _, _, a in righe], "bid_size": 1, "ask_size": 1}, index=idx)

    def chiedi(simbolo, inizio, fine, feed="sip", massimo=None):
        return q[(q.index >= pd.Timestamp(inizio)) & (q.index <= pd.Timestamp(fine))]
    return chiedi


def test_lo_scarto_misurato_e_la_meta(monkeypatch):
    monkeypatch.setattr(p065, "aspetta_fuori_dagli_ordini", lambda: None)
    g = date(2020, 6, 3)
    righe = [(datetime(2020, 6, 3, 15, 59, 10), 99.98, 100.02), (datetime(2020, 6, 3, 15, 59, 50), 99.99, 100.01),
             (datetime(2020, 6, 3, 16, 0, 0), 99.0, 101.0), (datetime(2020, 6, 3, 9, 31, 5), 99.95, 100.05)]
    monkeypatch.setattr(alpaca, "quotazioni", quotazioni_finte(righe))
    assert p065.misura_un_minuto("EWG", g, time(15, 59)) == pytest.approx(0.02 / 100)     # gli ultimi 15 secondi; le 16:00 no
    assert p065.misura_un_minuto("EWG", g, time(9, 31)) == pytest.approx(0.10 / 100)      # nessuna negli ultimi 15: tutto il minuto
    assert p065.misura_un_minuto("EWG", g, time(10, 0)) is None
    misure = {("EWG", "chiusura"): [2 * PB] * 19 + [4 * PB] * 21, ("EWG", "apertura"): [6 * PB] * 19, ("SPY", "chiusura"): [0.4 * PB] * 20}
    mezzi, info = p065.mezzi_scarti(misure, ["EWG", "SPY"])
    assert mezzi["EWG"]["chiusura"] == pytest.approx(2 * PB) and info[("EWG", "chiusura")] == (40, pytest.approx(4 * PB))
    assert mezzi["EWG"]["apertura"] == p065.MEZZO_SCARTO_NON_MISURATO == 5 * PB              # meno di 20: non misurato
    assert mezzi["SPY"]["chiusura"] == pytest.approx(0.2 * PB) and mezzi["SPY"]["apertura"] == 5 * PB
    giorni = p065.giorni_del_campione(feriali("2015-01-02", "2024-12-31"))
    assert len(giorni) == 60 and giorni == sorted(giorni) and giorni[0] >= p065.DECISIONI_DAL
    assert giorni == p065.giorni_del_campione(feriali("2015-01-02", "2024-12-31"))              # lo stesso seme, gli stessi giorni


# --- l'archivio, la ripresa e le fermate --------------------------------------------------------------------------------------------------
def test_l_archivio_fuori_dal_repository_e_la_ripresa(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p065, "aspetta_fuori_dagli_ordini", lambda: None)
    f = p065.fonti_finte()
    tutte, raw = f.giorno(list(p065.SIMBOLI))
    mezz = f.mezzore(["SPY", "EWG"])
    chieste = []

    def barre_di_piu(simboli, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        chieste.append(("giorno", rettifica, tuple(simboli)))
        return {s: (tutte if rettifica == "all" else raw)[s] for s in simboli if s != "EWN"}

    def barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        chieste.append(("30", simbolo, inizio.year))
        x = mezz[simbolo]
        return x[(x.index >= pd.Timestamp(inizio)) & (x.index < pd.Timestamp(fine))]
    monkeypatch.setattr(alpaca, "barre_di_piu", barre_di_piu)
    monkeypatch.setattr(alpaca, "barre", barre)
    a, r = p065.giorno_vero(["SPY", "EWG", "EWN"])
    assert a["EWN"].empty and len(a["SPY"]) == len(tutte["SPY"]) and np.allclose(r["SPY"]["close"], raw["SPY"]["close"])
    m = p065.mezzore_vere(["SPY", "EWG"])
    assert len(m["SPY"]) == len(mezz["SPY"]) and np.allclose(m["SPY"]["close"].to_numpy(), mezz["SPY"]["close"].to_numpy())
    assert len([x for x in chieste if x[0] == "30"]) == 20 and len([x for x in chieste if x[0] == "giorno"]) == 2
    assert (tmp_path / "dati" / "SPY" / "p065_30Min_all_2019.csv.gz").exists()
    chieste.clear()
    p065.giorno_vero(["SPY", "EWG", "EWN"])
    p065.mezzore_vere(["SPY", "EWG"])
    assert chieste == []                                                   # tutto in archivio: nessuna richiesta
    # lo scarto: le misure fatte restano, un errore passeggero ferma, il lavoro dopo riprende da lì
    giorni = [date(2020, 6, 3), date(2020, 6, 4)]
    fatte = []

    def quotazioni(simbolo, inizio, fine, feed="sip", massimo=None):
        if len(fatte) >= 3:
            raise alpaca.ErroreAlpaca("429 su https://data.alpaca.markets/v2/stocks/quotes: troppe richieste")
        fatte.append((simbolo, inizio))
        t = pd.Timestamp(inizio).floor("min")
        return pd.DataFrame({"bid": [99.99], "ask": [100.01], "bid_size": [1], "ask_size": [1]},
                            index=pd.DatetimeIndex([t + pd.Timedelta(seconds=50)]))
    monkeypatch.setattr(alpaca, "quotazioni", quotazioni)
    with pytest.raises(SystemExit, match="quotazioni per lo scarto.*429"):
        p065.scarti_veri(["EWG", "SPY"], giorni)
    salvate = pd.read_csv(tmp_path / "dati" / "p065" / "scarti.csv")
    assert len(salvate) == 3                                                # le tre misure fatte prima dell'errore restano
    fatte.clear()

    def tutte_buone(simbolo, inizio, fine, feed="sip", massimo=None):
        fatte.append((simbolo, inizio))
        t = pd.Timestamp(inizio).floor("min")
        return pd.DataFrame({"bid": [99.99], "ask": [100.01], "bid_size": [1], "ask_size": [1]},
                            index=pd.DatetimeIndex([t + pd.Timedelta(seconds=50)]))
    monkeypatch.setattr(alpaca, "quotazioni", tutte_buone)
    out = p065.scarti_veri(["EWG", "SPY"], giorni)
    assert len(fatte) == 5 and set(out) == {(s, m) for s in ("EWG", "SPY") for m in p065.ORE_SCARTO}
    assert all(len(v) == 2 and v[0] == pytest.approx(2 * PB) for v in out.values())
    fatte.clear()
    p065.scarti_veri(["EWG", "SPY"], giorni)
    assert fatte == []                                                     # tutto misurato: nessuna richiesta


def test_il_tempo_massimo_dello_scarico(monkeypatch):
    monkeypatch.setattr(p065, "_INIZIO", [datetime.now(UTC) - timedelta(minutes=281)])
    with pytest.raises(SystemExit, match="riprende da dove si è fermato"):
        p065.controlla_tempo()
    monkeypatch.setattr(p065, "_INIZIO", [datetime.now(UTC)])
    p065.controlla_tempo()


def test_senza_dati_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p065, "RISULTATI", tmp_path / "P065_risultati.md")
    monkeypatch.setattr(p065, "aspetta_fuori_dagli_ordini", lambda: None)

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    mai = lambda *a, **k: pytest.fail("prima ci si ferma")  # noqa: E731
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni"):
        monkeypatch.setattr(alpaca, nome, mai)
    monkeypatch.setattr(p065, "dtb3", rotta("FRED"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p065.main()
    monkeypatch.setattr(p065, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))
    with pytest.raises(SystemExit, match="non copre"):
        p065.main()
    monkeypatch.setattr(p065, "dtb3", lambda: TASSI)
    monkeypatch.setattr(alpaca, "calendario", rotta("il calendario di Alpaca"))
    with pytest.raises(SystemExit, match="calendario dei giorni di borsa di Alpaca.*il calendario di Alpaca non risponde"):
        p065.main()
    f = p065.fonti_finte()
    cal_df = f.calendario()
    monkeypatch.setattr(alpaca, "calendario", lambda *a, **k: cal_df[cal_df.index >= date(2016, 2, 1)])   # comincia tardi
    with pytest.raises(SystemExit, match="deve cominciare entro il 2016-01-04"):
        p065.main()
    monkeypatch.setattr(alpaca, "calendario", lambda *a, **k: cal_df)
    monkeypatch.setattr(alpaca, "barre_di_piu", rotta("Alpaca"))
    with pytest.raises(SystemExit, match="barre al giorno «all».*Alpaca non risponde"):
        p065.main()
    tutte, raw = f.giorno(list(p065.SIMBOLI))
    mezz = f.mezzore(list(p065.SIMBOLI))
    monkeypatch.setattr(alpaca, "barre_di_piu", lambda simboli, *a, rettifica="raw", **k: {
        s: (tutte if rettifica == "all" else raw)[s] for s in simboli})
    monkeypatch.setattr(alpaca, "barre", rotta("Alpaca"))
    with pytest.raises(SystemExit, match="barre di 30 minuti di EWG, 2015"):
        p065.main()

    def barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        x = mezz[simbolo]
        if simbolo == "SPY" and inizio.year == 2018:                       # lo SPY senza barre di 30 minuti per un anno
            return x.iloc[:0]
        return x[(x.index >= pd.Timestamp(inizio)) & (x.index < pd.Timestamp(fine))]
    monkeypatch.setattr(alpaca, "barre", barre)
    with pytest.raises(SystemExit, match="mancano le barre dello SPY"):
        p065.main()
    shutil.rmtree(tmp_path / "dati" / "SPY")

    def tutte_le_barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        x = mezz[simbolo]
        return x[(x.index >= pd.Timestamp(inizio)) & (x.index < pd.Timestamp(fine))]

    def rete(*a, **k):
        raise alpaca.ErroreAlpaca("rete: ConnectionError")
    monkeypatch.setattr(alpaca, "barre", tutte_le_barre)
    monkeypatch.setattr(alpaca, "quotazioni", rete)
    with pytest.raises(SystemExit, match="quotazioni per lo scarto.*rete"):
        p065.main()
    assert not (tmp_path / "P065_risultati.md").exists()
    finti, fonte = p065.tassi_dei_buoni(finta=True)
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti ------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P065_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p065, "RISULTATI", tmp_path / "P065_risultati.md")
    monkeypatch.setattr(p065, "fonti_vere", p065.fonti_finte)
    monkeypatch.setattr(p065, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p065.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p065, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p065.main()

    c = tenuto["c"]
    gc = c["g"]["costi"]
    salvata = pd.read_csv(tmp_path / "serie" / f"{p065.NOME}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p065.NOME_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert len(viste) == 1 and set(viste[0][1]) == prima | {p065.NOME, p065.NOME_MISCELA}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    assert gc.index.min() == date(2016, 1, 4) and gc.index.max() == date(2024, 12, 31)
    d = gc - c["zero"]["costi"]
    assert (d > 0).all()                                                # i contanti al tasso (tutto il conto, con la vendita allo scoperto)
    # i dati finti: EWN tolto, le chiusure anticipate e i giorni senza le barre dello SPY senza decisione
    assert set(c["tolti"]) == {"EWN"} and "EWN" not in c["fondi"]
    assert not any(op.candidato.fondo == "EWN" for op in c["out"]["costi"]["operazioni"])
    anticipate = [g for g in c["giorni"] if g not in c["intere"]]
    assert anticipate and all(c["stati"][None][g] == p065.MOTIVI[0] for g in anticipate)
    assert sum(1 for x in c["stati"][None].values() if x == p065.MOTIVI[1]) >= 1
    assert not any(cd.giorno in set(anticipate) for cd in c["grandi"])
    ops = c["out"]["costi"]["operazioni"]
    assert all(op.fondo.ingresso == op.candidato.giorno and (op.fondo.uscito is None or op.fondo.uscito > op.fondo.ingresso) for op in ops)
    quanti = pd.Series([op.candidato.giorno for op in ops]).value_counts()
    assert quanti.max() == 10 and c["out"]["costi"]["registro"].conta["saltati per il tetto"] > 0
    assert len(c["out"]["costi doppi"]["operazioni"]) == len(ops) == len(c["out"]["senza costi"]["operazioni"])
    assert c["mezzi"]["EWI"]["chiusura"] == p065.MEZZO_SCARTO_NON_MISURATO and c["mezzi"]["EWI"]["apertura"] < 5 * PB
    soldi, soldi2 = (c["out"][k]["registro"].soldi for k in ("costi", "costi doppi"))
    assert all(soldi2[k] > soldi[k] > 0 for k in soldi)
    testo = (tmp_path / "P065_risultati.md").read_text()
    for pezzo in ("# Prova 65 — risultati", "ambiguità chiuse così", "## I dati", "## L'esame da sola", "**Esito da sola**",
                  "Esito della miscela", "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore",
                  "Il guadagno della posizione dalla chiusura all'apertura dopo", "Lo stesso nei giorni non grandi", "Lo scarto misurato",
                  "Europa:", "Asia e Pacifico:", "Per fondo:", "Per anno:", "Fino al 2019", "dal 2020", "Le operazioni per anno",
                  "I costi pagati", "**Tolti** (più di 20): EWN", "Il tetto dei 10", "chiusura anticipata", "## Esito", "Nel conto: 2 prove",
                  "Con 5 punti base di metà scarto (meno di 20 fotografie): EWI chiusura", "Le barre di 30 minuti dei fondi"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Da leggere")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p065, "RISULTATI", tmp_path / "P065_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "fonti_vere", "aspetta_fuori_dagli_ordini"):
        monkeypatch.setattr(p065, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p065.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P065_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


# --- le ambiguità chiuse il 5 dicembre 2026 -----------------------------------------------------------------------------------------------
def _dal(f, quando):
    """Le stesse fonti finte, con le barre (al giorno e di 30 minuti) solo da `quando` in poi: come Alpaca, che parte dal 2016."""
    da = pd.Timestamp(quando, tz="UTC")

    def taglia(d):
        return {s: (x[x.index >= da] if x is not None else None) for s, x in d.items()}

    def giorno(simboli):
        tutte, raw = f.giorno(simboli)
        return taglia(tutte), taglia(raw)
    return p065.Fonti(f.calendario, giorno, lambda simboli: taglia(f.mezzore(simboli)), f.scarti)


def test_le_barre_dal_2016_e_le_decisioni_dal_primo_giorno_con_200_giorni():
    c = p065.calcola_con(_dal(p065.fonti_finte(), "2016-01-04"), TASSI)
    assert c["primo"] == date(2016, 1, 4)
    # nessun fondo tolto per il buco iniziale del 2015: solo EWN, come con tutti i dati
    assert set(c["tolti"]) == {"EWN"} and max(b for s, b in c["buchi"].items() if s != "EWN") <= p065.BUCO_MASSIMO
    # le decisioni dal primo giorno con 200 giorni di movimenti: prima solo «meno di 200 giorni»
    g0 = c["giorni"][0]
    assert date(2016, 10, 1) <= g0 <= date(2016, 11, 30)
    prima = [x for st in c["stati"].values() for g, x in st.items() if g < g0]
    assert prima and all(isinstance(x, str) for x in prima) and p065.MOTIVI[2] in prima
    assert any(not isinstance(c["stati"][casa].get(g0), str) for casa in c["stati"])
    assert c["g"]["costi"].index.min() == g0 and c["spy"].index.min() == g0
    assert all(cd.giorno >= g0 for cd in c["grandi"])


def test_le_barre_dello_spy_che_cominciano_dopo_il_4_gennaio_2016_fermano():
    with pytest.raises(SystemExit, match="barre al giorno dello SPY cominciano il 2016-01-05; devono cominciare entro il 2016-01-04"):
        p065.calcola_con(_dal(p065.fonti_finte(), "2016-01-05"), TASSI)


def test_il_t_sulla_media_di_ogni_giorno():
    d1, d2, d3 = date(2017, 1, 3), date(2017, 1, 4), date(2017, 1, 5)
    x = [(d1, "EWG", 0.01), (d1, "EWU", 0.01), (d1, "EWJ", 0.03), (d2, "EWG", -0.01), (d3, "EWG", 0.02), (d3, "EWQ", 0.0)]
    medie = np.array([0.05 / 3, -0.01, 0.01])
    atteso = medie.mean() / medie.std(ddof=1) * math.sqrt(3)
    assert p065.t_per_giorno(x) == f" (t sulla media di ogni giorno {atteso:.2f} su 3 giorni)"
    assert p065.t_per_giorno([]) == "" and p065.t_per_giorno(x[:2]) == " (su 1 giorni)"
    testo = p065.divisioni(x)
    assert "Europa:" in testo and "t sulla media di ogni giorno" in testo

