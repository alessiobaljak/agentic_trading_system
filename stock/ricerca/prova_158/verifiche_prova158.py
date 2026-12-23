"""Verifiche automatiche della prova 158. Lancio: python3 -W ignore -m stock.ricerca.prova_158.verifiche_prova158"""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_158 import prova as P

D = P.Dati()


def t_nessun_dato_dal_2025():
    assert D.cal.max() <= vault.FINE_SVILUPPO and D.c.index.max() <= vault.FINE_SVILUPPO
    for f in list(P.DATI.glob("*.csv")) + list(P.RIS.glob("*.csv")):
        d = pd.read_csv(f)
        assert pd.to_datetime(d[d.columns[0]] if d.columns[0] in ("data", "T0", "Date") else pd.Series(["2024-12-31"])).max() <= vault.FINE_SVILUPPO, f.name


def t_calendario_T3_T0():
    fin = D.finestre()
    for a, b in fin:
        assert b - a == 3 and D.cal[a].month == D.cal[b].month
        assert b == D.n - 1 or D.cal[b + 1].month != D.cal[b].month
    # caso noto: febbraio 2020, ultima seduta venerdi' 28; tre sedute prima martedi' 25
    a, b = [f for f in fin if D.cal[f[1]] == pd.Timestamp("2020-02-28")][0]
    assert D.cal[a] == pd.Timestamp("2020-02-25")
    spostate = set(D.finestre(10))
    assert all((a + 10, b + 10) in spostate for a, b in fin if b + 10 <= D.n - 1)
    rng = np.random.default_rng([P.SEME, 0])
    caso = D.a_caso(rng)
    assert all(b - a == 3 and D.cal[a + 1].month == D.cal[b].month for a, b in caso)


def t_conto_rifatto_a_mano():
    """V1, finestra di febbraio 2020, in contanti e quote, scritto da capo con i prezzi letti dai file."""
    px = {s: pd.read_csv(P.DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)["AdjClose"] for s in ["SPY"] + P.PANIERE}
    g = [pd.Timestamp(x) for x in ("2020-02-25", "2020-02-26", "2020-02-27", "2020-02-28", "2020-03-02")]
    a, b = D.cal.get_loc(g[0]), D.cal.get_loc(g[3])
    d = P.simula(D, [(a, b)], P.P5)
    # prima della finestra il conto e' lo SPY: valore 1 alla chiusura del 24; il 25 vale 1 + r
    e = px["SPY"][g[0]] / px["SPY"][D.cal[a - 1]]
    prima_spy = e
    c, sec = 0.0002, 0.0000206
    dopo = e
    for _ in range(40):
        ob_spy, ob = dopo, {s: 0.2 * dopo for s in P.PANIERE}
        venduto = max(prima_spy - ob_spy, 0.0)
        costo = abs(ob_spy - prima_spy) * c + venduto * sec + sum(ob.values()) * c
        dopo = e - costo
    quote = {"SPY": dopo / px["SPY"][g[0]], **{s: 0.2 * dopo / px[s][g[0]] for s in P.PANIERE}}
    cassa = dopo - 2 * dopo                                   # debito = 100% del conto
    assert abs(d["x"][g[0]] - (dopo / 1.0 - 1)) < 1e-12
    saldo = [cassa]
    valori = [dopo]
    for k in (1, 2, 3):
        base = cassa if k == 1 else saldo[k - 2]              # regolamento T+1: la prima notte non paga
        inter = 0.0 if k == 1 else -base * 0.0675 / 360 * (g[k] - g[k - 1]).days
        saldo.append(saldo[-1] - inter)
        valori.append(sum(quote[s] * px[s][g[k]] for s in quote) + saldo[-1])
    for k in (1, 2):
        assert abs(d["x"][g[k]] - (valori[k] / valori[k - 1] - 1)) < 1e-12, k
    # chiusura di T0: si vende il paniere e si riporta lo SPY al valore del conto
    e0 = valori[3]
    spy0 = quote["SPY"] * px["SPY"][g[3]]
    paniere = sum(quote[s] * px[s][g[3]] for s in P.PANIERE)
    f = e0
    for _ in range(40):
        costo = abs(f - spy0) * c + max(spy0 - f, 0.0) * sec + paniere * (c + sec)
        f = e0 - costo
    assert abs(d["x"][g[3]] - (f / valori[2] - 1)) < 1e-12
    # la notte dopo la vendita si paga ancora (venerdi' -> lunedi': 3 giorni) sul saldo della chiusura di T-1
    inter = -saldo[2] * 0.0675 / 360 * 3
    assert (g[4] - g[3]).days == 3 and abs(d["interessi"][g[4]] * f - inter) < 1e-12


def t_senza_finestre_e_lo_spy():
    d = P.simula(D, [], P.P5)
    assert float((d["x"] - d["spy"]).abs().max()) < 1e-12


def t_netto_ief_di_ief_e_zero():
    """Se il paniere e' IEF il beta vale 1 e il residuo lordo e' zero."""
    n = P.netto_ief(D, D.finestre(), {"IEF": 1.0})
    assert np.allclose(n["beta"], 1) and n["lordo"].abs().max() < 1e-12
    assert np.allclose(n["netto"], -(n["costi"] + n["interessi"]))


def t_V1_della_153_riprodotta():
    from stock.ricerca.prova_153 import prova as P153
    cal, r, _, _ = P153.carica()
    d = P153.simula("V1", cal, r)
    s = pd.read_csv(P153.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V1_sul_conto"]
    assert float((d["x"].reindex(s.index) - s).abs().max()) < 1e-12
    x = P.taglia(d, P.PERIODI["2016_2024"])
    assert abs(P.annuo(x["x"]) - 0.1612) < 5e-5 and abs(P.discesa(x["x"]) + 0.327) < 5e-4
    # il motore di questa prova, senza ritardo di regolamento, torna alla 153 (dati riscaricati)
    mio = P.taglia(P.simula(D, D.finestre(), {"IEF": 1.0}, regolamento=0), P.PERIODI["2016_2024"])
    assert abs(P.annuo(mio["x"]) - P.annuo(x["x"])) < 2e-4, (P.annuo(mio["x"]), P.annuo(x["x"]))


def t_quote_ferme_contro_153_motore():
    """Con un solo fondo e regolamento zero il motore rapido coincide con quello della 153 sugli stessi rendimenti."""
    from stock.ricerca.prova_153 import prova as P153
    R = {s: pd.Series(D.R[:, P.FONDI.index(s)], index=D.cal) for s in ("SPY", "IEF")}
    fin = D.finestre()
    a = P153.simula("V1", D.cal, {**R, "TLT": R["IEF"], "TYD": R["IEF"]}, fin=fin, inizio=D.i0)
    b = P.simula(D, fin, {"IEF": 1.0}, regolamento=0)
    assert float((a["x"] - b["x"]).abs().max()) < 1e-10


if __name__ == "__main__":
    prove = [v for k, v in sorted(globals().items()) if k.startswith("t_")]
    fallite = 0
    for f in prove:
        try:
            f(); print("ok  ", f.__name__)
        except Exception as e:
            fallite += 1; print("ERR ", f.__name__, repr(e))
    print(f"{len(prove) - fallite}/{len(prove)} passate")
