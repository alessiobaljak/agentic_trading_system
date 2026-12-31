"""Prova 283: universo per data FINRA, numero di azioni noto a quella data e rapporto. Nessun rendimento.
  python3 -m stock.ricerca.prova_283.universo   ->  dati/p283/universo.parquet (una riga per società e data, con il motivo dell'eventuale uscita)
Le scelte di lettura sono in AMBIGUITA.md."""
import glob, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S

R = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI, P = R / "dati", R / "dati/p283"
FINE = pd.Timestamp("2024-12-31")
VALE = pd.Timedelta(540, "D")
FONDO = re.compile(r"\b(ETF|ETN|FUND|FUNDS|PROSHARES|ISHARES|SPDR|INDEX)\b", re.I)
VOCI = {"CommonStockSharesOutstanding": 1, "WeightedAverageNumberOfSharesOutstandingBasic": 2, "WeightedAverageNumberOfShareOutstandingBasicAndDiluted": 3}


def conti():
    M, V = [], []
    for f in sorted(glob.glob(str(DATI / "conti/*.parquet"))):
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "uom", "value", "cik", "name", "sic", "form", "accettato"])
        d = d[d.accettato <= FINE + pd.Timedelta(1, "D")]
        M.append(d[d.form.str.match(r"10-[KQ]", na=False)][["cik", "accettato", "name", "sic"]].drop_duplicates(["cik", "accettato"]))
        v = d[d.tag.isin(VOCI) & (d.uom == "shares") & (d.value > 0)]
        V.append(v[["cik", "tag", "ddate", "value", "accettato"]])
    m = pd.concat(M).drop_duplicates(["cik", "accettato"]).sort_values("accettato")
    v = pd.concat(V).drop_duplicates(["cik", "tag", "ddate", "accettato", "value"])
    v["rif"] = pd.to_datetime(v.ddate.astype(str), format="%Y%m%d", errors="coerce"); v["ordine"] = v.tag.map(VOCI)
    return m, v.dropna(subset=["rif"])


def ultimo(t, ordine):
    """Per società, il numero più recente noto: documento depositato per ultimo, al suo interno la data di riferimento più tarda."""
    return t.sort_values(ordine).drop_duplicates("cik", keep="last")


def main():
    moduli, voci = conti()
    a = pd.read_parquet(DATI / "azioni_frontespizio.parquet")
    a = a[a.depositato.notna() & (a.azioni > 0)].assign(rif=lambda x: pd.to_datetime(x.data))
    split = pd.read_parquet(DATI / "p253/frazionamenti.parquet"); split["g"] = pd.to_datetime(split.g); split["s"] = split["sim"].map(S.pulito)
    b = S.barre(["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.data >= "2017-11-01") & (b.data <= FINE)]
    sedute = pd.DatetimeIndex(sorted(b.data.unique()))
    L = pd.read_parquet(DATI / "legame_serie.parquet")
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    out, riassunto = [], []
    for f in sorted((P / "si").glob("*.parquet")):
        g = pd.Timestamp(f.stem)
        si = pd.read_parquet(f); si["s"] = si.symbolCode.map(S.pulito)
        si = si[si.s != ""].sort_values("currentShortPositionQuantity").drop_duplicates("s", keep="last")
        giorni = sedute[sedute < g][-20:]
        w = b[b.data.isin(giorni)].sort_values(["col", "data"])
        t = w.groupby("col", as_index=False).agg(simbolo=("simbolo", "first"), dollari=("dollari", "sum"), prezzo=("c_r", "last"), ultima=("data", "max"))
        t = t[t.ultima == giorni[-1]].assign(data=g, giorno=giorni[-1])
        t["cik"] = S.attacca_serie(t, L, g="giorno").cik
        t = t[t.cik.notna() & (t.prezzo >= 5)].astype({"cik": "int64"})
        m = moduli[(moduli.accettato < g) & (moduli.accettato >= g - VALE)].drop_duplicates("cik", keep="last")
        t = t.merge(m[["cik", "name", "sic"]], on="cik")                                     # società americane: deposita 10-K o 10-Q
        fondo = (t.sic.astype(str).str[:4] == "6221") | t.name.fillna("").str.contains(FONDO) | t.simbolo.map(lambda s: bool(FONDO.search(str(nomi.get(s, "")))))
        t = t[~fondo]
        t["s"] = t.simbolo.map(S.pulito)
        t["presente"] = t.s.isin(set(si.s))
        t = t.sort_values(["cik", "presente", "dollari"], ascending=[True, False, False])
        classi = t.groupby("cik").size()
        t = t.drop_duplicates("cik").sort_values("dollari", ascending=False).head(1500)          # una volta per società, le 1.500 più scambiate
        t = t.merge(si[["s", "symbolCode", "issueName", "currentShortPositionQuantity", "previousShortPositionQuantity", "stockSplitFlag", "revisionFlag"]], on="s", how="left")
        fr = a[(a.depositato < g) & (a.depositato >= g - VALE)]
        fr = ultimo(fr, ["depositato", "rif"])[["cik", "azioni", "rif", "depositato"]].assign(fonte="frontespizio")
        v = voci[(voci.accettato < g) & (voci.accettato >= g - VALE)]
        v = v.sort_values(["cik", "ordine", "accettato", "rif", "value"], ascending=[True, False, True, True, True]).drop_duplicates("cik", keep="last")
        v = v.rename(columns={"value": "azioni", "accettato": "depositato", "tag": "fonte"})[["cik", "azioni", "rif", "depositato", "fonte"]]
        n = pd.concat([fr, v[~v.cik.isin(fr.cik)]])
        t = t.merge(n, on="cik", how="left")
        t["rapporto"] = t.currentShortPositionQuantity / t.azioni
        sp = split[split.g <= g]
        dopo = t[["s", "rif"]].reset_index().merge(sp[["s", "g"]], on="s")
        dopo = set(dopo[dopo.g > dopo.rif]["index"])
        t["motivo"] = ""
        for nome, chi in (("non in FINRA", t.currentShortPositionQuantity.isna()), ("senza numero di azioni", t.azioni.isna()),
                          ("stockSplitFlag", t.stockSplitFlag.fillna("").astype(str).str.strip() != ""), ("frazionamento dopo il numero", t.index.isin(dopo)),
                          ("meno di 1 milione di azioni", t.azioni < 1e6), ("rapporto sopra 1", t.rapporto > 1)):
            t.loc[chi & (t.motivo == ""), "motivo"] = nome
        buoni = t[t.motivo == ""].sort_values("rapporto"); k = int(round(0.01 * len(buoni)))
        t.loc[buoni.index[:k], "motivo"] = "1% più basso"; t.loc[buoni.index[len(buoni) - k:], "motivo"] = "1% più alto"
        out.append(t.drop(columns=["ultima", "giorno", "presente", "s"]))
        riassunto.append(dict(data=g, classi_doppie=int((classi > 1).sum()), candidate=len(t), media=float(t[t.motivo == ""].rapporto.mean()),
                              restano=int((t.motivo == "").sum()), **{k_: int(v_) for k_, v_ in t.motivo[t.motivo != ""].value_counts().items()}))
    u = pd.concat(out, ignore_index=True); u.to_parquet(P / "universo.parquet", index=False, compression="zstd")
    r = pd.DataFrame(riassunto).fillna(0); r.to_csv(P / "per_data.csv", index=False)
    print("date", len(r), "candidate min/mediana", r.candidate.min(), r.candidate.median(), "restano min/mediana/max", r.restano.min(), r.restano.median(), r.restano.max(),
          "date sotto 800:", int((r.restano < 800).sum()))
    print("uscite in media per data:", {c: round(float(r[c].mean()), 1) for c in r.columns[5:]})
    print("fonte del numero (righe buone):", u[u.motivo == ""].fonte.value_counts().to_dict())


if __name__ == "__main__":
    main()
