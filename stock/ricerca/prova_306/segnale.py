"""Prova 306: crescita dei prestiti per banca e formazione. Nessun rendimento. Scrive segnale.csv (cik, anno, col, simbolo, g3, g1, fusione).
Uso: python3 -m stock.ricerca.prova_306.segnale"""
import glob
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_306.scarica import VOCI, FUSIONI

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_306")
F = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p306/fatti")
ANNUALI = ["10-K", "10-KT", "10-K/A", "10-KT/A"]


def variazioni(d):
    """d: fatti di una banca. Una riga per fine anno: fine, depositato, voce, rapporto (dentro il primo bilancio annuale che la porta)."""
    x = d[d.tag.isin(VOCI) & d.form.isin(ANNUALI) & d.start.isna()].copy()
    x["end"] = pd.to_datetime(x.end); x["filed"] = pd.to_datetime(x.filed)
    R = []
    for accn, b in x.groupby("accn"):
        b = b[b.end <= b.filed]
        if b.empty:
            continue
        fine, dep = b.end.max(), b.filed.min()
        if (dep - fine).days > 460:
            continue
        riga = (fine, dep, None, None)
        for t in VOCI:
            v = b[b.tag == t].drop_duplicates("end").set_index("end").val
            prima = [e for e in v.index if 350 <= (fine - e).days <= 380]
            if fine in v.index and prima and v[fine] > 0 and v[max(prima)] > 0:
                riga = (fine, dep, t, v[fine] / v[max(prima)]); break
        R.append(riga)
    if not R:
        return pd.DataFrame(columns=["fine", "dep", "voce", "rapporto"])
    y = pd.DataFrame(R, columns=["fine", "dep", "voce", "rapporto"]).sort_values(["fine", "dep"])
    # primo deposito per ogni fine anno; se il primo non ha la voce e uno dopo (10-K/A) sì, vale il primo che la ha
    y["vuoto"] = y.rapporto.isna()
    return y.sort_values(["fine", "vuoto", "dep"]).drop_duplicates("fine").drop(columns="vuoto").reset_index(drop=True)


def segnale_a(v, g):
    """Alla formazione g: (crescita a 3 anni, a 1 anno, fine dell'anno t). Vuoto se non si può."""
    v = v[v.dep < g]
    v = v.dropna(subset=["rapporto"]) if len(v) else v
    if v.empty:
        return None, None, None
    u = v.iloc[-1]
    if u.fine < g - pd.DateOffset(months=15):
        return None, None, None
    prod, fine = u.rapporto, u.fine
    for _ in range(2):
        p = v[((fine - v.fine).dt.days >= 350) & ((fine - v.fine).dt.days <= 380)]
        if p.empty:
            return None, u.rapporto - 1, u.fine
        prod *= p.iloc[-1].rapporto; fine = p.iloc[-1].fine
    return prod - 1, u.rapporto - 1, u.fine


if __name__ == "__main__":
    U = pd.read_csv(QUI / "conteggio_banche.csv", parse_dates=["formazione"])
    R = []
    for cik, b in U.groupby("cik"):
        d = pd.read_parquet(F / f"{cik}.parquet")
        v = variazioni(d)
        fus = pd.to_datetime(d[d.tag.isin(FUSIONI) & d.form.isin(ANNUALI) & (d.val.abs() > 0) & d.start.notna()].assign(e=lambda x: x.end)[["e", "filed"]].stack()).unstack() if len(d) else None
        for r in b.itertuples():
            g3, g1, fine = segnale_a(v, r.formazione)
            f3 = bool(fus is not None and len(fus) and ((fus.filed < r.formazione) & (fus.e > r.formazione - pd.DateOffset(months=39))).any())
            R.append((cik, r.anno, r.formazione, r.col, r.simbolo, g3, g1, fine, f3))
    S = pd.DataFrame(R, columns=["cik", "anno", "formazione", "col", "simbolo", "g3", "g1", "fine_t", "fusione"])
    S.to_csv(QUI / "segnale.csv", index=False)
    a = S.groupby("anno").agg(banche=("cik", "size"), con_g3=("g3", "count"), con_g1=("g1", "count"))
    a["manca_g3"] = (1 - a.con_g3 / a.banche).round(3); a["manca_g1"] = (1 - a.con_g1 / a.banche).round(3)
    print(a.to_string())
