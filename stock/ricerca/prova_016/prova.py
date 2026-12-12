"""Prova 16: vicino al massimo dell'anno, lunghi e corti in pari (regole: REGOLE.md; scelte: VERIFICA.md).
Uso: python3 -m stock.ricerca.prova_016.prova"""
from __future__ import annotations

import datetime
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.dati_comuni import giornalieri_universo, giornalieri_yahoo, universo_mensile
from stock.ricerca.prova_001.esame import GIORNI, esame, misure
from stock.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
RIS = QUI / "risultati"
RIS.mkdir(exist_ok=True)
SEME = 0  # nessuna parte casuale
C100, C_ALTRE, SEC, PRESTITO = 0.0002, 0.0005, 20.60e-6, 0.03
VARIANTI = {"1 50 lunghi 50 corti, massimo 252 giorni": (50, 252), "2 100 lunghi 100 corti, massimo 252 giorni": (100, 252),
            "3 50 lunghi 50 corti, massimo 126 giorni": (50, 126)}


def carica():
    d = giornalieri_universo(500)
    controlla_serie(d.set_index("ora"), prova=16)
    O = d.pivot(index="ora", columns="simbolo", values="Open").sort_index()
    C = d.pivot(index="ora", columns="simbolo", values="Close").sort_index()
    cal = C.index[C.notna().sum(axis=1) >= 100]
    O, C = O.reindex(cal), C.reindex(cal)
    d["mese"] = d["ora"].dt.to_period("M")
    d["dollari"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
    dol = d.groupby(["mese", "simbolo"])["dollari"].sum()
    u = universo_mensile(500)
    uni = {pd.Timestamp(m).to_period("M"): set(g["simbolo"]) for m, g in u.groupby("mese")}
    return O, C, cal, dol, uni


def esegui(O, C, cal, dol, uni, n, finestra, costi=True):
    """Ritorna (serie netta, serie lorda, note)."""
    cal = pd.DatetimeIndex(cal)
    Oa, Ca = O.to_numpy(), C.to_numpy()
    cols = np.array(C.columns)
    storia = C.notna().cumsum().to_numpy()
    mesi = pd.Series(np.arange(len(cal)), index=cal).groupby(cal.to_period("M")).max()   # indice dell'ultimo giorno di borsa del mese
    segnali = [int(i) for m, i in mesi.items() if m >= pd.Period("2016-12") and m < pd.Period("2024-12")]
    fattore = pd.Series(1.0, index=cal)
    extra = pd.Series(0.0, index=cal)     # costi e prestito (sottratti)
    extra_costi = pd.Series(0.0, index=cal)
    note = {"titoli_senza_barra_all_uscita": 0, "titoli_senza_apertura_entrata": 0, "titoli_scomparsi_lunghi": 0,
            "titoli_scomparsi_corti": 0, "mesi": 0, "mesi_con_meno_titoli": 0, "turnover_medio_per_mese": []}
    vecchi: dict[str, float] = {}   # pesi lasciati andare all'apertura d'uscita (segnati), per i costi
    for k, i in enumerate(segnali):
        s = cal[i]
        E = i + 1
        j = segnali[k + 1] if k + 1 < len(segnali) else len(cal) - 2   # ultimo segnale: il mese dopo è dicembre 2024
        X = j + 1                                                       # apertura d'uscita = giorno dopo l'ultimo giorno del mese
        ultimo = k + 1 >= len(segnali)
        if ultimo:
            X = len(cal) - 1   # dicembre 2024: esce alla chiusura del 31/12/2024 (nessun dato dopo)
        mese_prox = (s + pd.offsets.MonthBegin(1)).to_period("M")
        amm = uni.get(mese_prox, set())
        ok = np.array([c in amm for c in cols]) & ~np.isnan(Ca[i]) & (storia[i] >= 252)
        win = Ca[i - finestra + 1:i + 1]
        with np.errstate(all="ignore"):
            mx = np.nanmax(np.where(np.isnan(win), -np.inf, win), axis=0)
            rap = Ca[i] / mx
        idx = np.where(ok & np.isfinite(rap))[0]
        nn = min(n, len(idx) // 2)
        if nn < n:
            note["mesi_con_meno_titoli"] += 1
        ordine = sorted(idx, key=lambda a: (-rap[a], cols[a]))
        lunghi, corti = ordine[:nn], ordine[::-1][:nn]
        corti = sorted(corti, key=lambda a: (rap[a], cols[a]))
        w0 = 0.5 / nn
        pos = [(a, +1) for a in lunghi] + [(a, -1) for a in corti]
        # prezzi relativi all'entrata
        giorni = list(range(E, X + 1))
        m = np.full((len(giorni) + 1, len(pos)), np.nan)   # m[0] = 1 (prima dell'entrata), poi un valore per giorno
        m[0] = 1.0
        vivo = np.zeros(len(pos), bool)
        for q, (a, sg) in enumerate(pos):
            P0 = Oa[E, a]
            if np.isnan(P0):
                note["titoli_senza_apertura_entrata"] += 1
                m[:, q] = 1.0
                continue
            vivo[q] = True
            ultima = P0
            for r, t in enumerate(giorni, start=1):
                if t == X and not ultimo:
                    p = Oa[t, a]
                    if np.isnan(p):
                        p = ultima
                        note["titoli_senza_barra_all_uscita"] += 1
                else:
                    p = Ca[t, a]
                    if np.isnan(p):
                        p = ultima
                        if t == X:
                            note["titoli_senza_barra_all_uscita"] += 1
                m[r, q] = p / P0
                ultima = p
            if np.isnan(Ca[X if ultimo else X - 1, a]):
                note["titoli_scomparsi_lunghi" if sg > 0 else "titoli_scomparsi_corti"] += 1
        sgn = np.array([sg for _, sg in pos], float)
        pnl = (w0 * sgn * vivo) * np.diff(m, axis=0)           # profitto per giorno e titolo
        pnl_g = pnl.sum(axis=1)
        V = 1.0 + np.concatenate([[0.0], np.cumsum(pnl_g)])     # V[r] = valore dopo il giorno r (V[0] = 1)
        r_g = pnl_g / V[:-1]
        for r, t in enumerate(giorni):
            fattore.iloc[t] *= (1.0 + r_g[r])
        # prestito: dal 2° giorno in poi, su valore corto di fine giorno prima
        for r, t in enumerate(giorni):
            if r == 0:
                continue
            corto = (w0 * vivo * (sgn < 0) * m[r]).sum() / V[r]
            extra.iloc[t] += PRESTITO * corto * (cal[t] - cal[t - 1]).days / 365.0
        # costi alla entrata: confronto fra pesi vecchi (lasciati andare) e nuovi
        if costi:
            top = set(dol.xs(s.to_period("M"), level="mese").nlargest(100).index) if s.to_period("M") in dol.index.get_level_values(0) else set()
            nuovi = {cols[a]: sg * w0 * vivo[q] for q, (a, sg) in enumerate(pos)}
            tot = 0.0
            venduto = 0.0
            for sym in set(vecchi) | set(nuovi):
                dl = nuovi.get(sym, 0.0) - vecchi.get(sym, 0.0)
                tot += abs(dl) * (C100 if sym in top else C_ALTRE)
                venduto += max(-dl, 0.0)
            tot += SEC * venduto
            extra_costi.iloc[E] += tot
            note["turnover_medio_per_mese"].append(sum(abs(nuovi.get(x, 0.0) - vecchi.get(x, 0.0)) for x in set(vecchi) | set(nuovi)))
        # pesi lasciati andare all'apertura d'uscita (ultima riga di m, valore dopo il giorno X: per i costi del mese dopo
        # serve il valore all'apertura di X: è proprio m[-1] perché il giorno X del mese vecchio è la sola gamba apertura)
        vecchi = {cols[a]: sg * w0 * vivo[q] * m[-1, q] / V[-1] for q, (a, sg) in enumerate(pos)}
        note["mesi"] += 1
    primo = cal[segnali[0] + 1]
    lorda = (fattore - 1.0)[cal >= primo]
    netta = (fattore - 1.0 - extra - extra_costi)[cal >= primo]
    senza_costi = lorda
    note["turnover_medio_per_mese"] = float(np.mean(note["turnover_medio_per_mese"])) if note["turnover_medio_per_mese"] else None
    return netta, senza_costi, note, (lorda - extra[cal >= primo])


def ols_hac(y, x, ritardi=20):
    X = np.column_stack([np.ones(len(x)), x]); beta = np.linalg.solve(X.T @ X, X.T @ y)
    e = y - X @ beta; Z = X * e[:, None]; S = Z.T @ Z
    for k in range(1, ritardi + 1):
        G = Z[k:].T @ Z[:-k]; S += (1 - k / (ritardi + 1)) * (G + G.T)
    inv = np.linalg.inv(X.T @ X); cov = inv @ S @ inv
    return beta, beta / np.sqrt(np.diag(cov))


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        return ""


def main():
    O, C, cal, dol, uni = carica()
    spy = giornalieri_yahoo(["SPY"])["SPY"]["AdjClose"].pct_change()
    out, righe = {}, []
    for nome, (n, fin) in VARIANTI.items():
        ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        base = {"ora_utc": ora, "prova": 16, "variante": nome, "parametri": json.dumps({"n": n, "finestra": fin}), "scala": "giorni di borsa",
                "commit": commit(), "seme": SEME}
        try:
            netta, lorda, note, solo_prestito = esegui(O, C, cal, dol, uni, n, fin)
            controlla_serie(netta, prova=16)
            bench = spy.reindex(netta.index)
            r = esame(netta, bench)
            b, t = ols_hac(netta.to_numpy(), bench.fillna(0).to_numpy())
            r["beta"], r["alfa_annuo"], r["t_alfa"] = float(b[1]), float(b[0] * GIORNI), float(t[0])
            r["beta_ok"] = bool(-0.3 <= b[1] <= 0.3)
            r["senza_costi"] = esame(lorda, bench)["misure"]
            r["ultimi5_2020_2024"] = esame(netta[netta.index.year >= 2020], bench)
            r["cinque_anni_peggiori"] = dict(sorted(r["per_anno_composto"].items(), key=lambda kv: kv[1])[:5])
            mens = (1 + netta).groupby([netta.index.year, netta.index.month]).prod() - 1
            r["mesi_peggiori"] = {f"{a}-{m:02d}": float(v) for (a, m), v in mens.nsmallest(5).items()}
            f = lambda a, bb: float((1 + netta[(netta.index >= a) & (netta.index <= bb)]).prod() - 1)
            r["marzo_maggio_2020"], r["anno_2022"] = f("2020-03-01", "2020-05-31"), f("2022-01-01", "2022-12-31")
            r["note"] = note
            r["passa"] = bool(r["esame"]["passa_esame_e_confronto"] and r["beta_ok"] and
                              r["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.80)
            esito = "passa tutto" if r["passa"] else "non passa: " + "; ".join(
                r["esame"]["motivi"] + ([] if r["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non sopra lo SPY"]) +
                ([] if r["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.80 else [f"prob. battere SPY {r['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} sotto 0,80"]) +
                ([] if r["beta_ok"] else [f"beta {b[1]:.2f} fuori da -0,3/+0,3"]))
            netta.to_csv(RIS / f"serie_{nome[0]}.csv", header=["netto"])
            out[nome] = r
            righe.append({**base, "giorni": r["misure"]["giorni"], "sharpe": round(r["misure"]["sharpe"], 3), "annuo": round(r["misure"]["annuo_composto"], 4),
                          "discesa_max": round(r["misure"]["discesa_max"], 4), "beta": round(r["beta"], 3), "t_robusto": round(r["in_vigore"]["t_robusto"], 2),
                          "esito": esito, "note": json.dumps(note)})
        except Exception as e:   # anche la variante fallita si registra
            righe.append({**base, "esito": f"errore: {e!r}", "note": ""})
            raise
        finally:
            f_ = QUI / "varianti.csv"
            pd.DataFrame(righe[-1:]).to_csv(f_, mode="a", header=not f_.exists(), index=False)
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    for nome, r in out.items():
        print(nome, "|", righe[[x["variante"] for x in righe].index(nome)]["esito"][:150])


if __name__ == "__main__":
    main()
