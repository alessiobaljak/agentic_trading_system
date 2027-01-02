"""Controlli 15.3, 15.4, 15.6 e 15.7, prima di ogni rendimento."""
import time

import numpy as np
import pandas as pd

from forex.ricerca import dati, spese
from forex.ricerca.prova_089 import comune as C, comune_prova as P, motore as M, segnali as S

QUINDICI = ["USDJPY", "EURJPY", "GBPJPY", "AUDJPY", "NZDJPY", "CADJPY", "ZARJPY", "AUDUSD", "NZDUSD", "USDCAD",
            "USDNOK", "EURNOK", "USDMXN", "USDZAR", "EURAUD"]


def ora():
    return time.strftime("%H:%M UTC", time.gmtime())


def niente_futuro(serie, c, W, mese, F, valida):
    rng = np.random.default_rng(89)
    da = np.searchsorted(c["g"], pd.Timestamp("2016-01-01"))
    righe = []
    for _ in range(10):
        d, k = int(rng.integers(da, len(c["g"]))), int(rng.integers(0, 43))
        t = int(c["T"][d, k])
        c2, _, W2, _, F2, v2 = P.giro(S.taglia_serie(serie, t))
        def massimo(a, b):
            prima = np.max(np.abs(np.nan_to_num(a[:d]) - np.nan_to_num(b[:d])))
            return float(max(prima, np.max(np.abs(np.nan_to_num(a[d, :k + 1]) - np.nan_to_num(b[d, :k + 1])))))
        m = mese[d]
        righe.append({"ora_controllo": ora(), "istante": str(pd.to_datetime(t * 60, unit="s")),
                      "scarto_segnali": massimo(c["S"], c2["S"]), "scarto_pesi": float(np.abs(W[:m + 1] - W2[:m + 1]).max()),
                      "scarto_previsioni": massimo(F, F2), "decidibili_diverse": int((valida[:d] != v2[:d]).sum() + (valida[d, :k + 1] != v2[d, :k + 1]).sum())})
        del c2, F2, v2
    t = pd.DataFrame(righe)
    t.to_csv(C.QUI / "controllo_futuro.csv", index=False)
    print("15.3", ora(), "scarti massimi", t[["scarto_segnali", "scarto_pesi", "scarto_previsioni", "decidibili_diverse"]].max().to_dict())


def occasioni(serie, c):
    g = c["g"]
    sel = np.nonzero((g >= "2018-01-01") & (g <= "2020-12-31"))[0]
    I = c["T"][sel, 0][:, None] + 10 * np.arange(127)[None, :]
    n = len(C.VALUTE)
    segno = [1.0 if C.PAIA[v].endswith("USD") else -1.0 for v in C.VALUTE]
    mossa = np.full(I.shape + (n + 1,), 0.0)
    ok = np.ones(I.shape + (n + 1,), bool)
    for j, v in enumerate(C.VALUTE):
        m = segno[j] * (np.log(C.prezzo(serie[C.PAIA[v]], I)) - np.log(C.prezzo(serie[C.PAIA[v]], I - 10)))
        ok[..., j] = np.isfinite(m)
        mossa[..., j] = np.nan_to_num(m)
    guide = np.zeros(I.shape + (8,))
    spente = P.spente()
    for i, s in enumerate(C.GUIDE):
        m = np.log(C.prezzo(serie[s], I)) - np.log(C.prezzo(serie[s], I - 10))
        guide[..., i] = np.nan_to_num(m)
        guide[np.isin(g.year[sel], spente.get(s, [])), :, i] = 0.0
    sette = [C.VALUTE.index(v) for v in C.SETTE]
    chiesto = np.zeros(I.shape + (n + 1,))
    for j, v in enumerate(C.VALUTE[:12]):
        altre = [x for x in sette if x != j]
        comune = mossa[..., altre].sum(-1) / np.maximum(ok[..., altre].sum(-1), 1)
        X = np.concatenate([guide, comune[..., None]], -1)
        chiesto[..., j] = np.einsum("dki,di->dk", X, c["beta10"][sel, j])
    minuto_ny = (18 * 60 + 10 + 10 * np.arange(127)) % 1440
    giorno = (minuto_ny >= 180) & (minuto_ny <= 15 * 60 + 40)
    decisione = np.arange(127) % 3 == 0
    righe = []
    for p in QUINDICI:
        a, b = M.lati(p)
        s = M.spesa_stimata(p)
        costo = np.where(giorno, s[0], s[1])[None, :]
        D = chiesto[..., a] - chiesto[..., b]
        A = mossa[..., a] - mossa[..., b]
        occ = ok[..., a] & ok[..., b] & (np.abs(D) >= 4 * costo) & (np.sign(D) * (D - A) >= 1.5 * costo)
        righe.append({"coppia": p, "l_anno_ogni_10_minuti": occ.sum() / 3, "l_anno_agli_istanti": (occ & decisione).sum() / 3})
    t = pd.DataFrame(righe)
    t.to_csv(C.QUI / "controllo_occasioni.csv", index=False)
    print("15.4", ora(), "ogni 10 minuti", round(t.l_anno_ogni_10_minuti.sum()), "agli istanti", round(t.l_anno_agli_istanti.sum()))
    print(t.set_index("coppia").round(0).T.to_string())


def finestre(c):
    I = c["T"][:, :43]
    out = {}
    for nome, t in (("decisione", I), ("ordine", I + 1), ("chiusura", c["T"][:, C.K40:])):
        out[nome] = int((M.ore_fisse(t.ravel())).sum())
        out[nome + "_riunione"] = int(M.vicino_riunione(t.ravel()).sum())
    pd.DataFrame([{"ora_controllo": ora(), **out}]).to_csv(C.QUI / "controllo_finestre.csv", index=False)
    print("15.7", ora(), out)


def a_mano(serie, c, F, valida):
    g, T = c["g"], c["T"]
    P_ = M.prezzi(M.SCELTE, g, T)
    op = M.simula(F, valida, P_, M.SCELTE, g)
    op = M.spese_di(op, serie, P_, g).reset_index(drop=True)
    rng = np.random.default_rng(89)
    yen = op.coppia.str.endswith("JPY")
    scelte = {"acquisto": op[(op.lato > 0) & ~op.slittata], "vendita": op[(op.lato < 0) & ~op.slittata],
              "notturna_yen": op[yen & (op.k_in < 12) & ~op.slittata]}
    righe = []
    for nome, x in scelte.items():
        o = x.iloc[int(rng.integers(len(x)))]
        m = dati.minuti(o.coppia, [g[o.d].year - 1, g[o.d].year] if g[o.d].month == 1 else [g[o.d].year])
        def tempo(t):
            return pd.to_datetime(int(t) * 60, unit="s")
        decisione = tempo(T[o.d, o.k_in])
        entrata = m[(m.index >= decisione + pd.Timedelta(minutes=1)) & (m.index < decisione + pd.Timedelta(minutes=6))].iloc[0]
        uscita_da = tempo(T[o.d, o.k_out]) + pd.Timedelta(minutes=0 if o.k_out == C.K40 else 1)
        uscita = m[m.index >= uscita_da].iloc[0]
        compra = entrata.name if o.lato > 0 else uscita.name
        vende = uscita.name if o.lato > 0 else entrata.name
        f_compra = bool(M.forti(np.array([C.minuti_int(pd.DatetimeIndex([compra]))[0]]))[0])
        f_vende = bool(M.forti(np.array([C.minuti_int(pd.DatetimeIndex([vende]))[0]]))[0])
        d = float(spese.differenza(o.coppia, [compra], [f_compra])[0])
        sc = spese.scarto(o.coppia)
        p_compra = (entrata.o if o.lato > 0 else uscita.o) * (1 + d + sc * (3 if f_compra else 1))
        p_vende = (uscita.o if o.lato > 0 else entrata.o) * (1 - sc * (3 if f_vende else 1))
        quota = o.coppia[3:]
        def q(t):
            if quota == "USD":
                return 1.0
            z = dati.minuti(C.PAIA[quota], [t.year]) if t.month > 1 or t.day > 5 else dati.minuti(C.PAIA[quota], [t.year - 1, t.year])
            v = z[z.index < t].c.iloc[-1]
            return float(v) if C.PAIA[quota].endswith("USD") else 1 / float(v)
        netto = (p_compra - p_vende) * -1 / entrata.o * q(uscita.name) / q(entrata.name)
        prima = o.lato * (uscita.o - entrata.o) / entrata.o * q(uscita.name) / q(entrata.name)
        righe.append({"ora_controllo": ora(), "caso": nome, "coppia": o.coppia, "lato": int(o.lato), "decisione_utc": str(decisione),
                      "entrata_utc": str(entrata.name), "uscita_utc": str(uscita.name), "differenza": d, "scarto_per_ordine": sc,
                      "netto_a_mano": netto, "netto_motore": o.netto, "prima_a_mano": prima, "prima_motore": o.prima,
                      "minuti_uguali": int(C.minuti_int(pd.DatetimeIndex([entrata.name]))[0] == o.t_in and C.minuti_int(pd.DatetimeIndex([uscita.name]))[0] == o.t_out)})
        print("15.6", nome, o.coppia, "decisione", decisione, "entrata", entrata.name, round(float(entrata.o), 5), "uscita", uscita.name, round(float(uscita.o), 5))
    t = pd.DataFrame(righe)
    t.to_csv(C.QUI / "controllo_mano.csv", index=False)
    print("15.6", ora(), "scarto massimo netto", float((t.netto_a_mano - t.netto_motore).abs().max()), "prima", float((t.prima_a_mano - t.prima_motore).abs().max()), "minuti uguali", int(t.minuti_uguali.sum()))


if __name__ == "__main__":
    serie = S.serie_della_prova()
    c, ex, W, mese, F, valida = P.giro(serie)
    del ex
    finestre(c)
    occasioni(serie, c)
    niente_futuro(serie, c, W, mese, F, valida)
    a_mano(serie, c, F, valida)
