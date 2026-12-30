"""Prova 244: ora di accettazione e settore dall'intestazione del deposito, solo per i casi che passano un filtro largo sui prezzi (al massimo 1 richiesta al secondo alla SEC)."""
import re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_244.casi import D, UA, candidati

FILE = D / "intestazioni.csv"


def larghi(d, p):
    """d: barre (caso, serie, g, c_r, v). Casi con almeno una seduta vicino al deposito con prezzo >= 4,5 e controvalore mediano >= 0,8 milioni."""
    d = d[d.v > 0].sort_values(["caso", "serie", "g"]).copy()
    d["med"] = (d.c_r * d.v).groupby([d.caso, d.serie]).transform(lambda s: s.rolling(20, min_periods=1).median())
    dep = p.depositato.reindex(d.caso).to_numpy(); scarto = (d.g - dep).dt.days
    return set(d.caso[(scarto >= -7) & (scarto <= 6) & (d.c_r >= 4.5) & (d.med >= 8e5)])


SEC = requests.Session(); SEC.headers.update(UA)
_ultima = [0.0]


def testa(url):
    for k in range(5):
        time.sleep(max(0, _ultima[0] + 1.02 - time.time())); _ultima[0] = time.time()
        try: r = SEC.get(url, timeout=60)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code in (403, 429): raise RuntimeError(f"SEC ferma le richieste: {r.status_code} {url}")
        if r.status_code != 200: time.sleep(3 * (k + 1)); continue
        return r.content[:30000].decode("latin-1")
    raise RuntimeError(f"SEC non risponde: {url}")


def main():
    p, x = candidati(); fatti = set(pd.read_csv(FILE).caso) if FILE.exists() else set(); visti = set()
    if not FILE.exists(): FILE.write_text("caso,accettato,settore\n")
    while True:
        finito = (D / "casi_barre.parquet").exists()
        nuovi = [D / "casi_barre.parquet"] if finito else [f for f in (D / "pezzi").glob("*.parquet") if f.name not in visti]
        for f in nuovi:
            try: d = pd.read_parquet(f, columns=["caso", "serie", "g", "c_r", "v"])
            except Exception: continue                             # pezzo cancellato nel frattempo
            for c in sorted(larghi(d, p) - fatti):
                t = testa("https://www.sec.gov/Archives/" + p.file[c])
                a = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t); s = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:[^\[\n]*\[(\d{4})\]", t)
                assert a, (c, p.file[c])
                with open(FILE, "a") as o: o.write(f"{c},{a.group(1)},{s.group(1) if s else ''}\n")
                fatti.add(c)
                if len(fatti) % 200 == 0: print(len(fatti), flush=True)
            visti.add(f.name)
        if finito: break
        time.sleep(30)
    print("FINITO", len(fatti))


if __name__ == "__main__":
    main()
