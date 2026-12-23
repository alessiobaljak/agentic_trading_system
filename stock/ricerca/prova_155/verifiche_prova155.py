"""Prove automatiche della 155. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_155.verifiche_prova155"""
import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_155 import prova as p

FINE = pd.Timestamp("2024-12-31")


def main():
    quote, y = p.carica()
    cal = y["SPY"].index
    T, Z, ob = p.segnali(quote, y)
    esiti = []

    def ok(nome, cond):
        esiti.append(bool(cond))
        print(("passa   " if cond else "FALLITA ") + nome)

    # 1. nessun dato dal 2025
    file_dati = list(p.DATI.glob("*.csv")) + [f for f in p.RIS.glob("*.csv") if f.name in ("rendimenti_giornalieri.csv", "z_mensile.csv", "z_settimanale.csv")]
    ok("nessun dato dal 2025 (dati e serie salvate)", all(pd.read_csv(f, index_col=0, parse_dates=True).index.max() <= FINE
                                                          for f in file_dati if len(pd.read_csv(f))))
    # 2. stima solo sul passato: z(m) uguale calcolato con i dati tagliati a P(m)
    buono = True
    for f in ("M", "W"):
        z = Z[f].dropna()
        for P in z.index[::37 if f == "M" else 97]:
            q = {s: v[:P] for s, v in quote.items()}
            z2 = p.z_resti(p.netto_di(q, T[f][T[f]["P"] <= P]))
            buono &= abs(z2.iloc[-1] - z[P]) < 1e-10 and z2.index[-1] == P
    ok("z(m) identico con i soli dati fino a P(m), mesi e settimane", buono)
    # 3. T0 non entra nel segnale: quote cambiate a caso da T0(m) in poi, z fino a P(m) invariato
    rng = np.random.default_rng(1)
    buono = True
    for f in ("M", "W"):
        z = Z[f].dropna()
        for i in (10, len(z) // 2, len(z) - 3):
            P = z.index[i]
            T0 = T[f].set_index("P").loc[P, "T0"]
            q = {s: v.copy() for s, v in quote.items()}
            for s in q:
                q[s].loc[T0:] *= rng.uniform(0.2, 5, len(q[s].loc[T0:]))
            z2 = p.z_resti(p.netto_di(q, T[f]))
            buono &= np.allclose(z2[:P].dropna(), z[:P], atol=1e-12)
    ok("le quote da T0 in poi non cambiano il segnale di quel mese o settimana", buono)
    # 4. z contro un secondo calcolo (matrici)
    n = p.netto_di(quote, T["M"]).to_numpy()
    m = len(n) - 5
    X = np.c_[np.ones(m), n[:m]]
    beta = np.linalg.lstsq(X, n[1:m + 1], rcond=None)[0]
    r = n[1:m + 1] - X @ beta
    ok("z rifatto con le matrici", abs(r[-1] / r.std(ddof=1) - Z["M"].iloc[m]) < 1e-10)
    # 5. conto: quota 1 = SPY; V1 rifatta a parte mese per mese (stessi costi)
    r_spy, r_sso, c = y["SPY"].pct_change(), y["SSO"].pct_change(), contanti_giornalieri(cal)
    uno = pd.Series(1.0, index=ob["V1"].index)
    x = p.simula(cal, r_spy, r_sso, c, uno, "2016-01-01", "2024-12-31", con_costi=False)[0]
    ok("quota 1 senza costi = SPY", np.allclose(x, r_spy.reindex(x.index), atol=1e-12))
    x = p.simula(cal, r_spy, r_sso, c, ob["V1"], "2016-01-01", "2024-12-31")[0]
    e = ob["V1"]
    ordini = e[(e.index >= "2015-12-31") & (e.index <= "2024-12-31")]
    V, ha = 1.0, np.zeros(2)
    for k, (T0, q) in enumerate(ordini.items()):
        w = np.array([q, 0.0] if q <= 1 else [2 - q, q - 1])
        costo = 0.0
        for _ in range(8):
            d = w * (V - costo) - ha
            costo = np.abs(d) @ np.array([0.0002, 0.0005]) + np.maximum(-d, 0).sum() * p.SEC
        V -= costo
        ha = w * V
        cassa = V - ha.sum()
        fine = ordini.index[k + 1] if k + 1 < len(ordini) else FINE
        for t in cal[(cal > T0) & (cal <= fine)]:
            ha = ha * (1 + np.array([r_spy[t], r_sso[t]]))
            cassa *= 1 + c[t]
            V = ha.sum() + cassa
    ok("V1 rifatta a parte: stesso valore finale (scarto sotto 1e-7)", abs(V / np.prod(1 + x) - 1) < 1e-7)
    # 6. prezzi futuri cambiati: i rendimenti prima non cambiano
    D = pd.Timestamp("2020-06-30")
    r2, s2 = r_spy.copy(), r_sso.copy()
    r2[r2.index > D] += 0.01
    s2[s2.index > D] += 0.02
    x2 = p.simula(cal, r2, s2, c, ob["V1"], "2016-01-01", "2024-12-31")[0]
    ok("prezzi dopo una data cambiati: conto prima invariato", np.allclose(x[:D], x2[:D], atol=1e-14))
    # 7. quote dentro i limiti e tutte le varianti registrate
    ok("quote fra 0,5 e 1,5", all(o.between(0.5 - 1e-12, 1.5 + 1e-12).all() for o in ob.values()))
    reg = pd.read_csv(p.REGISTRO)
    ok("le 6 varianti registrate sui tre periodi", all(((reg.variante == v) & (reg.periodo == per)).any() for v in p.VARIANTI for per in p.PERIODI))
    print(f"{sum(esiti)} su {len(esiti)} passano")


if __name__ == "__main__":
    main()
