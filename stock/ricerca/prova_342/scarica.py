"""Prova 342: ricerca a testo pieno della SEC (2016-2024) e testo dei comunicati. Si può interrompere e rifare: riprende dai file già scritti.
Al massimo una richiesta ogni 2 secondi. Uso: python3 -m stock.ricerca.prova_342.scarica cerca | testi"""
import gzip, json, re, sys, time, html
import pandas as pd, requests
from stock.ricerca.prova_342.comune import D, UA, calendario, barre, serie_di

FRASI = {"consigliere": ['"resigned from the board" "effective immediately"', '"resigned as a director" "effective immediately"',
                         '"resign from the board" "effective immediately"', '"resignation from the board" "effective immediately"'],
         "finanza": ['"resigned" "effective immediately" "Chief Financial Officer"']}
S = requests.Session(); S.headers.update(UA)
_ultima = [0.0]


def chiedi(url, **par):
    for k in range(12):
        time.sleep(max(0, _ultima[0] + 2.0 - time.time())); _ultima[0] = time.time()
        try:
            r = S.get(url, params=par or None, timeout=90)
        except requests.RequestException:
            time.sleep(5 + 5 * k); continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        print("errore", r.status_code, "riprovo", flush=True); time.sleep(10 + 10 * k)
    raise RuntimeError("SEC non risponde: " + url)


def cerca():
    c = D / "ricerca"; c.mkdir(parents=True, exist_ok=True)
    for gruppo, frasi in FRASI.items():
        for i, q in enumerate(frasi):
            for anno in range(2016, 2025):
                f = c / f"{gruppo}_{i}_{anno}.csv"
                if f.exists():
                    continue
                righe, da = [], 0
                while True:
                    j = chiedi("https://efts.sec.gov/LATEST/search-index", q=q, forms="8-K", dateRange="custom", startdt=f"{anno}-01-01", enddt=f"{anno}-12-31", **{"from": da}).json()
                    h = j["hits"]
                    assert h["total"]["relation"] == "eq" and h["total"]["value"] < 10000, h["total"]
                    for x in h["hits"]:
                        s = x["_source"]
                        righe.append((s["adsh"], int(s["ciks"][0]), len(s["ciks"]), s["file_date"], ",".join(s.get("items") or []), s.get("form"), x["_id"]))
                    da += len(h["hits"])
                    if da >= h["total"]["value"]:
                        break
                    assert h["hits"], "frase non scaricata per intero"
                pd.DataFrame(righe, columns=["adsh", "cik", "n_cik", "giorno", "voci", "tipo", "id"]).to_csv(f, index=False)
                print(gruppo, i, anno, len(righe), flush=True)


def elenco():
    """I depositi trovati, con la voce 5.02 e senza le voci escluse."""
    T = pd.concat([pd.read_csv(f, dtype={"voci": str}).assign(gruppo=f.name.split("_")[0]) for f in sorted((D / "ricerca").glob("*.csv"))])
    T = T[(T.tipo == "8-K")]
    gr = T.groupby("adsh").gruppo.agg(lambda s: "+".join(sorted(set(s))))
    T = T.drop_duplicates("adsh").drop(columns="gruppo").merge(gr.rename("gruppo"), on="adsh")
    voci = T.voci.fillna("").str.split(",").map(set)
    return T[voci.map(lambda v: "5.02" in v and not v & {"1.01", "2.01", "5.01", "5.07"})].copy()


def candidati():
    """Prima cernita larga sui prezzi (solo prezzi e scambi, nessun rendimento): quella esatta viene dopo, con l'ora del deposito."""
    V = elenco(); K = calendario(); B = barre()
    V["giorno"] = pd.to_datetime(V.giorno).astype("datetime64[ns]")
    V = V[V.giorno >= K[0]]
    i = K.searchsorted(V.giorno, side="left")
    V["seduta_prima"] = K[(i - 1).clip(0)]
    out = []
    for passo in (0, 5):                  # due giorni di riferimento, larghi: deposito e una settimana dopo
        V["g2"] = K[(i + passo - 1).clip(0, len(K) - 1)]
        m = serie_di(V, B, K, g="g2")
        out.append(m[(m.c_r >= 4) & (m.med >= 3e6)].adsh)
    return V[V.adsh.isin(pd.concat(out))].sort_values("giorno")


def pulisci(t):
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", t)
    t = re.sub(r"(?is)<ix:header>.*?</ix:header>", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|table|h\d)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</td>", " ", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = html.unescape(t).replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def testi():
    V = candidati()
    V.to_csv(D / "candidati.csv", index=False)
    c = D / "testi"; c.mkdir(exist_ok=True)
    da_fare = [x for x in V.itertuples() if not (c / f"{x.adsh}.json.gz").exists()]
    print("candidati", len(V), "da scaricare", len(da_fare), flush=True)
    for n, x in enumerate(da_fare):
        url = f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.adsh.replace('-', '')}/{x.adsh}.txt"
        r = chiedi(url)
        if r is None:
            out = {"manca": True}
        else:
            t = r.text
            ora = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t)
            doc = re.findall(r"(?s)<DOCUMENT>\s*<TYPE>8-K\s.*?<TEXT>(.*?)</TEXT>", t)
            out = {"ora": ora.group(1) if ora else None, "testo": pulisci(doc[0])[:200000] if doc else None}
        with gzip.open(c / f"{x.adsh}.json.gz", "wt") as h:
            json.dump(out, h)
        if n % 100 == 0:
            print(n, "su", len(da_fare), flush=True)
    print("fatto", flush=True)


if __name__ == "__main__":
    {"cerca": cerca, "testi": testi}[sys.argv[1]]()
