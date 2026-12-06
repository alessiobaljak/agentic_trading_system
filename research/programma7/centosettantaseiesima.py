"""Prova 176, la parte su Binance (CENTOSETTANTASEIESIMA.md, regole b3d54acc + correzione db2fa22f).

Si esegue solo dopo che `research.trader_copiati.regole_trader cancello` ha passato il cancello e scritto `regole_ricavate.json`.
Uso: python3 -m research.programma7.centosettantaseiesima
Scrive in research/programma7/risultati_centosettantaseiesima/ e in research/trials/centosettantaseiesima.csv.
"""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centosettantaseiesima"
P6 = QUI.parent / "programma6"
REGOLE = QUI.parent / "trader_copiati" / "regole_ricavate.json"
ID = "centosettantaseiesima"
SEME = 176
MIN_MONETE = 10                      # lettura: sotto 10 monete con punteggio in un giorno non si apre niente


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def pesi_quinti(S: np.ndarray, U: np.ndarray) -> np.ndarray:
    """Per riga: tra le monete dell'universo con punteggio, il quinto piu' alto comprato (peso +1 in tutto), il quinto piu' basso venduto (-1)."""
    W = np.zeros(S.shape)
    ok = U & np.isfinite(S)
    for i in range(S.shape[0]):
        j = np.flatnonzero(ok[i])
        if len(j) < MIN_MONETE:
            continue
        k = len(j) // 5
        o = j[np.argsort(S[i, j], kind="stable")]
        W[i, o[-k:]] = 1.0 / k
        W[i, o[:k]] = -1.0 / k
    return W


def punteggi(modello: dict, X: np.ndarray) -> np.ndarray:
    from research.trader_copiati.regole_trader import punteggio
    flat = X.reshape(-1, X.shape[2])
    ok = np.isfinite(flat).all(axis=1)
    s = np.full(len(flat), np.nan)
    s[ok] = punteggio(modello, flat[ok])
    return s.reshape(X.shape[:2])


def conti(S, ctx, scala):
    from research.programma6 import terza as te
    if scala == "giorno":
        W = pesi_quinti(S[ctx["idx_g"]], ctx["Ug"])
        d = te.conto(W, ctx["Rg"], ctx["Fg"], ctx["costo"])
        d["giorno"] = ctx["giorni"]
        return d, W
    W = pesi_quinti(S[ctx["idx_s"]], ctx["Us"])
    d = te.conto(W, ctx["Rs"], ctx["Fs"], ctx["costo"])
    d.index = ctx["lun_s"]
    return d, W


def serie_settimane(d: pd.DataFrame, scala: str, ctx) -> pd.DataFrame:
    from research.programma7 import prima as pr
    if scala == "settimana":
        return d
    d2 = d.copy()
    d2.index = ctx["giorni"]
    s = pr.per_settimana(d2.assign(monete=d["monete"].to_numpy()), ctx["giorni"])
    n = pd.Series(ctx["giorni"]).groupby(pr.lunedi_del_giorno(ctx["giorni"])).count()
    return s[n.reindex(s.index) == 7]                                # solo settimane intere


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma7 import prima as pr
    from research.src import prove
    from research.trader_copiati.regole_trader import caratteristiche
    assert REGOLE.exists(), "il cancello non ha congelato i pesi"
    reg = json.loads(REGOLE.read_text())
    RIS.mkdir(exist_ok=True)
    t0, cm = time.time(), commit()
    log = lambda s: print(s, flush=True)
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    X = caratteristiche(pan)
    t0g = pan["t0"]
    giorni = np.arange(sc.giorno(2021, 1, 1), sc.giorno(2026, 8, 31) + 1, dtype=np.int64)
    idx_g = giorni - t0g
    Ug = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    R_all = sc.rendimenti(pan)
    lun_s = ps["lunedi"][(ps["lunedi"] >= se.INIZIO) & (ps["lunedi"] < sc.giorno(2026, 8, 31))]
    ks = np.searchsorted(ps["lunedi"], lun_s)
    ctx = {"giorni": giorni, "idx_g": idx_g, "Ug": Ug, "Rg": R_all[idx_g], "Fg": np.nan_to_num(pan["funding"][idx_g]),
           "costo": sc.costi_moneta(pan["simboli"]), "lun_s": lun_s, "idx_s": lun_s - t0g, "Us": ps["U"][ks], "Rs": ps["R"][ks], "Fs": ps["F"][ks]}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"])
    f5 = pd.read_csv(P6 / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    g1 = pd.read_csv(QUI / "risultati_prima" / "settimane_G1.csv.gz", index_col=0)
    VAR = {"A_giorno_tutti": ("giorno", "tutti"), "B_settimana_tutti": ("settimana", "tutti"),
           "C_giorno_bravi": ("giorno", "bravi"), "D_settimana_bravi": ("settimana", "bravi")}
    ris, sett, mis, punt = {}, {}, {}, {}
    for nome, (scala, quali) in VAR.items():
        par = {"scala": scala, "conti_di_ricavo": quali, "tenuta_giorni": 1 if scala == "giorno" else 7, "quinti": 5,
               "periodo": "2021-01-01..2026-08-31", "min_monete": MIN_MONETE}
        try:
            if quali not in punt:
                punt[quali] = punteggi(reg[quali], X)
            d, W = conti(punt[quali], ctx, scala)
            sd = serie_settimane(d, scala, ctx)
            sd = sd[(sd.index >= se.INIZIO)]
            e = te.esame(sd, btc, inizio=se.INIZIO)
            n = int(len(d))
            ris[nome] = {"scala": scala, "n_periodi": n, "settimane": int(len(sd)), "annuo": e["intero"]["annuo"], "sharpe": e["intero"]["sharpe"],
                         "discesa_max": e["intero"]["discesa_max"], "spese_annue": e["spese_annue"], "per_anno": e["per_anno"],
                         "giro_medio_periodo": float(d["giro"].mean()), "periodi_senza_posizioni": int((d["monete"] == 0).sum())}
            sett[nome] = sd["netto"]
            comp = {int(a): float(np.prod(1 + sd["netto"][pd.to_datetime(sd.index * 86400, unit="s").year == a]) - 1)
                    for a in sorted(set(pd.to_datetime(sd.index * 86400, unit="s").year))}
            mis[nome] = {**te.numeri_settimana(sd["netto"]), "annuo": float(np.prod(1 + sd["netto"]) ** (52 / len(sd)) - 1), "per_anno": comp}
            ris[nome]["per_anno_composto"] = comp
            (RIS / f"{nome}.csv.gz").parent.mkdir(exist_ok=True)
            sd.to_csv(RIS / f"settimane_{nome}.csv.gz")
            log(f"[{nome}] {time.time() - t0:.0f}s sharpe {ris[nome]['sharpe']:.2f} annuo {100 * ris[nome]['annuo']:+.1f}% spese {100 * ris[nome]['spese_annue']:.1f}%")
        except Exception as ex:                                  # una variante fallita si registra lo stesso
            prove.registra(ID, nome, par, scala, 0, {"errore": repr(ex)}, "ERRORE", note="variante interrotta da un errore", seme=SEME, commit=cm)
            log(f"[{nome}] ERRORE {ex!r}")
            continue
    # ---------- esame in vigore, tutte e 4 insieme ----------
    nuove = {f"176 {k}": v for k, v in sett.items()}
    ex = ast.esame(nuove, {f"176 {k}": mis[k] for k in sett})
    # ---------- controlli descrittivi ----------
    desc = {}
    for nome in sett:
        x = sett[nome]
        c = x.index.intersection(f5.index)
        y5, x5 = x.loc[c].to_numpy(), f5.loc[c, "netto"].to_numpy()
        b = np.polyfit(x5, y5, 1)
        res = y5 - (b[0] * x5 + b[1])
        t_int = float(b[1] / (res.std(ddof=2) / np.sqrt(len(c))))
        cg = x.index.intersection(g1.index)
        desc[nome] = {"corr_F5": float(np.corrcoef(y5, x5)[0, 1]), "beta_F5": float(b[0]), "intercetta_settimanale": float(b[1]), "t_intercetta": t_int,
                      "sharpe_dopo_F5": float(b[1] / res.std(ddof=2) * np.sqrt(52)), "corr_G1": float(np.corrcoef(x.loc[cg], g1.loc[cg, "netto"])[0, 1])}
    # (a) punteggio mescolato 200 volte (solo i conti 'tutti', le due scale)
    rng = np.random.default_rng(SEME)
    mesc = {"giorno": [], "settimana": []}
    for _ in range(200):
        S = punt["tutti"].copy()
        for scala in mesc:
            ii = ctx["idx_g"] if scala == "giorno" else ctx["idx_s"]
            sub = S[ii]
            for r_ in range(sub.shape[0]):
                m = np.isfinite(sub[r_])
                sub[r_, m] = rng.permutation(sub[r_, m])
            S2 = S.copy()
            S2[ii] = sub
            d, _ = conti(S2, ctx, scala)
            sd = serie_settimane(d, scala, ctx)
            sd = sd[sd.index >= se.INIZIO]["netto"]
            mesc[scala].append(float(sd.mean() / sd.std(ddof=1) * np.sqrt(52)))
    desc["mescolato_200"] = {k: {"media": float(np.mean(v)), "p5": float(np.percentile(v, 5)), "p95": float(np.percentile(v, 95)), "max": float(np.max(v))}
                             for k, v in mesc.items()}
    # (c) pesi in parole
    nomi = reg["caratteristiche"]
    desc["pesi"] = {q: {"comprato": dict(zip(nomi, np.round(reg[q]["comprato"]["coef"], 3))),
                        "venduto": dict(zip(nomi, np.round(reg[q]["venduto"]["coef"], 3))),
                        "differenza_(comprato-venduto)": dict(zip(nomi, np.round(np.array(reg[q]["comprato"]["coef"]) - np.array(reg[q]["venduto"]["coef"]), 3)))}
                    for q in ("tutti", "bravi")}
    out = {"commit": cm, "varianti": ris, "esame": {k: v for k, v in ex.items() if k != "gruppi"}, "controlli": desc}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=conv))
    for nome in sett:
        r = ris[nome]
        c = ex["candidate"][f"176 {nome}"]["in_vigore"]
        prove.registra(ID, nome, {"scala": r["scala"], "conti_di_ricavo": VAR[nome][1], "quinti": 5, "min_monete": MIN_MONETE, "periodo": "2021-01-01..2026-08-31"},
                       r["scala"], r["n_periodi"],
                       {"annuo": r["annuo"], "sharpe": r["sharpe"], "discesa_max": r["discesa_max"], "spese_annue": r["spese_annue"], "t": c["t"],
                        "probabilita": c["probabilita"], "ogni_anno_positivo": c["ogni_anno_positivo"], "corr_F5": desc[nome]["corr_F5"],
                        "sharpe_dopo_F5": desc[nome]["sharpe_dopo_F5"], "t_intercetta_F5": desc[nome]["t_intercetta"]},
                       c["esito"], note="conto con i costi del motore ufficiale, a mercato", seme=SEME, commit=cm)
    log(f"[fatto] {time.time() - t0:.0f}s")
    for nome in sett:
        c = ex["candidate"][f"176 {nome}"]["in_vigore"]
        log(f"{nome}: esito {c['esito']} | t {c['t']:.2f} prob {c['probabilita']:.2f} | dopo F5 {desc[nome]['sharpe_dopo_F5']:.2f} (t {desc[nome]['t_intercetta']:.1f}) | corr F5 {desc[nome]['corr_F5']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
