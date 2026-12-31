"""Emissioni per capogruppo, bilanci annuali, prezzi e universo di ogni formazione. Nessun rendimento calcolato.
Uso: python3 -m stock.ricerca.prova_310.prepara"""
import contextlib, glob, io, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.vault import controlla_serie

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
P = D / "p310"
FINE = pd.Timestamp("2024-12-31")
ANNI = range(2015, 2025)                      # anno A della formazione
FORME = {"10-K", "10-KT", "20-F", "40-F"}
FINALI = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "LLC", "LP", "LLP", "PLC", "NV", "SA", "AG", "SE"}


def normale(s):
    s = str(s).upper().strip()
    s = re.sub(r"\s*[/\\][A-Z]{2,3}[/\\]?\s*$", "", s)            # «X CORP /DE/»: la sigla dello stato aggiunta dalla SEC
    s = s.replace(".", "")
    p = re.sub(r"[^A-Z0-9]+", " ", s).split()
    while len(p) > 1 and p[-1] in FINALI:
        p.pop()
    return " ".join(p)


def emissioni(anno):
    d = pd.read_parquet(P / f"tri_{anno}.parquet")
    d = d[(d.unita == "Pounds") & d.rilasci.notna()]
    capo = d.capo_standard.fillna("").str.strip()
    capo = capo.where(~capo.str.upper().isin(["", "NA", "N/A"]), d.capo.fillna("").str.strip())
    d = d.assign(nome=capo.map(normale))
    d = d[~d.nome.isin(["", "NA", "N A"])]
    return d.groupby("nome").rilasci.sum()


def bilanci():
    R = []
    for f in sorted(glob.glob(str(D / "conti" / "*.parquet"))):
        x = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "name", "sic", "form", "period", "accettato"])
        x = x[(x.tag == "Assets") & (x.uom == "USD") & (x.qtrs == 0) & x.form.isin(FORME) & (x.ddate == x.period) & (x.value > 0)]
        R.append(x.drop(columns=["tag", "ddate", "qtrs", "uom"]))
    x = pd.concat(R).drop_duplicates("adsh")
    x["nome"] = x["name"].map(normale)
    return x[x.accettato <= FINE + pd.Timedelta(1, "D")]


def prezzi():
    cal = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    cal = cal[(cal.index >= "2016-01-01") & (cal.index <= FINE)]
    return cal


def giorni_formazione(K):
    """anno A -> (giorno del segnale, giorno dei filtri di prezzo, giorno d'entrata)."""
    R = {2015: (pd.Timestamp("2015-10-30"), K[0], K[0])}
    for a in range(2016, 2025):
        ott = K[(K.year == a) & (K.month == 10)][-1]
        nov = K[(K.year == a) & (K.month == 11)][0]
        R[a] = (ott, ott, nov)
    return R


def main():
    cal = prezzi(); K = cal.index; G = giorni_formazione(K)
    B = pd.read_parquet(D / "barre_tutte.parquet")
    B = B[(B.data >= "2016-01-01") & (B.data <= FINE) & B.data.isin(K)]
    L = pd.read_parquet(D / "legame_tutte.parquet")
    # controvalore mediano di 20 sedute (senza barra = zero) di tutte le serie: serve ai filtri e allo scarto delle 100 più scambiate
    liq = []
    for a, (segnale, filtro, entrata) in G.items():
        i = K.get_loc(filtro); giorni = K[max(0, i - 19): i + 1]
        x = B[B.data.isin(giorni)].pivot(index="data", columns="col", values="dollari").reindex(giorni).fillna(0).median()
        ult = B[B.data == filtro].set_index("col")[["simbolo", "c_r"]]
        ult["dol"] = x.reindex(ult.index).fillna(0); ult["anno"] = a
        ult["cento"] = ult.dol.rank(ascending=False, method="first") <= 100
        liq.append(ult.reset_index())
    liq = pd.concat(liq, ignore_index=True)
    X = bilanci()
    U, conti = [], []
    for a, (segnale, filtro, entrata) in G.items():
        E = emissioni(a - 1)
        x = X[(X.accettato < segnale) & (X.accettato >= segnale - pd.Timedelta(540, "D"))]
        x = x.sort_values(["period", "accettato"]).groupby("cik").tail(1)
        m = x[x.nome.isin(E.index)].copy()
        # una società con più nomi nel registro non esiste (un nome per bilancio); più società con lo stesso nome: decidono prezzi e beni
        s = liq[liq.anno == a].copy(); s["data"] = filtro
        s = attacca_serie(s, L=L).dropna(subset=["cik"])
        s["cik"] = s.cik.astype("int64")
        s = s.sort_values("dol", ascending=False).drop_duplicates("cik")            # più classi di azioni: la più scambiata
        u = m.merge(s[["cik", "col", "simbolo", "c_r", "dol", "cento"]], on="cik")
        quotate = u.nome.nunique()
        u = u.sort_values(["value"], ascending=False).drop_duplicates("nome").drop_duplicates("col")
        u["rilasci"] = E.reindex(u.nome).to_numpy()
        u["misura"] = u.rilasci / u.value
        dopo_nome = len(u)
        u = u[(u.c_r >= 5) & (u.dol >= 1e6) & u.sic.fillna("").str.match(r"^\d{3,4}$")]
        u["settore"] = u.sic.str.zfill(4).str[:2]
        u = u[u.groupby("settore").col.transform("size") >= 5]
        U.append(u.assign(anno=a, segnale=segnale, entrata=entrata))
        conti.append(dict(anno=a, emissioni=a - 1, capogruppo=len(E), nome_uguale=m.nome.nunique(), quotate_agganciate=dopo_nome, universo=len(u), settori=u.settore.nunique()))
    U = pd.concat(U, ignore_index=True)
    U.rename(columns={"value": "beni"})[["anno", "segnale", "entrata", "cik", "col", "simbolo", "name", "settore", "rilasci", "beni", "misura", "c_r", "dol", "cento", "accettato"]].to_parquet(P / "universo.parquet")
    c = pd.DataFrame(conti); c.to_csv(Path(__file__).with_name("agganci.csv"), index=False); print(c.to_string(index=False))
    # prezzi delle sole serie che entrano in qualche universo
    cols = sorted(set(U.col))
    p = B[B.col.isin(cols)]
    T = {k: p.pivot(index="data", columns="col", values=k).reindex(K).reindex(columns=cols) for k in ("o_a", "c_a", "c_r")}
    simboli = p.groupby("col").simbolo.last()
    E = pd.read_csv(ELENCO, keep_default_na=False)
    sbagliati = set(E.simbolo); n = 0
    for col in cols:
        s = {"UTX": "RTX"}.get(simboli[col], simboli[col])
        for nome in ([s, "UTX"] if s == "RTX" else [s]):
            if nome not in sbagliati:
                continue
            with contextlib.redirect_stdout(io.StringIO()) as esce:
                c2, o2 = correggi(pd.DataFrame({nome: T["c_a"][col]}), pd.DataFrame({nome: T["o_a"][col]}))
            k = int(re.search(r"(\d+)\s*$", esce.getvalue().strip()).group(1)); n += k
            T["c_a"][col] = c2[nome]; T["o_a"][col] = o2[nome]
    for k in T:
        controlla_serie(T[k])
    ultimo = T["c_a"].apply(pd.Series.last_valid_index)
    T["c_a"].ffill().to_parquet(P / "chiusure.parquet"); T["c_r"].ffill().to_parquet(P / "grezze.parquet")
    pd.DataFrame(dict(col=cols, ultimo=ultimo.reindex(cols).values, simbolo=simboli.reindex(cols).values)).to_parquet(P / "serie.parquet")
    liq[liq.col.isin(cols)][["anno", "col", "cento"]].to_parquet(P / "cento.parquet")
    print("serie", len(cols), "| rettifiche applicate", n)


if __name__ == "__main__":
    main()
