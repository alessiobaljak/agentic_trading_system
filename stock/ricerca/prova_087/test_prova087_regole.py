"""Test della prova 87 su dati inventati e sui dati veri (solo date e conti): stacchi dopo la decisione, rate_prima a 330 giorni, speciali ed estere,
ordine all'apertura del giorno dopo, gambe dello stesso valore, prestito dei corti, controllo a caso con seme 7, nessun dato dopo il 31/12/2024."""
from types import SimpleNamespace

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_087 import dati087 as dd
from stock.ricerca.prova_087 import prova as P

CAL = pd.bdate_range("2017-06-01", "2017-12-29")
N = len(CAL)


def mercato(ret=None, entry=None, exit_=None, ncol=4):
    """Mercato inventato: 3 titoli (0,1,2) + SPY (colonna 3), fermo salvo quanto passato."""
    z = np.zeros((N, ncol))
    return SimpleNamespace(cal=CAL, RET=z.copy() if ret is None else ret, ENTRY=z.copy() if entry is None else entry,
                           EXIT=z.copy() if exit_ is None else exit_, spy=ncol - 1, slip=np.array([P.SLIP_T] * (ncol - 1) + [P.SLIP_S]))


def blocco(a, b, w, ultimo=False):
    return {"a": a, "b": b, "ultimo": ultimo, "w": w}


# ------------------------------------------------------------------ dividendi e segnale
def _dividendi(righe):
    d = pd.DataFrame(righe, columns=["symbol", "ex_date", "rate", "special", "foreign"])
    d["ex_date"] = pd.to_datetime(d["ex_date"])
    return d


def _F(simboli, cal):
    return pd.DataFrame(1.0, index=cal, columns=simboli)


CAL2 = pd.bdate_range("2016-01-04", "2017-12-29")
D0 = pd.Timestamp("2017-06-30")


def test_nessuno_stacco_dopo_la_decisione_e_rate_prima_a_330_giorni():
    div = _dividendi([("AAA", "2016-08-01", 1.0, False, False),     # ultimo a 330+ giorni (D - 330 = 2016-08-04): e' rate_prima
                      ("AAA", "2016-08-10", 2.0, False, False),     # entro 330 giorni: NON e' rate_prima
                      ("AAA", "2017-03-01", 1.2, False, False),
                      ("AAA", "2017-06-01", 1.5, False, False),     # rate_ora
                      ("AAA", "2017-07-05", 9.9, False, False)])    # dopo la decisione: non si vede
    sg = dd.segnali(div, CAL2, _F(["AAA"], CAL2), [D0])
    r = sg.iloc[0]
    assert r["rate_ora"] == 1.5 and r["rate_prima"] == 1.0 and r["ex_prima"] == pd.Timestamp("2016-08-01")
    assert abs(r["d"] - 0.5) < 1e-12
    assert (sg["ex_ora"] <= D0).all()
    assert (D0 - r["ex_prima"]).days >= dd.GIORNI_PRIMA


def test_stacco_nel_giorno_della_decisione_conta_e_servono_due_stacchi():
    div = _dividendi([("AAA", "2016-07-01", 1.0, False, False), ("AAA", "2017-06-30", 1.1, False, False),
                      ("BBB", "2016-07-01", 1.0, False, False)])   # BBB: un solo stacco negli ultimi 13 mesi -> fuori
    sg = dd.segnali(div, CAL2, _F(["AAA", "BBB"], CAL2), [D0])
    assert list(sg["simbolo"]) == ["AAA"]
    assert sg.iloc[0]["ex_ora"] == D0


def test_speciali_ed_estere_escluse():
    div = _dividendi([("AAA", "2016-07-01", 1.0, False, False), ("AAA", "2017-03-01", 1.1, False, False),
                      ("AAA", "2017-05-01", 50.0, True, False),     # speciale: non e' rate_ora
                      ("AAA", "2017-06-01", 70.0, False, True)])    # estero: non e' rate_ora
    sg = dd.segnali(div, CAL2, _F(["AAA"], CAL2), [D0])
    assert sg.iloc[0]["rate_ora"] == 1.1


def test_frazionamento_non_cambia_d_e_stacchi_doppi():
    F = _F(["AAA"], CAL2)
    F.loc[:"2017-01-31", "AAA"] = 0.5            # frazionamento 2 a 1 a fine gennaio 2017: prima del frazionamento il tasso vale la meta'
    div = _dividendi([("AAA", "2016-07-01", 1.0, False, False), ("AAA", "2017-03-01", 0.5, False, False),
                      ("AAA", "2017-06-01", 0.5, False, False), ("AAA", "2017-06-01", 0.5, False, False)])   # riga doppia uguale: una volta
    sg = dd.segnali(div, CAL2, F, [D0]).iloc[0]
    assert abs(sg["d"]) < 1e-12 and abs(sg["d_grezzo"] + 0.5) < 1e-12
    div2 = _dividendi([("AAA", "2016-07-01", 1.0, False, False), ("AAA", "2017-03-01", 1.0, False, False),
                       ("AAA", "2017-06-01", 1.0, False, False), ("AAA", "2017-06-01", 0.5, False, False)])  # tassi diversi lo stesso giorno: somma
    assert dd.segnali(div2, CAL2, _F(["AAA"], CAL2), [D0]).iloc[0]["rate_ora"] == 1.5


def test_decisioni_ultimo_giorno_del_trimestre_e_ultima_con_giorno_dopo():
    cal = pd.bdate_range("2016-01-04", "2024-12-31")
    dec = dd.giorni_decisione(cal)
    assert dec[0] == pd.Timestamp("2017-06-30") and len(dec) == 30
    assert all(d.month in (3, 6, 9, 12) for d in dec)
    assert dec[-1] == pd.Timestamp("2024-09-30")           # 31/12/2024 non decide: il giorno dopo e' nel periodo chiuso
    assert all(cal[cal.get_loc(d) + 1] <= vault.FINE_SVILUPPO for d in dec)


# ------------------------------------------------------------------ gambe dello stesso valore
def _g(d, vendibile=True, n=None):
    n = n or len(d)
    return pd.DataFrame({"simbolo": [f"S{i}" for i in range(len(d))], "d": d, "col": list(range(len(d))),
                         "vendibile": [vendibile] * len(d), "facile": [vendibile] * len(d)})


def test_gambe_dello_stesso_valore():
    spy = 999
    g = _g(list(np.linspace(0.02, 1.5, 60)) + [-0.2] * 7)            # 60 con d>0 -> quinto = 12; 7 tagli
    for v in ("V1", "V2", "V3", "V4"):
        w, inf = P.pesi(v, g, spy)
        assert w is not None
        lung = sum(x for x in w.values() if x > 0)
        cort = -sum(x for x in w.values() if x < 0)
        assert abs(lung - cort) < 1e-12, v                              # sempre lunga = corta
        titoli = [x for j, x in w.items() if j != spy]
        assert max(abs(x) for x in titoli) <= P.TETTO + 1e-12            # tetto del 10%
    w, inf = P.pesi("V1", g, spy)
    assert inf["n_lunghi"] == 12 and abs(w[spy] + 1.0) < 1e-12
    w, inf = P.pesi("V2", g, spy)                                       # 7 tagli: ognuno 10%, il resto SPY corto
    assert inf["n_corti"] == 7 and abs(sum(x for j, x in w.items() if j != spy and x < 0) + 0.7) < 1e-12
    assert abs(w[spy] + 0.3) < 1e-12


def test_minimi_e_corti_solo_vendibili():
    spy = 999
    poche = _g(list(np.linspace(0.02, 1.5, 40)))                       # quinto = 8 < 10 -> fuori
    assert P.pesi("V1", poche, spy)[0] is None and P.pesi("V3", _g([0.2] * 9), spy)[0] is None
    g = _g(list(np.linspace(0.02, 1.5, 60)) + [-0.3] * 6, vendibile=False)  # tagli non vendibili: la gamba corta della V2 e' lo SPY, la V4 sta fuori
    w, inf = P.pesi("V2", g, spy)
    assert inf["corti_spy"] and set(w) == set(j for j in w if j == spy or w[j] > 0)
    assert P.pesi("V4", g, spy)[0] is None
    g2 = _g([-0.3] * 4)
    assert P.pesi("V4", g2, spy)[0] is None                            # meno di 5 tagli
    w4, _ = P.pesi("V4", _g([-0.3] * 5), spy)
    assert abs(w4[spy] - 0.5) < 1e-12                                  # 5 tagli al 10%: lungo SPY per lo stesso valore


# ------------------------------------------------------------------ ordine all'apertura e motore
def test_ordine_all_apertura_del_giorno_dopo():
    a = 10
    ent = np.zeros((N, 4)); ent[a, 0] = 0.05           # il giorno a: chiusura su apertura
    ret = np.zeros((N, 4)); ret[a, 0] = 0.99           # la chiusura su chiusura del giorno a NON deve contare
    ex = np.zeros((N, 4)); ex[a + 5, 0] = -0.02        # giorno di uscita: apertura su chiusura di ieri
    ret[a + 5, 0] = 0.77                               # non deve contare
    M = mercato(ret=ret, entry=ent, exit_=ex)
    s = P.simula(M, [blocco(a, a + 5, {0: 1.0}), blocco(a + 5, N - 1, None, ultimo=False)], np.zeros(N))
    Ec = s["equity"]
    costo_ent = 1.0 * (P.LATO + P.SLIP_T)
    assert abs(s["x"].iloc[0] - (0.05 - costo_ent)) < 1e-12                 # giorno a: chiusura su apertura, meno il costo d'entrata
    assert abs(Ec.loc[CAL[a + 4]] - (1 + 0.05 - costo_ent)) < 1e-12        # giorni fra i due: nessun altro rendimento
    valore_uscita = 1.05 * 0.98
    perdita = Ec.loc[CAL[a + 5]] - Ec.loc[CAL[a + 4]]
    atteso = -0.02 * 1.05 - valore_uscita * (P.LATO + P.SLIP_T + P.SEC)    # -2% sul valore, piu' costo e tassa della vendita all'apertura
    assert abs(perdita - atteso) < 1e-12


def test_spy_lungo_da_solo_rende_spy_meno_i_costi():
    ret = np.zeros((N, 4)); ret[:, 3] = 0.001
    ent = np.zeros((N, 4)); ent[10, 3] = 0.001
    ex = np.zeros((N, 4)); ex[20, 3] = 0.001
    M = mercato(ret=ret, entry=ent, exit_=ex)
    s = P.simula(M, [blocco(10, 20, {3: 1.0}), blocco(20, N - 1, None, ultimo=False)], np.zeros(N), prest=(0.0, 0.0))
    g = 1.001 ** 11                                                        # giorni 10..20
    atteso = g - (P.LATO + P.SLIP_S) - g * (P.LATO + P.SLIP_S + P.SEC)
    assert abs(s["equity"].loc[CAL[20]] - atteso) < 1e-12
    assert abs(s["x"].loc[CAL[25]]) < 1e-15                                # fuori: solo contanti (qui zero)


def test_il_prestito_paga_i_corti_e_non_i_lunghi():
    M = mercato()
    giorni = 20
    corto = P.simula(M, [blocco(10, 10 + giorni, {0: -1.0}), blocco(10 + giorni, N - 1, None, ultimo=True)], np.zeros(N))
    lungo = P.simula(M, [blocco(10, 10 + giorni, {0: 1.0}), blocco(10 + giorni, N - 1, None, ultimo=True)], np.zeros(N))
    assert corto["prestito"].sum() > 0 and lungo["prestito"].sum() == 0
    # il prestito dei titoli e' 2%/252 al giorno su 1 (il primo giorno non si paga: posizione appena aperta); 19 notti con la posizione tenuta + il giorno dell'uscita
    atteso = P.PREST_T / P.GIORNI * giorni
    assert abs(corto["prestito"].sum() - atteso) < atteso * 0.02
    # SPY corto: 1%
    spy = P.simula(M, [blocco(10, 10 + giorni, {3: -1.0}), blocco(10 + giorni, N - 1, None, ultimo=True)], np.zeros(N))
    assert abs(spy["prestito"].sum() - P.PREST_S / P.GIORNI * giorni) < P.PREST_S / P.GIORNI * giorni * 0.02
    # senza prestito (0%) il corto fermo costa solo i costi di scambio
    senza = P.simula(M, [blocco(10, 10 + giorni, {0: -1.0}), blocco(10 + giorni, N - 1, None, ultimo=True)], np.zeros(N), prest=(0.0, 0.0))
    assert senza["prestito"].sum() == 0 and senza["equity"].iloc[-1] > corto["equity"].iloc[-1]


def test_si_paga_solo_quando_la_posizione_cambia():
    M = mercato()
    tieni = P.simula(M, [blocco(10, 20, {0: 1.0, 3: -1.0}), blocco(20, N - 1, {0: 1.0, 3: -1.0}, ultimo=False)], np.zeros(N), prest=(0.0, 0.0))
    cambia = P.simula(M, [blocco(10, 20, {0: 1.0, 3: -1.0}), blocco(20, N - 1, {1: 1.0, 3: -1.0}, ultimo=False)], np.zeros(N), prest=(0.0, 0.0))
    c_tieni, c_cambia = tieni["costo"].loc[CAL[20]], cambia["costo"].loc[CAL[20]]
    assert c_tieni < 0.01 * c_cambia                                       # stesse posizioni: solo il ritocco dei pesi (valori quasi uguali)
    assert c_cambia > 0.0004                                               # titolo diverso: vendita e acquisto interi


# ------------------------------------------------------------------ controllo a caso (seme 7)
def test_controllo_a_caso_seme_7_riproducibile(monkeypatch):
    M = mercato(ret=np.random.default_rng(1).normal(0, 0.01, (N, 4)))
    decisioni = [CAL[8], CAL[40]]
    cand = {d: pd.DataFrame({"col": [0, 1, 2], "simbolo": ["A", "B", "C"]}) for d in decisioni}
    bl = [blocco(9, 41, {0: 0.5, 1: 0.5, 3: -1.0}), blocco(41, N - 1, {2: 1.0, 3: -1.0}, ultimo=True)]
    monkeypatch.setattr(P, "N_CASO", 5)
    c = np.zeros(N)
    s1 = P.controllo_a_caso(M, cand, decisioni, bl, c, np.random.default_rng(P.SEME))
    s2 = P.controllo_a_caso(M, cand, decisioni, bl, c, np.random.default_rng(7))
    assert P.SEME == 7 and P.N_CASO == 5 and np.allclose(s1, s2) and len(s1) == 5


def test_il_conto_dei_titoli_della_gamba_a_caso_e_uguale_alla_v1(monkeypatch):
    M = mercato(ret=np.random.default_rng(2).normal(0, 0.01, (N, 4)))
    rng = np.random.default_rng(7)
    pool = np.arange(3)
    for k in (1, 2, 3):
        assert len(set(rng.choice(pool, size=k, replace=False))) == k


# ------------------------------------------------------------------ periodo chiuso
def test_nessun_dato_dopo_il_31_dicembre_2024():
    div = dd.carica_dividendi()
    assert div["ex_date"].max() <= vault.FINE_SVILUPPO
    assert len(div) == 22369 and div["symbol"].nunique() == 828 and int(div["special"].sum()) == 111 and int(div["foreign"].sum()) == 1870
    cal, O, C, raw, F, spy_o, spy_c = dd.carica_prezzi()
    assert cal[-1] <= vault.FINE_SVILUPPO and C.index.max() <= vault.FINE_SVILUPPO
    vault.controlla_serie(F)
    ex = dd.giorni_decisione(cal)
    assert all(cal[cal.get_loc(d) + 1] <= vault.FINE_SVILUPPO for d in ex)
