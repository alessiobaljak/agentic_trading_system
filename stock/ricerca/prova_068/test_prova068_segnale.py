"""Prova 68: r15 senza le barre dalle 15:30; ordine all'apertura delle 15:30 e uscita alla chiusura delle 15:59; mezze sedute escluse; una posizione per giorno; segno opposto."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_068 import prova as p

NY = "America/New_York"


def _giorno(data, prezzo_0930=100.0, c1529=100.0, o1530=100.0, c1559=100.0, intero=True, vol=10.0):
    fine = 15 * 60 + 59 if intero else 12 * 60 + 59
    righe = []
    for mi in range(9 * 60 + 30, fine + 1):
        h, mm = divmod(mi, 60)
        ts = pd.Timestamp(f"{data} {h:02d}:{mm:02d}", tz=NY)
        if mi == 15 * 60 + 59:
            o = c = c1559
        elif mi == 15 * 60 + 30:
            o = c = o1530
        elif mi == 15 * 60 + 29:
            o = c = c1529
        else:
            o = c = prezzo_0930
        righe.append((ts, o, c, vol))
    return righe


def _minuti(giorni):
    r = [x for g in giorni for x in g]
    return pd.DataFrame({"Open": [x[1] for x in r], "Close": [x[2] for x in r], "Volume": [x[3] for x in r]}, index=pd.DatetimeIndex([x[0] for x in r]))


def _tab(**kw2):
    g = [_giorno("2020-03-02", c1559=100.0), _giorno("2020-03-03", c1529=97.0, o1530=97.0, c1559=98.0, **kw2)]
    return p.tabella(_minuti(g))


def test_r15_non_usa_le_barre_dalle_1530_in_poi():
    a = p.tabella(_minuti([_giorno("2020-03-02"), _giorno("2020-03-03", c1529=97.0, o1530=97.5, c1559=98.0)]))
    b = p.tabella(_minuti([_giorno("2020-03-02"), _giorno("2020-03-03", c1529=97.0, o1530=50.0, c1559=500.0)]))
    d = pd.Timestamp("2020-03-03")
    assert np.isclose(p.r15(a)[d], 97.0 / 100.0 - 1) and np.isclose(p.r15(a)[d], p.r15(b)[d])


def test_ordine_all_apertura_1530_e_uscita_alla_chiusura_1559():
    t = _tab()
    d = pd.Timestamp("2020-03-03")
    s = p.serie(t, p.segnale(t, 0.02), 1.0, pd.Series(1.0, index=t.index))
    assert s.loc[d, "lato"] == -1                                   # r15 = -3%: corto
    assert np.isclose(s.loc[d, "lordo"], -(98.0 / 97.0 - 1))        # corto: vende a 97 (apertura 15:30), ricompra a 98 (chiusura 15:59)


def test_mezza_seduta_esclusa_e_il_giorno_dopo():
    g = [_giorno("2020-11-25"), _giorno("2020-11-27", intero=False), _giorno("2020-11-30", c1529=95.0, o1530=95.0)]
    t = p.tabella(_minuti(g))
    assert not t.loc["2020-11-27", "valido"] and not t.loc["2020-11-30", "valido"]


def test_una_posizione_per_giorno_e_soglia():
    t = _tab()
    for S in (0.02, 0.015, 0.03):
        l = p.segnale(t, S)
        assert set(l.unique()) <= {-1.0, 0.0, 1.0} and len(l) == len(t)
    assert p.segnale(t, 0.03).abs().sum() == 1.0 or p.segnale(t, 0.03).abs().sum() == 0.0
    assert p.segnale(t, 0.02).loc["2020-03-03"] == -1 and p.segnale(t, 0.05).loc["2020-03-03"] == 0


def test_il_segno_opposto_e_l_opposto():
    t = _tab()
    d = pd.Series(1.0, index=t.index)
    a, b = p.segnale(t, 0.02), p.segnale(t, 0.02, contrario=True)
    assert (a == -b).all()
    sa, sb = p.serie(t, a, 1.0, d), p.serie(t, b, 1.0, d)
    assert np.allclose(sa["lordo"], -sb["lordo"]) and (sa["lato"] != 0).equals(sb["lato"] != 0)


def test_filtro_volume_usa_solo_prima_delle_1530():
    giorni = [_giorno(f"2020-02-{d:02d}") for d in range(3, 8)] * 0
    base = [_giorno(str(x.date())) for x in pd.bdate_range("2020-01-02", periods=22)]
    ultimo = _giorno("2020-02-04", c1529=97.0, o1530=97.0, vol=10.0)
    t1 = p.tabella(_minuti(base + [ultimo]))
    # volume dopo le 15:30 alto: il filtro non cambia
    alto = [(ts, o, c, 1000.0 if ts.hour * 60 + ts.minute >= 930 else v) for ts, o, c, v in ultimo]
    t2 = p.tabella(_minuti(base + [alto]))
    d = t1.index[-1]
    assert t1.loc[d, "vol_1500_1529"] == t2.loc[d, "vol_1500_1529"] == 300.0
    assert not p.segnale(t1, 0.02, True).loc[d]                      # volume uguale alla mediana: niente entrata
    ultimo2 = _giorno("2020-02-04", c1529=97.0, o1530=97.0, vol=20.0)
    t3 = p.tabella(_minuti(base + [ultimo2]))
    assert p.segnale(t3, 0.02, True).loc[d] == -1
