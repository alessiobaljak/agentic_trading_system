"""Prova 312: universo e casi (2016-2024), senza rendimenti. Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_312/casi.py"""
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
sys.path.insert(0, str(RADICE))
DATI = QUI.parent / "dati"
P = DATI / "p312"
AGENTE = "ricerca-azioni contatto@example.com"
FONDO = re.compile(r"\b(?:ETF|ETFs|ETN|ETNs|ETP|Fund|Funds|Index|iShares|iPath|SPDR|ProShares|Direxion|VelocityShares|MicroSectors|PowerShares|Vanguard|WisdomTree|VanEck|Global X|Trust Units)\b", re.I)
NOTI = set("VXX VXXB VIXY UVXY SVXY TVIX TVIZ XIV UGAZ DGAZ UGAZF DGAZF UWT DWT UWTI DWTI USLV DSLV UGLD DGLD JNUG JDST NUGT DUST UCO SCO BOIL KOLD USO UNG AGQ ZSL GUSH DRIP LABU LABD SOXL SOXS TQQQ SQQQ SPXL SPXS TNA TZA FAS FAZ ERX ERY YINN YANG FNGU FNGD BULZ NRGU NRGD OILU OILD GBTC ETHE BITO".split())


def fondi_cik():
    f = P / "fondi_cik.csv"
    if f.exists():
        return pd.read_csv(f)
    R = []
    for sic in (6221, 6722, 6726):
        inizio = 0
        while True:
            u = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&SIC={sic}&owner=include&count=100&start={inizio}&output=atom"
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": AGENTE}), timeout=120).read().decode("latin-1")
            c = re.findall(r"<cik>(\d+)</cik>", t, re.I)
            time.sleep(2.5)
            R += [(sic, int(x)) for x in c]
            if len(c) < 100:
                break
            inizio += 100
    d = pd.DataFrame(R, columns=["sic", "cik"]).drop_duplicates("cik")
    d.to_csv(f, index=False)
    return d


def operazioni():
    f = P / "frazionamenti.csv"
    if f.exists():
        return pd.read_csv(f, parse_dates=["giorno"], keep_default_na=False)
    R = []
    for anno in range(2016, 2025):
        tok = None
        while True:
            par = {"types": "forward_split,reverse_split,stock_dividend", "start": f"{anno}-01-01", "end": f"{anno}-12-31", "limit": 1000}
            if tok:
                par["page_token"] = tok
            r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=90)
            time.sleep(1.6)
            if r.status_code == 429:
                time.sleep(10)
                continue
            r.raise_for_status()
            j = r.json()
            for k, L in j["corporate_actions"].items():
                R += [(x.get("symbol"), x.get("ex_date"), k) for x in L]
            tok = j.get("next_page_token")
            if not tok:
                break
    d = pd.DataFrame(R, columns=["simbolo", "giorno", "tipo"]).dropna()
    assert d.giorno.max() <= "2024-12-31"
    d.to_csv(f, index=False)
    return operazioni()


def universo():
    """Tutte le righe titolo-giorno che rispettano i filtri di universo (salto compreso, senza soglia)."""
    from stock.ricerca.rettifiche import correggi, ELENCO
    b = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("data", "<=", pd.Timestamp("2024-12-31"))])
    b = b[(b.dollari > 0) & (b.o_a > 0) & (b.c_a > 0) & (b.c_r > 0)].sort_values(["col", "data"], ignore_index=True)
    sbagliati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    n = 0
    for col, x in b[b.simbolo.isin(sbagliati)].groupby("col", sort=False):
        s = x.simbolo.iloc[0]
        C = x.set_index("data")[["c_a"]].rename(columns={"c_a": s})
        O = x.set_index("data")[["o_a"]].rename(columns={"o_a": s})
        C2, O2 = correggi(C, O)
        b.loc[x.index, "c_a"] = C2[s].to_numpy()
        b.loc[x.index, "o_a"] = O2[s].to_numpy()
    g = b.groupby("col", sort=False)
    prima_a, prima_r = g["c_a"].shift(), g["c_r"].shift()
    b["salto"] = b["o_a"] / prima_a - 1
    b["apertura_vera"] = prima_r * (b["o_a"] / prima_a)
    fattore = (b.c_a / prima_a) / (b.c_r / prima_r)
    b["corretto"] = (fattore - 1).abs() > 0.10
    b["med"] = g["dollari"].transform(lambda x: x.rolling(20).median().shift())
    b = b[(b.med >= 5e5) & (b.med <= 5e7) & (b.apertura_vera >= 5) & (b.data >= "2016-02-01")].copy()
    op = operazioni()
    chiavi = set(zip(op.simbolo, op.giorno))
    fraz = np.array([(s, d) in chiavi for s, d in zip(b.simbolo, b.data)])
    print("giorni esclusi: elenco frazionamenti", int(fraz.sum()), "per correzione dei prezzi", int((b.corretto & ~fraz).sum()))
    b = b[~fraz & ~b.corretto]
    leg = pd.read_parquet(DATI / "legame_tutte.parquet")[["col", "cik", "da", "a"]]
    m = b.merge(leg, on="col", how="inner")
    m = m[(m.data >= pd.to_datetime(m.da)) & (m.data <= pd.to_datetime(m.a))].drop_duplicates(["col", "data"])
    m = m[m.cik.notna()].copy()
    m["cik"] = m.cik.astype("int64")
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    m["nome"] = m.simbolo.map(nomi.nome).fillna("")
    m["facile"] = m.simbolo.map(nomi.facile_prestito.astype(str) == "True").fillna(False).astype(bool)
    fondo = m.cik.isin(set(fondi_cik().cik)) | m.nome.str.contains(FONDO) | m.simbolo.isin(NOTI)
    print("righe tolte perché fondi", int(fondo.sum()), "serie", m[fondo].col.nunique())
    m = m[~fondo].copy()
    s = pd.read_csv(P / "moduli_scaffale.csv", parse_dates=["depositato"])
    assert s.depositato.max() <= pd.Timestamp("2024-12-31")
    s = s[["cik", "depositato"]].drop_duplicates().sort_values("depositato")
    m = m.sort_values("data")
    m["data"] = m.data.astype("datetime64[ns]")
    s["depositato"] = s.depositato.astype("datetime64[ns]")
    s["cik"] = s.cik.astype("int64")
    m = pd.merge_asof(m, s, left_on="data", right_on="depositato", by="cik", allow_exact_matches=False)
    m["scaffale"] = (m.data - m.depositato).dt.days <= 1095
    return m[["col", "simbolo", "data", "o_a", "c_a", "c_r", "med", "salto", "apertura_vera", "cik", "nome", "facile", "scaffale"]].reset_index(drop=True)


def main():
    u = universo()
    u.to_parquet(P / "universo.parquet", index=False)
    casi = u[u.salto >= 0.15].copy()
    casi.to_csv(P / "casi.csv", index=False)
    for soglia in (0.15, 0.20, 0.30):
        a = casi[casi.salto >= soglia]
        print(soglia, "con scaffale", int(a.scaffale.sum()), "senza", int((~a.scaffale).sum()))
    print("righe universo", len(u), "salto sopra 100% con scaffale", int((casi.scaffale & (casi.salto > 1)).sum()))
    print("senza nome", sorted(casi[casi.scaffale & (casi.nome == "")].simbolo.unique())[:200])


if __name__ == "__main__":
    main()
