"""Prova 22: dati che i prezzi non hanno (regole: REGOLE.md; letture: VERIFICA.md). Lancio: python3 -m stock.ricerca.prova_022.prova
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/ e (con scrivi.py) RISULTATI.md.
Con la variabile P22_PROVA_SECCA=cartella tutto va li' (per le prove del codice; non tocca il registro vero). A schermo al massimo 20 righe."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_018.prova import misure_variante, beta_su_spy
from stock.ricerca.prova_022 import segnali22 as sg
from stock.ricerca.prova_022.griglia import griglia

QUI = Path(__file__).parent
SECCA = os.environ.get("P22_PROVA_SECCA")
BASE = Path(SECCA) if SECCA else QUI
RIS = BASE / "risultati"
CSV = BASE / "varianti.csv"
N_REGOLE = 108
COSTO_SPY = 0.0001
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    CSV.parent.mkdir(parents=True, exist_ok=True)
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


# ------------------------------------------------------------------------------------------------ gamba SPY
def gamba_spy(attivo: np.ndarray, H: int, pann, prima: int | None) -> dict:
    """Lato corto = SPY per lo stesso valore (0,5 del capitale di ogni cohorte, nei giorni in cui la cohorte esiste). Stessa contabilita' del
    motore: guadagno dal giorno dopo, costo 0,01% sul valore cambiato, tassa SEC sulle vendite, prestito 3% l'anno sul corto di ieri."""
    Cs = pd.Series(pann.spy).ffill().to_numpy()[:, None]
    P = np.where(attivo[:, None], -0.5 / Cs, 0.0)
    S = fb.tenuta(P, H)
    Sp = np.vstack([np.zeros((1, 1)), S[:-1]])
    Cp = np.vstack([np.full((1, 1), np.nan), Cs[:-1]])
    lordo = (Sp * np.nan_to_num(Cs - Cp)).sum(1)
    dS = S - Sp
    valore = np.abs(dS) * Cs
    costo = (valore * COSTO_SPY).sum(1)
    sec = fb.TASSA_SEC * (np.clip(-dS, 0, None) * Cs).sum(1)
    prest = fb.PRESTITO * pann.giorni_di_calendario / 365.0 * (np.clip(-Sp, 0, None) * np.nan_to_num(Cp)).sum(1)
    da = None if prima is None else prima + H
    f = lambda x: (pd.Series(x, index=pann.date) if da is None else pd.Series(x, index=pann.date).iloc[da:])
    return {"netta": f(lordo - costo - sec - prest), "senza_costi": f(lordo - sec), "netta_senza_salti": f(lordo - costo - sec - prest),
            "costi": f(costo + sec + prest), "lordo": f(lordo), "esposizione": f(np.abs(S * Cs).sum(1)), "scambio": f(valore.sum(1))}


def somma(a: dict, b: dict) -> dict:
    return {k: a[k].add(b[k], fill_value=0.0) for k in a}


def simula_variante(sig: np.ndarray, v: dict, pann) -> tuple[dict, dict]:
    H, q, cop = v["tenuta"], v["quota"], v["copertura"]
    if cop == "pari":
        lunghi, corti, k, n = fb.classifica(sig, pann, quota=q)
        P, prima = fb.posizioni(sig, pann, quota=q)
        if prima is None:
            raise RuntimeError("nessun giorno con almeno 50 titoli con segnale")
        r = fb.simula(P, H, pann, prima)
    else:
        lunghi, corti, k, n = fb.classifica(sig, pann, quota=q)
        if not (k > 0).any():
            raise RuntimeError("nessun giorno con almeno 50 titoli con segnale")
        kk = np.where(k > 0, k, 1)[:, None]
        W = lunghi * 0.5 / kk
        Cs = np.where(np.isfinite(pann.C), pann.C, 1.0)
        P = np.where(W != 0, W / Cs, 0.0)
        prima = int(np.flatnonzero(k > 0)[0])
        r = somma(fb.simula(P, H, pann, prima), gamba_spy(k > 0, H, pann, prima))
    info = {"giorni_con_posizione": int((k > 0).sum())}
    return r, info


# ------------------------------------------------------------------------------------------------ segnali
class Fabbrica:
    def __init__(self, pann, dati):
        self.pann, self.dati, self.c = pann, dati, {}
        self.info = {}

    def _m(self, k, f):
        if k not in self.c:
            r = f()
            self.c[k] = r[0] if isinstance(r, tuple) else r
        return self.c[k]

    def azioni(self):
        return self._m(("AZIONI",), lambda: sg.azioni_matrice(self.dati, self.pann))

    def ear(self, f):
        return self._m(("EAR", f), lambda: sg.ear(self.dati, self.pann, f))

    def sue(self, t):
        return self._m(("SUE", t), lambda: sg.sue(self.dati, self.pann, t))

    def bil(self, n):
        return self._m((n,), lambda: sg.bilanci(self.dati, self.pann, n))

    def az12(self):
        return self._m(("AZIONI_12M",), lambda: sg.azioni_12m(self.dati, self.pann))

    def riac(self):
        return self._m(("RIACQUISTI",), lambda: sg.riacquisti(self.dati, self.pann, self.azioni()))

    def finra(self, q):
        return self._m(("FINRA", q), lambda: (sg.finra(self.pann, q, self.azioni() if q == "CORTO_SU_AZIONI" else None)[0], None))

    def segnale(self, v: dict) -> np.ndarray:
        s = v["segnale"]
        if s == "EAR":
            return self.ear(v["finestra"])
        if s == "SUE":
            return self.sue(v["tipo"])
        if s in ("ACCANTONAMENTI", "CRESCITA_ATTIVO", "REDDITIVITA"):
            return self.bil(s)
        if s == "AZIONI_12M":
            return self.az12()
        if s == "RIACQUISTI":
            return self.riac()
        if s in ("GIORNI_COPERTURA", "CORTO_SU_AZIONI", "CORTO_VARIAZIONE"):
            return self.finra(s)
        if s == "COMBI":
            return self._m(("COMBI",), lambda: sg.combinazione([self.ear(3), self.sue("stagionale"), self.bil("ACCANTONAMENTI"), self.az12()], self.pann))
        raise KeyError(s)


def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    rip = os.environ.get("P22_RIPETIZIONE", "")
    if CSV.exists() and not rip:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; per una ripetizione dichiarata: P22_RIPETIZIONE=<motivo>")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    dati = sg.carica(pann)
    fab = Fabbrica(pann, dati)
    serie, miss, errori = {}, {}, []
    contr = {}
    for v in griglia():
        vn = v["nome"]
        base = {"ora_utc": ora(), "prova": 22, "variante": vn, "note": ("RIPETIZIONE: " + rip) if rip else "", "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, entrata alla chiusura", "commit": cm, "seme": fb.SEME}
        try:
            if v["segnale"] == "PREMIO":
                P, ok, prima = sg.premio_posizioni(dati, pann, v["W"], v["contro"])
                if prima is None:
                    raise RuntimeError("nessun giorno con abbastanza titoli con data attesa")
                r = fb.simula(P, 1, pann, prima)
                if v["contro"] == "spy":
                    r = somma(r, gamba_spy(ok, 1, pann, prima))
                info = {"giorni_con_posizione": int(ok.sum())}
            else:
                r, info = simula_variante(fab.segnale(v), v, pann)
            mm = misure_variante(r, spy)
            serie[vn] = r["netta"]
            miss[vn] = {"nome": vn, "famiglia": v["famiglia"], "H": v.get("tenuta", 1), **mm, **info,
                        "giorni_senza_posizione": int((r["esposizione"] == 0).sum())}
            registra({**base, **{k: mm[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                     "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata",
                      "note": (("RIPETIZIONE; " if rip else "") + "; ".join(mm["motivi"]))})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": ("RIPETIZIONE; " if rip else "") + (str(ex) + " | " + traceback.format_exc(limit=3).replace("\n", " | "))[:400]})
    # ---- conto delle prove (come la prova 18, N = 108)
    sh_tutti = [m["sharpe"] for m in miss.values()]
    n_var = len(sh_tutti)
    soglia = conto.soglia_sharpe(sh_tutti, N_REGOLE) if n_var > 2 else float("nan")
    gr = conto.gruppi(serie) if n_var > 2 else []
    v_gr = conto.v_simmetrica(gr)
    for vn, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, N_REGOLE)
        m["p_sconto_n"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_tutti, n_var)
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr)) if len(v_gr) > 2 else float("nan")
        m["candidata"] = bool(not m["motivi"] and m["p_sconto"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3
                              and m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    cand = [vn for vn, m in miss.items() if m["candidata"]]
    if cand:
        tabella[cand].corr().to_csv(RIS / "correlazione_candidate.csv")
    # ---- copertura dei dati
    amm = pann.ammessi
    con_cik = np.zeros(pann.C.shape[1], bool)
    con_cik[list(dati)] = True
    cop = {"quota_azioni_giorno_con_cik": float(amm[:, con_cik].sum() / amm.sum())}
    for k, M in fab.c.items():
        cop["segnale " + "|".join(map(str, k))] = float((amm & np.isfinite(M)).sum() / amm.sum())
    # comunicati 2.02 per azione e anno
    rz = sg.reazioni(dati, pann)
    anni = pann.date.year.to_numpy()
    n22 = pd.Series({y: np.mean([sum(1 for r, _ in lst if anni[r] == y) for lst in rz.values()]) for y in range(2016, 2025)})
    cop["comunicati_202_per_azione_e_anno"] = {int(a): float(b) for a, b in n22.items()}
    cop["azioni_con_almeno_un_202"] = int(sum(1 for l in rz.values() if l))
    cop["azioni_con_cik_e_dati"] = len(dati)
    out = {"soglia_sharpe_ufficiale": soglia, "n_varianti": n_var, "n_regole": N_REGOLE, "falliti": errori, "gruppi": len(gr), "v_gruppi": v_gr,
           "copertura": cop, "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    c = [v for v, m in o["variabili"].items() if m["candidata"]]
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {len(c)}, gruppi per correlazione {o['gruppi']}")
