"""Prova 239 (DUECENTOTRENTANOVESIMA.md, regole 1cb27ca): F5 e G11 insieme, metà e metà.
Scelta sul 2021-2024 (dal 4 gennaio 2021 al 23 dicembre 2024); conferma 2025-2026 (serie vecchie, già viste: vale poco).
Uso (dalla radice del repo):  python3 -m research.programma7.duecentotrentanovesima
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import (sharpe, disc, comp, anni_neg, serie_del, riferimento_g1, misure, LUNEDI, CONF0, ULTIMO)
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentanovesima"
ID = "duecentotrentanovesima"
SEME = 239
GIRI = 200
PESI = {"50_50": 0.5, "70_30": 0.7, "30_70": 0.3}      # peso di F5


def miscela(f5, g11, w):
    return w * f5 + (1 - w) * g11


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    f5f = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    g11f = pd.read_csv(QUI / "risultati_tredicesima" / "settimane_G11.csv.gz", index_col=0)["netto"]
    for s in (f5f, g11f):
        assert s.index.is_unique
    f5, g11 = serie_del(f5f, LUNEDI), serie_del(g11f, LUNEDI)
    assert all(d in f5f.index and d in g11f.index for d in LUNEDI), "settimane mancanti"
    vault.controlla_serie(f5f[f5f.index <= ULTIMO], "settimane")
    vault.controlla_serie(g11f[g11f.index <= ULTIMO], "settimane")
    qd = quota(vault.pannello_sviluppo(), pd.Index(LUNEDI), False)
    rif = riferimento_g1(f5, qd)                      # 80% F5 + 20% Bitcoin, ribilanciato ogni lunedi', 0,05% sullo spostamento
    sb, db, nb = sharpe(f5), disc(f5), anni_neg(f5)
    sr, dr = sharpe(rif), disc(rif)
    out = {"commit": cm, "settimane_scelta": int(len(LUNEDI)), "F5": misure(f5), "G11": misure(g11), "riferimento_btc": misure(rif), "miscele": {}}
    cg = float(np.corrcoef(f5, g11)[0, 1])
    out["correlazione_F5_G11"] = cg
    for nome, w in PESI.items():
        m = miscela(f5, g11, w)
        sm = sharpe(m)
        rng = np.random.default_rng(SEME)
        gv = g11.to_numpy()
        gains = np.array([sharpe(w * f5.to_numpy() + (1 - w) * rng.permutation(gv)) - sb for _ in range(GIRI)])
        p95 = float(np.percentile(gains, 95))
        pos = float((gains < sm - sb).mean())
        r = {"peso_F5": w, "misure": misure(m), "guadagno_sharpe": sm - sb, "p95_caso": p95, "quota_giri_sotto_il_vero": pos,
             "c1_sharpe_piu_0_10": bool(sm - sb >= 0.10), "c2_discesa": bool(disc(m) >= db), "c3_anni_negativi": bool(anni_neg(m) <= nb),
             "c4_meglio_rif_btc": bool(sm > sr and disc(m) >= dr), "c5_contro_il_caso": bool(sm - sb > p95)}
        r["passa"] = all(r[k] for k in ("c1_sharpe_piu_0_10", "c2_discesa", "c3_anni_negativi", "c4_meglio_rif_btc", "c5_contro_il_caso"))
        m.rename("netto").to_frame().to_csv(RIS / f"miscela_{nome}.csv.gz")
        # conferma 2025-2026 (fino all'ultima settimana in comune)
        fine = min(int(f5f.index.max()), int(g11f.index.max()))
        ci = np.arange(CONF0, fine + 1, 7)
        assert all(d in f5f.index and d in g11f.index for d in ci)
        bc, gc = serie_del(f5f, ci), serie_del(g11f, ci)
        mc = miscela(bc, gc, w)
        r["conferma"] = {"settimane": int(len(ci)), "ultimo_lunedi": int(ci[-1]), "composto_miscela": comp(mc), "composto_F5": comp(bc),
                         "composto_G11": comp(gc), "discesa_miscela": disc(mc), "discesa_F5": disc(bc), "sharpe_miscela": sharpe(mc),
                         "sharpe_F5": sharpe(bc), "esito": "si" if (comp(mc) >= comp(bc) and disc(mc) >= disc(bc)) else "no"}
        out["miscele"][nome] = r
    # riferimento con Bitcoin per la conferma: dai file gia' aperti della 205
    A = pd.read_csv(QUI / "risultati_duecentocinquesima" / "vault_settimane_A.csv.gz", index_col=0)["netto"]
    F205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "vault_F5.csv.gz", index_col=0)["netto"]
    btc = ((A - 0.8 * F205) / 0.2).reindex(ci)
    assert btc.notna().all()
    bc = serie_del(f5f, ci)
    rc = riferimento_g1(bc, btc)
    out["conferma_riferimento_btc"] = {"sharpe": sharpe(rc), "composto": comp(rc), "discesa": disc(rc), "composto_bitcoin_solo": comp(btc),
                                       "sharpe_F5": sharpe(bc), "sharpe_miscela_50_50": out["miscele"]["50_50"]["conferma"]["sharpe_miscela"]}
    rc.rename("netto").to_frame().to_csv(RIS / "miscela_riferimento_btc_conferma.csv.gz")
    rif.rename("netto").to_frame().to_csv(RIS / "miscela_riferimento_btc_sviluppo.csv.gz")
    # esame accanto, solo da mostrare
    try:
        es = ast.esame({"239 50_50": pd.read_csv(RIS / "miscela_50_50.csv.gz", index_col=0)["netto"]}, ["239 50_50"])
        c = es["candidate"]["239 50_50"]
        out["esame_accanto"] = json.loads(json.dumps({"in_vigore": c["in_vigore"], "regola_di_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]}, default=str))
    except Exception as e:  # noqa: BLE001
        out["esame_accanto"] = {"errore": repr(e)}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    # tabella dei criteri
    righe = [{"miscela": n, **{k: v for k, v in r.items() if k not in ("misure", "conferma")}, "sharpe": r["misure"]["sharpe_52"], "discesa": r["misure"]["discesa_max"],
              "anni_neg": r["misure"]["anni_negativi"], "composto": r["misure"]["rendimento_composto"]} for n, r in out["miscele"].items()]
    pd.DataFrame(righe).to_csv(RIS / "tabella_criteri.csv", index=False)
    for n, r in out["miscele"].items():
        prove.registra(ID, f"miscela_{n}", {"peso_F5": r["peso_F5"], "giri_caso": GIRI, "ribilancio": "ogni lunedi, senza spese"},
                       "settimanale (lunedi' - domenica), scelta 2021-01-04 .. 2024-12-23", len(LUNEDI),
                       {k: v for k, v in r.items() if k != "misure"} | {"sharpe_52": r["misure"]["sharpe_52"], "discesa_max": r["misure"]["discesa_max"],
                                                                        "composto": r["misure"]["rendimento_composto"]},
                       "passa i cinque criteri" if r["passa"] else "non passa", note="miscela di due serie gia' nel conto; la 50/50 e' la prova, le altre sensibilita'", seme=SEME, commit=cm)
    print(f"correlazione F5-G11 {cg:.2f} | F5 Sharpe {sb:.2f} disc {db:.3f} anni neg {nb} | rif BTC {sr:.2f} {dr:.3f}")
    for n, r in out["miscele"].items():
        m = r["misure"]
        print(f"{n}: Sharpe {m['sharpe_52']:.2f} disc {m['discesa_max']:.3f} anni neg {m['anni_negativi']} guad {r['guadagno_sharpe']:+.2f} p95 {r['p95_caso']:+.2f} "
              f"c1-5 {[int(r[k]) for k in ('c1_sharpe_piu_0_10','c2_discesa','c3_anni_negativi','c4_meglio_rif_btc','c5_contro_il_caso')]} "
              f"conf {r['conferma']['esito']} comp {r['conferma']['composto_miscela']:.2f} vs F5 {r['conferma']['composto_F5']:.2f}")
    print("conferma rif BTC", {k: round(v, 3) for k, v in out["conferma_riferimento_btc"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
