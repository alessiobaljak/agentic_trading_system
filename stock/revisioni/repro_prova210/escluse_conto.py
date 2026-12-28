"""Revisione della prova 210: esito, con le stesse regole della V0, di 5 delle 9 offerte escluse «per mancanza di prezzi».
Prezzi: Yahoo (DD = vecchia Dow Chemical, OLN, OUT) e un archivio pubblico su GitHub (fino al 2017), rimessi al valore di allora con un prezzo scritto nei documenti SEC."""
import numpy as np, pandas as pd, rifai as R
G = "/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/github/"; T = pd.Timestamp
g = lambda s: pd.read_csv(G + s + ".txt", header=None, skiprows=1, index_col=0, parse_dates=True, names=list("dohlcvx"))["c"]
def cal(z, giorni, vero): z = z.reindex(R.CAL).ffill(); return z * vero / z[[T(x) for x in giorni]].mean()
yc = lambda s: R._y(s).Close
O = [  # nome, madre, ricevuta, modulo, scadenza prevista all'entrata, scadenza finale, sconto, tetto all'entrata, finale, classe B
 ("WY-Domtar 2007", cal(g("wy"), ["2007-02-09"], 78.14), cal(g("ufs"), ["2007-02-09"], 7.98), "2007-02-02", "2007-03-02", "2007-03-06", .10, 11.1442, 11.1442, 1),
 ("MET-RGA 2008", cal(g("met"), ["2008-09-09", "2008-09-10", "2008-09-11"], 57.06), cal(g("rga"), ["2008-09-09", "2008-09-10", "2008-09-11"], 50.068), "2008-08-14", "2008-09-11", "2008-09-11", .10, 1.3071, 1.2663, .95),
 ("WY-Tri Pointe 2014", cal(g("wy"), ["2014-05-21"], 30.25), cal(g("tph"), ["2014-05-21"], 16.50), "2014-05-22", "2014-06-30", "2014-07-02", .10, 2.2053, 2.2053, 1),
 ("CBS-Outdoor 2014", cal(g("cbs"), ["2014-06-10"], 61.13), cal(yc("OUT"), ["2014-06-09"], 32.17), "2014-06-11", "2014-07-09", "2014-07-09", .07, 2.1917, 2.1689, 1),
 ("Dow-Olin 2015", yc("DD") * 1.487 * .4725 * .79673, yc("OLN"), "2015-09-02", "2015-10-01", "2015-10-05", .10, 2.9318, 2.9318, 1)]
if __name__ == "__main__":
    print("controllo Dow 30/7/2015 (nei moduli 47,42):", round(O[-1][1][T("2015-07-30")], 2)); ris = []
    for n, m, r, mod, s0, s1, sc, cap, fin, kb in O:
        e = R.CAL[R.CAL < T(s0)][-8]; dopo = R.CAL[R.CAL > T(s1)]; pm = m[e]; v = r[e] * kb; rap = min(cap, pm / (1 - sc) / r[e]); prem = rap * v / pm - 1; q = min(99, int(10000 / pm)); riga = []
        for a in (5, 7):
            x = dopo[a - 1]; spy = R.SPYT[x] / R.SPYT[e]; netto = fin * r[x] * kb * (1 - R.CR - R.SEC) / pm - 100 / (q * pm) - 1 - 6e-4; riga += [100 * (netto + 1 - spy)]
        ris.append(riga[0] if prem >= .03 else np.nan); print(f"{n:20s} entrata {e.date()} a {pm:.2f}, ricevuta {r[e]:.2f}, valore all'entrata {100*prem:+.1f}% {'presa' if prem >= .03 else 'NON presa'}; vendita {dopo[4].date()} a {r[dopo[4]]:.2f}: oltre lo SPY {riga[0]:+.1f}% (7a seduta {riga[1]:+.1f}%)")
    o = pd.read_csv(R.QUI / "operazioni.csv").oltre * 100; z = np.r_[o.values, [x for x in ris if x == x]]; print(f"tutte insieme: n {len(z)} media {z.mean():.2f}% t {z.mean()/(z.std(ddof=1)/len(z)**.5):.2f} sopra {(z>0).sum()}")
