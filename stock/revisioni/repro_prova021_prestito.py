"""Revisione del 17 dicembre 2026, 021->039: (1) guadagno dei corti nel 2025-2026 diviso fra titoli «facili da prendere in prestito» oggi e gli altri;
(2) la stessa variante con i corti solo fra i titoli facili oggi (Alpaca vende allo scoperto solo quelli), con e senza la quota casuale del 30%;
(3) prestito degli «altri» al 30% e al 100% l'anno; (4) simboli doppi (stessa serie di prezzi sotto due nomi). Scrive solo in stock/revisioni/."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.revisioni import repro_prova021_chiuso as rp  # noqa: E402  (attiva i caricatori estesi)
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_021 import griglia as gr, motore as mo  # noqa: E402
from stock.ricerca.prova_039 import costi as cs  # noqa: E402

INI = rp.INI
sh = rp.sh


def main():
    es = {}
    c = cs.tabella()[("rango 251-500", "chiusura")] * 1.5
    mo.LATI = np.array([c, c, c])
    v = {x["nome"]: x for x in gr.griglia()}[rp.NOME]
    p21 = rp.costruisci()
    b = p21.base
    tit = dc.elenco_titoli().set_index("simbolo")
    facile = np.array([str(tit["facile_prestito"].get(s, "")) == "True" for s in b.simboli])
    r, P, cl, k = rp.gira(p21, v)
    S = mo.fb.tenuta(P, v["tenuta"])
    Sp = np.vstack([np.zeros((1, S.shape[1])), S[:-1]])
    dC = p21.ctx()["dC"]
    m = b.date >= INI
    corto = np.clip(Sp, None, 0) * dC
    es["corti_chiuso_annuo"] = {"facili_oggi": float(corto[m][:, facile].sum() / m.sum() * 252),
                                "altri": float(corto[m][:, ~facile].sum() / m.sum() * 252)}
    es["corti_sviluppo_annuo"] = {"facili_oggi": float(corto[~m][:, facile].sum() / (~m).sum() * 252),
                                  "altri": float(corto[~m][:, ~facile].sum() / (~m).sum() * 252)}
    peso_altri = (np.clip(-Sp, 0, None) * p21.ctx()["Cp"])
    es["quota_valore_corti_non_facili_chiuso"] = float(peso_altri[m][:, ~facile].sum() / peso_altri[m].sum())
    # corti solo fra i facili di oggi
    vecchio_u = p21.u.copy()
    for nome, quota in (("solo_facili_con_30pct_casuale", mo.NON_PRESTABILE), ("solo_facili_senza_quota_casuale", 0.0)):
        cl2 = mo.classifica(mo.segnale(p21, v), p21, non_prestabile=quota)
        cl2.ok_corto = cl2.ok_corto & facile[None, :]
        cl2.r_corto = mo._rango(np.where(cl2.ok_corto, mo.segnale(p21, v), np.nan), cl2.ok_corto,
                                np.random.default_rng(mo.SEME).permutation(len(b.simboli)))
        P2, Ps2, prima2, _ = mo.posizioni(cl2, p21, v["quota"], v["copertura"])
        r2 = mo.simula(P2, Ps2, v["tenuta"], p21, prima2)
        x2 = r2["netta"]
        es[nome] = {"chiuso": sh(x2[x2.index >= INI]), "sviluppo": sh(x2[x2.index < INI]), "per_anno": rp.per_anno(x2)}
    p21.u = vecchio_u
    # prestito caro per gli altri
    vecchio = p21.prestito.copy()
    for tasso in (0.30, 1.00):
        p21.prestito = np.where(facile, 0.03, tasso)
        r3, *_ = rp.gira(p21, v)
        x3 = r3["netta"]
        es[f"prestito_altri_{int(tasso * 100)}pct"] = {"chiuso": sh(x3[x3.index >= INI]), "sviluppo": sh(x3[x3.index < INI])}
    p21.prestito = vecchio
    # simboli doppi: stesse chiusure in almeno 60 giorni del chiuso
    C = pd.DataFrame(b.C[m], columns=b.simboli)
    C = C.loc[:, C.notna().sum() >= 60]
    firma = C.round(4).apply(lambda s: hash(tuple(s.fillna(-1).to_numpy()[-60:])), axis=0)
    dup = firma[firma.duplicated(keep=False)]
    es["simboli_con_stesse_ultime_60_chiusure"] = dup.groupby(dup).apply(lambda g: list(g.index)).tolist()[:30]
    # quanti giorni due simboli hanno chiusure identiche nel chiuso (coppie tenute)
    out = RADICE / "stock/revisioni/repro_prova021_prestito_esito.json"
    out.write_text(json.dumps(es, indent=1, default=str), encoding="utf-8")
    print(json.dumps(es, default=str)[:3000])


if __name__ == "__main__":
    main()
