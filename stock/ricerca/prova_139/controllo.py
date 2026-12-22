"""Prova 139, primo passo: controllo dell'archivio (REGOLE.md; letture in AMBIGUITA.md, parte A). Nessun prezzo dopo una notizia:
si usano le barre mensili (per scegliere le 500) e il solo volume giornaliero attorno ai comunicati dei risultati.
Il file `nasdaq_exteral_data` contiene anche tutte le righe di `All_external` (controllato in profilo.py): basta lui.
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_139.controllo
"""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RICERCA = QUI.parent
DATI, RIS = QUI / "dati", QUI / "risultati"
P134 = RICERCA / "prova_134" / "dati"
SEC = RICERCA / "dati" / "p22_sec"
ANNI = range(2016, 2024)
SOGLIA_COPERTURA, SOGLIA_DATE, ANNI_MINIMI = 0.60, 90, 3
SEME = 139

RISULTATO = re.compile(r"\b(earnings|eps|results|quarter(ly)?|q[1-4]|revenues?|profit|sales|loss|ffo)\b", re.I)
ANNUNCIO = re.compile(r"\b(reports?|reported|posts?|posted|announces?|announced|beats?|miss(es|ed)?|tops?|topped|surpass(es|ed)?|"
                      r"exceeds?|exceeded|lags?|lagged|results|transcript|swings?|vs\.?|versus)\b", re.I)
ANTEPRIMA = re.compile(r"\b(preview|expect(s|ed|ations)?|ahead of|to report|will report|to announce|upcoming|should you|what to|can .{0,40}beat|"
                       r"likely|gear(s|ing)? up|on deck|scheduled|before (the )?(earnings|report)|(earnings|release|conference call) date|"
                       r"estimated to|poised|analyst estimates suggest|in the cards|what'?s in store|factors)\b", re.I)


def di_risultato(titolo: str) -> bool:
    return bool(RISULTATO.search(titolo) and ANNUNCIO.search(titolo) and not ANTEPRIMA.search(titolo))


def mensili() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Barre mensili di Alpaca (non rettificate) per entita', anche uscite (scaricate dalla prova 134). Fino al 31/12/2023."""
    e = pd.read_csv(P134 / "entita.csv", keep_default_na=False)
    e = e[~e["fondo_o_non_azione"].astype(str).eq("True")]
    pezzi = []
    for asof, g in e.groupby("asof"):
        d = pd.read_csv(P134 / f"mensili_{asof or 'oggi'}.csv.gz", dtype={"simbolo": str}, keep_default_na=False,
                        na_values={"vw": [""]})
        d = d.merge(g[["ent", "simbolo"]], on="simbolo")
        pezzi.append(d[(d["data"] >= "2016-01-01") & (d["data"] <= "2023-12-31") & (d["v"] > 0)])
    m = pd.concat(pezzi, ignore_index=True)
    m["dollari"] = m["v"] * m["vw"].fillna(m["c"])
    m["anno"], m["mese"] = m["data"].str[:4].astype(int), m["data"].str[:7]
    return m, e


def le_500(m: pd.DataFrame) -> pd.DataFrame:
    t = m.groupby(["anno", "ent"])["dollari"].sum().reset_index()
    return t.sort_values(["anno", "dollari"], ascending=[True, False]).groupby("anno").head(500)


def notizie(simboli: set[str]) -> pd.DataFrame:
    """Le notizie 2015-12 / 2024-01 dei soli simboli chiesti: simbolo, data e ora (UTC), titolo, indirizzo."""
    f = DATI / "notizie_500.pkl"
    if f.exists():
        return pd.read_pickle(f)
    pezzi = []
    for d in pd.read_csv(DATI / "nasdaq_exteral_data.csv.gz", usecols=["Date", "Article_title", "Stock_symbol", "Url"], dtype=str,
                         keep_default_na=False, chunksize=1_000_000):
        d["Stock_symbol"] = d["Stock_symbol"].str.upper().str.strip()
        d = d[d["Stock_symbol"].isin(simboli) & (d["Date"] >= "2015-12-01") & (d["Date"] < "2024-02-01")]
        pezzi.append(d)
    n = pd.concat(pezzi, ignore_index=True)
    ora = pd.to_datetime(n["Date"].str[:19], format="%Y-%m-%d %H:%M:%S")
    vera = n["Date"].str[11:19].ne("00:00:00")
    ny = ora.dt.tz_localize("UTC").dt.tz_convert(ZoneInfo("America/New_York")).dt.tz_localize(None)
    n["giorno"] = ora.where(~vera, ny).dt.normalize()
    n["con_ora"] = vera
    n = n.rename(columns={"Stock_symbol": "simbolo", "Article_title": "titolo", "Url": "url"}).drop(columns="Date")
    n.to_pickle(f)
    return n


# ------------------------------------------------------------------ 1. copertura
def copertura(m, e, top, n):
    alias = {r.ent: set(r.alias.split()) | {r.simbolo} for r in e[e["ent"].isin(top["ent"])].itertuples()}
    ha = set(zip(n["simbolo"], n["giorno"].dt.strftime("%Y-%m")))
    ultimo = m.groupby("ent")["mese"].max()
    pos = pd.read_csv(P134 / "mensili_oggi.csv.gz", usecols=["data"])["data"].max()[:7]   # ultimo mese dei dati
    fine = max(pos, ultimo.max())
    k = m.merge(top[["anno", "ent"]], on=["anno", "ent"])[["anno", "ent", "mese"]].drop_duplicates()
    k["coperta"] = [any((s, mm) in ha for s in alias[x]) for x, mm in zip(k["ent"], k["mese"])]
    k["uscita"] = k["ent"].map(ultimo) < "2023-12"
    righe = []
    for a, g in k.groupby("anno"):
        u = g[g["uscita"]]
        tit = g.groupby("ent")["coperta"].max()
        righe.append({"anno": a, "titoli": int(g["ent"].nunique()), "coppie": len(g), "quota_coperta": g["coperta"].mean(),
                      "buono": bool(g["coperta"].mean() >= SOGLIA_COPERTURA), "titoli_senza_nessuna_notizia": int((~tit).sum()),
                      "uscite": int(u["ent"].nunique()), "quota_coperta_uscite": u["coperta"].mean() if len(u) else np.nan,
                      "quota_coperta_rimaste": g[~g["uscita"]]["coperta"].mean()})
    return pd.DataFrame(righe), alias, fine


# ------------------------------------------------------------------ 2. date
def comunicati() -> pd.DataFrame:
    """8-K voce 2.02 dalla prova 22: simbolo (di oggi), giorno di deposito."""
    sc = json.loads((SEC / "simboli_cik.json").read_text())
    righe = []
    for s, cik in sc.items():
        f = SEC / f"sub_{cik:010d}.json.gz"
        if f.exists():
            righe += [(s, r[2]) for r in json.load(gzip.open(f, "rt")) if r[0] == "8-K"]
    return pd.DataFrame(righe, columns=["simbolo", "deposito"]).drop_duplicates()


def date_vere(m, e, top, n, alias, anni_buoni):
    from stock.ricerca.prova_134 import scarica as S

    c = comunicati()
    c["deposito"] = pd.to_datetime(c["deposito"])
    c["anno"] = c["deposito"].dt.year
    c = c[c["anno"].isin(anni_buoni)]
    # il simbolo di oggi -> entita' fra le 500 di quell'anno
    chiave = {}
    for r in top.itertuples():
        for s in alias[r.ent]:
            chiave.setdefault((r.anno, s), r.ent)
    c["ent"] = [chiave.get((a, s)) for a, s in zip(c["anno"], c["simbolo"])]
    c = c.dropna(subset=["ent"]).drop_duplicates(["ent", "deposito"]).sort_values(["deposito", "simbolo"]).reset_index(drop=True)
    c["ent"] = c["ent"].astype(int)
    info = e.set_index("ent")
    ordine = np.random.default_rng(SEME).permutation(len(c))
    spy = pd.DatetimeIndex(pd.to_datetime([r[1] for r in S.barre(["SPY"], "1Day", "raw", "", fine="2023-12-31")]))
    per_simbolo = {s: g for s, g in n[n["titolo"].map(di_risultato)].groupby("simbolo")}
    righe, scartati = [], 0
    for i in ordine:
        if len(righe) == 100:
            break
        r = c.iloc[i]
        x = info.loc[r.ent]
        p = spy.searchsorted(r.deposito)
        if p < 2 or p + 2 >= len(spy):
            scartati += 1
            continue
        barre = S.barre([x["simbolo"]], "1Day", "raw", x["asof"], inizio=str(spy[p - 2].date()), fine=str(spy[p + 2].date()))
        if not barre:
            scartati += 1
            continue
        salto = pd.Timestamp(max(barre, key=lambda b: b[6])[1])
        nn = [per_simbolo[s] for s in alias[r.ent] if s in per_simbolo]
        nn = pd.concat(nn) if nn else n.iloc[:0]
        nn = nn[(nn["giorno"] >= salto - pd.Timedelta(days=10)) & (nn["giorno"] <= salto + pd.Timedelta(days=10))]
        riga = {"simbolo": r.simbolo, "deposito": r.deposito.date(), "salto_volume": salto.date(), "notizie_di_risultato": len(nn),
                "prima_notizia": "", "distanza_giorni_di_borsa": np.nan, "entro_un_giorno": False, "una_entro_un_giorno": False,
                "titolo": ""}
        if len(nn):
            nn = nn.sort_values(["giorno", "titolo"])
            pj = spy.searchsorted(salto)
            dist = spy.searchsorted(nn["giorno"].to_numpy()) - pj   # un giorno senza borsa vale il giorno di borsa dopo
            riga.update(prima_notizia=nn["giorno"].iloc[0].date(), distanza_giorni_di_borsa=int(dist[0]),
                        entro_un_giorno=bool(abs(dist[0]) <= 1), una_entro_un_giorno=bool((np.abs(dist) <= 1).any()),
                        titolo=nn["titolo"].iloc[0][:160])
        righe.append(riga)
    return pd.DataFrame(righe), len(c), scartati


def main():
    RIS.mkdir(exist_ok=True)
    m, e = mensili()
    top = le_500(m)
    simboli = set()
    for r in e[e["ent"].isin(top["ent"])].itertuples():
        simboli |= set(r.alias.split()) | {r.simbolo}
    n = notizie(simboli)
    cop, alias, _ = copertura(m, e, top, n)
    cop.to_csv(RIS / "copertura_per_anno.csv", index=False)
    buoni = [int(a) for a in cop.loc[cop["buono"], "anno"]]
    print(cop.round(3).to_string(index=False))
    esito = {"anni_buoni": buoni}
    if buoni:
        d, popolazione, scartati = date_vere(m, e, top, n, alias, buoni)
        d.to_csv(RIS / "date_100_risultati.csv", index=False)
        con = d[d["notizie_di_risultato"] > 0]
        esito.update(popolazione_comunicati=popolazione, scartati_senza_barre=scartati, estratti=len(d),
                     prima_entro_un_giorno=int(d["entro_un_giorno"].sum()), con_notizia_di_risultato=len(con),
                     prima_entro_un_giorno_fra_i_con_notizia=float(con["entro_un_giorno"].mean()) if len(con) else None,
                     almeno_una_entro_un_giorno=int(d["una_entro_un_giorno"].sum()))
    esito["passa"] = bool(len(buoni) >= ANNI_MINIMI and esito.get("prima_entro_un_giorno", 0) >= SOGLIA_DATE)
    (RIS / "esito_controllo.json").write_text(json.dumps(esito, indent=1))
    print(json.dumps(esito))


if __name__ == "__main__":
    main()
