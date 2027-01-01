"""Prova 325: universo e indice di stagione delle vendite, un giorno di scambio al mese. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_325.segnale   ->  dati/p325/candidati.parquet e prima.csv (il controllo «prima di ogni rendimento»)."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S, vault

QUI = Path(__file__).parent; D = QUI.parent / "dati"; ESCE = D / "p325"
VOCI = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
MODULI = ["10-K", "10-Q", "10-K/A", "10-Q/A", "10-KT", "10-QT"]
NOMI_FONDI = r"\b(?:ETF|ETN|ETFs|ProShares|iShares|SPDR|Direxion|Index Fund|Preferred|Warrants?|Units?|Depositary|ADR|ADS)\b"


def ricavi():
    R, SIC = [], []
    for f in sorted((D / "conti").glob("*.parquet")):
        d = pd.read_parquet(f, columns=["cik", "tag", "ddate", "qtrs", "uom", "value", "form", "sic", "accettato"])
        d = d[d.form.isin(MODULI)]
        SIC.append(d[["cik", "sic", "accettato"]].drop_duplicates(["cik", "sic"]))
        R.append(d[d.tag.isin(VOCI) & (d.uom == "USD") & d.qtrs.isin([1, 4])].drop(columns=["uom", "form", "sic"]))
    r = pd.concat(R, ignore_index=True); e = pd.to_datetime(r.ddate, format="%Y%m%d", errors="coerce")
    r["m"] = e.dt.year * 12 + e.dt.month - 1; r["fine"] = e; r = r[e.notna() & (r.accettato < "2025-01-01")]
    s = pd.concat(SIC, ignore_index=True); s["sic"] = pd.to_numeric(s.sic, errors="coerce"); s = s.dropna()
    return r.sort_values("accettato"), s.sort_values("accettato")


def indice(noti, T):
    """noti = {(voce, qtrs): {mese di fine: (valore, data di fine)}} gia' depositati. Rende (indice, trimestre, voce) o None."""
    for voce in VOCI:
        anni = noti.get((voce, 4)); q1 = noti.get((voce, 1))
        if not anni or not q1: continue
        mesi = sorted(anni, reverse=True); ult = mesi[0]; fine = anni[ult][1]
        if (T - fine).days > 470: continue
        prec = next((m for m in mesi[1:] if 11 <= ult - m <= 13), None)
        if prec is None: continue
        q = int(((T - fine).days % 365.25) // (365.25 / 4)) + 1
        quote = []
        for y in (ult, prec):
            tre = []
            for k in (1, 2, 3):
                m = y - 3 * (4 - k)
                v = next((q1[j] for j in (m, m - 1, m + 1) if j in q1), None)
                if v is None: break
                tre.append(v[0])
            if len(tre) < 3: break
            a = anni[y][0]; quattro = tre + [a - sum(tre)]
            if a <= 0 or min(quattro) <= 0: break
            quote.append(quattro[q - 1] / a)
        if len(quote) == 2: return float(np.mean(quote)), q, voce
    return None


def mercato():
    p = vault.taglia(pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "data", "c_a", "c_r", "dollari"]).set_index("data")).reset_index()
    return p[p.dollari > 0]          # le barre a volume zero si buttano (README)


def main():
    ESCE.mkdir(exist_ok=True); (ESCE / "tmp").mkdir(exist_ok=True)
    p = mercato(); simbolo = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo"]).drop_duplicates("col").set_index("col").simbolo
    giorni = pd.DatetimeIndex(np.sort(p.data.unique()))
    primi = pd.Series(giorni, index=giorni).groupby(giorni.to_period("M")).first()
    D63 = p.pivot(index="data", columns="col", values="dollari").reindex(giorni).astype("float32")
    CR = p.pivot(index="data", columns="col", values="c_r").reindex(giorni).astype("float32"); del p
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    fondi = set(nomi.index[nomi.nome.str.contains(NOMI_FONDI, case=False, regex=True)])
    L = pd.read_parquet(D / "legame_tutte.parquet")
    righe = []
    for T in primi:
        i = giorni.get_loc(T)
        if i < 63: continue
        med = D63.iloc[i - 63:i].fillna(0).median(); pr = CR.iloc[i - 1]
        ok = med.index[(med >= 20e6) & (pr.reindex(med.index) >= 5) & CR.iloc[i].reindex(med.index).notna()]
        x = pd.DataFrame(dict(data=T, col=ok, prima=giorni[i - 1])); x["dol"] = med[ok].to_numpy()
        righe.append(x)
    u = pd.concat(righe, ignore_index=True)
    u = S.attacca_serie(u.rename(columns={"data": "scambio", "prima": "data"}), L=L).rename(columns={"data": "prima", "scambio": "data"})
    u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64"); u["simbolo"] = simbolo.reindex(u.col).to_numpy()
    u = u[~u.simbolo.isin(fondi)]
    u = u.sort_values(["data", "dol"], ascending=[True, False]).drop_duplicates(["data", "cik"])
    u["cento"] = u.groupby("data").dol.rank(ascending=False, method="first") <= 100
    r, s = ricavi(); cik_u = set(u.cik); r = r[r.cik.isin(cik_u)]
    coda = {c: list(zip(g.accettato, g.tag, g.qtrs.astype(int), g.m, g.value, g.fine)) for c, g in r.groupby("cik", sort=False)}
    sic = {c: list(zip(g.accettato, g.sic.astype(int))) for c, g in s[s.cik.isin(cik_u)].groupby("cik", sort=False)}
    stato = {}; punto = {}; fuori = []
    for T, x in u.groupby("data"):
        limite = x.prima.iloc[0] + pd.Timedelta(hours=16)          # depositato entro la chiusura del giorno prima
        for z in x.itertuples():
            c = z.cik; v = coda.get(c, []); k = punto.get(c, 0); noti = stato.setdefault(c, {})
            while k < len(v) and v[k][0] <= limite:
                _, tag, q, m, val, fine = v[k]; noti.setdefault((tag, q), {})[m] = (val, fine); k += 1
            punto[c] = k
            cod = [a for t, a in sic.get(c, []) if t <= limite]
            ind = indice(noti, T)
            fuori.append((T, z.col, z.simbolo, c, z.cento, cod[-1] if cod else -1, *(ind or (np.nan, 0, ""))))
    f = pd.DataFrame(fuori, columns=["data", "col", "simbolo", "cik", "cento", "sic", "indice", "trim", "voce"])
    f = f[(f.sic >= 0) & ~f.sic.between(6000, 6999) & ~f.sic.between(4900, 4999)]
    f.to_parquet(ESCE / "candidati.parquet", index=False)
    controllo(f)


def controllo(f):
    g = f.assign(ok=f.indice.notna()).groupby([f.data.dt.year, "data"]).ok.agg(["sum", "size"])
    a = g.groupby(level=0).agg(minimo=("sum", "min"), media=("sum", "mean"), universo=("size", "mean"), mesi=("sum", "size"))
    a.round(0).to_csv(QUI / "prima_conteggi.csv"); print(a.round(0).to_string())
    c = f.dropna(subset=["indice"]).sort_values(["data", "indice", "simbolo"])
    for nome, x in (("bassi", c.groupby("data").head(25)), ("alti", c.groupby("data").tail(25))):
        t = (x.sic // 100).value_counts(normalize=True)
        t.to_csv(QUI / f"prima_settori_{nome}.csv"); print(nome, {int(k): round(float(v), 2) for k, v in t.head(8).items()})
        x.assign(anno=x.data.dt.year, settore=x.sic // 100).groupby(["anno", "settore"]).size().rename("posti").to_csv(QUI / f"prima_settori_{nome}_anno.csv")


if __name__ == "__main__":
    main()
