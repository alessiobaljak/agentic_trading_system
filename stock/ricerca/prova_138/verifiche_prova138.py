"""Verifiche dei conti della prova 138 su dati finti. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_138.verifiche_prova138"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_138 import prova as P

T = 60


def mondo(prezzo=None, iwm=None, spy=None, grezzo=None):
    d = P.Dati()
    d.cal = pd.bdate_range("2018-01-01", periods=T)
    d.T = T
    d.IWM = np.full(T, 100.0) if iwm is None else iwm
    d.SPY = np.full(T, 100.0) if spy is None else spy
    d.tasso = np.zeros(T)
    d.giorni = np.r_[0, np.diff(d.cal.values.astype("datetime64[D]")).astype(int)]
    d.prime = set()
    px = np.full(T, 20.0) if prezzo is None else prezzo
    soc = {"id": "A#0", "simbolo": "A", "debutto": d.cal[0], "primo": 0, "ultimo": T - 1, "R": px if grezzo is None else grezzo,
           "Q": np.full(T, 1e6), "P": px, "nome": "A", "facile": True}
    return d, soc


def ev(soc, ent=10, usc=20, med=2e7):
    return {"soc": soc, "ent": ent, "usc": usc, "med": med, "E": 15}


def giri(d, evs, **kw):
    spy = kw.pop("spy", False)
    return P.simula(d, evs, spy, inizio=0, **kw)


def totale(x):
    return float(np.prod(1 + x.to_numpy()) - 1)


def corto_guadagna_se_scende():
    px = np.full(T, 20.0)
    px[15:] = 10.0
    d, s = mondo(prezzo=px)
    x, info, chiusi = giri(d, [ev(s)], prestito=0.0)
    costi = 0.05 * (0.0005 + P.SEC + 0.0002) + (0.025 * 0.0005 + 0.05 * (0.0002 + P.SEC))
    assert abs(totale(x) - (0.025 - costi)) < 2e-5, (totale(x), 0.025 - costi)
    assert info["entrati"] == 1 and len(chiusi) == 1


def prestito_per_giorno_di_calendario():
    d, s = mondo()
    a = totale(giri(d, [ev(s)], prestito=0.0)[0])
    b = totale(giri(d, [ev(s)], prestito=0.36)[0])
    giorni = int((d.cal[20] - d.cal[10]).days)
    assert abs((a - b) - 0.05 * 0.36 * giorni / 360) < 1e-6, (a - b)


def coperto_con_iwm():
    px = np.linspace(20, 30, T)
    d, s = mondo(prezzo=px, iwm=np.linspace(100, 150, T))
    x, _, chiusi = giri(d, [ev(s)], prestito=0.0)
    r = 0.05 * ((d.IWM[20] / d.IWM[10] - 1) - (px[20] / px[10] - 1))
    assert abs(totale(x) - r) < 3e-4 and abs(chiusi[0]["pnl"] - r) < 1e-12


def margine_chiude():
    px = np.full(T, 20.0)
    px[12:] = 400.0
    d, s = mondo(prezzo=px)
    x, info, chiusi = giri(d, [ev(s)], prestito=0.0)
    assert info["chiusure_forzate"] == 1 and chiusi[0]["forzata"]
    px[12:] = 2000.0
    d, s = mondo(prezzo=px)
    x, info, _ = giri(d, [ev(s)], prestito=0.0)
    assert info["conto_azzerato"] and abs(totale(x) + 1) < 1e-12


def tetto_di_posti_e_di_leva():
    d, s = mondo()
    evs = [ev({**s, "id": f"A{i}"}) for i in range(30)]
    _, info, _ = giri(d, evs)
    assert info["aperte_max"] <= 20 and info["lorda_max"] <= 2.0 + 1e-6
    _, info, _ = giri(d, evs, spy=True)
    assert info["aperte_max"] in (9, 10) and info["lorda_max"] <= 2.0 + 1e-3, info


def debito_solo_oltre_il_conto():
    d, s = mondo()
    _, info, _ = giri(d, [ev(s)])
    assert info["interesse_debito"] == 0
    _, info, _ = giri(d, [ev(s)], spy=True)
    assert info["interesse_debito"] > 0
    _, info2, _ = giri(d, [ev(s)], spy=True, compensato=True)
    assert info2["interesse_debito"] < 1e-6 < info["interesse_debito"]      # resta solo il costo d'ingresso


def segnale_senza_sguardo_avanti():
    d, s = mondo()
    s2 = {**s, "R": s["R"].copy(), "P": s["P"].copy(), "Q": s["Q"].copy()}
    e = 30
    a, _ = P.segnale(s2, e, -5, 10, True, T)
    s2["P"][25:] = 50.0        # dall'entrata in poi: la scelta non cambia
    s2["R"][26:] = 1.0
    s2["Q"][25:] = 1.0
    b, _ = P.segnale(s2, e, -5, 10, True, T)
    assert (a is None) == (b is None)
    assert P.segnale(s, 55, -5, 10, False, T)[1] == "oltre_la_fine"
    assert P.segnale({**s, "R": np.full(T, 4.0)}, e, -5, 10, False, T)[1] == "prezzo_sotto_5"


def indice_di_E():
    cal = pd.bdate_range("2018-01-01", periods=300)
    deb = pd.Timestamp("2018-01-02")
    e = P.indice_E(cal, deb)
    assert cal[e] >= deb + pd.Timedelta(days=180) > cal[e - 1]


def filtri_dei_dati():
    assert P.motivo_spac(np.full(40, 10.0)) and not P.motivo_spac(np.linspace(20, 30, 40))
    assert not P.volume_primo_basso(np.r_[10e6, np.full(20, 1e6)])
    assert P.volume_primo_basso(np.r_[2e6, np.full(20, 1e6)])


def niente_dal_2025():
    try:
        vault.controlla_serie(pd.DatetimeIndex(["2025-01-02"]))
    except vault.PeriodoChiuso:
        return
    assert vault.aperta(None)


def file_salvati_fino_al_2024():
    for nome in ("raw.csv.gz", "all.csv.gz", "fondi.csv"):
        f = P.DATI / nome
        if f.exists():
            assert pd.read_csv(f, usecols=["data"])["data"].max() <= "2024-12-31"
    f = P.RIS / "rendimenti_giornalieri.csv"
    if f.exists():
        assert pd.read_csv(f, usecols=["data"])["data"].max() <= "2024-12-31"


if __name__ == "__main__":
    prove = [corto_guadagna_se_scende, prestito_per_giorno_di_calendario, coperto_con_iwm, margine_chiude, tetto_di_posti_e_di_leva,
             debito_solo_oltre_il_conto, segnale_senza_sguardo_avanti, indice_di_E, filtri_dei_dati, niente_dal_2025,
             file_salvati_fino_al_2024]
    for f in prove:
        f()
        print("ok", f.__name__)
    print(len(prove), "verifiche passate")
