"""Programma 7, prova 309 (TRECENTONOVESIMA.md): i compagni di notizia. Dopo la scossa di una moneta, le monete citate con lei nelle
notizie si comprano (scossa in giu') o si vendono (scossa in su) per 4 settimane. Varianti A (neutra), B (solo comprate, con Bitcoin
venduto), C (solo vendute, con Bitcoin comprato). Solo periodo di sviluppo (fino al 31 dicembre 2024). Si giudica solo C.

Archivio (fuori da git): Hugging Face maryamfakhari/crypto-news-coindesk-2020-2025, revisione d7bbdb7360291a81328d121080102f86258139b9,
file coindesk-crypto-news-2020-2025.csv. Il percorso si passa con --archivio (quello della prova 138 se non dato); l'impronta si controlla
qui sotto. Nessun caso: nessun seme.

Uso: python3 -m research.programma7.trecentonovesima [--archivio FILE] [--registra]
     --registra scrive le righe in research/trials/, una volta sola.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import annunci as an
from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.src import vault
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentonovesima"
ARCHIVIO = QUI.parent / "data" / "notizie_coindesk" / "coindesk.csv"
IMPRONTA = "d17b24d672c6e343ce43e267c2ab5c37438edbb88004d8548e626ba28bd2339c"

N_UNIVERSO, GIORNI_VOLUME, STORIA = 100, 30, 90
FINESTRA_STD, MINIMO_STD, MOLTIPLICATORE, SOGLIA = 90, 60, 2.5, 0.10
FINESTRA_NOTIZIE, MIN_ARTICOLI, MAX_MONETE = 90, 2, 5
TENUTA, TETTO = 4, 0.10
CANCELLO_NOMI, CANCELLO_SETTIMANE = 5, 26
ANNI = (2021, 2022, 2023, 2024)
COPERTURA = ("BTCUSDT", "ETHUSDT")


def universo(pan: dict) -> np.ndarray:
    """Maschera giorni x monete: prime 100 per mediana del volume dei 30 giorni prima, 90 chiusure prima, prezzo ieri e oggi."""
    C, V = pan["close"], np.nan_to_num(pan["quote_volume"])
    ok = np.isfinite(C)
    visti = np.cumsum(ok, axis=0)
    U = np.zeros(C.shape, bool)
    for g in range(GIORNI_VOLUME, len(C)):
        med = np.median(V[g - GIORNI_VOLUME:g], axis=0)
        c = np.flatnonzero(ok[g] & ok[g - 1] & (visti[g - 1] >= STORIA) & (med > 0))
        U[g, c[np.argsort(-med[c], kind="stable")][:N_UNIVERSO]] = True
    return U


def scosse(pan: dict, U: np.ndarray) -> tuple:
    """Scarto del rendimento logaritmico dalla mediana dell'universo: almeno 2,5 deviazioni dei 90 giorni prima e almeno 0,10."""
    C = pan["close"]
    r = np.full(C.shape, np.nan)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        r[1:] = np.log(C[1:] / C[:-1])
        med = np.array([np.nanmedian(r[g][U[g]]) if U[g].any() else np.nan for g in range(len(C))])
    x = r - med[:, None]
    sd = pd.DataFrame(x).rolling(FINESTRA_STD, min_periods=MINIMO_STD).std().shift(1).to_numpy()
    with np.errstate(invalid="ignore"):
        grande = U & (np.abs(x) >= MOLTIPLICATORE * sd)
        return grande & (x >= SOGLIA), grande & (x <= -SOGLIA)


def colonne(pan: dict) -> dict:
    """Sigla (il perpetuo) -> colonne del pannello che hanno prezzi nel periodo (anche la parte prima di un rilancio)."""
    ha = np.isfinite(pan["close"]).any(axis=0)
    base = collections.defaultdict(list)
    for j, s in enumerate(pan["simboli"]):
        if ha[j]:
            base[sc.simbolo_base(s)[0]].append(j)
    return dict(base)


def notizie(pan: dict, base: dict, archivio: Path) -> tuple:
    """Per ogni sigla: i giorni (indice nel pannello, in ordine) degli articoli che la citano e le sigle di ciascuno."""
    h = hashlib.sha256(archivio.read_bytes()).hexdigest()
    if h != IMPRONTA:
        raise RuntimeError(f"archivio diverso da quello verificato: {h}")
    d = pd.read_csv(archivio, usecols=["published_on", "categories"])
    d["t"] = pd.to_datetime(d["published_on"])
    d = d[d["t"] < pd.Timestamp("2025-01-01")].sort_values("t", kind="stable")
    giorni = d["t"].to_numpy().astype("datetime64[D]").astype("int64") - int(pan["t0"])
    nomi, mappa = list(base), {}
    per_sigla = collections.defaultdict(list)
    conta = collections.Counter()
    for g, testo in zip(giorni, d["categories"].fillna("")):
        monete = set()
        for x in set(str(testo).split("|")):
            if x not in mappa:
                mappa[x] = an.perpetuo(x, nomi) if x.isupper() else ""
            if mappa[x]:
                monete.add(mappa[x])
        conta["articoli"] += 1
        if len(monete) > MAX_MONETE:
            conta["scartati"] += 1
            continue
        for b in monete:
            per_sigla[b].append((int(g), frozenset(monete)))
    conta["sigle"] = len({v for v in mappa.values() if v})
    idx = {b: (np.array([a[0] for a in v]), [a[1] for a in v]) for b, v in per_sigla.items()}
    return idx, dict(conta)


def gruppi(pan: dict, lun: np.ndarray, U, su, giu, base: dict, idx: dict) -> tuple:
    """Per ogni lunedi' d'ingresso: comprate e vendute (colonne con l'apertura quel giorno), dalle scosse dei 7 giorni prima."""
    ok = np.isfinite(pan["close"])
    sigla = {j: b for b, v in base.items() for j in v}
    out, eventi = [], []
    for L in lun:
        punti = collections.defaultdict(int)
        for g in range(L - 7, L):
            for i in np.flatnonzero(su[g] | giu[g]):
                b, segno = sigla[i], 1 if su[g, i] else -1
                insieme = collections.Counter()
                if b in idx:
                    gg, cc = idx[b]
                    for monete in cc[np.searchsorted(gg, g - FINESTRA_NOTIZIE):np.searchsorted(gg, g)]:
                        insieme.update(m for m in monete if m != b)
                compagne = []
                for m, n in insieme.items():
                    if n < MIN_ARTICOLI or m in COPERTURA:
                        continue
                    j = next((k for k in base[m] if ok[g, k]), None)
                    if j is not None and U[g, j] and not (su[g, j] or giu[g, j]):
                        compagne.append(j)
                eventi.append((int(g), segno, len(compagne)))
                for j in compagne:
                    punti[j] -= segno
        out.append((sorted(j for j, v in punti.items() if v > 0 and ok[L, j]), sorted(j for j, v in punti.items() if v < 0 and ok[L, j])))
    return out, eventi


def pesi(pan: dict, lun: np.ndarray, G: list, var: str) -> tuple:
    """I pesi del portafoglio ogni lunedi' (media dei 4 gruppi, netto per moneta, tetto 10%, poi la copertura in Bitcoin)."""
    ok = np.isfinite(pan["close"])
    S = ok.shape[1]
    W = np.zeros((len(lun), S))
    for k, (compra, vende) in enumerate(G):
        v = np.zeros(S)
        if var == "A" and not (compra and vende):
            continue
        if var in "AB" and compra:
            v[compra] = 0.5 / len(compra)
        if var in "AC" and vende:
            v[vende] = -0.5 / len(vende)
        for h in range(k, min(k + TENUTA, len(lun))):
            L = lun[h]
            viva = ok[L:L + 7].any(axis=0)          # un buco di pochi giorni non e' una moneta tolta dal listino
            W[h] += np.where(viva, v, 0.0) / TENUTA
    oltre = int((np.abs(W) > TETTO + 1e-12).sum())
    W = np.clip(W, -TETTO, TETTO)
    if var in "BC":
        btc = list(pan["simboli"]).index("BTCUSDT")
        assert not W[:, btc].any()
        W[:, btc] = -W.sum(axis=1)
    return W, oltre


def lati_btc(W, R, F, costo, netto, btc: int) -> dict:
    """Il netto annuo diviso fra le monete e il Bitcoin di copertura (stessa contabilita' di `terza.conto`)."""
    R0 = np.nan_to_num(R)
    der = np.vstack([np.zeros((1, W.shape[1])), W[:-1] * (1 + R0[:-1]) / (1 + netto[:-1, None])])
    lordo, spese, fund = W * R0, np.abs(W - der) * costo, W * F
    monete = np.arange(W.shape[1]) != btc
    out = {}
    for nome, m in (("monete", monete), ("bitcoin", ~monete)):
        n = (lordo - spese - fund)[:, m].sum(axis=1)
        out[nome] = {"netto": n, "lordo_annuo": float(lordo[:, m].sum(axis=1).mean() * 52),
                     "spese_annue": float(spese[:, m].sum(axis=1).mean() * 52),
                     "funding_annuo": float(fund[:, m].sum(axis=1).mean() * 52), "netto_annuo": float(n.mean() * 52)}
    assert np.allclose(out["monete"]["netto"] + out["bitcoin"]["netto"], netto)
    return out


def esegui(archivio: Path = ARCHIVIO, scrivi_registro: bool = False) -> dict:
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    tieni = ps["lunedi"] >= sc.giorno(2021, 1, 4)
    giorni_lun, R, F = ps["lunedi"][tieni], ps["R"][tieni], ps["F"][tieni]
    lun = giorni_lun - int(pan["t0"])
    anno = pd.to_datetime(giorni_lun * 86400, unit="s").year.to_numpy()
    U = universo(pan)
    su, giu = scosse(pan, U)
    base = colonne(pan)
    idx, conta = notizie(pan, base, archivio)
    G, eventi = gruppi(pan, lun, U, su, giu, base, idx)
    costo = sc.costi_moneta(pan["simboli"])
    btc = list(pan["simboli"]).index("BTCUSDT")
    RIS.mkdir(exist_ok=True)
    ev = pd.DataFrame(eventi, columns=["g", "segno", "compagne"])
    ev["anno"] = pd.to_datetime((ev["g"] + int(pan["t0"])) * 86400, unit="s").dt.year
    ev = ev[ev["anno"] >= 2021]
    nc = np.array([len(c) for c, _ in G])
    nv = np.array([len(v) for _, v in G])
    out = {"settimane": int(len(lun)), "da": sc.data(int(giorni_lun[0])), "a": sc.data(int(giorni_lun[-1])), "notizie": conta,
           "scosse": {f"{a}{'su' if s > 0 else 'giu'}": int(len(x)) for (a, s), x in ev.groupby(["anno", "segno"])},
           "compagne_per_scossa": {int(a): float(x["compagne"].mean()) for a, x in ev.groupby("anno")},
           "gruppi_5_e_5": {a: int(((nc >= 5) & (nv >= 5))[anno == a].sum()) for a in ANNI}, "varianti": {}}
    for var in "ABC":
        W, oltre = pesi(pan, lun, G, var)
        df = te.conto(W, R, F, costo)
        df.index = pd.Index(giorni_lun, name="lunedi")
        vault.controlla_serie(df, "settimane")
        df.to_csv(RIS / f"settimane_{var}.csv.gz")
        monete = np.ones(W.shape[1], bool)
        monete[btc] = var == "A"
        lunghe, corte = (W[:, monete] > 1e-12).sum(axis=1), (W[:, monete] < -1e-12).sum(axis=1)
        inv = (lunghe + corte) > 0
        richiesto = {"A": (lunghe >= 5) & (corte >= 5), "B": lunghe >= 5, "C": corte >= 5}[var]
        n = df["netto"]
        v = {**te.numeri_settimana(n), "composto_finale": float((1 + n).prod() - 1), "per_anno": ast.per_anno(n),
             "per_anno_composto": ast.per_anno_composto(n),
             "settimane_investite": {a: int(inv[anno == a].sum()) for a in ANNI},
             "settimane_con_5": {a: int(richiesto[anno == a].sum()) for a in ANNI},
             "settimane_tetto": int((np.abs(W[:, monete]) >= TETTO - 1e-12).any(axis=1).sum()), "celle_oltre_tetto": oltre,
             "lordo_medio": float(np.abs(W).sum(axis=1).mean()), "giro_settimanale": float(df["giro"].mean()),
             "giro_annuo": float(df["giro"].mean() * 52), "spese_annue": float(df["spese"].mean() * 52),
             "funding_annuo": float(df["funding"].mean() * 52), "lordo_annuo": float(df["lordo"].mean() * 52),
             "netto_annuo_costi_doppi": float(df["netto_doppio"].mean() * 52)}
        v["giudicabile"] = all(v["settimane_con_5"][a] >= CANCELLO_SETTIMANE for a in ANNI)
        parti = lati_btc(W, R, F, costo, n.to_numpy(), btc)
        for p in parti.values():
            serie = p.pop("netto")
            p["netto_per_anno"] = {a: float(serie[anno == a].mean() * 52) for a in ANNI}
        v["lati"] = parti
        if var == "C":
            meno = n.drop(n.nlargest(5).index)
            v["senza_5_migliori"] = {**te.numeri_settimana(meno), "composto_finale": float((1 + meno).prod() - 1),
                                     "per_anno": ast.per_anno(meno),
                                     "tolte": {sc.data(int(i)): float(x) for i, x in n.nlargest(5).items()}}
            e = ast.esame({"309_C": n}, ["309_C"])["candidate"]["309_C"]
            v["esame"] = e["in_vigore"]
            v["regola_fino_al_29_dicembre_non_ufficiale"] = e["non_ufficiali"]["regola_fino_al_29_dicembre"]
            v["controllo_13_ritardi_non_ufficiale"] = e["non_ufficiali"]["controllo_13_ritardi"]
        out["varianti"][var] = v
    (RIS / "numeri.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n")
    if scrivi_registro:
        for var, v in out["varianti"].items():
            par = {"universo": N_UNIVERSO, "soglia_std": MOLTIPLICATORE, "soglia_minima": SOGLIA, "finestra_notizie": FINESTRA_NOTIZIE,
                   "articoli_minimi": MIN_ARTICOLI, "max_monete": MAX_MONETE, "tenuta_settimane": TENUTA, "tetto": TETTO, "variante": var}
            mis = {k: v[k] for k in ("annuo", "sharpe", "discesa_max", "composto_finale", "per_anno", "giro_settimanale", "spese_annue",
                                     "funding_annuo")}
            esito = v["esame"]["esito"] if var == "C" else "NON GIUDICABILE: sotto il cancello delle 26 settimane"
            registra("trecentonovesima", var, par, "settimanale", int(sum(v["settimane_investite"].values())), mis, esito,
                     note="solo sviluppo 2021-2024; codice non ancora committato al momento del calcolo")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="Prova 309")
    p.add_argument("--archivio", type=Path, default=ARCHIVIO)
    p.add_argument("--registra", action="store_true")
    a = p.parse_args()
    o = esegui(a.archivio, a.registra)
    for var, v in o["varianti"].items():
        print(var, "annuo", round(v["annuo"], 4), "composto", round(v["composto_finale"], 4), "sharpe", round(v["sharpe"], 2),
              "discesa", round(v["discesa_max"], 4), "anni", {a_: round(x, 3) for a_, x in v["per_anno"].items()})
        print("  anni composti", {a_: round(x, 3) for a_, x in v["per_anno_composto"].items()}, "investite", v["settimane_investite"])
        print("  giro/sett", round(v["giro_settimanale"], 3), "spese", round(v["spese_annue"], 4), "funding", round(v["funding_annuo"], 4),
              "lordo medio", round(v["lordo_medio"], 2), "tetto sett", v["settimane_tetto"])
        for nome, q in v["lati"].items():
            print("  lato", nome, {k: (round(x, 4) if isinstance(x, float) else {a_: round(y, 3) for a_, y in x.items()}) for k, x in q.items()})
    c = o["varianti"]["C"]
    e = c["esame"]
    print("ESAME C", e["esito"], "| t", round(e["t"], 2), "t semplice", round(e["t_semplice"], 2), "prob", round(e["probabilita"], 3))
    s = c["senza_5_migliori"]
    print("C senza 5 migliori: annuo", round(s["annuo"], 4), "sharpe", round(s["sharpe"], 2), "composto", round(s["composto_finale"], 4),
          "anni", {a_: round(x, 3) for a_, x in s["per_anno"].items()})
    q = c["regola_fino_al_29_dicembre_non_ufficiale"]
    print("regola di prima (non ufficiale) prob", round(q["probabilita"], 3), q["passerebbe"], "| scosse", o["scosse"], o["notizie"],
          o["gruppi_5_e_5"])


if __name__ == "__main__":
    main()
