"""Prova 296, seconda nota delle regole: fuori le società estere (moduli 20-F, 40-F, 6-K) e le accomandite. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_296.corretto"""
import json, time
import numpy as np, pandas as pd, requests

from stock.ricerca.prova_296.dati import D, QUI, UA

LP = r"\bL\.\s?P\b|\bL P\b|\bLP\b|\bLIMITED PARTNERSHIP\b"
DUE_ANNI = pd.DateOffset(months=24)


def quote_accomandanti(cik):
    """Vero se i dati dei 10-K alla SEC hanno voci di quote o capitale degli accomandanti."""
    f = D / "accomandanti.json"
    m = json.loads(f.read_text()) if f.exists() else {}
    if str(cik) not in m:
        time.sleep(2.0)
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", headers=UA, timeout=180)
        if r.status_code == 404: m[str(cik)] = []
        else:
            r.raise_for_status()
            voci = []
            for spazio in r.json().get("facts", {}).values():
                for nome, v in spazio.items():
                    if "LimitedPartner" in nome and any(str(x.get("form", "")).startswith("10-K") for L in v["units"].values() for x in L):
                        voci.append(nome)
            m[str(cik)] = voci[:5]
        f.write_text(json.dumps(m))
    return bool(m[str(cik)])


def main():
    u = pd.read_parquet(D / "universo.parquet").reset_index(drop=True)
    u["cik"] = u.cik.astype("int64"); u["data"] = u.data.astype("datetime64[ns]")
    ciks = set(u.cik)
    e = pd.read_parquet(D / "esteri.parquet"); e = e[e.cik.isin(ciks)].copy(); e["data"] = pd.to_datetime(e.data).astype("datetime64[ns]")
    e = e[["cik", "data"]].rename(columns={"data": "depositato"}).sort_values("depositato")
    x = u[["cik", "data"]].assign(_r=np.arange(len(u))).sort_values("data")
    z = pd.merge_asof(x, e, left_on="data", right_on="depositato", by="cik", allow_exact_matches=False).sort_values("_r")
    estera = (z.depositato.to_numpy() >= (z.data - DUE_ANNI).to_numpy())
    n = pd.read_parquet(D / "nomi_sec.parquet"); n = n[n.cik.isin(ciks)].copy(); n["data"] = pd.to_datetime(n.data).astype("datetime64[ns]")
    n = n.rename(columns={"data": "depositato"}).sort_values("depositato")
    z = pd.merge_asof(x, n, left_on="data", right_on="depositato", by="cik", allow_exact_matches=False).sort_values("_r")
    nome = z.nome.fillna("").str.upper()
    lp = nome.str.contains(LP, regex=True).to_numpy()
    soci = nome.str.contains(r"\bPARTNERS\b", regex=True).to_numpy() & ~lp
    forse = sorted(set(u.cik[soci & ~estera]))
    print("società con «Partners» nel nome da controllare alla SEC", len(forse), flush=True)
    # controllo a mano: i dati dei 10-K mettono le stesse voci anche per le controllate; una «Inc.» o «Corp.» è una società per azioni (Perella Weinberg Partners lo è anche senza suffisso)
    di_capitale = set(n.cik[n.nome.str.upper().str.contains(r"\b(?:INC|CORP|CORPORATION)\b", regex=True)]) | {1777835}
    si = {c for c in forse if quote_accomandanti(c) and c not in di_capitale}
    acc = lp | (soci & u.cik.isin(si).to_numpy())
    fuori = u[estera | acc].assign(motivo=np.where(estera[estera | acc], "estera", "accomandita"), ragione=z.nome.to_numpy()[estera | acc])
    fuori.drop_duplicates(["col", "motivo"])[["col", "simbolo", "cik", "motivo", "ragione"]].to_csv(QUI / "esclusi_estere_accomandite.csv", index=False)
    v = u[~(estera | acc)]
    v.to_parquet(D / "universo_corretto.parquet", index=False)
    f2 = fuori.drop_duplicates(["col", "motivo"]).motivo.value_counts().to_dict()
    v1 = v[(~v.spezzata) & (v.ordinaria / v.prima >= 0.005)]
    print("serie fuori", f2, "| «Partners» con quote di accomandanti", len(si), "| V1", len(v1), "serie", v1.col.nunique())
    for m, g in fuori[(fuori.cassa > 0)].groupby("motivo"):
        print(m, "cedole tolte", len(g), g.simbolo.value_counts().head(8).index.tolist())


if __name__ == "__main__":
    main()
