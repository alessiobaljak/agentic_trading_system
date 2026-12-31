"""Prova 282: universo di ogni giorno (1.500 più scambiate), elenco degli esclusi e candidati (minimo del giorno a -8%). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_282.universo"""
import re
import numpy as np, pandas as pd
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.nomi_esclusi import societa, nomi_alpaca
from stock.ricerca.prova_280.nomi import fondo, altro, estera
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.rettifiche import ELENCO

A_MANO = set("TFCF TFCFA FRCB SBNY LBRDK LVNTA MBLY DINO TKO DRII HHH MR QVCAQ TEAM".split())        # società americane senza legame, viste nell'elenco
ORDINARIA = re.compile(r"(Common Stock|Common Shares|Class [ABC]\b)", re.I)


def classifica(b):
    """Motivo di esclusione per ogni riga (vuoto = azione ordinaria americana)."""
    sic, nomi, ann = societa(); al = nomi_alpaca()
    sim = b.simbolo.unique()
    n = {s: str(al.get(s, "")) for s in sim}
    punto = {s: s.endswith((".WS", ".U", ".R")) or ".PR" in s or ".WS" in s for s in sim}
    n_altro = {s: altro(n[s]) or punto[s] for s in sim}
    n_senza = {s: "" if s in A_MANO and not punto[s] else "senza_societa_fondo" if fondo(n[s]) else "non_ordinaria" if altro(n[s]) or punto[s] else "estera" if estera(n[s])
               else "" if ORDINARIA.search(n[s]) else "senza_societa" for s in sim}
    cik = b.cik.fillna(-1).astype("int64")
    s_cik = cik.map(sic).fillna(0).astype(int)
    a = ann.assign(data=ann.accettato.dt.normalize(), cik=ann.cik.astype("int64"), straniera=ann.form.str.startswith(("20-F", "40-F")).astype(float))
    a = a.sort_values("data")[["data", "cik", "straniera"]]
    x = pd.DataFrame(dict(data=b.data.values, cik=cik.values, r=np.arange(len(b)))).sort_values("data")
    x["data"] = x.data.astype("datetime64[ns]"); a["data"] = a.data.astype("datetime64[ns]")
    z = pd.merge_asof(x, a, on="data", by="cik").sort_values("r")
    primo = a.drop_duplicates("cik").set_index("cik").straniera.to_dict()
    straniera = z.straniera.fillna(z.cik.map(primo)).fillna(0).to_numpy() > 0
    nota = (s_cik > 0).to_numpy()
    m = np.where(nota, np.where(s_cik.isin([6221, 6722, 6726]), "settore_fondi", np.where(straniera, "estera", np.where(b.simbolo.map(n_altro), "non_ordinaria", ""))),
                 b.simbolo.map(n_senza))
    return m


def main():
    K = sedute()
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[b.data.isin(K)].reset_index(drop=True)
    b = attacca_serie(b)
    b["motivo"] = classifica(b)
    al = nomi_alpaca()
    e = b[b.motivo != ""].groupby(["simbolo", "col", "motivo"]).dollari.median().reset_index()
    e["nome"] = e.simbolo.map(al).fillna("")
    e.sort_values("dollari", ascending=False).to_csv(QUI / "fondi_esclusi.csv", index=False)
    # prezzo di riferimento (chiusura del giorno prima alla scala di oggi), solo se la riga prima è la seduta prima
    b = b.sort_values(["col", "data"]).reset_index(drop=True)
    pos = pd.Series(np.arange(len(K)), index=K)
    k = b.data.map(pos).to_numpy()
    stessa = np.r_[False, (b.col.values[1:] == b.col.values[:-1]) & (k[1:] - k[:-1] == 1)]
    prima_cr = np.where(stessa, b.c_r.shift(1), np.nan)
    ref = np.where(stessa, b.c_r * b.c_a.shift(1) / b.c_a, np.nan)
    R = pd.read_csv(ELENCO, keep_default_na=False)[["simbolo", "giorno"]]
    brutti = set(zip(R.simbolo, pd.to_datetime(R.giorno)))
    cattivo = np.array([(s, g) in brutti for s, g in zip(b.simbolo, b.data)])
    ref = np.where(cattivo & stessa, b.o_a * b.c_r / b.c_a, ref)          # come correggi(): notte zero
    b["ref"], b["prima_cr"] = ref, prima_cr
    # mediana del controvalore nelle 20 sedute precedenti
    colonne = pd.Index(b.col.unique()); j = colonne.get_indexer(b.col)
    M = np.zeros((len(K), len(colonne)), "float32"); M[k, j] = b.dollari.to_numpy()
    med = np.full_like(M, np.nan)
    for i in range(20, len(K)):
        med[i] = np.median(M[i - 20:i], axis=0)
    b["med20"] = med[k, j]
    u = b[(b.motivo == "") & (b.prima_cr >= 5) & (b.med20 > 0)].copy()
    u["_d"], u["_c"] = u.dollari.round(-2), u.c_r.round(3)
    u = u.sort_values(["data", "med20", "col"], ascending=[True, False, True]).drop_duplicates(["data", "_d", "_c"])
    u["posto"] = u.groupby("data").cumcount() + 1
    u = u[u.posto <= 1500].drop(columns=["_d", "_c", "motivo"])
    u["uscita_borsa"] = u.col.map(b.groupby("col").data.max()) < pd.Timestamp("2024-12-20")
    # minimo del giorno (dal pannello della 176, rapporto minimo/chiusura sulla stessa scala)
    p = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "l_a", "c_a"])
    p = p[(p.data <= FINE) & p.col.isin(set(u.col))].drop_duplicates(["col", "data"])
    p["q"] = p.l_a / p.c_a
    u = u.merge(p[["col", "data", "q"]], on=["col", "data"], how="left")
    u["basso"] = u.q * u.c_r                                  # minimo alla scala grezza del giorno
    u[["col", "simbolo", "data", "c_r", "ref", "med20", "posto", "cik", "uscita_borsa", "basso"]].to_parquet(D / "universo.parquet", index=False)
    print("giorni", u.data.nunique(), "| titoli per giorno min/mediana", int(u.groupby("data").size().min()), int(u.groupby("data").size().median()), "| senza riferimento", int(u.ref.isna().sum()))
    print("senza minimo nel pannello:", int(u.basso.isna().sum()), "righe,", u[u.basso.isna()].simbolo.nunique(), "simboli")
    c = u[u.basso <= 0.92 * u.ref]
    print("candidati con minimo noto:", len(c), "| giorni", c.data.nunique(), "| per anno", c.data.dt.year.value_counts().sort_index().to_dict())
    print("esclusi (serie):", e.motivo.value_counts().to_dict())


if __name__ == "__main__":
    main()
