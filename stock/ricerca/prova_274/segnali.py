"""Prova 274: i segnali «in aumento» dai bilanci annuali (nessun prezzo). Uso: python3 -m stock.ricerca.prova_274.segnali"""
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca")
USCITA = QUI / "dati" / "p274"
ANNUALI = {"10-K", "10-K405", "10-KT", "20-F", "40-F"}
RS = ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"]
ALTRE_RS = ["ResearchAndDevelopmentInProcess"]
RICAVI = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]


def voci():
    col = ["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "name", "sic", "form", "period", "filed", "accettato"]
    L = []
    for cartella, tags in (("conti_voci", RS + ALTRE_RS), ("conti", RICAVI + ["Assets"])):
        for f in sorted((QUI / "dati" / cartella).glob("*.parquet")):
            d = pd.read_parquet(f, columns=col, filters=[("tag", "in", tags)])
            L.append(d[d.uom == "USD"])
    d = pd.concat(L, ignore_index=True)
    d["data"] = pd.to_datetime(d.ddate, format="%Y%m%d", errors="coerce")
    d["depositato"] = pd.to_datetime(d.filed, format="%Y%m%d", errors="coerce")
    d = d.dropna(subset=["data", "depositato"])
    d = d[((d.tag == "Assets") & (d.qtrs == 0)) | ((d.tag != "Assets") & (d.qtrs == 4))]
    return d.sort_values(["cik", "tag", "data", "accettato", "adsh"])


def calcola():
    d = voci()
    primo = d.drop_duplicates(["cik", "tag", "data"], keep="first")
    V = {}
    for r in primo[["cik", "tag", "data", "value", "depositato", "adsh"]].itertuples(index=False):
        V.setdefault((r.cik, r.tag), []).append((r.data, float(r.value), r.depositato, r.adsh))

    def val(cik, tag, data, entro):
        migliori = [(abs((x[0] - data).days), x) for x in V.get((cik, tag), ()) if abs((x[0] - data).days) <= 20 and x[2] <= entro]
        return min(migliori, key=lambda z: z[0])[1] if migliori else None

    b = d[d.form.isin(ANNUALI)].copy()
    b["periodo"] = pd.to_datetime(b.period, format="%Y%m%d", errors="coerce")
    b = b.dropna(subset=["periodo"]).sort_values(["accettato", "adsh"])
    b = b.drop_duplicates("adsh").drop_duplicates(["cik", "periodo"], keep="first")
    R = []
    for r in b[["cik", "adsh", "periodo", "depositato", "name", "sic", "form"]].itertuples(index=False):
        t, p, e, c = r.periodo, r.periodo - pd.DateOffset(years=1), r.depositato, r.cik
        oggi = {g: val(c, g, t, e) for g in RS}; ieri = {g: val(c, g, p, e) for g in RS}
        stessa = [g for g in RS if oggi[g] and ieri[g]]
        if stessa:
            g0 = g1 = stessa[0]
        else:
            g0 = next((g for g in RS if oggi[g]), None); g1 = next((g for g in RS if ieri[g]), None)
        rs = oggi[g0][1] if g0 else np.nan
        rs1 = ieri[g1][1] if g1 else np.nan
        ric = next((x for x in (val(c, g, t, e) for g in RICAVI) if x), None)
        a, a1 = val(c, "Assets", t, e), val(c, "Assets", p, e)
        R.append((c, r.adsh, t, e, r.name, r.sic, r.form, rs, rs1, ric[1] if ric else np.nan, a[1] if a else np.nan, a1[1] if a1 else np.nan, g0, g1))
    S = pd.DataFrame(R, columns=["cik", "adsh", "periodo", "depositato", "nome", "sic", "modulo", "rs", "rs1", "ricavi", "attivo", "attivo1", "voce", "voce1"])
    ok = (S.attivo > 0) & (S.attivo1 > 0) & (S.ricavi > 0) & (S.rs > 0) & (S.rs1 > 0)
    S["rs_attivo"] = S.rs / S.attivo
    S["rs_ricavi"] = S.rs / S.ricavi
    S["cresc"] = S.rs / S.rs1 - 1
    S["cresc_attivo"] = (S.rs / S.attivo) / (S.rs1 / S.attivo1) - 1
    S["aumento"] = ok & (S.rs_attivo >= .05) & (S.rs_ricavi >= .05) & (S.cresc >= .05 - 1e-12) & (S.cresc_attivo >= .05 - 1e-12) & (S.ricavi >= 25e6)
    return S


SETTORI = [(2830, 2836, "farmaci e biotecnologie"), (8731, 8734, "farmaci e biotecnologie"), (3840, 3851, "apparecchi medici"), (3570, 3579, "computer"),
           (3670, 3679, "semiconduttori ed elettronica"), (3660, 3669, "comunicazioni"), (7370, 7379, "software e servizi informatici"),
           (3820, 3829, "strumenti"), (3500, 3569, "macchine"), (3700, 3799, "mezzi di trasporto"), (2800, 2899, "chimica")]


def settore(sic):
    try:
        k = int(sic)
    except (TypeError, ValueError):
        return "altro"
    return next((n for a, b, n in SETTORI if a <= k <= b), "altro")


if __name__ == "__main__":
    USCITA.mkdir(exist_ok=True)
    S = calcola()
    S.to_parquet(USCITA / "segnali.parquet", index=False)
    print("bilanci annuali", len(S), "| con spesa di ricerca", int((S.rs > 0).sum()), "| in aumento", int(S.aumento.sum()), "società", S[S.aumento].cik.nunique())
    print("in aumento per anno di deposito", S[S.aumento].groupby(S.depositato.dt.year).size().to_dict())
