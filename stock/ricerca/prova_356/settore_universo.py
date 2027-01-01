"""Prova 356, per il segnale rimescolato: il settore delle societa' dell'universo. Intestazioni gia' lette, poi sec_sic.csv, poi la scheda della societa' sul sito della SEC
(una richiesta ogni 2 secondi, da lanciare DOPO lo scarico dei depositi). Si riprende da dove era. Nessun rendimento."""
import json, re, sys
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_356 import scarico as S
from stock.ricerca.serie_complete import attacca_serie

P, D = S.P, S.D
F = P / "settori.json"


def universo():
    """Tutte le coppie societa'-giorno che passano prezzo e scambi (2016-2024)."""
    f = P / "universo.parquet"
    if f.exists():
        return pd.read_parquet(f)
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.data <= "2024-12-31") & (b.dollari > 0)]
    b = b[~(b.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((b.simbolo == "IBO") & (b.data < "2019-01-01")))].sort_values(["col", "data"])
    b["dv"] = b.groupby("col").dollari.transform(lambda s: s.rolling(20, min_periods=20).mean())
    b = b[(b.c_r >= 5) & (b.dv >= 2e6)]
    b = attacca_serie(b, L=pd.read_parquet(D / "legame_tutte.parquet")).dropna(subset=["cik"])
    b["cik"] = b.cik.astype("int64")
    u = b.sort_values(["data", "cik", "dv"]).drop_duplicates(["cik", "data"], keep="last")[["data", "cik", "col", "simbolo", "dv"]]
    u.to_parquet(f, index=False)
    return u


def noti():
    R = {int(c): int(s) for c, s in pd.read_csv(D / "sec_sic.csv")[["cik", "sic"]].dropna().itertuples(index=False)}
    m = pd.read_parquet(P / "candidati.parquet").set_index("file").cik
    for f, r in S.gia().items():
        if r.get("sic") and f in m.index:
            c = m.loc[[f]].iloc[0]
            R[int(c)] = r["sic"]
    return R


def main():
    u, R = universo(), noti()
    fatti = json.loads(F.read_text()) if F.exists() else {}
    mancano = [int(c) for c in u.cik.unique() if int(c) not in R and str(int(c)) not in fatti]
    S.dico("universo societa'", u.cik.nunique(), "settore da chiedere", len(mancano))
    for n, c in enumerate(mancano, 1):
        g = S.prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        if g is None:
            continue
        k = re.search(r'"sic":\s*"(\d+)"', g)
        fatti[str(c)] = int(k.group(1)) if k else None
        if n % 50 == 0 or n == len(mancano):
            F.write_text(json.dumps(fatti))
            S.dico("settori", n, "di", len(mancano))
    F.write_text(json.dumps(fatti))
    S.dico("SETTORI FINITI", len(fatti))


def tutti():
    R = noti()
    if F.exists():
        R.update({int(k): v for k, v in json.loads(F.read_text()).items() if v and int(k) not in R})
    return R


if __name__ == "__main__":
    main()
