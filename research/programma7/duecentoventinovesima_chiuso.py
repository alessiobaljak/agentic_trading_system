"""Prova 229 sul periodo chiuso (dal 1° gennaio 2025 all'ultimo giorno dei dati): lo stesso calcolo di `duecentoventinovesima.py`, con le
stesse funzioni senza cambiarle (`costruisci`, `scelte_A`, `scelte_modello`, `serie_variante`). Il periodo chiuso si apre una volta sola per
questa prova (DUECENTOVENTINOVESIMA.md, sezione «Il periodo chiuso e gli ultimi giorni»; `vault.segna_apertura(229, ...)` lo scrive la
sessione principale).

Le decisioni e i modelli partono dal 4 gennaio 2021 come nel calcolo di sviluppo (i primi 365 giorni F5, terzili sui 365 giorni prima, modelli
stimati ogni primo del mese su tutti i giorni prima): nel 2025 i giorni passati sono quelli veri, senza alcun ritocco. Le scelte fino al
31 dicembre 2024 si confrontano con i file dello sviluppo (`giorni_A/B/C.csv.gz`): se differiscono, lo dice.

Una variante regge se, dal 1° gennaio 2025: rendimento composto almeno pari a quello di F5 da sola e a quello delle quattro a quote fisse, e
discesa piu' grande non oltre 1,5 volte quella del periodo di sviluppo (stessa misura, sui giorni). Si scrive anche la strategia scelta in
ognuno degli ultimi 10 giorni e il rendimento che ne viene.
**Nessun ritocco dopo aver visto il periodo chiuso.** Scrive solo file `vault_*` in risultati_duecentoventinovesima/.

Uso:  python3 -m research.programma7.duecentoventinovesima_chiuso    # SOLO dopo vault.segna_apertura(229, ...)
Senza l'apertura scritta si ferma con vault.PeriodoChiuso prima di leggere qualunque dato.
"""
from __future__ import annotations

import json
import sys
import traceback

import numpy as np
import pandas as pd

from research.programma7 import duecentoventinovesima as d

PRIMO_CHIUSO = None          # il primo giorno del 2025 (si calcola in main)


def sharpe_giorni(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(365))


def analizza(b: dict, k0: int, sviluppo: dict | None, scelte_sviluppo: dict | None = None) -> dict:
    """Le misure dei giorni dall'indice ``k0`` in poi per A, B, C e i confronti. ``sviluppo``: il risultati.json dello sviluppo (discesa
    giornaliera per il tetto di 1,5 volte). ``scelte_sviluppo``: {variante: scelte (nomi) del file dello sviluppo} per il controllo."""
    giorni, N = b["giorni"], b["N"]
    T = len(giorni)
    out = {"primo_giorno": int(giorni[k0]), "ultimo_giorno": int(giorni[-1]), "giorni": int(T - k0), "varianti": {}}
    fisse = N.mean(axis=1)
    base = {n: N[k0:, i] for i, n in enumerate(d.NOMI)}
    base["quote_fisse"] = fisse[k0:]
    base["perfetta"] = N.max(axis=1)[k0:]
    out["base"] = {k: {"composto": float(np.prod(1 + v) - 1), "discesa": d.discesa(v), "sharpe_365": sharpe_giorni(v), "annuo": float(v.mean() * 365)}
                   for k, v in base.items()}
    tenute = {}
    for v in ("A", "B", "C"):
        tenuta = d.scelte_A(b)[0] if v == "A" else d.scelte_modello(b, v)
        r, sp, cambi = d.serie_variante(b, tenuta)
        tenute[v] = (tenuta, r, sp)
        x = r[k0:]
        m = {"composto": float(np.prod(1 + x) - 1), "discesa": d.discesa(x), "sharpe_365": sharpe_giorni(x), "annuo": float(x.mean() * 365),
             "cambi": int((tenuta[k0:][1:] != tenuta[k0:][:-1]).sum()), "spese_punti_anno": float(sp[k0:].sum() / (len(x) / 365) * 100),
             "quota_giorni": {d.NOMI[i]: float((tenuta[k0:] == i).mean()) for i in range(4)}}
        m["composto_F5"], m["composto_quote_fisse"] = out["base"]["F5"]["composto"], out["base"]["quote_fisse"]["composto"]
        disc_sv = (sviluppo or {}).get("discesa_giornaliera_sviluppo", {}).get(v)
        m["discesa_sviluppo_giornaliera"] = disc_sv
        m["regge"] = {"composto_almeno_F5": bool(m["composto"] >= m["composto_F5"]),
                      "composto_almeno_quote_fisse": bool(m["composto"] >= m["composto_quote_fisse"]),
                      "discesa_entro_1_5_volte_sviluppo": None if disc_sv is None else bool(m["discesa"] >= 1.5 * disc_sv)}
        m["regge"]["tutto"] = bool(all(x_ for x_ in m["regge"].values() if x_ is not None) and None not in m["regge"].values())
        # per anno e ultimi 10 giorni
        anni = pd.to_datetime(giorni[k0:] * 86400, unit="s").year
        m["per_anno_composto"] = {int(a): float(w) for a, w in ((1 + pd.Series(x)).groupby(anni).prod() - 1).items()}
        ult = []
        for k in range(T - 10, T):
            ult.append({"giorno": pd.Timestamp(int(giorni[k]) * 86400, unit="s").strftime("%Y-%m-%d"), "scelta": d.NOMI[int(tenuta[k])],
                        "netto_variante": float(r[k]), **{f"netto_{n}": float(N[k, i]) for i, n in enumerate(d.NOMI)}})
        m["ultimi_10"] = ult
        m["ultimi_10_composto"] = {"variante": float(np.prod([1 + u["netto_variante"] for u in ult]) - 1),
                                   **{n: float(np.prod(1 + N[T - 10:, i]) - 1) for i, n in enumerate(d.NOMI)}}
        if scelte_sviluppo and v in scelte_sviluppo:
            s = scelte_sviluppo[v]
            n_s = len(s)
            m["scelte_uguali_allo_sviluppo"] = {"giorni_confrontati": int(n_s),
                                                "differenti": int(sum(d.NOMI[int(t)] != q for t, q in zip(tenuta[:n_s], s)))}
        out["varianti"][v] = m
    return out, tenute


def main(log=print):
    sys.path.insert(0, str(d.RADICE))
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    cm = prove._commit()
    pan = vault.pannello_aperto(229)                       # si ferma qui se l'apertura non e' scritta
    ore = lambda s: vault.ore_aperte(229, s)               # noqa: E731
    try:
        b = d.costruisci(pan, ore, lambda x: None)
    except Exception as e:  # noqa: BLE001
        prove.registra(d.ID, "vault_costruzione", {"fase": "strategie e misure, periodo chiuso"}, "giorno", 0, {"errore": repr(e)}, "fallita",
                       note=traceback.format_exc()[-400:], seme=d.SEME, commit=cm)
        raise
    giorni = b["giorni"]
    k0 = int(np.flatnonzero(giorni == vault.GIORNO_FINE + 1)[0])        # 1° gennaio 2025
    sviluppo = json.loads((d.RIS / "risultati.json").read_text())
    scelte = {v: pd.read_csv(d.RIS / f"giorni_{v}.csv.gz")["scelta"].tolist() for v in ("A", "B", "C")}
    try:
        res, tenute = analizza(b, k0, sviluppo, scelte)
    except Exception as e:  # noqa: BLE001
        prove.registra(d.ID, "vault_analisi", {"fase": "A, B, C sul periodo chiuso"}, "giorno", int(len(giorni) - k0), {"errore": repr(e)}, "fallita",
                       note=traceback.format_exc()[-400:], seme=d.SEME, commit=cm)
        raise
    for v, m in res["varianti"].items():
        prove.registra(d.ID, f"vault_{v}", {"variante": v, "periodo": "dal 2025-01-01 all'ultimo giorno dei dati", "giorni": res["giorni"]}, "giorno",
                       res["giorni"], {k: m[k] for k in ("composto", "discesa", "sharpe_365", "cambi", "spese_punti_anno")},
                       "regge" if m["regge"]["tutto"] else "non regge", note="periodo chiuso, aperto una volta per la prova 229", seme=d.SEME, commit=cm)
    for v, (tenuta, r, sp) in tenute.items():
        g = pd.DataFrame({"giorno": giorni[k0:], "scelta": [d.NOMI[i] for i in tenuta[k0:]], "netto": r[k0:], "spesa_cambio": sp[k0:]})
        g.to_csv(d.RIS / f"vault_giorni_{v}.csv.gz", index=False)
        pd.DataFrame(res["varianti"][v]["ultimi_10"]).to_csv(d.RIS / f"vault_ultimi10_{v}.csv", index=False)
    pd.DataFrame(b["N"][k0:], index=giorni[k0:], columns=list(d.NOMI)).rename_axis("giorno").to_csv(d.RIS / "vault_giorni_strategie.csv.gz")
    righe = [{"nome": k, **m} for k, m in res["base"].items()]
    for v, m in res["varianti"].items():
        righe.append({"nome": v, **{c: m[c] for c in ("composto", "discesa", "sharpe_365", "annuo", "cambi", "spese_punti_anno")}, "regge": m["regge"]["tutto"]})
    pd.DataFrame(righe).to_csv(d.RIS / "vault_confronti.csv", index=False)
    (d.RIS / "vault_risultati.json").write_text(json.dumps({"commit": cm, **res}, indent=1, default=d.conv))
    log(f"periodo chiuso: {res['giorni']} giorni, fino al {res['ultimo_giorno']}")
    for k, m in res["base"].items():
        log(f"  {k}: composto {100 * m['composto']:+.1f}% discesa {100 * m['discesa']:.1f}%")
    for v, m in res["varianti"].items():
        log(f"  {v}: composto {100 * m['composto']:+.1f}% discesa {100 * m['discesa']:.1f}% cambi {m['cambi']} regge {m['regge']['tutto']} "
            f"ultimi 10 giorni {100 * m['ultimi_10_composto']['variante']:+.2f}% (G11 {100 * m['ultimi_10_composto']['G11']:+.2f}%)")
        if "scelte_uguali_allo_sviluppo" in m:
            log(f"     scelte fino al 2024 diverse dallo sviluppo: {m['scelte_uguali_allo_sviluppo']['differenti']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
