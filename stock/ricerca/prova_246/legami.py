"""Prova 246: la tabella dei legami fornitore -> cliente dalle note XBRL e il collegamento del nome del cliente (regola in AMBIGUITA.md, scritta prima dei rendimenti).
Uso: python3 -m stock.ricerca.prova_246.legami   ->  dati/p246/legami.parquet; conteggio_legami.csv accanto al codice."""
import glob, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import legame

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p246"
ANNUALI = r"^(10-K|10-KT|20-F|40-F)(/A)?$"
LEGALI = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC", "LP", "SA", "AG", "NV", "SE", "AB", "ASA", "SPA", "MEMBER", "DOMAIN", "THE", "AND"}
ANONIMO = re.compile(r"CUSTOMER|CLIENT|DISTRIBUTOR|LARGEST|^MAJOR|^OTHER|^TOP(TEN|FIVE|THREE|TWO|\d)|^(ONE|TWO|THREE|FOUR|FIVE|NO)$|RESELLER|^OEM|^COMPANY[A-Z]?$|^PAYOR|^VENDOR|^PARTNER|^LICENSEE")


def chiavi(nome):
    s = re.sub(r"\[[^\]]*\]|/[A-Za-z ]{1,6}/?\s*$|\\[A-Za-z]{1,6}\\?\s*$", " ", str(nome))
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", s) if any(c.islower() for c in s) else s
    fuori = set()
    for e in (" AND ", " "):
        t = re.sub(r"[^A-Z0-9]+", " ", s.upper().replace("&", e).replace("'", "")).split()
        while t and t[0] == "THE": t = t[1:]
        while t and t[-1] in LEGALI: t = t[:-1]
        k = "".join(t)
        if len(k) >= 2: fuori.add(k)
    return fuori


def leggi(p): return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / f"{p}_*.parquet")))], ignore_index=True)


def costruisci():
    S = leggi("sub"); S["cik"] = S.cik.astype("int64"); S["acc"] = pd.to_datetime(S.accepted, errors="coerce"); S = S[S.acc < pd.Timestamp("2025-01-01")]
    nomi = pd.concat([S[["cik", "name"]], S[["cik", "former"]].rename(columns={"former": "name"})] + [pd.read_parquet(f, columns=["cik", "name"]).drop_duplicates() for f in glob.glob(str(DATI / "conti" / "*.parquet"))]).drop_duplicates()
    R = {}
    for c, n in zip(nomi.cik, nomi["name"]):
        if n:
            for k in chiavi(n): R.setdefault(k, set()).add(int(c))
    A = S[S.form.str.match(ANNUALI)][["adsh", "cik", "form", "period", "acc"]].drop_duplicates("adsh")
    n = leggi("num"); n = n[(n.tag == "ConcentrationRiskPercentage1") & (n.coreg == "") & (n.qtrs == "4")].merge(A, on="adsh")
    n["value"] = pd.to_numeric(n.value, errors="coerce"); n = n[(n.value > 0) & (n.value <= 1)]
    n = n[(pd.to_datetime(n.ddate, format="%Y%m%d", errors="coerce") - pd.to_datetime(n.period, format="%Y%m%d", errors="coerce")).abs().dt.days <= 45]
    seg = n.segments.map(lambda s: dict(p.split("=", 1) for p in s.split(";") if "=" in p)); conta = {"righe annuali del periodo": len(n)}
    assi = seg.map(lambda d: set(d) <= {"MajorCustomers", "ConcentrationRiskByBenchmark", "ConcentrationRiskByType"}); tipo = seg.map(lambda d: d.get("ConcentrationRiskByType", "CustomerConcentrationRisk") == "CustomerConcentrationRisk")
    b = seg.map(lambda d: d.get("ConcentrationRiskByBenchmark", "")); ricavi = b.str.contains(r"Revenue|^Sales", regex=True) & ~b.str.contains(r"Segment|ProductLine|Cost|Receivable|Advance|Interest|Product(?:Concentration)?$", regex=True)
    conta.update({"senza misura di riferimento": int((b == "").sum()), "riferimento non di ricavi": int(((b != "") & ~ricavi).sum()), "con altri assi": int((~assi).sum())})
    n["membro"] = seg.map(lambda d: d.get("MajorCustomers", "")); n = n[assi & tipo & ricavi & (n.membro != "")]
    n = n.groupby(["adsh", "cik", "acc", "membro"], as_index=False).value.max()
    T = leggi("tag").drop_duplicates(["tag", "version"]); P = leggi("pre").drop_duplicates(["adsh", "tag"])
    n["tag"] = n.membro + "Member"; n = n.merge(T.rename(columns={"version": "adsh"})[["adsh", "tag", "tlabel"]], on=["adsh", "tag"], how="left").merge(P, on=["adsh", "tag"], how="left")
    n["etichetta"] = n.tlabel.where(n.tlabel.fillna("") != "", n.plabel).fillna("")
    K = [(chiavi(m), chiavi(e)) for m, e in zip(n.membro, n.etichetta)]
    n["anonimo"] = [all(ANONIMO.search(k) for k in km) if km else True for km, _ in K]
    cand = []
    for (km, ke), an in zip(K, n.anonimo):
        c = set()
        if not an:
            for k in km: c |= R.get(k, set())
            if not c:
                for k in ke:
                    if not ANONIMO.search(k): c |= R.get(k, set())
        cand.append(sorted(c))
    n["candidati"] = cand
    n["candidati"] = [[x for x in c if x != s] for c, s in zip(n.candidati, n.cik)]
    return n.drop(columns=["tag", "tlabel", "plabel"]), conta


if __name__ == "__main__":
    n, conta = costruisci(); 
    L = legame(); I = {c: list(zip(x.da, x.a, x.sim)) for c, x in L.groupby("cik")}
    serie = lambda c, t: any(a <= t <= b for a, b, _ in I.get(c, []))
    n["anno"] = n.acc.dt.year; n["con_nome"] = ~n.anonimo; n["societa_sec"] = n.candidati.str.len() > 0
    n["quotata"] = [sum(serie(c, t.normalize()) for c in cc) == 1 for cc, t in zip(n.candidati, n.acc)]
    n["coppia_utile"] = n.quotata & pd.Series([serie(c, t.normalize()) for c, t in zip(n.cik, n.acc)], index=n.index)
    t = n.groupby("anno").agg(legami=("membro", "size"), con_nome=("con_nome", "sum"), societa_sec=("societa_sec", "sum"), cliente_quotato=("quotata", "sum"), coppie_utili=("coppia_utile", "sum"))
    t["fornitori_utili"] = n[n.coppia_utile].groupby("anno").cik.nunique(); t.to_csv(QUI / "conteggio_legami.csv"); n.to_parquet(D / "legami.parquet", index=False); print(conta); print(t.to_string())
    x = n[n.con_nome & ~n.societa_sec].membro.value_counts(); print("con nome ma non collegati:", x.head(30).index.tolist()); x.head(300).to_csv(D / "non_collegati.csv")
    print("collegati piu' frequenti:", n[n.coppia_utile].membro.value_counts().head(15).to_dict())
