"""Prova 295: pannello dei prezzi, universo, indice dei 10-K, ricerca nel testo, candidati. Nessun rendimento della strategia. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_295.dati pannello | indice | cerca | candidati"""
import gzip, io, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_295")
BASE = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = BASE / "p295"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PAUSA = 2.0
_ultima = [0.0]
FONDI = re.compile(r"\b(ETF|ETFs|ETN|ETNs|ProShares|Direxion|iShares|SPDR|Fund|Funds|Index)\b", re.I)
NON_COMUNI = re.compile(r"\b(Warrants?|Units?|Rights?|Preferred|Notes|Debentures)\b", re.I)


def prendi(url):
    """Una richiesta alla SEC ogni 2 secondi al massimo, con ripetizione sugli errori passeggeri."""
    for k in range(12):
        time.sleep(max(0, _ultima[0] + PAUSA - time.time())); _ultima[0] = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=90)
        except requests.RequestException:
            time.sleep(5 + 3 * k); continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        time.sleep(5 + 5 * k if r.status_code != 429 else 60)
    raise RuntimeError(f"SEC non risponde: {url} {r.status_code}")


def calendario():
    s = pd.read_csv(BASE / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def pannello():
    """Tavole giorni x serie (col): c (chiusura corretta), o, raw, dol; e le serie ammesse con il loro cik per giorno."""
    cal = calendario(); K = cal.index
    p = barre(); p = p[p.data.isin(K) & (p.data <= FINE)]
    nome = p.groupby("col").simbolo.last()
    al = pd.read_csv(BASE / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    nomi = al.reindex(nome.values).fillna("").to_numpy()
    esclusi = set(pd.read_csv(BASE.parent / "prova_272" / "fondi_esclusi.csv", keep_default_na=False).simbolo)
    via = np.array([bool(FONDI.search(n) or NON_COMUNI.search(n)) or s in esclusi for s, n in zip(nome.values, nomi)])
    p = p[p.col.isin(set(nome.index[~via]))]
    L = attacca_serie(p[["data", "col"]].reset_index(drop=True))
    p = p.assign(cik=L.cik.to_numpy())
    T = {k: p.pivot(index="data", columns="col", values=v).reindex(K).sort_index(axis=1).astype("float64") for k, v in (("c", "c_a"), ("o", "o_a"), ("raw", "c_r"), ("dol", "dollari"))}
    T["cik"] = p.pivot(index="data", columns="col", values="cik").reindex(K).reindex(columns=T["c"].columns).astype("float64")
    R = pd.read_csv(ELENCO, keep_default_na=False); colonne = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in T["c"].columns[[x.split("~")[0] == {"UTX": "RTX"}.get(s, s) for x in T["c"].columns]]:
            if T["raw"].at[g, c] > 0:
                colonne.setdefault(s, c)
    cc = pd.DataFrame({s: T["c"][c] for s, c in colonne.items()}); oo = pd.DataFrame({s: T["o"][c] for s, c in colonne.items()})
    cc, oo = correggi(cc, oo)
    for s, c in colonne.items():
        T["c"][c] = cc[s]; T["o"][c] = oo[s]
    D.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(T, D / "pannello.pkl")
    print("giorni", len(K), "serie", T["c"].shape[1], "dal", K[0].date(), "al", K[-1].date())


def indice():
    """Tutti i 10-K e 10-KT originali dal 2012 al 2024 (indice trimestrale della SEC)."""
    R = []
    for y in range(2012, 2025):
        for q in range(1, 5):
            r = prendi(f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/master.gz")
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                x = riga.split("|")
                if len(x) == 5 and x[2] in ("10-K", "10-KT", "10-K405"):
                    R.append((int(x[0]), x[2], x[3], x[4].split("/")[-1][:-4]))
        print(y, len(R), flush=True)
    d = pd.DataFrame(R, columns=["cik", "form", "data", "adsh"]); d["data"] = pd.to_datetime(d.data)
    d = d[d.data <= FINE]
    d.to_parquet(D / "indice.parquet")


def pagina(url):
    for k in range(10):
        r = prendi(url)
        j = r.json()
        if "hits" in j:
            return j["hits"]
        time.sleep(5)
    raise RuntimeError(url)


def cerca():
    """Ricerca nel testo, mese per mese dal 2014: documenti dei 10-K con la frase."""
    (D / "cerca").mkdir(parents=True, exist_ok=True)
    base = "https://efts.sec.gov/LATEST/search-index?q=%22{q}%22&forms=10-K&dateRange=custom&startdt={a}&enddt={b}&from={n}"
    for nome, q in (("raise", "raise%20substantial%20doubt%20about"), ("raises", "raises%20substantial%20doubt%20about")):
        for y in range(2014, 2025):
            f = D / "cerca" / f"{nome}_{y}.parquet"
            if f.exists():
                continue
            R = []
            for m in range(1, 13):
                a = pd.Timestamp(y, m, 1); b = a + pd.offsets.MonthEnd(1); n = 0
                while True:
                    h = pagina(base.format(q=q, a=a.date(), b=b.date(), n=n))
                    assert h["total"]["value"] < 10000
                    for x in h["hits"]:
                        s = x["_source"]
                        for c in s["ciks"]:
                            R.append((int(c), s["form"], s["file_date"], x["_id"], s.get("file_type"), s["adsh"], (s.get("sics") or [""])[0], (s.get("display_names") or [""])[0]))
                    n += len(h["hits"])
                    if not h["hits"] or n >= h["total"]["value"]:
                        break
            d = pd.DataFrame(R, columns=["cik", "form", "data", "id", "tipo", "adsh", "sic", "nome"]).drop_duplicates(["cik", "id"])
            assert d.data.max() <= "2024-12-31"
            d.to_parquet(f); print(nome, y, len(d), flush=True)


def trovati():
    d = pd.concat([pd.read_parquet(f) for f in sorted((D / "cerca").glob("*.parquet"))]).drop_duplicates(["cik", "id"])
    d = d[d.form.isin(["10-K", "10-KT"])].copy(); d["data"] = pd.to_datetime(d.data)
    return d


def filtri(T):
    """Universo giorno per giorno: tavola booleana giorni x serie (chiusura >= 3 $, mediana 60 sedute >= 1 milione, società nota quel giorno)."""
    med = T["dol"].rolling(60, min_periods=20).median()
    ok = (T["raw"] >= 3) & (med >= 1e6) & T["cik"].notna()
    return ok, med


def sic_no():
    s = pd.read_csv(BASE / "sec_sic.csv"); out = set(s.cik[s.sic.isin([6770, 6221])].astype(int))
    d = trovati(); out |= set(d.cik[d.sic.astype(str).isin(["6770", "6221"])])
    return out


def candidati():
    """10-K con la frase, di società che il giorno prima del deposito hanno una serie nell'universo."""
    T = pd.read_pickle(D / "pannello.pkl"); K = T["c"].index
    ok, med = filtri(T)
    g = ok.stack(); g = g[g].index.to_frame(index=False); g.columns = ["giorno", "col"]
    g["cik"] = [int(x) for x in T["cik"].stack().reindex(pd.MultiIndex.from_frame(g[["giorno", "col"]])).to_numpy()]
    g["med"] = med.stack().reindex(pd.MultiIndex.from_frame(g[["giorno", "col"]])).to_numpy()
    g = g.sort_values("med", ascending=False).drop_duplicates(["giorno", "cik"])
    d = trovati(); no = sic_no()
    f = d.groupby(["cik", "adsh", "data"], as_index=False).size()
    f = f[~f.cik.isin(no) & (f.data >= K[20])]
    i = K.searchsorted(f.data.to_numpy()) - 1                       # seduta prima del deposito
    f = f.assign(giorno=K[i])
    c = f.merge(g, on=["giorno", "cik"]).drop(columns="size")
    c.to_parquet(D / "candidati.parquet")
    print("depositi trovati", d.adsh.nunique(), "| candidati nell'universo", len(c), c.data.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    {"pannello": pannello, "indice": indice, "cerca": cerca, "candidati": candidati}[sys.argv[1]]()
