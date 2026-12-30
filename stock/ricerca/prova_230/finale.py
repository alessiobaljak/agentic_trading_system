"""Scelta finale dell'universo: fuori fondi, certificati esteri, quote di società in accomandita e chi presenta 20-F/40-F; società (legame.py, poi nome) e settore SIC al giorno."""
import re, sys, glob
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
import numpy as np, pandas as pd
from stock.ricerca.legame import legame, attacca
from universo import FONDI, ESTERI

ALTRI_FONDI = re.compile(r"KRANESHARES|SCHWAB STRATEGIC|ALERIAN|ETRACS|CURRENCYSHARES|\bALPS\b|GRAYSCALE|UNIT SER|SPDR|PRECIDIAN|DEUTSCHE X|IPATH|EXCHANGE TRADED|\bETFS?\b|CREDIT SUISSE (AG )?NASSAU|COLLABORATIVE INVESTM|TIDAL TR|INVESTMENT MANAGERS SER|DETROIT STR|VELOCITY", re.I)
ACCOMANDITA = re.compile(r"LTD PARTN|LTD PTNR|LIMITED PARTNER|\bCOM UNITS?\b|\bUNIT L ?P\b|\bL ?P UNIT|PARTNERSHIP UNIT|UNITS? REP(RESENTING)? (LTD|LIMITED)|\bMLP\b", re.I)
A_MANO_ESTERI = "CHKP MBLY DB FVRR ZIM EBON SOLO BLDP MGA CM CNI SLW FNV BAM CRH HUT GG".split()     # depositano 20-F o 40-F ma il nome non si abbina ai bilanci
CODA = re.compile(r"\b(INC|CORP|CORPORATION|CO|COMPANIES|COMPANY|LTD|LIMITED|PLC|HOLDINGS?|HLDGS?|GROUP|GRP|THE|NEW|DEL|DE|N ?V|S ?A|LP|LLC|COM|CL [ABC]|CLASS [ABC])\b")

def pulito(s):
    s = re.sub(r"/.*", "", str(s).upper()); s = re.sub(r"[^A-Z0-9 ]", " ", s.replace("&", " AND "))
    return " ".join(CODA.sub(" ", s).split())

def main():
    U = pd.read_parquet(DATI / "candidati.parquet")
    N = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DATI / "d13f" / "*.nomi.parquet"))]).groupby(["cusip", "nome", "classe"], as_index=False).n.sum().sort_values("n", ascending=False)
    classe, nome13 = {}, {}
    for c, x in N.groupby("cusip"):
        t = (x.nome + " " + x.classe); tot = x.n.sum()
        q = lambda r: float(x.n[t.str.contains(r)].sum() / tot)
        classe[c] = "fondo" if q(FONDI) + 0 > .3 or q(ALTRI_FONDI) > .3 else "estero" if q(ESTERI) > .5 else "accomandita" if q(ACCOMANDITA) > .5 else "azione"
        nome13[c] = x.nome.iloc[0]
    U["tipo"] = U.cusip.map(classe).fillna("azione"); U["nome13"] = U.cusip.map(nome13)
    # società: legame.py per simbolo, altrimenti per nome sui bilanci
    L = legame(); X = U[["s", "sim", "alias"]].assign(a=U.alias.str.split(",")).explode("a")
    X = attacca(X.rename(columns={"sim": "scelto", "a": "sim"}), L, g="s").rename(columns={"sim": "a"}).dropna(subset=["cik"]); X["primo"] = X.a == X.scelto
    cik = X.sort_values("primo", ascending=False).drop_duplicates(["s", "scelto"]).set_index(["s", "scelto"]).cik.to_dict()
    B = pd.concat([pd.read_parquet(x, columns=["cik", "name", "sic", "form", "accettato"]).drop_duplicates() for x in sorted(glob.glob(str(RADICE / "stock/ricerca/dati/conti/*.parquet")))]).drop_duplicates()
    B = B.dropna(subset=["accettato"]).sort_values("accettato"); B = B[B.accettato < "2025-01-01"]; B["cik"] = B.cik.astype("int64")
    B = B[B.form.str.match(r"^(10-K|10-Q|20-F|40-F)")]
    Z = B.drop_duplicates(["cik", "name"]).assign(k=lambda z: z["name"].map(pulito)); per_nome = {}
    peso = B.drop_duplicates("cik", keep="last").set_index("cik").accettato.to_dict()
    for r in Z.itertuples():
        per_nome.setdefault(r.k, set()).add(r.cik)
    da_nome = 0; C = []
    for r in U.itertuples():
        v = cik.get((r.s, r.sim))
        if v is None or pd.isna(v):
            v = None
            for n in (r.nome13, r.nome):
                k = pulito(n) if isinstance(n, str) else ""
                if k and k in per_nome: v = max(per_nome[k], key=lambda c: peso.get(c)); da_nome += 1; break
        C.append(v)
    U["cik"] = pd.array(C, dtype="Int64")
    Y = U[["s", "cik"]].dropna().drop_duplicates().assign(cik=lambda z: z.cik.astype("int64")).sort_values("s"); Y["s"] = Y.s.astype("datetime64[ns]"); B["accettato"] = B.accettato.astype("datetime64[ns]")
    m = pd.merge_asof(Y, B[["cik", "accettato", "sic", "form"]], left_on="s", right_on="accettato", by="cik").set_index(["s", "cik"])
    primo = B.drop_duplicates("cik").set_index("cik")
    sic, forma = [], []
    for r in U.itertuples():
        a, f = None, None
        if pd.notna(r.cik):
            v = m.loc[(r.s, int(r.cik))]; a, f = v.sic, v.form
            if pd.isna(f) and int(r.cik) in primo.index: f = primo.form[int(r.cik)]            # solo per riconoscere il tipo di società
        a = str(a).split(".")[0] if a is not None and pd.notna(a) else ""
        sic.append(a.zfill(4)[:2] if a not in ("", "nan", "None", "<NA>") else None); forma.append(f if isinstance(f, str) else None)
    U["sic2"] = sic; U["forma"] = forma
    U.loc[(U.tipo == "azione") & U.forma.fillna("").str.match(r"^(20-F|40-F)"), "tipo"] = "estero 20-F/40-F"
    U.loc[(U.tipo == "azione") & U.cik.isna() & U.sim.isin(A_MANO_ESTERI), "tipo"] = "estero 20-F/40-F"
    print("scartati (simboli):", U[U.tipo != "azione"].groupby("tipo").sim.nunique().to_dict(), "società trovate per nome (righe)", da_nome)
    V = U[U.tipo == "azione"].sort_values(["s", "dol"], ascending=[True, False]).groupby("s").head(500).reset_index(drop=True)
    V.to_parquet(DATI / "universo.parquet", index=False); U[U.tipo != "azione"].drop_duplicates("sim")[["sim", "tipo", "nome13", "forma"]].to_csv(DATI / "scartati.csv", index=False)
    print("universo: mesi", V.s.nunique(), "righe", len(V), "minimo per mese", V.groupby("s").size().min(), "simboli", V.sim.nunique(), "quota CUSIP", round(V.cusip.notna().mean(), 4), "settore", round(V.sic2.notna().mean(), 4), "min mese", round(V.groupby("s").sic2.apply(lambda z: z.notna().mean()).min(), 3))
    print("senza società:", V[V.cik.isna()].groupby("sim").size().sort_values(ascending=False).head(80).to_dict())

if __name__ == "__main__":
    main()
