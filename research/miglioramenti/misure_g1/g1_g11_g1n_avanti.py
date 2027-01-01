"""Voce 6 di MIGLIORARE_G1: G11 (funding fresco) e G1 neutra contro G1 nel paper del bot, in avanti.

Dalle risposte «stato» della macchina (ops/results/): per ogni giorno UTC la prima lettura dopo le 00:20, la stessa per i tre conti.
Differenza del giorno = prezzo + funding + costi (dai totali scritti nella stessa sezione). Solo lettura; non cambia nessuna strategia.
Uso: python3 -m research.miglioramenti.misure_g1.g1_g11_g1n_avanti
"""
import csv
import math
import re
from datetime import datetime
from pathlib import Path

import numpy as np

QUI = Path(__file__).parent
RIS = QUI.parents[2] / "ops" / "results"
SEZ = {"G1": "## Paper G1 (", "G11": "## Paper G11", "G1N": "## Paper G1N"}
RE = re.compile(r"equity: \*\*\$([\d,.]+)\*\* su \$10,000.*?costi \$([\d,.]+) · funding pagato \$(-?[\d,.]+)")


def leggi(testo):
    out = {}
    for k, titolo in SEZ.items():
        i = testo.find(titolo)
        if i < 0:
            continue
        s = testo[i:testo.find("\n## ", i + 5) if testo.find("\n## ", i + 5) > 0 else None]
        t = re.search(r"stato: \*\*acceso\*\* \((\d{4}-\d\d-\d\d \d\d:\d\d) UTC\)", s)
        m = RE.search(s)
        if t and m:
            out[k] = (datetime.strptime(t.group(1), "%Y-%m-%d %H:%M"),) + tuple(float(x.replace(",", "")) for x in m.groups())
    return out


def giorni():
    letture = []
    for f in RIS.glob("*stato*.md"):
        x = leggi(f.read_text(encoding="utf-8", errors="ignore"))
        if len(x) == 3:
            letture.append((max(v[0] for v in x.values()), x))
    scelte = {}
    for t, x in sorted(letture, key=lambda a: a[0]):
        if (t.hour, t.minute) >= (0, 20) and t.date() not in scelte:
            scelte[t.date()] = x
    return sorted(scelte.items())


def t_di(d):
    return float(d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))) if len(d) > 2 and d.std() > 0 else float("nan")


def discesa(r):
    eq = np.cumprod(np.r_[1.0, 1 + r])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def main():
    g = giorni()
    righe = []
    for (da, a), (db, b) in zip(g, g[1:]):
        riga = {"da": da.isoformat(), "a": db.isoformat(), "giorni": (db - da).days}
        for k in SEZ:
            e0, c0, f0 = a[k][1:]
            e1, c1, f1 = b[k][1:]
            riga[k] = e1 / e0 - 1
            riga[k + "_funding"] = -(f1 - f0) / e0
            riga[k + "_costi"] = -(c1 - c0) / e0
            riga[k + "_prezzo"] = riga[k] - riga[k + "_funding"] - riga[k + "_costi"]
        righe.append(riga)
    with open(QUI / "g1_g11_g1n_avanti.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0]))
        w.writeheader()
        w.writerows({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in righe)
    v = {k: np.array([r[k] for r in righe]) for k in righe[0] if k not in ("da", "a")}
    print(f"intervalli {len(righe)} (il piu' lungo {int(v['giorni'].max())} giorni), dal {righe[0]['da']} al {righe[-1]['a']}")
    for k in SEZ:
        print(f"{k:4s} composto {np.prod(1 + v[k]) - 1:+.2%}  discesa {discesa(v[k]):.2%}  oscillazione {v[k].std(ddof=1):.2%}  "
              f"somme: prezzo {v[k + '_prezzo'].sum():+.2%} funding {v[k + '_funding'].sum():+.2%} costi {v[k + '_costi'].sum():+.2%}")
    for k in ("G11", "G1N"):
        d = v[k] - v["G1"]
        parti = " ".join(f"{p} {(v[k + '_' + p] - v['G1_' + p]).sum():+.2%}" for p in ("prezzo", "funding", "costi"))
        senza = d[np.argsort(-np.abs(d))[5:]]
        sett = {}
        for r, x in zip(righe, d):
            sett[datetime.fromisoformat(r["da"]).isocalendar()[:2]] = sett.get(datetime.fromisoformat(r["da"]).isocalendar()[:2], 0) + x
        s = np.array(list(sett.values()))
        prima = d[[r["a"] <= "2026-12-08" for r in righe]]
        dopo = d[[r["a"] > "2026-12-08" for r in righe]]
        print(f"{k}-G1: somma {d.sum():+.2%} ({parti}); t {t_di(d):+.2f}; settimane a favore {int((s > 0).sum())}/{len(s)}, t settimanale {t_di(s):+.2f}")
        print(f"   osc. differenza {d.std(ddof=1):.2%}; correlazione {np.corrcoef(v[k], v['G1'])[0, 1]:.3f}; senza i 5 giorni piu' grandi {senza.sum():+.2%}; "
              f"fino all'8 dic {prima.sum():+.2%} (n {len(prima)}), dopo {dopo.sum():+.2%} (n {len(dopo)})")


if __name__ == "__main__":
    main()
