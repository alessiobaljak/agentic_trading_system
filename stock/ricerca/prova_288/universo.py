"""Universo di ogni 31 marzo (2016-2024), attivo totale e nomi SEC delle società scelte. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_288.universo  (poi: ... universo nomi  per i nomi passati dalla SEC)"""
import glob, json, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.serie_complete import barre, attacca_serie

QUI = Path(__file__).parent; TAB = QUI / "tabelle"
D = QUI.parent / "dati"; P = D / "p288"
FONDI = r"(?i)\bETFs?\b|\bETNs?\b|iShares|SPDR|ProShares|Direxion|Index Fund"
ANNI = range(2016, 2025)


def conti():
    q = [pd.read_parquet(f, columns=["cik", "name", "sic", "form", "tag", "ddate", "qtrs", "uom", "value", "accettato"]) for f in sorted(glob.glob(str(D / "conti" / "*.parquet")))]
    d = pd.concat(q, ignore_index=True)
    d = d[d.form.str.startswith(("10-K", "10-Q"))]
    nomi = d[["cik", "name"]].drop_duplicates()
    a = d[(d.tag == "Assets") & (d.uom == "USD") & (d.qtrs == 0) & (d.value > 0)].copy()
    a["ddate"] = pd.to_datetime(a.ddate.astype(str), format="%Y%m%d")
    return a[["cik", "sic", "ddate", "value", "accettato", "name"]], nomi


def universo():
    b = barre(["col", "simbolo", "data", "c_r", "dollari"])
    giorni = pd.DatetimeIndex(sorted(b.data.unique()))
    tit = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False)
    fondi = set(tit.simbolo[tit.nome.str.contains(FONDI, regex=True)])
    A, nomi = conti()
    righe = []
    for anno in ANNI:
        k = giorni[giorni <= pd.Timestamp(anno, 3, 31)]
        g, primi = k[-1], k[-min(63, len(k))]          # nel 2016 i giorni dal 4/1 sono 61
        x = b[(b.data >= primi) & (b.data <= g)]
        u = x.groupby(["col", "simbolo"], as_index=False).dollari.sum()
        oggi = x[x.data == g][["col", "c_r"]]
        u = u.merge(oggi, on="col")
        u = u[(u.c_r > 5) & ~u.simbolo.isin(fondi)]
        u = attacca_serie(u.assign(data=g))
        u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64")
        fine = pd.Timestamp(anno, 3, 31, 23, 59, 59)
        a = A[(A.accettato <= fine) & (A.ddate >= pd.Timestamp(anno, 3, 31) - pd.DateOffset(months=18))]
        a = a.sort_values(["cik", "ddate", "accettato"]).groupby("cik").tail(1)
        u = u.merge(a[["cik", "value", "sic", "name", "ddate"]], on="cik", how="inner")
        u = u[~u.sic.isin(["6770", "6221", "6726"])]
        u = u.sort_values("dollari", ascending=False).drop_duplicates("cik").head(1000)
        righe.append(u.assign(anno=anno, giorno=g).rename(columns={"value": "attivo", "name": "nome"}))
    U = pd.concat(righe, ignore_index=True)
    U.to_parquet(P / "universo.parquet", index=False)
    nomi[nomi.cik.isin(set(U.cik))].to_csv(P / "nomi_bilanci.csv", index=False)
    print("per anno", U.groupby("anno").size().to_dict()); print("società diverse", U.cik.nunique())


def nomi_sec():
    """Nome di oggi e nomi passati dalla SEC, una richiesta ogni 2 secondi."""
    U = pd.read_parquet(P / "universo.parquet", columns=["cik"])
    f = P / "nomi_sec.jsonl"
    fatti = {json.loads(x)[0] for x in f.read_text().splitlines()} if f.exists() else set()
    s = requests.Session(); s.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
    for c in sorted(set(int(x) for x in U.cik) - fatti):
        time.sleep(2)
        r = s.get(f"https://data.sec.gov/submissions/CIK{c:010d}.json", timeout=60)
        if r.status_code == 404:
            riga = [c, []]
        else:
            r.raise_for_status(); j = r.json()
            riga = [c, [j.get("name")] + [z.get("name") for z in j.get("formerNames", []) if str(z.get("from", ""))[:4] <= "2024"]]
        with open(f, "a") as h:
            h.write(json.dumps(riga) + "\n")
    print("nomi SEC fatti")


if __name__ == "__main__":
    TAB.mkdir(exist_ok=True)
    nomi_sec() if sys.argv[1:] == ["nomi"] else universo()
