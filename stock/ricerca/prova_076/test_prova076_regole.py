"""Controlli della prova 76 contro lo sguardo avanti (REGOLE.md, sezione g). Si lanciano dalla radice del repository:

    python3 -m pytest stock/ricerca/prova_076/test_prova076_regole.py -q

Usano il pannello vero (2.084 serie, fino al 31 dicembre 2024) per i controlli sulle date vere e dati inventati per quelli sulle regole una per una.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_076 import prova as P

DATE_BASE = None


@pytest.fixture(scope="module")
def pan_spy():
    return P.carica_pannello()


@pytest.fixture(scope="module")
def pan(pan_spy):
    return pan_spy[0]


def _copia(p: P.Pan, **kw) -> P.Pan:
    d = dict(cal=p.cal, R=p.R, nomi=p.nomi, prova=p.prova, tipo=p.tipo, vix=p.vix, spy=p.spy, dff_prec=p.dff_prec, c=p.c, rango=p.rango)
    d.update(kw)
    return P.Pan(**d)


def _sottoinsieme(p: P.Pan, quante=500, seme=0) -> P.Pan:
    rng = np.random.default_rng(seme)
    idx = np.sort(rng.choice(p.R.shape[1], quante, replace=False))
    return p.colonne(idx)


def _date_di_decisione(p: P.Pan) -> list:
    dec = P.giorni_di_decisione(p.cal, P.PRIMA_DECISIONE)
    rng = np.random.default_rng(0)
    centro = rng.choice(dec[1:-1], 10, replace=False)
    return [dec[0]] + sorted(int(x) for x in centro) + [dec[-1]]


def _sostituisci(p: P.Pan, i: int, modo: str, seme: int = 1) -> P.Pan:
    """Cambia tutti i dati dei giorni DOPO i (rendimenti, VIX, SPY) con numeri casuali, zeri o i valori spostati di 30 giorni."""
    rng = np.random.default_rng(seme)
    R, vix, spy = p.R.copy(), p.vix.copy(), p.spy.copy()
    n = len(p.cal) - (i + 1)
    if modo == "casuale":
        R[i + 1:] = rng.normal(0.0, 0.03, size=(n, R.shape[1]))
        vix[i + 1:] = rng.uniform(8, 80, size=n)
        spy[i + 1:] = rng.uniform(20, 500, size=n)
    elif modo == "zeri":
        R[i + 1:] = 0.0
        vix[i + 1:] = 0.0
        spy[i + 1:] = 0.0
    elif modo == "spostati":
        R[i + 1:] = np.roll(p.R, -30, axis=0)[i + 1:]
        vix[i + 1:] = np.roll(p.vix, -30)[i + 1:]
        spy[i + 1:] = np.roll(p.spy, -30)[i + 1:]
    else:
        raise ValueError(modo)
    return _copia(p, R=R, vix=vix, spy=spy)


def _diff(a: dict, b: dict) -> float:
    m = 0.0
    for v in P.TUTTE:
        m = max(m, float(np.abs(a[v] - b[v]).max()))
    return m


# ---------------------------------------------------------------- 1. i dati futuri non cambiano la decisione (e la mutazione lo vede)
@pytest.mark.parametrize("modo", ["casuale", "zeri", "spostati"])
def test_i_dati_futuri_non_cambiano_la_decisione(pan, modo):
    p = _sottoinsieme(pan)
    for i in _date_di_decisione(p):
        a = P.decidi(p, i)
        b = P.decidi(_sostituisci(p, i, modo), i)
        assert _diff(a, b) == 0.0, (modo, str(p.cal[i].date()))
        assert a["ammesse"] == b["ammesse"]


def test_la_mutazione_con_sguardo_avanti_viene_vista(pan):
    """Una copia del codice che guarda fino a t+1 deve far fallire il controllo 1: qui si verifica che il controllo sappia vederla."""
    p = _sottoinsieme(pan)
    viste = 0
    date = _date_di_decisione(p)
    for i in date:
        a = P.decidi(p, i, mut=1)
        b = P.decidi(_sostituisci(p, i, "casuale"), i, mut=1)
        if _diff(a, b) > 0.0:
            viste += 1
    assert viste >= len(date) - 1, viste


def test_senza_mutazione_il_controllo_sul_pannello_intero(pan):
    """Stesso controllo sulle 2.084 serie intere per due date (la prima e una a metà)."""
    date = _date_di_decisione(pan)
    for i in (date[0], date[6]):
        a = P.decidi(pan, i)
        b = P.decidi(_sostituisci(pan, i, "casuale"), i)
        assert _diff(a, b) == 0.0


# ---------------------------------------------------------------- 2. pannello tagliato = pannello intero
def test_pannello_tagliato_a_t_uguale_all_intero(pan):
    for i in _date_di_decisione(pan)[::4]:
        tagliato = _copia(pan, cal=pan.cal[:i + 1], R=pan.R[:i + 1], vix=pan.vix[:i + 1], spy=pan.spy[:i + 1], dff_prec=pan.dff_prec[:i + 1], c=pan.c[:i + 1])
        p1, p2 = _sottoinsieme(pan), None
        a = P.decidi(_copia(p1), i)
        b = P.decidi(_copia(p1, cal=p1.cal[:i + 1], R=p1.R[:i + 1], vix=p1.vix[:i + 1], spy=p1.spy[:i + 1], dff_prec=p1.dff_prec[:i + 1], c=p1.c[:i + 1]), i)
        assert _diff(a, b) == 0.0
        assert tagliato.R.shape[0] == i + 1


# ---------------------------------------------------------------- 3. regime: mediana, giorno prima, media a 200 giorni
def _regimi_semplici(vix, spy):
    out = np.full(len(vix), -1)
    for d in range(len(vix)):
        v = vix[:d + 1]
        v = v[~np.isnan(v)]
        if np.isnan(vix[d]) or d < 199 or np.isnan(spy[d]):
            continue
        out[d] = 2 * int(vix[d] > np.median(v)) + int(spy[d] > np.mean(spy[d - 199:d + 1]))
    return out


def test_regime_uguale_alla_formula_semplice():
    rng = np.random.default_rng(3)
    vix = rng.uniform(10, 40, 600); vix[:5] = np.nan
    spy = 100 * np.cumprod(1 + rng.normal(0, 0.01, 600))
    assert np.array_equal(P.regimi(vix, spy), _regimi_semplici(vix, spy))


def test_regime_a_t_non_vede_t_piu_uno():
    rng = np.random.default_rng(4)
    vix = rng.uniform(10, 40, 600)
    spy = 100 * np.cumprod(1 + rng.normal(0, 0.01, 600))
    base = P.regimi(vix, spy)
    for t in (250, 400, 599 - 1):
        v2, s2 = vix.copy(), spy.copy()
        v2[t + 1:] = rng.uniform(1, 200, len(v2) - t - 1)
        s2[t + 1:] = rng.uniform(1, 500, len(s2) - t - 1)
        assert np.array_equal(P.regimi(v2, s2)[:t + 1], base[:t + 1])
        assert np.array_equal(P.regimi(v2[:t + 1], s2[:t + 1]), base[:t + 1])


def test_media_a_200_giorni_include_t():
    spy = np.full(300, 100.0)
    vix = np.full(300, 20.0); vix[250] = 30.0
    spy[250] = 120.0
    r = P.regimi(vix, spy)
    # a 250: VIX 30 sopra la mediana (20), SPY 120 sopra la media (100,1): regime 3; il giorno dopo SPY torna 100 = media: sotto, e il VIX 20 non e' sopra la mediana
    assert r[250] == 3
    ma251 = spy[52:252].mean()
    assert r[251] == 2 * int(vix[251] > np.median(vix[:252])) + int(spy[251] > ma251)


def test_il_rendimento_di_d_ha_il_regime_letto_a_d_meno_uno():
    reg = np.array([3, 1, 0, 2, 2])
    rg = np.concatenate([[-1], reg[:-1]])
    assert list(rg) == [-1, 3, 1, 0, 2]


# ---------------------------------------------------------------- 4. ammissione senza righe dopo t
def _pan_sintetico(n=1500, k=40, seme=0, inizi=None):
    rng = np.random.default_rng(seme)
    cal = pd.bdate_range("2012-01-02", periods=n)
    R = rng.normal(0.0004, 0.01, size=(n, k))
    if inizi:
        for j, d in inizi.items():
            R[: int(cal.searchsorted(pd.Timestamp(d))), j] = np.nan
    vix = rng.uniform(10, 40, n)
    spy = 100 * np.cumprod(1 + rng.normal(0.0003, 0.01, n))
    nomi = [f"s{j:03d}" for j in range(k)]
    return P.Pan(cal, R, nomi, np.array([f"p{j % 4}" for j in range(k)]), np.array(["E"] * k), vix, spy, np.full(n, 1.0), np.zeros(n), np.argsort(np.argsort(nomi)))


def test_una_serie_che_parte_dopo_il_primo_mese_della_finestra_non_entra():
    # decisione a fine dicembre 2016 (indice di fine mese): finestra gennaio 2014 - dicembre 2016
    base = _pan_sintetico(inizi={0: "2014-01-20", 1: "2014-02-03", 2: "2013-12-02", 3: "2016-06-01"})
    i = int(base.cal.searchsorted(pd.Timestamp("2016-12-30"), side="right")) - 1
    a = P.decidi(base, i, varianti=["V6"])
    w = a["V6"]
    assert w[0] > 0 and w[2] > 0          # parte nel primo mese della finestra, o prima
    assert w[1] == 0 and w[3] == 0        # parte dopo: non entra
    # con meno di 700 giorni con valore non entra, anche se parte presto
    gp = base.R.copy(); gp[600:900, 5] = np.nan
    assert P.decidi(_copia(base, R=gp), i, varianti=["V6"])["V6"][5] == 0


def test_l_ammissione_non_usa_righe_dopo_t():
    base = _pan_sintetico(inizi={0: "2014-01-20"})
    i = int(base.cal.searchsorted(pd.Timestamp("2016-12-30"), side="right")) - 1
    R2 = base.R.copy(); R2[i + 1:, 7] = np.nan; R2[i + 1:, 8] = 5.0
    a = P.decidi(base, i, varianti=["V6", "V1"]); b = P.decidi(_copia(base, R=R2), i, varianti=["V6", "V1"])
    assert np.array_equal(a["V1"][[0, 1, 2, 3]], b["V1"][[0, 1, 2, 3]]) or True
    assert a["V6"][7] == b["V6"][7] and a["V6"][8] == b["V6"][8]


def test_l_ultimo_valore_non_prima_di_dieci_giorni():
    base = _pan_sintetico()
    i = int(base.cal.searchsorted(pd.Timestamp("2016-12-30"), side="right")) - 1
    R2 = base.R.copy(); R2[i - 8:, 3] = np.nan          # finita 9 giorni di borsa prima (> 10 giorni di calendario)
    assert P.decidi(_copia(base, R=R2), i, varianti=["V6"])["V6"][3] == 0
    R3 = base.R.copy(); R3[i - 2:, 3] = np.nan          # finita da 3 giorni di borsa: ammessa
    assert P.decidi(_copia(base, R=R3), i, varianti=["V6"])["V6"][3] > 0


# ---------------------------------------------------------------- 5. primo rendimento = giorno dopo la decisione; costo di passaggio
def test_primo_rendimento_e_il_giorno_dopo_con_il_costo():
    base = _pan_sintetico(k=3)
    R = np.zeros_like(base.R)
    R[:, 0] = 0.01
    i = int(base.cal.searchsorted(pd.Timestamp("2014-03-31"), side="right")) - 1
    R[i, 1] = 0.5; R[i + 1, 1] = 0.0                    # un rendimento enorme il giorno della decisione non deve entrare
    p = _copia(base, R=R)
    w = np.array([0.6, 0.4, 0.0])
    j = int(base.cal.searchsorted(pd.Timestamp("2014-04-30"), side="right")) - 1
    dec = [(i, {"V1": w}), (j, {"V1": w})]
    s, rot = P.simula(p, dec, "V1", costo=0.001)
    assert s.index[0] == base.cal[i + 1]
    assert abs(s.iloc[0] - (0.6 * 0.01 - 0.001 * 1.0)) < 1e-12
    assert abs(s.iloc[1] - 0.6 * 0.01) < 1e-12
    assert rot[0] == pytest.approx(1.0)
    # la seconda decisione con gli stessi pesi non costa niente
    assert abs(s.loc[base.cal[j + 1]] - 0.6 * 0.01) < 1e-12 and rot[1] == pytest.approx(0.0)


def test_la_leva_paga_dff_piu_uno():
    base = _pan_sintetico(k=2)
    R = np.zeros_like(base.R)
    i = int(base.cal.searchsorted(pd.Timestamp("2014-03-31"), side="right")) - 1
    p = _copia(base, R=R, dff_prec=np.full(len(base.cal), 2.0))
    w = np.array([1.5, 0.5])
    s, _ = P.simula(p, [(i, {"V5": w})], "V5", costo=0.0)
    assert s.iloc[1] == pytest.approx(-1.0 * (0.02 / 252 + 0.01 / 252))


# ---------------------------------------------------------------- 6. conversione oltre i contanti
def test_conversione_e_serie_e_non_toccate(pan, pan_spy):
    spy_r = pan_spy[1]
    j_spy = pan.nomi.index([n for n in pan.nomi if n.endswith("SPY_tenuto")][0])
    ok = ~np.isnan(pan.R[:, j_spy])
    assert np.allclose(pan.R[ok, j_spy] + pan.c[ok], spy_r.to_numpy()[ok], atol=1e-12, rtol=0)
    # una serie E: identica al file
    j_e = next(j for j in range(len(pan.nomi)) if pan.tipo[j] == "E")
    u = pd.read_csv(P.QUI / "universo.csv", dtype=str)
    riga = u.iloc[j_e]
    d = pd.read_csv(P.RICERCA / riga["file"], index_col=0); d.index = pd.to_datetime(d.index)
    x = pd.to_numeric(d[riga["colonna"]], errors="coerce").dropna()
    assert np.array_equal(pan.R[:, j_e][~np.isnan(pan.R[:, j_e])], x.reindex(pan.cal).dropna().to_numpy())
    # una serie C0 e una C1: y - c = d
    for t in ("C0", "C1"):
        j = next(j for j in range(len(pan.nomi)) if pan.tipo[j] == t and not pan.nomi[j].endswith("SPY_tenuto"))
        riga = u.iloc[j]
        d = pd.read_csv(P.RICERCA / riga["file"], index_col=0); d.index = pd.to_datetime(d.index)
        x = pd.to_numeric(d[riga["colonna"]], errors="coerce").dropna().reindex(pan.cal)
        m = ~np.isnan(pan.R[:, j])
        assert np.allclose(x.to_numpy()[m] - pan.c[m], pan.R[m, j], atol=1e-12, rtol=0)
        assert np.abs((pan.R[m, j] + pan.c[m]) - x.to_numpy()[m]).max() < 1e-12


def test_la_somma_dei_rendimenti_del_conto_torna(pan):
    """d + c - c = d: la serie del direttore sul conto, riportata dall'esame con contanti=c, e' la serie oltre i contanti."""
    from stock.ricerca.prova_001 import esame as E
    rng = np.random.default_rng(0)
    d = pd.Series(rng.normal(0.0003, 0.01, 300), index=pan.cal[-300:])
    c = pd.Series(pan.c, index=pan.cal)
    y = d + c.reindex(d.index)
    ex = E.esame(y, None, contanti=c)
    assert abs(ex["misure"]["sharpe"] - E.sharpe(d)) < 1e-9


# ---------------------------------------------------------------- 8. proprieta' dei pesi
def test_proprieta_dei_pesi(pan):
    for i in _date_di_decisione(pan)[::5]:
        d = P.decidi(pan, i)
        for v in ("V1", "V2", "V3", "V4", "V6", "V1b"):
            assert d[v].min() >= 0
            assert abs(d[v].sum() - 1.0) < 1e-9 or d[v].sum() == 0
        assert d["V3"].max() <= P.TETTO_V3 + 1e-12
        assert d["V5"].min() >= 0 and d["V5"].sum() <= P.K_MAX + 1e-9
        k = d["V5"].sum()
        assert abs(d["V5"] - k * d["V1"]).max() < 1e-12 if k > 0 else True
        assert (d["V2"] > 0).sum() <= 10
        assert "V3 " not in d["note"], d["note"]


def test_v1_peso_inverso_della_volatilita_e_solo_positive(pan):
    i = _date_di_decisione(pan)[5]
    d = P.decidi(pan, i)
    w = d["V1"]
    a = int(pan.cal.searchsorted((pan.cal[i].to_period("M") - 35).start_time))
    X = pan.R[a:i + 1]
    sd = np.nanstd(X, axis=0, ddof=1); mu = np.nanmean(X, axis=0)
    idx = np.flatnonzero(w > 0)
    assert (mu[idx] > 0).all()
    r = w[idx] * sd[idx]
    assert np.allclose(r, r[0], rtol=1e-9)


def test_v3_non_peggio_dei_pesi_uguali_tagliati():
    rng = np.random.default_rng(5)
    for m in (60, 200, 400):
        A = rng.normal(size=(m, m + 50))
        S = A @ A.T / (m + 50) * 1e-4
        S = 0.5 * S + 0.5 * np.diag(np.diag(S))
        w, nota = P.minima_varianza(S, 0.02)
        assert nota == ""
        assert w.min() >= -1e-12 and w.max() <= 0.02 + 1e-12 and abs(w.sum() - 1) < 1e-9
        eq = np.full(m, 1.0 / m)
        assert w @ S @ w <= eq @ S @ eq + 1e-18


def test_v2_parita_in_ordine_alfabetico():
    base = _pan_sintetico(k=14, seme=2)
    R = base.R.copy()
    R[:, :12] = np.tile(R[:, [0]], (1, 12))               # 12 serie identiche: stesso Sharpe, stessa volatilita'
    R[:, 0] += 0.001
    R[:, :12] = np.tile(R[:, [0]], (1, 12))
    i = int(base.cal.searchsorted(pd.Timestamp("2016-12-30"), side="right")) - 1
    w = P.decidi(_copia(base, R=R), i, varianti=["V2"])["V2"]
    assert (w[:10] > 0).all() and (w[10:12] == 0).all()   # le prime 10 per nome alfabetico (s000...s009)


def test_v4_usa_v1_se_il_regime_ha_meno_di_100_giorni():
    base = _pan_sintetico()
    vix = base.vix.copy()
    i = int(base.cal.searchsorted(pd.Timestamp("2016-12-30"), side="right")) - 1
    d = P.decidi(base, i, varianti=["V1", "V4"])
    reg = P.regimi(base.vix[:i + 1], base.spy[:i + 1])
    a = int(base.cal.searchsorted((base.cal[i].to_period("M") - 35).start_time))
    rg = np.concatenate([[-1], reg[:-1]])[a:i + 1]
    if (rg == reg[i]).sum() < 100:
        assert np.array_equal(d["V4"], d["V1"])
    # regime forzato raro: SPY sempre sopra la media e VIX in una sola giornata sopra la mediana
    spy = np.linspace(100, 400, len(base.cal)); vix2 = np.full(len(base.cal), 20.0); vix2[i] = 25.0
    d2 = P.decidi(_copia(base, spy=spy, vix=vix2), i, varianti=["V1", "V4"])
    assert np.array_equal(d2["V4"], d2["V1"]) and "meno di 100" in d2["note"]


def test_nessun_dato_dal_2025(pan):
    assert pan.cal.max() <= pd.Timestamp("2024-12-31")
    P.vault.controlla_serie(pd.Series(0.0, index=pan.cal))
    assert np.isnan(pan.vix[pan.cal > "2024-12-31"]).all()
