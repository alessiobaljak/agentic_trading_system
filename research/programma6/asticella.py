"""Programma 6: l'asticella rivista (ASTICELLA.md). Lo Sharpe corretto con N = gruppi di prove simili e V = varianza degli
Sharpe dei gruppi (López de Prado 2019 e 2020), accanto al calcolo di prima e al t dello Sharpe contro 3,0 (Harvey, Liu e
Zhu 2016).

**L'esame in vigore e' `esame`** (dal 27 novembre 2026, decisione del proprietario; ASTICELLA.md, sezione 7): netto positivo, ogni anno
positivo, t robusto di Newey e West (``RITARDI`` settimane) da 3 e probabilita' che non sia fortuna da 0,80 con le settimane efficaci,
N = famiglie del mazzo di oggi e V simmetrica senza le serie ``BOCCIATE_DAL_REVISORE``. Accanto, non ufficiale, la regola fino al 27
novembre (V senza le sole perdenti, t e settimane semplici: e' quella di `corretto_famiglie`, che resta per le prove gia' fatte con lei).

Uso: python3 -m research.programma6.asticella
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

from research.programma6 import quarantacinquesima as qc
from research.programma6 import quarantatreesima as qt
from research.programma6 import quarantesima as qr
from research.programma6 import quarantunesima as qu
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma6 import trentaquattresima as tq

QUI = Path(__file__).parent
RIS = QUI / "risultati_asticella"
MIN_COMUNI, TAGLIO, ALTRI_TAGLI = 52, 0.5, (0.3, 0.7)
T_PERDENTI, SETTIMANE_PROGRAMMA = -3.0, 300
# L'esame in vigore (`esame`): probabilita' che non sia fortuna da 0,80 (9 novembre), t da 3, ogni anno positivo. Dal 27 novembre 2026
# (decisione del proprietario, ASTICELLA.md, sezione 7) il t e' quello robusto di Newey e West con RITARDI settimane, la probabilita' si
# calcola sulle settimane efficaci e V e' simmetrica (fuori anche le famiglie con il t sopra +3) senza le serie dei calcoli bocciati dal
# revisore (FAIL, audits/reports/2026-11-15-PROVA157.md). RITARDI_CONTROLLO: il controllo accanto, non ufficiale.
SOGLIA_PROBABILITA, SOGLIA_T = 0.80, 3.0
BOCCIATE_DAL_REVISORE = ("157 A", "157 B")
RITARDI, RITARDI_CONTROLLO = 4, 13
# Accanto, NON ufficiali (`esame`): la regola fino al 27 novembre (V senza le sole perdenti, t e settimane semplici) e (a) senza le prove
# a incasso quasi fisso (backlog P34, 15 novembre).
INCASSO_FISSO = (157, 159, 161)


class Solo(float):
    """Lo Sharpe di una prova senza serie, con le settimane su cui e' misurato (``settimane``). Si usa come un numero: le funzioni che
    lo trattano come uno Sharpe continuano a funzionare; ``per_v`` ne usa le settimane per il t. 27 novembre 2026 (audit del 26
    novembre, esame-4): prima il t di tutte le prove senza serie si calcolava sulle 300 settimane del programma, anche per la 151 (19
    settimane) e la 153 (196), che cosi' uscivano da V."""

    def __new__(cls, sharpe: float, settimane: int = SETTIMANE_PROGRAMMA):
        x = super().__new__(cls, sharpe)
        x.settimane = int(settimane)
        return x


def _lunedi(giorni) -> np.ndarray:
    g = np.asarray(giorni, dtype=np.int64)
    return ((g + 3) // 7) * 7 - 3


def settimanale(f: str, colonna: str = "netto") -> pd.Series:
    d = pd.read_csv(QUI / f, index_col=0)
    if f.split("/")[-1].startswith("giorni"):
        x = d["netto"] if "netto" in d else d["lordo"] - d["spese"] - d["funding"]
        return x.groupby(_lunedi(d.index)).sum()
    return d[colonna]


def da_operazioni(df: pd.DataFrame, modo: str) -> pd.Series:
    if modo == "tq":
        return tq.portafoglio(df)["netto"]
    if modo == "qr":
        return qr.portafoglio(df)["netto"]
    if modo == "qu":
        return qu.portafoglio(df)["netto"]
    return qt.portafoglio(df)["netto"]


def le_prove() -> list:
    """(nome, serie settimanale o None, Sharpe pubblicato) delle 107 prove del conto, nello stesso ordine del conto."""
    out = []
    e1 = sorted((QUI / "risultati").glob("*.json"))
    for f in e1:
        e = json.loads(f.read_text())
        if e.get("trade"):
            out.append((f"1 {f.stem}", None, e["capitale"]["sharpe_annuo"]))
    for v in ("A1", "A2", "A3"):
        out.append((f"2A {v}", settimanale(f"risultati_seconda/giorni_{v}.csv.gz"), None))
    for f in sorted((QUI / "risultati_seconda").glob("B_*.json")):
        e = json.loads(f.read_text())
        if e.get("trade"):
            out.append((f"2B {f.stem[2:]}", None, e["capitale"]["sharpe_annuo"]))
    lista = [("3 C1", "risultati_terza/settimane_C1.csv.gz"), ("3 C2", "risultati_terza/settimane_C2.csv.gz"),
             ("3 C3", "risultati_terza/settimane_C3.csv.gz"), ("6 F1", "risultati_sesta/settimane_F1.csv.gz"),
             ("6 F2", "risultati_sesta/settimane_F2.csv.gz"), ("8 F3", "risultati_ottava/settimane_F3.csv.gz"),
             ("9 G1", "risultati_nona/settimane_G1.csv.gz"), ("9 G2", "risultati_nona/settimane_G2.csv.gz"),
             ("10 C4", "risultati_decima/settimane_C4.csv.gz"), ("11 P1", "risultati_undicesima/settimane_P1.csv.gz"),
             ("11 P2", "risultati_undicesima/settimane_P2.csv.gz"), ("12 K1", "risultati_dodicesima/settimane_K1.csv.gz"),
             ("13 BTC funding", "risultati_tredicesima/settimane.csv.gz"),
             ("14 M1", "risultati_quattordicesima/settimane_M1.csv.gz"), ("14 M2", "risultati_quattordicesima/settimane_M2.csv.gz"),
             ("15 F3+M1", "risultati_quindicesima/settimane_F3_M1.csv.gz"), ("16 M3", "risultati_sedicesima/giorni_M3.csv.gz"),
             ("17 M4", "risultati_diciassettesima/settimane_M4.csv.gz"), ("17 M5", "risultati_diciassettesima/settimane_M5.csv.gz"),
             ("18 N1", "risultati_diciottesima/settimane_N1.csv.gz"), ("18 N2", "risultati_diciottesima/settimane_N2.csv.gz"),
             ("19 P1", "risultati_diciannovesima/settimane_P1.csv.gz"), ("19 P2", "risultati_diciannovesima/settimane_P2.csv.gz"),
             ("20 S1", "risultati_ventesima/settimane_S1.csv.gz"), ("20 S2", "risultati_ventesima/settimane_S2.csv.gz"),
             ("23 M6", "risultati_ventitreesima/settimane_M6.csv.gz"), ("24 F5", "risultati_ventiquattresima/settimane_F5.csv.gz"),
             ("25 M7", "risultati_venticinquesima/settimane_M7.csv.gz"),
             ("25 F5+M7", "risultati_venticinquesima/settimane_F5_M7.csv.gz"),
             ("28 K2", "risultati_ventottesima/settimane_K2.csv.gz"),
             ("28 F5+M7+K2", "risultati_ventottesima/settimane_F5_M7_K2.csv.gz"),
             ("33 N3 portafoglio", "risultati_trentatreesima/settimane_N3.csv.gz"),
             ("33 F5+N3", "risultati_trentatreesima/settimane_F5_N3.csv.gz"),
             ("29 M8", "risultati_ventinovesima/settimane_M8.csv.gz"), ("31 M7+M8", "risultati_trentunesima/settimane_M7_M8.csv.gz")]
    out += [(n, settimanale(f), None) for n, f in lista]
    for n, f in (("34 T1", "risultati_trentaquattresima/operazioni_T1.csv.gz"),
                 ("34 T2", "risultati_trentaquattresima/operazioni_T2.csv.gz"),
                 ("35 T3", "risultati_trentacinquesima/operazioni_T3.csv.gz")):
        out.append((n, da_operazioni(pd.read_csv(QUI / f), "tq"), None))
    out.append(("36 T5", settimanale("risultati_trentaseiesima/giorni_T5.csv.gz"), None))
    for n, f in (("37 T6", "risultati_trentasettesima/operazioni_T6.csv.gz"),
                 ("39 T8", "risultati_trentanovesima/operazioni_T8.csv.gz")):
        out.append((n, da_operazioni(pd.read_csv(QUI / f), "tq"), None))
    out.append(("40 coppie", da_operazioni(pd.read_csv(QUI / "risultati_quarantesima/operazioni_coppie.csv.gz"), "qr"), None))
    out.append(("41 U1", da_operazioni(pd.read_csv(QUI / "risultati_quarantunesima/eventi_U1.csv"), "qu"), None))
    out.append(("42 F6", settimanale("risultati_quarantaduesima/settimane_F6.csv.gz"), None))
    for v in ("Q1", "Q2"):
        out.append((f"43 {v}", da_operazioni(pd.read_csv(QUI / f"risultati_quarantatreesima/eventi_{v}.csv"), "qt"), None))
    out.append(("44 S1", settimanale("risultati_quarantaquattresima/settimane_S1.csv.gz"), None))
    out.append(("45 I1", settimanale("risultati_quarantacinquesima/settimane_I1.csv.gz"), None))
    out.append(("45 I2", da_operazioni(pd.read_csv(QUI / "risultati_quarantacinquesima/eventi_I2.csv"), "qu"), None))
    tv = pd.read_csv(QUI / "risultati_quarantaseiesima/settimane_nette.csv.gz", index_col=0)
    e46 = json.loads((QUI / "risultati_quarantaseiesima" / "esame.json").read_text())
    out += [(f"46 {k}", tv[k], None) for k in e46]
    out += [(f"47 {v}", settimanale(f"risultati_quarantasettesima/settimane_{v}.csv.gz"), None) for v in ("O1", "O2")]
    out.append(("48 R1", settimanale("risultati_quarantottesima/settimane_R1.csv.gz"), None))
    return out


def periodo(s: pd.Series) -> pd.Series:
    """Le settimane del programma 6 (dal 4 gennaio 2021 al 5 ottobre 2026), senza le settimane ferme prima della prima operata."""
    s = s.astype(float)
    s = s[(s.index >= sc.giorno(2021, 1, 4)) & (s.index <= sc.giorno(2026, 10, 5))]
    nz = np.flatnonzero(s.to_numpy() != 0)
    return s.iloc[nz[0]:] if len(nz) else s


def conto_di_prima() -> list:
    """La lista degli Sharpe usata finora (come `quarantottesima.esegui`, piu' la 48)."""
    sr = qc.prove_fino_alla_quarantaquattresima()
    e45 = json.loads((QUI / "risultati_quarantacinquesima" / "esame.json").read_text())
    sr += [e45["I1"]["intero"]["sharpe"], e45["I2"]["portafoglio"]["intero"]["sharpe"]]
    sr += [e["intero"]["sharpe"] for e in json.loads((QUI / "risultati_quarantaseiesima" / "esame.json").read_text()).values()]
    sr += [e["intero"]["sharpe"] for e in json.loads((QUI / "risultati_quarantasettesima" / "esame.json").read_text()).values()]
    sr.append(json.loads((QUI / "risultati_quarantottesima" / "esame.json").read_text())["intero"]["sharpe"])
    return sr


def sharpe(x: pd.Series) -> float:
    x = x.dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(52)) if len(x) > 2 and sd > 0 else 0.0


def correlazioni(serie: dict) -> tuple:
    """(nomi, R): la correlazione dei rendimenti settimanali di ogni coppia di serie, sulle settimane comuni in cui almeno una delle
    due ha operato (almeno ``MIN_COMUNI``, altrimenti 0). 27 novembre 2026 (audit del 26 novembre, esame-8): le settimane vuote
    (NaN, per esempio le 93 e 108 settimane prima della quotazione di APT e MATIC nella 149) si tolgono coppia per coppia; prima la
    correlazione con una serie piena usciva NaN, cioe' 0, e quelle serie non potevano entrare in un'altra famiglia."""
    nomi = list(serie)
    n = len(nomi)
    vuote = [bool(serie[m].isna().any()) for m in nomi]
    R = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            a, b = serie[nomi[i]], serie[nomi[j]]
            comuni = a.index.intersection(b.index)
            x, y = a.loc[comuni], b.loc[comuni]
            ok = (x.abs() > 0) | (y.abs() > 0)          # le settimane in cui almeno una delle due ha operato
            if vuote[i] or vuote[j]:
                ok &= x.notna() & y.notna()             # senza le settimane vuote della coppia
            rho = float(np.corrcoef(x[ok], y[ok])[0, 1]) if ok.sum() >= MIN_COMUNI and x[ok].std() > 0 and y[ok].std() > 0 else 0.0
            R[i, j] = R[j, i] = rho if np.isfinite(rho) else 0.0
    np.fill_diagonal(R, 1.0)
    return nomi, R


def gruppi(serie: dict, taglio: float, corr: tuple | None = None) -> list:
    """Le famiglie (ASTICELLA.md, sezione 3). ``corr`` = (nomi, R) di `correlazioni` gia' calcolate, nello stesso ordine e per gli
    stessi nomi di ``serie`` (la correlazione di una coppia non dipende dalle altre serie: `esame` la calcola una volta sola)."""
    nomi, R = corr if corr is not None else correlazioni(serie)
    D = np.sqrt(np.clip((1 - R) / 2, 0, None))
    Z = linkage(squareform(D, checks=False), method="average")
    etichette = fcluster(Z, t=math.sqrt((1 - taglio) / 2), criterion="distance")
    out = []
    for g in sorted(set(etichette)):
        membri = [nomi[i] for i in np.flatnonzero(etichette == g)]
        media = pd.concat([serie[m] for m in membri], axis=1).mean(axis=1)
        out.append({"membri": membri, "sharpe": sharpe(media), "settimane": int(media.notna().sum())})
    return out


def per_v(gr: list, soli: list, escludi_perdenti: bool, simmetrica: bool = False) -> list:
    """Gli Sharpe dei gruppi che entrano in V. Con ``escludi_perdenti`` (ASTICELLA.md, sezione 5) i gruppi con il t dello
    Sharpe sotto -3 restano in N ma non in V. Per le prove senza serie il t si calcola sulle loro settimane (``Solo.settimane``,
    dal 27 novembre 2026); un numero semplice vale 300 settimane, quelle del programma (le prove 1 e 2B, che lo coprono tutto).
    ``simmetrica``: fuori da V anche i gruppi con il t sopra +3 (in vigore dal 27 novembre 2026, decisione del proprietario,
    ASTICELLA.md, sezione 7; fino ad allora solo un numero non ufficiale)."""
    tutti = [(g["sharpe"], g["settimane"]) for g in gr] + [(float(x), getattr(x, "settimane", SETTIMANE_PROGRAMMA)) for x in soli]
    if not escludi_perdenti:
        return [sr for sr, _ in tutti]
    return [sr for sr, n in tutti if T_PERDENTI <= sr * math.sqrt(n / 52) and (not simmetrica or sr * math.sqrt(n / 52) <= -T_PERDENTI)]


def corretto_rivisto(nuove: dict, candidate: dict, taglio: float = TAGLIO) -> dict:
    """Lo Sharpe corretto rivisto per prove nuove: ``nuove`` = {nome: serie settimanale netta} (gia' nel conto),
    ``candidate`` = {nome: esame["intero"]}. Gruppi ricalcolati con le prove nuove dentro.

    **Non e' l'esame di oggi.** Il mazzo e' quello delle prove fino alla 48 piu' le sole serie passate in ``nuove``: serve ai
    riesami che rifanno il conto «fino alla prova N» com'era allora (per esempio la 55). Per le prove nuove si usa
    ``corretto_famiglie`` (mazzo completo, decisione dell'11 novembre; la 152 con questa funzione ha scritto 0,88 invece di 0,74)."""
    prove = le_prove()
    serie = {n: periodo(s) for n, s, _ in prove if s is not None}
    serie.update({n: periodo(s) for n, s in nuove.items()})
    soli = [sr for _, s, sr in prove if s is None]
    gr = gruppi(serie, taglio)
    sr_gruppi = per_v(gr, soli, False)
    sr_v = per_v(gr, soli, True)
    out = {"gruppi": len(sr_gruppi), "deviazione": float(np.std(sr_gruppi, ddof=1)),
           "in_v_con_aggiunta": len(sr_v), "deviazione_con_aggiunta": float(np.std(sr_v, ddof=1)), "candidate": {}}
    for nome, i in candidate.items():
        membri = next((g["membri"] for g in gr if nome in g["membri"]), [nome])
        out["candidate"][nome] = {
            "corretto": te.sharpe_corretto(i["sharpe"], i["settimane"], i["asimmetria"], i["curtosi"], sr_gruppi, 52),
            "corretto_con_aggiunta": te.sharpe_corretto(i["sharpe"], i["settimane"], i["asimmetria"], i["curtosi"], sr_v, 52,
                                                        n_prove=len(sr_gruppi)),
            "t": i["sharpe"] * math.sqrt(i["settimane"] / 52), "gruppo": membri}
    return out


def serie_nuove() -> dict:
    """Le serie settimanali nette delle prove a portafoglio dalla 49 in poi (le prove fino alla 48 sono in ``le_prove``)."""
    out = {}
    for n, f in (("49 X1", "risultati_quarantanovesima/settimane_X1.csv.gz"), ("49 X2", "risultati_quarantanovesima/settimane_X2.csv.gz"),
                 ("51 F7", "risultati_cinquantunesima/settimane_F7.csv.gz"), ("52 B1", "risultati_cinquantaduesima/settimane_B1.csv.gz"),
                 ("53 F8", "risultati_cinquantatreesima/settimane_F8.csv.gz"), ("55 C3", "risultati_cinquantacinquesima/settimane_C3.csv.gz"),
                 ("56 F9", "risultati_cinquantaseiesima/settimane_F9.csv.gz")):
        if (QUI / f).exists():
            d = pd.read_csv(QUI / f, index_col=0)
            out[n] = d["netto"] if "netto" in d else d.iloc[:, 0]
    for f in sorted((QUI / "risultati_cinquantaquattresima").glob("settimane_*.csv.gz")):
        out[f"54 {f.name[len('settimane_'):-len('.csv.gz')]}"] = pd.read_csv(f, index_col=0).iloc[:, 0]
    out.update(serie_programma7())
    return out


def serie_programma7() -> dict:
    """Le serie settimanali nette delle prove del programma 7 (revisione del 23 ottobre: mancavano dal conto). Le prove a
    portafoglio con la loro serie; quelle a eventi con il portafoglio della prova 41 (5% a evento, al massimo 20 aperte); il
    buco del CME con l'1% di rischio a operazione."""
    p7 = QUI.parent / "programma7"
    out = {}
    for n, f in (("57 G1", "risultati_prima/settimane_G1.csv.gz"), ("58 G2", "risultati_seconda/settimane_G2.csv.gz"),
                 ("60 G3", "risultati_quarta/settimane_G3.csv.gz"), ("61 F5T", "risultati_quinta/settimane_F5T.csv.gz"),
                 ("61 G1T", "risultati_quinta/settimane_G1T.csv.gz"), ("63 G6", "risultati_settima/settimane_G6.csv.gz"),
                 ("63 G1+G6", "risultati_settima/settimane_G1_G6.csv.gz"), ("66 MAX", "risultati_decima/settimane_MAX.csv.gz"),
                 ("67 G9", "risultati_undicesima/settimane_G9.csv.gz"), ("69 G11", "risultati_tredicesima/settimane_G11.csv.gz"),
                 ("72 G14", "risultati_sedicesima/settimane_G14.csv.gz"), ("73 S1", "../programma8/risultati_prima/settimane_S1.csv.gz"),
                 ("73 S2", "../programma8/risultati_prima/settimane_S2.csv.gz"),
                 # 25 ottobre: le prove a portafoglio dalla 84 in poi mancavano dal mazzo della correzione
                 ("84 G20", "risultati_ventiduesima/settimane_G20.csv.gz"), ("86 F5N", "risultati_ventiquattresima/settimane_F5N.csv.gz"),
                 ("86 F5 120/80", "risultati_ventiquattresima/settimane_F5_120-80.csv.gz"),
                 ("88 G1N", "risultati_ventiseiesima/settimane_G1N.csv.gz"), ("88 G1 120/80", "risultati_ventiseiesima/settimane_G1_120-80.csv.gz"),
                 ("89 F5C", "risultati_ventisettesima/settimane_F5C.csv.gz"),
                 ("92 G1 clima", "risultati_trentesima/settimane_G1_clima.csv.gz"), ("92 F5 clima", "risultati_trentesima/settimane_F5_clima.csv.gz"),
                 ("93 G1-S", "risultati_trentunesima/settimane_G1-S.csv.gz"),
                 ("94 G1N-S", "risultati_trentaduesima/settimane_G1N-S.csv.gz"),
                 ("95 CF", "risultati_trentatreesima/settimane_CF.csv.gz"), ("97 CC", "risultati_trentacinquesima/settimane_CC.csv.gz"),
                 ("100 SC", "risultati_trentottesima/settimane_SC.csv.gz"),
                 ("101 VS", "risultati_trentanovesima/settimane_VS.csv.gz"),
                 ("102 G25", "risultati_quarantesima/settimane_G25.csv.gz"),
                 # 12 novembre (backlog P34): le prove a portafoglio dalla 103 alla 152 e quelle prima della 103 che mancavano;
                 # l'elenco intero, con le escluse e il perche', e' in MAZZO_ASTICELLA.md
                 ("77 G18", "risultati_ventesima/settimane_G18.csv.gz"),
                 ("79 P9A", "../programma9/risultati_prima/settimane_79_P9A.csv.gz"),
                 ("80 P9B", "../programma9/risultati_prima/settimane_80_P9B.csv.gz"),
                 ("85 G21", "risultati_ventitreesima/settimane_G21.csv.gz"), ("87 PC", "risultati_venticinquesima/settimane_PC.csv.gz"),
                 ("109 GR-L", "risultati_quarantasettesima/settimane_GR-L.csv.gz"),
                 ("109 GR-N", "risultati_quarantasettesima/settimane_GR-N.csv.gz"),
                 ("112 LQ", "risultati_cinquantesima/settimane_LQ.csv.gz"),
                 ("114 KP", "risultati_cinquantaduesima/settimane_KP.csv.gz"), ("116 VU", "risultati_cinquantaquattresima/settimane_VU.csv.gz"),
                 ("117 EMI", "risultati_cinquantacinquesima/settimane_EMI.csv.gz"),
                 ("117 EWIL", "risultati_cinquantacinquesima/settimane_EWIL.csv.gz"),
                 ("118 MV", "risultati_cinquantaseiesima/settimane_MV.csv.gz"), ("119 CU", "risultati_cinquantasettesima/settimane_CU.csv.gz"),
                 ("121 RR", "risultati_cinquantanovesima/settimane_RR.csv.gz"), ("122 RRE", "risultati_sessantesima/settimane_RRE.csv.gz"),
                 ("123 RRB", "risultati_sessantunesima/settimane_RRB.csv.gz"), ("124 G1M", "risultati_sessantaduesima/settimane_G1M.csv.gz"),
                 ("125 PA", "risultati_sessantatreesima/settimane_PA.csv.gz"), ("125 AV", "risultati_sessantatreesima/settimane_AV.csv.gz"),
                 ("127 RA", "risultati_sessantacinquesima/settimane_RA.csv.gz"),
                 ("131 DA", "risultati_sessantanovesima/settimane_DA.csv.gz"), ("131 DB", "risultati_sessantanovesima/settimane_DB.csv.gz"),
                 ("132 FM", "risultati_settantesima/settimane_FM.csv.gz"), ("135 HL", "risultati_settantatreesima/settimane_HL.csv.gz"),
                 ("137 HLI", "risultati_settantacinquesima/settimane_HLI_101-200.csv.gz"),
                 ("138 GA1", "risultati_settantaseiesima/settimane_GA1.csv.gz"), ("138 GA2", "risultati_settantaseiesima/settimane_GA2.csv.gz"),
                 ("142 G1S", "risultati_ottantesima/settimane_G1S.csv.gz"),
                 ("143 SM", "risultati_ottantunesima/settimane_SM.csv.gz"), ("144 FP", "risultati_ottantaduesima/settimane_FP.csv.gz"),
                 ("145 NV", "risultati_ottantatreesima/settimane_NV.csv.gz"), ("147 GA2C", "risultati_ottantacinquesima/settimane_GA2C.csv.gz"),
                 ("150 v7", "risultati_ottantottesima/settimane_v7.csv.gz"), ("150 v30", "risultati_ottantottesima/settimane_v30.csv.gz")):
        if (p7 / f).exists():
            out[n] = pd.read_csv(p7 / f, index_col=0)["netto"]
    for n, f, ora_col in (("59 G4", "risultati_terza/eventi_G4.csv", None), ("62 G5", "risultati_sesta/eventi_G5.csv", None),
                          ("64 G7", "risultati_ottava/eventi_G7.csv", None), ("65 G8", "risultati_nona/eventi_G8.csv", "ora")):
        if not (p7 / f).exists():
            continue
        d = pd.read_csv(p7 / f)
        giorno = d["data"].map(lambda x: sc.giorno(*map(int, x.split("-")))).to_numpy()
        ora = giorno * 24 + (d[ora_col].to_numpy() if ora_col else 0)
        ev = pd.DataFrame({"simbolo": d["simbolo"] if "simbolo" in d else d["contratto"], "ora": ora,
                           "uscita_h": ora + np.round(d["giorni"].to_numpy() * 24).astype(int), "r": d["r"]})
        out[n] = qu.portafoglio(ev)["netto"]
    # 24 ottobre: G12 (7 giorni dall'ora dopo l'evento), G13 (le ore fino alla chiusura) e G15 (gli sblocchi) mancavano
    for n, f in (("70 G12", "risultati_quattordicesima/eventi_G12.csv"), ("71 G13", "risultati_quindicesima/eventi_G13.csv"),
                 ("74 G15", "risultati_diciassettesima/eventi_G15.csv")):
        if not (p7 / f).exists():
            continue
        d = pd.read_csv(p7 / f)
        ora = d["data"].map(lambda x: sc.giorno(*map(int, x.split("-")))).to_numpy() * 24
        if "ora_evento" in d:
            ora = ora + d["ora_evento"].to_numpy() + 1
        durata = 7 * 24 if n == "70 G12" else (d["ore"].to_numpy() if "ore" in d else np.round(d["giorni"].to_numpy() * 24).astype(int))
        ev = pd.DataFrame({"simbolo": d["simbolo"], "ora": ora, "uscita_h": ora + durata, "r": d["r7" if n == "70 G12" else "r"]})
        out[n] = qu.portafoglio(ev)["netto"]
    f = p7 / "risultati_dodicesima" / "operazioni_G10.csv"
    if f.exists():
        d = pd.read_csv(f)
        g = d["venerdi"].map(lambda x: sc.giorno(*map(int, x.split("-")))).to_numpy() + 3      # il lunedi' dopo il venerdi'
        s = pd.Series(0.01 * d["R"].to_numpy(), index=g).groupby(level=0).sum()
        # 27 novembre 2026 (audit esame-8): le settimane senza operazioni valgono zero, come in `qu.portafoglio` (prima c'erano solo
        # le 150 settimane operate, con salti fino a 126 giorni: Sharpe -1,94 invece di -1,35 sulle 301 settimane)
        out["68 G10"] = s.reindex(np.arange(int(s.index.min()), int(s.index.max()) + 1, 7)).fillna(0.0)
    out.update(_eventi_mancanti(p7))
    f = p7 / "risultati_ottantaseiesima" / "giorni.csv.gz"            # 148: la sola regola nuova (B), dai giorni alle settimane
    if f.exists():
        d = pd.read_csv(f, index_col=0)
        out["148 B"] = d["B, 280 USDT"].groupby(_lunedi(d.index)).sum()
    f = p7 / "risultati_ottantasettesima" / "settimane.csv.gz"        # 149: le 60 varianti 1:1:1
    if f.exists():
        d = pd.read_csv(f, index_col=0)
        out.update({f"149 {c}": d[c] for c in d.columns})
    f = p7 / "risultati_novantesima" / "settimane_conto1.csv.gz"     # 152: le tre varianti (G1 accanto e' la copia della 57)
    if f.exists():
        d = pd.read_csv(f, index_col=0)
        out.update({f"152 {v}": d[v] for v in ("V1", "V2", "V3")})
    for n, cartella in ((154, "risultati_novantaduesima"), (155, "risultati_novantatreesima"),
                        (156, "risultati_novantaquattresima"), (157, "risultati_novantacinquesima"),
                        (158, "risultati_novantaseiesima"), (159, "risultati_novantasettesima"),
                        (160, "risultati_novantottesima"), (161, "risultati_novantanovesima"),
                        (162, "risultati_centesima"), (163, "risultati_centounesima"),
                        (165, "risultati_centotreesima"), (168, "risultati_centosesta"),
                        (169, "risultati_centosettima_bis"),
                        (174, "risultati_centosettantaquattresima")):                          # 154-174: A e B
        for v in ("A", "B"):                                                                     # non i controlli di ritardo)
            f = p7 / cartella / f"settimane_{v}.csv.gz"
            if f.exists():
                out[f"{n} {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 188: F5 al 300% in sette parti (12 dicembre; periodo di
        f = p7 / "risultati_centottantottesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024; i riferimenti non contano)
        if f.exists():
            out[f"188 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    f = p7 / "risultati_duecentoventitreesima" / "settimane_A.csv.gz"     # 223: F5 neutra al 300% con lo stop (15 dicembre; sviluppo
    if f.exists():                                                                    # fino al 2024; il riferimento non conta)
        out["223 A"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 228: ogni lunedi' la strategia in corso andata meglio di recente
        f = p7 / "risultati_duecentoventottesima" / f"settimane_{v}.csv.gz"  # (16 dicembre; sviluppo fino al 2024; i riferimenti no)
        if f.exists():
            out[f"228 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 230: il gestore di tutte le strategie provate (16 dicembre;
        f = p7 / "risultati_duecentotrentesima" / f"settimane_{v}.csv.gz"  # prova vera 2022-2024; i riferimenti no)
        if f.exists():
            out[f"230 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 229: il selettore fra G1, G11, G1 neutra e F5 (16 dicembre;
        f = p7 / "risultati_duecentoventinovesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024; i riferimenti no)
        if f.exists():
            out[f"229 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 233: il funding di Gate a parita' di funding di Binance (16
        f = p7 / "risultati_duecentotrentatreesima" / f"settimane_{v}.csv.gz"  # dicembre; sviluppo 2023-2024; F5 e G1 di confronto no)
        if f.exists():
            out[f"233 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 185: F5 con la folla che paga (16 dicembre; sviluppo dal 6
        f = p7 / "risultati_centottantacinquesima" / f"settimane_{v}.csv.gz"  # dicembre 2021 al 2024; il riferimento no)
        if f.exists():
            out[f"185 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 234: lo scoperto di Bitfinex fra le monete (16 dicembre;
        f = p7 / "risultati_duecentotrentaquattresima" / f"settimane_{v}.csv.gz"  # sviluppo 2021-2024; F5, F5 ristretta e G1 no)
        if f.exists():
            out[f"234 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 235: i corti di Bitfinex su Bitcoin ed Ether (16 dicembre;
        f = p7 / "risultati_duecentotrentacinquesima" / f"settimane_{v}.csv.gz"  # sviluppo 2021-2024; F5, G1 e il tenuto no)
        if f.exists():
            out[f"235 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 236: il prestito in dollari di Bitfinex (16 dicembre;
        f = p7 / "risultati_duecentotrentaseiesima" / f"settimane_{v}.csv.gz"  # sviluppo 2021-2024; F5, G1 e i tenuti no)
        if f.exists():
            out[f"236 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 238: F5 decisa ogni 2 o 4 lunedi' (16 dicembre; sviluppo
        f = p7 / "risultati_duecentotrentottesima" / f"settimane_{v}.csv.gz"  # 2021-2024; F5 ricalcolata no)
        if f.exists():
            out[f"238 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 237: F5 con i pesi che tolgono il rischio in comune (16
        f = p7 / "risultati_duecentotrentasettesima" / f"settimane_{v}.csv.gz"  # dicembre; sviluppo 2021-2024; il riferimento no)
        if f.exists():
            out[f"237 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    f = p7 / "risultati_duecentoquarantunesima" / "settimane_B.csv.gz"   # 241: chi regge nei giorni di discesa (17 dicembre; sviluppo
    if f.exists():                                                                  # 2021-2024; A e C ferme al cancello 0)
        out["241 B"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 242: anticipare le grandi mosse (17 dicembre; prova vera
        f = p7 / "risultati_duecentoquarantaduesima" / f"settimane_{v}.csv.gz"  # 2023-2024 dopo l'apprendimento)
        if f.exists():
            out[f"242 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                          # 245: F5 lontana dalle monete che stanno per muoversi
        f = p7 / "risultati_duecentoquarantacinquesima" / f"settimane_{v}.csv.gz"  # molto (17 dicembre; 2023-2024)
        if f.exists():
            out[f"245 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('A', 'B'):                                          # 247: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentoquarantasettesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"247 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('A', 'B'):                                          # 248: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentoquarantottesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"248 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('A', 'B'):                                          # 246: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentoquarantaseiesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"246 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('A',):                                          # 254: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentocinquantaquattresima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"254 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('A', 'B'):                                          # 252: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentocinquantaduesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"252 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ('F5_A', 'F5_B', 'G1_A', 'G1_B'):                                          # 253: dalla libreria del proprietario (17 dicembre)
        f = p7 / "risultati_duecentocinquantatreesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"253 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("G1_A", "G1_B", "G1_C", "G1_D", "G11_A", "G11_B", "G11_C", "G11_D",
              "F5_A", "F5_B", "F5_C", "F5_D"):                         # 257: chiudere al guadagno del giorno (18 dicembre; sviluppo fino
        f = p7 / "risultati_duecentocinquantasettesima" / f"giorni_{v}.csv.gz"   # al 29 dicembre 2024), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"257 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("G1_stop_e_presa", "G1_picco", "G11_stop_e_presa", "G11_picco", "F5_stop_e_presa", "F5_picco",
              "G1N_stop_e_presa", "G1N_picco"):                        # 258: soglie dentro la giornata cercate sui dati, serie in avanti
        f = p7 / "risultati_duecentocinquantottesima" / f"giorni_avanti_{v}.csv.gz"   # 2022-2024 (18 dicembre), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"258 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("G1_A", "G1_B", "G11_A", "G11_B"):                       # 259: il ritmo di adeguamento di G1 e G11 (18 dicembre; sviluppo
        f = p7 / "risultati_duecentocinquantanovesima" / f"giorni_{v}.csv.gz"   # fino al 29 dicembre 2024), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"259 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B"):                                               # 260: la folla dei conti di Binance fra le monete (18 dicembre;
        f = p7 / "risultati_duecentosessantesima" / f"settimane_{v}.csv.gz"   # sviluppo fino al 2024; F5 di riferimento non conta)
        if f.exists():
            out[f"260 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 261: grandi conti contro la folla su BTC ed ETH (18 dicembre;
        f = p7 / "risultati_duecentosessantunesima" / f"settimane_{v}.csv.gz"   # sviluppo fino al 2024; R0, i due tenuti, non conta)
        if f.exists():
            out[f"261 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 263: BTC ed ETH quando i conti di Bybit vendono (19 dicembre;
        f = p7 / "risultati_duecentosessantatreesima" / f"settimane_{v}.csv.gz"   # sviluppo fino al 2024; i riferimenti non contano)
        if f.exists():
            out[f"263 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("G11_A", "G11_B", "F5_A", "F5_B"):                       # 262: G11 e F5 con la folla dei conti di Bybit (19 dicembre;
        f = p7 / "risultati_duecentosessantaduesima" / f"giorni_{v}.csv.gz"   # sviluppo fino al 29 dicembre 2024), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"262 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    f = p7 / "risultati_duecentosessantaseiesima" / "settimane_A.csv.gz"   # 266: N3 sulle monete nuove di Bybit (19 dicembre; sviluppo
    if f.exists():                                                           # fino al 2024; B, senza l'uscita, solo per capire)
        out["266 A"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 267: le monete su Binance dopo la corsa su Bybit (19 dicembre;
        f = p7 / "risultati_duecentosessantasettesima" / f"settimane_{v}.csv.gz"   # sviluppo fino al 2024)
        if f.exists():
            out[f"267 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    f = p7 / "risultati_duecentosessantacinquesima" / "giorni_A.csv.gz"     # 265: F5 con il funding delle due borse (19 dicembre;
    if f.exists():                                                           # sviluppo fino al 29 dicembre 2024), settimane composte
        d = pd.read_csv(f, index_col=0)
        out["265 A"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B"):                                               # 264: il funding fra Binance e Bybit senza rischio di prezzo (19
        f = p7 / "risultati_duecentosessantaquattresima" / f"settimane_{v}.csv.gz"   # dicembre; sviluppo fino al 2024)
        if f.exists():
            out[f"264 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C", "D"):                                     # 269: F5 su Bybit (19 dicembre; sviluppo fino al 2024; C e D con
        f = p7 / "risultati_duecentosessantanovesima" / f"settimane_{v}.csv.gz"   # le regole vere di F5, dopo A e B)
        if f.exists():
            out[f"269 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("G1", "G11", "G1N"):                                     # 270: G1, G11 e G1 neutra su Bybit (19 dicembre; sviluppo fino al
        f = p7 / "risultati_duecentosettantesima" / f"giorni_{v}.csv.gz"   # 29 dicembre 2024), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"270 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ('A_K030', 'A_K060', 'B_K030', 'B_K060'):   # 271: prevedere il resto della giornata di G1 (19 dicembre),
        f = p7 / "risultati_duecentosettantunesima" / f"giorni_avanti_{v}.csv.gz"   # serie in avanti 2022-2024, settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"271 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    f = p7 / "risultati_duecentosettantaduesima" / "giorni_avanti_TS.csv.gz"   # 272: presa e stop su ogni moneta di G1 (19 dicembre),
    if f.exists():                                                             # serie in avanti 2022-2024, settimane composte
        d = pd.read_csv(f, index_col=0)
        out["272 TS"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B1", "B2"):                                        # 273: l'agente che decide l'uscita da ogni moneta di G1 (19
        f = p7 / "risultati_duecentosettantatreesima" / f"giorni_avanti_{v}.csv.gz"   # dicembre), serie in avanti 2022-2024, settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"273 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in [f"T{a}_{b}" for a in (1, 2, 3, 4) for b in ("e", "s", "m")]:   # 275: la tendenza di ogni moneta per confermare le
        f = p7 / "risultati_duecentosettantacinquesima" / f"giorni_{v}.csv.gz"     # scelte di G1 (19 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"275 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for f in sorted((p7 / "risultati_duecentosettantaquattresima").glob("giorni_*.csv.gz")):   # 274: una regola di mezzanotte per il
        d = pd.read_csv(f, index_col=0)                                                        # lato venduto di G1 (19 dicembre; 57
        out[f"274 {f.name[len('giorni_'):-len('.csv.gz')]}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1   # regole)
    for v in [f"H{h}" for h in range(24)] + ["T3", "T6"]:              # 276: G1 deciso a un'altra ora del giorno (19 dicembre;
        f = p7 / "risultati_duecentosettantaseiesima" / f"giorni_{v}.csv.gz"   # sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"276 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for f in sorted((p7 / "risultati_duecentosettantottesima").glob("giorni_*.csv.gz")):   # 278: la tendenza di ogni moneta su G11 e
        d = pd.read_csv(f, index_col=0)                                                     # F5 (19 dicembre; sviluppo, 24 varianti)
        out[f"278 {f.name[len('giorni_'):-len('.csv.gz')]}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in [f"G11_H{h}" for h in range(24)] + ["G11_T3", "G11_T6"] + [f"F5_H{h}" for h in range(24)]:   # 279: G11 e F5 decisi a
        f = p7 / "risultati_duecentosettantanovesima" / f"giorni_{v}.csv.gz"                          # un'altra ora (19 dicembre; sviluppo)
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"279 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in [f"{fl}_{o}" for fl in ("T1_s", "T1_m") for o in [f"H{h}" for h in range(24)] + ["T3", "T6"]]:   # 277: G1 con la tendenza
        f = p7 / "risultati_duecentosettantasettesima" / f"giorni_{v}.csv.gz"                               # a un'altra ora (19 dicembre)
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"277 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for f in sorted((p7 / "risultati_duecentottantesima").glob("giorni_*.csv.gz")):   # 280: il filtro con cinque finestre (19 dicembre;
        d = pd.read_csv(f, index_col=0)                                                 # sviluppo, 4 varianti; le finestre singole in solo_mostra/)
        out[f"280 {f.name[len('giorni_'):-len('.csv.gz')]}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("MF-u", "MF-r"):                                                   # 281: F5 con il filtro controllato ogni giorno
        f = p7 / "risultati_duecentottantunesima" / f"giorni_F5_{v}.csv.gz"     # (19 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"281 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B", "C"):                                                   # 282: F5 con la tendenza, stop al minuto e tetto per
        f = p7 / "risultati_duecentottantaduesima" / f"giorni_F5T_{v}.csv.gz"    # moneta (20 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"282 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B", "C", "D"):                                                # 284: la miscela delle versioni con la tendenza
        f = p7 / "risultati_duecentottantaquattresima" / f"giorni_{v}.csv.gz"     # (20 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"284 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A", "B", "C"):                                                   # 285: F5 con la tendenza fuori dalle prime 100 monete
        f = p7 / "risultati_duecentottantacinquesima" / f"giorni_{v}_F5T.csv.gz"   # (20 dicembre; sviluppo), A e B dall'11 aprile 2022
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            if v in ("A", "B"):
                d = d[d.index >= 19093]                                        # 11 aprile 2022: prima l'universo non ha 20 monete
            out[f"285 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A_giovedi", "B_ogni_giorno", "C_soglia"):                      # 287: F5 con la tendenza e i pesi riportati a meta'
        f = p7 / "risultati_duecentottantasettesima" / f"giorni_287_{v}.csv.gz"  # settimana (21 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"287 {v[0]}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("G1_w0_5", "G1_w0_75", "F5_w0_5", "F5_w0_75"):                # 286: funding e tendenza in un solo punteggio
        f = p7 / "risultati_duecentottantaseiesima" / f"giorni_{v}.csv.gz"     # (21 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"286 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("A_10", "B_25", "C_beta"):                                       # 288: F5 con la tendenza e la gamba sulla dominanza
        f = p7 / "risultati_duecentottantottesima" / f"giorni_288_{v}.csv.gz"   # del Bitcoin (21 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"288 {v[0]}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("G1_RT-B", "G1_RT-M", "F5_RT-B", "F5_RT-M"):                   # 289: la tendenza contro il Bitcoin e contro il mercato come
        f = p7 / "risultati_duecentottantanovesima" / f"giorni_{v}.csv.gz"     # filtro (22 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"289 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("IL-A", "IL-B", "IL-C"):                                        # 293: i due lati di F5 inclinati con il clima del mercato
        f = p7 / "risultati_duecentonovantatreesima" / f"giorni_{v}.csv.gz"    # (22 dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"293 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("GF-A", "GF-B", "GF-C"):                                        # 295: comprare nella giornata di forte rialzo (23 dicembre;
        f = p7 / "risultati_duecentonovantacinquesima" / f"giorni_{v}.csv.gz"  # sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"295 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    f = p7 / "risultati_duecentonovantaquattresima" / "giorni_PA-C.csv.gz"     # 294: la pressione degli affollati (23 dicembre; sviluppo),
    if f.exists():                                                             # settimane composte; A e B ferme al cancello 0, senza rendimenti
        d = pd.read_csv(f, index_col=0)
        out["294 PA-C"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("SQ-A", "SQ-B"):                                                 # 298: la moneta che sale forte contro chi e' venduto (23 dicembre
        f = p7 / "risultati_duecentonovantottesima" / f"giorni_{v}.csv.gz"     # sera; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"298 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("CQ-V", "CQ-C"):                                                 # 299: dopo i riacquisti forzati, lo specchio della 112 (24
        f = p7 / "risultati_duecentonovantanovesima" / f"giorni_{v}.csv.gz"    # dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"299 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("FP-A", "FP-B"):                                                 # 300: il flusso degli ordini a pronti fra le monete (24
        f = p7 / "risultati_trecentesima" / f"settimane_{v}.csv.gz"            # dicembre; sviluppo)
        if f.exists():
            out[f"300 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("SQ-V", "SQ-C", "SQ-F"):                                         # 302: il filtro della tendenza di F5 su un lato solo (26
        f = p7 / "risultati_trecentoduesima" / f"giorni_{v}.csv.gz"            # dicembre; sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"302 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("VG-A", "VG-B"):                                                 # 303: un lato venduto meno esplosivo per F5 (26 dicembre;
        f = p7 / "risultati_trecentotreesima" / f"giorni_{v}.csv.gz"           # sviluppo), settimane composte
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"303 {v}"] = (1 + d["rendimento"]).groupby(_lunedi(d.index)).prod() - 1
    for v in ("CM-A", "CM-B"):                                                 # 304: comprare i crolli di mercato dentro un rialzo (26
        f = p7 / "risultati_trecentoquattresima" / f"settimane_{v}.csv.gz"     # dicembre; sviluppo)
        if f.exists():
            out[f"304 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("OA-A", "OA-B", "OA-C"):                                         # 305: ordini d'acquisto in attesa sotto il prezzo (27
        f = p7 / "risultati_trecentocinquesima" / f"settimane_{v}.csv.gz"      # dicembre; sviluppo)
        if f.exists():
            out[f"305 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("AS-A", "AS-B", "AS-C"):                                         # 306: ordini d'acquisto a scatto nelle impennate (27
        f = p7 / "risultati_trecentoseiesima" / f"settimane_{v}.csv.gz"        # dicembre; sviluppo)
        if f.exists():
            out[f"306 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                                       # 307: l'ultima ora della borsa americana (28 dicembre; da
        f = p7 / "risultati_trecentosettesima" / f"settimane_{v}.csv.gz"       # giugno 2023; sviluppo)
        if f.exists():
            out[f"307 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("FN-A", "FN-B"):                                                 # 308: vendite in attesa sulle fiammate delle monete appena
        f = p7 / "risultati_trecentoottesima" / f"settimane_{v}.csv.gz"        # quotate (28 dicembre; sviluppo)
        if f.exists():
            out[f"308 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                                  # 309: i compagni di notizia (29 dicembre; sviluppo)
        f = p7 / "risultati_trecentonovesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"309 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                                  # 310: la rottura dell'escursione di ieri (29 dicembre; sviluppo)
        f = p7 / "risultati_trecentodecima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"310 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                                  # 311: agganciato al prezzo a pronti (29 dicembre; sviluppo)
        f = p7 / "risultati_trecentoundicesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"311 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                                       # 312: dove scattano le liquidazioni (29 dicembre; 2022-2024)
        f = p7 / "risultati_trecentododicesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"312 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                                       # 313: ordini profondi sulle monete appena quotate (30 dicembre)
        f = p7 / "risultati_trecentotredicesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"313 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                                  # 314: la moneta che si stacca dalle simili (30 dicembre)
        f = p7 / "risultati_trecentoquattordicesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"314 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B", "C"):                                                  # 315: ordini attorno al funding estremo (30 dicembre)
        f = p7 / "risultati_trecentoquindicesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"315 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for n, cartella in ((316, "risultati_trecentosedicesima"), (317, "risultati_trecentodiciassettesima"),   # 316 volume, 317 salienza,
                        (319, "risultati_trecentodiciannovesima"), (320, "risultati_trecentoventesima"),
                        (321, "risultati_trecentoventunesima"),
                        (325, "risultati_trecentoventicinquesima"), (327, "risultati_trecentoventisettesima"), (328, "risultati_trecentoventottesima"),   # 325-330: le
                        (329, "risultati_trecentoventinovesima"), (330, "risultati_trecentotrentesima"), (331, "risultati_trecentotrentunesima"),
                        (333, "risultati_trecentotrentatreesima"), (334, "risultati_trecentotrentaquattresima"), (335, "risultati_trecentotrentacinquesima"),
                        (336, "risultati_trecentotrentaseiesima"), (337, "risultati_trecentotrentasettesima"),
                        (338, "risultati_trecentotrentottesima"),
                        (343, "risultati_trecentoquarantatreesima"), (344, "risultati_trecentoquarantaquattresima"),
                        (345, "risultati_trecentoquarantacinquesima"), (346, "risultati_trecentoquarantaseiesima"),
                        (347, "risultati_trecentoquarantasettesima"), (348, "risultati_trecentoquarantottesima")):                                       # compagne di F5      # 319 massimo di sempre, 320 lire, 321 area di rumore in giornata (30 dicembre)
        for v in ("A", "B", "C"):
            f = p7 / cartella / f"settimane_{v}.csv.gz"
            if f.exists():
                out[f"{n} {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for n, cartella in ((341, "risultati_trecentoquarantunesima"), (342, "risultati_trecentoquarantaduesima")):      # un ordine lontano sul contratto gemello e su quello garantito in moneta (31 dicembre)
        f = p7 / cartella / "settimane.csv"
        if f.exists():
            x = pd.read_csv(f, index_col=0)
            for v in ("A", "B", "C"):
                out[f"{n} {v}"] = x[v]
    for regole in sorted(p7.glob("TRECENTO*.md")) + sorted(p7.glob("QUATTROCENTO*.md")):      # dalla 349 in poi la cartella si trova da sola, dal nome del file delle regole
        m = re.match(r"# Prova (\d+)", regole.read_text(encoding="utf-8", errors="replace"))
        if not m or int(m[1]) < 349:
            continue
        cartella = p7 / f"risultati_{regole.stem.lower()}"
        for v in ("A", "B", "C"):
            f = next((x for x in (cartella / f"settimane_{v}.csv.gz", cartella / f"settimane_{v}.csv", cartella / f"settimane_{v}_F5_300.csv") if x.exists()), None)      # l'ultimo: le varianti di F5 (381)
            if f:
                x = pd.read_csv(f, index_col=0)
                out[f"{m[1]} {v}"] = x["netto"] if "netto" in x else x.iloc[:, 0]
        f = cartella / "settimane.csv"
        if f.exists():
            x = pd.read_csv(f, index_col=0)
            for v in ("A", "B", "C"):
                colonna = next((c for c in (v, f"{m[1]}-{v}", f"{m[1]} {v}", f"{m[1]}_{v}") if c in x), None)
                if colonna:
                    out[f"{m[1]} {v}"] = x[colonna]
    for v in ("A", "B", "C"):                                                  # 323: le strategie del paper in un conto solo (il regista, 30 dicembre)
        f = p7.parent / "insieme" / "risultati_323" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"323 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                                       # 324: solo le versioni con la tendenza, una per famiglia
        f = p7.parent / "insieme" / "risultati_324" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"324 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for regole in sorted((p7.parent / "insieme").glob("PROVA_*.md")):           # le altre prove del regista si trovano da sole
        n = int(regole.stem.split("_")[1])
        for v in ("A", "B", "C") if n > 324 else ():
            f = p7.parent / "insieme" / f"risultati_{n}" / f"settimane_{v}.csv.gz"
            if f.exists():
                out[f"{n} {v}"] = pd.read_csv(f, index_col=0)["netto"]
    # >>> libreria
    for v in ("A", "B", "C"):                                          # 222: l'illusione del prezzo basso (13 dicembre; sviluppo fino al
        f = p7 / "risultati_duecentoventiduesima" / f"settimane_{v}.csv.gz"  # 2024; i riferimenti non contano)
        if f.exists():
            out[f"222 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for n, cartella, varianti in ((219, "risultati_duecentodiciannovesima", ("A", "B", "C")),     # 218-219: scout del 13 dicembre,
                                  (218, "risultati_duecentodiciottesima", ("A", "B", "C"))):     # giro delle 08:17 (sviluppo fino al
        for v in varianti:                                                                       # 2024; riferimenti ed eccessi no)
            f = p7 / cartella / f"settimane_{v}.csv.gz"
            if f.exists():
                out[f"{n} {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for n, cartella, varianti in ((216, "risultati_duecentosedicesima", ("A", "B")),             # 214-216: strategy-scout del 13
                                  (215, "risultati_duecentoquindicesima", ("A", "B")),           # dicembre (periodo di sviluppo fino
                                  (214, "risultati_duecentoquattordicesima", ("A", "B", "C"))):  # al 2024; i riferimenti non contano)
        for v in varianti:
            f = p7 / cartella / f"settimane_{v}.csv.gz"
            if f.exists():
                out[f"{n} {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 213: F5 con la misura imparata dai dati (13 dicembre; periodo
        f = p7 / "risultati_duecentotredicesima" / f"settimane_{v}.csv.gz"  # di sviluppo fino al 2024; il riferimento non conta)
        if f.exists():
            out[f"213 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 212: F5 con più peso dove il segnale è più forte (13 dicembre;
        f = p7 / "risultati_duecentododicesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024; il riferimento non conta)
        if f.exists():
            out[f"212 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 211: il carry a pronti su BTC ed ETH, da solo (12 dicembre;
        f = p7 / "risultati_duecentoundicesima" / f"settimane_{v}.csv.gz"  # famiglia nuova; periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"211 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 210: le monete forti senza la folla del funding, miscela con F5
        f = p7 / "risultati_duecentodecima" / f"settimane_{v}.csv.gz"  # (12 dicembre; periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"210 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 209: Bitcoin ed Ether a volatilità controllata, miscela con F5
        f = p7 / "risultati_duecentonovesima" / f"settimane_{v}.csv.gz"  # (12 dicembre; periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"209 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 208: la capitolazione dei minatori, miscela con F5 (12 dicembre;
        f = p7 / "risultati_duecentottesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"208 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 207: le monete forti nei rialzi, miscela con F5 (12 dicembre;
        f = p7 / "risultati_duecentosettesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"207 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 206: F5 con il lato venduto ridotto nei rialzi (12 dicembre;
        f = p7 / "risultati_duecentoseiesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024; il riferimento non conta)
        if f.exists():
            out[f"206 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 205: una quota di Bitcoin accanto a F5, miscela (12 dicembre;
        f = p7 / "risultati_duecentocinquesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"205 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 204: F5 più la tendenza in acquisto, miscela (12 dicembre;
        f = p7 / "risultati_duecentoquattresima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"204 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 202: ore piene contro fine settimana (12 dicembre; periodo di
        f = p7 / "risultati_duecentoduesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024)
        if f.exists():
            out[f"202 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 201: il funding nelle 2 ore del regolamento (12 dicembre; periodo
        f = p7 / "risultati_duecentunesima" / f"settimane_{v}.csv.gz"  # di sviluppo fino al 2024)
        if f.exists():
            out[f"201 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 198: il funding estremo come evento (12 dicembre; periodo di
        f = p7 / "risultati_centonovantottesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024)
        if f.exists():
            out[f"198 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 195: il ritardo di prezzo fra le monete (12 dicembre; periodo di
        f = p7 / "risultati_centonovantacinquesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024)
        if f.exists():
            out[f"195 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 194: l'illiquidità fra le monete (12 dicembre; A ferma al cancello
        f = p7 / "risultati_centonovantaquattresima" / f"settimane_{v}.csv.gz"  # 0, B calcolata; periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"194 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 196: la volatilità propria delle monete (12 dicembre; periodo di
        f = p7 / "risultati_centonovantaseiesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024)
        if f.exists():
            out[f"196 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 192: l'inversione di una settimana con il volume (12 dicembre;
        f = p7 / "risultati_centonovantaduesima" / f"settimane_{v}.csv.gz"  # periodo di sviluppo fino al 2024)
        if f.exists():
            out[f"192 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 191: la stagionalità oraria di BTC ed ETH (12 dicembre; periodo
        f = p7 / "risultati_centonovantunesima" / f"settimane_{v}.csv.gz"  # di sviluppo fino al 2024; famiglia nuova)
        if f.exists():
            out[f"191 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 189: il rischio al ribasso fra le monete (12 dicembre; periodo di
        f = p7 / "risultati_centottantanovesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024; famiglia nuova)
        if f.exists():
            out[f"189 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 187: il tetto per moneta di F5 al 300% (12 dicembre; periodo di
        f = p7 / "risultati_centottantasettesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024; il riferimento non conta)
        if f.exists():
            out[f"187 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 186: F5 per funding diviso il rischio (11 dicembre; periodo di
        f = p7 / "risultati_centottantaseiesima" / f"settimane_{v}.csv.gz"  # sviluppo fino al 2024; il riferimento non conta)
        if f.exists():
            out[f"186 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 184: la tendenza a più orizzonti (11 dicembre; periodo di sviluppo
        f = p7 / "risultati_centottantaquattresima" / f"settimane_{v}.csv.gz"  # fino al 2024, research/VAULT.md)
        if f.exists():
            out[f"184 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 183: lo stop di F5 al 300% guardato a fine settimana (8 dicembre)
        f = p7 / "risultati_centottantatreesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"183 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 182: la combinazione di indicatori migliore di ogni moneta scelta
        f = p7 / "risultati_centottantaduesima" / f"settimane_{v}.csv.gz"  # ogni mese (8 dicembre; C, il controllo a caso, non conta)
        if f.exists():
            out[f"182 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B_media"):                                         # 181: monete simili per il testo (7 dicembre; B = media delle 20
        f = p7 / "risultati_centottantunesima" / f"settimane_{v}.csv.gz"  # estrazioni a vicini casuali, il controllo delle regole)
        if f.exists():
            out[f"181 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "Ap"):                                              # 180: il prestito delle monete su OKX come segnale (7 dicembre)
        f = p7 / "risultati_centottantesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"180 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("G1_A", "G1_B", "G1_C", "F5_A", "F5_B", "F5_C"):          # 179: G1 e F5 corrette sulle loro perdite (7 dicembre)
        f = p7 / "risultati_centosettantanovesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"179 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("G1_A", "G1_B", "F5_A", "F5_B"):                          # 178: G1 e F5 con l'esposizione che cambia (6 dicembre)
        f = p7 / "risultati_centosettantottesima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"178 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("A", "B"):                                               # 173: G1 con la volatilità a bersaglio (5 dicembre), dai giorni
        f = p7 / "risultati_g1_vol_bersaglio" / f"giorni_{v}.csv.gz"
        if f.exists():
            d = pd.read_csv(f, index_col=0)
            out[f"173 {v}"] = d["netto"].groupby(_lunedi(d.index)).sum()
    for v in ("A", "B"):                                               # 172: G1 su Hyperliquid, e metà e metà con Binance (4 dicembre)
        f = p7 / "risultati_centodecima" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"172 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    for v in ("RB4h", "RB1g", "RT4h", "RT1g"):                        # 171: supporti e resistenze (idea del proprietario, 3 dicembre)
        f = p7 / "risultati_centonona" / f"settimane_{v}.csv.gz"
        if f.exists():
            out[f"171 {v}"] = pd.read_csv(f, index_col=0)["netto"]
    f = p7 / "risultati_quarantottesima" / "settimane_SS.csv.gz"     # 110: il file mette la vendita del venerdi' g0 al lunedi'
    if f.exists():                                                    # g0 - 4; si chiude il venerdi' g0 + 7: settimana del lunedi' g0 + 3
        s = pd.read_csv(f, index_col=0)["netto"]
        out["110 SS"] = pd.Series(s.to_numpy(), index=s.index.to_numpy() + 7)
    f = p7 / "risultati_settantasettesima" / "settimane_CF.csv"      # 139: 3 settimane etichettate di domenica (rapporto del lunedi'
    if f.exists():                                                    # + 6): vanno al lunedi' dopo, che nel file manca
        s = pd.read_csv(f, index_col=0)["netto"]
        i = s.index.to_numpy()
        out["139 CF"] = pd.Series(s.to_numpy(), index=i + (7 - (i + 3) % 7) % 7)
    return out


# Le cartelle di risultati con un file di serie o di eventi che restano fuori dal mazzo, e perche' (12 novembre, backlog P34;
# l'elenco intero in MAZZO_ASTICELLA.md). Il test `tests/test_asticella_mazzo.py` fallisce se una cartella di risultati dalla
# prova 49 in poi ha una serie o degli eventi ma non e' ne' nel mazzo ne' qui.
FUORI_DAL_MAZZO = {
    "programma7/risultati_duecentottantatreesima": "prova 283: misura dell'esecuzione con i minimi di Binance (1.000 e 10.000 USDT), non una strategia; serie senza il nome giorni_",
    "programma7/risultati_duecentottantaduesima_chiuso": "prova 282: il periodo chiuso 2025-2026, aperto per richiesta del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentosettantottesima_chiuso": "prova 278: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentosettantacinquesima_chiuso": "prova 275: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentosettantatreesima_chiuso": "prova 273: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentosettantesima_chiuso": "prova 270: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentosessantaquattresima_chiuso": "prova 264: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma7/risultati_duecentocinquantottesima_chiuso": "prova 258: il periodo chiuso 2025-2026, aperto per decisione del proprietario; una conferma sui dati chiusi, non entra nel conto (come gli altri periodi chiusi)",
    "programma6/risultati_cinquantesima": "prova 50: conferma, il registro non la conta (fuori come le conferme 7, 22, 27, 38)",
    "programma7/risultati_quarantaquattresima": "prova 106: conferma, il registro non la conta",
    "programma7/risultati_centocinquesima": "prova 167: campione troppo piccolo (26 eventi), nessun rendimento calcolato, non entra nel conto",
    "programma7/risultati_duecentoventunesima": "prova 221: 4 eventi (gennaio 2021-2024), solo descrittiva per regola; esito «no», non entra nel conto",
    "trader_copiati/risultati_verifica_direzione": "prova 175: misura in avanti di un mese su giri da 4 ore (la copia contro la direzione), "
                                                    "fuori dal conto come la copia stessa",
    "programma7/risultati_capitale_finale": "aggiunta alle prove 158 e 174 (le stesse serie allungate al 29 novembre per il capitale finale, "
                                            "6 dicembre): non è una prova nuova, le serie sono già nel mazzo con la 158 e la 174",
}

# Le varianti che il registro conta e che non sono nel mazzo delle serie, con il perche' (il test confronta il registro con il
# mazzo prova per prova).
DIFFERENZE_DAL_REGISTRO = {
    356: "una miscela della 349 A, già nel mazzo, con le basi: nessuna serie nuova",
    374: "una miscela della 370 A, già nel mazzo, con le basi: nessuna serie nuova",
    382: "una miscela della 363 A, già nel mazzo, con le basi: nessuna serie nuova",
    89: "il registro conta 2 (F5C e il controllo col fattore mescolato, VENTISETTESIMA.md); nel mazzo solo F5C: un controllo non e' "
        "una strategia provata",
    273: "il registro conta le 36 coppie di soglie cercate e le 3 serie (research/trials/duecentosettantatreesima.csv); nel mazzo le 3 serie in "
         "avanti 2022-2024 (A, B1, B2): la scelta in avanti tiene conto della ricerca, come la 258",
    258: "il registro conta le 7.028 regole cercate sul 2021-2024 (una riga ciascuna in research/trials/duecentocinquantottesima.csv); nel mazzo "
         "le 8 serie in avanti 2022-2024 (DUECENTOCINQUANTOTTESIMA.md, «Conto delle prove»): la scelta in avanti tiene conto della ricerca",
}


def senza_serie() -> list:
    """(nome, Sharpe) delle varianti dalla 49 in poi che il registro conta senza una serie salvata nel mazzo: contano ognuna come
    un gruppo a se' (ASTICELLA.md, sezione 3: «scelta prudente: N piu' alto»), come le prove 1 e 2B. Lo Sharpe e' un ``Solo``
    con le settimane su cui e' misurato, che ``per_v`` usa per il t (27 novembre 2026, audit esame-4; prima 300 per tutte).

    * 108 (18 varianti) e 111 (8): lo Sharpe non e' salvato; ogni variante perde lo 0,11% a operazione dopo i costi con p 1,00
      (``esame.json``): t molto sotto -3, quindi entrano in N e non in V qualunque sia il valore. Il -10 e' convenzionale; le
      settimane sono quelle del periodo delle prove (dal 1° gennaio 2024 al 30 settembre 2026, QUARANTASEIESIMA.md, sezione 2).
    * 110, la chiamata coperta: lo Sharpe di ``esame.json`` (``CC_opzioni``, mensile), sui suoi 66 mesi (286 settimane).
    * 151: lo Sharpe della sua serie nel periodo, sulle sue 19 settimane (la prova si e' fermata per dati troppo corti, senza esame).
    * 153: la prova ha salvato solo i riassunti del segnale, non le serie: lo Sharpe e le settimane (196) delle varianti A e B da
      ``esame.json``."""
    p7 = QUI.parent / "programma7"
    out = []
    w108 = round((sc.giorno(2026, 9, 30) - sc.giorno(2024, 1, 1) + 1) / 7)
    for n, cartella in ((108, "risultati_quarantaseiesima"), (111, "risultati_quarantanovesima")):
        f = p7 / cartella / "esame.json"
        if f.exists():
            out += [(f"{n} {k}", Solo(-10.0, w108)) for k in json.loads(f.read_text())]
    f = p7 / "risultati_quarantottesima" / "esame.json"
    if f.exists():
        cc = json.loads(f.read_text())["CC_opzioni"]
        out.append(("110 CC", Solo(float(cc["sharpe"]), round(cc["portafoglio"]["n"] * 52 / 12))))
    f = p7 / "risultati_ottantanovesima" / "settimane.csv"
    if f.exists():
        d = pd.read_csv(f, index_col=0)
        d = d[d["fatta"].astype(bool)]
        s = periodo(pd.Series(d["netto"].to_numpy(), index=[sc.giorno(*map(int, x.split("-"))) for x in d.index]))
        out.append(("151 WE", Solo(sharpe(s), int(s.notna().sum()))))
    f = p7 / "risultati_novantunesima" / "esame.json"
    if f.exists():
        v = json.loads(f.read_text())["varianti"]
        out += [(f"153 {k}", Solo(float(v[k]["sharpe"]), int(v[k]["settimane"]))) for k in ("A", "B")]
    return out


def mazzo(nuove: dict | None = None, fino_alla: int | None = None) -> tuple:
    """Il mazzo completo dell'esame: (serie settimanali nel periodo, Sharpe delle prove senza serie, come ``Solo`` con le loro
    settimane). ``nuove`` = serie da aggiungere (una prova appena calcolata); a parita' di nome sostituiscono quelle del mazzo.
    ``fino_alla`` = solo le prove del mazzo fino a quel numero (per una strategia gia' scelta, il mazzo di quando e' stata scelta:
    decisione del 23 novembre; G1 alla 57: 102 serie, 65 famiglie); le ``nuove`` entrano comunque."""
    def dentro(nome: str) -> bool:
        return fino_alla is None or (_numero_prova(nome) or 0) <= fino_alla

    prove = le_prove()
    serie = {n: periodo(s) for n, s, _ in prove if s is not None and dentro(n)}
    serie.update({n: periodo(s) for n, s in serie_nuove().items() if dentro(n)})
    serie.update({n: periodo(s) for n, s in (nuove or {}).items()})
    soli = [Solo(sr) for n, s, sr in prove if s is None and dentro(n)] + [sr for n, sr in senza_serie() if dentro(n)]
    return serie, soli


def corretto_famiglie(nuove: dict, candidate: dict, taglio: float = TAGLIO) -> dict:
    """**La regola fino al 27 novembre 2026, non l'esame in vigore.** La probabilita' dell'esame dall'11 al 27 novembre: lo Sharpe
    corretto con N = famiglie di prove simili e V con l'aggiunta del 23 ottobre (fuori le sole famiglie con il t sotto -3), sulle
    settimane semplici, sul mazzo completo (``mazzo``) piu' le serie ``nuove`` = {nome: serie settimanale netta}. ``candidate`` =
    {nome: {"sharpe", "settimane", "asimmetria", "curtosi"}}; il "t" e' quello semplice.

    Resta per le prove gia' fatte con lei (dalla 154 alla 169) e per rifarne i numeri. **Le prove nuove chiamano `esame`**, l'esame in
    vigore dal 27 novembre (decisione del proprietario, ASTICELLA.md, sezione 7), che scrive questo numero accanto come «regola fino al
    27 novembre» (non ufficiale)."""
    serie, soli = mazzo(nuove)
    gr = gruppi(serie, taglio)
    sr_g, sr_v = per_v(gr, soli, False), per_v(gr, soli, True)
    out = {"serie": len(serie), "senza_serie": len(soli), "famiglie": len(sr_g), "in_v": len(sr_v),
           "deviazione_v": float(np.std(sr_v, ddof=1)), "taglio": taglio, "candidate": {}}
    for nome, i in candidate.items():
        out["candidate"][nome] = {
            "corretto": te.sharpe_corretto(i["sharpe"], i["settimane"], i["asimmetria"], i["curtosi"], sr_v, 52, n_prove=len(sr_g)),
            "t": i["sharpe"] * math.sqrt(i["settimane"] / 52),
            "gruppo": next((g["membri"] for g in gr if nome in g["membri"]), [nome])}
    return out


# ---------------------------------------------------------------------------------------------------------------------------------
# L'esame in vigore in una funzione sola, con i numeri non ufficiali accanto (ASTICELLA.md, sezioni 6 e 7; dal 27 novembre 2026)
# ---------------------------------------------------------------------------------------------------------------------------------

def _numero_prova(nome: str) -> int | None:
    """Il numero della prova dal nome della serie («157 A» -> 157, «2A A1» -> 2); None se il nome non comincia con un numero."""
    m = re.match(r"\d+", nome)
    return int(m.group()) if m else None


def varianza_lunga(x, ritardi: int) -> float:
    """La varianza di lungo periodo di Newey e West (1987, pesi di Bartlett) con ``ritardi`` settimane; con 0 ritardi e' la varianza
    semplice (divisa per n)."""
    v = np.asarray(pd.Series(x, dtype=float).dropna(), dtype=float)
    u = v - v.mean()
    n = len(u)
    s = float(u @ u) / n
    for k in range(1, min(int(ritardi), n - 1) + 1):
        s += 2.0 * (1.0 - k / (ritardi + 1.0)) * float(u[k:] @ u[:-k]) / n
    return s


def rapporto_robusto(x, ritardi: int) -> float:
    """Varianza semplice (divisa per n) / varianza di lungo periodo (`varianza_lunga`): le settimane efficaci sono le settimane per
    il rapporto e il t robusto e' il t per la radice del rapporto (con 0 ritardi il rapporto e' 1). Sotto 1 quando le settimane sono
    legate a quelle prima (G1: correlazione 0,19 con la settimana prima; audit del 26 novembre, esame-2)."""
    v = np.asarray(pd.Series(x, dtype=float).dropna(), dtype=float)
    lunga = varianza_lunga(v, ritardi)
    return float(v.var() / lunga) if lunga > 0 and v.var() > 0 else 1.0


def _anni(x: pd.Series):
    x = x.dropna()
    return x, pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year


def per_anno(x: pd.Series) -> dict:
    """Ogni anno solare (l'anno del lunedi' della settimana): la media delle settimane per 52, come `terza.esame` (stesso segno della
    somma; gli anni parziali compresi, qualunque sia la loro lunghezza)."""
    x, anni = _anni(x)
    return {int(a): float(v * 52) for a, v in x.groupby(anni).mean().items()}


def per_anno_composto(x: pd.Series) -> dict:
    """Ogni anno solare sul conto composto (prodotto di 1 piu' il rendimento delle settimane, meno 1). NON ufficiale: si mostra accanto
    (audit del 26 novembre, esame-9: un anno con la somma positiva puo' essere una perdita sul conto)."""
    x, anni = _anni(x)
    return {int(a): float(v) for a, v in ((1 + x).groupby(anni).prod() - 1).items()}


def verdetto(annuo: float, anni: dict, t: float, probabilita: float, quale_t: str = "t") -> str:
    """Il verdetto dell'esame: «PROMETTENTE» se il netto e' positivo, ogni anno e' positivo, il t e' da 3 e la probabilita' che non sia
    fortuna e' da 0,80; altrimenti «NON PROMETTENTE» con i motivi (come `programma7.centosesta.esito_regole`). ``quale_t`` e' il nome
    del t nei motivi («t robusto» per l'esame in vigore dal 27 novembre 2026 su una candidata con la serie)."""
    m = []
    if not annuo > 0:
        m.append("netto non positivo")
    neg = [a for a, v in sorted(anni.items()) if not v > 0]
    if not anni:
        m.append("anni non misurati")
    elif neg:
        m.append("anni non positivi " + ",".join(map(str, neg)))
    if not t >= SOGLIA_T:
        m.append(f"{quale_t} {t:.2f} sotto 3")
    if not probabilita >= SOGLIA_PROBABILITA:
        m.append(f"probabilita' che non sia fortuna {probabilita:.2f} sotto 0,80")
    return "PROMETTENTE" if not m else "NON PROMETTENTE: " + "; ".join(m)


def _senza(gr: list, serie: dict, via) -> list:
    """Le famiglie con le serie ``via`` tolte dalla loro media; una famiglia che resta vuota non entra in V (in N resta: la prova e'
    stata fatta)."""
    via, out = set(via), []
    for g in gr:
        resto = [m for m in g["membri"] if m not in via]
        if len(resto) == len(g["membri"]):
            out.append(g)
        elif resto:
            media = pd.concat([serie[m] for m in resto], axis=1).mean(axis=1)
            out.append({"membri": resto, "sharpe": sharpe(media), "settimane": int(media.notna().sum())})
    return out


REGOLA_IN_VIGORE = ("29 dicembre 2026 (decisione del proprietario: «voto minimo resta lo stesso»): ogni strategia si giudica solo sulla sua serie, senza "
                    "contare le altre prove; netto positivo, ogni anno positivo, t robusto da 3 (Newey e West, 4 settimane di ritardo), probabilita' che "
                    "non sia fortuna da 0,80 sulle settimane efficaci")


def probabilita_da_sola(sr_annuo: float, n: int, asim: float, curt: float, periodi: int = 52) -> float:
    """La probabilita' che lo Sharpe vero sia sopra zero, guardando **solo la serie della strategia** (Bailey e Lopez de Prado 2012; e' lo Sharpe
    corretto di `terza` con la soglia della fortuna a zero). Dal 29 dicembre 2026 il voto minimo non dipende da quante altre prove sono state fatte."""
    from scipy import stats
    sr = sr_annuo / math.sqrt(periodi)
    den = math.sqrt(max(1e-12, 1 - asim * sr + (curt - 1) / 4 * sr * sr))
    return float(stats.norm.cdf(sr * math.sqrt(n - 1) / den))


SETTIMANE_EFFICACI = f"efficaci (Newey e West, {RITARDI} settimane di ritardo)"
SETTIMANE_SEMPLICI = ("semplici: la candidata non ha una serie nel mazzo, quindi niente t robusto (t e probabilita' sulle settimane "
                      "semplici)")


def _robusto(x, settimane: float, sharpe_: float, ritardi: int) -> dict:
    """Le settimane efficaci (le ``settimane`` per `rapporto_robusto` della serie ``x``, almeno 3) e il t robusto."""
    r = rapporto_robusto(x, ritardi)
    return {"ritardi": ritardi, "rapporto": r, "settimane_efficaci": max(3, int(round(settimane * r))),
            "t": sharpe_ * math.sqrt(settimane * r / 52)}


def esame(nuove: dict | None = None, candidate=None, taglio: float = TAGLIO, base: tuple | None = None) -> dict:
    """**L'esame in vigore** in una funzione sola, con accanto i numeri NON ufficiali (ASTICELLA.md, sezioni 6, 7 e 8).

    **In vigore dal 29 dicembre 2026** (il proprietario: «voto minimo resta lo stesso»; regola di pietra, `research/VAULT.md`): «PROMETTENTE» se il
    netto e' positivo, ogni anno solare e' positivo, il t robusto e' da 3 e la `probabilita_da_sola` e' da 0,80. **Le altre prove non contano**: il
    mazzo serve solo ai numeri accanto. La regola di prima sta in ``regola_fino_al_29_dicembre``, non ufficiale; il resto di questo testo la descrive.

    In vigore dal 27 novembre al 29 dicembre 2026 (decisione del proprietario, `docs/decisioni_del_proprietario.md`; prima le decisioni del 9, 11 e 23
    novembre): «PROMETTENTE» se il netto e' positivo, ogni anno solare e' positivo (`per_anno`), il **t robusto** di Newey e West
    (``RITARDI`` settimane: Sharpe per la radice di settimane efficaci/52) e' da 3 e la **probabilita' che non sia fortuna**
    (`terza.sharpe_corretto` sulle **settimane efficaci**, N = famiglie del mazzo di oggi, V **simmetrica**: senza le famiglie con il
    t sotto -3 e sopra +3, e senza le serie ``BOCCIATE_DAL_REVISORE``) e' da 0,80. Settimane efficaci = settimane per
    `rapporto_robusto` della serie della candidata. Una candidata **senza serie** nel mazzo (niente t robusto) si giudica sulle
    settimane semplici, con la stessa V e lo stesso N, e il risultato lo dice (``settimane_usate``). Una strategia gia' scelta (G1:
    prova 57, 0,945 con la regola di allora) si giudica con lo sconto una volta sola, quando e' stata scelta (23 novembre): il numero
    sul mazzo di oggi per lei e' solo un confronto.

    Accanto, NON ufficiali (non decidono niente):
    * ``regola_fino_al_27_novembre``: V senza le sole famiglie con il t sotto -3, t e probabilita' sulle settimane semplici (la stessa
      probabilita' di `corretto_famiglie`), con il suo esito;
    * ``a_senza_incasso_fisso``: la regola in vigore con le famiglie rifatte senza le serie a incasso quasi fisso (``INCASSO_FISSO``,
      backlog P34, 15 novembre);
    * ``controllo_13_ritardi``: la regola in vigore con ``RITARDI_CONTROLLO`` settimane di ritardo;
    * ogni anno sul conto composto (`per_anno_composto`), solo da mostrare.

    ``nuove``: {nome: serie settimanale netta} da aggiungere al mazzo (la prova appena calcolata; a parita' di nome sostituiscono).
    ``candidate``: i nomi da giudicare (misure dalla loro serie nel mazzo con `terza.numeri_settimana`, anni con `per_anno`) oppure
    {nome: misure} con "sharpe", "settimane", "asimmetria", "curtosi" e, se ci sono, "annuo" e "per_anno" (dall'esame della prova);
    la serie con quel nome nel mazzo (o con il nome in "serie", se le misure sono di un'altra misura della stessa strategia) serve
    per il t robusto, gli anni che mancano e gli anni composti. Senza ``candidate``: i nomi di ``nuove``.
    ``base``: (serie, soli) di `mazzo` gia' costruito, per non rileggerlo (le ``nuove`` si aggiungono sopra).
    Le correlazioni si calcolano una volta sola: il tempo e' circa quello di `gruppi`."""
    if base is None:
        serie, soli = mazzo(nuove)
    else:
        serie, soli = dict(base[0]), list(base[1])
        serie.update({n: periodo(s) for n, s in (nuove or {}).items()})
    if candidate is None:
        candidate = list(nuove or {})
    if not isinstance(candidate, dict):
        candidate = {n: None for n in candidate}
    nomi, R = correlazioni(serie)
    gr = gruppi(serie, taglio, (nomi, R))
    N = len(per_v(gr, soli, False))
    gr_b = _senza(gr, serie, BOCCIATE_DAL_REVISORE)
    sr_v = per_v(gr_b, soli, True, simmetrica=True)                                                  # V in vigore
    sr_v_prima = per_v(gr, soli, True)                                                               # V fino al 27 novembre
    k = [i for i, n in enumerate(nomi) if _numero_prova(n) not in INCASSO_FISSO]                      # (a)
    nomi_a = [nomi[i] for i in k]
    gr_a = gruppi({n: serie[n] for n in nomi_a}, taglio, (nomi_a, R[np.ix_(k, k)]))
    N_a = len(per_v(gr_a, soli, False))
    sr_v_a = per_v(_senza(gr_a, serie, BOCCIATE_DAL_REVISORE), soli, True, simmetrica=True)

    def mazzo_di(n_, v_):
        return {"famiglie": n_, "in_v": len(v_), "deviazione_v": float(np.std(v_, ddof=1)), "v": [float(x) for x in v_]}

    def tv(g):
        return g["sharpe"] * math.sqrt(g["settimane"] / 52)

    out = {"in_vigore": {"regola": REGOLA_IN_VIGORE, "serie": len(serie), "senza_serie": len(soli), "taglio": taglio, "ritardi": RITARDI,
                         "bocciate": [n for n in BOCCIATE_DAL_REVISORE if n in serie], **mazzo_di(N, sr_v),
                         "fuori_da_v_vincenti": [g["membri"] for g in gr_b if tv(g) > -T_PERDENTI]},
           "non_ufficiali": {"regola_fino_al_27_novembre": mazzo_di(N, sr_v_prima),
                             "a_senza_incasso_fisso": {"tolte": [n for n in nomi if n not in set(nomi_a)], "serie": len(nomi_a),
                                                       **mazzo_di(N_a, sr_v_a)}},
           "gruppi": gr, "candidate": {}}
    for nome, date in candidate.items():
        chi = (date or {}).get("serie", nome)                       # la serie del mazzo della candidata (di norma, il suo nome)
        x = serie[chi].dropna() if chi in serie else None
        x = x if x is not None and len(x) > 2 else None
        mis = {**(te.numeri_settimana(x) if x is not None else {}), **{k_: v_ for k_, v_ in (date or {}).items() if k_ != "serie"}}
        sh, w, asim, curt = (float(mis[c]) for c in ("sharpe", "settimane", "asimmetria", "curtosi"))
        annuo = float(mis["annuo"])
        anni = mis.get("per_anno")
        anni = {int(a): float(v) for a, v in anni.items()} if isinstance(anni, dict) else (per_anno(x) if x is not None else {})
        ogni_anno = bool(anni) and all(v > 0 for v in anni.values())
        resto = annuo > 0 and ogni_anno                                     # le condizioni che i numeri accanto non cambiano
        t_semplice = sh * math.sqrt(w / 52)
        if x is not None:
            rob = _robusto(x, w, sh, RITARDI)
            w_uso, t_uso, quale_t, usate = rob["settimane_efficaci"], rob["t"], "t robusto", SETTIMANE_EFFICACI
        else:
            rob = {"ritardi": None, "rapporto": 1.0, "settimane_efficaci": w, "t": t_semplice}
            w_uso, t_uso, quale_t, usate = w, t_semplice, "t", SETTIMANE_SEMPLICI
        p = probabilita_da_sola(sh, w_uso, asim, curt)
        p_nov = te.sharpe_corretto(sh, w_uso, asim, curt, sr_v, 52, n_prove=N)
        p_prima = te.sharpe_corretto(sh, w, asim, curt, sr_v_prima, 52, n_prove=N)
        p_a = te.sharpe_corretto(sh, w_uso, asim, curt, sr_v_a, 52, n_prove=N_a)
        esito_prima = verdetto(annuo, anni, t_semplice, p_prima)
        esito_nov = verdetto(annuo, anni, t_uso, p_nov, quale_t)
        c = {"regola_fino_al_29_dicembre": {"probabilita": p_nov, "t": t_uso, "settimane": w_uso, "esito": esito_nov, "passerebbe": esito_nov == "PROMETTENTE"},
             "regola_fino_al_27_novembre": {"probabilita": p_prima, "t": t_semplice, "settimane": w, "esito": esito_prima,
                                            "passerebbe": esito_prima == "PROMETTENTE"},
             "a_senza_incasso_fisso": {"probabilita": p_a, "t": t_uso,
                                       "passerebbe": bool(resto and t_uso >= SOGLIA_T and p_a >= SOGLIA_PROBABILITA)},
             "controllo_13_ritardi": None}
        if x is not None:
            b13 = _robusto(x, w, sh, RITARDI_CONTROLLO)
            b13["probabilita"] = te.sharpe_corretto(sh, b13["settimane_efficaci"], asim, curt, sr_v, 52, n_prove=N)
            b13["passerebbe"] = bool(resto and b13["t"] >= SOGLIA_T and b13["probabilita"] >= SOGLIA_PROBABILITA)
            c["controllo_13_ritardi"] = b13
            comp = per_anno_composto(x)
            c["per_anno_composto"], c["ogni_anno_positivo_composto"] = comp, all(v > 0 for v in comp.values())
        out["candidate"][nome] = {
            "misure": {"sharpe": sh, "settimane": w, "asimmetria": asim, "curtosi": curt, "annuo": annuo},
            "serie": chi if x is not None else None,
            "gruppo": next((g["membri"] for g in gr if chi in g["membri"]), [chi]),
            "in_vigore": {"probabilita": p, "t": t_uso, "settimane_efficaci": w_uso, "settimane_usate": usate,
                          "rapporto": rob["rapporto"], "ritardi": rob["ritardi"], "t_semplice": t_semplice,
                          "altre_prove": "non contano (29 dicembre 2026)", "per_anno": anni, "ogni_anno_positivo": ogni_anno,
                          "esito": verdetto(annuo, anni, t_uso, p, quale_t)},
            "non_ufficiali": c}
    return out


def sharpe_minimo(settimane: float, v: list, n_prove: int, probabilita: float = SOGLIA_PROBABILITA, rapporto: float = 1.0) -> float:
    """Lo Sharpe che serve, con rendimenti normali (asimmetria 0, curtosi 3), per arrivare a ``probabilita`` su ``settimane`` con
    la dispersione ``v`` e N = ``n_prove`` (audit del 26 novembre, punti ciechi 1).

    Con l'esame in vigore dal 27 novembre 2026: ``v`` = la V in vigore (``esame(...)["in_vigore"]["v"]``) e ``rapporto`` = il
    `rapporto_robusto` della serie: la probabilita' si calcola sulle settimane efficaci (le ``settimane`` per ``rapporto``, arrotondate
    e almeno 3, come in `esame`). Per una serie senza settimane legate il rapporto e' 1 e le settimane efficaci sono le settimane.
    Accanto vale anche il t (robusto) da 3: Sharpe almeno 3 per la radice di 52/(settimane per ``rapporto``)."""
    w = settimane if rapporto == 1.0 else max(3, int(round(settimane * rapporto)))
    lo, hi = -5.0, 20.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if te.sharpe_corretto(mid, w, 0.0, 3.0, v, 52, n_prove=n_prove) < probabilita:
            lo = mid
        else:
            hi = mid
    return hi


def _eventi_mancanti(p7: Path) -> dict:
    """Le prove a eventi dalla 75 alla 146 che mancavano (12 novembre, backlog P34), con il portafoglio della prova 41 come le altre
    a eventi: entrata e uscita all'ora (quando il file da' solo il giorno, la mezzanotte del giorno), solo le operazioni con ``r``.
    Ogni serie porta in ``attrs["eventi"]`` quante operazioni ha usato (il test le confronta con il registro)."""
    def gg(x: pd.Series) -> np.ndarray:
        return x.map(lambda s: sc.giorno(*map(int, str(s)[:10].split("-")))).to_numpy().astype(np.int64)

    def port(d: pd.DataFrame, ora, uscita, simbolo="BTCUSDT", r="r") -> pd.Series:
        ev = pd.DataFrame({"simbolo": d[simbolo].to_numpy() if simbolo in d else simbolo,
                           "ora": np.asarray(ora, dtype=np.int64), "uscita_h": np.asarray(uscita, dtype=np.int64), "r": d[r].to_numpy()})
        ev = ev[np.isfinite(ev["r"])]
        s = qu.portafoglio(ev)["netto"]
        s.attrs["eventi"] = int(len(ev))
        return s

    def leggi(f: str) -> pd.DataFrame | None:
        return pd.read_csv(p7 / f) if (p7 / f).exists() else None

    def minuti(d):                                                    # entrata_min / uscita_min (minuti dal 1970)
        return d["entrata_min"].to_numpy() // 60, -(-d["uscita_min"].to_numpy() // 60)

    def ore(d):                                                       # dal giorno della colonna data per le ore della colonna ore
        o = gg(d["data"]) * 24
        return o, o + d["ore"].to_numpy()

    def giorni(d):                                                    # come G4: dal giorno per i giorni della colonna giorni
        o = gg(d["data"]) * 24
        return o, o + np.round(d["giorni"].to_numpy() * 24).astype(np.int64)

    out = {}
    for n, f in (("75 G16", "risultati_diciottesima/eventi_G16.csv"), ("76 G17", "risultati_diciannovesima/eventi_G17.csv"),
                 ("78 G19", "risultati_ventunesima/eventi_G19.csv")):
        d = leggi(f)
        if d is not None:
            out[n] = port(d, *minuti(d), simbolo="simbolo")
    for n, f in (("81 P9C", "../programma9/risultati_seconda/eventi_P9C.csv"),          # 81 e 82: solo con i long affollati,
                 ("82 P9C lunga", "../programma9/risultati_terza/eventi_P9C_lunga.csv")):  # come le regole (seconda.py:93-94,
        d = leggi(f)                                                                     # terza.py:31-32; SOGLIA_8H 0,0001)
        if d is not None:
            d = d[d["funding_8h"].notna() & (d["funding_8h"] >= 0.0001)].reset_index(drop=True)
            out[n] = port(d, *minuti(d), simbolo="simbolo")
    parti = [leggi(f"risultati_quarantaduesima/eventi_G26_{p}.csv") for p in ("2021-2022", "2023-2024", "2025-2026")]
    if all(p is not None for p in parti):
        d = pd.concat(parti, ignore_index=True)
        out["104 G26"] = port(d, *minuti(d), simbolo="simbolo")
    for n, f in (("105 CB", "risultati_quarantatreesima/eventi_CB.csv"),
                 ("107 G13C", "risultati_quarantacinquesima/eventi_G13C.csv"), ("126 GT", "risultati_sessantaquattresima/eventi_GT.csv"),
                 ("140 QH", "risultati_settantottesima/eventi_QH.csv"), ("146 AT", "risultati_ottantaquattresima/eventi_AT.csv")):
        d = leggi(f)
        if d is not None:
            out[n] = port(d, *ore(d), simbolo="simbolo")
    d = leggi("risultati_settantaduesima/picchi_PM.csv")                          # 134: solo i picchi con la bandiera
    if d is not None:
        d = d[d["bandiera"].astype(bool)].reset_index(drop=True)
        out["134 PM"] = port(d, *ore(d), simbolo="simbolo")
    d = leggi("../programma9/risultati_quarta/eventi_N3B_funding.csv")             # 83: solo con i long affollati (SOGLIA_8H)
    if d is not None:
        d = d[d["funding_8h"] >= 0.0001].reset_index(drop=True)
        out["83 P9D"] = port(d, *giorni(d), simbolo="simbolo")
    d = leggi("risultati_ventottesima/eventi_N3V.csv")                             # 90: il gruppo A, «davvero nuove»
    if d is not None:
        d = d[d["gruppo"] == "A davvero nuove"].reset_index(drop=True)
        out["90 N3V"] = port(d, *giorni(d), simbolo="simbolo")
    d = leggi("risultati_ventinovesima/eventi_N3B2.csv")
    if d is not None:
        out["91 N3B2"] = port(d, *giorni(d), simbolo="simbolo")
    d, d32 = leggi("risultati_cinquantunesima/eventi_N3G.csv"), QUI / "risultati_trentaduesima" / "eventi_N3B.csv"
    if d is not None and d32.exists():                                           # 113: le monete gratis, durate dalla prova 32
        d = d[d["gratis"].astype(bool)].merge(pd.read_csv(d32)[["data", "simbolo", "giorni"]], on=["data", "simbolo"], how="left")
        out["113 N3G"] = port(d, *giorni(d), simbolo="simbolo")
    d = leggi("risultati_duecentodiciassettesima/eventi_A.csv")                     # 217: la moneta contro il Bitcoin per 72 ore
    if d is not None:                                                              # dall'ora piena dopo l'annuncio (13 dicembre)
        d = d[d["netto"].notna()].reset_index(drop=True)
        out["217 A"] = port(d, d["h_in"].to_numpy(), d["h_in"].to_numpy() + 72, simbolo="simbolo", r="netto")
    d = leggi("risultati_settantanovesima/eventi_FS.csv")                          # 141: 7 giorni (l'uscita a -30% non ha l'ora)
    if d is not None:
        o = gg(d["data"]) * 24
        out["141 FS"] = port(d, o, o + 7 * 24, simbolo="simbolo")
    for n, f in (("96 G22", "risultati_trentaquattresima/eventi_G22.csv"), ("98 G23", "risultati_trentaseiesima/eventi_G23.csv")):
        d = leggi(f)                                                              # dall'ora dopo il comunicato, per 6 ore
        if d is not None:
            o = gg(d["data"]) * 24 + d["ora_utc"].to_numpy() + 1
            out[n] = port(d, o, o + 6)
    d = leggi("risultati_trentasettesima/operazioni_G24.csv")                      # 99: dalle 02:00 UTC del giorno, per 24 ore
    if d is not None:
        o = gg(d["giorno"]) * 24 + 2
        out["99 G24"] = port(d, o, o + 24)
    d = leggi("risultati_quarantunesima/eventi_LV.csv")                            # 103: solo i tagli della leva
    if d is not None:
        d = d[d["tipo"] == "taglio"].reset_index(drop=True)
        out["103 LV"] = port(d, d["h0"], d["h1"], simbolo="simbolo")
    d = leggi("risultati_cinquantatreesima/eventi_BL.csv")                         # 115: BNB contro Bitcoin, 24 ore
    if d is not None:
        o = d["entrata_min"].to_numpy() // 60
        out["115 BL"] = port(d, o, o + 24, simbolo="BNBUSDT")
    for n, f, k in (("128 BP", "risultati_sessantaseiesima/eventi_BP.csv", 4), ("130 TE", "risultati_sessantottesima/eventi_TE.csv", 24)):
        d = leggi(f)                                                              # dall'ora dopo il segnale, per k ore
        if d is not None:
            o = d["ora"].to_numpy() + 1
            out[n] = port(d, o, o + k, simbolo="simbolo")
    d = leggi("risultati_sessantasettesima/eventi_IM.csv")                         # 129: dall'ultimo giorno del mese, 4 giorni
    if d is not None:
        o = gg(d["data"]) * 24
        out["129 IM"] = port(d, o, o + 4 * 24)
    d = leggi("risultati_settantunesima/operazioni_primo.csv.gz")                  # 133: ogni 4 ore sui 6 perpetui
    if d is not None:
        out["133 QO"] = port(d, d["ora"], d["ora"] + 4, simbolo="moneta", r="netto")
    d = leggi("risultati_settantaquattresima/eventi_tondi.csv.gz")                 # 136: 60 minuti dal passaggio
    if d is not None:
        out["136 NT"] = port(d, d["minuto"].to_numpy() // 60, -(-(d["minuto"].to_numpy() + 61) // 60), simbolo="moneta")
    return out


def aggiunta_23(log=print) -> dict:
    """ASTICELLA.md, sezione 5: le candidate gia' viste e C3 con il calcolo della sezione 3 e con l'aggiunta, prove fino alla 55."""
    e25 = json.loads((QUI / "risultati_venticinquesima" / "esame.json").read_text())
    e28 = json.loads((QUI / "risultati_ventottesima" / "esame.json").read_text())
    esami = {"24 F5": json.loads((QUI / "risultati_ventiquattresima" / "esame.json").read_text())["intero"],
             "25 F5+M7": e25["F5 + M7"]["intero"], "28 K2": e28["K2"]["intero"], "28 F5+M7+K2": e28["F5 + M7 + K2"]["intero"],
             "42 F6": json.loads((QUI / "risultati_quarantaduesima" / "esame.json").read_text())["intero"],
             "55 C3": json.loads((QUI / "risultati_cinquantacinquesima" / "esame.json").read_text())["intero"]}
    r = corretto_rivisto(serie_nuove(), esami)
    gr = gruppi({**{n: periodo(s) for n, s, _ in le_prove() if s is not None}, **{n: periodo(s) for n, s in serie_nuove().items()}}, TAGLIO)
    fuori = [{"membri": g["membri"], "sharpe": round(g["sharpe"], 2), "t": round(g["sharpe"] * math.sqrt(g["settimane"] / 52), 1)}
             for g in gr if g["sharpe"] * math.sqrt(g["settimane"] / 52) < T_PERDENTI]
    soli_fuori = [round(sr, 2) for _, s, sr in le_prove() if s is None and sr * math.sqrt(SETTIMANE_PROGRAMMA / 52) < T_PERDENTI]
    r["fuori_da_v"], r["soli_fuori_da_v"] = fuori, soli_fuori
    RIS.mkdir(exist_ok=True)
    (RIS / "aggiunta_23.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    righe = ["# Programma 6 — l'asticella con l'aggiunta del 23 ottobre: i risultati", "",
             "Regola in `ASTICELLA.md`, sezione 5 (scritta prima di questo calcolo). Prove fino alla 55.", "",
             f"* Gruppi (N): **{r['gruppi']}**; deviazione degli Sharpe dei gruppi come nella sezione 3: {r['deviazione']:.2f}; "
             f"con l'aggiunta ({r['in_v_con_aggiunta']} gruppi in V): **{r['deviazione_con_aggiunta']:.2f}**.",
             f"* Fuori da V (t dello Sharpe sotto −3): " + "; ".join(f"{', '.join(g['membri'])} (Sharpe {g['sharpe']:+.2f}, t {g['t']:+.1f})"
                                                                  for g in fuori)
             + (f"; prove senza serie: {len(soli_fuori)} (Sharpe {', '.join(f'{x:+.2f}' for x in soli_fuori)})" if soli_fuori else "") + ".", "",
             "| Candidata | Sharpe | t dello Sharpe | Corretto (sezione 3) | Corretto con l'aggiunta |", "|---|---|---|---|---|"]
    for n, c in r["candidate"].items():
        righe.append(f"| {n} | {esami[n]['sharpe']:.2f} | {c['t']:.2f} | {c['corretto']:.2f} | **{c['corretto_con_aggiunta']:.2f}** |")
    righe += ["", "Tutte queste candidate sono state viste prima della regola: per la riserva della sezione 5 nessuna diventa «validata sul "
              "passato» per questo calcolo, qualunque sia il numero."]
    testo = "\n".join(righe) + "\n"
    (QUI / "RISULTATI_ASTICELLA_23.md").write_text(testo, encoding="utf-8")
    log(testo)
    return r


def esegui(log=print) -> dict:
    prove = le_prove()
    assert len(prove) == 107, len(prove)
    serie = {n: periodo(s) for n, s, _ in prove if s is not None}
    soli = [(n, sr) for n, s, sr in prove if s is None]
    vecchi = conto_di_prima()
    assert len(vecchi) == 107, len(vecchi)
    candidate = {"F5": "24 F5", "M7": "25 M7", "K2": "28 K2", "F5 + M7": "25 F5+M7", "F5 + M7 + K2": "28 F5+M7+K2",
                 "M7 + M8": "31 M7+M8", "F6": "42 F6", "R1": "48 R1"}
    esami = {"F5": json.loads((QUI / "risultati_ventiquattresima" / "esame.json").read_text())}
    e25 = json.loads((QUI / "risultati_venticinquesima" / "esame.json").read_text())
    e28 = json.loads((QUI / "risultati_ventottesima" / "esame.json").read_text())
    esami.update({"M7": e25["M7"], "F5 + M7": e25["F5 + M7"], "K2": e28["K2"], "F5 + M7 + K2": e28["F5 + M7 + K2"],
                  "M7 + M8": json.loads((QUI / "risultati_trentunesima" / "esame.json").read_text()),
                  "F6": json.loads((QUI / "risultati_quarantaduesima" / "esame.json").read_text()),
                  "R1": json.loads((QUI / "risultati_quarantottesima" / "esame.json").read_text())})
    out = {"prove": len(prove), "con_serie": len(serie), "da_sole": len(soli), "tagli": {}}
    for taglio in (TAGLIO,) + ALTRI_TAGLI:
        gr = gruppi(serie, taglio)
        sr_gruppi = [g["sharpe"] for g in gr] + [sr for _, sr in soli]
        riga = {"gruppi": len(sr_gruppi), "deviazione_sharpe_gruppi": float(np.std(sr_gruppi, ddof=1)), "candidate": {}}
        if taglio == TAGLIO:
            riga["composizione"] = [{"membri": g["membri"], "sharpe": round(g["sharpe"], 3)} for g in gr]
        for nome, e in esami.items():
            i = e["intero"]
            riga["candidate"][nome] = {
                "sharpe": i["sharpe"], "settimane": i["settimane"],
                "corretto_prima": te.sharpe_corretto(i["sharpe"], i["settimane"], i["asimmetria"], i["curtosi"], vecchi, 52),
                "corretto_rivisto": te.sharpe_corretto(i["sharpe"], i["settimane"], i["asimmetria"], i["curtosi"], sr_gruppi, 52),
                "t": i["sharpe"] * math.sqrt(i["settimane"] / 52)}
        out["tagli"][str(taglio)] = riga
    out["deviazione_sharpe_prove"] = float(np.std(vecchi, ddof=1))
    RIS.mkdir(exist_ok=True)
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = out["tagli"][str(TAGLIO)]
    righe = ["# Programma 6 — l'asticella rivista: i risultati", "",
             "Procedura in `ASTICELLA.md` (scritta prima del ricalcolo).", "",
             f"* Prove nel conto: {len(prove)}; con la serie dei rendimenti {len(serie)}, contate da sole {len(soli)} (prove 1 e 2B).",
             f"* Gruppi di prove simili (correlazione media almeno {TAGLIO}): **{t0['gruppi']}**; deviazione degli Sharpe dei gruppi "
             f"{t0['deviazione_sharpe_gruppi']:.2f} (delle prove una per una {out['deviazione_sharpe_prove']:.2f}).",
             f"* Agli altri tagli: " + "; ".join(f"{k}: {v['gruppi']} gruppi, deviazione {v['deviazione_sharpe_gruppi']:.2f}"
                                               for k, v in out["tagli"].items() if k != str(TAGLIO)) + ".", "",
             "| Candidata | Sharpe | Settimane | t dello Sharpe (soglia 3,0) | Corretto, calcolo di prima | Corretto rivisto (taglio 0,5) | "
             "taglio 0,3 | taglio 0,7 |", "|---|---|---|---|---|---|---|---|"]
    for nome in esami:
        c = t0["candidate"][nome]
        righe.append(f"| {nome} | {c['sharpe']:.2f} | {c['settimane']} | {c['t']:.2f} | {c['corretto_prima']:.2f} | "
                     f"**{c['corretto_rivisto']:.2f}** | {out['tagli']['0.3']['candidate'][nome]['corretto_rivisto']:.2f} | "
                     f"{out['tagli']['0.7']['candidate'][nome]['corretto_rivisto']:.2f} |")
    righe += ["", "**I gruppi (taglio 0,5)**:", ""]
    for g in sorted(t0["composizione"], key=lambda g: -len(g["membri"])):
        righe.append(f"* Sharpe {g['sharpe']:+.2f}: " + ", ".join(g["membri"]))
    testo = "\n".join(righe) + "\n"
    (QUI / "RISULTATI_ASTICELLA.md").write_text(testo, encoding="utf-8")
    log(testo)
    return out


if __name__ == "__main__":
    esegui(log=lambda x: print(x, flush=True))
