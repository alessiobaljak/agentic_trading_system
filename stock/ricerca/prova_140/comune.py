"""Prova 140: i titoli aggiunti, la copertura dell'elenco vecchio e l'universo del mese (AMBIGUITA.md, punti 1-5). Nessuna scrittura."""
import gzip
import json

import pandas as pd

from stock.ricerca import dati_comuni as dc

QUI = dc.DATI.parent / "prova_140"
P134 = dc.DATI.parent / "prova_134" / "dati"
# controllo a occhio dei nomi (risultati/nomi_aggiunti.csv), prima dei rendimenti: ETF, ETN e simboli di collaudo passati dal filtro
FUORI = {"UWTI", "DWTI", "DRAM", "ETH", "SSPC", "ZZK"}
LEGGI_MESI = dict(parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})


def mensili_vecchi(periodo):
    return pd.read_csv(dc.DATI / ("mensili_tutti.csv.gz" if periodo == "sviluppo" else "chiuso_mensili_tutti.csv.gz"), **LEGGI_MESI)


def successori(simboli):
    """I simboli dati piu' i loro nomi successivi (cambio di nome con lo stesso CUSIP: SQ -> XYZ, HCP -> PEAK -> DOC)."""
    ca = json.loads(gzip.open(QUI / "dati_chiuso" / "azioni_societarie.json.gz", "rt").read())
    mappa = {}
    for x in ca["name_changes"]:
        if x.get("old_cusip") and x.get("old_cusip") == x.get("new_cusip"):
            mappa.setdefault(x["old_symbol"], set()).add(x["new_symbol"])
    out = {}
    for s in simboli:
        visti, coda = {s}, [s]
        while coda:
            for n in mappa.get(coda.pop(), ()):
                if n not in visti:
                    visti.add(n)
                    coda.append(n)
        out[s] = visti
    return out


def aggiunti(periodo):
    """(barre giornaliere dei segmenti, righe mensili scoperte). periodo: sviluppo (barre della 134) o chiuso (dati_chiuso/)."""
    cartella = P134 if periodo == "sviluppo" else QUI / "dati_chiuso"
    z = pd.read_pickle(cartella / "pulito.pkl")
    b, cal, alias = z["barre"], z["cal"], z["alias"]
    b = b.assign(data=cal[b["p"].to_numpy()])
    a = pd.read_csv(cartella / "giornalieri_all.csv.gz", usecols=["ent", "data", "c", "v", "vw"], parse_dates=["data"])
    a = a.drop_duplicates(["ent", "data"]).rename(columns={"c": "c_orig", "v": "v_a", "vw": "vw_a"})
    b = b.merge(a, on=["ent", "data"], how="left")
    assert b["v_a"].notna().all()
    b["dol_a"] = b["v_a"] * b["vw_a"].fillna(b["c_orig"])
    b["mese"] = b["data"].dt.to_period("M")
    mm = b.groupby(["ent", "mese"]).agg(v=("v_a", "sum"), c=("c_orig", "last"), dol=("dol_a", "sum")).reset_index()

    o = mensili_vecchi(periodo)
    o["mese"] = o["ora"].dt.to_period("M")
    o["dol_o"] = o["Volume"] * o["PrezzoMedio"].fillna(o["Close"])
    succ = successori({s for e in mm["ent"].unique() for s in alias[e].split()})
    al = pd.DataFrame([(e, n) for e in mm["ent"].unique() for s in alias[e].split() for n in succ[s]], columns=["ent", "simbolo"]).drop_duplicates()
    x = mm.merge(al, on="ent").merge(o[["simbolo", "mese", "Volume", "Close", "dol_o"]], on=["simbolo", "mese"])
    ok = (((x["v"] / x["Volume"] - 1).abs() < 0.02) | ((x["c"] / x["Close"] - 1).abs() < 0.005) | ((x["dol"] / x["dol_o"] - 1).abs() < 0.03))
    # stessa societa' con rettifiche diverse (CENN 2021): coperta anche se le rese giornaliere dello stesso simbolo sono uguali
    d = pd.read_csv(dc.DATI / ("giornalieri_universo_500.csv.gz" if periodo == "sviluppo" else "chiuso_giornalieri_universo_500.csv.gz"),
                    usecols=["simbolo", "ora", "Close"], parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
    d = d.sort_values(["simbolo", "ora"])
    d["r_o"] = d.groupby("simbolo")["Close"].pct_change()
    y = b[["ent", "data", "mese", "c_orig"]].sort_values(["ent", "data"])
    y["r"] = y.groupby("ent")["c_orig"].pct_change()
    y = y[y["r"].abs() > 0.003].merge(al, on="ent").merge(d[["simbolo", "ora", "r_o"]], left_on=["simbolo", "data"], right_on=["simbolo", "ora"])
    y["uguale"] = (y["r"] - y["r_o"]).abs() < 0.0005
    q = y.groupby(["ent", "mese"])["uguale"].agg(["mean", "size"]).reset_index()
    q = q.loc[(q["size"] >= 8) & (q["mean"] >= 0.6), ["ent", "mese"]]
    coperti = pd.concat([x.loc[ok, ["ent", "mese"]], q]).drop_duplicates().assign(coperto=True)

    b["col"] = b["simbolo"].astype(str) + "~" + b["seg"].astype(str)
    s = b.groupby(["col", "ent", "mese"]).agg(Close=("c_a", "last"), dol=("dol_a", "sum")).reset_index()
    s = s.merge(coperti, on=["ent", "mese"], how="left")
    s = s[s["coperto"].isna() & ~s["col"].str.split("~").str[0].isin(FUORI)].drop(columns="coperto")
    return b, s


def righe_mensili(s):
    """Le righe dei mesi scoperti nella forma delle barre mensili vecchie (Volume 1 x PrezzoMedio = controvalore)."""
    return pd.DataFrame({"simbolo": s["col"].to_numpy(), "ora": s["mese"].dt.to_timestamp().to_numpy(), "Close": s["Close"].to_numpy(),
                         "Volume": 1.0, "PrezzoMedio": s["dol"].to_numpy()})


def universo(periodo, righe):
    """universo_mensile(500) della 13, identica, con i candidati vecchi piu' le righe aggiunte."""
    vecchia = dc.mensili_tutti
    o = mensili_vecchi(periodo)
    dc.mensili_tutti = lambda *a, **k: pd.concat([o, righe], ignore_index=True) if len(righe) else o
    try:
        return dc.universo_mensile(500)
    finally:
        dc.mensili_tutti = vecchia
