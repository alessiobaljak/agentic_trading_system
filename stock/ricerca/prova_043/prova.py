"""Prova 43: il decadimento dei fondi con leva, venduti allo scoperto in coppia (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_043.prova   (varianti.csv in sola aggiunta, risultati/risultati.json, RISULTATI_AUTO.md; a schermo meno di 20 righe)."""
from __future__ import annotations

import csv
import json
import math
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_043.scarica import COPPIE, scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
SEME = 0
N_PROVE = 8
SCALA = "giorni di borsa; ribilancio all'asta di chiusura dell'ultimo giorno di borsa del mese o del trimestre; serie giornaliera dal primo giorno comune"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]
COMM, SEC, PREST = 0.0005, 20.60e-6, 0.05
ANNI_CHIAVE = (2011, 2015, 2018, 2020, 2022)
VARIANTI = [{"nome": f"V{i}_{c}_{r}", "coppia": c, "ribilancio": r}
            for i, (c, r) in enumerate([(c, r) for c in COPPIE for r in ("mensile", "trimestrale")], 1)]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def giorni_ribilancio(idx: pd.DatetimeIndex, tipo: str) -> set:
    """Ultimo giorno di borsa del mese (o del trimestre di calendario) presente nell'indice."""
    s = pd.Series(idx, index=idx)
    chiave = [idx.year, idx.month] if tipo == "mensile" else [idx.year, (idx.month - 1) // 3]
    return set(s.groupby(chiave).max().values)


def simula(rA: pd.Series, rB: pd.Series | None, ribil: set, wA: float = 0.5, wB: float = 0.5, segno: int = -1, prestito: float = PREST,
           costi: bool = True) -> tuple[pd.Series, dict]:
    """Serie giornaliera del capitale E (E=1 al primo giorno comune). Posizione = segno * valore; valori in unità di capitale al ribilancio.
    Giorno t: guadagno = segno*(v_t - v_(t-1)); prestito (solo corto) = prestito * giorni di calendario/365 * valore del giorno prima.
    Ribilancio a fine giorno: valori obiettivo = w*E; costi = COMM sul valore scambiato + SEC sul valore venduto."""
    idx = rA.index
    E, vA, vB = 1.0, wA, wB
    out, n_rib, spesa, equity_ok = [], 0, 0.0, True
    def scambi(tA, tB):
        """(valore scambiato, valore venduto): corto = si vende quando la posizione sale; lungo = si vende quando scende."""
        dA, dB = tA - vA, tB - vB
        venduto = (max(0.0, dA) + max(0.0, dB)) if segno < 0 else (max(0.0, -dA) + max(0.0, -dB))
        return abs(dA) + abs(dB), venduto
    # primo giorno: ingresso (per il corto: due vendite; per il lungo: due acquisti, nessuna tassa)
    c0 = 0.0
    if costi:
        c0 = COMM * (wA + wB) + (SEC * (wA + wB) if segno < 0 else 0.0)
    E -= c0
    spesa += c0
    out.append(E / 1.0 - 1.0)
    prima = E
    vA, vB = wA * E, wB * E
    for t in range(1, len(idx)):
        giorni = (idx[t] - idx[t - 1]).days
        nA, nB = vA * (1 + rA.iloc[t]), (vB * (1 + rB.iloc[t]) if rB is not None else 0.0)
        pnl = segno * ((nA - vA) + (nB - vB))
        prest = prestito * giorni / 365.0 * (vA + vB) if segno < 0 else 0.0
        E_prima = E
        E = E_prima + pnl - prest
        if E <= 0:
            equity_ok = False
            out.append(-1.0)
            out += [0.0] * (len(idx) - t - 1)
            break
        vA, vB = nA, nB
        if idx[t] in ribil:
            tA, tB = wA * E, wB * E
            scam, venduto = scambi(tA, tB)
            c = (COMM * scam + SEC * venduto) if costi else 0.0
            E -= c
            spesa += c
            vA, vB = wA * E, wB * E
            n_rib += 1
        out.append(E / E_prima - 1.0)
    return pd.Series(out, index=idx), {"ribilanci": n_rib, "equity_ok": equity_ok, "costi_totali": spesa}


def mesi(x: pd.Series) -> pd.Series:
    return (1 + x).groupby([x.index.year, x.index.month]).prod() - 1


def composto_anno(x: pd.Series) -> dict:
    return {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}


def spy_ritorni() -> pd.Series:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    return d["Adj Close"].astype(float).pct_change()


def carica_coppia(nome: str) -> tuple[pd.Series, pd.Series]:
    a, b = COPPIE[nome]
    pa, pb = scarica(a)["AdjClose"].astype(float), scarica(b)["AdjClose"].astype(float)
    idx = pa.index.intersection(pb.index)
    spy_idx = spy_ritorni().index
    if len(spy_idx[(spy_idx >= idx[0]) & (spy_idx <= idx[-1])].difference(idx)):
        raise RuntimeError(f"{nome}: giorni mancanti rispetto allo SPY")
    ra, rb = pa.reindex(idx).pct_change(), pb.reindex(idx).pct_change()
    vault.controlla_serie(ra)
    return ra, rb


def misure(x: pd.Series, lordo: pd.Series, spyr: pd.Series, info: dict) -> dict:
    e = es.esame(x, spyr)
    m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
    ca = composto_anno(x)
    mm = mesi(x)
    s = spyr.reindex(x.index)
    anni_n = len(x) / es.GIORNI
    return {"giorni": m["giorni"], "inizio": str(x.index[0].date()), "sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "annuo_somma": m["annuo_somma"],
            "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"],
            "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "anni_non_positivi_media": e["esame"]["anni_non_positivi"],
            "anni_non_positivi_composto": [a for a, r in ca.items() if not r > 0], "anno_composto": ca,
            "mese_peggiore": float(mm.min()), "mese_peggiore_data": f"{mm.idxmin()[0]}-{mm.idxmin()[1]:02d}",
            "5_mesi_peggiori": {f"{k[0]}-{k[1]:02d}": float(v) for k, v in mm.nsmallest(5).items()},
            "sharpe_senza_costi": es.sharpe(lordo), "costo_bp_giorno": float((lordo - x).mean() * 1e4),
            "beta": float(np.cov(x, s)[0, 1] / np.var(s, ddof=1)), "correlazione_spy": float(np.corrcoef(x, s)[0, 1]),
            "sharpe_spy": cs["misure"]["sharpe"], "dd_spy": cs["misure"]["discesa_max"], "annuo_composto_spy": cs["misure"]["annuo_composto"],
            "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto": cs["sharpe_piu_alto"],
            "motivi_esame": e["esame"]["motivi"], "p_in_vigore_senza_sconto": iv["probabilita"],
            "ordini_anno": 2 * info["ribilanci"] / anni_n, "equity_ok": info["equity_ok"]}


def p_con(m: dict, sh: list, n: int) -> float:
    return conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh, n)


def esegui_una(v: dict, spyr: pd.Series, **kw) -> tuple[pd.Series, dict]:
    ra, rb = carica_coppia(v["coppia"])
    rib = giorni_ribilancio(ra.index, v["ribilancio"])
    x, info = simula(ra, rb, rib, **kw)
    # il costo in punti base per giorno: lordo senza costi di scambio ma con prestito (il prestito e' un costo): qui costo = costi di scambio e prestito
    lordo_pieno, _ = simula(ra, rb, rib, **{**kw, "costi": False, "prestito": 0.0})
    return x, misure(x, lordo_pieno, spyr, info)


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    spyr = spy_ritorni()
    serie, miss, falliti = {}, {}, []
    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 43, "variante": v["nome"], "parametri": json.dumps(v), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        try:
            x, m = esegui_una(v, spyr)
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, **m}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    sh = [m["sharpe"] for m in miss.values()]
    for nome, m in miss.items():
        base = {"ora_utc": ora(), "prova": 43, "variante": nome, "parametri": json.dumps(m["v"]), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        m["p_sconto"] = p_con(m, sh, N_PROVE) if len(sh) > 1 else float("nan")
        m["p_sconto_N100"] = p_con(m, sh, 100) if len(sh) > 1 else float("nan")
        cond = {"sconto N=8 >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "discesa non oltre -35%": m["discesa_max"] >= -0.35, "nessun mese sotto -25%": m["mese_peggiore"] >= -0.25,
                "netto positivo": m["annuo_composto"] > 0, "capitale sempre positivo": m["equity_ok"]}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        registra({**base, **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                  "note": ("promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c))
                  + f" | mese peggiore {m['mese_peggiore']*100:.1f}% ({m['mese_peggiore_data']}), ordini/anno {m['ordini_anno']:.1f}"})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    # conti accanto (fuori da varianti.csv e dal conto N)
    accanto = {}
    for v in VARIANTI:
        if v["nome"] not in miss:
            continue
        a = {}
        for lab, kw in (("prestito_3", {"prestito": 0.03}), ("prestito_10", {"prestito": 0.10}), ("lordo_0.5", {"wA": 0.25, "wB": 0.25}),
                        ("entrambi_lunghi", {"segno": 1})):
            try:
                a[lab] = esegui_una(v, spyr, **kw)[1]
            except Exception as ex:
                a[lab] = {"errore": str(ex)}
        for lab, (wa, wb) in (("solo_A_corto", (1.0, 0.0)), ("solo_B_corto", (0.0, 1.0))):
            try:
                a[lab] = esegui_una(v, spyr, wA=wa, wB=wb)[1]
            except Exception as ex:
                a[lab] = {"errore": str(ex)}
        accanto[v["nome"]] = a
    # il fondo assente (peso 0) non deve entrare nel conto: vedi simula (valore 0)
    tutti_anni = {n: {a: r for a, r in m["anno_composto"].items()} for n, m in miss.items()}
    spyc = composto_anno(spyr.dropna()[spyr.dropna().index <= vault.FINE_SVILUPPO])
    out = {"falliti": falliti, "varianti": miss, "accanto": accanto, "spy_anni": spyc,
           "dispersione_sharpe": float(np.std(sh, ddof=1)) if len(sh) > 1 else None,
           "soglia_sharpe": float(conto.soglia_sharpe(sh, N_PROVE)) if len(sh) > 1 else None}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def fmt(x, p=1):
    return "n.d." if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x*100:.{p}f}%"


def scrivi(o: dict) -> None:
    L = ["# Prova 43: risultati automatici (non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`. Fallite: {len(o['falliti'])}. Dispersione degli 8 Sharpe {o['dispersione_sharpe']:.3f}, Sharpe di confronto N=8 {o['soglia_sharpe']:.2f}.\n",
         "| variante | inizio | Sharpe | annuo comp. | discesa max | t robusto | p sconto N=8 | p batte SPY | Sharpe SPY | anni non pos. | mese peggiore | beta | ordini/anno | costo bp/giorno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['inizio']} | {m['sharpe']:.2f} | {fmt(m['annuo_composto'])} | {fmt(m['discesa_max'])} | {m['t_robusto']:.2f} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | "
                 f"{m['sharpe_spy']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} | {fmt(m['mese_peggiore'])} ({m['mese_peggiore_data']}) | {m['beta']:.2f} | "
                 f"{m['ordini_anno']:.1f} | {m['costo_bp_giorno']:.2f} | {'SI' if m['candidata'] else 'no'} |")
    L += ["", "## Condizioni mancanti"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) + f" (esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'}); p N=100 {m['p_sconto_N100']:.2f}")
    L += ["", "## Anni chiave (composto netto)"]
    L.append("* SPY: " + ", ".join(f"{a} {fmt(o['spy_anni'].get(a))}" for a in ANNI_CHIAVE))
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ", ".join(f"{a} {fmt(m['anno_composto'].get(a))}" for a in ANNI_CHIAVE) + " | tutti: " + ", ".join(f"{a} {r*100:.0f}" for a, r in m["anno_composto"].items()))
    L += ["", "## Conti accanto (Sharpe / annuo composto / discesa max / mese peggiore)"]
    for n, a in o["accanto"].items():
        L.append(f"* {n}: " + " ; ".join(f"{k}: " + (f"{b['sharpe']:.2f} / {fmt(b['annuo_composto'])} / {fmt(b['discesa_max'])} / {fmt(b['mese_peggiore'])}" if "sharpe" in b else "errore") for k, b in a.items()))
    L += ["", "## 5 mesi peggiori"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ", ".join(f"{k} {fmt(v)}" for k, v in m["5_mesi_peggiori"].items()))
    L.append("")
    L += [f"* {n}: correlazione con lo SPY {m['correlazione_spy']:.2f}, beta {m['beta']:.2f}" for n, m in o["varianti"].items()]
    (QUI / "RISULTATI_AUTO.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    o = esegui()
    scrivi(o)
    for n, m in o["varianti"].items():
        print(f"{n}: Sharpe {m['sharpe']:.2f}, annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}, batte SPY {m['p_batte_spy']:.2f}, "
              f"anni neg {m['anni_non_positivi_media']}, mese peggiore {m['mese_peggiore']*100:.1f}%, promettente {m['candidata']}")
