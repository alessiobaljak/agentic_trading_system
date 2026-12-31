"""Prova 307: prezzi, universo e segnale di ogni mese -> dati/p307/universo.parquet e segnale.parquet (nessun rendimento).
Uso: python3 -m stock.ricerca.prova_307.dati"""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.vault import taglia

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p307"
FINE = pd.Timestamp("2024-12-31")
NON_AZIONE = re.compile(r"\bETF\b|\bETN\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Acquisition Corp|Acquisition Co\b|Acquisition Company|"
                        r"Blank Check|Depositary|\bADR\b|\bADS\b|Preferred|Warrants?\b|\bUnits?\b|\bRights\b|Notes due", re.I)
NON_SOCIETA = re.compile(r"\bETF\b|\bFunds?\b|Acquisition Corp|Acquisition Co\b|Acquisition Company", re.I)      # sul nome nei moduli SEC


def moduli():
    m = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("20??q?.parquet"))], ignore_index=True)
    m = m[m.FILING_DATE.notna() & (m.FILING_DATE <= FINE)]
    m["cik"] = m.ISSUERCIK.astype("int64"); m["persona"] = m.RPTOWNERCIK.astype("int64")
    return m


def prezzi():
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.data <= FINE)]
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)) for k in ("o_a", "c_a", "c_r", "dollari")}
    nome = p.groupby("col").simbolo.first()
    R = pd.read_csv(ELENCO, keep_default_na=False); K = T["c_a"].index
    per_simbolo = nome.reset_index().groupby("simbolo").col.apply(list).to_dict()
    coppie = []                                                   # (simbolo, giorno) -> serie che quel giorno hanno prezzo
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            coppie += [(s, c) for c in per_simbolo.get({"UTX": "RTX"}.get(s, s), []) if T["c_r"].at[g, c] > 0]
    coppie = list(dict.fromkeys(coppie))
    if coppie:
        inv = {}
        for s, c in coppie: inv.setdefault(s, c)
        cc = pd.DataFrame({s: T["c_a"][c] for s, c in inv.items()}); oo = pd.DataFrame({s: T["o_a"][c] for s, c in inv.items()})
        cc2, _ = correggi(cc, oo)
        for s, c in inv.items(): T["c_a"][c] = cc2[s]
    return T, nome


def universo(T, nome, m):
    K = T["c_a"].index; fine_mese = K.to_series().groupby(K.to_period("M")).last()
    V = T["dollari"].to_numpy(); primo = np.argmax(T["c_a"].notna().to_numpy(), axis=0); cols = np.array(T["c_a"].columns)
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    brutti = {s for s, n in tit.items() if NON_AZIONE.search(n)}
    veicoli = set(m.cik[m.ISSUERNAME.fillna("").str.contains(NON_SOCIETA)])
    buoni = np.array([nome[c] not in brutti for c in cols])
    R = []
    for mese, g in fine_mese.items():
        i = K.get_loc(g)
        if i < 59: continue
        med = np.full(len(cols), np.nan); ok = buoni & (primo <= i - 59) & ~np.isnan(V[i])
        med[ok] = np.nanmedian(V[i - 59:i + 1][:, ok], axis=0)
        R.append(pd.DataFrame(dict(mese=str(mese), data=g, col=cols[ok], med=med[ok], c_r=T["c_r"].iloc[i].to_numpy()[ok])))
    u = pd.concat(R, ignore_index=True)
    u = attacca_serie(u, L=pd.read_parquet(DATI / "legame_tutte.parquet"))
    u = u[u.cik.notna() & ~u.cik.isin(veicoli)].copy(); u["cik"] = u.cik.astype("int64")
    u = u.sort_values(["mese", "med"], ascending=[True, False]).drop_duplicates(["mese", "cik"])
    u["rango"] = u.groupby("mese").cumcount() + 1
    u = u[(u.rango <= 2000) & (u.c_r >= 5)]
    return u[["mese", "data", "col", "cik", "med", "rango", "c_r"]]


def segnale(m):
    """Per ogni mese di segnale: società silenziose e attive (solo moduli depositati entro il 4 del mese dopo)."""
    op = m.dropna(subset=["TRANS_CODE", "TRANS_DATE"])[["persona", "cik", "TRANS_DATE", "TRANS_CODE", "FILING_DATE"]].copy()
    op["mm"] = op.TRANS_DATE.dt.to_period("M"); op["cal"] = op.TRANS_DATE.dt.month
    dep = m[["persona", "cik", "FILING_DATE"]].drop_duplicates()
    R = []
    for mese in pd.period_range("2016-01", "2024-11", freq="M"):
        taglio = (mese + 1).to_timestamp() + pd.Timedelta(days=3); fine = mese.end_time.normalize()
        o = op[(op.FILING_DATE <= taglio) & (op.cal == mese.month)]
        ab = None
        for k in (1, 2, 3):
            x = o[o.mm == mese - 12 * k]
            s = x[x.TRANS_CODE == "S"][["persona", "cik"]].drop_duplicates()
            b = x[x.TRANS_CODE == "P"][["persona", "cik"]].drop_duplicates()
            s = s.merge(b, how="left", indicator=True); s = s[s._merge == "left_only"][["persona", "cik"]]
            ab = s if ab is None else ab.merge(s)
        d = dep[(dep.FILING_DATE > (mese - 12).end_time.normalize()) & (dep.FILING_DATE <= fine)][["persona", "cik"]].drop_duplicates()
        ora = o[o.mm == mese]
        a = ab.merge(ora[["persona", "cik", "TRANS_CODE"]].drop_duplicates(), how="left")
        attive = set(a.cik[a.TRANS_CODE == "S"]); mosse = set(a.cik[a.TRANS_CODE.notna()])
        zitte = set(ab.merge(d).cik) - mosse
        R += [(str(mese), c, "silenziosa") for c in sorted(zitte)] + [(str(mese), c, "attiva") for c in sorted(attive)]
    return pd.DataFrame(R, columns=["mese", "cik", "tipo"])


if __name__ == "__main__":
    m = moduli(); print("righe moduli", len(m), "dal", m.FILING_DATE.min().date(), "al", m.FILING_DATE.max().date())
    T, nome = prezzi(); u = universo(T, nome, m); s = segnale(m)
    u.to_parquet(D / "universo.parquet", index=False); s.to_parquet(D / "segnale.parquet", index=False)
    z = s.merge(u, on=["mese", "cik"]); z = z[z.mese >= "2016-03"]
    n = z.groupby(["mese", "tipo"]).size().unstack(fill_value=0); n.to_csv(Path(__file__).with_name("casi_per_mese.csv"))
    print("universo per mese", u.groupby("mese").size().describe()[["min", "50%", "max"]].to_dict())
    print(n.describe().loc[["min", "50%", "max"]].to_string())
    print(n.groupby(n.index.str[:4]).mean().round(0).T.to_string())
    # controllo delle date contro p196 (altra estrazione degli stessi archivi, dal 2016 q3)
    for q in ("2017q1", "2020q3", "2023q2"):
        v = pd.read_parquet(DATI / "p196" / "ins" / f"{q}.parquet", columns=["cik", "giorno"])
        a = pd.read_parquet(D / f"{q}.parquet"); a = a[a.TRANS_CODE.notna()]
        mie = set(zip(a.ISSUERCIK.astype("int64"), a.TRANS_DATE)); loro = set(zip(v.cik.astype("int64"), v.giorno))
        print("controllo", q, "coppie (società, giorno) di p196 trovate", round(len(loro & mie) / len(loro), 4))
