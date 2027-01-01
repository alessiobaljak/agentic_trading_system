"""Prova 322, controlli 2 e 3. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_322.controlli scegli | testo | verifica | controllo3
Il controllo 2 rilegge l'archivio a pezzi in memoria e tiene solo il titolo e il testo dei 50 articoli estratti (file di passaggio in dati/p322/tmp, poi cancellato)."""
import csv, io, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_322 import dati as D
from stock.ricerca.prova_139.scarica import Flusso, BASE

QUI, P = D.QUI, D.P
TMP = P / "tmp"
SEME = 322


def scegli():
    n = pd.read_parquet(P / "notizie.parquet")
    k = n.groupby("url").sim.size()
    n = n[n.url.isin(k.index[k.between(2, 5)]) & (n.g <= "2023-12-31")]
    T = pd.read_parquet(P / "coppie.parquet")
    u = set(pd.read_parquet(P / "universo.parquet", columns=["col"]).col)
    T = T[T.a.isin(u) | T.b.isin(u)]
    c = T[["sa", "sb"]].drop_duplicates().sort_values(["sa", "sb"]).reset_index(drop=True)
    rng = np.random.default_rng(SEME)
    R = []
    for i in rng.choice(len(c), 50, replace=False):
        a, b = c.sa[i], c.sb[i]
        com = np.intersect1d(n.url[n.sim == a].to_numpy(), n.url[n.sim == b].to_numpy())
        R.append(dict(a=a, b=b, url=int(com[rng.integers(len(com))]), comuni=len(com)))
    d = pd.DataFrame(R)
    d["url"] = d.url.astype("uint64") if d.url.dtype != object else d.url
    TMP.mkdir(parents=True, exist_ok=True)
    d.to_csv(TMP / "coppie50.csv", index=False)
    voluti = set(d.url.astype("uint64"))
    trovati = {}
    for x in pd.read_csv(D.NOTIZIE, usecols=["Url"], dtype=str, chunksize=1_000_000):
        x = x.dropna()
        h = pd.util.hash_pandas_object(x.Url, index=False)
        k = h.isin(voluti)
        trovati.update(zip(x.Url[k], h[k].astype("uint64").astype(str)))
    (TMP / "indirizzi.json").write_text(json.dumps(trovati))
    print("coppie", len(d), "indirizzi trovati", len(trovati))


def testo():
    voluti = json.loads((TMP / "indirizzi.json").read_text())
    csv.field_size_limit(2**31 - 1)
    flusso = Flusso(BASE + "nasdaq_exteral_data.csv")
    t = io.TextIOWrapper(io.BufferedReader(flusso, 1 << 20), encoding="utf-8", errors="replace", newline="")
    r = csv.reader(t)
    intest = next(r)
    iu, it, ia = (intest.index(c) for c in ("Url", "Article_title", "Article"))
    presi = {}
    for n, riga in enumerate(r):
        if len(riga) == len(intest) and riga[iu] in voluti:
            v = presi.setdefault(voluti[riga[iu]], {"url": riga[iu], "titolo": riga[it], "testo": ""})
            if len(riga[ia]) > len(v["testo"]):
                v["testo"] = riga[ia]
        if n % 2_000_000 == 0:
            print(n, round(flusso.pos / 1e9, 1), "GB, presi", len(presi), flush=True)
    (TMP / "testi50.json").write_text(json.dumps(presi))
    print("fatto", len(presi))


def nome_corto(nome):
    x = re.split(r"(?i)\b(Common|Class|Ordinary|Incorporated|Inc|Corporation|Corp|Company|Co|Ltd|Limited|plc|Holdings?|Group|Trust|N\.V|S\.A)\b\.?", str(nome))[0]
    p = re.sub(r"[,()]", " ", x.replace("The ", "")).split()
    return " ".join(p[:2]) if p and len(p[0]) <= 3 else (p[0] if p else "")


def verifica():
    d = pd.read_csv(TMP / "coppie50.csv", keep_default_na=False)
    T = json.loads((TMP / "testi50.json").read_text())
    t = pd.read_csv(D.D / "titoli_alpaca.csv", keep_default_na=False)
    nomi = {D.pulito(s): n for s, n in zip(t.simbolo, t.nome)}
    R = []
    for r in d.itertuples():
        a = T.get(str(r.url))
        tutto = (a["titolo"] + " " + a["testo"]) if a else ""
        esito = []
        for s in (r.a, r.b):
            per_sim = bool(re.search(rf"(?<![A-Za-z]){re.escape(s)}(?![A-Za-z])" if len(s) > 2 else rf"[(:]\s*{re.escape(s)}\s*[),]", tutto))
            nc = nome_corto(nomi.get(s, ""))
            per_nome = bool(nc) and len(nc) > 2 and bool(re.search(rf"(?<![A-Za-z]){re.escape(nc)}(?![A-Za-z])", tutto, re.I))
            esito.append("simbolo" if per_sim else "nome" if per_nome else "no")
        R.append(dict(a=r.a, b=r.b, in_a=esito[0], in_b=esito[1], insieme="no" not in esito, titolo=(a or {}).get("titolo", "")[:90], url=(a or {}).get("url", ""), lunghezza=len((a or {}).get("testo", ""))))
    v = pd.DataFrame(R)
    v.to_csv(QUI / "controllo2.csv", index=False)
    print("insieme", int(v.insieme.sum()), "su", len(v))
    print(v[~v.insieme][["a", "b", "in_a", "in_b", "lunghezza", "titolo"]].to_string(index=False))


def controllo3():
    u = pd.read_parquet(P / "universo.parquet", columns=["data", "col"])
    T = pd.read_parquet(P / "coppie.parquet", columns=["a", "b", "mese"])
    l = pd.concat([T[["a", "mese"]].rename(columns={"a": "col"}), T[["b", "mese"]].rename(columns={"b": "col"})]).drop_duplicates()
    u["mese"] = u.data.dt.strftime("%Y-%m")
    z = u.merge(l, on=["col", "mese"])
    fine = D.barre().groupby("col").data.max()
    usciti = set(fine.index[fine < pd.Timestamp("2024-12-20")])
    a, b = set(u.col) & usciti, set(z.col) & usciti
    r = dict(titoli_universo=int(u.col.nunique()), usciti_universo=len(a), usciti_con_collegati=len(b), titoli_con_collegati=int(z.col.nunique()),
             quota_caso_titolo_con_collegati=round(len(z) / len(u), 3))
    (QUI / "controllo3.json").write_text(json.dumps(r, indent=1))
    print(r)


if __name__ == "__main__":
    {"scegli": scegli, "testo": testo, "verifica": verifica, "controllo3": controllo3}[sys.argv[1]]()
