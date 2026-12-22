"""Controlli sui conti della prova 137 (nessun parametro cambiato, nessuna variante nuova, niente scritto).
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_137.verifiche_prova137"""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_137 import prova as P

Q = P.QUI
K, S, D675 = 0.0002, 20.6e-6, 0.0675 / 360
ok = []


def controlla(nome, cond, extra=""):
    ok.append(bool(cond))
    print(("OK   " if cond else "NO   ") + nome + (f"  {extra}" if extra else ""))


def grezzi(f):
    return pd.read_csv(f, index_col=0, parse_dates=True)


def a_mano(giorno):
    """Conto rifatto riga per riga dai CSV grezzi: V1 e V4 nel giorno dato."""
    g, s = grezzi(P.COMUNE / "yahoo_GLD.csv"), grezzi(P.COMUNE / "yahoo_SPY.csv")
    i = s.index.get_loc(pd.Timestamp(giorno))
    t, a, b = s.index[i], s.index[i - 1], s.index[i - 2]

    def nd(d, t, a):
        ap = d.Open[t] * d.AdjClose[t] / d.Close[t]
        return ap / d.AdjClose[a] - 1, d.AdjClose[t] / ap - 1, ap

    gn, gg, ap_g = nd(g, t, a); sn, sg, ap_s = nd(s, t, a)
    gc = (t - a).days
    # V1: compra GLD col 100% (costo K), vende all'apertura (K + SEC); il piccolo debito pari al costo
    v1 = gn - K - (1 + gn) * (K + S) - K * D675 * gc
    sn1, sg1, _ = nd(s, a, b)
    D = P.Dati()
    # V4: SPY al 100% (riportato al 100% alla chiusura), GLD 100% di notte
    x4, _ = P.simula(D, P.VARIANTI["V4"])
    s_prev = (1 + sn1) * (1 + sg1) / (1 + x4[a])
    k1 = abs(1 - s_prev) * K + max(s_prev - 1, 0) * S + K
    v4 = (1 + sn) * (1 + sg) + (1 + gn) - (1 + gn) * (K + S) - (1 + k1) - (1 + k1) * D675 * gc - 1
    righe = {"data": str(t.date()), "precedente": str(a.date()), "notti_di_calendario": gc,
             "GLD_chiusura_prec": float(g.AdjClose[a]), "GLD_apertura": float(ap_g), "GLD_chiusura": float(g.AdjClose[t]),
             "SPY_chiusura_prec": float(s.AdjClose[a]), "SPY_apertura": float(ap_s), "SPY_chiusura": float(s.AdjClose[t]),
             "V1": float(v1), "V4": float(v4), "SPY_peso_prima": float(s_prev)}
    return righe


def main():
    ser = pd.read_csv(Q / "risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    D = P.Dati()
    controlla("periodo: nessun giorno dopo il 31/12/2024", ser.index.max() <= vault.FINE_SVILUPPO, str(ser.index.max().date()))
    controlla("periodo: 2264 giorni 2016-2024", len(ser) == 2264 and ser.index[0] == pd.Timestamp("2016-01-04"))
    for giorno in ("2018-06-18", "2020-03-16", "2024-04-15"):
        r = a_mano(giorno)
        t = pd.Timestamp(giorno)
        controlla(f"a mano {giorno}: V1 {r['V1']:+.6f} e V4 {r['V4']:+.6f}", abs(r["V1"] - ser.V1[t]) < 1e-9 and abs(r["V4"] - ser.V4[t]) < 1e-9,
                  f"serie V1 {ser.V1[t]:+.6f} V4 {ser.V4[t]:+.6f}")
        print("     ", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    # senza costi né SEC la V1 è esattamente la notte di GLD
    x, _ = P.simula(D, P.VARIANTI["V1"], 0.0, 0.0, sec=0.0)
    controlla("V1 senza costi = notte di GLD", np.abs(x.to_numpy() - D.gn).max() < 1e-12)
    x, _ = P.simula(D, dict(spy=0, notte=1, giorno=1), 0.0, 0.0, sec=0.0)
    controlla("notte e giorno insieme = GLD tenuto", np.abs(x.to_numpy() - D.oro).max() < 1e-12)
    # costi: V1 paga circa 2 lati al giorno
    _, info = P.simula(D, P.VARIANTI["V1"])
    controlla("costi V1 circa 252 x (0,04% + 0,002%)", abs(info["costi_anno"] - 252 * (2 * K + S)) < 0.001, f"{info['costi_anno']:.4f}")
    # nessuno sguardo avanti: segnale V5 solo dalla chiusura di due righe prima
    s = grezzi(P.COMUNE / "yahoo_SPY.csv").AdjClose
    atteso = (s < s.rolling(200).mean()).shift(2).reindex(D.idx).fillna(False).to_numpy(bool)
    controlla("V5: segnale da t-2, media a 200", (atteso == D.sotto).all(), f"notti dentro {int(D.sotto.sum())}")
    tronco = P.Dati("2016-01-01", "2020-06-30")
    for v, p in P.VARIANTI.items():
        a, _ = P.simula(tronco, p)
        controlla(f"{v}: serie uguale tagliando i dati al 30/6/2020", np.abs(a.to_numpy() - ser[v].reindex(tronco.idx).to_numpy()).max() < 1e-12)
    # contanti tolti una volta sola
    rie = pd.read_csv(Q / "risultati/riepilogo.csv").set_index("chiave")
    for v in P.VARIANTI:
        e = ser[v] - D.c
        controlla(f"{v}: Sharpe oltre i contanti rifatto a parte", abs(e.mean() / e.std(ddof=1) * np.sqrt(252) - rie.sharpe[v]) < 1e-9)
    # V6 rifatta con le quote
    sc, gc_ = (1 + D.spy).cumprod(), (1 + D.oro).cumprod()
    E0, qs, qg, cassa = 1.0, 0.0, 0.0, 1.0
    ps, pg = 1.0, 1.0
    for t in range(len(D.idx)):
        e = qs * ps + qg * pg + cassa
        if D.mese_nuovo[t]:
            dv_s, dv_g = e - qs * ps, 0.5 * e - qg * pg
            costo = abs(dv_s) * K + max(-dv_s, 0) * S + abs(dv_g) * K + max(-dv_g, 0) * S
            qs, qg, cassa = e / ps, 0.5 * e / pg, e - 1.5 * e - costo
        cassa += max(cassa, 0) * D.c[t] + min(cassa, 0) * D675 * D.gc[t]
        ps, pg = sc[t], gc_[t]
    finale = qs * ps + qg * pg + cassa
    controlla("V6 rifatta con le quote", abs(finale / np.prod(1 + ser.V6) - 1) < 1e-9, f"{finale:.6f}")
    # dati: prezzi di Alpaca
    g = grezzi(P.COMUNE / "yahoo_GLD.csv").loc["2016":"2024"]
    d = pd.read_csv(P.COMUNE / "alpaca_GLD_1Day_2015-01-01_2024-12-31_raw.csv.gz", index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    j = g.join(d[["Open", "Close"]], rsuffix="_a")
    dif = (j.Open / j.Open_a - 1).abs()
    controlla("Alpaca: nessun giorno mancante", j.Open_a.isna().sum() == 0)
    print("      aperture oltre 0,2%:", int((dif > 0.002).sum()), {str(i.date()): round(float(j.Open[i] / j.Open_a[i] - 1) * 100, 2) for i in j.index[dif > 0.002]})
    difc = (j.Close / j.Close_a - 1).abs()
    print("      chiusure oltre 0,2%:", int((difc > 0.002).sum()), {str(i.date()): round(float(j.Close[i] / j.Close_a[i] - 1) * 100, 2) for i in j.index[difc > 0.002]})
    n_y = (j.Open / j.Close.shift(1) - 1).dropna(); n_a = (j.Open_a / j.Close_a.shift(1) - 1).dropna()
    print(f"      notte lorda annua 2016-2024: Yahoo {P.annuo(n_y) * 100:.2f}%, Alpaca {P.annuo(n_a) * 100:.2f}%")
    tutto = grezzi(P.COMUNE / "yahoo_GLD.csv")
    u = tutto.Open == tutto.Close.shift(1)
    controlla("GLD: distribuzioni nulle e nessun frazionamento", (tutto.AdjClose - tutto.Close).abs().max() == 0 and tutto.Close.pct_change().abs().max() < 0.15,
              f"aperture uguali alla chiusura prima: {int(u.sum())}, di cui 2016-2024: {int(u.loc['2016':].sum())}")
    reg = pd.read_csv(Q / "varianti.csv")
    controlla("registro: tutte le varianti presenti", set(P.VARIANTI) <= set(reg.variante), f"righe {len(reg)}, errori {int((reg.esito == 'errore').sum())}")
    print("controlli", sum(ok), "su", len(ok))


if __name__ == "__main__":
    main()
