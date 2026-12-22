"""Prova 48: le «migliori idee» dei gestori dai 13F (regole: REGOLE.md; letture: VERIFICA.md e AMBIGUITA.md).
Lancio (dalla radice del repo, sempre con PYTHONDONTWRITEBYTECODE=1):
    python3 -m stock.ricerca.prova_048.prova date     # controllo delle date di deposito contro l'indice di EDGAR
    python3 -m stock.ricerca.prova_048.prova cusip    # elenco dei CUSIP da mappare con OpenFIGI
    python3 -m stock.ricerca.prova_048.prova cik      # controllo dei simboli (prezzo implicito) ed elenco dei CIK
    python3 -m stock.ricerca.prova_048.prova esegui   # le 6 varianti + controlli, scrive risultati/ e varianti.csv
Niente dopo il 31 dicembre 2024 (vault)."""
from __future__ import annotations

import csv
import glob
import gzip
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import contanti, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_031 import universo as un
from stock.ricerca.prova_048 import p48_esame as pe

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
DATI = QUI / "dati"
D13 = DATI / "13f"
FIGI = DATI / "figi.csv"
RIS = QUI / "risultati"
PANNELLO = RADICE / "stock/ricerca/prova_134/dati/pulito.pkl"
SPY_YAHOO = RADICE / "stock/ricerca/dati/yahoo_SPY.csv"
TICKERS_SEC = RADICE / "stock/ricerca/dati/sec_company_tickers.json"
COSTI = RADICE / "stock/ricerca/prova_030/risultati/costi_per_fascia.csv"
FINE = vault.FINE_SVILUPPO
GIORNI_ATTESA = 46
N_AMMESSO = (10, 150)
VALORE_MIN = 100e6
TRIM_MIN = 8
FINESTRA = 252
GIORNI_MIN = 20
N_UNIVERSO = 1000
QUOTA_MIN = 0.85
SOGLIA_PREZZO = math.log(1.10)
SPY_BP = 1.5e-4
MESI_MIN = 105
PRIMI = [pd.Timestamp("2015-09-30"), pd.Timestamp("2015-12-31")]      # trimestri senza prezzi nel pannello (AMBIGUITA A12)
SCALA = "giorni (esame) e mesi; ordini ogni trimestre dopo il 46° giorno, 2016-2024"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "mesi", "rend_annuo_conto",
         "discesa_max", "spy_annuo", "spy_discesa", "sharpe_oltre_contanti", "t_robusto", "probabilita", "p_batte_spy",
         "anni_non_positivi", "costo_medio_annuo", "criterio_proprietario", "esito", "esito_lettura_regole_N6", "note"]
NOMI = {1: "V1 20 idee", 2: "V2 50 idee", 3: "V3 20 idee nuove", 4: "V4 20 idee dei bravi", 5: "V5 50 idee dei bravi", 6: "V6 20 acquisti dei bravi"}
PARAMETRI = {1: dict(n=20, filtro="tutti"), 2: dict(n=50, filtro="tutti"), 3: dict(n=20, filtro="nuove"),
             4: dict(n=20, filtro="bravi"), 5: dict(n=50, filtro="bravi"), 6: dict(n=20, filtro="acquisti_bravi")}


# ------------------------------------------------------------------------------------------------ dati 13F e controllo delle date
def fine_trimestre(x) -> pd.Series:
    return pd.to_datetime(x).dt.to_period("Q").dt.end_time.dt.normalize()


def depositi() -> pd.DataFrame:
    dep = pd.concat([pd.read_csv(f, dtype={"CIK": str, "ACCESSION_NUMBER": str}, parse_dates=["FILING_DATE", "PERIODOFREPORT"])
                     for f in sorted(glob.glob(str(D13 / "dep_*.csv.gz")))], ignore_index=True)
    dep = dep.drop_duplicates("ACCESSION_NUMBER")
    dep = dep[dep["SUBMISSION_TYPE"].isin(["13F-HR", "13F-HR/A"]) & dep["PERIODOFREPORT"].notna() & dep["FILING_DATE"].notna()].copy()
    dep["CIK"] = dep["CIK"].str.lstrip("0")
    dep["q"] = fine_trimestre(dep["PERIODOFREPORT"])
    return dep


def controllo_date():
    """Ogni deposito: data dei Data Sets contro «Date Filed» dell'indice di EDGAR (AMBIGUITA A4)."""
    dep = depositi()
    ufficiale = {}
    for f in sorted(glob.glob(str(DATI / "indice" / "master_*.gz"))):
        with gzip.open(f, "rt", encoding="latin-1") as fh:
            for riga in fh:
                p = riga.rstrip("\n").split("|")
                if len(p) == 5 and p[2].startswith("13F-HR"):
                    ufficiale[p[4].rsplit("/", 1)[-1][:-4]] = p[3]
    u = pd.to_datetime(dep["ACCESSION_NUMBER"].map(ufficiale))
    manca = u.isna()
    diversi = (~manca) & (u != dep["FILING_DATE"])
    prima = dep["FILING_DATE"] <= dep["PERIODOFREPORT"]
    corr = dep.loc[diversi, ["ACCESSION_NUMBER", "CIK", "q", "FILING_DATE"]].assign(indice_edgar=u[diversi])
    corr.to_csv(RIS / "date_diverse.csv", index=False)
    rit = (dep["FILING_DATE"] - dep["q"]).dt.days
    orig = dep["SUBMISSION_TYPE"] == "13F-HR"
    out = {"depositi": int(len(dep)), "in_indice": int((~manca).sum()), "non_trovati": int(manca.sum()), "data_diversa": int(diversi.sum()),
           "depositati_prima_della_fine_trimestre": int(prima.sum()),
           "originali_entro_46_giorni": float((rit[orig] <= 46).mean()), "ritardo_mediano_giorni": float(rit[orig].median())}
    (RIS / "controllo_date.json").write_text(json.dumps(out, indent=1))
    print(out)
    return out


def carica_13f():
    dep = depositi()
    div = RIS / "date_diverse.csv"
    if div.exists():
        d = pd.read_csv(div, dtype={"ACCESSION_NUMBER": str}, parse_dates=["indice_edgar", "FILING_DATE"])
        if len(d):
            piu = d.set_index("ACCESSION_NUMBER")[["indice_edgar", "FILING_DATE"]].max(axis=1)
            x = dep["ACCESSION_NUMBER"].map(piu)
            dep["FILING_DATE"] = x.where(x.notna(), dep["FILING_DATE"])
    dep = dep[dep["FILING_DATE"] <= FINE]
    buoni = set(dep["ACCESSION_NUMBER"])
    pezzi = []
    for f in sorted(glob.glob(str(D13 / "red_*.csv.gz"))):
        r = pd.read_csv(f, dtype={"ACCESSION_NUMBER": str, "CUSIP": str}, usecols=["ACCESSION_NUMBER", "CUSIP", "SSHPRNAMT", "VALORE_USD"])
        r = r[r["ACCESSION_NUMBER"].isin(buoni) & (r["VALORE_USD"] > 0) & (r["SSHPRNAMT"] > 0)]
        g = r.groupby("ACCESSION_NUMBER")["CUSIP"]
        n = g.transform("size")
        tot = r.groupby("ACCESSION_NUMBER")["VALORE_USD"].transform("sum")
        pezzi.append(r[(n >= N_AMMESSO[0]) & (n <= N_AMMESSO[1]) & (tot >= VALORE_MIN / 2)])
    red = pd.concat(pezzi, ignore_index=True).drop_duplicates(["ACCESSION_NUMBER", "CUSIP"])
    return dep, red


def elenco_cusip():
    dep, red = carica_13f()
    q = red["ACCESSION_NUMBER"].map(dep.set_index("ACCESSION_NUMBER")["q"])
    tot = red[q >= PRIMI[0]].groupby("CUSIP")["VALORE_USD"].sum().sort_values(ascending=False)
    (DATI / "cusip_da_mappare.txt").write_text("\n".join(tot.index))
    print(len(tot), "CUSIP da mappare;", len(red), "righe")


def leggi_figi() -> dict:
    """{CUSIP: "SIMBOLO [SIMBOLO ...]"}: prima richiesta, corretta dalla seconda (AMBIGUITA A13)."""
    f = pd.read_csv(FIGI, dtype=str, keep_default_na=False).drop_duplicates("cusip")
    out = {c: t.strip() for c, t in zip(f["cusip"], f["ticker"]) if t.strip()}
    g = pd.read_csv(DATI / "figi2.csv", dtype=str, keep_default_na=False).drop_duplicates("cusip")
    out.update({c: t.strip() for c, t in zip(g["cusip"], g["tickers"]) if t.strip()})
    return {c: t.upper().replace("/", ".") for c, t in out.items()}


# ------------------------------------------------------------------------------------------------ pannello
class Pannello:
    """Colonne = tratti di serie (seg) della prova 134: un titolo uscito resta, un buco spezza la serie."""
    def __init__(self):
        x = pd.read_pickle(PANNELLO)
        b, self.date = x["barre"], pd.DatetimeIndex(x["cal"])
        self.alias, self.azioni = x["alias"], x["azioni"]
        vault.controlla_serie(self.date)
        n_seg = int(b["seg"].max()) + 1
        T = len(self.date)
        p, s = b["p"].to_numpy(), b["seg"].to_numpy()
        self.C, self.R, self.D = np.full((T, n_seg), np.nan), np.full((T, n_seg), np.nan), np.zeros((T, n_seg))
        self.C[p, s] = b["c_a"].to_numpy()
        self.R[p, s] = b["c_r"].to_numpy()
        self.D[p, s] = np.nan_to_num(b["dollari"].to_numpy())
        primo = b.drop_duplicates("seg").sort_values("seg")
        self.ent = primo["ent"].to_numpy()
        self.simbolo = primo["simbolo"].astype(str).to_numpy()
        self.Cf = pd.DataFrame(self.C).ffill().to_numpy()
        self.seg_di_ent: dict[int, list] = {}
        for k, e in enumerate(self.ent):
            self.seg_di_ent.setdefault(int(e), []).append(k)
        self.ent_di_simbolo: dict[str, set] = {}
        for e in self.seg_di_ent:
            for t in str(self.alias.get(e, "")).split() + [self.simbolo[self.seg_di_ent[e][0]]]:
                self.ent_di_simbolo.setdefault(t.replace("/", "."), set()).add(e)

    def ultimo(self, d) -> int:
        return int(np.searchsorted(self.date.to_numpy("datetime64[ns]"), np.datetime64(pd.Timestamp(d), "ns"), side="right")) - 1

    def primo_dopo(self, d) -> int:
        return self.ultimo(d) + 1

    def candidati(self, ticker: str, q) -> list:
        """[(seg, chiusura non rettificata)] dei titoli con quel simbolo che hanno una barra nei 5 giorni di borsa fino alla fine di q
        (per i trimestri prima del 2016: il 4 gennaio 2016)."""
        i = max(self.ultimo(q), 0)
        out = []
        for e in self.ent_di_simbolo.get(ticker, ()):
            for k in self.seg_di_ent[e]:
                col = self.R[max(i - 4, 0):i + 1, k]
                v = col[np.isfinite(col)]
                if len(v):
                    out.append((k, float(v[-1])))
        return out


def legami(pan: Pannello, dep: pd.DataFrame, red: pd.DataFrame, figi: dict):
    """Corregge le unita' del VALUE per deposito (VERIFICA punto 6) e lega (CUSIP, trimestre) al seg con il prezzo implicito (A2, A12).
    Restituisce (red con q, seg, ticker), {(cusip, q): prezzo implicito}, conti."""
    q_di = dep.set_index("ACCESSION_NUMBER")["q"]
    red = red.assign(q=red["ACCESSION_NUMBER"].map(q_di))
    red = red[red["q"] >= PRIMI[0]].reset_index(drop=True)
    red["ticker"] = red["CUSIP"].map(figi).fillna("")
    coppie = red.loc[red["ticker"] != "", ["CUSIP", "q", "ticker"]].drop_duplicates(["CUSIP", "q"])
    cand = {(c, q): [x for t1 in t.split() for x in pan.candidati(t1, q)] for c, q, t in coppie.itertuples(index=False) if q >= PRIMI[1] and q <= FINE}
    primo_raw = {k: v[0][1] for k, v in cand.items() if v}
    raw = np.array([primo_raw.get(k, np.nan) for k in zip(red["CUSIP"], red["q"])])
    r = (red["VALORE_USD"] / red["SSHPRNAMT"]) / raw
    g = r.groupby(red["ACCESSION_NUMBER"])
    med, n = g.median(), g.count()
    div = pd.Series(1.0, index=med.index)
    div[(n >= 3) & (med >= 300) & (med <= 3000)] = 1000.0
    div[(n >= 3) & (med >= 0.0003) & (med <= 0.003)] = 0.001
    red["VALORE_USD"] = red["VALORE_USD"] / red["ACCESSION_NUMBER"].map(div).fillna(1.0)
    # seconda passata (AMBIGUITA A14): depositi con errore di unità senza 3 posizioni confrontabili col mercato
    imp = red["VALORE_USD"] / red["SSHPRNAMT"]
    gr = imp.groupby([red["CUSIP"], red["q"]])
    r2 = (imp / gr.transform("median")).where(gr.transform("size") >= 5)
    g2 = r2.groupby(red["ACCESSION_NUMBER"])
    med2, n2 = g2.median(), g2.count()
    div2 = pd.Series(1.0, index=med2.index)
    div2[(n2 >= 3) & (med2 >= 300) & (med2 <= 3000)] = 1000.0
    div2[(n2 >= 3) & (med2 >= 0.0003) & (med2 <= 0.003)] = 0.001
    red["VALORE_USD"] = red["VALORE_USD"] / red["ACCESSION_NUMBER"].map(div2).fillna(1.0)
    # depositi illeggibili (AMBIGUITA A15): prezzi impliciti assurdi anche dopo le correzioni
    imp = red["VALORE_USD"] / red["SSHPRNAMT"]
    r3 = (imp / imp.groupby([red["CUSIP"], red["q"]]).transform("median")).where(imp.groupby([red["CUSIP"], red["q"]]).transform("size") >= 5)
    g3 = r3.groupby(red["ACCESSION_NUMBER"])
    med3, n3 = g3.median(), g3.count()
    via = set(med3[(n3 >= 3) & ((med3 >= 100) | (med3 <= 0.01))].index)
    m_imp = imp.groupby(red["ACCESSION_NUMBER"]).median()
    via |= set(m_imp[m_imp > 10000].index)
    red = red[~red["ACCESSION_NUMBER"].isin(via)].reset_index(drop=True)
    implicito = (red["VALORE_USD"] / red["SSHPRNAMT"]).groupby([red["CUSIP"], red["q"]]).median().to_dict()
    valore = red.groupby(["CUSIP", "q"])["VALORE_USD"].sum().to_dict()
    link, v_con, v_ok, falliti = {}, 0.0, 0.0, []
    for k, lista in cand.items():
        if not lista:
            continue
        p = implicito.get(k, np.nan)
        dist = [(abs(math.log(p / rw)) if p > 0 and rw > 0 else np.inf, s) for s, rw in lista]
        d, s = min(dist)
        v_con += valore.get(k, 0.0)
        if d <= SOGLIA_PREZZO:
            link[k] = s
            v_ok += valore.get(k, 0.0)
        else:
            falliti.append((k[0], k[1].date(), figi[k[0]], p, lista[0][1], valore.get(k, 0.0)))
    for (c, q) in list(implicito):                       # settembre 2015: stesso legame di dicembre 2015
        if q == PRIMI[0] and (c, PRIMI[1]) in link:
            link[(c, q)] = link[(c, PRIMI[1])]
    red["seg"] = [link.get(k, -1) for k in zip(red["CUSIP"], red["q"])]
    conti = {"depositi_unita_corrette": int((div != 1.0).sum()), "depositi_unita_corrette_seconda_passata": int((div2 != 1.0).sum()),
             "depositi_illeggibili_esclusi": len(via), "quota_verificata_del_valore_con_simbolo_nel_pannello": v_ok / v_con,
             "coppie_cusip_trimestre_con_candidato": int(sum(bool(v) for v in cand.values())), "legate": int(len(link)),
             "fallite": len(falliti)}
    pd.DataFrame(falliti, columns=["cusip", "q", "ticker", "prezzo_implicito", "chiusura", "valore"]).sort_values(
        "valore", ascending=False).head(200).to_csv(RIS / "simboli_falliti_primi200.csv", index=False)
    return red, implicito, conti


# ------------------------------------------------------------------------------------------------ CIK e valore di borsa
def cik_dei_titoli(pan: Pannello, ents: list) -> dict:
    sub = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob(str(DATI / "interni" / "sub_*.csv.gz")))],
                    ignore_index=True).dropna()
    sub["FILING_DATE"] = pd.to_datetime(sub["FILING_DATE"], format="%Y-%m-%d")
    sub["t"] = sub["ISSUERTRADINGSYMBOL"].str.upper().str.replace("/", ".").str.replace("-", ".").str.findall(r"[A-Z]+(?:\.[A-Z]+)?")
    sub = sub.explode("t").dropna(subset=["t"])
    per_t = {t: g[["FILING_DATE", "ISSUERCIK"]] for t, g in sub.groupby("t")}
    oggi = {v["ticker"].upper().replace("-", "."): int(v["cik_str"]) for v in json.loads(TICKERS_SEC.read_text()).values()}
    out, origine = {}, {"interni": 0, "elenco_sec": 0, "senza": 0}
    for e in ents:
        segs = pan.seg_di_ent[e]
        righe = np.flatnonzero(np.isfinite(pan.C[:, segs]).any(axis=1))
        a, b = pan.date[righe[0]] - pd.Timedelta(days=90), pan.date[righe[-1]] + pd.Timedelta(days=90)
        nomi = {t.replace("/", ".") for t in str(pan.alias.get(e, "")).split() + [pan.simbolo[segs[0]]]}
        voti = [per_t[t] for t in nomi if t in per_t]
        if voti:
            v = pd.concat(voti)
            v = v[(v["FILING_DATE"] >= a) & (v["FILING_DATE"] <= b)]
            if len(v):
                out[e] = int(v["ISSUERCIK"].value_counts().index[0])
                origine["interni"] += 1
                continue
        c = oggi.get(pan.simbolo[segs[0]]) if righe[-1] >= len(pan.date) - 5 else None
        if c:
            out[e] = c
            origine["elenco_sec"] += 1
        else:
            origine["senza"] += 1
    return out, origine


def prepara():
    RIS.mkdir(exist_ok=True)
    pan = Pannello()
    dep, red = carica_13f()
    red, implicito, conti = legami(pan, dep, red, leggi_figi())
    return pan, dep, red, implicito, conti


def elenco_cik():
    pan, dep, red, implicito, conti = prepara()
    ents = sorted({int(pan.ent[s]) for s in red.loc[red["seg"] >= 0, "seg"].unique()})
    cik, origine = cik_dei_titoli(pan, ents)
    (DATI / "cik_da_scaricare.txt").write_text("\n".join(str(c) for c in sorted(set(cik.values()))))
    (DATI / "cik_dei_titoli.json").write_text(json.dumps(cik))
    conti.update(titoli_legati=len(ents), origine_cik=origine, cik_distinti=len(set(cik.values())))
    (RIS / "controllo_simboli.json").write_text(json.dumps(conti, indent=1))
    print(conti)


def fattori_frazionamento(pan: Pannello, ents: list) -> tuple[np.ndarray, int]:
    """A(t, ent) = prodotto dei fattori dei frazionamenti fino a t: solo quelli che il prezzo non rettificato conferma (trappola 36)."""
    A = np.ones((len(pan.date), len(ents)))
    scartati = 0
    for j, e in enumerate(ents):
        segs = pan.seg_di_ent[e]
        raw = np.full(len(pan.date), np.nan)
        for k in segs:
            raw = np.where(np.isfinite(pan.R[:, k]), pan.R[:, k], raw)
        visti = set()
        for t in str(pan.alias.get(e, "")).split():
            for d, tipo, f in pan.azioni.get(t, []):
                if tipo not in ("frazionamento", "dividendo in azioni") or not f or (d, f) in visti:
                    continue
                visti.add((d, f))
                i = pan.ultimo(d - pd.Timedelta(days=1)) + 1
                if not 0 < i < len(pan.date):
                    continue
                prima, dopo = raw[:i][np.isfinite(raw[:i])], raw[i:][np.isfinite(raw[i:])]
                if not len(prima) or not len(dopo) or abs(dopo[0] / prima[-1] * f - 1) >= 0.30:
                    scartati += 1
                    continue
                A[i:, j] *= f
    return A, scartati


def valori_di_borsa(pan: Pannello, red: pd.DataFrame, implicito: dict, Ts: list) -> tuple[dict, dict]:
    """{T: {ent: valore}} con le funzioni della prova 31 (senza il filtro di 5 $)."""
    cik = {int(k): v for k, v in json.loads((DATI / "cik_dei_titoli.json").read_text()).items()}
    ents = sorted(cik)
    nomi = [str(e) for e in ents]
    col = {e: j for j, e in enumerate(ents)}
    A, scart_fraz = fattori_frazionamento(pan, ents)
    raw = np.full((len(pan.date), len(ents)), np.nan)
    for j, e in enumerate(ents):
        for k in pan.seg_di_ent[e]:
            raw[:, j] = np.where(np.isfinite(pan.R[:, k]), pan.R[:, k], raw[:, j])
    # righe in piu' prima del 2016: base dei fattori (A = 1) e le due date con il prezzo implicito dei 13F
    extra = np.full((1 + len(PRIMI), len(ents)), np.nan)
    for i, q in enumerate(PRIMI, start=1):
        x = red[(red["q"] == q) & (red["seg"] >= 0)].drop_duplicates("CUSIP")
        for c, s in zip(x["CUSIP"], x["seg"]):
            e = int(pan.ent[s])
            if e in col:
                extra[i, col[e]] = implicito[(c, q)]
    giorni = np.concatenate([np.array(["2009-01-01"], "datetime64[D]"), np.array([q.date() for q in PRIMI], "datetime64[D]"),
                             pan.date.to_numpy("datetime64[D]")])
    Craw = np.vstack([extra, raw])
    Afill = np.vstack([np.ones((len(extra), len(ents))), A])
    un.DATI = DATI                        # i fatti stanno in dati/p31_sec di questa prova
    un.PREZZO_MINIMO = 0.0
    fatti = un.fatti_azioni({str(e): c for e, c in cik.items()}, nomi)
    validi, scartati = {}, 0
    # come nella prova 31: i fatti depositati prima dei prezzi sono validi ma FUORI dal confronto dei valori impossibili (AMBIGUITA A17)
    A_confronto = Afill.copy()
    A_confronto[:len(extra)] = np.nan
    for s, serie in fatti.items():
        validi[s], n = un.validita_fatti(serie, A_confronto[:, col[int(s)]], giorni)
        scartati += n
    out, motivi = {}, {}
    for T in Ts:
        dopo = pd.Timestamp(T) + pd.Timedelta(days=1) if T in PRIMI else pan.date[pan.primo_dopo(T)]
        val, mot, _ = un.valore_di_borsa_mese(np.datetime64(dopo.date(), "D"), giorni, Craw, Afill, fatti, nomi, set(nomi), validi)
        out[T] = {e: float(v) for e, v in zip(ents, val) if np.isfinite(v)}
        motivi[str(T.date())] = {m: int((mot == m).sum()) for m in set(mot) if m}
    return out, {"frazionamenti_scartati": scart_fraz, "fatti_scartati": scartati, "esclusioni_per_trimestre": motivi}


# ------------------------------------------------------------------------------------------------ il segnale
def trimestre_precedente(T, k: int):
    return (T - pd.offsets.QuarterEnd(k)).normalize()


class Segnale:
    def __init__(self, pan, dep, red, valori):
        self.pan, self.dep, self.valori = pan, dep, valori
        red = red.sort_values("ACCESSION_NUMBER", kind="stable").reset_index(drop=True)
        self.cusip = red["CUSIP"].to_numpy()
        self.val = red["VALORE_USD"].to_numpy()
        self.seg = red["seg"].to_numpy()
        self.figi = (red["ticker"] != "").to_numpy()
        acc = red["ACCESSION_NUMBER"].to_numpy()
        ini = np.flatnonzero(np.r_[True, acc[1:] != acc[:-1]])
        fin = np.r_[ini[1:], len(acc)]
        self.fetta = {acc[i]: slice(i, f) for i, f in zip(ini, fin)}

    def scelta_depositi(self, noto):
        x = self.dep[self.dep["FILING_DATE"] <= noto]
        depositati = set(zip(x["CIK"], x["q"]))
        el = x[(x["SUBMISSION_TYPE"] == "13F-HR") | (x["AMENDMENTTYPE"] == "RESTATEMENT")]
        el = el.sort_values(["FILING_DATE", "ACCESSION_NUMBER"]).groupby(["CIK", "q"]).tail(1)
        return {(c, q): a for c, q, a in zip(el["CIK"], el["q"], el["ACCESSION_NUMBER"])}, depositati

    def calcola(self, T) -> dict:
        noto = T + pd.Timedelta(days=GIORNI_ATTESA)
        scelti, depositati = self.scelta_depositi(noto)
        valori = self.valori[T]
        totale = sum(valori.values())
        tr = [trimestre_precedente(T, k) for k in range(1, 13)]
        ammessi, idee, senza_valore = {}, {}, {}
        vt = vf = vp = vv = 0.0
        for c in sorted({c for (c, q) in scelti if q == T}):
            f = self.fetta.get(scelti[(c, T)])
            if f is None:
                continue
            val, seg = self.val[f], self.seg[f]
            n, tot = len(val), float(val.sum())
            if not (N_AMMESSO[0] <= n <= N_AMMESSO[1]) or tot < VALORE_MIN:
                continue
            if sum((c, q) in depositati for q in tr) < TRIM_MIN:
                continue
            ammessi[c] = scelti[(c, T)]
            vt += tot
            vf += float(val[self.figi[f]].sum())
            vp += float(val[seg >= 0].sum())
            cand = []
            for k in np.flatnonzero(seg >= 0):
                e = int(self.pan.ent[seg[k]])
                if e not in valori:
                    continue
                vv += float(val[k])
                cand.append((-(val[k] / tot - valori[e] / totale), str(self.pan.simbolo[seg[k]]), e))
            cand.sort()
            idee[c] = [(x[2], -x[0]) for x in cand[:3]]
        return {"T": T, "noto": noto, "scelti": scelti, "ammessi": ammessi, "idee": idee,
                "quota_figi": vf / vt if vt else float("nan"), "quota_pannello": vp / vt if vt else float("nan"),
                "quota_con_valore": vv / vt if vt else float("nan"), "valore_ammessi": vt}

    def rendimento_gestore(self, scelti: dict, c: str, T) -> float:
        tot = 1.0
        pan = self.pan
        for k in range(4, 0, -1):
            q0, q1 = trimestre_precedente(T, k), trimestre_precedente(T, k - 1)
            accn = scelti.get((c, q0))
            if accn is None or accn not in self.fetta:
                return float("nan")
            i0, i1 = pan.ultimo(q0), pan.ultimo(q1)
            if i0 < 0 or i1 < 0 or (q0 - pan.date[i0]).days > 7:
                return float("nan")
            f = self.fetta[accn]
            s, w = self.seg[f], self.val[f]
            ok = s >= 0
            if not ok.any():
                return float("nan")
            p0, p1, w = pan.Cf[i0, s[ok]], pan.Cf[i1, s[ok]], w[ok]
            v = np.isfinite(p0) & np.isfinite(p1) & (p0 > 0)
            if not v.any():
                return float("nan")
            tot *= 1.0 + float((w[v] * (p1[v] / p0[v] - 1)).sum() / w[v].sum())
        return tot - 1.0

    def bravi(self, sg: dict) -> set:
        rend = {c: self.rendimento_gestore(sg["scelti"], c, sg["T"]) for c in sg["ammessi"]}
        rend = {c: r for c, r in rend.items() if np.isfinite(r)}
        if not rend:
            return set()
        return set(sorted(rend, key=lambda c: (-rend[c], c))[:math.ceil(len(rend) / 3)])

    def seg_al_giorno(self, e: int, i: int) -> int:
        for k in self.pan.seg_di_ent[e]:
            if np.isfinite(self.pan.C[i, k]):
                return k
        return -1

    def scegli(self, sg, prec, v: int, i_ord: int, rango, brav: set) -> list:
        """Colonne (seg) comprate dalla variante v."""
        n, filtro = PARAMETRI[v]["n"], PARAMETRI[v]["filtro"]
        conta, somma = {}, {}
        if filtro == "acquisti_bravi":
            for c in brav:
                a1 = sg["scelti"].get((c, trimestre_precedente(sg["T"], 1)))
                if a1 is None or a1 not in self.fetta:
                    continue
                prima = set(self.cusip[self.fetta[a1]])
                f = self.fetta[sg["ammessi"][c]]
                for cus, s, val in zip(self.cusip[f], self.seg[f], self.val[f]):
                    if cus not in prima and s >= 0:
                        e = int(self.pan.ent[s])
                        somma[e] = somma.get(e, 0.0) + float(val)
                        conta[e] = 0
        else:
            for c, lista in sg["idee"].items():
                if filtro == "bravi" and c not in brav:
                    continue
                vecchie = set()
                if filtro == "nuove":
                    if prec is None or c not in prec["idee"]:
                        continue
                    vecchie = {e for e, _ in prec["idee"][c]}
                for e, ecc in lista:
                    if e not in vecchie:
                        conta[e] = conta.get(e, 0) + 1
                        somma[e] = somma.get(e, 0.0) + ecc
        cand = []
        for e in somma:
            k = self.seg_al_giorno(e, i_ord)
            if k >= 0 and 0 < rango[k] <= N_UNIVERSO:
                cand.append((-conta[e], -somma[e], str(self.pan.simbolo[k]), k))
        cand.sort()
        return [x[3] for x in cand[:n]]


def universo_scambi(pan, i_ord: int):
    """Rango 1-based per dollari scambiati nei 252 giorni prima dell'ordine (-1 = fuori); None se meno di 20 giorni."""
    a = max(0, i_ord - FINESTRA)
    if i_ord - a < GIORNI_MIN:
        return None
    s = pan.D[a:i_ord].sum(axis=0)
    ok = np.flatnonzero(np.isfinite(pan.C[i_ord]) & (s > 0))
    ordine = sorted(ok, key=lambda j: (-s[j], str(pan.simbolo[j]), j))
    rango = np.full(len(s), -1, int)
    rango[ordine] = np.arange(1, len(ordine) + 1)
    return rango


# ------------------------------------------------------------------------------------------------ costi e conto
def tabella_costi() -> dict:
    d = pd.read_csv(COSTI)
    d = d[d["finestra"] == "15:59:50"]
    return {(r.fascia, int(r.anno)): (float(r.mezzo_scarto), float(r.tassa_sec_vendita)) for r in d.itertuples()}


def fascia(rango: int) -> str:
    return "rango 1-25" if rango <= 25 else "rango 26-100" if rango <= 100 else "rango 101-250" if rango <= 250 else "rango 251-500"


def costo_azione(rango: int, anno: int, vendita: bool, tab: dict) -> float:
    ms, tassa = tab[(fascia(rango), anno)]
    return ms + (tassa if vendita else 0.0)


def conto(Cf: np.ndarray, spy: np.ndarray, date: pd.DatetimeIndex, periodi: list, tab: dict, coperto: bool = True,
          molt: float = 1.0) -> tuple[pd.Series, dict]:
    """periodi = [(i_ordine, i_fine, [colonne] o None, rango)]. Conto che parte da 1: a ogni ordine si compra per il valore del conto e si
    vende lo SPY per lo stesso valore. Restituisce i rendimenti giornalieri del conto (solo giorni con posizione o costo)."""
    T = len(date)
    E = np.full(T, np.nan)
    attivo = np.zeros(T, bool)
    qta: dict = {}
    spy_q, cassa = 0.0, 1.0
    costi, giri, n_az, margine_min, violazioni = [], 0.0, [], np.inf, 0
    primo = None
    for (s, fine, cols, rango) in periodi:
        cols = cols or []
        if primo is None:
            if not cols:
                continue
            primo = s
        eq = cassa + sum(q * Cf[s, j] for j, q in qta.items()) - spy_q * spy[s]
        anno = int(date[s].year)
        nuovo_val = {j: eq / len(cols) for j in cols}
        c = 0.0
        for j in set(qta) | set(nuovo_val):
            diff = nuovo_val.get(j, 0.0) - qta.get(j, 0.0) * Cf[s, j]
            if diff == 0:
                continue
            r = int(rango[j]) if rango is not None and rango[j] > 0 else 251
            c += abs(diff) * costo_azione(r, anno, diff < 0, tab) * molt
            giri += abs(diff) / eq
        spy_val = eq if (cols and coperto) else 0.0
        c += abs(spy_val - spy_q * spy[s]) * SPY_BP * molt
        costi.append(c / eq)
        dopo = eq - c
        qta = {j: (dopo / len(cols)) / Cf[s, j] for j in cols}
        spy_q = (dopo / spy[s]) if (cols and coperto) else 0.0
        cassa = dopo - sum(q * Cf[s, j] for j, q in qta.items()) + spy_q * spy[s]
        n_az.append(len(cols))
        idx = list(qta)
        L = Cf[s:fine + 1][:, idx] @ np.array([qta[j] for j in idx]) if idx else np.zeros(fine + 1 - s)
        S = spy[s:fine + 1] * spy_q
        E[s:fine + 1] = cassa + L - S
        attivo[s] = attivo[s] or c > 0 or bool(cols)
        if cols:
            attivo[s:fine + 1] = True
            req = 0.25 * L + 0.30 * S
            margine_min = min(margine_min, float((E[s:fine + 1] / req).min()))
            violazioni += int((E[s:fine + 1] < req).sum())
    e = pd.Series(E, index=date).iloc[primo:]
    rend = e / e.shift(1) - 1
    rend.iloc[0] = e.iloc[0] - 1.0
    rend = rend[attivo[primo:]]
    return rend, {"costo_totale": float(sum(costi)), "giri_annui": float(giri / max(len(rend) / 252, 1e-9)),
                  "azioni_medie": float(np.mean(n_az)), "rapporto_minimo_conto_su_margine": margine_min, "giorni_sotto_margine": violazioni}


# ------------------------------------------------------------------------------------------------ misure
def mensile(x: pd.Series) -> pd.Series:
    return (1 + x).groupby(x.index.to_period("M")).prod() - 1


def annuo_e_discesa(x: pd.Series) -> tuple[float, float]:
    eq = np.cumprod(1 + x.to_numpy(float))
    eq = np.r_[1.0, eq]
    return float(eq[-1] ** (252 / len(x)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def spy_giornaliero(date) -> pd.Series:
    d = pd.read_csv(SPY_YAHOO, index_col=0, parse_dates=True)
    return vault.taglia(d)["AdjClose"].reindex(date).ffill()


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"HEAD {c} (codice della prova non committato)"


def confronto_spy_alpaca(pan, spy: pd.Series) -> dict:
    f = sorted(glob.glob(str(RADICE / "stock/ricerca/dati/alpaca_SPY_1Day_2016-01-01_2025-01-01_all.csv.gz")))
    if not f:
        return {"non_disponibile": True}
    a = pd.read_csv(f[0], index_col=0)
    a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    a = a["Close"].reindex(pan.date)
    g = lambda s: ((1 + s.pct_change().fillna(0)).groupby(s.index.year).prod() - 1)
    return {int(k): round(float(v), 5) for k, v in (g(spy) - g(a)).items()}


def esegui():
    RIS.mkdir(exist_ok=True)
    pan, dep, red, implicito, conti_simboli = prepara()
    Ts = list(pd.date_range("2015-12-31", "2024-09-30", freq="QE"))
    valori, conti_valori = valori_di_borsa(pan, red, implicito, PRIMI[:1] + Ts)
    seg = Segnale(pan, dep, red, valori)
    segn, brav, ordini, quota_righe = {}, {}, {}, []
    segn[PRIMI[0]] = seg.calcola(PRIMI[0])
    for T in Ts:
        sg = seg.calcola(T)
        segn[T] = sg
        ordini[T] = pan.primo_dopo(sg["noto"])
        assert pan.date[ordini[T]] > sg["noto"]
        brav[T] = seg.bravi(sg)
        quota_righe.append({"trimestre": T.date(), "noto": sg["noto"].date(), "ordine": pan.date[ordini[T]].date(),
                            "gestori_ammessi": len(sg["ammessi"]), "gestori_bravi": len(brav[T]), "valore_ammessi": sg["valore_ammessi"],
                            "quota_mappata_figi": sg["quota_figi"], "quota_legata_al_pannello": sg["quota_pannello"],
                            "quota_con_valore_di_borsa": sg["quota_con_valore"], "titoli_con_valore": len(valori[T]),
                            "giudicato": bool(sg["quota_figi"] >= QUOTA_MIN)})
    quota = pd.DataFrame(quota_righe)
    quota.to_csv(QUI / "mappa_quota.csv", index=False)
    ultimo = len(pan.date) - 1
    spy = spy_giornaliero(pan.date)
    spyv = spy.to_numpy(float)
    tab = tabella_costi()
    scelte, ranghi = {v: {} for v in PARAMETRI}, {}
    elenco = []
    for k, T in enumerate(Ts):
        rg = universo_scambi(pan, ordini[T])
        ranghi[T] = rg
        prec = segn[Ts[k - 1]] if k > 0 else segn[PRIMI[0]]
        for v in PARAMETRI:
            ok = rg is not None and quota.loc[k, "giudicato"]
            scelte[v][T] = seg.scegli(segn[T], prec, v, ordini[T], rg, brav[T]) if ok else None
            for j in scelte[v][T] or []:
                elenco.append((NOMI[v], T.date(), pan.date[ordini[T]].date(), pan.simbolo[j], int(rg[j])))
    pd.DataFrame(elenco, columns=["variante", "trimestre", "ordine", "simbolo", "rango_scambi"]).to_csv(RIS / "portafogli.csv", index=False)

    def periodi(v, ritardo=0):
        out = []
        for k, T in enumerate(Ts):
            if k + ritardo >= len(Ts):
                continue
            s = ordini[Ts[k + ritardo]]
            fine = ordini[Ts[k + ritardo + 1]] if k + ritardo + 1 < len(Ts) else ultimo
            rg = ranghi[Ts[k + ritardo]]
            cols = scelte[v].get(T)
            if ritardo and cols:
                cols = [seg.seg_al_giorno(int(pan.ent[j]), s) for j in cols]
                cols = [j for j in cols if j >= 0 and 0 < rg[j] <= N_UNIVERSO]
            out.append((s, fine, cols, rg))
        return out

    serie, conti, ctr, mis = {}, {}, {}, {}
    for v in PARAMETRI:
        serie[v], conti[v] = conto(pan.Cf, spyv, pan.date, periodi(v), tab)
        ctr[(v, "costi_doppi")] = conto(pan.Cf, spyv, pan.date, periodi(v), tab, molt=2.0)[0]
        ctr[(v, "ritardo_un_trimestre")] = conto(pan.Cf, spyv, pan.date, periodi(v, 1), tab)[0]
    ctr[(1, "senza_copertura")] = conto(pan.Cf, spyv, pan.date, periodi(1), tab, coperto=False)[0]
    for (v, nome), x in list(ctr.items()):
        vault.controlla_serie(x)

    spy_r = spy.pct_change()

    def misure(x: pd.Series) -> dict:
        vault.controlla_serie(x)
        c = contanti.contanti_giornalieri(x.index)
        sp = spy_r.reindex(x.index).copy()
        sp.iloc[0] = 0.0                                   # lo SPY si compra alla chiusura del primo ordine
        e = es.esame(x, confronto=sp, contanti=c)
        a, dd = annuo_e_discesa(x)
        sa, sdd = annuo_e_discesa(sp)
        mx, ms = mensile(x), mensile(sp)
        cm = mensile(c)
        acc = pe.misure(mx - cm, ms - cm)
        beta = float(np.cov(x, sp)[0, 1] / sp.var())
        return {"esame": e, "annuo": a, "discesa": dd, "spy_annuo": sa, "spy_discesa": sdd, "mesi": len(mx), "giorni": len(x),
                "criterio": bool(a > sa and dd >= sdd), "mensile": acc, "beta": beta,
                "per_anno_conto": {int(k): float((1 + g).prod() - 1) for k, g in x.groupby(x.index.year)},
                "per_anno_spy": {int(k): float((1 + g).prod() - 1) for k, g in sp.groupby(sp.index.year)}}

    for v in PARAMETRI:
        mis[v] = misure(serie[v])
    # lettura delle regole del 14 dicembre: mensile, sconto N = 6 (AMBIGUITA A8)
    v_ok = [mis[v]["mensile"]["sharpe"] for v in PARAMETRI if abs(mis[v]["mensile"]["t_semplice"]) <= 3.0]
    v_uso = v_ok if len(v_ok) >= 2 else [mis[v]["mensile"]["sharpe"] for v in PARAMETRI]
    sr0 = pe.sr0(v_uso, 6)
    righe = []
    for v in PARAMETRI:
        m, e, mm = mis[v], mis[v]["esame"], mis[v]["mensile"]
        iv, cs = e["in_vigore"], e["confronto_spy"]
        giud = m["mesi"] >= MESI_MIN
        motivi = list(e["esame"]["motivi"])
        if not (cs["sharpe_piu_alto"] and cs["probabilita_di_battere_lo_spy"] >= 0.80):
            motivi.append(f"non batte lo SPY per unita' di rischio (p {cs['probabilita_di_battere_lo_spy']:.2f})")
        esito = ("non giudicata (%d mesi sotto %d); " % (m["mesi"], MESI_MIN) if not giud else "") + (
            "promettente" if giud and e["esame"]["passa_esame_e_confronto"] else "; ".join(motivi) or "passa")
        if giud and not e["esame"]["passa_esame_e_confronto"]:
            esito = "non passa; " + esito
        p6 = pe.prob(mm["sharpe"], mm["mesi_efficaci"], mm["asim"], mm["curt"], sr0)
        passa6 = bool(giud and not mm["anni_negativi"] and mm["t_robusto"] >= 3 and p6 >= 0.80 and mm["sharpe_piu_alto"]
                      and mm["p_batte_spy"] >= 0.80)
        m["N6"] = {"sr0": sr0, "probabilita": p6, "passa": passa6}
        m["esito"], m["giudicata"] = esito, giud
        m.update(conti[v])
        righe.append({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 48, "variante": NOMI[v],
                      "parametri": json.dumps(PARAMETRI[v]), "scala_di_tempo": SCALA, "commit": commit(), "seme": 0, "giorni": m["giorni"],
                      "mesi": m["mesi"], "rend_annuo_conto": m["annuo"], "discesa_max": m["discesa"], "spy_annuo": m["spy_annuo"],
                      "spy_discesa": m["spy_discesa"], "sharpe_oltre_contanti": e["misure"]["sharpe"], "t_robusto": iv["t_robusto"],
                      "probabilita": iv["probabilita"], "p_batte_spy": cs["probabilita_di_battere_lo_spy"],
                      "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"])),
                      "costo_medio_annuo": m["costo_totale"] / (m["giorni"] / 252), "criterio_proprietario": "passa" if m["criterio"] else "non passa",
                      "esito": esito, "esito_lettura_regole_N6": f"{'passa' if passa6 else 'non passa'} (mensile: Sharpe {mm['sharpe']:.2f}, t {mm['t_robusto']:.2f}, p {p6:.2f})",
                      "note": f"costo_totale {m['costo_totale']:.4f}; giri annui {m['giri_annui']:.2f}; azioni medie {m['azioni_medie']:.1f}; beta {m['beta']:.3f}; giorni sotto margine {m['giorni_sotto_margine']}"})
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, CAMPI)
        if nuovo:
            w.writeheader()
        w.writerows(righe)
    pd.DataFrame({NOMI[v]: serie[v] for v in PARAMETRI}).assign(SPY=spy_r).loc[lambda d: d.drop(columns="SPY").notna().any(axis=1)].to_csv(
        RIS / "rendimenti_giornalieri.csv")
    ctl = []
    for (v, nome), x in ctr.items():
        m = misure(x)
        ctl.append({"variante": NOMI[v], "controllo": nome, "mesi": m["mesi"], "rend_annuo_conto": m["annuo"], "discesa_max": m["discesa"],
                    "sharpe_oltre_contanti": m["esame"]["misure"]["sharpe"], "t_robusto": m["esame"]["in_vigore"]["t_robusto"],
                    "anni_non_positivi": ",".join(map(str, m["esame"]["esame"]["anni_non_positivi"])), "beta": m["beta"]})
    pd.DataFrame(ctl).to_csv(RIS / "controlli.csv", index=False)
    cor = {}
    try:
        s47 = pd.read_csv(RADICE / "stock/ricerca/prova_047/serie_mensili.csv", index_col=0, parse_dates=True)
        s47.index = s47.index.to_period("M")
        cor = {NOMI[v]: float(mensile(serie[v]).corr(s47["M1|V-A"])) for v in PARAMETRI}
    except Exception as ex:                                         # noqa: BLE001
        cor = {"errore": str(ex)}
    (RIS / "riepilogo.json").write_text(json.dumps({"sr0_N6": sr0, "simboli": conti_simboli, "valori": conti_valori, "varianti": {NOMI[v]: mis[v] for v in PARAMETRI},
                                                    "correlazione_mensile_prova47_M1_VA": cor,
                                                    "spy_yahoo_meno_alpaca_per_anno": confronto_spy_alpaca(pan, spy)}, indent=1, default=str))
    print(f"quote: mappata {quota['quota_mappata_figi'].min():.3f}-{quota['quota_mappata_figi'].max():.3f}, pannello {quota['quota_legata_al_pannello'].min():.3f}-{quota['quota_legata_al_pannello'].max():.3f}, gestori {quota['gestori_ammessi'].min()}-{quota['gestori_ammessi'].max()}, trimestri non giudicati {int((~quota['giudicato']).sum())}")
    for v in PARAMETRI:
        m = mis[v]
        print(NOMI[v], f"mesi {m['mesi']} conto {m['annuo']:+.1%} dd {m['discesa']:.1%} | SPY {m['spy_annuo']:+.1%} dd {m['spy_discesa']:.1%} | Sh {m['esame']['misure']['sharpe']:.2f} t {m['esame']['in_vigore']['t_robusto']:.2f} p {m['esame']['in_vigore']['probabilita']:.2f} | {m['esito'][:70]}")


if __name__ == "__main__":
    {"date": lambda: (RIS.mkdir(exist_ok=True), controllo_date()), "cusip": elenco_cusip, "cik": elenco_cik, "esegui": esegui}[sys.argv[1]]()
