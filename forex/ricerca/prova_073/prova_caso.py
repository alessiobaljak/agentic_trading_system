"""Prova 073, sezione 7 delle regole: il prezzo a caso. Uso: python3 -m forex.ricerca.prova_073.prova_caso <da> <a> | confronto | esito"""
from __future__ import annotations
import sys
import numpy as np
import pandas as pd
from forex.ricerca.prova_073.calcolo import PASSAGGIO, QUI, simula

MIN, GIORNI = 1440, 260
SIGMA = 0.10 / np.sqrt(260 * 1440 * 12)


def prezzi(seme: int) -> np.ndarray:
    z = np.random.default_rng(seme).standard_normal(MIN * GIORNI * 12)
    return np.cumprod(1 + SIGMA * z)


def gioca(o, h, l, c, g):
    n = len(o); zero = np.zeros(n); r = np.zeros((GIORNI, 2))
    return simula(o, h, l, c, zero, zero, zero, zero, g, GIORNI, np.ones(GIORNI), r, r, r, 0, 1, 0.0)


def misura(seme: int, cinque: bool = False) -> dict:
    p = prezzi(seme); x = p.reshape(-1, 12)
    g = np.repeat(np.arange(GIORNI), MIN)
    if cinque: out = gioca(p, p, p, p, np.repeat(g, 12))
    else: out = gioca(x[:, 0], x.max(1), x.min(1), x[:, -1], g)
    r = out["rec"]; netto = r["lordo"] - r["comm"] - r["mercato"] + r["tasso"] + r["margine"]
    assert abs(netto.sum() - out["conto"][-1]) < 1e-6 * max(1, abs(netto).sum())
    return dict(seme=seme, guadagno=netto.sum(), valore=float(r["s"].sum()), pezzi=len(r), rifiuti=int(out["conti"][1]),
                aperti=int((r["stato"] == 3).sum()), anno=float(out["conto"][-1] * 0.048 / 40))


def main():
    if sys.argv[1] == "esito":
        d = pd.concat([pd.read_csv(f) for f in sorted(PASSAGGIO.glob("caso_*.csv"))]).sort_values("seme")
        assert list(d["seme"]) == list(range(1, 501))
        M = d["guadagno"].sum() / d["valore"].sum(); t = d["anno"].mean() / (d["anno"].std(ddof=1) / np.sqrt(len(d)))
        d.to_csv(QUI / "prova_a_caso.csv", index=False, float_format="%.6g")
        print(f"serie {len(d)} M={M*100:.5f}% t={t:.2f} passa={abs(M) <= 1e-4 and abs(t) <= 3}")
        print(f"pezzi medi {d['pezzi'].mean():.0f} aperti a fine {d['aperti'].mean():.0f} rifiuti medi {d['rifiuti'].mean():.1f} guadagno annuo medio {d['anno'].mean()*100:.4f}% dev {d['anno'].std()*100:.3f}%")
    elif sys.argv[1] == "confronto":
        a = pd.DataFrame([misura(s) for s in range(1, 21)]); b = pd.DataFrame([misura(s, True) for s in range(1, 21)])
        for nome, x in (("candele", a), ("5 secondi", b)):
            print(f"{nome}: M={x['guadagno'].sum()/x['valore'].sum()*100:.5f}% pezzi medi {x['pezzi'].mean():.0f} guadagno annuo medio {x['anno'].mean()*100:.4f}%")
        print(f"correlazione del guadagno annuo {np.corrcoef(a['anno'], b['anno'])[0,1]:.3f}")
        a.assign(guadagno_5s=b["guadagno"], anno_5s=b["anno"], pezzi_5s=b["pezzi"], valore_5s=b["valore"]).to_csv(PASSAGGIO / "confronto_20.csv", index=False)
    else:
        da, a = int(sys.argv[1]), int(sys.argv[2])
        pd.DataFrame([misura(s) for s in range(da, a + 1)]).to_csv(PASSAGGIO / f"caso_{da:03d}.csv", index=False)


if __name__ == "__main__":
    main()
