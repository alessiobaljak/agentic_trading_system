"""Test della prova 112 (dati sintetici, tranne due controlli sull'universo e sul periodo)."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.prova_112 import prova as P


def vix_finto(n=1300, seme=1):
    r = np.random.default_rng(seme)
    idx = pd.bdate_range("2010-01-01", periods=n)
    return pd.Series(15 + r.random(n) * 10, index=idx)


def test_soglia_vix_solo_i_1000_giorni_prima_di_t():
    v = vix_finto()
    s1 = P.stato_vix(v, v.index, 80)
    t = 1100
    v2 = v.copy()
    v2.iloc[t + 1:] = 99.0                                  # il futuro cambia
    assert P.stato_vix(v2, v2.index, 80)[t] == s1[t]
    v3 = v.copy(); v3.iloc[t] = 1000.0                      # il giorno t stesso e' escluso dalla soglia
    assert P.stato_vix(v3, v3.index, 80)[t]
    soglia = np.percentile(v.iloc[t - 1000:t], 80)
    assert s1[t] == (v.iloc[t] > soglia)
    v4 = v.copy(); v4.iloc[t - 1001] = 1000.0               # un giorno piu' vecchio dei 1.000 non conta
    assert P.stato_vix(v4, v4.index, 80)[t] == s1[t]
    assert not s1[:1000].any()                              # senza 1.000 giorni di storia non si accende


def mondo_finto(n=20, prezzo_b=None):
    cal = pd.bdate_range("2020-01-02", periods=n)
    ns = 3                                                   # A (lunga), B (corta), SPY
    C = np.full((n, ns), 10.0)
    C[:, 2] = 100.0
    C[:, 0] = 8.0 - np.arange(n) * 0.0                       # A piu' bassa -> lunga
    if prezzo_b is not None:
        for d, p in prezzo_b.items():
            C[d:, 1] = p
    O = C.copy()
    inuniv = np.ones((n, ns), bool); inuniv[:, 2] = False
    top = np.ones((n, ns), bool)
    corto = np.array([True, True, False])
    return P.Mondo(cal, O, C, inuniv, top, corto)


def test_segnale_a_t_ordine_a_t_piu_1():
    rng = np.random.default_rng(5)
    n, ns = 30, 41
    cal = pd.bdate_range("2020-01-02", periods=n)
    Cn = 20 * np.cumprod(1 + rng.normal(0, 0.02, (n, ns)), axis=0)
    On = Cn * (1 + rng.normal(0, 0.003, (n, ns)))
    inuniv = np.ones((n, ns), bool); inuniv[:, -1] = False
    M = P.Mondo(cal, On, Cn, inuniv, np.ones_like(inuniv), np.r_[np.ones(ns - 1, bool), False])
    lit = np.zeros(n, bool); lit[10] = True
    p = P.piscine(M, 5, lit)
    assert list(p) == [10]
    # i dati dopo la chiusura di t=10 (anche l'apertura del giorno 11 per il segnale) non cambiano la scelta
    Cn2 = Cn.copy(); Cn2[11:] = rng.normal(50, 9, Cn2[11:].shape)
    M2 = P.Mondo(cal, On, Cn2, inuniv, np.ones_like(inuniv), np.r_[np.ones(ns - 1, bool), False])
    a, b = P.scegli(p, 0.1), P.scegli(P.piscine(M2, 5, lit), 0.1)
    assert (a[10][0] == b[10][0]).all() and (a[10][1] == b[10][1]).all()
    # l'ordine e' all'apertura di t+1 = 11: prima non c'e' nessun guadagno, il giorno 11 si guadagna da apertura a chiusura
    s = P.simula(M, a, 5, 0.2, np.zeros(n, bool), costi=False)
    assert (s["x"][:11] == 0.0).all() and s["x"][11] != 0.0
    # tenuta 5 giorni: uscita all'apertura del giorno 16 (t+6)
    assert s["x"][17:].tolist() == [0.0] * (n - 17)


def test_conto_mai_sotto_zero_e_chiusura_forzata():
    # B (corta) sale da 10 a 25 al giorno 8: la perdita (0,75 del conto) porta il conto sotto il margine minimo -> chiusura forzata
    M = mondo_finto(prezzo_b={8: 25.0})
    lit = np.zeros(M.n, bool); lit[5] = True; lit[10] = True
    sel = P.scegli(P.piscine(M, 5, lit), 0.5)
    sel = {5: (np.array([0]), np.array([1])), 10: sel.get(10, (np.array([0]), np.array([1])))}
    s = P.simula(M, {5: sel[5]}, 5, 0.5, np.zeros(M.n, bool))
    assert 8 in s["forzate"]
    assert s["x"].min() > -1.0 and s["equity_finale"] >= 0.0
    assert s["leva"].max() > 0
    # niente riapertura finche' non c'e' un nuovo segnale: tutto fermo dopo la chiusura forzata (conto a contanti)
    assert np.allclose(s["x"][9:], 0.0)
    # con un nuovo segnale (giorno 10 > 8) si riapre
    s2 = P.simula(M, {5: sel[5], 10: sel[10]}, 5, 0.5, np.zeros(M.n, bool))
    assert s2["ops"] == 4
    # un segnale del giorno stesso della chiusura forzata (o prima) non riapre
    s3 = P.simula(M, {5: sel[5], 8: sel[5]}, 5, 0.5, np.zeros(M.n, bool))
    assert s3["ops"] == 2


def test_senza_forzare_il_conto_non_va_sotto_zero_con_rialzo_estremo():
    M = mondo_finto(prezzo_b={8: 1000.0})                    # rialzo di 100 volte: perdita oltre il conto
    sel = {5: (np.array([0]), np.array([1]))}
    s = P.simula(M, sel, 5, 0.5, np.zeros(M.n, bool))
    assert s["equity_finale"] >= 0.0 and s["x"].min() >= -1.0


def test_fondi_quotati_assenti_dall_universo():
    u = dc.universo_mensile(500, 5.0)
    nomi = dc.elenco_titoli().set_index("simbolo")["nome"].astype(str)
    fondi = nomi[nomi.str.contains(r"\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion|\b[23]X\b", case=False, regex=True)].index
    assert not set(u["simbolo"]) & (set(fondi) | set(dc.FONDI))


def test_nessun_dato_dal_2025():
    M = P.Mondo.carica()
    assert M.cal.max() <= pd.Timestamp("2024-12-31")
    vault.controlla_serie(M.cal)
    assert M.vix.index.max() <= pd.Timestamp("2024-12-31")


def test_seme_112():
    assert P.SEME == 112 and P.N_CASO == 200
    M = mondo_finto()
    lit = np.ones(M.n, bool)
    p = P.piscine(M, 5, lit)
    a = P.scegli(p, 0.5, rng=np.random.default_rng(P.SEME))
    b = P.scegli(p, 0.5, rng=np.random.default_rng(P.SEME))
    assert all((a[t][0] == b[t][0]).all() for t in a)


def test_v5_uguale_a_v1_con_stato_sempre_acceso():
    rng = np.random.default_rng(3)
    n, ns = 40, 25
    cal = pd.bdate_range("2020-01-02", periods=n)
    Cn = 20 * np.cumprod(1 + rng.normal(0, 0.02, (n, ns)), axis=0)
    On = Cn * (1 + rng.normal(0, 0.003, (n, ns)))
    inuniv = np.ones((n, ns), bool); inuniv[:, -1] = False
    M = P.Mondo(cal, On, Cn, inuniv, np.ones_like(inuniv), np.r_[np.ones(ns - 1, bool), False])
    dop = np.zeros(n, bool)
    sempre = np.ones(n, bool)
    v5 = P.simula(M, P.scegli(P.piscine(M, 5, sempre), 0.2), 5, 0.2, dop)
    # V1 con lo stato forzato a sempre acceso: stessa funzione, stesso risultato
    v1 = P.simula(M, P.scegli(P.piscine(M, 5, np.ones(n, bool)), 0.2), 5, 0.2, dop)
    assert np.array_equal(v5["x"], v1["x"])
    assert P.VARIANTI["V5"]["sempre"] and {k: v for k, v in P.VARIANTI["V5"].items() if k not in ("descr", "sempre")} == \
        {k: v for k, v in P.VARIANTI["V1"].items() if k not in ("descr", "sempre")}
