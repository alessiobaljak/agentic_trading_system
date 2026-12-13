"""Prova 32: dalle righe lette dei rapporti agli eventi (un'operazione pubblicata = un evento). Regole: VERIFICA.md punti 2, 3, 5, 20, 21.
Non guarda nessun prezzo."""
from __future__ import annotations

import re

import pandas as pd

from stock.ricerca import dati_comuni as dc

from stock.ricerca.prova_032 import leggi_rapporti as lr, scarica_rapporti as sc

ANNI = range(2015, 2025)
REGEX_FONDI = (r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|"
               r"Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b")   # la stessa di dati_comuni.universo_mensile
SIMBOLO_VALIDO = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")


def normalizza_simbolo(t: str) -> str:
    return (t or "").strip().upper().replace("/", ".")


def indice_completo() -> pd.DataFrame:
    """Tutti i rapporti P depositati fino al 31/12/2024: doc_id, membro (cognome + nome), depositato, anno_zip."""
    righe = sc.tutti_gli_indici()
    d = pd.DataFrame(righe).rename(columns={"anno": "anno_zip"})
    d["membro"] = (d["cognome"].str.upper() + "|" + d["nome"].str.upper())
    d["depositato"] = pd.to_datetime(d["depositato"])
    return d[["doc_id", "membro", "depositato", "anno_zip"]].drop_duplicates("doc_id")


def stati_rapporti() -> pd.DataFrame:
    parti = []
    for a in ANNI:
        f = sc.DATI / f"p32_stato_{a}.csv"
        if f.exists():
            parti.append(pd.read_csv(f, dtype={"doc_id": str}))
    return pd.concat(parti, ignore_index=True)


def righe_lette() -> pd.DataFrame:
    parti = []
    for a in ANNI:
        f = sc.DATI / f"p32_righe_{a}.csv.gz"
        if f.exists():
            parti.append(pd.read_csv(f, dtype={"doc_id": str, "ticker": str, "asset_type": str, "owner": str}, keep_default_na=False,
                                     na_values={"amount_low": [""], "amount_high": [""]}))
    d = pd.concat(parti, ignore_index=True)
    d["owner"] = d["owner"].fillna("")
    return d


def costruisci_eventi() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(eventi, conteggi per anno di deposito). Eventi: membro, ticker, tipo ('P' acquisto, 'S' vendita anche parziale), depositato, doc_id,
    importo (estremo inferiore), solo_membro (bool), data_operazione, ritardo_giorni."""
    idx = indice_completo()
    st = stati_rapporti().merge(idx, on="doc_id", how="inner")
    st["anno"] = st["depositato"].dt.year
    r = righe_lette().merge(idx[["doc_id", "membro", "depositato"]], on="doc_id", how="inner")
    r["anno"] = r["depositato"].dt.year
    conti = st.groupby("anno").agg(rapporti_p=("doc_id", "count"), con_testo=("stato", lambda s: int((s == "testo").sum())),
                                   scansionati=("stato", lambda s: int((s == "scansionato").sum())),
                                   mancanti=("stato", lambda s: int((s == "mancante").sum())),
                                   con_testo_senza_righe=("righe", lambda s: 0), righe_st_lette=("righe_st", "sum"))
    conti["con_testo_senza_righe"] = st[(st["stato"] == "testo") & (st["righe"] == 0)].groupby("anno")["doc_id"].count().reindex(conti.index).fillna(0).astype(int)
    conti["righe_tipo_non_st"] = (r[~r["asset_type"].isin(["ST", ""])].groupby("anno").size().reindex(conti.index).fillna(0).astype(int))
    # I rapporti fino al 2018 circa NON hanno il codice titolo [ST] (VERIFICA.md punto 25): le righe senza codice si tengono se hanno un simbolo
    # presente nell'elenco di Alpaca (azioni di NYSE, NASDAQ, AMEX, anche uscite) e il nome non e' un fondo; i codici OP, MF, ... restano fuori.
    s = r[r["asset_type"].isin(["ST", ""]) & (r["type"].isin(["P", "S", "S (partial)"]))].copy()
    s["tipo"] = s["type"].str[0]
    s["ticker"] = s["ticker"].map(normalizza_simbolo)
    tit = dc.elenco_titoli()
    nomi = tit.set_index("simbolo")["nome"].astype(str)
    fondi = set(nomi[nomi.str.contains(REGEX_FONDI, case=False, regex=True)].index) | set(dc.FONDI)
    s["codice"] = ["ST" if a == "ST" else "assente" for a in s["asset_type"]]
    conti["righe_senza_codice"] = s[s["codice"] == "assente"].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    fuori = (s["codice"] == "assente") & ~s["ticker"].isin(set(tit["simbolo"]))
    conti["righe_senza_codice_non_in_elenco"] = s[fuori].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    isfondo = s["ticker"].isin(fondi)
    conti["righe_fondo_tolte"] = s[isfondo & ~fuori].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    s = s[~fuori & ~isfondo]
    conti["righe_st_tipo_pse"] = s.groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    senza = (s["ticker"] == "") | ~s["ticker"].str.fullmatch(SIMBOLO_VALIDO)
    conti["righe_senza_simbolo_valido"] = s[senza].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    s = s[~senza]
    s["importo"] = s["amount_low"].fillna(0).astype(float)
    s["solo_membro_riga"] = s["owner"].eq("")
    s["data_operazione"] = pd.to_datetime(s["date"])
    # doppioni dentro lo stesso rapporto (punto 3) -> un evento per (rapporto, membro, titolo, tipo)
    g = s.groupby(["doc_id", "membro", "ticker", "tipo"], sort=False)
    e = g.agg(codice=("codice", "first"), depositato=("depositato", "first"), importo=("importo", "max"), solo_membro=("solo_membro_riga", "all"),
              data_operazione=("data_operazione", "min"), data_op_chiave=("date", lambda x: "|".join(sorted(set(x)))),
              fascia_chiave=("importo", lambda x: "|".join(str(int(v)) for v in sorted(set(x))))).reset_index()
    conti["eventi_dopo_doppioni_rapporto"] = e.groupby(e["depositato"].dt.year).size().reindex(conti.index).fillna(0).astype(int)
    # rapporti corretti (punto 2): stessa operazione ripubblicata -> vale la prima pubblicazione
    e = e.sort_values(["depositato", "doc_id"]).reset_index(drop=True)
    chiave = ["membro", "ticker", "tipo", "data_op_chiave", "fascia_chiave"]
    dup = e.duplicated(chiave, keep="first")
    conti["ripubblicazioni_tolte"] = e[dup].groupby(e[dup]["depositato"].dt.year).size().reindex(conti.index).fillna(0).astype(int)
    e = e[~dup].reset_index(drop=True)
    e["ritardo_giorni"] = (e["depositato"] - e["data_operazione"]).dt.days
    conti["eventi"] = e.groupby(e["depositato"].dt.year).size().reindex(conti.index).fillna(0).astype(int)
    return e.drop(columns=["data_op_chiave", "fascia_chiave"]), conti
