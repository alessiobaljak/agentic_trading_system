"""Prova 333: prezzi, universo di ogni seduta, mancate consegne e difficoltà (nessun rendimento). Letture in AMBIGUITA.md."""
import glob, re
import numpy as np, pandas as pd

from stock.ricerca.prova_333.comune import DATI, D, TMP, FINE
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.serie_complete import pulito
from stock.ricerca.vault import taglia

FONDI_NOME = re.compile(r"\bETFs?\b|\bETNs?\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Depositary|Depository|\bADRs?\b|\bADS\b|Sponsored|"
                        r"Preferred|Warrants?\b|\bRights\b|\bUnits?\b|Notes due|\bL\.P\.|Limited Partner", re.I)
PROVE = {"IGZ", "ZBZX"}


def frazionamenti():
    s = pd.read_parquet(DATI / "p253" / "frazionamenti.parquet"); s["g"] = pd.to_datetime(s.g); s["sim"] = s.sim.fillna("").map(pulito)
    return s[(s.molt > 0) & (s.molt != 1) & (s.g <= FINE)].drop_duplicates(["sim", "g", "molt"])


def prezzi():
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    finto = p.simbolo.isin(PROVE) | p.simbolo.str.startswith("CBX") | ((p.simbolo == "IBO") & (p.data < "2019-01-01"))
    p = p[~finto & (p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.data <= FINE)]
    p.loc[~(p.o_a > 0), "o_a"] = p.c_a
    nome = p.groupby("col").simbolo.first()
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)).astype("float32") for k in ("o_a", "c_a", "c_r", "dollari")}
    del p
    serie = {}
    for s in pd.read_csv(ELENCO, keep_default_na=False).simbolo.unique():
        for n, c in enumerate(nome.index[nome == {"UTX": "RTX"}.get(s, s)]): serie.setdefault(n, {})[s] = c
    for giro in serie.values():
        a, o = correggi(pd.DataFrame({s: T["c_a"][c] for s, c in giro.items()}), pd.DataFrame({s: T["o_a"][c] for s, c in giro.items()}))
        for s, c in giro.items(): T["c_a"][c] = a[s].astype("float32")
    del T["o_a"]
    return T, nome


def societa():
    """Fondi ed estere per numero SEC: moduli N-CSR, codici di settore dei fondi, ultimo bilancio annuale 20-F/40-F."""
    F = []
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        if "2014q1" <= f[-14:-8] <= "2024q4": F.append(pd.read_parquet(f, columns=["cik", "sic", "form", "accettato"]).drop_duplicates(["cik", "accettato"]))
    F = pd.concat(F); F = F[F.accettato <= FINE + pd.Timedelta(1, "D")].sort_values("accettato")
    ult = F.drop_duplicates("cik", keep="last"); sic = pd.to_numeric(ult.sic, errors="coerce")
    fondi = set(ult.cik[sic.isin([6221, 6722, 6726])].astype(int)) | set(pd.read_parquet(DATI / "p327" / "fondi.parquet").cik)
    a = F[F.form.astype(str).str.match(r"(10-K|20-F|40-F)")].drop_duplicates("cik", keep="last")
    estere = set(a.cik[a.form.astype(str).str.match(r"(20-F|40-F)")].astype(int))
    return fondi, estere


def carica():
    T, nome = prezzi(); K = T["c_a"].index; cols = np.array(T["c_a"].columns); ind = {c: i for i, c in enumerate(cols)}
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[L.col.isin(cols)].copy(); L["j"] = L.col.map(ind)
    fondi, estere = societa()
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    brutta = np.array([bool(FONDI_NOME.search(str(tit.get(nome[c], "")))) for c in cols])
    # società di ogni serie in ogni seduta (0 = non si sa: la serie resta nell'universo solo se il nome non è di un fondo)
    cik = np.zeros((len(K), len(cols)), "int64")
    for r in L.sort_values("da").itertuples(): cik[K.searchsorted(r.da):K.searchsorted(r.a, "right"), r.j] = r.cik
    esclusa = np.isin(cik, np.array(sorted(fondi | estere), "int64"))
    med = T["dollari"].rolling(20, min_periods=15).median().to_numpy("float32")
    R = T["c_r"].to_numpy("float32")
    U = (R >= 5) & (med >= 1e6) & ~brutta[None, :] & ~esclusa
    azioni = (T["dollari"] / T["c_r"]).rolling(20, min_periods=15).mean().to_numpy("float32")
    return dict(T=T, K=K, cols=cols, nome=nome, L=L, fondi=fondi, estere=estere, cik=cik, med=med, R=R, U=U, azioni=azioni,
                C=T["c_a"].ffill().to_numpy("float32"), barra=T["c_a"].notna().to_numpy())


def legame_cusip(G):
    """Come prova_280/lega.py, con le serie di barre_tutte: CUSIP della SEC -> serie, col prezzo del giorno prima."""
    f = TMP / "legame_cusip.parquet"
    if f.exists(): return pd.read_parquet(f)
    K = G["K"]; R = G["T"]["c_r"]
    b = R.iloc[:-1].copy(); b.index = K[1:]
    b = b.stack().rename("c_r").reset_index(); b.columns = ["g", "col", "c_r"]
    b["sim"] = b.col.map({c: pulito(s) for c, s in G["nome"].items()}); b["cent"] = (b.c_r.astype(float) * 100).round().astype("int64")
    c = pd.concat([pd.read_parquet(x) for x in sorted(glob.glob(str(DATI / "p280" / "c_*.parquet"))) + sorted(glob.glob(str(D / "ftd" / "c_*.parquet")))], ignore_index=True)
    c = c[c.g.isin(K) & (c.p > 0)].drop_duplicates(["cusip", "sim", "g"]); c["cent"] = (c.p * 100).round().astype("int64"); c["i"] = np.arange(len(c))
    s = c.merge(b, on=["sim", "g"]); s = s[(s.c_r / s.p - 1).abs() <= 0.005][["cusip", "col"]].drop_duplicates(); s["stesso"] = True
    q = c[c.p >= 3][["cusip", "g", "cent", "i"]].merge(b[["col", "g", "cent"]], on=["g", "cent"])
    t = q.groupby(["cusip", "col"]).i.nunique(); t = t[t >= 5].reset_index()[["cusip", "col"]]; t["stesso"] = False
    cand = pd.concat([s, t]).drop_duplicates(["cusip", "col"], keep="first")
    x = cand.merge(c[["cusip", "g", "p", "i"]], on="cusip").merge(b[["col", "g", "c_r"]], on=["col", "g"])
    x["ok"] = (x.c_r / x.p - 1).abs() <= 0.005
    r = x.groupby(["cusip", "col", "stesso"]).ok.agg(["sum", "size"]).reset_index(); r["q"] = r["sum"] / r["size"]
    r = r[(r.stesso & (r.q >= 0.5)) | ((r["sum"] >= 5) & (r.q >= 0.9))]
    r.to_parquet(f, index=False); return r


def difficolta(G):
    """Per ogni seduta e serie: saldo medio dell'ultimo file pubblicato / azioni al giorno (20 sedute). Rende (valore, quota di universo con valore più basso o pari in ordine: rango 0..1, 1 = il più alto)."""
    K, cols, nome = G["K"], G["cols"], G["nome"]
    a = pd.concat([pd.read_parquet(x, columns=["cusip", "sim", "q", "meta", "giorni", "fine"]) for x in sorted(glob.glob(str(DATI / "p280" / "a_*.parquet"))) + sorted(glob.glob(str(D / "ftd" / "a_*.parquet")))], ignore_index=True)
    L = legame_cusip(G)[["cusip", "col"]]; ind = {c: i for i, c in enumerate(cols)}
    f = a.merge(L, on="cusip"); f["s"] = f.q / f.giorni
    f = f.groupby(["meta", "col"], as_index=False).agg(s=("s", "sum"), fine=("fine", "first"))
    S = {s: list(zip(g.g, g.molt)) for s, g in frazionamenti().groupby("sim")}
    saldo = np.zeros((len(K), len(cols)), "float32")
    noto = {}
    for m, x in f.groupby("meta"):
        mese = pd.Period(m[:6], "M") + 1
        noto[m] = (mese.start_time + pd.Timedelta(0 if m.endswith("a") else 15, "D"), x)
    ordine = sorted(noto, key=lambda m: noto[m][0])
    for n, m in enumerate(ordine):
        dal, x = noto[m]
        i = K.searchsorted(dal); j = K.searchsorted(noto[ordine[n + 1]][0]) if n + 1 < len(ordine) else len(K)
        if i >= j: continue
        riga = np.zeros(len(cols), "float32"); riga[x.col.map(ind).to_numpy()] = x.s.to_numpy()
        saldo[i:j] = riga
        # frazionamenti fra la fine del file e la seduta: il saldo si porta nelle azioni di quel giorno
        for c, fine in zip(x.col, x.fine):
            for g, molt in S.get(pulito(nome[c]), []):
                if fine < g <= K[j - 1]: saldo[max(i, K.searchsorted(g)):j, ind[c]] *= molt
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (saldo / G["azioni"]).astype("float32")
    v[~np.isfinite(v)] = 0
    rango = pd.DataFrame(np.where(G["U"], v, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
    return v, rango, [K[K.searchsorted(noto[m][0])] for m in ordine[-1:]]
