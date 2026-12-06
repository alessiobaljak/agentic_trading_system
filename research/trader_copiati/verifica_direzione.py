"""Prova 175 (VERIFICA_DIREZIONE.md): la copia dei trader di Hyperliquid contro la sola direzione del mercato.
Riusa le funzioni di conto_hyperliquid.py (non modificato). Uso: python3 -m research.trader_copiati.verifica_direzione"""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from research.trader_copiati import conto_hyperliquid as ch
from research.src.prove import registra

QUI = Path(__file__).parent
USCITA = QUI / "risultati_verifica_direzione"
RITARDI = 6


def t_robusto(x, L=RITARDI):
    x = np.asarray(x, float)
    n = len(x)
    if n < L + 2:
        return None
    e = x - x.mean()
    v = e @ e / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / np.sqrt(v / n)) if v > 0 else None


def confronti(gg: pd.DataFrame):
    A, B = gg.copy(), gg.copy()
    pa, pb = [], []
    for p in gg["pesi"]:
        n = float(sum(p.values()))
        pa.append({"BTCUSDT": n / 2, "ETHUSDT": n / 2})
        pb.append({s: n / len(p) for s in p} if p else {})
    A["pesi"], B["pesi"] = pa, pb
    return A, B


def main():
    from research.programma6 import esecuzione as es
    from research.programma6 import seconda as sc
    pan = sc.pannello()
    simboli = set(pan["simboli"])
    tutti = {n: ch.giri(simboli, p, u, d) for n, (p, u, d) in ch.GRUPPI.items()}
    tutti = {k: v for k, v in tutti.items() if not v.empty}
    confr = {k: confronti(v) for k, v in tutti.items()}
    usati = sorted({s for gg in tutti.values() for p in gg["pesi"] for s in p} | {"BTCUSDT", "ETHUSDT"})
    dal, al = min(g["ora"].min() for g in tutti.values()), datetime.now(timezone.utc) - timedelta(days=1)
    for s in usati:
        ch.scarica_giorni(s, dal, al)
    ore = {s: es.ore_di(s) for s in usati}
    costo = dict(zip(pan["simboli"], sc.costi_moneta(pan["simboli"])))
    jj = {s: i for i, s in enumerate(pan["simboli"])}
    USCITA.mkdir(parents=True, exist_ok=True)
    esito = {}
    for nome, gg in tutti.items():
        A, B = confr[nome]
        rc, ra, rb = (ch.tratti(x, ore, costo, pan["funding"], pan["t0"], jj, sc.data) for x in (gg, A, B))
        m = min(len(rc), len(ra), len(rb))
        d = pd.DataFrame({"dal": [r["dal"] for r in rc[:m]], "copia": [r["netto"] for r in rc[:m]],
                          "A": [r["netto"] for r in ra[:m]], "B": [r["netto"] for r in rb[:m]],
                          "n": [r["netto_lungo"] for r in rc[:m]]})
        d["copia_meno_A"], d["copia_meno_B"] = d["copia"] - d["A"], d["copia"] - d["B"]
        slug = {"migliori del mese": "migliori", "migliori del mese, a esposizione uguale": "uguale"}.get(nome, "balene")
        d.to_csv(USCITA / f"giri_{slug}.csv", index=False)
        comp = lambda s: float((1 + s).prod() - 1)  # noqa: E731
        sa, sb = float(d["copia_meno_A"].sum()), float(d["copia_meno_B"].sum())
        ta, tb = t_robusto(d["copia_meno_A"]), t_robusto(d["copia_meno_B"])
        su = d["A"] > 0
        passa = bool(sa > 0 and sb > 0 and ta is not None and tb is not None and ta > 2 and tb > 2)
        e = {"giri": int(m), "dal": d["dal"].iloc[0], "rendimento_copia": comp(d["copia"]), "rendimento_A": comp(d["A"]),
             "rendimento_B": comp(d["B"]), "somma_copia": float(d["copia"].sum()), "somma_A": float(d["A"].sum()),
             "somma_B": float(d["B"].sum()), "somma_non_direzione_contro_A": sa, "t_contro_A": ta,
             "somma_non_direzione_contro_B": sb, "t_contro_B": tb, "correlazione_copia_A": float(np.corrcoef(d["copia"], d["A"])[0, 1]),
             "giri_A_sale": int(su.sum()), "copia_nei_giri_A_sale_somma": float(d.loc[su, "copia"].sum()),
             "A_nei_giri_A_sale_somma": float(d.loc[su, "A"].sum()), "netto_lungo_medio": float(d["n"].mean()),
             "esito": "passa" if passa else "bocciato"}
        esito[nome] = e
        registra("verifica_direzione", slug, {"gruppo": nome, "ritardi": RITARDI, "confronti": ["A", "B"]},
                 "giri da 4 ore", m, {k: v for k, v in e.items() if k not in ("dal",)}, e["esito"], seme=0)
    (USCITA / "esito.json").write_text(json.dumps(esito, ensure_ascii=False, indent=1))
    pc = lambda v: f"{100*v:+.1f}%"  # noqa: E731
    for n, e in esito.items():
        print(f"{n[:28]:28} giri {e['giri']} copia {pc(e['rendimento_copia'])} A {pc(e['rendimento_A'])} B {pc(e['rendimento_B'])} "
              f"| non-dir vs A {pc(e['somma_non_direzione_contro_A'])} t {e['t_contro_A']:.2f} vs B {pc(e['somma_non_direzione_contro_B'])} "
              f"t {e['t_contro_B']:.2f} | {e['esito']}")


if __name__ == "__main__":
    main()


def giri_mercato_sale():
    """Per informazione: i giri in cui il mercato sale (A/n > 0: il rendimento di A diviso la sua esposizione netta, spese comprese
    ma piccole) e la copia in quei giri. Legge i file per giro già scritti da main()."""
    out = {}
    for slug in ("migliori", "uguale", "balene"):
        d = pd.read_csv(USCITA / f"giri_{slug}.csv")
        d = d[d["n"].abs() > 1e-9]
        su = d["A"] / d["n"] > 0
        out[slug] = {"giri_mercato_sale": int(su.sum()), "giri": int(len(d)), "copia_somma_nei_giri_su": float(d.loc[su, "copia"].sum()),
                     "A_somma_nei_giri_su": float(d.loc[su, "A"].sum()), "copia_somma_nei_giri_giu": float(d.loc[~su, "copia"].sum()),
                     "A_somma_nei_giri_giu": float(d.loc[~su, "A"].sum())}
    (USCITA / "giri_mercato_sale.json").write_text(json.dumps(out, indent=1))
    return out
