"""Test piccoli della fabbrica (prova 18). Lanciare: python3 -m pytest stock/ricerca/prova_018/test_fabbrica.py -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_018 import fabbrica as fb
from stock.ricerca.prova_018 import segnali as sg


def pannello(C, top100=None, date=None):
    C = np.asarray(C, float)
    T, N = C.shape
    date = pd.bdate_range("2020-01-06", periods=T) if date is None else date
    return fb.Pannello(date=date, simboli=np.array([f"S{i}" for i in range(N)]), O=C * 0.999, C=C, V=np.full_like(C, 1e6),
                       ammessi=np.ones((T, N), bool), top100=np.ones((T, N), bool) if top100 is None else top100,
                       spy=np.nanmean(C, 1))


def casuale(T=400, N=120, seme=1):
    rng = np.random.default_rng(seme)
    C = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, (T, N)), 0))
    return pannello(C)


# 1. niente sguardo nel futuro ------------------------------------------------------------------------------------------
def tronca(p, T0):
    return fb.Pannello(date=p.date[:T0], simboli=p.simboli, O=p.O[:T0], C=p.C[:T0], V=p.V[:T0], ammessi=p.ammessi[:T0],
                       top100=p.top100[:T0], spy=p.spy[:T0])


def uguali(a, b):
    return np.allclose(np.nan_to_num(a, nan=-9e9), np.nan_to_num(b, nan=-9e9), rtol=1e-9, atol=1e-12)


def domani(p):
    """Segnale finto che usa il domani: rendimento del giorno t+1."""
    r = p.r()
    out = np.full_like(r, np.nan)
    out[:-1] = r[1:]
    return out


def test_ogni_segnale_vero_non_guarda_il_futuro():
    p = casuale(T=330)
    T0 = 300
    for nome, (_, f) in sg.tutti().items():
        pieno, corto = f(p), f(tronca(p, T0))
        assert uguali(pieno[:T0], corto), f"il segnale «{nome}» cambia se si tolgono i giorni dopo t"


def test_il_segnale_finto_che_usa_il_domani_viene_scoperto():
    p = casuale(T=330)
    assert not uguali(domani(p)[:300], domani(tronca(p, 300)))


def test_il_motore_non_paga_il_segnale_sulla_barra_stessa():
    p = casuale(T=400, N=120, seme=3)
    sh = lambda s: s.mean() / s.std()
    # col domani (barato) il motore guadagna tantissimo dal giorno dopo; con il rendimento di oggi (segnale vero, rimbalzo) quasi nulla
    P, prima = fb.posizioni(domani(p), p)
    barato = fb.simula(P, 1, p, prima)["senza_costi"]
    P2, prima2 = fb.posizioni(sg.rimbalzo(1)(p), p)
    onesto = fb.simula(P2, 1, p, prima2)["senza_costi"]
    assert sh(barato) > 5 and abs(sh(onesto)) < 0.3
    # nessuna posizione guadagna nel giorno in cui nasce: sposta il segnale di un giorno e il guadagno barato sparisce
    P3, prima3 = fb.posizioni(np.vstack([np.full((1, 120), np.nan), domani(p)[:-1]]), p)
    assert abs(sh(fb.simula(P3, 1, p, prima3)["senza_costi"])) < 0.3


# 2. portafogli sovrapposti ---------------------------------------------------------------------------------------------
def test_portafogli_sovrapposti_a_mano():
    # 2 titoli: A lungo (peso 0,5), B corto (peso 0,5). Tenuta 2 giorni, cohorti formate nei giorni 0 e 1, poi nulla.
    C = np.array([[10, 20], [11, 20], [11, 18], [12.1, 18], [12.1, 18]], float)
    p = pannello(C)
    P = np.zeros((5, 2))
    for t in (0, 1):
        P[t] = [0.5 / C[t, 0], -0.5 / C[t, 1]]
    S = fb.tenuta(P, 2)
    assert np.allclose(S[0], P[0] / 2)                      # giorno 0: solo la cohorte 0, meta' del capitale
    assert np.allclose(S[1], (P[0] + P[1]) / 2)             # giorno 1: due cohorti, 1/2 ciascuna
    assert np.allclose(S[2], P[1] / 2)                      # giorno 2: la cohorte 0 e' uscita alla chiusura di 0+2
    assert np.allclose(S[3], 0)
    r = fb.simula(P, 2, p, 0)
    # guadagni lordi giorno per giorno (capitale 1): giorno 1: S[0] * dC ; giorno 2: S[1] * dC ; giorno 3: S[2] * dC
    g1 = (0.5 / 10 / 2) * (11 - 10) + (-0.5 / 20 / 2) * (20 - 20)
    g2 = ((0.5 / 10 + 0.5 / 11) / 2) * 0 + ((-0.5 / 20 - 0.5 / 20) / 2) * (18 - 20)
    g3 = (0.5 / 11 / 2) * (12.1 - 11) + (-0.5 / 20 / 2) * 0
    assert len(r["lordo"]) == 3 and r["lordo"].iloc[0] == pytest.approx(g2)   # la serie parte da prima + H = giorno 2 (portafoglio pieno)
    full = fb.simula(P, 2, p, None)["lordo"]
    assert full.iloc[1] == pytest.approx(g1) and full.iloc[2] == pytest.approx(g2) and full.iloc[3] == pytest.approx(g3)
    assert full.iloc[0] == pytest.approx(0.0)


def test_esposizione_con_tenuta_lunga():
    # H=1: lordo 100% esatto; con tenute lunghe lo stesso titolo lungo in una cohorte e corto in un'altra si compensa: il lordo netto scende
    p = casuale(T=300, N=100)
    P, prima = fb.posizioni(sg.rimbalzo(5)(p), p)
    e1 = fb.simula(P, 1, p, prima)["esposizione"]
    assert e1.mean() == pytest.approx(1.0)
    for H in (5, 21):
        e = fb.simula(P, H, p, prima)["esposizione"]
        assert 0.4 < e.mean() <= 1.05


# 3. costi sul valore cambiato ------------------------------------------------------------------------------------------
def test_costi_sul_valore_cambiato():
    # un solo titolo lungo (0,5) e uno corto (0,5), prezzi fermi; stessa cohorte per 3 giorni di fila con tenuta 1:
    # i titoli che escono e rientrano si compensano: si paga solo la prima entrata e l'ultima uscita.
    C = np.full((6, 2), 10.0)
    p = pannello(C)
    P = np.zeros((6, 2))
    for t in (0, 1, 2):
        P[t] = [0.5 / 10, -0.5 / 10]
    r = fb.simula(P, 1, p, None)
    c = r["costi"].to_numpy()
    lato = fb.COSTO_TOP100
    # giorno 0: entrata di 0,5 lungo + 0,5 corto = 1,0 di valore; giorni 1 e 2: nessun cambio; giorno 3: uscita di 1,0
    assert c[0] == pytest.approx(1.0 * lato + fb.TASSA_SEC * 0.5)            # la vendita allo scoperto paga la tassa SEC
    prestito = fb.PRESTITO * 0.5 / 365                                       # un giorno di calendario sui corti di ieri (feriali: 1)
    assert c[1] == pytest.approx(prestito)
    assert c[2] == pytest.approx(prestito)
    # uscita: compra il corto e vende il lungo; la tassa SEC solo sul lungo venduto (0,5 di valore)
    assert c[3] == pytest.approx(1.0 * lato + fb.TASSA_SEC * 0.5 + prestito)
    assert c[4] == pytest.approx(0.0)


def test_costo_alto_sui_titoli_non_fra_i_100():
    C = np.full((4, 2), 10.0)
    top = np.array([[True, False]] * 4)
    p = pannello(C, top100=top)
    P = np.zeros((4, 2)); P[0] = [0.5 / 10, -0.5 / 10]
    c0 = fb.simula(P, 1, p, None)["costi"].to_numpy()[0]
    assert c0 == pytest.approx(0.5 * fb.COSTO_TOP100 + 0.5 * fb.COSTO_ALTRE + fb.TASSA_SEC * 0.5)


def test_uscita_dalla_borsa_ultima_chiusura():
    C = np.array([[10, 10], [10, 10], [11, np.nan], [11, np.nan], [11, np.nan]], float)
    p = pannello(C)
    P = np.zeros((5, 2)); P[0] = [0.0, 0.5 / 10]                           # lungo sul titolo che poi esce dalla borsa
    r = fb.simula(P, 3, p, None)
    assert r["lordo"].sum() == pytest.approx(0.0)                          # nessun guadagno ne' perdita inventata dopo l'uscita
    assert np.isfinite(r["netta"]).all()


def test_classifica_dieci_per_cento():
    p = casuale(T=100, N=100)
    sig = np.tile(np.arange(100.0), (100, 1))                              # il titolo i ha segnale i
    lunghi, corti, k, n = fb.classifica(sig, p)
    assert (k[10:] == 10).all()                                            # 10% di 100
    assert lunghi[50].sum() == 10 and corti[50].sum() == 10
    assert lunghi[50][90:].all() and corti[50][:10].all() and not (lunghi[50] & corti[50]).any()


def test_sotto_cinquanta_ammessi_non_si_opera():
    p = casuale(T=60, N=40)
    P, prima = fb.posizioni(np.random.default_rng(0).normal(size=p.C.shape), p)
    assert prima is None and not P.any()
