"""Prova 356: dai depositi letti ai casi (programmi nuovi), conteggi per anno, confronto col 2019 del conteggio, 20 casi da leggere a mano. Nessun rendimento."""
import json, sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_356 import scarico as S

P = S.P
QUI = Path(__file__).resolve().parent


def escluso(sic):
    return sic is not None and (4900 <= sic <= 4999 or 6000 <= sic <= 6999)


def costruisci():
    I = S.indici()
    m = pd.read_parquet(P / "candidati.parquet")
    L = S.gia()
    date = {c: x for c, x in I[["cik", "data", "file"]].groupby("cik")}
    casi, mancanti = [], set()
    for r in m.sort_values(["data", "dv"], ascending=[True, False]).itertuples():
        d = L.get(r.file)
        if d is None:
            mancanti.add(r.file)
            continue
        if not S.programma(d) or escluso(d["sic"]):
            continue
        x = date[r.cik]
        prima = x.file[(x.data < r.data) & (x.data >= r.data - pd.Timedelta(365, "D"))]
        mancanti |= set(f for f in prima if f not in L)
        if any(S.programma(L[f]) for f in prima if f in L):
            continue
        casi.append(dict(file=r.file, cik=r.cik, data=r.data, col=r.col, simbolo=r.simbolo, c_r=r.c_r, dv=r.dv, sic=d["sic"], acc=d["acc"]))
    c = pd.DataFrame(casi).drop_duplicates(["cik", "data"]).reset_index(drop=True)
    return c, mancanti, L, m


def confronto2019(c, L, m):
    s = pd.read_csv(QUI / "casi2019_scout.csv", parse_dates=["data"])
    mio = c[c.data.dt.year == 2019]
    righe = []
    a, b = set(zip(mio.cik, mio.file)), set(zip(s.cik, s.file))
    for cik, f in sorted(a ^ b):
        d = L.get(f, {})
        x = m[(m.cik == cik) & (m.file != f)]
        altri = [(str(r.data.date()), r.file) for r in x.itertuples() if r.data.year in (2018, 2019) and S.programma(L.get(r.file, dict(p1=False, com=False, liq=False)))]
        righe.append(f"{'solo mio' if (cik, f) in a else 'solo scout'} cik={cik} {f} p1={d.get('p1')} com={d.get('com')} liq={d.get('liq')} sic={d.get('sic')} altri_programmi={altri[:3]}")
    return len(mio), len(s), len(a & b), righe


if __name__ == "__main__":
    c, mancanti, L, m = costruisci()
    c.to_parquet(P / "casi.parquet", index=False)
    anni = c.data.dt.year.value_counts().sort_index()
    print("depositi letti", len(L), "candidati", len(m), "mancanti", len(mancanti))
    print("casi", len(c), "per anno", anni.to_dict())
    print("minimo 200 in tutto:", len(c) >= 200, "| minimo 15 l'anno 2016-2024:", all(anni.get(a, 0) >= 15 for a in range(2016, 2025)))
    mio, sc, com, righe = confronto2019(c, L, m)
    print("2019: miei", mio, "conteggio", sc, "in comune", com, "(differenze in confronto2019.txt)")
    (P / "confronto2019.txt").write_text("\n".join(righe))
    print("senza settore", int(c.sic.isna().sum()), "farmaci", int((c.sic.between(2833, 2836) | (c.sic == 8731)).sum()))
    venti = []
    for k, r in enumerate(c.sample(min(20, len(c)), random_state=356).sort_values("data").itertuples(), 1):
        t = L[r.file]["testo"]
        i = t.find("<sequence>")
        i = t.find("424b5", 1200)
        venti.append(f"=== {k} {r.simbolo} {r.data.date()} sic={r.sic} {r.file}\n{t[max(i, 0):max(i, 0) + 3500]}\n")
    (P / "venti.txt").write_text("\n".join(venti))
