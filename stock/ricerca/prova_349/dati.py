"""Dopo i simboli: serie uniche, cambi di nome, barre al minuto del primo giorno, aste, cedole, PFF e serie «vecchie» per il rimescolato.
Uso: python3 -m stock.ricerca.prova_349.dati   (si interrompe e riprende)"""
import json
import pandas as pd
from stock.ricerca.prova_349 import alpaca as A
from stock.ricerca.prova_349.indici import D
from stock.ricerca.prova_349.simboli import FATTI, SERIE

FINE = "2024-12-31"


def azioni(simboli, tipi):
    """Operazioni societarie di Alpaca, a gruppi di 50 simboli."""
    out = []
    for i in range(0, len(simboli), 50):
        tok = None
        while True:
            p = dict(symbols=",".join(simboli[i:i + 50]), types=tipi, start="2016-01-01", end=FINE, limit=1000, **({"page_token": tok} if tok else {}))
            j = A._una("v1/corporate-actions", p)
            for k, L in (j.get("corporate_actions") or {}).items(): out += [dict(x, genere=k) for x in L]
            tok = j.get("next_page_token")
            if not tok: break
    return out


def elenco():
    R = []
    for l in FATTI.open():
        x = json.loads(l)
        for nome in x["serie"]:
            d = pd.read_parquet(SERIE / f"{nome}.parquet")
            R.append(dict(chiave=nome, sim=nome.rsplit("_", 1)[0], primo=d.g.iloc[0], a8=pd.Timestamp(x["data"]), cik=x["cik"], nome=x["nome"], tipo=x["tipo"], costruito=x["costruito"],
                          c1=float(d.c.iloc[0]), v1=float(d.v.iloc[0]), asof=min(str((pd.Timestamp(x["data"]) + pd.Timedelta(days=45)).date()), FINE)))
    s = pd.DataFrame(R).sort_values(["a8", "chiave"])
    s = s.drop_duplicates("chiave").drop_duplicates(["primo", "c1", "v1"])          # la stessa serie con il nome di dopo
    return s.reset_index(drop=True)


def main():
    s = elenco()
    (D / "aste").mkdir(exist_ok=True)
    f = D / "cambi.json"
    if not f.exists(): f.write_text(json.dumps(azioni(sorted(set(s.sim)), "name_change")))
    primo_min = D / "minuti.jsonl"
    fatti = {json.loads(l)["chiave"] for l in primo_min.open()} if primo_min.exists() else set()
    with primo_min.open("a") as out:
        for r in s[~s.chiave.isin(fatti)].itertuples():
            L = A.minuti(r.sim, str(r.primo.date()), asof=r.asof)
            out.write(json.dumps(dict(chiave=r.chiave, n=len(L), dollari=sum(b["vw"] * b["v"] for b in L), prezzo=L[-1]["c"] if L else None)) + "\n"); out.flush()
    print("minuti fatti", flush=True)
    for r in s.itertuples():
        g = D / "aste" / f"{r.chiave}.json"
        if not g.exists(): g.write_text(json.dumps(A.aste(r.sim, asof=r.asof)))
    print("aste fatte", flush=True)
    vecchie(s)
    V = sorted(set(pd.read_parquet(D / "vecchie.parquet").sim))
    for k in V:
        g = D / "aste" / f"v_{k}.json"
        if not g.exists(): g.write_text(json.dumps(A.aste(k, asof="2016-01-08")))
    g = D / "cedole.json"
    if not g.exists(): g.write_text(json.dumps(azioni(sorted(set(s.sim) | set(V)) + ["PFF"], "cash_dividend")))
    g = D / "pff.parquet"
    if not g.exists(): A.giorni(["PFF"])["PFF"].to_parquet(g)
    g = D / "aste" / "PFF.json"
    if not g.exists(): g.write_text(json.dumps(A.aste("PFF")))
    print("cedole e PFF fatti", flush=True)
    print("fatto", len(s), flush=True)


def vecchie(s):
    """Privilegiati RADICE.PR* già quotati nella prima settimana del 2016 (per il rimescolato)."""
    g = D / "vecchie.parquet"
    if g.exists(): return
    t = D / "vecchie_radici.json"
    if not t.exists():
        b = pd.read_parquet(D.parent / "barre_tutte.parquet", columns=["simbolo", "data"])
        radici = sorted({x.split(".")[0] for x in b.simbolo[b.data <= "2016-01-08"].unique() if len(x.split(".")[0]) <= 4})
        S = [f"{x}.PR{y}" for x in radici for y in [""] + list("ABCDEFGHIJKLMNOP")]
        print("forme da provare", len(S), flush=True)
        trovati = {}
        for i in range(0, len(S), 400):
            for k, d in A.giorni(S[i:i + 400], "2016-01-04", "2016-01-08", asof="2016-01-08").items(): trovati[k] = float(d.c.median())
        t.write_text(json.dumps(trovati))
    buoni = [k for k, v in json.loads(t.read_text()).items() if 10 <= v <= 35]
    R = []
    for i in range(0, len(buoni), 5):
        for k, d in A.giorni(buoni[i:i + 5], asof="2016-01-08").items(): R.append(d[["g", "c"]].assign(sim=k))
    pd.concat(R).to_parquet(g)
    print("serie vecchie", len(buoni), flush=True)


if __name__ == "__main__":
    main()
