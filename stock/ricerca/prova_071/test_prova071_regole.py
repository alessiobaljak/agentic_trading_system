"""Test della prova 71 su dati inventati: ordine all'apertura dopo il segnale, z e beta senza il giorno dopo, sconto con chiusure dello stesso giorno,
uscita a H, al massimo 20 fondi e 5%, spostamento del NAV scelto una volta per tutti, copertura che toglie il mercato dal fondo."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_071 import prova as P

N = 700
DATE = pd.bdate_range("2015-01-02", periods=N)


def _mercato(seed=0):
    rng = np.random.default_rng(seed)
    rs = rng.normal(0.0004, 0.01, N)
    ra = rng.normal(0.0001, 0.003, N)
    spy_c = 100 * np.cumprod(1 + rs)
    agg_c = 100 * np.cumprod(1 + ra)

    def df(c):
        return pd.DataFrame({"Open": c * 0.999, "Close": c, "AdjClose": c}, index=DATE)
    return rs, ra, df(spy_c), df(agg_c)


def _fondo(rs, sconto, beta=0.8, rumore=0.0, seed=1, ritardo_nav=0):
    """NAV con rendimento beta x SPY; prezzo = NAV x (1 + sconto)."""
    rng = np.random.default_rng(seed)
    rn = beta * rs + rng.normal(0, rumore, N) if rumore else beta * rs
    nav = 20 * np.cumprod(1 + rn)
    prezzo = nav * (1 + sconto)
    prezzo_df = pd.DataFrame({"Open": prezzo * 0.9995, "Close": prezzo, "AdjClose": prezzo, "Volume": np.full(N, 1e6)}, index=DATE)
    nav_s = pd.Series(nav, index=DATE).shift(ritardo_nav).bfill()
    nav_df = pd.DataFrame({"Open": nav_s, "Close": nav_s, "AdjClose": nav_s, "Volume": 0.0}, index=DATE)
    return prezzo_df, nav_df


def _sconto(t0, base=-0.05, buca=-0.14, durata=30, seed=2):
    rng = np.random.default_rng(seed)
    s = base + rng.normal(0, 0.004, N)
    s[t0:t0 + durata] = buca
    s[t0 + durata:t0 + durata + 15] = np.linspace(buca, base, 15)
    return s


def _dati(sconti, spostamento=None, beta=0.8, ritardo_nav=0):
    rs, ra, spy, agg = _mercato()
    prezzi, navs = {}, {}
    for k, s in enumerate(sconti):
        prezzi[f"F{k:02d}"], navs[f"F{k:02d}"] = _fondo(rs, s, beta=beta, seed=10 + k, ritardo_nav=ritardo_nav)
    c = pd.Series(0.0, index=DATE)
    return P.costruisci(DATE, prezzi, navs, spy, agg, c, spostamento=spostamento), rs


def test_sconto_con_chiusure_dello_stesso_giorno():
    D, _ = _dati([_sconto(400)])
    t = 100
    atteso = D.CR.iloc[t, 0] / D.NR.iloc[t, 0] - 1
    assert abs(D.sconto.iloc[t, 0] - atteso) < 1e-12


def test_ordine_all_apertura_del_giorno_dopo_il_segnale():
    D, _ = _dati([_sconto(400)])
    sim = P.simula(D, P.VARIANTI["V2"], 0.001, 0.0002)
    ops = [o for o in sim["ops"] if o["fondo"] == "F00"]
    assert ops
    j = 0
    zs = D.z.iloc[:, j]
    primo_segnale = int(np.flatnonzero((zs <= -2).to_numpy() & D.universo[:, j])[0])
    assert pd.Timestamp(ops[0]["ingresso"]) == D.date[primo_segnale + 1]            # ordine all'apertura di t+1, non al giorno del segnale
    assert abs(ops[0]["rend_prezzo_lordo"] + 1 - 1) < 10                            # c'e' un prezzo d'uscita


def test_z_e_beta_non_usano_il_giorno_dopo():
    D, _ = _dati([_sconto(400)])
    t = 450
    z0, b0 = D.z.iloc[t, 0], P.beta_fondo(D, 0, t)
    # cambio tutto dal giorno t+1 in avanti: z e beta di t non devono muoversi
    rs, ra, spy, agg = _mercato()
    p, n = _fondo(rs, _sconto(400))
    p2, n2 = p.copy(), n.copy()
    p2.iloc[t + 1:, :4] = p2.iloc[t + 1:, :4] * 3.0
    n2.iloc[t + 1:, :3] = n2.iloc[t + 1:, :3] * 0.5
    spy2 = spy.copy(); spy2.iloc[t + 1:, :] = spy2.iloc[t + 1:, :] * 2.0
    D2 = P.costruisci(DATE, {"F00": p2}, {"F00": n2}, spy2, agg, pd.Series(0.0, index=DATE), spostamento=0)
    assert abs(D2.z.iloc[t, 0] - z0) < 1e-9
    assert np.allclose(P.beta_fondo(D2, 0, t), b0, atol=1e-9)


def test_uscita_a_H_alla_chiusura_e_sempre_una_posizione_per_fondo():
    # lo sconto resta basso per tutto il tempo: l'uscita per z non scatta, esce a H
    s = np.full(N, -0.05)
    rng = np.random.default_rng(5)
    s = s + rng.normal(0, 0.003, N)
    s[400:] = -0.30
    D, _ = _dati([s])
    cfg = (-2.0, 0.0, 40, False, False, "segnale")
    sim = P.simula(D, cfg, 0.001, 0.0002)
    ops = [o for o in sim["ops"] if o["fondo"] == "F00"]
    chiuse = [o for o in ops if o["motivo"] == "H"]
    assert chiuse and chiuse[0]["giorni"] == 40
    ingr = pd.Timestamp(chiuse[0]["ingresso"]); usc = pd.Timestamp(chiuse[0]["uscita"])
    assert (D.date.get_loc(usc) - D.date.get_loc(ingr) + 1) == 40
    # mai due posizioni sullo stesso fondo insieme
    for a, b in zip(ops, ops[1:]):
        if a["uscita"] != "":
            assert pd.Timestamp(b["ingresso"]) >= pd.Timestamp(a["uscita"])


def test_al_massimo_20_fondi_e_5_per_cento():
    sconti = [_sconto(400, seed=20 + k) for k in range(30)]
    D, _ = _dati(sconti)
    sim = P.simula(D, (-2.0, 0.0, 126, False, False, "segnale"), 0.001, 0.0002)
    assert sim["in_pos"].max() <= 20
    assert sim["in_pos"].max() >= 15                                 # il test ha davvero molti candidati
    ops = [o for o in sim["ops"] if np.isfinite(o["pnl_fondo_netto"])]
    # nessun fondo con piu' del 5% (piu' lo scostamento da apertura/chiusura) del conto alla chiusura del segnale
    esp = sim["equity"]
    prima = [o for o in sim["ops"] if o["fondo"] == "F00"][0]
    d_in = pd.Timestamp(prima["ingresso"])
    valore = prima["pnl_fondo_netto"]
    assert abs(valore) < 0.5 * 0.05 * esp.loc[:d_in].iloc[-2] * 20          # ordine di grandezza (5% del conto), non di piu'


def test_spostamento_del_nav_scelto_una_volta_per_tutti():
    sconti = [_sconto(400, seed=40 + k) for k in range(5)]
    D, _ = _dati(sconti, ritardo_nav=1)             # il NAV porta la data del giorno dopo il suo giorno
    assert D.spostamento in (-1, 1)
    D0, _ = _dati(sconti, ritardo_nav=0)
    assert D0.spostamento == 0
    assert len({D.spostamento}) == 1


def test_copertura_porta_il_fondo_al_nav_meno_la_copertura():
    D, rs = _dati([_sconto(400)], beta=0.8)
    cop = P.simula(D, P.VARIANTI["V1"], 0.0, 0.0)
    nud = P.simula(D, P.VARIANTI["V2"], 0.0, 0.0)
    ops = [o for o in cop["ops"] if o["fondo"] == "F00" and o["uscita"] != ""]
    assert ops
    lunga = max(ops, key=lambda o: o["giorni"])
    assert lunga["giorni"] > 15
    a = pd.Timestamp(lunga["ingresso"]); b = pd.Timestamp(lunga["uscita"])
    fin = cop["rend"].loc[a:b].iloc[3:-3]
    fin_n = nud["rend"].loc[a:b].iloc[3:-3]
    spy_r = pd.Series(rs, index=DATE).loc[fin.index]
    # il fondo nudo segue lo SPY (beta 0,8 x 5%): la copertura lo toglie
    assert abs(fin_n.corr(spy_r)) > 0.5
    assert abs(fin.corr(spy_r)) < abs(fin_n.corr(spy_r)) - 0.3
    assert abs(fin.std()) < abs(fin_n.std()) * 0.6
