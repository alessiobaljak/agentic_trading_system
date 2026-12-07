"""Prova 180 (CENTOTTANTESIMA.md, regole 930e8162): il tasso di prestito delle monete su OKX come segnale (A e A'), con il cancello 0.

Uso (dalla radice del repo):
  python3 -m research.programma7.centottantesima scarica     # tassi orari OKX (gratis, senza chiave) in research/data/okx_prestiti/, a 4 richieste al secondo, si riprende da dove si e' fermato
  python3 -m research.programma7.centottantesima cancello    # cancello 0 (solo il conteggio dei giorni con almeno 15 monete variabili)
  python3 -m research.programma7.centottantesima prova       # le due varianti, l'esame in vigore e i criteri in piu' (solo se il cancello e' passato)
Scrive in research/programma7/risultati_centottantesima/ e in research/trials/centottantesima.csv.
"""
from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantesima"
DATI = QUI.parent / "data" / "okx_prestiti"
ID = "centottantesima"
SEME = 180
URL = "https://www.okx.com/api/v5/finance/savings/lending-rate-history"
URL_ELENCO = "https://www.okx.com/api/v5/finance/savings/lending-rate-summary"
RICHIESTE_AL_SECONDO = 4.0
MS_ORA = 3_600_000
FINE_MS = int(pd.Timestamp("2026-12-01", tz="UTC").timestamp() * 1000)      # l'ultimo segnale e' del 30 novembre: servono i tassi fino alle 00:00 del 1 dicembre
INIZIO_MS = int(pd.Timestamp("2021-11-15", tz="UTC").timestamp() * 1000)    # 33 giorni di rodaggio prima del 1 gennaio 2022
GIORNO0 = int(pd.Timestamp("2022-01-01", tz="UTC").timestamp() // 86400)
GIORNO1 = int(pd.Timestamp("2026-11-30", tz="UTC").timestamp() // 86400)
FINESTRA, RECENTI, MIN_VAR = 30, 3, 15


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# ------------------------------------------------------------------ elenco delle monete e scarico
def monete_da_scaricare() -> list:
    """Le monete del pannello (quelle che sono state fra le 100 almeno una settimana) che hanno anche il tasso su OKX; nome della moneta = simbolo senza USDT.
    Nessuna sostituzione (regole: «le monete senza tasso non entrano»): 1000PEPE, 1000SHIB ecc. non hanno il nome uguale e non entrano."""
    import requests
    from research.programma6 import seconda as sc, terza as te
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    sim = pan["simboli"]
    U = ps["U"]
    okx = {d["ccy"] for d in requests.get(URL_ELENCO, timeout=30).json()["data"]}
    sett = U.sum(axis=0)
    out = []
    for j in np.argsort(-sett, kind="stable"):
        if sett[j] == 0:
            continue
        s = sim[j]
        b = s[:-4] if s.endswith("USDT") else s
        if "_prima_del_" in s:
            continue                                                       # rilanci: la parte di prima non ha lo stesso contratto della moneta di oggi
        if b in okx:
            out.append({"simbolo": s, "moneta": b, "settimane_fra_le_100": int(sett[j])})
    return out


class Limite:
    def __init__(self, al_secondo: float):
        self.passo, self.l, self.prossimo = 1.0 / al_secondo, threading.Lock(), 0.0

    def aspetta(self):
        with self.l:
            ora = time.time()
            t = max(ora, self.prossimo)
            self.prossimo = t + self.passo
        if t > ora:
            time.sleep(t - ora)


def scarica_moneta(ccy: str, lim: Limite) -> pd.DataFrame:
    import requests
    righe, after = [], FINE_MS + 1
    while True:
        for prova in range(8):
            lim.aspetta()
            try:
                r = requests.get(URL, params={"ccy": ccy, "limit": 100, "after": after}, timeout=30)
                j = r.json()
                if r.status_code == 200 and j.get("code") == "0":
                    break
                time.sleep(10 * (prova + 1))
            except Exception:  # noqa: BLE001
                time.sleep(5 * (prova + 1))
        else:
            raise RuntimeError(f"{ccy}: troppe richieste fallite")
        d = j["data"]
        if not d:
            break
        righe += [(int(x["ts"]), float(x["lendingRate"])) for x in d]
        after = int(d[-1]["ts"])
        if after <= INIZIO_MS:
            break
    df = pd.DataFrame(righe, columns=["ts", "tasso"]).drop_duplicates("ts").sort_values("ts")
    return df[df["ts"] >= INIZIO_MS].reset_index(drop=True)


def scarica(log=print) -> int:
    from concurrent.futures import ThreadPoolExecutor
    DATI.mkdir(parents=True, exist_ok=True)
    RIS.mkdir(parents=True, exist_ok=True)
    el = monete_da_scaricare()
    (RIS / "monete.json").write_text(json.dumps(el, indent=1))
    da_fare = [m for m in el if not (DATI / f"{m['moneta']}.csv.gz").exists()]
    log(f"[scarica] monete con tasso: {len(el)}; da scaricare: {len(da_fare)}")
    lim = Limite(RICHIESTE_AL_SECONDO)
    t0 = time.time()
    fatte = [0]

    def uno(m):
        try:
            df = scarica_moneta(m["moneta"], lim)
            tmp = DATI / f"{m['moneta']}.csv.gz.tmp"
            df.to_csv(tmp, index=False, compression="gzip")
            tmp.rename(DATI / f"{m['moneta']}.csv.gz")
            fatte[0] += 1
            log(f"[scarica] {m['moneta']}: {len(df)} ore ({fatte[0]}/{len(da_fare)}, {time.time() - t0:.0f}s)")
        except Exception as e:  # noqa: BLE001
            log(f"[scarica] {m['moneta']}: ERRORE {e!r}")

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(uno, da_fare))
    return 0


# ------------------------------------------------------------------ serie giornaliera dei tassi
def tassi_giornalieri(monete: list) -> tuple:
    """Matrice [giorno x moneta] del tasso del giorno D = media delle ore con timbro in (D 00:00, D+1 00:00] (cioe' le 24 ore fino alle 00:00 UTC);
    nan se le ore sono meno di 24. Giorni da GIORNO0-40 a GIORNO1+1 (indice = giorno - base)."""
    base = GIORNO0 - 40
    n = GIORNO1 + 2 - base
    M = np.full((n, len(monete)), np.nan)
    ore_ok = np.zeros(len(monete), dtype=int)
    for k, m in enumerate(monete):
        f = DATI / f"{m['moneta']}.csv.gz"
        if not f.exists():
            continue
        df = pd.read_csv(f)
        if df.empty:
            continue
        g = np.ceil(df["ts"].to_numpy() / MS_ORA / 24).astype(np.int64) - 1        # il timbro D+1 00:00 appartiene al giorno D
        s = pd.DataFrame({"g": g, "t": df["tasso"].to_numpy()}).groupby("g")["t"].agg(["mean", "count"])
        s = s[s["count"] == 24]
        s = s[(s.index >= base) & (s.index < base + n)]
        M[s.index.to_numpy() - base, k] = s["mean"].to_numpy()
        ore_ok[k] = len(df)
    return base, M, ore_ok


def segnale(M: np.ndarray) -> tuple:
    """Per la riga D (decisione alle 00:00 del giorno D, i dati arrivano fino alle 00:00 di D, cioe' i tassi dei giorni D-1, D-2, ...):
    d = (media dei 3 giorni D-3..D-1 - media dei 30 giorni D-33..D-4) / (deviazione dei 30 giorni + 0,001); variabile se la deviazione dei 30 giorni > 0."""
    n, S = M.shape
    d = np.full((n, S), np.nan)
    var = np.zeros((n, S), dtype=bool)
    sd30_ultimi = np.full((n, S), np.nan)
    df = pd.DataFrame(M)
    # tasso del giorno k = riga k; la riga di decisione D usa le righe D-1.. : spostiamo di 1
    media3 = df.rolling(RECENTI, min_periods=RECENTI).mean().shift(1).to_numpy()                # righe D-3..D-1
    media30 = df.rolling(FINESTRA, min_periods=FINESTRA).mean().shift(1 + RECENTI).to_numpy()   # righe D-33..D-4
    dev30 = df.rolling(FINESTRA, min_periods=FINESTRA).std(ddof=1).shift(1 + RECENTI).to_numpy()
    dev30_ultimi = df.rolling(FINESTRA, min_periods=FINESTRA).std(ddof=1).shift(1).to_numpy()  # lettura alternativa: i 30 giorni D-30..D-1 (solo per confronto)
    ok = np.isfinite(media3) & np.isfinite(media30) & np.isfinite(dev30)
    d[ok] = (media3[ok] - media30[ok]) / (dev30[ok] + 0.001)
    var[ok] = dev30[ok] > 0
    var_alt = np.isfinite(dev30_ultimi) & (dev30_ultimi > 0)
    return d, var, var_alt


def cancello(log=print) -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    monete = json.loads((RIS / "monete.json").read_text())
    base, M, ore_ok = tassi_giornalieri(monete)
    d, var, var_alt = segnale(M)
    giorni = np.arange(GIORNO0, GIORNO1 + 1)
    riga = giorni - base
    nv = var[riga].sum(axis=1)
    nv_alt = var_alt[riga].sum(axis=1)
    quota = float((nv >= MIN_VAR).mean())
    quota_alt = float((nv_alt >= MIN_VAR).mean())
    anni = pd.to_datetime(giorni * 86400, unit="s").year
    per_anno = {int(a): {"giorni": int((anni == a).sum()), "con_almeno_15": int((nv[anni == a] >= MIN_VAR).sum()), "mediana_monete_variabili": float(np.median(nv[anni == a]))}
                for a in sorted(set(anni))}
    out = {"commit": commit(), "monete_con_tasso_scaricate": int((ore_ok > 0).sum()), "monete_elencate": len(monete), "giorni": int(len(giorni)),
           "giorni_con_almeno_15_variabili": int((nv >= MIN_VAR).sum()), "quota": quota, "soglia": 0.60, "passa": bool(quota >= 0.60),
           "lettura_alternativa_30_giorni_fino_a_ieri": {"quota": quota_alt, "passa": bool(quota_alt >= 0.60)},
           "per_anno": per_anno, "monete_variabili_min_mediana_max": [int(nv.min()), float(np.median(nv)), int(nv.max())]}
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1, default=conv))
    pd.DataFrame({"giorno": giorni, "monete_variabili": nv, "monete_variabili_lettura_alt": nv_alt}).to_csv(RIS / "giorni_monete_variabili.csv.gz", index=False)
    log(f"[cancello] giorni {out['giorni']}; con almeno 15 monete variabili {out['giorni_con_almeno_15_variabili']} ({100 * quota:.1f}%; soglia 60%) -> {'PASSA' if out['passa'] else 'NON PASSA'}")
    log(f"[cancello] lettura alternativa (30 giorni fino a ieri): {100 * quota_alt:.1f}%; per anno: " + "; ".join(f"{a}: {v['con_almeno_15']}/{v['giorni']}" for a, v in per_anno.items()))
    return out


# ------------------------------------------------------------------ la prova (solo se il cancello 0 e' passato)
LETTURE = ("monete variabili = deviazione (ddof 1) dei 30 giorni D-33..D-4 sopra 0 (gli stessi 30 giorni del denominatore di d); sotto 15 monete variabili nel giorno non si apre niente; "
           "quinto = len//5 monete (almeno 3); peso per gamba = min(0,5/quinto, 0,10), il resto in contanti; tasso del giorno D = media delle 24 ore con timbro in (D 00:00, D+1 00:00]")


def pesi(d: np.ndarray, var: np.ndarray, U: np.ndarray, verso: int) -> np.ndarray:
    W = np.zeros(d.shape)
    ok = U & var & np.isfinite(d)
    for i in range(d.shape[0]):
        j = np.flatnonzero(ok[i])
        if len(j) < MIN_VAR:
            continue
        k = len(j) // 5
        o = j[np.argsort(d[i, j], kind="stable")]
        p = min(0.5 / k, 0.10)
        W[i, o[-k:]] = verso * p
        W[i, o[:k]] = -verso * p
    return W


def misure_giorni(r: pd.Series, giorni: np.ndarray) -> dict:
    x = r.to_numpy()
    eq = np.cumprod(1 + x)
    anni = pd.to_datetime(giorni * 86400, unit="s").year
    comp = {int(a): float(np.prod(1 + x[anni == a]) - 1) for a in sorted(set(anni))}
    sd = x.std(ddof=1)
    return {"giorni": int(len(x)), "rendimento_composto": float(eq[-1] - 1), "annuo_composto": float(eq[-1] ** (365 / len(x)) - 1),
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_365": float(x.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "per_anno_composto": comp, "anni_positivi": f"{sum(v > 0 for v in comp.values())}/{len(comp)}", "peggior_anno": float(min(comp.values()))}


def prova(log=print) -> int:
    from scipy import stats
    from research.programma6 import asticella as ast, seconda as sc, terza as te
    from research.programma7 import prima as pr
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0, cm = time.time(), commit()
    cg = json.loads((RIS / "cancello.json").read_text())
    assert cg["passa"], "il cancello 0 non e' passato: la prova si ferma al conteggio"
    monete = json.loads((RIS / "monete.json").read_text())
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    base, M, _ = tassi_giornalieri(monete)
    d_, var_, _ = segnale(M)
    fine = min(GIORNO1, int(ps["lunedi"][-1]) + 6)          # lettura: l'universo del pannello arriva al 29 novembre (domenica); il 30 e' una settimana non intera
    giorni = np.arange(GIORNO0, fine + 1, dtype=np.int64)
    idx = giorni - pan["t0"]
    col = {s: j for j, s in enumerate(pan["simboli"])}
    S = len(pan["simboli"])
    D = np.full((len(giorni), S), np.nan)
    V = np.zeros((len(giorni), S), dtype=bool)
    for k, m in enumerate(monete):
        j = col.get(m["simbolo"])
        if j is not None:
            D[:, j] = d_[giorni - base, k]
            V[:, j] = var_[giorni - base, k]
    Ug = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    costo = sc.costi_moneta(pan["simboli"])
    mercato = np.array([np.nanmean(R[i][Ug[i]]) for i in range(len(giorni))])
    cap = pd.read_csv(QUI / "risultati_capitale_finale" / "giorni_G1_G1.csv.gz")
    g1 = pd.Series(cap["capitale_inizio_giorno_senza_stop"].to_numpy()[1:] / cap["capitale_inizio_giorno_senza_stop"].to_numpy()[:-1] - 1, index=cap["giorno"].to_numpy()[:-1])
    VAR = {"A": 1, "Ap": -1}
    nome_lungo = {"A": "A, neutra di giorno (long il quinto con d piu' alto)", "Ap": "A', segni scambiati (short il quinto con d piu' alto)"}
    sett, giornal, ris, contanti = {}, {}, {}, {}
    for nome, verso in VAR.items():
        par = {"segnale": "d = (media 3 giorni - media 30 giorni precedenti)/(dev 30 giorni + 0,001)", "quinti": 5, "peso_gamba": "min(0,5/quinto; 0,10)", "min_monete_variabili": MIN_VAR,
               "verso": verso, "tenuta_giorni": 1, "periodo": "2022-01-01..2026-11-29", "costi": "0,05% mercato + scarto 0,01%/0,02%, funding vero"}
        try:
            W = pesi(D, V, Ug, verso)
            c = te.conto(W, R, F, costo)
            rn = pd.Series(c["netto"].to_numpy(), index=giorni)
            m = misure_giorni(rn, giorni)
            giornal[nome] = rn
            sd = pd.DataFrame({"netto": rn.to_numpy(), "monete": c["monete"].to_numpy()}, index=giorni)
            sd["settimana"] = pr.lunedi_del_giorno(giorni)
            ws = sd.groupby("settimana")["netto"].sum()
            n7 = sd.groupby("settimana")["netto"].count()
            ws = ws[n7 == 7]
            sett[nome] = ws
            contanti[nome] = int((c["monete"] == 0).sum())
            ris[nome] = {**m, "giorni_senza_posizioni": contanti[nome], "spese_medie_giorno_punti": float(c["spese"].mean()), "spese_annue_punti": float(c["spese"].mean() * 365),
                         "funding_annuo_punti": float(c["funding"].mean() * 365), "giro_medio_giorno": float(c["giro"].mean()), "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean())}
            log(f"[{nome}] {time.time() - t0:.0f}s sharpe365 {m['sharpe_365']:.2f} annuo {100 * m['annuo_composto']:+.1f}% discesa {100 * m['discesa_max']:.1f}% anni+ {m['anni_positivi']}")
        except Exception as ex:                                  # una variante fallita si registra lo stesso
            prove.registra(ID, nome, par, "giorno", 0, {"errore": repr(ex)}, "ERRORE", note="variante interrotta da un errore", seme=SEME, commit=cm)
            log(f"[{nome}] ERRORE {ex!r}")
    # ---------- esame in vigore, le due insieme ----------
    nuove = {f"180 {k}": v for k, v in sett.items()}
    ex = ast.esame(nuove, list(nuove))
    # ---------- criteri in piu' ----------
    crit = {}
    for nome, rn in giornal.items():
        c = rn.index.intersection(g1.index)
        y, x = rn.loc[c].to_numpy(), g1.loc[c].to_numpy()
        mk = pd.Series(mercato, index=giorni).loc[c].to_numpy()
        b = np.polyfit(x, y, 1)
        res = y - (b[0] * x + b[1])
        se = res.std(ddof=2) / np.sqrt(len(c))
        t_int = float(b[1] / se)
        perde, su3 = x < 0, mk > 0.03

        def cor(m_):
            return {"giorni": int(m_.sum()), "pearson": float(np.corrcoef(y[m_], x[m_])[0, 1]), "spearman": float(stats.spearmanr(y[m_], x[m_])[0])}
        mix = 0.5 * x + 0.5 * y
        gx = pd.Series(x, index=c)
        mx = pd.Series(mix, index=c)
        crit[nome] = {"giorni_in_comune": int(len(c)), "tutti": cor(np.ones(len(c), bool)), "giorni_G1_perde": cor(perde), "giorni_mercato_su_oltre_3pc": cor(su3),
                      "corr_con_media_100_monete": float(np.corrcoef(y, mk)[0, 1]), "beta_su_G1": float(b[0]), "intercetta_annua": float(b[1] * 365), "t_intercetta": t_int,
                      "sharpe_dopo_G1": float(b[1] / res.std(ddof=2) * math.sqrt(365)),
                      "correlazione_sotto_0_3": bool(abs(cor(np.ones(len(c), bool))["pearson"]) < 0.3), "intercetta_t_da_2": bool(t_int >= 2),
                      "miscela_50_50": misure_giorni(mx, c.to_numpy()), "G1_sola_stessi_giorni": misure_giorni(gx, c.to_numpy())}
    out = {"commit": cm, "letture": LETTURE, "cancello": {k: cg[k] for k in ("quota", "giorni_con_almeno_15_variabili", "giorni", "passa")}, "varianti": ris, "criteri_in_piu": crit,
           "esame": {k: v for k, v in ex.items() if k != "gruppi"}}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=conv))
    for nome in VAR:
        if nome not in ris:
            continue
        iv = ex["candidate"][f"180 {nome}"]["in_vigore"]
        cr = crit[nome]
        passa = iv["esito"] == "PROMETTENTE" and cr["correlazione_sotto_0_3"] and cr["intercetta_t_da_2"]
        pd.Series(sett[nome]).to_csv(RIS / f"settimane_{nome}.csv.gz")
        giornal[nome].rename("netto").to_csv(RIS / f"giorni_{nome}.csv.gz")
        prove.registra(ID, nome, {"verso": VAR[nome], "quinti": 5, "peso_gamba_max": 0.10, "min_monete_variabili": MIN_VAR, "periodo": "2022-01-01..2026-11-29", "tenuta_giorni": 1},
                       "giorno", ris[nome]["giorni"],
                       {"sharpe_365": ris[nome]["sharpe_365"], "annuo": ris[nome]["annuo_composto"], "discesa_max": ris[nome]["discesa_max"], "spese_annue": ris[nome]["spese_annue_punti"],
                        "t": iv["t"], "probabilita": iv["probabilita"], "ogni_anno_positivo": iv["ogni_anno_positivo"], "corr_G1": cr["tutti"]["pearson"],
                        "sharpe_dopo_G1": cr["sharpe_dopo_G1"], "t_intercetta_G1": cr["t_intercetta"]},
                       iv["esito"] + ("; criteri in piu' passati" if passa else "; criteri in piu' NON passati"), note=f"{nome_lungo[nome]}; costi del motore ufficiale", seme=SEME, commit=cm)
        log(f"{nome}: esame {iv['esito']} | t {iv['t']:.2f} prob {iv['probabilita']:.2f} | corr G1 {cr['tutti']['pearson']:+.2f} | dopo G1 sharpe {cr['sharpe_dopo_G1']:.2f} (t {cr['t_intercetta']:.1f})")
    log(f"[fatto] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "scarica":
        raise SystemExit(scarica())
    if modo == "cancello":
        cancello()
        raise SystemExit(0)
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
