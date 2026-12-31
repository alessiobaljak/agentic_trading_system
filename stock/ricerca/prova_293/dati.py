"""Prova 293: conteggi per società, prezzi, universo e segnali di ogni fine mese. Niente dopo il 31/12/2024, nessun rendimento della strategia.
Uso: python3 -m stock.ricerca.prova_293.dati   (controlli e dati/p293/universo.parquet)"""
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca.rettifiche import correggi
from stock.ricerca.serie_complete import barre, attacca_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_293")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p293"
FINE = pd.Timestamp("2024-12-31")
MESI = [str(m) for m in pd.period_range("2015-01", "2024-12", freq="M")]
# società arrivate in borsa fondendosi con una scatola vuota: prima di questo mese il prezzo è della scatola
QUOTATA_DAL = {"UWMC": "2021-02", "ML": "2021-10", "SOFI": "2021-06", "PSFE": "2021-04", "OPFI": "2021-08", "LDI": "2021-02", "FOA": "2021-04",
               "BMTX": "2021-01", "DAVE": "2022-01", "SUNL": "2021-07", "HRT": "2021-11", "OPRT": "2019-09", "COIN": "2021-04", "COOP": "2018-08"}
CIK_A_MANO = {"TCFX~p293": 814184}


def calendario():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def legame():
    """righe: chiave (primo simbolo), alternative, nome, dal, al."""
    L = pd.read_csv(QUI / "legame_reclami.csv", keep_default_na=False)
    L = L[L.simbolo != ""].copy()
    L["chiave"] = L.simbolo.str.split("|").str[0]
    alt = {}
    for k, s in zip(L.chiave, L.simbolo):
        alt.setdefault(k, set()).update(s.split("|"))
    return L, alt


def conteggi():
    """tavola mesi x chiave dei reclami ricevuti."""
    d = pd.read_csv(C / "reclami_mese.csv.gz")
    L, _ = legame()
    x = d.merge(L[["nome", "chiave", "dal", "al"]], left_on="societa", right_on="nome")
    x = x[(x.mese >= x.dal) & (x.mese <= x.al)]
    return x.pivot_table(index="mese", columns="chiave", values="reclami", aggfunc="sum").reindex(MESI).fillna(0.0)


def prezzi():
    """tavole giorni x serie (o_a, c_a corrette con correggi, c_r, dollari) e simbolo di ogni serie usata dal legame."""
    cal = calendario(); K = cal.index
    _, alt = legame(); simboli = set().union(*alt.values())
    p = pd.concat([barre(), pd.read_parquet(C / "barre_mancanti.parquet")], ignore_index=True)
    p = p[p.simbolo.isin(simboli) & p.data.isin(K)]
    nome = p.groupby("col").simbolo.first()
    T = {k: p.pivot(index="data", columns="col", values=k).reindex(K).astype(float) for k in ("o_a", "c_a", "c_r", "dollari")}
    # correggi() lavora per simbolo: un titolo alla volta, con il simbolo come nome di colonna
    for col in T["c_a"].columns:
        s = nome[col]
        cc, oo = (T[k][[col]].rename(columns={col: s}) for k in ("c_a", "o_a"))
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()) as f:
            cc2, oo2 = correggi(cc, oo)
        if not np.allclose(cc2[s].fillna(0), cc[s].fillna(0)):
            print("corretto uno scorporo sbagliato:", s)
        T["c_a"][col], T["o_a"][col] = cc2[s], oo2[s]
    return T, nome, cal


def serie_di(chiave, alt, nome, dollari, presenti):
    """la serie del titolo che ha la barra quel giorno; a parità la più scambiata negli ultimi 20 giorni."""
    cc = [c for c in nome.index[nome.isin(alt[chiave])] if presenti[c]]
    return max(cc, key=lambda c: dollari[c]) if cc else None


def azioni_per(col_date):
    """col_date: tabella col, data. Rende il numero di azioni noto quel giorno (frontespizio depositato; dove manca le voci di conti/) e il giorno a cui si riferisce."""
    x = attacca_serie(col_date)
    for c, k in CIK_A_MANO.items():
        x.loc[x.col == c, "cik"] = k
    A = pd.read_parquet(D / "azioni_frontespizio.parquet").dropna(subset=["depositato"])
    ciks = set(x.cik.dropna())
    A = A[A.cik.isin(ciks)].assign(data=lambda z: pd.to_datetime(z.data), depositato=lambda z: pd.to_datetime(z.depositato))
    voci = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
            "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding"]
    B = []
    for f in sorted((D / "conti").glob("*.parquet")):
        if "2014q1" <= f.stem <= "2024q4":
            z = pd.read_parquet(f, columns=["cik", "tag", "ddate", "uom", "value", "accettato"])
            B.append(z[z.cik.isin(ciks) & z.tag.isin(voci) & (z.uom == "shares") & (z.value > 0)])
    B = pd.concat(B); B["data"] = pd.to_datetime(B.ddate.astype(str), format="%Y%m%d", errors="coerce"); B["accettato"] = pd.to_datetime(B.accettato)
    B["ordine"] = B.tag.map({v: i for i, v in enumerate(voci)})
    A = {k: g for k, g in A.groupby("cik")}; B = {k: g for k, g in B.groupby("cik")}
    out = []
    for r in x.itertuples():
        v, quando, fonte = np.nan, pd.NaT, ""
        da = r.data - pd.Timedelta(400, "D")
        if not pd.isna(r.cik):
            if r.cik in A:
                a = A[r.cik]; a = a[(a.depositato < r.data) & (a.data >= da)]
                if len(a):
                    z = a.sort_values(["data", "depositato"]).iloc[-1]; v, quando, fonte = z.azioni, z.data, "frontespizio"
            if fonte == "" and r.cik in B:
                b = B[r.cik]; b = b[(b.accettato < r.data) & (b.data >= da) & (b.data <= r.data)]
                if len(b):
                    z = b.sort_values(["data", "accettato", "ordine", "value"], ascending=[False, False, True, False]).iloc[0]
                    v, quando, fonte = z.value, z.accettato.normalize(), "conti"      # i numeri depositati sono già rettificati fino al deposito
        out.append((v, quando, fonte, r.cik))
    return pd.DataFrame(out, columns=["azioni", "quando", "fonte", "cik"], index=col_date.index)


def universo():
    T, nome, cal = prezzi(); K = cal.index
    L, alt = legame()
    N = conteggi()
    O, Cc, R, V = (T[k] for k in ("o_a", "c_a", "c_r", "dollari"))
    med = V.fillna(0).rolling(20).median()
    righe = []
    for m in pd.period_range("2016-04", "2024-11", freq="M"):
        d = K[K.to_period("M") == m][-1]
        i = MESI.index(str(m))
        fin = N.iloc[i - 3:i]; base = N.iloc[i - 15:i - 3]
        assert len(base) == 12 and len(fin) == 3 and fin.index[-1] == str(m - 1)
        presenti = R.loc[d].notna()
        vivi = set(L.chiave[L.al >= str(m)])
        visti = set()
        for k in N.columns:
            if k not in vivi or str(m) < QUOTATA_DAL.get(k, "0") or base[k].sum() < 30:
                continue
            col = serie_di(k, alt, nome, med.loc[d], presenti)
            if col is None or col in visti:
                continue
            if not (R.at[d, col] >= 5 and med.at[d, col] >= 5e6):
                continue
            visti.add(col)
            righe.append((str(m), d, k, col, nome[col], base[k].sum(), fin[k].sum(), (fin[k].sum() / 3) / (base[k].sum() / 12), med.at[d, col], R.at[d, col]))
    U = pd.DataFrame(righe, columns=["mese", "decisione", "chiave", "col", "simbolo", "base12", "fin3", "v1", "dol", "prezzo"])
    # V2: reclami diviso capitalizzazione
    a = azioni_per(U[["decisione", "col"]].rename(columns={"decisione": "data"}))
    U = U.join(a)
    k_adj = Cc / R                                   # per i frazionamenti avvenuti fra la data del numero e la decisione
    adr = []
    for r in U.itertuples():
        f = 1.0
        if not pd.isna(r.quando):
            z = k_adj[r.col][:r.quando].dropna()
            if len(z):
                rap = k_adj.at[r.decisione, r.col] / z.iloc[-1]
                if rap > 1.2 or rap < 1 / 1.2:
                    f = rap
        d = str(r.decisione.date())
        g = {"HSBC": 5.0, "BCS": 4.0, "TM": 2.0 if d < "2021-10-01" else 10.0, "HMC": 1.0 if d < "2023-10-01" else 3.0}.get(r.chiave, 1.0)      # azioni per certificato
        if r.chiave == "BRK.B" and r.azioni < 1e7:
            g = 1 / 1500.0                                 # Berkshire scrive le azioni in equivalenti della classe A
        adr.append(f / g)
    U["capitale"] = U.azioni * pd.Series(adr, index=U.index) * U.prezzo
    U.loc[U.capitale < 5e7, "capitale"] = np.nan      # sotto 50 milioni con 5 milioni di scambi al giorno il numero è finto
    U["v2"] = U.fin3 / U.capitale
    return U, T, nome, cal


def main():
    U, T, nome, cal = universo()
    U.to_parquet(C / "universo.parquet", index=False)
    n = U.groupby("mese").size(); n2 = U.dropna(subset=["v2"]).groupby("mese").size()
    print("mesi", len(n), "società per mese min/mediana/max", n.min(), int(n.median()), n.max(), "| V2", n2.min(), int(n2.median()), n2.max())
    print("società diverse", U.chiave.nunique(), "| senza azioni (V2)", sorted(U[U.capitale.isna()].chiave.unique()))
    # due chiavi con la stessa serie di prezzi: doppioni
    P = T["c_r"][sorted(set(U.col))]
    dop = [(a, b) for i, a in enumerate(P.columns) for b in P.columns[i + 1:] if ((P[a] - P[b]).abs() < 0.011).sum() > 100 and ((P[a] - P[b]).abs() < 0.011).sum() > 0.5 * min(P[a].notna().sum(), P[b].notna().sum())]
    print("serie doppie:", dop)
    print("fonte delle azioni:", U.fonte.value_counts().to_dict(), "| senza:", int(U.capitale.isna().sum()), "su", len(U))
    cap = U.groupby("chiave").capitale.median().sort_values() / 1e9
    print("capitale mediano più basso (miliardi):", cap.head(12).round(2).to_dict())
    print("più alto:", cap.dropna().tail(8).round(0).to_dict())
    print("v1 estremi:", U.sort_values("v1").tail(12)[["mese", "chiave", "base12", "fin3", "v1"]].values.tolist())


if __name__ == "__main__":
    main()
