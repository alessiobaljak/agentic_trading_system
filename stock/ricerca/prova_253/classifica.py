"""Prova 253, primo passo: la classifica ricostruita per capitalizzazione e le entranti di ogni anno (nessun rendimento).
Uso: python3 -m stock.ricerca.prova_253.classifica"""
import re

import numpy as np
import pandas as pd
import requests

from stock.ricerca.dati_comuni import DATI as COMUNI, PAGINA_ALPACA, elenco_titoli
from stock.ricerca.legame import attacca, legame
from stock.ricerca.prova_253.scarica import DATI, QUI, date

FONDO = (r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco(?! Ltd)|Vanguard|\b[23]X\b|Leveraged|UltraShort|UltraPro|"
         r"\bIndex\b|Select Sector|VelocityShares|Closed[- ]End|Municipal|Portfolio")
NON_ORDINARIE = (r"American Depositary|\bADRs?\b|\bADSs?\b|Depositary Share|Preferred|Preference|Warrant|\bRights?\b|\bUnits?\b|"
                 r"Subordinated|Debentures|Notes due|\bL\.P\.|\bLP\b|Limited Partner|Acquisition Corp|Acquisition Inc|Acquisition Co")
ESTERI = {"20-F", "20-F/A", "40-F", "40-F/A", "6-K", "6-K/A"}
TAG = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
       "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding"]


def lista_esclusi():
    """Elenco dei fondi e dei titoli non ordinari, con i nomi di tutte le borse (ARCA e BATS comprese). Scritto in esclusi.csv."""
    f = DATI / "titoli_tutte_le_borse.csv"
    if not f.exists():
        R = []
        for stato in ("active", "inactive"):
            r = requests.get(PAGINA_ALPACA, params={"status": stato, "asset_class": "us_equity"}, timeout=90)
            r.raise_for_status()
            R += [(a["symbol"], a.get("exchange"), stato, a.get("name") or "") for a in r.json()]
        pd.DataFrame(R, columns=["simbolo", "borsa", "stato", "nome"]).to_csv(f, index=False)
    t = pd.read_csv(f, keep_default_na=False).sort_values("stato").drop_duplicates("simbolo")
    fondo = t.nome.str.contains(FONDO, case=False, regex=True) | (t.borsa.isin(["ARCA", "BATS"]) & ~t.nome.str.contains("Common Stock", case=False))
    altro = t.nome.str.contains(NON_ORDINARIE, case=False, regex=True)
    x = t[fondo | altro].assign(motivo=np.where(fondo[fondo | altro], "fondo", "non ordinaria"))
    x[["simbolo", "borsa", "motivo", "nome"]].to_csv(QUI / "esclusi.csv", index=False)
    return dict(zip(x.simbolo, x.motivo)), dict(zip(t.simbolo, t.nome))


def azioni():
    """Un numero di azioni per deposito: cik, accettato, azioni, form, sic."""
    f = DATI / "azioni.parquet"
    if f.exists():
        return pd.read_parquet(f)
    P = []
    for g in sorted((COMUNI / "conti").glob("*.parquet")):
        d = pd.read_parquet(g, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "sic", "accettato"])
        P.append(d[d.tag.isin(TAG) & (d.uom == "shares") & (d.value >= 1e5) & d.accettato.notna()])
    d = pd.concat(P, ignore_index=True)
    d["ordine"] = d.tag.map({t: i for i, t in enumerate(TAG)})
    d = d.sort_values(["adsh", "ordine", "ddate", "qtrs"], ascending=[True, True, False, True])
    primo = d.drop_duplicates("adsh").set_index("adsh")
    media = d[d.ordine >= 2].drop_duplicates("adsh").set_index("adsh").value
    m = media.reindex(primo.index)
    strano = (primo.ordine < 2) & m.notna() & ((primo.value / m > 20) | (primo.value / m < 0.05))
    primo.loc[strano, "value"] = m[strano]
    x = primo.reset_index()[["adsh", "cik", "accettato", "value", "form", "sic", "tag"]].rename(columns={"value": "azioni"})
    x.to_parquet(f)
    print("depositi con azioni", len(x), "corretti con la media", int(strano.sum()))
    return x


def frazionamenti_per_societa(L):
    s = pd.read_parquet(DATI / "frazionamenti.parquet").dropna(subset=["sim"])
    s["g"] = pd.to_datetime(s.g)
    s = attacca(s[(s.molt > 0) & (s.molt != 1)].reset_index(drop=True), L)
    return s


def anno_classifica(anno, d, L, A, S, esclusi, nomi):
    """Tutte le serie con un prezzo il giorno d: sim, asof, cik, close, dol20, azioni, cap, stato."""
    b = pd.read_parquet(DATI / f"grezze_{anno}.parquet")
    b = b[b.g <= d].sort_values(["sim", "g"])
    sedute = np.sort(b.g.unique())[-20:]
    u = b[b.g.isin(sedute)].assign(dol=lambda z: z.c * z.v)
    dol = u.groupby("sim").dol.mean()
    x = b[b.g == d].drop_duplicates("sim").reset_index(drop=True)
    x["dol20"] = dol.reindex(x.sim).to_numpy()
    x = attacca(x, L)
    motivo = x.sim.map(esclusi)
    motivo[x["asof"] & (motivo == "fondo") & x.cik.notna()] = None          # simbolo di allora riusato oggi da un fondo
    suff = x.sim.str.contains(r"\.(?:PR|WS|U|RT|WT|R|W)$", regex=True)
    senza_nome = x.sim.map(nomi).isna() & x.sim.str.match(r"^[A-Z]{4}[WRU]$")
    motivo[motivo.isna() & (suff | senza_nome)] = "non ordinaria"
    x["motivo"] = motivo
    D = A[A.accettato < d + pd.Timedelta(hours=16)].sort_values("accettato").drop_duplicates("cik", keep="last").set_index("cik")
    k = x.cik.fillna(-1).astype("int64")
    for c in ("azioni", "accettato", "form", "sic"):
        x[c] = D[c].reindex(k).to_numpy()
    s = S[S.g <= d]
    per_cik = {c: z.drop_duplicates("g") for c, z in s.dropna(subset=["cik"]).groupby("cik")}
    per_sim = {c: z.drop_duplicates("g") for c, z in s[s.cik.isna()].groupby("sim")}
    f = np.ones(len(x))
    for i, (sim, cik, acc) in enumerate(zip(x.sim, x.cik, x.accettato)):
        if pd.isna(acc):
            continue
        for z in (per_cik.get(cik), per_sim.get(sim)):
            if z is not None:
                f[i] *= z.molt[z.g > acc.normalize()].prod()
    x["azioni"] = x.azioni * f
    x.loc[x.motivo.isna() & x.form.isin(ESTERI), "motivo"] = "estera"
    x.loc[x.motivo.isna() & (x.sic.astype(str) == "6770"), "motivo"] = "veicolo"
    # la stessa serie di prezzi sotto due simboli (cambio di nome o fusione) conta una volta sola: resta quella con il deposito più recente
    imp = b.groupby("sim")[["g", "c", "v"]].apply(lambda z: hash((tuple(z.g.tail(15)), tuple(z.c.tail(15)), tuple(z.v.tail(15)))))
    x["impronta"] = imp.reindex(x.sim).to_numpy()
    ordine = x[x.motivo.isna()].assign(ha=lambda z: z.azioni.notna()).sort_values(["ha", "accettato", "sim"], ascending=[False, False, True])
    x.loc[ordine.index[ordine.impronta.duplicated()], "motivo"] = "doppione"
    y = x[x.motivo.isna() & x.cik.notna()].sort_values(["cik", "dol20"], ascending=[True, False]).drop_duplicates("cik")
    y = y[y.azioni.notna() & (y.c >= 1)].assign(cap=lambda z: z.azioni * z.c).sort_values("cap", ascending=False)
    y["posizione"] = np.arange(1, len(y) + 1)
    return x, y


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    esclusi, nomi = lista_esclusi()
    L, A = legame(), azioni()
    S = frazionamenti_per_societa(L)
    G = date()
    tutte, classifiche, E, conti = {}, {}, [], []
    for anno in range(2016, 2025):
        d = G.classifica[anno]
        x, y = anno_classifica(anno, d, L, A, S, esclusi, nomi)
        tutte[anno], classifiche[anno] = x, y
        y.to_parquet(DATI / f"classifica_{anno}.parquet", index=False)
        x.to_parquet(DATI / f"serie_{anno}.parquet", index=False)
    for anno in range(2017, 2025):
        x0, y0, y = tutte[anno - 1], classifiche[anno - 1], classifiche[anno]
        pos0 = dict(zip(y0.cik, y0.posizione))
        quot_cik = set(x0.cik.dropna())
        quot_sim = set(x0.sim)
        noto_sotto = set(x0.cik[x0.motivo.isna() & x0.cik.notna() & (x0.c < 1)])
        fascia = y[(y.posizione >= 1001) & (y.posizione <= 3000)]
        stato = []
        for r in fascia.itertuples():
            p = pos0.get(r.cik)
            if p is not None:
                stato.append("entrante" if p > 3000 else "c'era")
            elif r.cik in noto_sotto:
                stato.append("entrante")
            elif r.cik in quot_cik or r.sim in quot_sim:
                stato.append("ignota")
            else:
                stato.append("entrante")
        fascia = fascia.assign(anno=anno, stato=stato, pos_prima=[pos0.get(c) for c in fascia.cik], quotata_prima=[c in quot_cik or s in quot_sim for c, s in zip(fascia.cik, fascia.sim)])
        fascia.to_parquet(DATI / f"fascia_{anno}.parquet", index=False)
        e = fascia[(fascia.stato == "entrante") & (fascia.dol20 >= 1e6)]
        E.append(e[["anno", "sim", "asof", "cik", "c", "azioni", "cap", "posizione", "pos_prima", "quotata_prima", "dol20"]])
        v = tutte[anno]
        conti.append(dict(anno=anno, serie=len(v), senza_cik_non_escluse=int((v.motivo.isna() & v.cik.isna()).sum()), senza_azioni=int((v.motivo.isna() & v.cik.notna() & v.azioni.isna()).sum()),
                          classificate=len(y), fascia=len(fascia), entranti_tutte=int((fascia.stato == "entrante").sum()), ignote=int((fascia.stato == "ignota").sum()), entranti_liquide=len(e),
                          entranti_non_quotate=int((~e.quotata_prima).sum()), taglio_1000_md=round(float(y.cap.iloc[999]) / 1e9, 2), taglio_3000_milioni=round(float(y.cap.iloc[min(2999, len(y) - 1)]) / 1e6)))
    pd.concat(E).rename(columns={"c": "chiusura_classifica", "sim": "simbolo"}).to_csv(QUI / "entranti.csv", index=False)
    c = pd.DataFrame(conti)
    c.to_csv(QUI / "conti_classifica.csv", index=False)
    print(c.T.to_string(header=False))


if __name__ == "__main__":
    main()
