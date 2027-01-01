"""Prova 322: notizie (data, simbolo, indirizzo), universo di ogni giorno di segnale e collegamenti di ogni mese. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_322.dati notizie | universo | legami
Le notizie sono le colonne gia' scaricate dall'archivio FNSPID in prova_139/dati (nessun nuovo scarico)."""
import re, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import attacca_serie, pulito
from stock.ricerca.prova_288.universo import conti

QUI = Path(__file__).parent; D = QUI.parent / "dati"; P = D / "p322"
NOTIZIE = QUI.parent / "prova_139" / "dati" / "nasdaq_exteral_data.csv.gz"
FINE = pd.Timestamp("2024-12-31")
# fondi e ricevute estere (l'universo e' di azioni ordinarie americane): elenco proprio sul nome
FONDI = (r"(?i)\bETFs?\b|\bETNs?\b|\bETPs?\b|iShares|SPDR|ProShares|Direxion|Index Fund|\bFunds?\b|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange"
         r"|Trust Units|Notes due|\bWarrants?\b|\bRights?\b|\bPreferred\b|\bAmerican Depositary\b|\bADRs?\b|\bADS\b|Depositary Shares|SPAC\b|Acquisition Corp")


def barre():
    b = pd.read_parquet(D / "barre_tutte.parquet")
    assert b.data.max() <= FINE
    return b[b.dollari > 0]


def fondi():
    t = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False)
    return set(t.simbolo[t.nome.str.contains(FONDI, regex=True)])


def notizie():
    pezzi, righe = [], 0
    for c in pd.read_csv(NOTIZIE, usecols=["Date", "Stock_symbol", "Url"], dtype=str, chunksize=1_000_000):
        righe += len(c)
        c = c.dropna()
        g = c.Date.str[:10]
        k = (g >= "2015-01-01") & (g <= "2024-12-31")
        c = c[k]
        pezzi.append(pd.DataFrame(dict(g=pd.to_datetime(g[k]), sim=c.Stock_symbol.str.upper().str.strip().astype("category"), url=pd.util.hash_pandas_object(c.Url, index=False).to_numpy())))
    n = pd.concat(pezzi, ignore_index=True)
    n["sim"] = n.sim.astype(str).map({s: pulito(s) for s in n.sim.astype(str).unique()}).astype("category")
    n = n[n.sim != ""]
    n = n.sort_values("g").drop_duplicates(["url", "sim"])          # un indirizzo = un articolo, col giorno piu' vecchio
    n["g"] = n.groupby("url").g.transform("min")
    P.mkdir(parents=True, exist_ok=True)
    n.to_parquet(P / "notizie.parquet", index=False, compression="zstd")
    k = n.groupby("url").sim.size()
    print("righe lette", righe, "coppie articolo-simbolo 2015-2024", len(n), "articoli", len(k), "con 2-5 simboli", int(k.between(2, 5).sum()), "simboli", n.sim.nunique())
    print("per anno", n.g.dt.year.value_counts().sort_index().to_dict())
    m = n.assign(k=n.url.map(k))
    print("articoli 2-5 per anno", m[m.k.between(2, 5)].drop_duplicates("url").g.dt.year.value_counts().sort_index().to_dict())


def universo():
    """Per ogni ultima seduta di settimana (e di mese, per V3): le 1.500 per controvalore mediano delle ultime 63 sedute, chiusura >= 5 $, un nome per societa'."""
    b = barre()
    K = pd.DatetimeIndex(sorted(b.data.unique()))
    w = K.to_period("W"); m = K.to_period("M")
    sett = K[np.r_[w[1:] != w[:-1], True]]; mese = K[np.r_[m[1:] != m[:-1], True]]
    giorni = sorted(set(sett) | set(mese))
    D_ = b.pivot(index="data", columns="col", values="dollari").reindex(K).astype("float32")
    C = b.pivot(index="data", columns="col", values="c_r").reindex(K).astype("float32")
    nome = b.groupby("col").simbolo.last()
    no = fondi(); tengo = np.array([nome[c] not in no for c in D_.columns])
    L = pd.read_parquet(D / "legame_tutte.parquet")
    col = D_.columns.to_numpy(); V = D_.to_numpy(); CV = C.to_numpy()
    righe = []
    for g in giorni:
        i = K.get_loc(g)
        if i < 4: continue
        fin = V[max(0, i - 62): i + 1]
        ok = tengo & np.isfinite(V[i]) & (CV[i] >= 5)
        med = np.nanmedian(fin[:, ok], axis=0)
        righe.append(pd.DataFrame(dict(data=g, col=col[ok], med=med, c_r=CV[i, ok])))
    u = pd.concat(righe, ignore_index=True)
    u = attacca_serie(u, L=L)
    u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64")
    u = u.sort_values(["data", "med", "col"], ascending=[True, False, True]).drop_duplicates(["data", "cik"])
    # settore: il codice dell'ultimo bilancio depositato prima della chiusura del giorno
    A, _ = conti()
    a = A[["cik", "sic", "accettato"]].copy(); a["cik"] = a.cik.astype("int64"); a = a.dropna(subset=["sic"])
    a["accettato"] = a.accettato.astype("datetime64[ns]"); a = a.sort_values("accettato")
    sic_fondi = set(a[a.sic.astype(str).isin(["6770", "6221", "6726"])].cik)
    u = u[~u.cik.isin(sic_fondi)]
    u = u.groupby("data", sort=False).head(1500)
    u["quando"] = (u.data + pd.Timedelta(hours=16)).astype("datetime64[ns]")
    u = pd.merge_asof(u.sort_values("quando"), a.rename(columns={"accettato": "quando"}), on="quando", by="cik")
    u["simbolo"] = u.col.map(nome)
    u = u.drop(columns="quando").sort_values(["data", "med"], ascending=[True, False]).reset_index(drop=True)
    P.mkdir(parents=True, exist_ok=True)
    u.to_parquet(P / "universo.parquet", index=False, compression="zstd")
    n = u.groupby("data").size()
    print("giorni", len(n), "dal", n.index.min().date(), "titoli per giorno min/mediana/max", n.min(), int(n.median()), n.max(), "senza settore", round(float(u.sic.isna().mean()), 4))


def legami():
    """Per ogni mese di validita' M (2016-01 ... 2024-12): articoli da 2 a 5 simboli dei 12 mesi di calendario prima; dal 2024 restano quelli del 2023 piu' le poche righe dei primi giorni 2024.
    Le coppie sono fra serie di prezzi (col): il simbolo della notizia va alla serie con quel simbolo viva a fine del mese dei legami."""
    n = pd.read_parquet(P / "notizie.parquet")
    k = n.groupby("url").sim.size()
    n = n[n.url.isin(k.index[k.between(2, 5)])]
    b = barre()[["col", "simbolo", "data"]]
    b["mese"] = b.data.dt.to_period("M")
    viva = b.groupby(["mese", "col", "simbolo"], as_index=False).data.max()
    del b
    no = fondi()
    viva = viva[~viva.simbolo.isin(no)]
    viva["sim"] = viva.simbolo.map({s: pulito(s) for s in viva.simbolo.unique()})
    vita_fine = viva.groupby("col").data.max()
    viva = viva.assign(fine=viva.col.map(vita_fine)).sort_values(["mese", "sim", "fine", "col"]).drop_duplicates(["mese", "sim"], keep="last")
    primo = viva.mese.min()
    tutte, cache = [], {}
    for M in pd.period_range("2016-01", "2024-12", freq="M"):
        ult = min(M - 1, pd.Period("2023-12", "M"))                 # ultimo mese di notizie
        da, al = (ult - 11).start_time, ult.end_time
        if M >= pd.Period("2024-02", "M"):
            al = min((M - 1).end_time, pd.Timestamp("2024-12-31"))  # le righe dei primi giorni del 2024, se ci sono
        chiave = (da, al)
        if chiave not in cache:
            x = n[(n.g >= da) & (n.g <= al)]
            g = x.groupby("url").sim.agg(list)
            cache[chiave] = pd.Series([tuple(p) for L_ in g if len(L_) >= 2 for p in combinations(sorted(map(str, L_)), 2)]).value_counts()
        c = cache[chiave]
        c = c[c >= 2]
        # serie: quella col simbolo, viva nel mese M-1 (prima del 2016-02, nel primo mese dei prezzi)
        mm = max(M - 1, primo)
        mappa = viva[viva.mese == mm].set_index("sim").col
        a = [p[0] for p in c.index]; bb = [p[1] for p in c.index]
        t = pd.DataFrame(dict(a=mappa.reindex(a).to_numpy(), b=mappa.reindex(bb).to_numpy(), n=c.to_numpy(), sa=a, sb=bb)).dropna()
        tutte.append(t.assign(mese=str(M)))
    T = pd.concat(tutte, ignore_index=True)
    T.to_parquet(P / "coppie.parquet", index=False, compression="zstd")
    # controllo 1: titoli dell'universo (ultimo giorno di segnale prima di ogni mese... e dentro il mese) con almeno un collegato
    u = pd.read_parquet(P / "universo.parquet", columns=["data", "col", "cik"])
    ck = u.drop_duplicates("col").set_index("col").cik
    conta = {}
    for M, x in T.groupby("mese"):
        lati = set(x.a) | set(x.b)
        v = u[u.data.dt.to_period("M") == pd.Period(M, "M")]
        conta[M] = int(v.groupby("data").col.apply(lambda s: s.isin(lati).sum()).min())
    c = pd.Series(conta)
    c.to_csv(QUI / "controllo1.csv", header=["titoli_con_collegati_min_del_mese"])
    print("coppie-mese", len(T), "controllo 1: minimo", int(c.min()), "nel mese", c.idxmin(), "mesi sotto 300:", int((c < 300).sum()), "di", len(c))
    print("per anno (minimo)", c.groupby(c.index.str[:4]).min().to_dict())


if __name__ == "__main__":
    {"notizie": notizie, "universo": universo, "legami": legami}[sys.argv[1]]()
