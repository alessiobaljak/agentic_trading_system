"""Con quale capitale ognuna delle dieci strategie a pesi del paper fa quello che la ricerca calcola (2 gennaio 2027). Solo 2021-2024.

Uso, dentro una copia del repository (vedi `capitale_2027-01-02.py prepara`):
    cd <copia> && PYTHONPATH=. python3 <repository>/audits/repro/capitale_paper_2027-01-02.py <uscita.json>

Il motore è quello della prova 283 (stessi pesi, minimi, passi, spese a limite, chiusure come il bot, niente stop), riscritto qui con in più il valore degli
ordini saltati; la parità con la 283 a 1.000 e 10.000 USDT si controlla all'inizio. Due conti: «cresce» (parte da K e reinveste, come la 283) e «fisso»
(il conto resta K per quattro anni: dice come va un conto grande K in qualunque momento, non solo all'inizio).
Strategie: G1, G1T (tendenza), G1TM (a metà), G11, G1N (neutra), F5, F5T, F5TC (tetto 30%), F5TB (tetto 50%), F5TL (tendenza solo sulle comprate, tetto 50%).
"""
import json
import math
import sys
import time

import numpy as np
import pandas as pd

from research.programma6 import ottava as ot, ventiquattresima as vq  # noqa: F401
from research.programma7 import duecentosettantacinquesima as d275, duecentottantaduesima as d282, duecentottantatreesima as d283
from research.programma7 import trecentoduesima as d302, ventiquattresima as f5n

CAP = (200, 300, 500, 1000, 2000, 5000, 10000, 100000)
EPS, MM = 1e-6, 1.5


def motore(W, R, F, O, decide, cap0, d, minimi, cresce):
    """Come `duecentottantatreesima.motore` con regola «bot»; in più il valore degli ordini voluti e saltati e le posizioni nuove non aperte."""
    T, S = W.shape
    vmin, passo, qmin, Cb, Cs = d["vmin"], d["passo"], d["qmin"], d["Cb"], d["Cs"]
    R0, vivo = np.nan_to_num(R), np.isfinite(O) & (O > 0)
    O0 = np.where(vivo, O, 0.0)
    sv = passo * O0
    sv1 = np.where(sv > 0, sv, 1.0)
    P, cap, x = np.zeros(S), float(cap0), np.zeros(T)
    n = dict(voluti=0, saltati=0, v_voluto=0.0, v_saltato=0.0, aperture=0, non_aperte=0, fuori=0.0, giorni=0, esposto=0.0, voluta=0.0)
    for k in range(T):
        base = cap if cresce else float(cap0)
        if base <= 0:
            break
        spese = 0.0
        if decide[k]:
            obi = W[k] * base
            delta = obi - P
            fare = np.abs(delta) > 1e-9
            if minimi:
                q = np.where(sv[k] > 0, np.floor(np.abs(delta) / sv1[k] + EPS) * sv[k], np.abs(delta))
                chiude = obi == 0
                q = np.where(chiude & (np.abs(delta) - q < sv[k] + 1e-12), np.abs(delta), q)
                ok = vivo[k] & (q > 1e-12) & (q >= qmin * O0[k] - 1e-12) & (chiude | (q >= vmin - 1e-12))
                dd = np.where(ok & fare, np.sign(delta) * q, 0.0)
            else:
                dd = np.where(fare, delta, 0.0)
            fare &= vivo[k]                                   # si contano solo gli ordini nei giorni con un prezzo (i buchi del pannello non sono minimi)
            salto = fare & (dd == 0)
            nuova = fare & (P == 0) & (obi != 0)
            n["voluti"] += int(fare.sum())
            n["saltati"] += int(salto.sum())
            n["v_voluto"] += float(np.abs(delta[fare]).sum()) / base
            n["v_saltato"] += float(np.abs(delta - dd)[fare].sum()) / base
            n["aperture"] += int(nuova.sum())
            n["non_aperte"] += int((nuova & salto).sum())
            P = P + dd
            spese = float((np.abs(dd) * np.where(dd > 0, Cb[k], Cs[k])).sum())
            n["fuori"] += float(np.abs(P / base - W[k])[vivo[k]].sum())
            n["esposto"] += float(np.abs(P).sum()) / base
            n["voluta"] += float(np.abs(W[k]).sum())
            n["giorni"] += 1
        netto = float(P @ R0[k]) - spese - float(P @ F[k])
        x[k] = netto / base
        P = P * (1 + R0[k])
        if cresce:
            cap += netto
    return x, n


def misura(x, giorni, rif=None):
    E = np.r_[1.0, np.cumprod(1 + x)]
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    w = pd.Series(x).groupby(np.arange(len(x)) // 7).apply(lambda s: float(np.prod(1 + s) - 1)).to_numpy()
    out = {"anno": float(E[-1] ** (365 / len(x)) - 1), "volte": float(E[-1]), "sharpe": float(x.mean() / x.std(ddof=1) * math.sqrt(365)),
           "discesa": float((E / np.maximum.accumulate(E) - 1).min()), "per_anno": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))}}
    if rif is not None:
        out["correlazione_settimane"] = float(np.corrcoef(w, rif[1])[0, 1])
        out["sharpe_su_senza"] = out["sharpe"] / rif[0]
    return out, w


def main():
    t0 = time.time()
    cx = d275.contesto()
    dt = d283.prepara_dati(cx)
    print(f"dati {time.time() - t0:.0f}s", flush=True)
    pan, ps, giorni = cx["pan"], cx["ps"], cx["giorni"]
    cx["lun"] = ps["lunedi"] - pan["t0"]
    cx["sig_s"] = ot.sigma_30(pan, cx["lun"])
    righe = np.flatnonzero(ps["lunedi"] >= giorni[0])
    fin, pre, *_ = d302.pesi(cx)
    beta = f5n.beta_delle_monete(pan, cx["Ud"], cx["idx"])
    WN = f5n.scala_neutra(cx["W"]["G1"], beta)[0]
    sett = lambda W: np.repeat(W[righe], 7, axis=0)
    W = {"G1": dt["pes"]["G1"], "G1T": dt["pes"]["G1 T1_s"], "G1TM": dt["pes"]["G1 T1_m"], "G11": cx["W"]["G11"], "G1N": WN, "F5": dt["pes"]["F5"],
         "F5T": dt["pes"]["F5 T1_s"], "F5TC": sett(d282.tetto(pre["F5TB"], 0.30)[0]), "F5TB": sett(fin["F5TB"]), "F5TL": sett(fin["SQ-C"])}
    usate = np.flatnonzero(np.any([(w != 0).any(axis=0) for w in W.values()], axis=0))
    dt["Cb"], dt["Cs"], _ = d283.costi_limite(cx, usate)
    lun = np.arange(len(giorni)) % 7 == 0
    out = {"parita": {}}
    for nome, w in W.items():
        dec = lun if nome.startswith("F5") else np.ones(len(giorni), bool)
        arg = (w * MM, cx["R"], cx["F"], dt["O"], dec)
        out[nome] = {"voluta": float(np.abs(w * MM)[dec].sum(axis=1).mean()), "monete": float((w != 0)[dec].sum(axis=1).mean())}
        for cresce in (True, False):
            x, _ = motore(*arg, 1000.0, dt, False, cresce)
            m, ws = misura(x, giorni)
            out[nome][f"{'cresce' if cresce else 'fisso'}_senza"] = m
            for c in CAP:
                x, n = motore(*arg, float(c), dt, True, cresce)
                mm, _ = misura(x, giorni, (m["sharpe"], ws))
                g = max(1, n["giorni"])
                mm |= {"ordini_saltati": n["saltati"] / max(1, n["voluti"]), "valore_saltato": n["v_saltato"] / max(1e-12, n["v_voluto"]),
                       "aperture_perse": n["non_aperte"] / max(1, n["aperture"]), "fuori_dai_pesi": n["fuori"] / g, "esposizione": n["esposto"] / g}
                out[nome][f"{'cresce' if cresce else 'fisso'}_{c}"] = mm
        print(nome, f"{time.time() - t0:.0f}s", flush=True)
    for a, b in (("G1", "G1"), ("G1T", "G1 T1_s"), ("G1TM", "G1 T1_m"), ("F5", "F5"), ("F5T", "F5 T1_s")):
        for c in (1000, 10000):
            r = d283.motore(dt["pes"][b] * MM, cx["R"], cx["F"], dt["O"], dt["decide"][b], float(c), dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"], dt["Cs"])
            out["parita"][f"{a} {c}"] = [float(np.prod(1 + r["x"])), out[a][f"cresce_{c}"]["volte"]]
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(out["parita"])


if __name__ == "__main__":
    main()
