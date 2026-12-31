"""Prova 315: universo di ogni marzo (2016-2024), beni totali, settore e nomi SEC. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_315.universo      (universo)
     python3 -m stock.ricerca.prova_315.universo nomi (nomi di oggi e passati dalla SEC, una richiesta ogni 2 secondi)"""
import json, sys, time
import pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.prova_288.universo import conti, FONDI          # codice riusato
from stock.ricerca.dati_comuni import DATI

D = DATI / "p315"
ANNI = range(2016, 2025)


def barre(colonne=None):
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=colonne)
    return b


def universo():
    b = barre(["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.dollari > 0) & (b.data <= "2024-12-31")]              # via le barre a volume zero
    giorni = pd.DatetimeIndex(sorted(b.data.unique()))
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    fondi = set(tit.simbolo[tit.nome.str.contains(FONDI, regex=True)])
    A, nomi = conti()
    righe = []
    for anno in ANNI:
        k = giorni[giorni <= pd.Timestamp(anno, 3, 31)]
        g, primi = k[-1], k[-min(63, len(k))]
        x = b[(b.data >= primi) & (b.data <= g)]
        u = x.groupby(["col", "simbolo"], as_index=False).dollari.sum()
        u["dollari"] /= x.data.nunique()
        u = u.merge(x[x.data == g][["col", "c_r"]], on="col")
        u = u[(u.c_r >= 5) & ~u.simbolo.isin(fondi)]
        u = attacca_serie(u.assign(data=g), L=L)
        u = u[u.cik.notna()].copy()
        u["cik"] = u.cik.astype("int64")
        fine = g + pd.Timedelta(hours=16)                          # solo bilanci depositati prima della chiusura del giorno della scelta
        a = A[(A.accettato <= fine) & (A.ddate >= g - pd.DateOffset(months=18))]
        a = a.sort_values(["cik", "ddate", "accettato"]).groupby("cik").tail(1)
        u = u.merge(a[["cik", "value", "sic", "name", "ddate"]], on="cik", how="inner")
        u = u[~u.sic.isin(["6770", "6221", "6726"])]
        u = u.sort_values("dollari", ascending=False).drop_duplicates("cik").head(1000)
        righe.append(u.assign(anno=anno, giorno=g).rename(columns={"value": "attivo", "name": "nome"}))
    U = pd.concat(righe, ignore_index=True)
    U.to_parquet(D / "universo.parquet", index=False)
    nomi[nomi.cik.isin(set(U.cik))].to_csv(D / "nomi_bilanci.csv", index=False)
    print("per anno", U.groupby("anno").size().to_dict())
    print("societa diverse", U.cik.nunique(), "senza settore", int(U.sic.isna().sum()))


def nomi_sec():
    U = pd.read_parquet(D / "universo.parquet", columns=["cik"])
    f = D / "nomi_sec.jsonl"
    if not f.exists():                                             # nomi gia scaricati da un'altra prova (dati, non risultati)
        f.write_text((DATI / "p288" / "nomi_sec.jsonl").read_text())
    fatti = {json.loads(x)[0] for x in f.read_text().splitlines()}
    mancano = sorted(set(int(x) for x in U.cik) - fatti)
    print("nomi da chiedere", len(mancano), flush=True)
    s = requests.Session()
    s.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
    for c in mancano:
        time.sleep(2)
        r = s.get(f"https://data.sec.gov/submissions/CIK{c:010d}.json", timeout=60)
        if r.status_code == 404:
            riga = [c, []]
        else:
            r.raise_for_status()
            j = r.json()
            riga = [c, [j.get("name")] + [z.get("name") for z in j.get("formerNames", []) if str(z.get("from", ""))[:4] <= "2024"]]
        with open(f, "a") as h:
            h.write(json.dumps(riga) + "\n")
    print("nomi SEC fatti")


if __name__ == "__main__":
    nomi_sec() if sys.argv[1:] == ["nomi"] else universo()
