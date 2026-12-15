"""Test della prova 67: tabella e date, ordine all'apertura dopo A, uscita alla chiusura prima di E, beta senza giorni dopo A, eventi senza data esclusi,
corto con prestito, massimo 20 gambe, simboli riusati."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_067 import eventi as V, prova as P, scarica, tabella as T


def _arr(n, prezzo=100.0):
    return {"O": np.full(n, prezzo), "C": np.full(n, prezzo)}


def _tit(n, simbolo="XXX", prezzo=100.0, L=0):
    return {"simbolo": simbolo, "O": np.full(n, prezzo), "C": np.full(n, prezzo), "barra": np.ones(n, bool), "L": L, "U": n - 1}


def _pos(ti=None, tu=None, tin=5, X=9, modo="chiusura", E="2018-02-01", gambe=1, beta=1.0, nome="a"):
    return {"E": pd.Timestamp(E), "A": pd.Timestamp("2018-01-05"), "entra": nome, "esce": "", "ti": ti, "tu": tu, "iA": tin - 1, "tin": tin, "X": X, "modo": modo,
            "beta": beta, "gambe": gambe, "nome": nome}


# ------------------------------------------------------------------ tabella e date
def test_data_dell_annuncio_solo_date_non_access_date():
    r = [{"url": "https://www.spglobal.com/x.pdf", "date": "", "testo": "access-date=2020-01-05"}]
    assert T.annuncio(r)[0] is None                                   # un access-date non vale
    r = [{"url": "https://www.spglobal.com/x.pdf", "date": "December 1, 2020", "testo": ""}]
    assert str(T.annuncio(r)[0]) == "2020-12-01"
    r = [{"url": "https://www.sec.gov/x", "date": "December 1, 2020", "testo": ""}]
    assert T.annuncio(r)[0] is None                                   # non e' un comunicato di S&P


def test_lettura_tabella_della_pagina_reale():
    t = T.leggi(scarica.pagina())
    tsla = t[(t["entra"] == "TSLA")]
    assert len(tsla) == 1 and str(tsla.iloc[0]["effettiva"]) == "2020-12-21"
    assert T.annuncio(tsla.iloc[0]["riferimenti"])[0] is not None
    assert (t["n_celle"] == 7).all()


def test_eventi_senza_data_o_fuori_finestra_esclusi():
    d = V.costruisci()
    assert d.loc[d["esito_evento"].str.contains("senza data"), "A"].isna().all()
    ok = d[d["esito_evento"] == "tenuto"]
    assert ok["n"].between(2, 15).all() and ok["A"].notna().all()
    fuori = d.loc[d["esito_evento"].str.contains("E-A"), "n"]
    assert ((fuori < 2) | (fuori > 15)).all()


def test_motivo_moved_parola_intera():
    assert V.motivo_uscita_valido("Market capitalization changes.")
    assert V.motivo_uscita_valido("Moved to S&P MidCap 400")
    assert V.motivo_uscita_valido("moved to smallcap")
    assert not V.motivo_uscita_valido("Tesla removed from index")
    assert not V.motivo_uscita_valido("Apple acquired Beats.")
    assert not V.motivo_uscita_valido("")


def test_simboli_riusati_nome_e_continuita():
    cal = V.calendario()
    iA = int(cal.searchsorted(pd.Timestamp("2020-11-16"), side="right")) - 1
    assert V.controllo_simbolo("TSLA", "Tesla, Inc.", iA, cal) == ""
    assert "riusato" in V.controllo_simbolo("TSLA", "Ford", iA, cal)            # nome Alpaca senza la prima parola
    iA2 = int(cal.searchsorted(pd.Timestamp("2023-12-01"), side="right")) - 1
    assert "storia insufficiente" in V.controllo_simbolo("GEV", "GE Vernova", iA2, cal)    # nato nel 2024: nessuna storia nei 120 giorni
    assert V.prima_parola("The Mosaic Company") == "mosaic" and V.prima_parola("S&P Global") == "sp"


def test_giorni_di_borsa_fra_annuncio_e_entrata():
    cal = V.calendario()
    p = V.posizioni("2020-12-18", "2020-12-21", cal)                        # venerdi' -> lunedi'
    assert p["n"] == 1
    p = V.posizioni("2020-12-16", "2020-12-21", cal)
    assert p["n"] == 3 and p["e_in_borsa"]


# ------------------------------------------------------------------ ordine, uscita, beta
def test_ordine_all_apertura_del_giorno_dopo_A_e_uscita_alla_chiusura_prima_di_E():
    n = 40; cal = pd.date_range("2018-01-01", periods=n, freq="D")
    ti = _tit(n)
    ti["O"][5] = 110.0                      # apre a 110 il giorno di entrata (tin = iA + 1), poi chiude 100
    ti["C"][8] = 120.0                      # chiusura del giorno X = iE - 1
    q = _pos(ti=ti, tin=5, X=8)
    sim, _ = P.simula(1, [q], cal, _arr(n), np.zeros(n), modo="tenuto")
    attesi = 0.05 / 110 * (120 - 110)       # quote = 5% / 110; guadagno dall'apertura di entrata alla chiusura di X
    assert abs(sim["lordo"].sum() - attesi) < 0.02 * attesi            # rapporto al capitale di ieri (cambia di poco con i costi)
    assert (sim["posizioni"].loc[cal[8]:] == 0).all()                       # dopo X nessuna posizione


def test_uscita_all_apertura_quinto_giorno():
    n = 40; cal = pd.date_range("2018-01-01", periods=n, freq="D")
    ti = _tit(n)
    ti["O"][12] = 130.0; ti["C"][12] = 90.0
    q = _pos(ti=ti, tin=5, X=12, modo="apertura")
    sim, _ = P.simula(4, [q], cal, _arr(n), np.zeros(n), modo="tenuto")
    assert abs(sim["lordo"].sum() - 0.05 / 100 * 30) < 1e-4       # a 100 dall'entrata, venduto all'apertura di 130


def test_beta_senza_giorni_dopo_A():
    n = 400
    rng = np.random.default_rng(1)
    r = rng.normal(0, 0.01, n)
    spy = 100 * np.cumprod(1 + r)
    tit = 50 * np.cumprod(1 + 1.5 * r)
    iA = 300
    b0 = P.beta_di(tit, spy, iA)
    tit2 = tit.copy(); tit2[iA + 1:] *= np.linspace(1, 5, n - iA - 1)        # prezzi pazzi dopo A
    spy2 = spy.copy(); spy2[iA + 1:] *= np.linspace(1, 0.2, n - iA - 1)
    assert P.beta_di(tit2, spy2, iA) == b0 and 1.2 < b0 <= P.BETA_MAX
    assert P.beta_di(tit, spy, 30) == 1.0                                       # meno di 60 rendimenti: neutro
    assert P.beta_di(50 * np.cumprod(1 + 5 * r), spy, iA) == P.BETA_MAX
    assert P.beta_di(50 * np.cumprod(1 + 0.01 * r), spy, iA) == P.BETA_MIN


def test_corto_con_prestito_sul_valore_venduto():
    n = 40; cal = pd.date_range("2018-01-01", periods=n, freq="D")
    q = _pos(tu=_tit(n, prezzo=100.0), tin=5, X=15)
    sim, _ = P.simula(2, [q], cal, _arr(n), np.zeros(n), modo="base")
    atteso = 0.05 * P.PRESTITO * 10 / 365          # 5% del capitale, giorni di calendario fra le chiusure da tin+1 a X (10), anno di 365, 1%
    assert abs(sim["prestito"].sum() - atteso) < 1e-3 * atteso
    sim5, _ = P.simula(2, [q], cal, _arr(n), np.zeros(n), modo="base", prestito=0.05)
    assert abs(sim5["prestito"].sum() - 5 * atteso) < 1e-3 * atteso


def test_massimo_20_gambe():
    cal = pd.bdate_range("2018-01-01", periods=80); n = len(cal)
    ev = pd.DataFrame([{"E": pd.Timestamp("2018-03-01") + pd.Timedelta(days=i), "A": pd.Timestamp("2018-02-20"), "entra": f"S{i:02d}", "esce": f"U{i:02d}",
                        "motivo": "Market capitalization changes.", "esito_evento": "tenuto", "iA": 10, "iE": 20, "dopo5": 25, "n": 10,
                        "ti": _tit(n, f"S{i:02d}"), "tu": _tit(n, f"U{i:02d}")} for i in range(15)])
    ten, info = P.piano(3, ev, n, _arr(n))                # coppie: 2 gambe, 15 eventi -> al massimo 10 entrano
    assert len(ten) == 10 and info["saltati_posti_pieni"] == 5
    assert P.max_gambe_insieme(ten, n) == 20
    ten1, info1 = P.piano(1, ev, n, _arr(n))
    assert len(ten1) == 15 and P.max_gambe_insieme(ten1, n) == 15


def test_variante_6_salta_gli_eventi_con_due_giorni():
    n = 80
    ev = pd.DataFrame([{"E": pd.Timestamp("2018-03-01"), "A": pd.Timestamp("2018-02-20"), "entra": "S", "esce": "U", "motivo": "Market capitalization changes.",
                        "esito_evento": "tenuto", "iA": 10, "iE": 12, "dopo5": 17, "n": 2, "ti": _tit(n, "S"), "tu": _tit(n, "U")}])
    assert len(P.piano(3, ev, n, _arr(n))[0]) == 1          # entra a 11, esce alla chiusura di 11
    t6, i6 = P.piano(6, ev, n, _arr(n))
    assert len(t6) == 0 and i6["n_troppo_corto"] == 1


def test_coppia_stesso_valore_senza_spy_e_costi():
    n = 40; cal = pd.date_range("2018-01-01", periods=n, freq="D")
    q = _pos(ti=_tit(n, prezzo=50.0), tu=_tit(n, prezzo=80.0), tin=5, X=8, gambe=2)
    sim, m = P.simula(3, [q], cal, _arr(n), np.zeros(n))
    # prezzi fermi: nessun guadagno lordo; costi = 2 gambe x 2 lati x (0,05% + 0,02%) + tassa SEC su due vendite (corto all'entrata, lungo all'uscita)
    atteso = 0.05 * 2 * (COMM_TOT := (P.COMM + P.SCARTO_ALTRE)) * 2 + 2 * 0.05 * P.SEC
    assert abs(sim["lordo"].sum()) < 1e-12 and abs(sim["costo"].sum() - atteso) < 1e-3 * atteso
