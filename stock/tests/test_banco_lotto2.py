"""Test dei segnali del lotto 2 del banco di prova (`stock/prove/banco_lotto2.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`): per ogni
idea, su dati finti piccoli, i numeri calcolati a mano, il verso della scheda, niente depositato dopo la decisione e il primo valore
depositato invece di quelli corretti dopo; poi ogni idea registrata gira con --finta. Senza rete."""
from __future__ import annotations

import math
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.dati import fatti_sec as fs
from stock.prove import banco
from stock.prove import banco_lotto2 as l2

RADICE = Path(__file__).resolve().parents[2]
UNITA = {"EarningsPerShareDiluted": "USD/shares", "CommonStockSharesOutstanding": "shares"}


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def serie(giorni, valori) -> pd.Series:
    return pd.Series(np.asarray(valori, dtype=float), index=pd.Index(list(giorni), dtype=object))


def barre_di(chiusure: pd.Series, fraz: dict | None = None) -> pd.DataFrame:
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ch, "high": ch, "low": ch, "close": ch, "dividendo": 0.0,
                         "frazionamento": [float((fraz or {}).get(d, 1.0)) for d in chiusure.index]}, index=t)


def dati(cal, quotate: dict, extra: dict | None = None, membri=None, fraz: dict | None = None, rett: dict | None = None) -> banco.Dati:
    barre = {s: barre_di(x, (fraz or {}).get(s)) for s, x in quotate.items()}
    membri_di = membri if callable(membri) else (lambda g: set(membri)) if membri is not None else None
    extra, _ = banco.taglia_extra(extra or {})
    return banco.Dati(cal, barre, rett if rett is not None else quotate, extra, membri_di)


def costanti(cal, simboli, valore=50.0) -> dict:
    return {s: serie(cal, [valore] * len(cal)) for s in simboli}


def p_di(codice: str, **altro) -> dict:
    return {**dict(banco.SEGNALI[codice].parametri), **altro}


def codici(mappa: dict[str, int], giorno: date) -> pd.DataFrame:
    return pd.DataFrame([(giorno, s, k) for s, k in mappa.items()], columns=["giorno", "simbolo", "cik"]).set_index("giorno")


def fatti_da(per_cik: dict[int, list[tuple]]) -> pd.DataFrame:
    """I fatti per il banco da righe nel formato della SEC: (elemento, inizio o None, fine, valore, forma, deposito), passate dal lettore
    vero (`fatti_sec.tabella_di`: il primo valore depositato) e con il giorno dopo il deposito nell'indice."""
    pezzi = []
    for cik, righe in per_cik.items():
        g: dict = {}
        for n, (e, a, b, v, forma, dep) in enumerate(righe):
            r = {"end": b, "val": v, "accn": f"{cik}-{n:04d}", "form": forma, "filed": dep}
            if a is not None:
                r["start"] = a
            g.setdefault(e, {}).setdefault(UNITA.get(e, "USD"), []).append(r)
        pezzi.append(fs.tabella_di({"facts": {"us-gaap": {e: {"units": u} for e, u in g.items()}}}, cik))
    t = pd.concat(pezzi, ignore_index=True)
    for c in ("inizio", "fine", "deposito"):
        t[c] = pd.to_datetime(t[c])
    return fs.con_la_data(t)


def trimestrali(elemento: str, anni: range, valori, deposito_10q: int = 30, deposito_10k: int = 50, forma_k: str = "10-K") -> list[tuple]:
    """Esercizi di calendario: i primi tre trimestri nei 10-Q (`deposito_10q` giorni dopo) e l'anno nel 10-K (`deposito_10k` giorni dopo);
    `valori(anno, trimestre)` il valore di ogni trimestre (l'anno è la somma dei quattro)."""
    righe = []
    for a in anni:
        fini = [date(a, 3, 31), date(a, 6, 30), date(a, 9, 30), date(a, 12, 31)]
        inizi = [date(a, 1, 1), date(a, 4, 1), date(a, 7, 1), date(a, 10, 1)]
        for k in range(3):
            righe.append((elemento, inizi[k].isoformat(), fini[k].isoformat(), valori(a, k + 1), "10-Q",
                          (fini[k] + timedelta(days=deposito_10q)).isoformat()))
        righe.append((elemento, inizi[0].isoformat(), fini[3].isoformat(), sum(valori(a, k) for k in (1, 2, 3, 4)), forma_k,
                      (fini[3] + timedelta(days=deposito_10k)).isoformat()))
    return righe


def tronca(extra: dict, giorno: date) -> dict:
    """I dati in più senza le righe con la data (o il giorno d'uso) dopo `giorno`."""
    out = {}
    for k, x in extra.items():
        if isinstance(x, (pd.Series, pd.DataFrame)):
            t = banco._tempi_ny(x.index)
            if t is not None:
                x = x[t <= np.datetime64(datetime.combine(giorno, time(16)), "ns")]
        out[k] = x
    return out


# --- la registrazione e il banco ---------------------------------------------------------------------------------------------------
ATTESE = {"I117": ("A", 1), "I125": ("A", -1), "I124": ("A", 1), "I66": ("A", 1), "I129": ("A", -1), "I140": ("A", 1),
          "I150": ("A", -1), "I121": ("C", 1), "I13": ("A", 1), "I80": ("C", 1), "I143": ("A", -1), "I153": ("A", 1), "I148": ("A", 1)}


def test_le_idee_registrate_con_la_forma_il_verso_e_la_scheda():
    assert set(l2.REGISTRATE) == set(ATTESE)
    for codice, (forma, verso) in ATTESE.items():
        idea = banco.SEGNALI[codice]
        assert idea.forma == forma and idea.parametri["verso"] == verso and idea.parametri["famiglia"], codice
        assert (RADICE / "stock" / "prove" / idea.parametri["scheda"]).exists() and idea.carica is not None
        banco.verifica_parametri(idea.forma, idea.parametri)
        assert l2.ambiguita_di(codice), codice
        if forma == "A":
            assert idea.parametri["passo"] == "mese"
    assert banco.SEGNALI["I121"].parametri["giorni"] == 3 and banco.SEGNALI["I80"].parametri["quanti"] == 40
    assert "I154" not in banco.SEGNALI and "I154" in l2.NON_REGISTRATE
    assert not l2.ambiguita_di("I118")                                    # le ambiguità del lotto 2 non valgono per il lotto 1
    assert set(banco.carica_lotti()) >= set(ATTESE)


@pytest.mark.parametrize("codice", ["I117", "I125", "I129", "I140", "I150", "I143", "I153", "I148"])
def test_senza_sec_contatto_il_calcolo_vero_si_ferma_con_un_messaggio_chiaro(monkeypatch, codice):
    monkeypatch.delenv("SEC_CONTATTO", raising=False)
    with pytest.raises(SystemExit, match="SEC_CONTATTO"):
        banco.SEGNALI[codice].carica(finta=False, simboli=["AAPL", "SPY"])


def test_il_banco_accetta_il_verso_e_n_per_evento_e_la_vista_di_prima():
    cal = feriali("2016-01-04", "2016-03-31")
    ev = [banco.Evento("AAA", date(2016, 2, 3), -1, 10), banco.Evento("BBB", date(2016, 2, 3))]
    pronti, _ = banco.programma_eventi(ev, cal, 5, lambda g: {"AAA", "BBB"}, "sp500", ["AAA", "BBB"], 1)
    a, b = sorted(pronti[date(2016, 2, 3)])
    i = cal.index(date(2016, 2, 4))
    assert (a.simbolo, a.verso, a.ingresso, a.uscita) == ("AAA", -1, cal[i], cal[i + 10])
    assert (b.simbolo, b.verso, b.uscita) == ("BBB", 1, cal[i + 5])
    with pytest.raises(ValueError):
        banco.programma_eventi([banco.Evento("AAA", date(2016, 2, 3), 0)], cal, 5, lambda g: {"AAA"}, "sp500", ["AAA"])
    d = banco.Dati(cal, {}, {}, {})
    assert d.vista(cal[-1]).al(cal[5]).giorno == cal[5]
    with pytest.raises(ValueError):
        d.vista(cal[5]).al(cal[6])


def test_gli_attrezzi_comuni():
    assert l2.aggiungi_mesi(date(2019, 10, 31), 4) == date(2020, 2, 29) and l2.aggiungi_mesi(date(2020, 3, 31), -12) == date(2019, 3, 31)
    assert l2.mese_dopo(date(2019, 12, 31)) == (2020, 1)
    assert l2.rango01([3.0, 1.0, 2.0, 2.0]).tolist() == [1.0, 0.0, 0.5, 0.5] and l2.rango01([7.0]).tolist() == [0.5]
    x = np.arange(101, dtype=float)[:, None]
    assert l2.taglia(x)[[0, 50, 100], 0].tolist() == [1.0, 50.0, 99.0]
    f = l2.base_di_oggi({date(2018, 6, 1): 2.0, date(2019, 6, 1): 3.0})
    assert (f(date(2018, 5, 1)), f(date(2018, 6, 1)), f(date(2019, 7, 1))) == (1 / 6, 1 / 3, 1.0)
    cal = feriali("2016-01-04", "2016-02-29")
    c = pd.DataFrame([(date(2016, 1, 4), "A", 1), (date(2016, 2, 1), "A", 2), (date(2016, 1, 4), "B", 3)], columns=["giorno", "simbolo", "cik"]
                     ).set_index("giorno")
    d = dati(cal, costanti(cal, ["A", "B"]), {"codici": c})
    assert l2.cik_di(d.vista(date(2016, 2, 1)), ["A", "B", "C"]) == {"A": 1, "B": 3}     # il modulo del giorno non conta: prima del giorno
    assert l2.cik_di(d.vista(date(2016, 2, 2)), ["A"]) == {"A": 2}


# --- I117: la stagionalità degli utili ----------------------------------------------------------------------------------------------
def test_i117_earn_rank_a_mano():
    venti = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3, 2, 3, 8, 4]           # da t − 23 a t − 4
    t = []
    for k, v in enumerate(venti + [0, 0, 0]):
        a = date(2010, 1, 1) + timedelta(days=91 * k)
        t.append(fs.Trimestre(a, 1 + k % 4, a, a + timedelta(days=90), float(v), a))
    # ranghi (medi a pari valore): 1 → 1,5; 2 → 3,5; 3 → 6,5; 4 → 9,5; 5 → 12; 6 → 14; 7 → 15; 8 → 16,5; 9 → 19
    # t − 4 = 4 (9,5), t − 8 = 3 (6,5), t − 12 = 8 (16,5), t − 16 = 6 (14), t − 20 = 1 (1,5)
    assert l2.earn_rank(t) == pytest.approx((9.5 + 6.5 + 16.5 + 14 + 1.5) / 5)
    assert l2.earn_rank(t[1:]) is None                                       # 22 trimestri: non bastano
    buco = t[:10] + [x._replace(inizio=x.inizio + timedelta(days=30)) for x in t[10:11]] + t[11:]
    assert l2.earn_rank(buco) is None                                        # un buco nella fila


def _utili_i117(dopo: bool = False):
    """AAA: utile per azione del quarto trimestre sempre il più alto; un frazionamento 2:1 il 2 giugno 2014 (i depositi di prima nella
    base vecchia, il doppio). BBB: senza il comunicato di febbraio 2016. CCC: solo dal 2012 (meno di 23 trimestri)."""
    def vero(a, k):
        return 2 + 0.01 * (a - 2010) if k == 4 else 1 + 0.1 * k + 0.01 * (a - 2010)
    righe_a = trimestrali("EarningsPerShareDiluted", range(2010, 2017), vero)
    righe_a = [(e, s, f, v * 2 if dep < "2014-06-02" else v, fo, dep) for e, s, f, v, fo, dep in righe_a]
    righe_a.append(("EarningsPerShareDiluted", "2015-01-01", "2015-12-31", 99.0, "10-K/A", "2016-06-01"))   # corretto dopo: non conta
    if dopo:                                                                  # depositati il giorno della decisione o dopo
        righe_a.append(("EarningsPerShareDiluted", "2016-01-01", "2016-12-31", 50.0, "10-K", "2017-01-31"))
        righe_a.append(("EarningsPerShareDiluted", "2016-10-01", "2016-12-31", 40.0, "10-K", "2017-02-01"))
    righe_b = trimestrali("EarningsPerShareDiluted", range(2010, 2017), vero)
    righe_c = trimestrali("EarningsPerShareDiluted", range(2012, 2017), vero)
    f = fatti_da({1: righe_a, 2: righe_b, 3: righe_c})
    com = pd.DataFrame({"simbolo": ["AAA", "CCC", "BBB"]}, index=pd.Index([date(2016, 2, 3), date(2016, 2, 10), date(2016, 3, 1)], dtype=object))
    cal = feriali("2014-01-02", "2017-02-28")
    return dati(cal, costanti(cal, ["AAA", "BBB", "CCC", "SPY"]), {"fatti": f, "comunicati": com,
                "codici": codici({"AAA": 1, "BBB": 2, "CCC": 3}, date(2016, 6, 1))}, membri=["AAA", "BBB", "CCC"],
                fraz={"AAA": {date(2014, 6, 2): 2.0}})


def test_i117_il_quarto_trimestre_forte_i_frazionamenti_e_niente_dopo():
    d = _utili_i117()
    D = date(2017, 1, 31)                     # il mese che viene: febbraio; un anno prima: febbraio 2016
    v = d.vista(D)
    assert l2.comunicano_nel_mese(v, D) == {"AAA", "CCC"}
    out = l2.stagionalita_utili(v, D, ["AAA", "BBB", "CCC"], p_di("I117"))
    # t − 1 = il terzo trimestre 2016 (il 10-K del 2016 non è ancora depositato); i cinque quarti trimestri dal 2011 al 2015 sono i
    # cinque valori più alti dei 20 (base di oggi): ranghi da 16 a 20
    assert out == {"AAA": pytest.approx(18.0)}
    # senza portare i valori alla base di oggi, i trimestri prima del 2014 (doppi) passerebbero davanti ai quarti del 2014 e 2015
    vis = l2.fatti_dei_titoli(v, ["AAA"])[1][1]["utile_per_azione_diluito"]
    assert l2.earn_rank([x for x in fs.trimestri(vis) if x.deposito < D]) != pytest.approx(18.0)
    # verso +1: comprato il trimestre storicamente forte; prima della data della scheda niente
    assert banco.SEGNALI["I117"].parametri["verso"] == 1
    assert l2.stagionalita_utili(d.vista(date(2016, 11, 30)), date(2016, 11, 30), ["AAA"], p_di("I117")) == {}
    # i valori depositati il giorno della decisione o dopo non cambiano niente
    assert l2.stagionalita_utili(_utili_i117(dopo=True).vista(D), D, ["AAA", "BBB", "CCC"], p_di("I117")) == out


# --- I125: la stagionalità delle vendite --------------------------------------------------------------------------------------------
def test_i125_la_quota_del_trimestre_che_viene_a_mano():
    q = {2017: [100, 200, 300, 400], 2018: [110, 190, 310, 390], 2019: [120, 0, 0, 0]}
    righe = trimestrali("Revenues", range(2017, 2019), lambda a, k: q[a][k - 1]) + [("Revenues", "2019-01-01", "2019-03-31", 120, "10-Q",
                                                                                     "2019-05-01")]
    zero = trimestrali("Revenues", range(2017, 2019), lambda a, k: 0 if (a, k) == (2018, 3) else 100) + [
        ("Revenues", "2019-01-01", "2019-03-31", 100, "10-Q", "2019-05-01")]
    f = fatti_da({1: righe, 2: righe, 3: zero, 4: righe})
    cal = feriali("2019-01-02", "2019-06-28")
    sett = pd.DataFrame([(1, 3571), (2, 6021), (3, 2834), (4, None)], columns=["cik", "sic"], dtype=object)
    d = dati(cal, costanti(cal, ["A", "B", "C", "E", "SPY"]), {"fatti": f, "settori": sett,
                                                               "codici": codici({"A": 1, "B": 2, "C": 3, "E": 4}, date(2019, 1, 2))})
    D = date(2019, 5, 31)
    out = l2.stagionalita_vendite(d.vista(D), D, ["A", "B", "C", "E"], p_di("I125"))
    # il trimestre che viene: il secondo (il primo 2019 è depositato); quote 200/1000 e 190/1000 → 0,195. B finanziaria, E senza settore,
    # C con un trimestre a zero: fuori
    assert out == {"A": pytest.approx(0.195)}
    # il 30 aprile il primo trimestre 2019 non è depositato: il trimestre che viene è il primo, quote 100/1000 e 110/1000
    assert l2.stagionalita_vendite(d.vista(date(2019, 4, 30)), date(2019, 4, 30), ["A"], p_di("I125")) == {"A": pytest.approx(0.105)}
    # verso −1: comprata la quota più bassa (il trimestre di vendite basse)
    assert banco.scelta_a({"A": 0.195, "X": 0.30, "Y": 0.25, "Z": 0.22, "W": 0.20}, -1, minimo=0) == (["A"], ["X"])


# --- I124, I66 e I121: le tre parti dei conti ---------------------------------------------------------------------------------------
def _tre_parti(cal, titoli: dict[str, tuple[float | None, float | None, float | None]], fin: set[str] = frozenset(), passo_mesi: int = 1,
               altro: dict | None = None, tronca_a: date | None = None):
    """Per ogni titolo (redditività, crescita delle azioni in un anno, somiglianza): dati fermi nel tempo, depositati ogni mese; `altro`
    sono dati in più, `tronca_a` toglie tutto quello che ha la data dopo quel giorno."""
    k = {s: i + 1 for i, s in enumerate(sorted(titoli))}
    red, az, so = [], [], []
    for s, (r, g, m) in titoli.items():
        if r is not None:
            red += [(k[s], date(a, 6, 30), 6021 if s in fin else 3571, r) for a in (2014, 2015, 2016, 2017)]
        mesi = pd.date_range("2015-01-10", "2018-12-10", freq="MS") + pd.Timedelta(days=9)
        for i, x in enumerate(mesi[::passo_mesi]):
            dd = x.date()
            if g is not None:
                az.append((dd, k[s], dd - timedelta(days=10), 100.0 * (1 + g) ** (i * passo_mesi / 12)))
            if m is not None:
                so.append((dd, k[s], m, "10-Q"))
    r = pd.DataFrame(red, columns=["cik", "fine", "sic", "redditivita"])
    r = r.set_axis(pd.Index([f + timedelta(days=120) for f in r["fine"]], dtype=object))
    extra = {"redditivita": r, "codici_p031": k, "settori_p031": {k[s]: (6021 if s in fin else 3571) for s in titoli},
             "codici": pd.DataFrame([(dd, s, k[s]) for s in titoli for dd in (date(2015, 1, 5), date(2016, 1, 5), date(2017, 1, 5),
                                                                                   date(2018, 1, 5))], columns=["giorno", "simbolo", "cik"]
                                    ).set_index("giorno"),
             "azioni": pd.DataFrame(az, columns=["deposito", "cik", "fine", "azioni"]).set_index("deposito"),
             "somiglianze": pd.DataFrame(so, columns=["deposito", "cik", "somiglianza", "tipo"]).set_index("deposito"), **(altro or {})}
    if tronca_a is not None:
        extra = tronca(extra, tronca_a)
    return dati(cal, costanti(cal, [*titoli, "SPY"]), extra, membri=list(titoli)), k


def test_i124_la_redditivita_della_prova_31_con_i_120_giorni():
    cal = feriali("2016-01-04", "2016-12-30")
    r = pd.DataFrame([(1, date(2015, 6, 30), 3571, 0.2), (1, date(2015, 12, 31), 3571, 0.4), (2, date(2015, 6, 30), 6021, 0.9),
                      (3, date(2015, 6, 30), None, 0.1)], columns=["cik", "fine", "sic", "redditivita"])
    r = r.set_axis(pd.Index([f + timedelta(days=120) for f in r["fine"]], dtype=object))
    extra = {"redditivita": r, "codici_p031": {"A": 1, "B": 2, "C": 3}, "settori_p031": {1: 3571, 2: 6021, 3: None}}
    d = dati(cal, costanti(cal, ["A", "B", "C", "SPY"]), extra)
    p = p_di("I124")
    # il 28 aprile 2016 l'esercizio di dicembre 2015 non ha ancora 120 giorni (il 29 sì); B finanziaria; C con il SIC mancante resta
    assert l2.redditivita_mensile(d.vista(date(2016, 4, 28)), date(2016, 4, 28), ["A", "B", "C"], p) == {"A": 0.2, "C": 0.1}
    assert l2.redditivita_mensile(d.vista(date(2016, 4, 29)), date(2016, 4, 29), ["A", "B", "C"], p) == {"A": 0.4, "C": 0.1}


def test_i66_la_media_dei_tre_ranghi_a_mano():
    cal = feriali("2016-01-04", "2017-06-30")
    # redditività, crescita delle azioni in un anno, somiglianza
    titoli = {"A": (0.5, 0.10, 0.90), "B": (0.3, 0.0, 0.95), "C": (0.1, -0.10, 0.80), "D": (0.2, 0.05, None), "E": (None, 0.0, 0.85)}
    d, _ = _tre_parti(cal, titoli, fin={"E"})
    D = date(2017, 3, 31)
    red, emi, som = l2.parti_dei_conti(d.vista(D), D, ["A", "B", "C", "D", "E"])
    assert red == {"A": 0.5, "B": 0.3, "C": 0.1, "D": 0.2}
    assert emi["A"] == pytest.approx(math.log(1.10)) and emi["C"] == pytest.approx(math.log(0.90)) and emi["B"] == pytest.approx(0.0)
    # somiglianza nel tipo (tutti 10-Q): (posto − 0,5) / 4 fra A, B, C, E
    assert som == {"C": pytest.approx(0.125), "E": pytest.approx(0.375), "A": pytest.approx(0.625), "B": pytest.approx(0.875)}
    out = l2.tre_parti(d.vista(D), D, ["A", "B", "C", "D", "E"], p_di("I66"))
    # fra A, B, C (D senza somiglianza, E finanziaria): redditività A 1, B 0,5, C 0; emissione bassa A 0, B 0,5, C 1; somiglianza
    # C 0,8 < A 0,9 < B 0,95 → C 0, A 0,5, B 1
    assert out == {"A": pytest.approx((1 + 0 + 0.5) / 3), "B": pytest.approx((0.5 + 0.5 + 1) / 3), "C": pytest.approx((0 + 1 + 0) / 3)}
    assert l2.tre_parti(d.vista(date(2016, 12, 30)), date(2016, 12, 30), ["A"], p_di("I66")) == {}          # prima di gennaio 2017
    # i dati dopo la decisione non contano
    d2, _ = _tre_parti(cal, titoli, fin={"E"}, tronca_a=D)
    assert l2.tre_parti(d2.vista(D), D, ["A", "B", "C", "D", "E"], p_di("I66")) == out


def test_i121_i_lati_il_net_e_gli_eventi():
    assert l2.lati({"A": 5, "B": 4, "C": 3, "D": 2, "E": 1, "F": 0, "G": -1, "H": -2, "I": -3, "J": -4}) == {
        "A": 1, "B": 1, "J": -1, "I": -1}
    assert l2.lati({"A": 1, "B": 1, "C": 2, "D": 0, "E": 1}) == {"C": 1, "D": -1}
    assert l2.lati({"A": 1, "B": 1, "C": 1, "D": 1, "E": 1}) == {}          # a pari valore A è in tutti e due i lati: conta zero
    assert l2.lati({"A": 1, "B": 1, "C": 1, "D": 1, "E": 1, "F": 1, "G": 1, "H": 1, "I": 1, "J": 2}) == {"J": 1, "B": -1}
    assert l2.lati({"A": 1, "B": 2}) == {}
    cal = feriali("2016-01-04", "2018-12-31")
    # A migliore in tutte e tre le parti, E peggiore in tutte e tre; C a metà
    com = pd.DataFrame({"simbolo": ["A", "E", "C", "A", "A"]}, index=pd.Index(
        [date(2017, 3, 1), date(2017, 3, 3), date(2017, 3, 1), date(2016, 1, 20), date(2017, 3, 4)], dtype=object))
    d, _ = _tre_parti(cal, {"A": (0.5, -0.10, 0.99), "B": (0.4, -0.05, 0.95), "C": (0.3, 0.0, 0.90), "D": (0.2, 0.05, 0.85),
                            "E": (0.1, 0.10, 0.80)}, altro={"comunicati": com})
    assert l2.punteggio_net(d.vista(date(2018, 1, 31)), date(2018, 1, 31)) == {"A": 3, "E": -3}
    ev = sorted(l2.anomalie_nei_comunicati(d.vista(banco.FINO), p_di("I121")), key=lambda e: (e.pubblicato, e.simbolo))
    # A: 1° marzo 2017 + 364 = mercoledì 28 febbraio 2018, ingresso martedì 27 febbraio (Net di fine gennaio); E: 2 marzo 2018 (venerdì)
    # + 0 → ingresso giovedì 1° marzo, Net di fine febbraio; A del 4 marzo 2017 (sabato): sabato 3 marzo 2018 → lunedì 5 → ingresso
    # venerdì 2 marzo; C: Net 0, niente; A del gennaio 2016: ingresso nel gennaio 2017, prima di febbraio 2017
    assert ev == [banco.Evento("A", datetime(2018, 2, 27, 9), 1), banco.Evento("E", datetime(2018, 3, 1, 9), -1),
                  banco.Evento("A", datetime(2018, 3, 2, 9), 1)]
    assert banco.giorno_d_ingresso(ev[0].pubblicato, cal) == date(2018, 2, 27)


# --- I13: la deriva dopo i comunicati -----------------------------------------------------------------------------------------------
def test_i13_la_reazione_a_mano_e_niente_dopo():
    cal = feriali("2015-12-01", "2016-04-29")
    quot = costanti(cal, ["A", "B", "C", "SPY"], 100.0)
    quot["A"] = serie(cal, [100.0 if g <= date(2016, 3, 8) else 110.0 for g in cal])
    quot["SPY"] = serie(cal, [200.0 if g <= date(2016, 3, 8) else 202.0 for g in cal])
    quot["C"] = quot["C"].drop(date(2016, 1, 4))
    com = pd.DataFrame({"simbolo": ["B", "C", "C", "A", "A"]}, index=pd.Index(
        [date(2015, 12, 15), date(2016, 1, 1), date(2016, 1, 5), date(2016, 3, 9), date(2016, 3, 31)], dtype=object))
    d = dati(cal, quot, {"comunicati": com})
    D = date(2016, 3, 31)
    out = l2.deriva_dopo_i_comunicati(d.vista(D), D, ["A", "B", "C"], p_di("I13"))
    # A: l'8-K del 31 marzo ha il giorno di borsa dopo oltre D: vale quello del 9 marzo, 110/100 − 202/200 = 0,09. B: 107 giorni prima.
    # C: il 5 gennaio (86 giorni) senza la chiusura del giorno prima: nessun segnale (non si torna al 1° gennaio)
    assert out == {"A": pytest.approx(0.09)}
    assert l2.deriva_dopo_i_comunicati(d.vista(date(2016, 4, 1)), date(2016, 4, 1), ["A"], p_di("I13")) == {
        "A": pytest.approx(0.0)}                                                  # dal 1° aprile vale l'8-K del 31 marzo
    assert banco.scelta_a({**out, "X": 0.0, "Y": 0.01, "Z": 0.02, "W": -0.05}, 1, minimo=0) == (["A"], ["W"])


# --- I129: la volatilità dei conti ----------------------------------------------------------------------------------------------
def test_i129_la_deviazione_standard_del_rendimento_dei_beni_a_mano():
    roa = {(a, k): (0.01 if (4 * (a - 2015) + k) % 2 else 0.03) for a in range(2015, 2020) for k in (1, 2, 3, 4)}
    utile = trimestrali("NetIncomeLoss", range(2015, 2020), lambda a, k: roa[(a, k)] * 1000)
    beni = [("Assets", None, f"{a}-{m:02d}-{g}", 1000.0, "10-Q" if m < 12 else "10-K", f"{a + (m == 12)}-{(m % 12) + 2:02d}-01")
            for a in range(2014, 2020) for m, g in ((3, 31), (6, 30), (9, 30), (12, 31))]
    beni.append(("Assets", None, "2018-12-31", 5000.0, "10-K/A", "2019-06-01"))     # corretto dopo: non conta
    f = fatti_da({1: utile + beni, 2: [x for x in utile if x[2] >= "2018"] + beni})
    cal = feriali("2019-01-02", "2020-03-31")
    extra = {"fatti": f, "codici": codici({"A": 1, "B": 2}, date(2019, 1, 2))}
    d = dati(cal, costanti(cal, ["A", "B", "SPY"]), extra)
    D = date(2019, 11, 29)                      # depositati: fino al terzo trimestre 2019 (il 30 ottobre)
    out = l2.volatilita_dei_conti(d.vista(D), D, ["A", "B"], p_di("I129"))
    # A: gli ultimi 16 trimestri (dal quarto 2015 al terzo 2019), rendimento = utile / 1000; B: solo 7 trimestri, fuori
    x = [roa[(a, k)] for a in range(2015, 2020) for k in (1, 2, 3, 4) if (a, k) >= (2015, 4) and (a, k) <= (2019, 3)]
    assert len(x) == 16
    m = sum(x) / 16
    assert out == {"A": pytest.approx(math.sqrt(sum((v - m) ** 2 for v in x) / 15))}
    assert banco.scelta_a({**out, "X": 0.001, "Y": 0.05, "Z": 0.002, "W": 0.003}, -1, minimo=0) == (["X"], ["Y"])   # verso −1
    # i depositi dopo D non entrano
    d2 = dati(cal, costanti(cal, ["A", "B", "SPY"]), tronca(extra, D))
    assert l2.volatilita_dei_conti(d2.vista(D), D, ["A", "B"], p_di("I129")) == out


# --- I140: i tempi degli incassi ---------------------------------------------------------------------------------------------------
def test_i140_lo_ycc_a_mano():
    def ist(e, fine, v, forma, dep):
        return (e, None, fine, v, forma, dep)
    righe = [ist("Assets", "2016-12-31", 1000, "10-K", "2017-02-20"), ist("AssetsCurrent", "2016-12-31", 400, "10-K", "2017-02-20"),
             ist("Assets", "2015-12-31", 900, "10-K", "2016-02-20"), ist("AssetsCurrent", "2015-12-31", 380, "10-K", "2016-02-20"),
             # fine del secondo trimestre 2017 (10-Q)
             ist("AssetsCurrent", "2017-06-30", 500, "10-Q", "2017-08-01"), ist("CashAndCashEquivalentsAtCarryingValue", "2017-06-30", 100,
                                                                                "10-Q", "2017-08-01"),
             ist("LiabilitiesCurrent", "2017-06-30", 300, "10-Q", "2017-08-01"), ist("DebtCurrent", "2017-06-30", 50, "10-Q", "2017-08-01"),
             ist("AccruedIncomeTaxesCurrent", "2017-06-30", 10, "10-Q", "2017-08-01"),
             # fine dell'esercizio 2017 (10-K): cassa più investimenti a breve, prestiti più parte corrente, tasse mancanti
             ist("AssetsCurrent", "2017-12-31", 450, "10-K", "2018-02-20"), ist("CashAndCashEquivalentsAtCarryingValue", "2017-12-31", 120,
                                                                                "10-K", "2018-02-20"),
             ist("ShortTermInvestments", "2017-12-31", 30, "10-K", "2018-02-20"), ist("LiabilitiesCurrent", "2017-12-31", 280, "10-K",
                                                                                      "2018-02-20"),
             ist("ShortTermBorrowings", "2017-12-31", 20, "10-K", "2018-02-20"), ist("LongTermDebtCurrent", "2017-12-31", 15, "10-K",
                                                                                     "2018-02-20"),
             ist("AssetsCurrent", "2017-12-31", 999, "10-K/A", "2018-05-01")]                     # corretto dopo: non conta
    f = fatti_da({1: righe, 2: righe})
    cal = feriali("2018-01-02", "2018-12-31")
    sett = pd.DataFrame([(1, 2834), (2, 4911)], columns=["cik", "sic"], dtype=object)
    d = dati(cal, costanti(cal, ["A", "U", "SPY"]), {"fatti": f, "settori": sett, "codici": codici({"A": 1, "U": 2}, date(2018, 1, 2))})
    # NWC giugno = (500 − 100) − (300 − 50 − 10) = 160; dicembre = (450 − 150) − (280 − 35 − 0) = 55; beni a fine 2016 = 1000
    D = date(2018, 7, 31)
    assert l2.tempi_degli_incassi(d.vista(D), D, ["A", "U"], p_di("I140")) == {"A": pytest.approx(0.105)}   # U: servizio pubblico
    # a fine maggio 2018 l'esercizio 2017 non ha ancora 6 mesi; quello del 2016 non ha il secondo trimestre: niente
    assert l2.tempi_degli_incassi(d.vista(date(2018, 5, 31)), date(2018, 5, 31), ["A"], p_di("I140")) == {}


# --- I150: il punteggio di manipolazione ----------------------------------------------------------------------------------------
T150 = {"vendite": 1100, "costo": 660, "spese": 220, "ammortamenti": 55, "crediti": 165, "attivo": 500, "immobilizzazioni": 300,
        "beni": 1000, "passivo": 250, "debito": 200, "flusso": 90, "continuative": 110}
T1_150 = {"vendite": 1000, "costo": 620, "spese": 190, "ammortamenti": 50, "crediti": 140, "attivo": 480, "immobilizzazioni": 280,
          "beni": 950, "passivo": 240, "debito": 190}


def test_i150_gli_otto_rapporti_e_m_a_mano():
    r = l2.rapporti_di_beneish(T150, T1_150)
    a_mano = {"DSRI": (165 / 1100) / (140 / 1000), "GMI": (380 / 1000) / (440 / 1100), "AQI": (1 - 800 / 1000) / (1 - 760 / 950),
              "SGI": 1.1, "DEPI": (50 / 330) / (55 / 355), "SGAI": (220 / 1100) / (190 / 1000), "LVGI": (450 / 1000) / (430 / 950),
              "TATA": 20 / 1000}
    assert r == pytest.approx(a_mano)
    m = (-4.84 + 0.920 * a_mano["DSRI"] + 0.528 * a_mano["GMI"] + 0.404 * a_mano["AQI"] + 0.892 * 1.1 + 0.115 * a_mano["DEPI"]
         - 0.172 * a_mano["SGAI"] + 4.679 * 0.02 - 0.327 * a_mano["LVGI"])
    assert l2.m_score({"A": r}) == {"A": pytest.approx(m)}                      # un titolo solo: il taglio non cambia niente
    assert l2.rapporti_di_beneish({**T150, "crediti": 0}, {**T1_150, "crediti": 0}) is None
    assert banco.scelta_a({"A": m, "X": -3.0, "Y": 0.0, "Z": -2.0, "W": -1.0}, -1, minimo=0) == (["X"], ["Y"])   # verso −1


def _beneish_righe(cik_cessate: bool = False, spese_in_due: bool = False, debito_totale: bool = False):
    def d(e, a, v, fine="2018-12-31", dep="2019-02-20", forma="10-K"):
        return (e, a, fine, v, forma, dep)

    def anno(x, fine, inizio, dep, con_utile):
        out = [d("Revenues", inizio, x["vendite"], fine, dep), d("CostOfRevenue", inizio, x["costo"], fine, dep),
               d("DepreciationDepletionAndAmortization", inizio, x["ammortamenti"], fine, dep),
               d("AccountsReceivableNetCurrent", None, x["crediti"], fine, dep), d("AssetsCurrent", None, x["attivo"], fine, dep),
               d("PropertyPlantAndEquipmentNet", None, x["immobilizzazioni"], fine, dep), d("Assets", None, x["beni"], fine, dep),
               d("LiabilitiesCurrent", None, x["passivo"], fine, dep)]
        if spese_in_due:
            out += [d("GeneralAndAdministrativeExpense", inizio, x["spese"] - 70, fine, dep),
                    d("SellingAndMarketingExpense", inizio, 70, fine, dep)]
        else:
            out.append(d("SellingGeneralAndAdministrativeExpense", inizio, x["spese"], fine, dep))
        if debito_totale:
            out += [d("LongTermDebt", None, x["debito"] + 25, fine, dep), d("LongTermDebtCurrent", None, 25, fine, dep)]
        else:
            out.append(d("LongTermDebtNoncurrent", None, x["debito"], fine, dep))
        if con_utile:
            out += [d("NetCashProvidedByUsedInOperatingActivities", inizio, x["flusso"], fine, dep),
                    d("ProfitLoss", inizio, x["continuative"], fine, dep)]
            if cik_cessate:
                out.append(d("IncomeLossFromDiscontinuedOperationsNetOfTax", inizio, 5, fine, dep))
        return out
    return anno(T150, "2018-12-31", "2018-01-01", "2019-02-20", True) + anno(T1_150, "2017-12-31", "2017-01-01", "2018-02-20", False)


def test_i150_le_voci_dai_fatti_i_4_mesi_e_le_esclusioni():
    f = fatti_da({1: _beneish_righe(), 2: _beneish_righe(cik_cessate=True), 3: _beneish_righe(spese_in_due=True, debito_totale=True),
                  4: _beneish_righe(), 5: _beneish_righe()})
    cal = feriali("2019-01-02", "2019-12-31")
    sett = pd.DataFrame([(1, 2834), (2, 2834), (3, 7372), (4, 6021), (5, 6900)], columns=["cik", "sic"], dtype=object)
    d = dati(cal, costanti(cal, ["A", "B", "C", "F", "G", "SPY"]), {"fatti": f, "settori": sett,
                                                                     "codici": codici({"A": 1, "B": 2, "C": 3, "F": 4, "G": 5}, date(2019, 1, 2))})
    D = date(2019, 4, 30)                                                       # 31 dicembre + 4 mesi = 30 aprile
    r = l2.rapporti_di_beneish(T150, T1_150)
    m = l2.m_score({"A": r})["A"]
    out = l2.manipolazione(d.vista(D), D, ["A", "B", "C", "F", "G"], p_di("I150"))
    # A: l'utile con i soci di minoranza al posto delle attività continuative (nessuna attività cessata); B: un utile delle attività
    # cessate, fuori; C: le spese in due parti e il debito totale meno la parte corrente, stessi numeri; F finanziaria (6021) fuori; G 6900
    # (fuori dall'intervallo 6000-6899 della scheda) dentro. Tre titoli uguali: il taglio non cambia niente
    assert out == {"A": pytest.approx(m), "C": pytest.approx(m), "G": pytest.approx(m)}
    assert l2.manipolazione(d.vista(date(2019, 4, 29)), date(2019, 4, 29), ["A"], p_di("I150")) == {}      # meno di 4 mesi


# --- I80: il mese del dividendo -------------------------------------------------------------------------------------------------
def test_i80_il_rendimento_atteso_a_mano_i_40_e_il_mese():
    cal = feriali("2016-01-04", "2017-03-31")
    quot = costanti(cal, ["A", "B", "C", "E", "SPY"], 50.0)
    quot["E"] = serie(cal, [100.0] * len(cal))
    quot["C"] = quot["C"].drop(date(2017, 1, 31))
    div = pd.DataFrame({"simbolo": ["A", "A", "A", "A", "B", "C", "E", "E", "A", "A"],
                        "importo": [0.50, 0.50, 0.50, 0.60, 0.40, 0.30, 0.90, 0.90, 9.0, 0.40]},
                       index=pd.Index([date(2016, 2, 10), date(2016, 5, 10), date(2016, 8, 10), date(2016, 11, 10), date(2016, 3, 10),
                                       date(2016, 2, 12), date(2016, 2, 15), date(2016, 8, 15), date(2017, 2, 10), date(2016, 1, 29)],
                                      dtype=object))
    d = dati(cal, quot, {"dividendi": div, "senza_azioni": ()}, membri=["A", "B", "C", "E"], fraz={"A": {date(2016, 9, 1): 2.0}})
    D = date(2017, 1, 31)
    out = l2.rendimento_atteso(d.vista(D), D, ["A", "B", "C", "E"])
    # A: stacchi dopo il 31 gennaio 2016 fino a D: 0,50/2, 0,50/2, 0,50/2 (prima del frazionamento) e 0,60 → mediana 0,25 → 0,25/50.
    # E: mediana 0,90 → 0,90/100. B: nessuno stacco a febbraio 2016. C: senza la barra di D
    assert out == {"A": pytest.approx(0.005), "E": pytest.approx(0.009)}
    ev = l2.mese_del_dividendo(d.vista(banco.FINO), p_di("I80", dal=date(2017, 1, 1), al=date(2017, 1, 31), quanti=1))
    febbraio = sum(1 for g in cal if (g.year, g.month) == (2017, 2))
    assert ev == [banco.Evento("E", D, None, febbraio)]                         # il più alto, per i giorni di borsa di febbraio
    i = cal.index(D)
    pronti, _ = banco.programma_eventi(ev, cal, 21, lambda g: {"E"}, "sp500", ["E"])
    assert pronti[D][0].ingresso == cal[i + 1] == date(2017, 2, 1) and pronti[D][0].uscita == date(2017, 3, 1)


# --- I143: la puntualità nei depositi --------------------------------------------------------------------------------------------
def test_i143_il_ritardo_dell_ultimo_10q_a_mano():
    righe = [(1, date(2017, 5, 1), date(2017, 3, 31)), (1, date(2017, 8, 9), date(2017, 6, 30)), (1, date(2017, 8, 31), date(2017, 6, 30)),
             (2, date(2016, 8, 1), date(2016, 6, 30)), (3, date(2017, 5, 5), date(2017, 3, 31)), (3, date(2017, 8, 1), None)]
    t = pd.DataFrame(righe, columns=["cik", "deposito", "fine_periodo"])
    t = t.set_axis(pd.Index([x + timedelta(days=1) for x in t["deposito"]], dtype=object))
    cal = feriali("2017-01-02", "2017-12-29")
    d = dati(cal, costanti(cal, ["A", "B", "C", "SPY"]), {"depositi_10q": t, "codici": codici({"A": 1, "B": 2, "C": 3}, date(2017, 1, 2))})
    D = date(2017, 8, 31)
    # A: l'ultimo depositato prima di D è del 9 agosto (40 giorni; quello del 31 agosto è del giorno di D); B: più di 365 giorni; C:
    # l'ultimo senza la data di fine periodo
    assert l2.puntualita(d.vista(D), D, ["A", "B", "C"], p_di("I143")) == {"A": 40.0}
    assert l2.puntualita(d.vista(date(2017, 9, 1)), date(2017, 9, 1), ["A"], p_di("I143")) == {"A": 62.0}
    assert banco.scelta_a({"A": 40.0, "X": 30.0, "Y": 50.0, "Z": 35.0, "W": 45.0}, -1, minimo=0) == (["X"], ["Y"])   # verso −1


# --- I153: il ritardo fra le aziende della stessa città ---------------------------------------------------------------------------
def test_i153_la_media_dei_colleghi_a_mano():
    cal = feriali("2016-02-01", "2016-03-31")
    rend = {"A": 0.10, "B": 0.20, "C": -0.10, "D": 0.05, "E": 0.0, "F": 0.30, "G": 0.5}
    quot = {s: serie(cal, [100.0 if g <= date(2016, 2, 29) else 100.0 * (1 + r) for g in cal]) for s, r in rend.items()}
    quot["SPY"] = serie(cal, [100.0] * len(cal))
    k = {s: i + 1 for i, s in enumerate(sorted(rend))}
    az = pd.DataFrame([(k["A"], "X", 1), (k["B"], "X", 2), (k["C"], "X", 3), (k["D"], "X", 3), (k["E"], "X", 1), (k["F"], "Y", 2),
                       (k["G"], None, 4)], columns=["cik", "area", "settore"], dtype=object)
    d = dati(cal, quot, {"aziende": az, "codici": codici(k, date(2016, 2, 1))})
    D = date(2016, 3, 31)
    out = l2.ritardo_della_citta(d.vista(D), D, sorted(rend), p_di("I153"))
    # A (settore 1): B, C, D; C (3): A, B, E; E (1): B, C, D; B (2): A, C, D, E; D (3): A, B, E; F: solo nella sua città; G: senza città
    assert out == {"A": pytest.approx((0.2 - 0.1 + 0.05) / 3), "C": pytest.approx((0.1 + 0.2 + 0.0) / 3),
                   "E": pytest.approx((0.2 - 0.1 + 0.05) / 3), "B": pytest.approx((0.1 - 0.1 + 0.05 + 0.0) / 4),
                   "D": pytest.approx((0.1 + 0.2 + 0.0) / 3)}
    assert l2.ritardo_della_citta(d.vista(D), D, sorted(rend), p_di("I153", colleghi=4)) == {"B": pytest.approx(0.0125)}


# --- I148: il prezzo nominale ---------------------------------------------------------------------------------------------------
VARIABILI_148 = {"A": (10, 1, 20, 0), "B": (10, 1, 20, 0), "C": (12, 2, 25, 0.5), "D": (15, 3, 30, 1.0), "E": (18, 2.5, 35, 0.8),
                 "F": (20, 4, 40, 1.2), "G": (25, 5, 50, 2.0), "H": (25, 5, 50, 2.0)}


def _prezzo(b, e, a, dp):
    return 5 + 2 * b + 3 * e + 0.5 * a + 4 * dp


def _dati_i148():
    """Otto aziende con le variabili per azione di `VARIABILI_148` (i due più piccoli e i due più grandi uguali: il taglio non cambia
    niente) e il prezzo esatto 5 + 2 BPS + 3 EPS + 0,5 APS + 4 DPS; S1 come D con un frazionamento 2:1 dopo la fine dell'esercizio (le
    azioni del bilancio già nella base nuova); S2 come D con un frazionamento 2:1 dentro l'esercizio (il dividendo di prima nella base
    vecchia); L: il bilancio depositato a luglio (dopo la regressione); N: patrimonio negativo; M: senza l'archivio delle azioni."""
    cal = feriali("2017-01-02", "2018-12-31")
    fy = ("2017-01-01", "2017-12-31")
    righe, quot, div, fraz = {}, {}, [], {}
    nomi = [*VARIABILI_148, "S1", "S2", "L", "N", "M"]
    for i, s in enumerate(nomi):
        b, e, a, dp = VARIABILI_148.get(s, VARIABILI_148["D"])
        dep = "2018-07-16" if s == "L" else "2018-02-20"
        azioni = 2e6 if s == "S1" else 1e6
        righe[i + 1] = [("Revenues", *fy, 10e6 + e * 1e6, "10-K", dep), ("CostOfRevenue", *fy, 6e6, "10-K", dep),
                        ("SellingGeneralAndAdministrativeExpense", *fy, 4e6, "10-K", dep),
                        ("StockholdersEquity", None, fy[1], (-1 if s == "N" else b) * 1e6, "10-K", dep),
                        ("Assets", None, fy[1], a * 1e6, "10-K", dep), ("CommonStockSharesOutstanding", None, fy[1], azioni, "10-K", dep),
                        ("StockholdersEquity", None, fy[1], 99e6, "10-K/A", "2018-03-15")]           # corretto dopo: non conta
        p = _prezzo(b, e, a, dp)
        quot[s] = serie(cal, [p if g <= date(2017, 12, 31) else 7.0 for g in cal])
        if dp:
            div.append((date(2017, 6, 15), s, dp * (2 if s == "S2" else 1)))
    fraz = {"S1": {date(2018, 1, 15): 2.0}, "S2": {date(2017, 9, 1): 2.0}}
    quot["SPY"] = serie(cal, [100.0] * len(cal))
    dv = pd.DataFrame(div, columns=["data", "simbolo", "importo"]).set_index("data")
    k = {s: i + 1 for i, s in enumerate(nomi)}
    f = fatti_da(righe)
    extra = {"fatti": f, "codici": codici(k, date(2017, 9, 1)), "dividendi": dv, "senza_azioni": ("M",)}
    return dati(cal, quot, extra, membri=nomi, fraz=fraz), nomi


def test_i148_le_variabili_per_azione_e_la_regressione_a_mano():
    d, nomi = _dati_i148()
    G = date(2018, 6, 29)                                                    # l'ultimo giorno di borsa di giugno 2018
    v = d.vista(G)
    ciks, ff = l2.fatti_dei_titoli(v, nomi)
    dv = {s: [(x, float(y))] for x, s, y in zip(d.extra["dividendi"].index, d.extra["dividendi"]["simbolo"], d.extra["dividendi"]["importo"])}
    var = {s: l2.variabili_per_azione(v, s, ff[ciks[s]], 2017, G, dv, {"M"}) for s in nomi}
    b, e, a, dp = VARIABILI_148["D"]
    assert var["D"] == pytest.approx((_prezzo(b, e, a, dp), b, e, a, dp))
    assert var["S1"] == pytest.approx(var["D"]) and var["S2"] == pytest.approx(var["D"])        # le basi dei frazionamenti
    assert var["L"] is None and var["N"] is None and var["M"] is None
    stimati = l2.regressione_di_giugno(v, G)
    attesi = {s: math.log(_prezzo(*VARIABILI_148.get(s, VARIABILI_148["D"]))) for s in [*VARIABILI_148, "S1", "S2"]}
    assert stimati == pytest.approx(attesi)
    p = p_di("I148")
    assert l2.prezzo_nominale(v, G, nomi, p) == pytest.approx(attesi)
    # a settembre vale ancora la regressione di giugno (L, depositato a luglio, non entra); prima di giugno 2018 quella del 2017 (vuota)
    assert l2.prezzo_nominale(d.vista(date(2018, 9, 28)), date(2018, 9, 28), nomi, p) == pytest.approx(attesi)
    assert l2.prezzo_nominale(d.vista(date(2018, 5, 31)), date(2018, 5, 31), nomi, p) == {}
    assert l2.prezzo_nominale(d.vista(date(2018, 5, 31)), date(2018, 5, 31), nomi, {**p, "dal": date(2018, 6, 1)}) == {}


# --- niente dopo la decisione, sui dati finti di ogni idea ---------------------------------------------------------------------------
def _dati_finti(codice: str):
    f = banco.fonti_finte()
    cal = [g for g in f.giorni() if g <= banco.FINO]
    fini = [g for g in f.fini if g <= banco.FINO]

    def membri_di(g):
        return banco.membri_al(g, fini, f.membri)
    simboli = sorted(set().union(*[membri_di(g) for g in fini]) | {banco.SPY})
    barre, rett, _, _, _ = banco.carica_prezzi(f, simboli, cal)
    extra, _ = banco.taglia_extra(banco.SEGNALI[codice].carica(finta=True, simboli=simboli))
    return cal, barre, rett, extra, membri_di


@pytest.mark.parametrize("codice", [c for c in l2.REGISTRATE if ATTESE[c][0] == "A"])
def test_le_idee_a_non_vedono_i_dati_dopo_la_decisione(codice):
    cal, barre, rett, extra, membri_di = _dati_finti(codice)
    idea = banco.SEGNALI[codice]
    D = date(2019, 6, 28)                     # il mese che viene è luglio: i comunicati finti della I117 sono a gennaio, aprile, luglio, ottobre
    pieno = banco.Dati(cal, barre, rett, extra, membri_di)
    corto = banco.Dati(cal, barre, rett, tronca(extra, D), membri_di)
    m = sorted(membri_di(D))
    a = idea.funzione(pieno.vista(D), D, m, idea.parametri)
    assert len(a) >= 20, (codice, len(a))
    assert idea.funzione(corto.vista(D), D, m, idea.parametri) == a


@pytest.mark.parametrize("codice", ["I121", "I80"])
def test_le_idee_c_decidono_ogni_evento_con_i_dati_del_suo_giorno(codice):
    cal, barre, rett, extra, membri_di = _dati_finti(codice)
    idea = banco.SEGNALI[codice]
    X = date(2019, 7, 31)
    pieno = idea.funzione(banco.Dati(cal, barre, rett, extra, membri_di).vista(banco.FINO), idea.parametri)
    corto = idea.funzione(banco.Dati(cal, barre, rett, tronca(extra, X), membri_di).vista(banco.FINO), idea.parametri)

    def prima(ev):
        return sorted((e for e in ev if (e.pubblicato.date() if isinstance(e.pubblicato, datetime) else e.pubblicato) <= X),
                      key=lambda e: (str(e.pubblicato), e.simbolo))
    assert len(prima(pieno)) >= 20 and prima(pieno) == prima(corto)
    if codice == "I121":
        assert {e.verso for e in pieno} == {1, -1} and all(e.giorni is None for e in pieno)
    else:
        assert all(e.verso is None and e.giorni in (19, 20, 21, 22, 23) for e in pieno)


# --- ogni idea registrata gira con --finta -------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", l2.REGISTRATE)
def test_ogni_idea_registrata_gira_con_la_prova_finta(codice):
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    assert c["forma"] == banco.SEGNALI[codice].forma and c["decisioni"][-1][0] <= banco.FINO
    assert c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO and len(out["testo"]) > 40
    dal = banco.SEGNALI[codice].parametri.get("dal")
    if c["forma"] == "A" and dal is not None:
        primo = min(g for g, (a, _) in c["piano"]["elenchi"].items() if a)
        assert primo >= dal
    if c["forma"] == "C":
        assert c["piano"]["eventi"] > 0 and min(k for k in c["piano"]["pronti"]) >= dal - timedelta(days=5)


def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_2():
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I121", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I121, forma C)" in r.stdout
