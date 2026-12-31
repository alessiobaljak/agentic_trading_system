"""Prova 304: il legame destinatario -> società quotata. Nessun prezzo letto: solo nomi, bilanci (nomi e settore) e il legame serie -> società (date).
Uso: python3 -m stock.ricerca.prova_304.legame [mancanti]   ->  legami.csv e il conto delle società legate per trimestre (conto_legate.csv)"""
import glob
import re
import sys
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
SUFFISSI = set("INC INCORPORATED CORP CORPORATION CO COMPANY LLC LLP LP LTD LIMITED PLC NV SA AG SE".split())


def norma(s):
    s = str(s).upper()
    s = re.sub(r"\s*[/\\]\s*[A-Z]{2,3}\s*[/\\]?\s*$", "", s)          # sigla di Stato della SEC: /DE/, \DE\, /NEW/
    s = s.replace("&", " AND ").replace("'", "").replace(".", "")
    p = re.sub(r"[^A-Z0-9]+", " ", s).split()
    if p[:1] == ["THE"]:
        p = p[1:]
    while len(p) > 1 and p[-1] in SUFFISSI | {"THE", "AND"}:
        p = p[:-1]
    return " ".join(p)


def nomi_sec():
    """(nome normalizzato, cik) con il primo e l'ultimo bilancio depositato con quel nome."""
    x = pd.concat([pd.read_parquet(f, columns=["cik", "name", "sic", "accettato"]).drop_duplicates(["cik", "name"]) for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet")))])
    # più l'elenco di tutti i nomi della SEC, anche quelli vecchi (cik-lookup-data.txt, «NOME:cik:»): senza date
    r = [l.rstrip("\n").rsplit(":", 2) for l in open(DATI / "p304" / "cik_nomi.txt", encoding="latin-1")]
    y = pd.DataFrame([(int(c), n) for n, c, _ in r], columns=["cik", "name"])
    y = y[y.cik.isin(set(quotate().cik))]
    x = pd.concat([x, y.assign(sic=None, accettato=pd.NaT)], ignore_index=True)
    m = {n: norma(n) for n in x.name.unique()}
    x["nome"] = x.name.map(m)
    x = x[x.nome != ""].sort_values("accettato", na_position="first")
    g = x.groupby(["nome", "cik"], as_index=False).agg(nome_sec=("name", "last"), sic=("sic", "last"), primo=("accettato", "min"), ultimo=("accettato", "max"))
    return g.fillna({"primo": pd.Timestamp("1900-01-01"), "ultimo": pd.Timestamp("1900-01-01")})


def destinatari():
    d = pd.read_parquet(DATI / "p304" / "destinatari.parquet")
    d = d[d.nome.notna() & ~d.nome.str.contains(r"UNDISCLOSED|MULTIPLE RECIPIENTS|MISCELLANEOUS FOREIGN", regex=True, case=False)].copy()
    m = {n: norma(n) for n in d.nome.unique()}
    d["norma"] = d.nome.map(m)
    return d


def quotate():
    return pd.read_parquet(DATI / "legame_serie.parquet", columns=["col", "cik", "da", "a"])


def legami():
    """Una riga per (destinatario normalizzato, cik): valido da/a per data del segnale."""
    d, S, L = destinatari(), nomi_sec(), quotate()
    S = S[S.cik.isin(L.cik)]
    esatti = d[["norma"]].drop_duplicates().merge(S, left_on="norma", right_on="nome")
    esatti = esatti.assign(destinatario=esatti.norma, da=pd.Timestamp("2009-01-01"), a=pd.Timestamp("2024-12-31"), tipo="nome", fonte="nome nella SEC (bilanci depositati o elenco dei nomi, anche vecchi)")
    colonne = ["destinatario", "cik", "nome_sec", "sic", "da", "a", "tipo", "fonte", "primo", "ultimo"]
    T = esatti[colonne]
    f = QUI / "legami_a_mano.csv"
    if f.exists():
        h = pd.read_csv(f, parse_dates=["da", "a"])
        h["destinatario"] = h.destinatario.map(norma)
        info = S.sort_values("ultimo").drop_duplicates("cik", keep="last").set_index("cik")
        h = h[h.cik.isin(info.index)].copy()
        h["nome_sec"], h["sic"] = info.nome_sec.reindex(h.cik).to_numpy(), info.sic.reindex(h.cik).to_numpy()
        h["primo"], h["ultimo"], h["tipo"] = pd.Timestamp("2009-01-01"), pd.Timestamp("2024-12-31"), "a mano"
        h = h[h.destinatario.isin(set(d.norma))]
        T = pd.concat([T[~T.destinatario.isin(h.destinatario)], h[colonne]], ignore_index=True)   # dove c'è una riga a mano, decide lei
    f = QUI / "legami_tolti.csv"       # i legami sbagliati trovati nel controllo dei 40, tolti prima di ogni prezzo
    if f.exists():
        via = pd.read_csv(f)
        T = T[~pd.MultiIndex.from_frame(T[["destinatario", "cik"]]).isin(pd.MultiIndex.from_frame(via[["destinatario", "cik"]]))]
    return T.sort_values(["destinatario", "da", "cik"]).reset_index(drop=True)


def impegni_per_societa(T, giorno, trimestri, d, L):
    """Impegni per (trimestre, cik) come li vede un segnale del giorno dato."""
    t = T[(T.da <= giorno) & (T.a >= giorno)]
    vive = set(L.cik[(L.da <= giorno) & (L.a >= giorno - pd.Timedelta(10, "D"))])
    t = t[t.cik.isin(vive)].sort_values("ultimo").drop_duplicates("destinatario", keep="last")
    x = d[d.trimestre.isin(trimestri)].merge(t[["destinatario", "cik"]], left_on="norma", right_on="destinatario")
    return x.groupby(["trimestre", "cik"], as_index=False).impegni.sum()


def conto(T, d, L):
    righe = []
    for q in sorted(d.trimestre.unique()):
        fine = pd.Period(q, "Q").end_time.normalize()
        giorno = min(fine + pd.DateOffset(months=8), pd.Timestamp("2024-12-02"))   # circa il giorno in cui il trimestre si usa per la prima volta
        giorno = max(giorno, pd.Timestamp("2016-03-01"))
        x = impegni_per_societa(T, giorno, [q], d, L)
        tot = d[d.trimestre == q].impegni.sum()
        righe.append((q, int((x.impegni > 0).sum()), int((d.trimestre == q).sum()), round(x.impegni.sum() / tot, 3)))
    return pd.DataFrame(righe, columns=["trimestre", "societa_legate", "destinatari", "quota_importi"])


if __name__ == "__main__":
    T, d, L = legami(), destinatari(), quotate()
    if "mancanti" in sys.argv:
        m = d[~d.norma.isin(T.destinatario)].groupby("norma").impegni.sum().sort_values(ascending=False)
        m.head(400).round(-6).to_csv(DATI / "p304" / "mancanti.csv")
        print("senza legame:", len(m), "primi 60:", " | ".join(m.head(60).index))
    T.drop(columns=["primo"]).to_csv(QUI / "legami.csv", index=False)
    C = conto(T, d, L)
    C.to_csv(QUI / "conto_legate.csv", index=False)
    print(len(T), "legami,", T.cik.nunique(), "società; per trimestre min", C.societa_legate.min(), "mediana", C.societa_legate.median(), "max", C.societa_legate.max(), "quota importi", round(C.quota_importi.mean(), 3))
