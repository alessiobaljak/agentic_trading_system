"""Le misure del portfolio-allocator del 18 dicembre 2026 sul confronto per il conto vero di gennaio.

Legge solo le serie dei giorni di `allocazione/confronto_gennaio/` (sei conti al 300% con lo stop, codice `allocazione/confronto_gennaio.py`)
e le risposte «stato» della macchina (`ops/results/*stato*.md`) per i giorni in avanti. Non ricalcola niente del motore.
Scrive `allocazione/reports/2026-12-18_misure.json`. Uso (dalla radice del repo): python3 allocazione/reports/2026-12-18_misure.py
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
D = RADICE / "allocazione" / "confronto_gennaio"
OUT = Path(__file__).with_suffix(".json")
NOMI = {"F5": "strategia_F5", "G1": "strategia_G1", "G11": "strategia_G11", "G1N": "strategia_G1N",
        "F5G11": "miscela_F5_G11", "Q4": "miscela_quattro"}
CHIUSO = pd.Timestamp("2024-12-30")


def serie():
    R = pd.DataFrame({k: pd.read_csv(D / f"{f}.csv.gz").set_index("giorno")["rendimento"] for k, f in NOMI.items()})
    R.index = pd.to_datetime(R.index * 86400, unit="s")
    return R


def sharpe(x):
    return float(x.mean() / x.std() * np.sqrt(365))


def sharpe_sett(df):
    w = (1 + df).resample("W-SUN").prod() - 1
    return {k: round(float(w[k].mean() / w[k].std() * np.sqrt(52)), 3) for k in df}


def t_nw(d, L=7):
    d = np.asarray(d)
    x = d - d.mean()
    n = len(x)
    s = (x * x).sum() / n
    for l in range(1, L + 1):
        s += 2 * (1 - l / (L + 1)) * (x[l:] * x[:-l]).sum() / n
    return float(d.mean() / np.sqrt(s / n))


def ricampiona(df, a, b, blocco, nrep=1000, seme=12345):
    """Ricampionamento a blocchi di giorni (tiene la correlazione fra le due): quante volte lo Sharpe di a non supera quello di b."""
    rng = np.random.default_rng(seme)
    x = df[[a, b]].to_numpy()
    n = len(x)
    nb = int(np.ceil(n / blocco))
    res = []
    for _ in range(nrep):
        st = rng.integers(0, n - blocco + 1, nb)
        y = x[(st[:, None] + np.arange(blocco)).ravel()[:n]]
        res.append(sharpe(pd.Series(y[:, 0])) - sharpe(pd.Series(y[:, 1])))
    res = np.array(res)
    return {"quota_minore_o_uguale_0": round(float((res <= 0).mean()), 3), "mediana": round(float(np.median(res)), 3),
            "p5": round(float(np.percentile(res, 5)), 3), "p95": round(float(np.percentile(res, 95)), 3)}


def avanti():
    """Equity dei quattro paper del bot, una risposta «stato» al giorno (l'ultima del giorno)."""
    sez = {"F5": "## Paper F5", "G1": "## Paper G1 ", "G11": "## Paper G11", "G1N": "## Paper G1N"}
    vis = {}
    for f in sorted((RADICE / "ops" / "results").glob("*stato*.md")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"ultimo heartbeat: (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", t)
        if not m:
            continue
        eq = {}
        for k, ti in sez.items():
            i = t.find(ti)
            e = re.search(r"equity: \*\*\$([0-9,\.]+)\*\*", t[i:i + 600]) if i >= 0 else None
            if e:
                eq[k] = float(e.group(1).replace(",", ""))
        if len(eq) == 4:
            vis[m.group(1)] = eq
    df = pd.DataFrame(vis).T.sort_index()
    r = df.pct_change().dropna()
    mix = (r["F5"] + r["G11"]) / 2
    return {"da": r.index[0], "a": r.index[-1], "rendimenti": len(r), "corr_giorni": r.corr().round(3).to_dict(),
            "composto_pct": ((1 + r).prod() - 1).mul(100).round(2).to_dict(),
            "meta_e_meta_F5_G11_composto_pct": round(float(((1 + mix).prod() - 1) * 100), 2),
            "vol_giorno_pct": {"F5": round(float(r.F5.std() * 100), 2), "G11": round(float(r.G11.std() * 100), 2),
                               "meta_e_meta": round(float(mix.std() * 100), 2)}}


def stop_agosto_2026(R):
    """La parte F5 dentro la miscela (che non ha lo stop) ricavata dalla miscela e da G11 con le quote del lunedì 3 agosto 2026:
    quanto è costato a F5 da sola lo stop del 6 agosto 2026 alle 06 UTC. Stima: la miscela non è esattamente la somma delle parti."""
    x = R["2026-08-03":"2026-08-16"]
    vf = vg = 0.5
    parte = sola = 1.0
    righe = []
    for d, r in x.iterrows():
        if d.weekday() == 0:
            vf = vg = (vf + vg) / 2
        wf = vf / (vf + vg)
        rf = (r.F5G11 - (1 - wf) * r.G11) / wf
        vf *= 1 + rf
        vg *= 1 + r.G11
        parte *= 1 + rf
        sola *= 1 + r.F5
        righe.append({"giorno": str(d.date()), "F5_parte_stimata_pct": round(rf * 100, 2), "F5_da_sola_pct": round(r.F5 * 100, 2)})
    p10 = 1.0
    s10 = 1.0
    for rr in righe:
        if rr["giorno"] <= "2026-08-10":
            p10 *= 1 + rr["F5_parte_stimata_pct"] / 100
            s10 *= 1 + rr["F5_da_sola_pct"] / 100
    fin = float((1 + R["F5"][CHIUSO:]).prod())
    return {"giorni": righe, "rapporto_3_10_agosto_parte_su_sola": round(p10 / s10, 3),
            "F5_chiuso_composto": round(fin, 3), "F5_chiuso_senza_quello_stop_stima": round(fin * p10 / s10, 2)}


def partenze(R):
    """Partenze ogni lunedì dal 4 gennaio 2021 al 1° dicembre 2025, un anno di serie (che contiene già gli stop della simulazione:
    è una stima). Stop = valore di fine giorno sotto il 65% del massimo dalla partenza."""
    out = {}
    starts = pd.date_range("2021-01-04", "2025-12-01", freq="W-MON")
    for k in R:
        tocca = sotto = 0
        minimi = []
        for s in starts:
            x = R[k][(R.index >= s) & (R.index < s + pd.Timedelta(days=365))].to_numpy()
            e = np.cumprod(1 + x)
            m = np.maximum.accumulate(np.concatenate([[1.0], e]))[1:]
            hit = np.flatnonzero(e <= 0.65 * m)
            minimi.append(float(e.min()))
            if len(hit):
                tocca += 1
                sotto += bool(e[hit[0]] < 0.66)
        out[k] = {"partenze": len(starts), "quota_stop_entro_un_anno": round(tocca / len(starts), 3),
                  "quota_stop_con_conto_sotto_660_su_1000": round(sotto / len(starts), 3),
                  "saldo_minimo_primo_anno_da_1000_mediano": round(1000 * float(np.median(minimi))),
                  "saldo_minimo_primo_anno_da_1000_peggiore": round(1000 * min(minimi))}
    return out


def main():
    R = serie()
    per = {"sviluppo": R[R.index < CHIUSO], "chiuso": R[R.index >= CHIUSO], "totale": R,
           "luglio2021_2024": R[(R.index >= "2021-07-01") & (R.index < CHIUSO)],
           "2023_2024": R[(R.index >= "2023-01-01") & (R.index < CHIUSO)], "dal2023": R[R.index >= "2023-01-01"]}
    out = {"periodi": {}}
    for p, df in per.items():
        out["periodi"][p] = {"giorni": len(df), "sharpe_giorni": {k: round(sharpe(df[k]), 3) for k in df},
                             "sharpe_settimane": sharpe_sett(df),
                             "composto_annuo_pct": {k: round(float((np.prod(1 + df[k]) ** (365 / len(df)) - 1) * 100), 1) for k in df},
                             "volatilita_annua_pct": {k: round(float(df[k].std() * np.sqrt(365) * 100), 1) for k in df},
                             "corr_giorni": df.corr().round(3).to_dict(),
                             "corr_settimane": ((1 + df).resample("W-SUN").prod() - 1).corr().round(3).to_dict()}
    out["anni"] = {int(y): {"sharpe": {k: round(sharpe(df[k]), 2) for k in df}} for y, df in R.groupby(R.index.year)}
    out["contro_F5"] = {}
    for p in ("sviluppo", "chiuso", "totale", "dal2023"):
        df = per[p]
        out["contro_F5"][p] = {}
        for a in ("G1", "G11", "G1N", "F5G11", "Q4"):
            d = df[a] - df["F5"]
            out["contro_F5"][p][a] = {"diff_sharpe": round(sharpe(df[a]) - sharpe(df["F5"]), 3),
                                      "diff_media_punti_anno": round(float(d.mean() * 365 * 100), 1), "t_nw7": round(t_nw(d), 2),
                                      "ricampionamento_blocchi_28g": ricampiona(df, a, "F5", 28),
                                      "ricampionamento_blocchi_91g": ricampiona(df, a, "F5", 91)}
    out["rumore_28_giorni"] = {}
    for a in ("F5G11", "G11", "G1"):
        d = R[a] - R["F5"]
        out["rumore_28_giorni"][a] = {"corr_con_F5": round(float(R[a].corr(R["F5"])), 3),
                                      "dev_std_differenza_giorno_pct": round(float(d.std() * 100), 2),
                                      "soglia_due_errori_28g_punti": round(float(2 * d.std() * np.sqrt(28) * 100), 1),
                                      "differenza_media_attesa_28g_punti": round(float(d.mean() * 28 * 100), 2)}
    out["stop_agosto_2026"] = stop_agosto_2026(R)
    out["partenze_un_anno"] = partenze(R)
    out["avanti_paper"] = avanti()
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    t = out["periodi"]["totale"]
    print("totale Sharpe", t["sharpe_giorni"])
    print("luglio 2021-2024 Sharpe", out["periodi"]["luglio2021_2024"]["sharpe_giorni"])
    print("stop agosto 2026", out["stop_agosto_2026"]["F5_chiuso_senza_quello_stop_stima"])


if __name__ == "__main__":
    main()
