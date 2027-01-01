"""Prova 333, primo passo: 300 moduli a caso (seme 333) di società nell'universo al deposito, più il modulo dell'anno prima. Nessun rendimento.
python3 -m stock.ricerca.prova_333.campione lista | esito"""
import json, sys
import numpy as np, pandas as pd

from stock.ricerca.prova_333.comune import DATI, D, QUI
from stock.ricerca.prova_333 import dati
from stock.ricerca.prova_333.estrai import record


def indice_moduli():
    m = pd.concat([pd.read_parquet(D / "def14a_2015.parquet"), pd.read_parquet(DATI / "p327" / "def14a.parquet")])
    return m.drop_duplicates(["cik", "data"]).sort_values(["data", "cik"]).reset_index(drop=True)


def nell_universo(G, m):
    """Per ogni modulo: la società aveva una serie nell'universo alla seduta del deposito (o alla prima del 2016)."""
    K, U, cik = G["K"], G["U"], G["cik"]; out = np.zeros(len(m), bool); memo = {}
    for i, x in enumerate(m.itertuples()):
        v = max(int(K.searchsorted(x.data, side="right")) - 1, 20)
        if v not in memo: memo[v] = set(cik[v, U[v]]) - {0}
        out[i] = x.cik in memo[v]
    return out


def precedente(m, x):
    p = m[(m.cik == x.cik) & (m.data <= x.data - pd.Timedelta(270, "D")) & (m.data >= x.data - pd.Timedelta(460, "D"))]
    return None if p.empty else p.iloc[(p.data - (x.data - pd.Timedelta(364, "D"))).abs().argmin()]


def lista():
    G = dati.carica(); m = indice_moduli()
    m["universo"] = nell_universo(G, m); m.to_parquet(D / "moduli.parquet", index=False)
    b = m[m.universo & (m.data >= "2016-01-01")]
    s = b.sample(300, random_state=333)
    pr = [precedente(m, x) for x in s.itertuples()]
    s[["cik", "data", "percorso"]].to_parquet(D / "campione.parquet", index=False)
    tutti = pd.concat([s, pd.DataFrame([p for p in pr if p is not None])])[["cik", "data", "percorso"]].drop_duplicates("percorso")
    tutti.to_parquet(D / "lista_campione.parquet", index=False)
    print("moduli", len(m), "di società nell'universo 2016-2024", len(b), "| campione 300, con l'anno prima", sum(p is not None for p in pr), "| da scaricare", len(tutti))


def testi():
    R = {}
    for r in (D / "testi.jsonl").open():
        try: x = json.loads(r); R[x["percorso"]] = x
        except ValueError: pass
    return R


def leggi(T, percorso, deposito):
    x = T.get(percorso)
    if x is None: return pd.NaT, 0, False, False
    d, p = record(x["testo"], x["testa"], deposito)
    return d, p, x["annuali"] >= max(1, x["speciali"]) or x["annuali"] >= 3, True


def esito():
    m = indice_moduli(); T = testi(); R = []
    for x in pd.read_parquet(D / "campione.parquet").itertuples():
        d, p, ann, c = leggi(T, x.percorso, x.data)
        y = precedente(m, x); r = dict(cik=x.cik, deposito=x.data, percorso=x.percorso, scaricato=c, annuale=ann, record=d, punti=p)
        if y is not None:
            d0, p0, ann0, c0 = leggi(T, y.percorso, y.data); r.update(percorso_prima=y.percorso, annuale_prima=ann0, record_prima=d0)
        R.append(r)
    r = pd.DataFrame(R); r["errore_giorni"] = (r.record_prima + pd.Timedelta(364, "D") - r.record).dt.days
    r.to_csv(QUI / "campione300.csv", index=False)
    q = r.dropna(subset=["errore_giorni"]); a = q[q.annuale & q.annuale_prima.astype(bool)]
    print("scaricati", int(r.scaricato.sum()), "| data letta", int(r.record.notna().sum()), "di 300 =", round(r.record.notna().mean(), 3))
    print("coppie con le due date lette", len(q), "| entro 5 giorni", round((q.errore_giorni.abs() <= 5).mean(), 3), "| solo assemblee annuali", len(a), round((a.errore_giorni.abs() <= 5).mean(), 3))
    print("errore in giorni: mediana", q.errore_giorni.median(), "quantili 10-25-75-90", q.errore_giorni.quantile([.1, .25, .75, .9]).tolist(), "| entro 5 su tutti i 300", round((q.errore_giorni.abs() <= 5).sum() / 300, 3))


if __name__ == "__main__":
    lista() if sys.argv[1] == "lista" else esito()
